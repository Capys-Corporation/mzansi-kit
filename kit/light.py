"""Triangles, soft normals and painted light.

Every corner gets a tone: lighter when it looks up, darker when it looks down,
when something is close by (contact shade) and near the ground.
"""
import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import mesh as m
from .palette import BASE_T

RAYS = 40
SMALL = 0.5            # metres: things smaller than this are made and judged as if held in the hand


def _hemisphere():
    golden = math.pi * (3 - 5 ** 0.5)
    out = []
    for i in range(RAYS):
        r = math.sqrt((i + 0.5) / RAYS)
        a = i * golden
        out.append((r * math.cos(a), r * math.sin(a), math.sqrt(max(0.0, 1 - r * r))))
    return out


HEMI = _hemisphere()


def _key(p, q=10000):
    return (round(p[0] * q), round(p[1] * q), round(p[2] * q))


def bake(thing):
    """{node: [triangle dict(pts, sw, mat, part, normals, tones)]}"""
    pts = [p for faces in thing.nodes.values() for f in faces for p in f.pts]
    longest = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
    grow = 0.8 / longest if longest < SMALL else 1.0       # small things are lit as if seen from close by
    tris = {}
    for node, faces in thing.nodes.items():
        out = []
        for f in faces:
            for pts in m.triangulate(f):
                pts = [m.mul(p, grow) for p in pts] if grow != 1.0 else pts
                area = m.length(m.cross(m.sub(pts[1], pts[0]), m.sub(pts[2], pts[0])))
                if area < 5e-9:
                    continue
                n = m.norm(m.cross(m.sub(pts[1], pts[0]), m.sub(pts[2], pts[0])))
                out.append(dict(pts=pts, sw=f.sw, mat=f.mat, part=f.part, smooth=f.smooth,
                                tone=f.tone if isinstance(f.tone, tuple) else (f.tone,) * 3, n=n, area=area))
        tris[node] = out

    everything = [t for lst in tris.values() for t in lst]

    # soft normals: neighbours of the same part within the angle, by area, so
    # big faces stay flat and narrow chamfers roll from one face to the next
    around = {}
    for t in everything:
        for p in t["pts"]:
            around.setdefault((t["part"], _key(p)), []).append(t)
    limit = math.cos(math.radians(thing.smooth_angle))
    for t in everything:
        normals = []
        for p in t["pts"]:
            if not t["smooth"]:
                normals.append(t["n"])
                continue
            acc = (0.0, 0.0, 0.0)
            for o in around[(t["part"], _key(p))]:
                if m.dot(o["n"], t["n"]) >= limit:
                    acc = m.add(acc, m.mul(o["n"], o["area"]))
            normals.append(m.norm(acc) if m.length(acc) > 1e-9 else t["n"])
        while sum(m.dot(n, t["n"]) for n in normals) < 1.05:           # never lit from behind: at a sharp fold, back towards the face
            normals = [m.norm(m.add(n, m.mul(t["n"], .4))) for n in normals]
        t["normals"] = normals

    # contact shade, against all solid faces and the ground
    verts, polys = [], []
    for t in everything:
        if t["mat"] == "glass":
            continue
        base = len(verts)
        verts.extend(t["pts"])
        polys.append((base, base + 1, base + 2))
    base = len(verts)
    verts += [(-60, -0.001, -60), (-60, -0.001, 60), (60, -0.001, 60), (60, -0.001, -60)]
    polys.append((base, base + 1, base + 2, base + 3))
    bvh = BVHTree.FromPolygons([Vector(v) for v in verts], polys)
    reach = thing.ao_reach

    def occlusion(p, n):
        helper = (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)
        u = m.norm(m.cross(helper, n))
        v = m.cross(n, u)
        total, buried = 0.0, 0
        origin = Vector(p)
        for a, b, c in HEMI:
            d = Vector((u[0] * a + v[0] * b + n[0] * c, u[1] * a + v[1] * b + n[1] * c,
                        u[2] * a + v[2] * b + n[2] * c))
            hit, hn, _, dist = bvh.ray_cast(origin, d, reach)
            if hit is not None:
                total += 1.0 - 0.6 * dist / reach
                if hn.dot(d) > 0:
                    buried += 1
        if buried > RAYS * 0.45:       # this corner is inside another solid
            return None
        return total / RAYS

    soft = {}
    for t in everything:
        c = m.centroid(t["pts"])
        occ = []
        for p in t["pts"]:
            to_c = m.sub(c, p)
            dist = m.length(to_c) or 1.0
            q = m.add(m.add(p, m.mul(to_c, min(0.45, 0.025 / dist))), m.mul(t["n"], 0.004))
            occ.append(occlusion(q, t["n"]))
        known = [o for o in occ if o is not None]
        fill = min(known) if known else 0.3
        t["occ"] = [fill if o is None else o for o in occ]
        for p, n, o in zip(t["pts"], t["normals"], t["occ"]):
            soft.setdefault((_key(p, 200), _key(n, 3), t["sw"]), []).append(o)

    for t in everything:
        tones = []
        for p, n, own in zip(t["pts"], t["normals"], t["tone"]):
            group = soft[(_key(p, 200), _key(n, 3), t["sw"])]
            ao = sum(group) / len(group)
            tone = BASE_T + 0.04 + own
            tone += 0.13 * max(n[1], 0.0) - 0.16 * max(-n[1], 0.0)
            if t["sw"] in ("seat", "ember"):          # behind glass, or glowing: no contact shade
                tone += 0.16
            else:
                tone -= thing.ao_strength * min(1.0, max(0.0, ao - 0.06) * 1.6)
            tone -= 0.07 * max(0.0, 1.0 - p[1] / 0.45) * (1.0 - abs(n[1]))
            if t["mat"] == "glass":
                tone = 0.55 + 0.35 * max(0.0, min(1.0, (p[1] - 0.6) / 1.6))
            tones.append(min(0.97, max(0.04, tone)))
        t["tones"] = tones
        if grow != 1.0:
            t["pts"] = [m.mul(p, 1 / grow) for p in t["pts"]]
    return tris
