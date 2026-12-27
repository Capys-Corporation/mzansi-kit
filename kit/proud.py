"""Lift what lies almost flush: a window, a lamp or a stripe set on a wall must stand far enough off it for a game to
tell the two apart (check.py: 1 % of the thing's size, at most 2 cm). Instead of measuring that by hand for hundreds
of small pieces, `proud` looks for the pairs and moves the outer face of the smaller piece out by what it lacks."""
import itertools

import numpy as np

from . import mesh as m

MOST = 0.02             # metres
SHARE = 0.01            # of the longest side
MANY = 260              # a piece with more faces than this is a body, never something set on one


def _shared(a, b):
    """The area two flat, convex shapes share, in 2D."""
    turn = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if turn(*b) < 0:
        b = b[::-1]
    shape = list(a)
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
            return 0.0
    s = np.array(shape)
    x, y = s[:, 0], s[:, 1]
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def _bodies(faces):
    """Which body every part belongs to. The four sides of a house are parts of their own but hang together at their
    edges: moved apart, they would leave a gap."""
    body = {f.part: f.part for f in faces}

    def root(p):
        while body[p] != p:
            p = body[p]
        return p

    spot = lambda p: tuple(round(c, 5) for c in p)
    open_edges = {}
    for f in faces:
        q = [spot(p) for p in f.pts]
        for a, b in zip(q, q[1:] + q[:1]):
            mine = open_edges.setdefault((f.part, min(a, b), max(a, b)), [0])
            mine[0] += 1 if a < b else -1
    waiting = {}
    for (part, a, b), (way,) in open_edges.items():
        if way:
            waiting.setdefault((a, b), []).append(part)
    for parts in waiting.values():
        for other in parts[1:]:
            body[root(other)] = root(parts[0])
    return {p: root(p) for p in body}


def _cells(p, step=1e-5, reach=1e-6):
    """The cells of a fine grid that a point lies in or all but touches, so two faces know a shared corner again even
    where their numbers differ by a hair."""
    return set(itertools.product(*({round((c - reach) / step), round((c + reach) / step)} for c in p)))


def proud(thing, joins=False, rounds=5):
    faces = [f for fs in thing.nodes.values() for f in fs]
    pts = np.array([p for f in faces for p in f.pts])
    longest = float((pts.max(0) - pts.min(0)).max())
    end = float(pts[:, 0].max())
    need = min(MOST, SHARE * longest)
    least = 0.00015 * min(1.0, longest / 2) ** 2             # smaller overlaps cannot be seen
    body = _bodies(faces)
    mine = {}
    for f in faces:
        mine.setdefault(body[f.part], []).append(f)
    size = {}
    for part, fs in mine.items():
        q = np.array([p for f in fs for p in f.pts])
        size[part] = float(np.prod(np.sort(q.max(0) - q.min(0))[1:]))
    for _ in range(rounds):
        tri, own = [], []
        for f in faces:
            for t in m.triangulate(f):
                tri.append(t)
                own.append(f)
        P = np.array(tri, float)
        cross = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        area = np.linalg.norm(cross, axis=1)
        unit = cross / np.maximum(area, 1e-12)[:, None]
        names, colours = {}, np.array([0] * len(own))
        for i, f in enumerate(own):
            colours[i] = names.setdefault(f.sw, len(names))
        parts = np.array([body[f.part] for f in own])
        middle, low, high = P.mean(1), P.min(1), P.max(1)
        lift = {}
        for i in np.where(area > 1e-7)[0]:
            if joins and abs(unit[i][0]) > 0.99 and abs(abs(P[i, 0, 0]) - end) < 0.0005:
                continue                                      # where the next one joins on
            j = np.arange(i + 1, len(P))
            gap = (middle[j] - P[i, 0]) @ unit[i]
            j = j[(unit[j] @ unit[i] > 0.9985) & (colours[j] != colours[i]) & (parts[j] != parts[i]) & (np.abs(gap) < need - 1e-5)
                  & np.all(low[j] < high[i] + need, axis=1) & np.all(high[j] > low[i] - need, axis=1)]
            if not len(j):
                continue
            n = unit[i]
            if n[1] < -0.99 and P[i, 0, 1] < 0.002:
                continue
            u = np.cross(n, (0.0, 1.0, 0.0) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0))
            u /= np.linalg.norm(u)
            flat = np.stack([u, np.cross(n, u)]).T
            for k in j:
                if _shared((P[i] - P[i, 0]) @ flat, (P[k] - P[i, 0]) @ flat) < least:
                    continue
                g = float((middle[k] - P[i, 0]) @ n)          # above 0: k lies outside i
                a, b = own[i], own[k]
                outer = (b if g > 0 else a) if abs(g) > 2e-5 else (b if size[body[b.part]] <= size[body[a.part]] else a)
                if len(mine[body[outer.part]]) > MANY:
                    outer = a if outer is b else b
                    if len(mine[body[outer.part]]) > MANY:
                        continue
                    g = -abs(g)                               # it lies under a body: bring it out on top
                else:
                    g = abs(g)
                t = unit[k] if outer is b else n
                key = (body[outer.part], tuple(np.round(t, 2) + 0.0), round(float(np.dot(outer.pts[0], t)), 4))
                old = lift.get(key)
                if old is None or old[0] < need - g:
                    lift[key] = (need - g + 2e-5, t, outer)
        if not lift:
            break
        for (part, _, _), (by, t, outer) in lift.items():
            level = float(np.dot(outer.pts[0], t))
            t = tuple(float(v) for v in t)
            spots = {c for f in mine[part] if m.dot(m.newell(f.pts), t) > 0.998 * m.length(m.newell(f.pts)) for p in f.pts if abs(m.dot(p, t) - level) < 0.0004 for c in _cells(p)}
            for f in mine[part]:
                f.pts = [tuple(c + by * d for c, d in zip(p, t)) if not spots.isdisjoint(_cells(p)) else p for p in f.pts]
    return thing
