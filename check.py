"""Check every file of the pack. Exits with an error when anything fails.

    venv/bin/python check.py [--out out] [--blender path/to/blender] [--only name,name]
"""
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from facts import FACTS as THINGS  # noqa: E402
from facts import road  # noqa: E402
from kit import draw, glb, motion, palette  # noqa: E402
from kit.credit import CREDIT  # noqa: E402

FLICKER_GAP = 0.02           # two colours closer than this, face on face, flicker
FLICKER_AREA = 0.0002        # square metres: smaller overlaps cannot be seen
LOOK_FROM = (0.0012, 0.01, 0.0185)
TRIANGLES = {"prop": (50, 900), "furniture": (200, 2000), "vehicle": (1000, 5000), "house": (500, 3500),
             "tree": (200, 2500), "tile": (100, 2500), "person": (1500, 6500), "small": (50, 2500), "animal": (300, 7500)}
SMALL = 2.0                  # metres: a smaller thing is looked at from closer by, so it is checked enlarged to this
SIZE_SLACK = 0.10


def load_glb(path):
    doc, blob = glb.read(path)
    pos, uv, normal, glass, node = glb.triangles(doc, blob)
    return doc, dict(pos=pos, uv=uv, normal=normal, glass=glass, node=node)


def swatch_names(uv):
    return np.array([palette.lookup(*tri.mean(axis=0))[0] or "?" for tri in uv])


def check_size(name, pos, node):
    out, want = [], THINGS[name]
    lo, hi = pos.reshape(-1, 3).min(axis=0), pos.reshape(-1, 3).max(axis=0)
    size = hi - lo
    for axis, label in enumerate(("width", "height", "depth")):
        if abs(size[axis] - want["size"][axis]) > max(SIZE_SLACK * want["size"][axis], 0.02):
            out.append("size: %s is %.2f m, table says %.2f m" % (label, size[axis], want["size"][axis]))
    if "body" in want:
        body = pos[node == name].reshape(-1, 3)
        real = body.max(axis=0) - body.min(axis=0)
        for axis, value in enumerate(want["body"]):
            if value and abs(real[axis] - value) > SIZE_SLACK * value:
                out.append("size: body axis %d is %.2f m, table says %.2f m" % (axis, real[axis], value))
    if abs(lo[1]) > 0.002:
        out.append("ground: lowest point is %.3f m, not 0" % lo[1])
    if want.get("origin") == "end":      # a wall piece: it starts at x = 0 and z = 0 is the line of the wall
        if abs(lo[0]) > 0.002:
            out.append("origin: the piece starts at x = %.3f, not at 0" % lo[0])
        if not lo[2] < 0.002 or not hi[2] > -0.002:
            out.append("origin: the line of the wall, z = 0, is outside the piece")
        return out
    if want["kind"] == "person":         # stands with the feet either side of the origin; the arms may hang unevenly
        return out + (["centre: x is off by %.3f m" % ((lo[0] + hi[0]) / 2)] if abs(lo[0] + hi[0]) > 0.06 else [])
    for axis, label in ((0, "x"), (2, "z")):
        middle = (lo[axis] + hi[axis]) / 2
        if abs(middle) > max(0.01, 0.01 * size[axis]):
            out.append("centre: %s is off by %.3f m" % (label, middle))
    return out


def check_front(name, pos, uv):
    if THINGS[name]["kind"] == "person":   # the shoes point forward
        low = pos.reshape(-1, 3)
        low = low[low[:, 1] < 0.03]
        ahead = low[:, 2].max() + low[:, 2].min()
        return [] if ahead > 0.03 else ["front: the shoes do not point to +z (%.3f)" % ahead]
    if THINGS[name]["front"] is None:      # it reads the same turned round; tiles are held to their sides instead
        return []
    front, back = THINGS[name]["front"]
    z = pos.mean(axis=1)[:, 2]
    y = pos.mean(axis=1)[:, 1]
    area = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
    if front == "high":          # a chair: its back (the high part) must be behind
        a, b = y < 0.40, y > 0.72
    else:
        sw = swatch_names(uv)
        a, b = sw == front, (sw == back) if back else np.zeros(len(sw), bool)
    if not a.any() or (back and not b.any()):
        return ["front: the marker is missing"]
    ahead = float(np.average(z[a], weights=area[a]))
    behind = float(np.average(z[b], weights=area[b])) if b.any() else 0.0
    if not ahead > behind + 0.015:
        return ["front: marker says the front does not face +z (%.3f against %.3f)" % (ahead, behind)]
    return []


def winding_numbers(points, tris):
    """How many times the surface wraps each point (1 inside, 0 outside)."""
    total = np.zeros(len(points))
    for start in range(0, len(points), 200):
        p = points[start:start + 200][:, None, :]
        a, b, c = tris[None, :, 0] - p, tris[None, :, 1] - p, tris[None, :, 2] - p
        la, lb, lc = (np.linalg.norm(v, axis=2) for v in (a, b, c))
        top = np.einsum("ijk,ijk->ij", a, np.cross(b, c))
        bottom = (la * lb * lc + np.einsum("ijk,ijk->ij", a, b) * lc + np.einsum("ijk,ijk->ij", b, c) * la
                  + np.einsum("ijk,ijk->ij", c, a) * lb)
        total[start:start + 200] = np.arctan2(top, bottom).sum(axis=1) / (2 * np.pi)
    return total


def weld(pos, reach=0.0002):
    """One number per corner: corners within 0.2 mm of each other are the same
    one. By distance, not by rounding, so it does not matter where they sit."""
    cells, count, ids = {}, 0, np.zeros(pos.shape[:2], int)
    steps = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]
    for t, tri in enumerate(pos):
        for c, p in enumerate(tri):
            x, y, z = (int(v) for v in np.floor(p / reach))
            for i, j, k in steps:
                hit = next((n for q, n in cells.get((x + i, y + j, z + k), ()) if np.abs(p - q).max() < reach), None)
                if hit is not None:
                    break
            else:
                hit = count
                count += 1
                cells.setdefault((x, y, z), []).append((p, hit))
            ids[t, c] = hit
    return ids


def check_surface(pos, normal=None):
    """Closed (no holes), consistently wound, and turned outwards."""
    out = []
    ids = weld(pos)
    edges = {}
    for tri in ids:
        for i in range(3):
            a, b = int(tri[i]), int(tri[(i + 1) % 3])
            if a != b:
                key, way = ((a, b), 1) if a < b else ((b, a), -1)
                edges[key] = edges.get(key, 0) + way
    open_edges = sum(1 for v in edges.values() if v)
    if open_edges:
        out.append("surface: %d edges with a hole or a flipped face next to them" % open_edges)
    cross = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    length = np.linalg.norm(cross, axis=1)
    if (length < 1e-9).any():
        out.append("surface: %d empty triangles" % int((length < 1e-9).sum()))
    unit = cross / np.maximum(length, 1e-12)[:, None]
    probes = pos.mean(axis=1) + unit * 0.0006
    inward = int((winding_numbers(probes, pos) < -0.5).sum())
    if inward:
        out.append("surface: %d faces point into their own solid (inside out)" % inward)
    if normal is not None:
        agree = np.einsum("ij,ij->i", normal.mean(axis=1), unit)
        if (agree < 0.15).any():
            out.append("surface: %d faces whose light direction disagrees with their winding"
                       % int((agree < 0.15).sum()))
    return out


def _pieces(pos, reach=0.0002):
    """Which closed piece every triangle belongs to: triangles that share a corner hang together."""
    keys = np.round(pos.reshape(-1, 3) / reach).astype(np.int64)
    _, ids = np.unique(keys, axis=0, return_inverse=True)
    ids = ids.reshape(-1, 3)
    own = np.arange(ids.max() + 1)
    while True:
        low = own[ids].min(axis=1)
        new = own.copy()
        for c in range(3):
            np.minimum.at(new, ids[:, c], low)
        new = new[new]
        if (new == own).all():
            return np.unique(own[ids[:, 0]], return_inverse=True)[1].reshape(-1)
        own = new


def _near(points, tris, reach):
    """Is any point nearer than `reach` to any triangle?"""
    a, ab, ac = tris[:, 0], tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]
    n = np.cross(ab, ac)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
    for start in range(0, len(points), 400):
        q = points[start:start + 400, None, :] - a[None]
        off = np.abs(np.einsum("ijk,jk->ij", q, n))
        i, j = np.where(off < reach)
        if not len(i):
            continue
        p = q[i, j]
        best = np.full(len(i), 1e9)
        d00, d01, d11 = (np.einsum("ij,ij->i", u, v) for u, v in ((ab, ab), (ab, ac), (ac, ac)))
        d20, d21 = np.einsum("ij,ij->i", p, ab[j]), np.einsum("ij,ij->i", p, ac[j])
        under = np.maximum(d00 * d11 - d01 * d01, 1e-20)[j]
        v, w = (d11[j] * d20 - d01[j] * d21) / under, (d00[j] * d21 - d01[j] * d20) / under
        best[(v >= 0) & (w >= 0) & (v + w <= 1)] = 0
        for s, e in ((np.zeros_like(ab), ab), (np.zeros_like(ab), ac), (ab, ac)):
            line = (e - s)[j]
            t = np.clip(np.einsum("ij,ij->i", p - s[j], line) / np.maximum(np.einsum("ij,ij->i", line, line), 1e-20), 0, 1)
            best = np.minimum(best, np.linalg.norm(p - s[j] - t[:, None] * line, axis=1))
        if (np.where(best == 0, off[i, j], best) < reach).any():
            return True
    return False


def _cross(a, b):
    """Does an edge of one go through a face of the other?"""
    for one, two in ((a, b), (b, a)):
        start = one.reshape(-1, 3)
        way = np.roll(one, -1, axis=1).reshape(-1, 3) - start
        o, u, v = two[:, 0], two[:, 1] - two[:, 0], two[:, 2] - two[:, 0]
        for first in range(0, len(start), 400):
            d, q = way[first:first + 400, None], start[first:first + 400, None] - o[None]
            h = np.cross(np.broadcast_to(d, q.shape), v[None])
            det = np.einsum("ijk,jk->ij", h, u)
            safe = np.where(np.abs(det) < 1e-15, 1e30, det)
            s = np.einsum("ijk,ijk->ij", q, h) / safe
            k = np.cross(q, u[None])
            t, along = np.einsum("ijk,ijk->ij", np.broadcast_to(d, q.shape), k) / safe, np.einsum("ijk,jk->ij", k, v) / safe
            if ((s >= 0) & (t >= 0) & (s + t <= 1) & (along >= 0) & (along <= 1) & (np.abs(det) >= 1e-15)).any():
                return True
    return False


def loose_pieces(pos):
    """The groups of pieces that touch nothing that stands on the ground: [(number of pieces, low corner, high corner)]."""
    name = _pieces(pos)
    count = name.max() + 1
    size = (pos.reshape(-1, 3).max(axis=0) - pos.reshape(-1, 3).min(axis=0)).max()
    reach = max(0.002, 0.0015 * size)
    tris = [pos[name == i] for i in range(count)]
    low, high = np.array([t.reshape(-1, 3).min(axis=0) for t in tris]), np.array([t.reshape(-1, 3).max(axis=0) for t in tris])
    ground = low[:, 1] < pos[:, :, 1].min() + reach
    own = np.arange(count + 1)                               # one more: the ground itself
    own[:count][ground] = count

    def top(i):
        while own[i] != i:
            i = own[i]
        return i

    for i in np.argsort(-np.prod(high - low + reach, axis=1)):
        for j in np.where(np.all(low < high[i] + reach, axis=1) & np.all(high > low[i] - reach, axis=1))[0]:
            if top(i) == top(j):
                continue
            a, b = (t[np.all(t.min(axis=1) < h + reach, axis=1) & np.all(t.max(axis=1) > l - reach, axis=1)]
                    for t, l, h in ((tris[i], low[j], high[j]), (tris[j], low[i], high[i])))
            if len(a) and len(b) and (_near(a.reshape(-1, 3), b, reach) or _near(b.reshape(-1, 3), a, reach) or _cross(a, b)) \
                    or winding_numbers(tris[j][:1, 0], tris[i])[0] > 0.5 or winding_numbers(tris[i][:1, 0], tris[j])[0] > 0.5:
                x, y = top(i), top(j)
                own[min(x, y)] = max(x, y)
    groups = {}
    for i in range(count):
        if top(i) != count:
            groups.setdefault(top(i), []).append(i)
    return [(len(g), low[g].min(axis=0), high[g].max(axis=0)) for g in groups.values()]


def check_loose(pos):
    found = sorted(loose_pieces(pos), key=lambda g: -float(np.prod(g[2] - g[1] + 0.001)))
    if not found:
        return []
    n, lo, hi = found[0]
    return ["loose: %d pieces hang in the air, touching nothing that stands on the ground; the largest is %.3f x %.3f x %.3f at %.3f, %.3f, %.3f"
            % (sum(g[0] for g in found), *(hi - lo), *((lo + hi) / 2))]


def _overlap(a, b):
    """The part two flat triangles share, both given as 2D corner arrays."""
    def turn(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    shape = list(a)
    if turn(*b) < 0:
        b = b[::-1]
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]
        cut = []
        for j, here in enumerate(shape):
            last = shape[j - 1]
            now, before = turn(p, q, here), turn(p, q, last)
            if (now >= 0) != (before >= 0):
                cut.append(last + (here - last) * (before / (before - now)))
            if now >= 0:
                cut.append(here)
        shape = cut
        if len(shape) < 3:
            return None
    return np.array(shape)


def flicker_places(pos, uv, same_colour=False):
    """Where two colours face the same way, less than 2 cm apart and on top of
    each other, in the open. A game cannot tell which is in front from far off.
    same_colour: look instead for two faces of one colour lying exactly in each
    other. A game does not show it, but drawn light turns such a patch black."""
    names = swatch_names(uv)
    gap = 0.0009 if same_colour else FLICKER_GAP
    cross = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    length = np.linalg.norm(cross, axis=1)
    unit = cross / np.maximum(length, 1e-12)[:, None]
    middle = pos.mean(axis=1)
    low, high = pos.min(axis=1), pos.max(axis=1)
    spots, probes = [], []
    for i in np.where(length > 1e-6)[0]:
        later = np.arange(i + 1, len(pos))
        near = later[(unit[later] @ unit[i] > 0.999) & ((names[later] == names[i]) == same_colour)
                     & (np.abs((middle[later] - pos[i, 0]) @ unit[i]) < gap - 0.0005)
                     & np.all(low[later] < high[i] + FLICKER_GAP, axis=1)
                     & np.all(high[later] > low[i] - FLICKER_GAP, axis=1)]
        if not len(near):
            continue
        n = unit[i]
        u = np.cross(n, (0.0, 1.0, 0.0) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0))
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        flat = np.stack([u, v])
        for j in near:
            shared = _overlap((pos[i] - pos[i, 0]) @ flat.T, (pos[j] - pos[i, 0]) @ flat.T)
            if shared is None:
                continue
            x, y = shared[:, 0], shared[:, 1]
            if abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2 < FLICKER_AREA:
                continue
            x, y = shared.mean(axis=0)
            front = max(0.0, float((middle[j] - pos[i, 0]) @ n))
            spots.append((int(i), int(j)))
            probes.append([pos[i, 0] + u * x + v * y + n * (front + ahead) for ahead in LOOK_FROM])
    if not spots:
        return []
    # seen only if there is open air in front: not buried, and not down a slot narrower than the gap
    probes = np.array(probes)
    seen = (winding_numbers(probes.reshape(-1, 3), pos).reshape(len(spots), len(LOOK_FROM)) < 0.5).all(axis=1)
    # undersides flat on the ground are never looked at
    seen &= np.array([not (unit[i][1] < -0.99 and pos[i, 0, 1] < 0.002) for i, _ in spots])
    return [(names[i], names[j], probe[0]) for (i, j), probe, open_air in zip(spots, probes, seen) if open_air]


def check_flicker(pos, uv):
    found = flicker_places(pos, uv)
    if not found:
        return []
    a, b, at = found[0]
    return ["flicker: %d places where two colours lie within %d cm of each other, first %s on %s at %.2f, %.2f, %.2f"
            % (len(found), round(FLICKER_GAP * 100), a, b, at[0], at[1], at[2])]


def check_uv(uv):
    bad, mixed = 0, 0
    for tri in uv:
        found = [palette.lookup(u, v) for u, v in tri]
        if any(name is None or not safe for name, _, safe in found):
            bad += 1
        elif len({name for name, _, _ in found}) != 1:
            mixed += 1
    out = []
    if bad:
        out.append("uv: %d triangles reach outside their swatch" % bad)
    if mixed:
        out.append("uv: %d triangles span two swatches" % mixed)
    return out


def check_document(name, doc):
    out = []
    if len(doc.get("images", [])) != 1 or len(doc.get("textures", [])) != 1:
        out.append("texture: %d pictures and %d textures, exactly one is allowed"
                   % (len(doc.get("images", [])), len(doc.get("textures", []))))
    materials = [m["name"] for m in doc.get("materials", [])]
    if len(materials) > 2 or not set(materials) <= {"palette", "glass"}:
        out.append("materials: %s" % ", ".join(materials))
    for image in doc.get("images", []):
        if "uri" in image or "bufferView" not in image:
            out.append("texture: the picture is not inside the GLB")
    person = THINGS[name]["kind"] == "person"
    bones = {doc["nodes"][j]["name"] for skin in doc.get("skins", []) for j in skin["joints"]}
    for node in doc.get("nodes", []):
        scale = node.get("scale", [1, 1, 1])
        if node.get("name") in bones:
            if max(abs(s - 1) for s in scale) > 1e-4:
                out.append("scale: bone %s has a scale" % node.get("name"))
        elif min(scale) <= 0:
            out.append("scale: node %s has a negative scale" % node.get("name"))
        elif max(abs(s - 1) for s in scale) > 1e-6 or "matrix" in node or \
                max(abs(r) for r in node.get("rotation", [0, 0, 0, 1])[:3]) > 1e-6:
            out.append("scale: node %s has a turn or scale that was not applied" % node.get("name"))
    found = sorted(node.get("name", "") for node in doc.get("nodes", []))
    wanted = sorted((name,) + THINGS[name].get("parts", ()))
    if person:
        wanted = sorted([name, name + "_body"] + motion.BONES)
    if found != wanted:
        out.append("names: nodes are %s, wanted %s" % (found, wanted))
    return out


def check_person(name, doc, blob):
    """The skeleton, what follows it, and every movement: loops shut, feet on the ground, nothing torn."""
    out = []
    if len(doc.get("skins", [])) != 1:
        return ["person: %d skeletons" % len(doc.get("skins", []))]
    worlds = glb.world_matrices(doc)
    for node in doc["nodes"]:
        if "skin" not in node:
            continue
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            _, weights = glb.skinning(doc, blob, node, prim, worlds)
            if np.abs(weights.sum(axis=1) - 1).max() > 0.01:
                out.append("person: some corners are not held by the skeleton")
            if "JOINTS_1" in prim["attributes"]:
                out.append("person: more than four bones on one corner")
    found = {a["name"]: a for a in doc.get("animations", [])}
    if set(found) != set(THINGS[name]["clips"]):
        return out + ["person: movements are %s, wanted %s" % (sorted(found), sorted(THINGS[name]["clips"]))]
    for clip, data in found.items():
        shapes = [glb.triangles(doc, blob, glb.moved(doc, blob, data, i / 16))[0] for i in range(17)]
        if np.abs(shapes[0] - shapes[-1]).max() > 0.004:
            out.append("person: %s does not end where it starts" % clip)
        lows = [s[:, :, 1].min() for s in shapes]
        if min(lows) < -0.016:
            out.append("person: %s goes %.3f m into the ground" % (clip, -min(lows)))
        if clip != "run" and max(lows) > 0.012:
            out.append("person: %s floats %.3f m above the ground" % (clip, max(lows)))
    return out


def enlarged(pos):
    """A small thing as if it were 2 m long, so the gap it needs is 1 % of its size.

    A game sorts surfaces with 24 bits between its near plane and the horizon, and the error grows with the square of
    the distance. With the near plane at 5 cm a gap of 1 % holds until the thing is 6 to 14 dots tall on a 1080-line
    screen; the 2 cm asked from cars and houses holds until about 90 metres. So this is the stricter half of the rule."""
    pts = pos.reshape(-1, 3)
    longest = float((pts.max(axis=0) - pts.min(axis=0)).max())
    return pos * (SMALL / longest) if longest < SMALL else pos


def check_glb(path):
    """All problems of one GLB file, as a list of sentences."""
    name = os.path.basename(path).rsplit(".", 1)[0]
    if name not in THINGS:
        return ["names: %s is not in the list of things" % name]
    try:
        doc, tris = load_glb(path)
    except (ValueError, KeyError, IndexError) as error:
        return ["read: %s" % error]
    out = check_document(name, doc)
    out += check_size(name, tris["pos"], tris["node"])
    out += check_front(name, tris["pos"], tris["uv"])
    near = enlarged(tris["pos"])
    out += check_surface(near, tris["normal"])
    out += check_uv(tris["uv"])
    out += check_flicker(near, tris["uv"])
    if not THINGS[name].get("hovers"):   # what flies or hangs by its nature says so in the table
        out += check_loose(tris["pos"])
    if THINGS[name]["kind"] == "person":
        out += check_person(name, *glb.read(path))
    if THINGS[name]["kind"] == "tile":
        out += check_tile(name, tris["pos"], tris["uv"])
    low, high = TRIANGLES[THINGS[name]["kind"]]
    low, high = THINGS[name].get("least", low), THINGS[name].get("most", high)
    if not low <= len(tris["pos"]) <= high:
        out.append("triangles: %d, a %s may have %d to %d" % (len(tris["pos"]), THINGS[name]["kind"], low, high))
    return out


def side_of_tile(pos, uv, side):
    """What one side of a tile looks like from end to end: [(from, to, height, colour, tone), ...],
    read from the upward faces that end on that side."""
    axis, sign = (0 if side[1] == "x" else 2), (1 if side[0] == "+" else -1)
    along = 2 - axis
    up = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    up = up[:, 1] / np.maximum(np.linalg.norm(up, axis=1), 1e-12)
    pieces = []
    for i in np.where(up > 0.99)[0]:
        on = [c for c in range(3) if abs(pos[i, c, axis] - sign * road.TILE / 2) < 0.001]
        if len(on) != 2:
            continue
        a, b = sorted(on, key=lambda c: pos[i, c, along])
        name = palette.lookup(*uv[i].mean(axis=0))[0]
        tone = float(np.mean([palette.lookup(*uv[i, c])[1] for c in on]))
        pieces.append((float(pos[i, a, along]), float(pos[i, b, along]), float(pos[i, a, 1]), name, tone))
    out = []
    for p in sorted(pieces):
        last = out[-1] if out else None
        if last and abs(p[0] - last[1]) < 0.001 and abs(p[2] - last[2]) < 0.001 and p[3] == last[3] \
                and abs(p[4] - last[4]) < 0.02:
            out[-1] = (last[0], p[1]) + last[2:]
        else:
            out.append(p)
    return out


def check_tile(name, pos, uv):
    """A tile is exactly one tile size, and every side is cut as the table says, so tiles meet."""
    out = []
    lo, hi = pos.reshape(-1, 3).min(axis=0), pos.reshape(-1, 3).max(axis=0)
    for axis, label in ((0, "x"), (2, "z")):
        if abs(lo[axis] + road.TILE / 2) > 0.001 or abs(hi[axis] - road.TILE / 2) > 0.001:
            out.append("tile: %s runs from %.3f to %.3f, a tile is %.0f m" % (label, lo[axis], hi[axis], road.TILE))
    for side in ("+x", "-x", "+z", "-z"):
        want = road.OPEN_SIDE if side in THINGS[name]["roads"] else road.CLOSED_SIDE
        found = side_of_tile(pos, uv, side)
        same = len(found) == len(want) and all(
            abs(f[0] - w[0]) < 0.001 and abs(f[1] - w[1]) < 0.001 and abs(f[2] - w[2]) < 0.001 and f[3] == w[3]
            for f, w in zip(found, want))
        if not same:
            kind = "a road" if want is road.OPEN_SIDE else "pavement only"
            odd = next((f for f, w in zip(found, want) if abs(f[0] - w[0]) >= 0.001 or abs(f[1] - w[1]) >= 0.001
                        or abs(f[2] - w[2]) >= 0.001 or f[3] != w[3]), None)
            out.append("tile: side %s should be %s; %d pieces instead of %d, first odd one %s"
                       % (side, kind, len(found), len(want),
                          "none" if odd is None else "%.2f to %.2f %s at %.2f" % (odd[0], odd[1], odd[3], odd[2])))
    return out


def check_svg(path):
    out = []
    text = open(path, encoding="utf-8").read()
    try:
        root = ElementTree.fromstring(text)
    except ElementTree.ParseError as error:
        return ["svg: %s" % error]
    if "viewBox" not in root.attrib:
        out.append("svg: no viewBox")
    allowed = draw.allowed_colours() | {"none"}
    for element in root.iter():
        tag = element.tag.split("}")[-1]
        if tag not in ("svg", "path"):
            out.append("svg: <%s> is not allowed (no pictures, fonts or text)" % tag)
        for key in ("fill", "stroke"):
            if key in element.attrib and element.attrib[key] not in allowed:
                out.append("svg: colour %s is not in the palette" % element.attrib[key])
        if "style" in element.attrib or any("url(" in v for v in element.attrib.values()):
            out.append("svg: style or url() used")
    if re.search(r"data:|<!ENTITY|@font-face", text):
        out.append("svg: embedded data or font")
    return sorted(set(out))


def check_credit(name, out):
    """Which files of a thing do not say whose work it is and under what licence."""
    found = []
    for kind, end in (("models/glb", "glb"), ("models/fbx", "fbx"), ("models/obj", "obj"), ("models/obj", "mtl"), ("drawings/svg", "svg")):
        path = os.path.join(out, kind, "%s.%s" % (name, end))
        if not os.path.exists(path):
            continue                                        # missing files are reported by the other checks
        if end == "glb":
            said = glb.read(path)[0]["asset"].get("copyright") == CREDIT
        elif end == "fbx":
            with open(path, "rb") as f:
                said = CREDIT.encode() in f.read()
        else:
            with open(path, encoding="utf-8") as f:
                said = CREDIT in f.read()
        if not said:
            found.append("credit: the %s file does not carry it" % end)
    return found


def check_obj_text(path, glb_pos):
    """The numbers in the OBJ itself: same size and direction as the GLB."""
    verts = np.array([[float(v) for v in line.split()[1:4]] for line in open(path) if line.startswith("v ")])
    lo, hi = glb_pos.reshape(-1, 3).min(axis=0), glb_pos.reshape(-1, 3).max(axis=0)
    out = []
    if np.abs(verts.min(axis=0) - lo).max() > 0.002 or np.abs(verts.max(axis=0) - hi).max() > 0.002:
        out.append("obj: box %s..%s differs from the GLB %s..%s"
                   % (verts.min(axis=0).round(3), verts.max(axis=0).round(3), lo.round(3), hi.round(3)))
    folder = os.path.dirname(path)
    library = [line.split(None, 1)[1].strip() for line in open(path) if line.startswith("mtllib ")]
    if not library or not os.path.exists(os.path.join(folder, library[0])):
        out.append("obj: material file missing")
    else:
        maps = {line.split(None, 1)[1].strip() for line in open(os.path.join(folder, library[0]))
                if line.startswith("map_Kd ")}
        if maps != {"colormap.png"}:
            out.append("obj: texture path is %s, wanted colormap.png beside it" % sorted(maps))
    return out


def check_readback(name, report, glb_tris, label):
    if not os.path.exists(report):
        return ["%s: a clean Blender could not open it" % label]
    data = np.load(report)
    pos, uv = data["pos"], data["uv"]
    out = []
    for check in (check_size(name, pos, data["node"]), check_front(name, pos, uv), check_uv(uv)):
        out += check
    if len(pos) != len(glb_tris["pos"]):
        out.append("%d triangles, the GLB has %d" % (len(pos), len(glb_tris["pos"])))
    a = pos.reshape(-1, 3)
    b = glb_tris["pos"].reshape(-1, 3)
    if np.abs(a.min(axis=0) - b.min(axis=0)).max() > 0.002 or np.abs(a.max(axis=0) - b.max(axis=0)).max() > 0.002:
        out.append("size or direction differs from the GLB")
    if (data["scales"][:, 3] <= 0).any() or (data["scales"][:, :3] <= 0).any():
        out.append("negative scale")
    out += check_surface(enlarged(pos))
    if "clips" in THINGS[name] and label != "obj":
        clips = {n: float(s) for n, s in data["clips"]}
        if set(clips) != set(THINGS[name]["clips"]):
            out.append("movements are %s" % sorted(clips))
        elif min(clips.values()) < 0.5:
            out.append("a movement is only %.2f s long" % min(clips.values()))
        if set(motion.BONES) - set(data["bones"]):
            out.append("bones missing: %s" % sorted(set(motion.BONES) - set(data["bones"])))
    if not len(data["images"]) or tuple(data["images"][0][:2]) != (palette.SIZE, palette.SIZE):
        out.append("the colour picture did not come with it")
    return ["%s: %s" % (label, problem) for problem in out]


def run_validator(paths):
    script = os.path.join(ROOT, "validate.js")
    done = subprocess.run(["node", script] + paths, capture_output=True, text=True, cwd=ROOT)
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError:
        raise SystemExit("glTF-Validator did not run: " + done.stderr[-800:])


def everything(job):
    """All checks of one thing, given its files and what Blender read back from them."""
    name, out, tmp, report = job
    path = os.path.join(out, "models", "glb", name + ".glb")
    found = check_glb(path)
    _, tris = load_glb(path)
    if report["errors"] or report["warnings"]:
        found.append("glTF-Validator: %d errors, %d warnings: %s" % (report["errors"], report["warnings"], report["first"]))
    for label in ("fbx", "obj", "moved"):
        found += check_readback(name, os.path.join(tmp, "%s.%s.npz" % (name, label)), tris, label)
    obj = os.path.join(out, "models", "obj", name + ".obj")
    found += check_obj_text(obj, tris["pos"]) if os.path.exists(obj) else ["obj: missing"]
    svg = os.path.join(out, "drawings", "svg", name + ".svg")
    found += check_svg(svg) if os.path.exists(svg) else ["svg: missing"]
    found += check_credit(name, out)
    if not os.path.exists(os.path.join(out, "drawings", "png", name + ".png")):
        found.append("png: missing")
    pts = tris["pos"].reshape(-1, 3)
    return name, found, len(tris["pos"]), pts.max(axis=0) - pts.min(axis=0)


def main():
    argv = sys.argv[1:]
    option = lambda flag, default: argv[argv.index(flag) + 1] if flag in argv else default
    out = os.path.abspath(option("--out", os.path.join(ROOT, "out")))
    blender = option("--blender", os.environ.get("BLENDER", "blender"))
    chosen = option("--only", None)
    chosen = chosen.split(",") if chosen else list(THINGS)
    paths = {name: os.path.join(out, "models", "glb", name + ".glb") for name in chosen}
    problems = {name: [] for name in THINGS}

    listed = {f[:-4] for f in os.listdir(os.path.join(out, "models", "glb"))}
    extra = sorted(listed - set(THINGS))
    validator = run_validator([p for p in paths.values() if os.path.exists(p)])

    with tempfile.TemporaryDirectory() as tmp:
        jobs = []
        for name, path in paths.items():
            if not os.path.exists(path):
                continue
            moved = os.path.join(tmp, "moved_" + name)      # the GLB alone, somewhere else
            os.makedirs(moved)
            shutil.copy(path, moved)
            for label, source in (("fbx", os.path.join(out, "models", "fbx", name + ".fbx")),
                                  ("obj", os.path.join(out, "models", "obj", name + ".obj")),
                                  ("moved", os.path.join(moved, name + ".glb"))):
                jobs.append(dict(file=source, save=os.path.join(tmp, "%s.%s.npz" % (name, label))))
        side = max(1, int(os.environ.get("JOBS", "1")))
        reads = []
        for i in range(side):
            with open(os.path.join(tmp, "jobs%d.json" % i), "w") as handle:
                json.dump(jobs[i::side], handle)
            reads.append([blender, "-b", "--factory-startup", "-P", os.path.join(ROOT, "probe.py"), "--", os.path.join(tmp, "jobs%d.json" % i)])
        with concurrent.futures.ThreadPoolExecutor(side) as pool:
            for probe in pool.map(lambda command: subprocess.run(command, capture_output=True, text=True), reads):
                if probe.returncode:
                    raise SystemExit("Blender read-back did not run:\n" + probe.stdout[-1500:])

        rows, there = [], []
        for name, path in paths.items():
            if os.path.exists(path):
                there.append((name, out, tmp, validator[name + ".glb"]))
            else:
                problems[name].append("missing: no GLB")
        with concurrent.futures.ProcessPoolExecutor(side) as pool:
            for name, found, count, size in pool.map(everything, there):
                problems[name] += found
                rows.append((name, count, size, THINGS[name]["size"]))

    print("%-24s %9s  %-20s %-20s %s" % ("thing", "triangles", "size w x h x d (m)", "table", "result"))
    for name, count, size, want in rows:
        print("%-24s %9d  %-20s %-20s %s" % (name, count, "%.2f x %.2f x %.2f" % tuple(size),
                                             "%.2f x %.2f x %.2f" % tuple(want),
                                             "FAIL" if problems[name] else "PASS"))
    bad = sum(len(v) for v in problems.values()) + len(extra)
    for name, found in problems.items():
        for problem in found:
            print("FAIL %s: %s" % (name, problem))
    for name in extra:
        print("FAIL %s: names: not in the list of things" % name)
    print("%d things, %d problems" % (len(rows), bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
