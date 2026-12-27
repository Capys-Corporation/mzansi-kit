"""Plants, rocks and a mountain, in metres."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.proud import _shared
from things.common import cm

LEAVES = set()                                                # the parts that are single leaves, petals or blades


def _leaf_part():
    part = m.new_part()
    LEAVES.add(part)
    return part


def grown(t, size=None, k=1.0):
    """Finish a plant. `settle` lifts whatever lies almost flush; among hundreds of leaves that would pull them off their
    twigs and push the core out through them. So the leaves are left out of it, and where a leaf lies almost flush with
    something of another colour it takes that colour. size: stretch it to this; k: .01 for a thing made in centimetres."""
    t.scale(k)
    if size:
        fit(t, size)
    t._stand()
    everything = t.nodes[t.name]
    t.nodes[t.name] = [f for f in everything if f.part not in LEAVES and not getattr(f, "mat", "") == "core"]
    kept = {id(f) for f in t.nodes[t.name]}
    leaves = [f for f in everything if id(f) not in kept]
    for f in leaves:
        f.mat = "main"
    if t.nodes[t.name]:
        from kit.proud import proud
        proud(t)
    faces = t.nodes[t.name] + leaves
    t.nodes[t.name] = faces
    tri, own = [], []
    for f in faces:
        for q in m.triangulate(f):
            tri.append(q)
            own.append(f)
    P = np.array(tri, float)
    longest = float((P.reshape(-1, 3).max(0) - P.reshape(-1, 3).min(0)).max())
    need, least = .0105 * min(longest, 2.0), .00004 * min(longest, 2.0) ** 2
    cross = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    area = np.linalg.norm(cross, axis=1)
    unit = cross / np.maximum(area, 1e-12)[:, None]
    middle, low, high = P.mean(1), P.min(1), P.max(1)
    parts = np.array([f.part for f in own])
    mine = {}
    for f in faces:
        mine.setdefault(f.part, []).append(f)
    pairs = []
    for i in np.where(area > 2 * least)[0]:
        j = np.arange(i + 1, len(P))
        j = j[(unit[j] @ unit[i] > .9988) & (parts[j] != parts[i]) & (np.abs((middle[j] - P[i, 0]) @ unit[i]) < need)
              & np.all(low[j] < high[i] + need, axis=1) & np.all(high[j] > low[i] - need, axis=1)]
        if len(j):
            n = unit[i]
            u = np.cross(n, (0., 1., 0.) if abs(n[1]) < .9 else (1., 0., 0.))
            u /= np.linalg.norm(u)
            flat = np.stack([u, np.cross(n, u)]).T
            pairs += [(own[i], own[q]) for q in j if _shared((P[i] - P[i, 0]) @ flat, (P[q] - P[i, 0]) @ flat) > least]
    # what lies flush together gets one colour: leaves and cores follow what may not change (a stem, a fruit)
    key = lambda f: f.part if f.part in LEAVES else -id(f)
    soft = {id(f) for f in leaves}
    up, colour, member, touching = {}, {}, {}, {}

    def top(k):
        while up.setdefault(k, k) != k:
            k = up[k]
        return k

    for f in {id(f): f for pair in pairs for f in pair}.values():
        member.setdefault(key(f), f)
        touching.setdefault(key(f), []).append(f)
        if id(f) not in soft:
            colour[key(f)] = (2, f.sw)
        elif f.part not in LEAVES:
            colour[key(f)] = (1, f.sw)
    for a, b in pairs:
        x, y = top(key(a)), top(key(b))
        if x != y:
            up[y] = x
            colour[x] = max(colour.get(x, (0, member[x].sw)), colour.get(y, (0, member[y].sw)))
    gone = set()
    green = ("leaf", "leaf_dark", "lime")
    for k, f in member.items():
        rank, sw = colour.get(top(k), (0, member[top(k)].sw))
        if id(f) not in soft or f.sw == sw:
            continue
        if f.part in LEAVES and f.sw in green and sw not in green:
            if len(mine[f.part]) <= 4:                        # no orange leaves: that one small leaf goes
                gone.add(f.part)
            for g in touching[k]:                             # of a big leaf only the flush faces change, down at its foot
                g.sw = sw
        else:
            for g in mine[f.part] if f.part in LEAVES else [f]:
                g.sw = sw
    t.nodes[t.name] = [f for f in faces if f.part not in gone]
    return t._stand()


def metres(t, size=None):
    return grown(t, size, .01)


def limb(points, radii, sw, sides=8, colour=None, helper=None, smooth=True, tone=0.0):
    """A closed tube through the points whose thickness changes: radii = r or (across, up). colour(band, side)
    paints single faces. Used for trunks, leaves, and every part of an animal."""
    part = m.new_part()
    rings = []
    u = None
    for i, p in enumerate(points):
        d = m.norm(m.sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        if u is None or helper:
            u = m.norm(m.cross(helper or ((0, 1, 0) if abs(d[1]) < .85 else (0, 0, 1)), d))
        else:                                                 # carried along the path, so the tube never twists
            u = m.norm(m.cross(m.cross(d, u), d))
        v = m.cross(d, u)
        a, b = radii[i] if isinstance(radii[i], tuple) else (radii[i], radii[i])
        rings.append([m.add(p, m.add(m.mul(u, a * math.sin(math.tau * k / sides)), m.mul(v, b * math.cos(math.tau * k / sides)))) for k in range(sides)])
    faces = []
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(sides):
            c = colour(i, k) if colour else sw
            faces.append(m.Face([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], c, tone, "main", smooth, part))
    first = colour(0, 0) if colour else sw
    last = colour(len(rings) - 2, 0) if colour else sw
    faces.append(m.Face(rings[0][::-1], first, tone, "main", smooth, part))
    faces.append(m.Face(rings[-1], last, tone, "main", smooth, part))
    return m.outward(faces)


def leaf(a, b, c, wide, sw, thick=.22, up=None):
    """A stiff leaf from a over b to the point c."""
    part = _leaf_part()
    d = m.norm(m.sub(c, a))
    side = m.norm(m.cross(d, up or ((0, 1, 0) if abs(d[1]) < .98 else (1, 0, 0))))
    top = m.norm(m.cross(side, d))
    ring = lambda p, w: [m.add(p, m.mul(side, -w)), m.add(p, m.mul(top, -w * thick * 1.4)), m.add(p, m.mul(side, w)), m.add(p, m.mul(top, w * thick))]
    r0, r1 = ring(a, wide * .7), ring(b, wide)
    fs = [r0[::-1]]
    for i in range(4):
        h = (i + 1) % 4
        fs += [[r0[i], r0[h], r1[h], r1[i]], [r1[i], r1[h], c]]
    return m.outward([m.Face(f, sw, 0.0, "main", False, part) for f in fs])


def _puff(x, y, z, rx, ry, sw, seed, subdiv=1, low="leaf_dark"):
    return m.blob((x, y, z), (rx, ry, rx * .95), sw, subdiv=subdiv, jitter=.12, seed=seed, low_sw=low, smooth=True)


# ---------------------------------------------------------------- leaves of trees and bushes
def flake(a, b, wide, sw, up=(0, 1, 0), fold=-.35, at=.42, tone=0.0):
    """The cheapest closed leaf (four triangles): a diamond from a to b, folded along its length."""
    part = _leaf_part()
    way = m.sub(b, a)
    d = m.norm(way)
    s = m.cross(d, up)
    s = m.norm(s if m.length(s) > .08 else m.cross(d, (1, 0, 0) if abs(d[0]) < .8 else (0, 0, 1)))
    mid = m.add(m.add(a, m.mul(way, at)), m.mul(m.cross(s, d), wide * fold))
    e, f = m.add(mid, m.mul(s, wide)), m.sub(mid, m.mul(s, wide))
    return m.outward([m.Face(q, sw, tone, "main", False, part) for q in ((a, b, e), (a, f, b), (a, e, f), (b, f, e))])


def foliage(balls, sws, leaves=300, long=.4, wide=.15, lean=(1, 0, 0), wild=.45, seed=1, core=None, low=-1.0, tone=0.0, fold=-.35, deep=.80):
    """A mass of leaves that hangs together: a rough dark core in every ball, set all over with folded leaves.

    balls   [(centre, (rx, ry, rz)), ...]; where they run into each other no leaves are wasted
    sws     colours from light (on top) to dark (below); ("leaf", .2) is a lighter leaf
    lean    how much a leaf points straight out, sideways away from the middle of its ball, and up (below 0: it hangs)
    wild    how untidy; low: no leaves on the underside below this (-1 .. 1); deep: size of the core in the ball"""
    rnd = random.Random(seed)
    sws = [w if isinstance(w, tuple) else (w, 0.0) for w in sws]
    core = core or sws[-1]
    core = core if isinstance(core, tuple) else (core, tone)
    out = []
    for i, (c, r) in enumerate(balls):
        ball = m.blob(c, tuple(deep * v for v in r), core[0], subdiv=0, jitter=.09, seed=seed * 31 + i)
        for f in ball:
            f.tone, f.mat = f.tone + core[1], "core"          # `grown` keeps it where it is
        out += ball
    area = [(r[0] * r[1] + r[1] * r[2] + r[0] * r[2]) for _, r in balls]
    bottom, top = min(c[1] - r[1] for c, r in balls), max(c[1] + r[1] for c, r in balls)
    for i, (c, r) in enumerate(balls):
        n = max(6, round(leaves * area[i] / sum(area)))
        for k in range(n):
            u = 1 - 2 * (k + .5) / n
            if u < low:
                continue
            a, q = k * 2.39996 + i, math.sqrt(1 - u * u)
            d = (q * math.cos(a), u, q * math.sin(a))
            skin = tuple(p + v * w for p, v, w in zip(c, d, r))
            if any(j != i and sum(((p - x) / (.9 * w)) ** 2 for p, x, w in zip(skin, *balls[j])) < 1 for j in range(len(balls))):
                continue
            n_out = m.norm(tuple(v / w for v, w in zip(d, r)))
            side = m.norm((d[0], 0, d[2]))
            way = m.norm(tuple(lean[0] * n_out[x] + lean[1] * side[x] + (lean[2] * (1 if lean[2] > 0 else min(1, 1.15 - u)) if x == 1 else 0) + rnd.uniform(-wild, wild) for x in range(3)))
            size = rnd.uniform(.75, 1.2)
            tip = m.add(skin, m.mul(way, long * size * .72))
            root = m.add(skin, m.mul(way, -long * size * .28))
            root = tuple(p + (v - p) * .48 for p, v in zip(c, root))
            h = .45 * u + .55 * (2 * (skin[1] - bottom) / (top - bottom) - 1) + rnd.uniform(-.45, .45)
            sw, own = sws[min(len(sws) - 1, max(0, int((1 - h) / 2 * len(sws))))]
            out += flake(root, tip, wide * size, sw, up=n_out, fold=fold, at=.62, tone=tone + own + rnd.uniform(-.05, .05) + .05 * h)
    return out


def bough(a, b, r0, r1, sw="bark", bend=(0, 0, 0), sides=6, steps=2, tone=0.0):
    """A branch from a to b that thins out; bend: how far its middle lies off the straight line."""
    pts, rad = [], []
    for i in range(steps + 1):
        q = i / steps
        k = 4 * q * (1 - q)
        pts.append(tuple(x + (y - x) * q + z * k for x, y, z in zip(a, b, bend)))
        rad.append(r0 + (r1 - r0) * q)
    return limb(pts, rad, sw, sides, tone=tone)


def acacia():
    """Umbrella thorn: a short trunk, a wide V of branches, and a flat roof of leaves in layers."""
    t = m.Thing("nature_acacia_a", smooth_angle=60, ao_reach=1.2, ao_strength=.30)
    t.add(limb([(0, 0, 0), (0, .25, 0), (.10, .9, .04), (0, 1.6, 0)], [.34, .24, .19, .20], "bark", 9))
    pads = []
    forks = [(-.95, 2.75, .25), (.90, 2.85, -.35), (.10, 2.95, .85), (-.05, 3.0, -.80)]
    for f in forks:
        t.add(bough((0, 1.45, 0), f, .15, .10, bend=(-.10 * f[0], -.10, -.10 * f[2]), sides=7))
    for f, ends in zip(forks, (((-2.45, 4.35, .55), (-1.75, 4.62, -.95), (-.95, 5.0, .25)), ((2.45, 4.45, -.20), (1.55, 4.68, -1.45), (1.0, 5.08, .10)),
                               ((1.45, 4.50, 1.55), (-.55, 4.62, 1.95)), ((-.35, 4.52, -1.95), (.05, 5.02, -.75)))):
        for x, y, z in ends:
            t.add(bough(f, (x * .93, y - .05, z * .93), .085, .035, bend=(.06 * x, -.12, .06 * z)))
            big = 1.0 if y < 4.9 else 1.12
            pads.append(((x, y, z), (1.02 * big, .24, .94 * big)))
    t.add(foliage(pads, ("lime", "leaf", "leaf", "leaf_dark"), 520, .38, .13, (.35, .75, .10), .30, 5, core="leaf_dark"))
    for f in t.nodes[t.name]:
        f.pts = [(x * .95, y, z * .95) for x, y, z in f.pts]
    return grown(t)


def _folds(rows, sides, sw, folds, deep, seed=1, tone=0.0):
    """A thick trunk with rounded folds running up it. rows: (radius, height); deep: depth of the folds at every row."""
    part, rings, rnd = m.new_part(), [], random.Random(seed)
    phase = [rnd.uniform(0, 6.3) for _ in range(3)]
    for (r, y), d in zip(rows, deep):
        ring = []
        for i in range(sides):
            a = math.tau * i / sides
            k = 1 + d * (abs(math.sin(folds * a / 2 + .5 * math.sin(2 * a + phase[0]))) * 1.6 - 1) + .4 * d * math.sin(3 * a + phase[1] + y * .3)
            ring.append((r * k * math.cos(a), y, r * k * math.sin(a)))
        rings.append(ring)
    fs = []
    for a, b in zip(rings, rings[1:]):
        fs += [m.Face([a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]], sw, tone, "main", True, part) for i in range(sides)]
    fs += [m.Face(rings[0][::-1], sw, tone, "main", True, part), m.Face(rings[-1], sw, tone, "main", True, part)]
    return m.outward(fs)


def baobab():
    """The upside-down tree: a huge folded trunk that runs out into thick, short, knuckled branches with small tufts."""
    t = m.Thing("nature_baobab_a", smooth_angle=60, ao_reach=1.6, ao_strength=.34)
    t.add(_folds([(2.15, 0), (1.80, .40), (1.62, 1.4), (1.60, 2.6), (1.50, 3.9), (1.32, 4.9), (.95, 5.7), (.45, 6.2), (.12, 6.4)], 36, "bark", 9,
                 [.12, .11, .10, .09, .09, .09, .08, .06, 0], tone=.16))
    rnd = random.Random(9)
    tufts = []
    for i in range(7):
        a = math.tau * i / 7 + rnd.uniform(-.16, .16)
        c, s = math.cos(a), math.sin(a)
        high = i % 2
        r, y = (2.55, 8.05) if high else (3.35, 6.95)
        end = (c * r, y, s * r)
        fork = (c * (1.45 if high else 2.0), 6.55 if high else 5.95, s * (1.45 if high else 2.0))
        t.add(limb([(c * .30, 3.9 + .6 * high, s * .30), (c * (.75 if high else 1.05), 5.45 if high else 4.95, s * (.75 if high else 1.05)), fork, (c * r * .84, y - .45, s * r * .84), end], [.60, .40, .23, .13, .05], "bark", 9, tone=.16))
        tufts.append((end, (.52, .30, .52)))
        for d, up, q in ((-.40, .45, .9), (.44, .10, .96)):
            b = a + d
            e = (math.cos(b) * r * q, y + up, math.sin(b) * r * q)
            t.add(bough(m.add(m.mul(fork, .93), (0, -.08, 0)), e, .16, .05, bend=(.10 * c, -.16, .10 * s), sides=6, steps=3, tone=.16))
            tufts.append((e, (.50, .30, .50)))
    for x, z, y in ((.55, .25, 8.75), (-.6, -.2, 8.6)):
        t.add(bough((0, 6.0, 0), (x, y, z), .30, .05, bend=(.2 * x, -.1, .4 * z), sides=7, steps=3, tone=.16))
        tufts.append(((x, y, z), (.52, .30, .52)))
    t.add(foliage(tufts, ("lime", "leaf", "leaf_dark"), 400, .40, .14, (.7, .5, .1), .4, 9))
    return grown(t)


def marula():
    """A broad, open crown on a few heavy limbs, with pale yellow fruit in it and under it."""
    t = m.Thing("nature_marula_a", smooth_angle=60, ao_reach=1.2, ao_strength=.30)
    t.add(limb([(0, 0, 0), (0, .3, 0), (.08, 1.1, .03), (0, 2.1, 0)], [.42, .32, .27, .27], "ash", 10))
    rnd = random.Random(4)
    balls, fruit = [], []
    for i in range(5):
        a = math.tau * i / 5 + .35
        c, s = math.cos(a), math.sin(a)
        fork = (c * 1.05, 3.05 + .15 * (i % 2), s * 1.05)
        t.add(bough((0, 1.95, 0), fork, .19, .12, "ash", bend=(.12 * c, -.14, .12 * s), sides=8))
        for d, r, y in ((-.36, 2.25, 4.0 + .25 * (i % 2)), (.40, 1.45, 5.05)):
            b = a + d
            end = (math.cos(b) * r, y + rnd.uniform(-.1, .1), math.sin(b) * r)
            t.add(bough(fork, end, .10, .04, "ash", bend=(.08 * c, -.10, .08 * s)))
            balls.append((end, (.95, .62, .95) if r > 2 else (1.05, .66, 1.05)))
    t.add(bough((0, 2.0, 0), (.1, 5.0, 0), .16, .05, "ash"))
    balls.append(((.05, 5.45, 0), (1.05, .55, 1.05)))
    t.add(foliage(balls, ("lime", "leaf", "leaf", "leaf_dark"), 520, .52, .17, (.7, .45, .05), .4, 4))
    for i, (c, r) in enumerate(balls):                        # marulas hang in small bunches under the leaves
        a = math.atan2(c[2], c[0]) + rnd.uniform(-.5, .5)
        t.add(m.bar(c, (c[0] + r[0] * .74 * math.cos(a + .15), c[1] - r[1] * .60, c[2] + r[2] * .74 * math.sin(a + .15)), .018, "ash"))
        for k in range(3):
            fruit.append((c[0] + r[0] * .74 * math.cos(a + .15 * k), c[1] - r[1] * (.52 + .12 * (k % 2)), c[2] + r[2] * .74 * math.sin(a + .15 * k)))
    for i in range(14):
        a, r = i * 2.4, rnd.uniform(.8, 2.4)
        fruit.append((r * math.cos(a), .085, r * .9 * math.sin(a)))
    for f in fruit:
        t.add(m.blob(f, (.105, .10, .105), "reflect", subdiv=0, smooth=True, jitter=.01, seed=3))
    return grown(t)


def bluegum():
    """Tall, pale and open: grey-green leaves that hang in loose bunches, bark that peels off in long strips."""
    t = m.Thing("nature_bluegum_a", smooth_angle=60, ao_reach=1.4, ao_strength=.30)
    stem = [(0, 0, 0), (0, .5, 0), (.10, 2.6, 0), (-.05, 5.4, .10), (.14, 8.4, 0), (.08, 11.6, .05)]
    def at(y):
        for a, b in zip(stem, stem[1:]):
            if a[1] <= y <= b[1]:
                q = (y - a[1]) / (b[1] - a[1])
                return tuple(u + (v - u) * q for u, v in zip(a, b))
    fine = [at(y) for y in (0, .4, .9, 1.4, 1.9, 2.4, 3.0, 3.6, 4.4, 5.4, 6.8, 8.4, 10, 11.6)]
    sock = [3, 5, 4, 2, 3, 6, 4, 3, 5, 7, 4, 2]                # how far up the rough old bark still sits, side by side
    t.add(limb(fine, [.46, .37, .33, .31, .30, .285, .27, .255, .24, .22, .18, .14, .09, .04], "cream", 12,
               colour=lambda i, k: "bark" if i < sock[k] else ("mortar" if (i * 7 + k * 5) % 11 < 2 else "cream"), tone=.04))
    for y, a, long in ((3.1, .6, 1.0), (4.0, 2.7, 1.3), (3.5, 4.4, .9), (5.2, 5.6, 1.1), (2.4, 3.6, .8)):   # strips of bark, loose at the bottom
        p, c, s = at(y), math.cos(a), math.sin(a)
        r = .25
        t.add(leaf((p[0] + c * r * .8, y, p[2] + s * r * .8), (p[0] + c * (r + .07), y - long * .6, p[2] + s * (r + .07)), (p[0] + c * (r + .20), y - long, p[2] + s * (r + .20)), .055, "wood", .3, up=(c, 0, s)))
    balls = []
    for a, r, y, low, k in ((.3, 2.0, 6.5, 4.9, .95), (2.5, 1.75, 7.3, 5.3, 1.0), (4.4, 1.9, 6.9, 5.0, .9), (1.3, 1.55, 8.7, 6.6, 1.0), (3.5, 1.5, 9.1, 7.0, .95),
                            (5.6, 1.7, 8.9, 6.8, 1.0), (.2, 1.0, 10.6, 8.6, .95), (2.3, 1.05, 10.9, 8.9, .9), (4.4, .95, 10.7, 8.9, .9)):
        end = (r * math.cos(a), y, r * math.sin(a))
        t.add(bough(at(low), end, .11 - .005 * low, .035, "cream", bend=(.22 * math.cos(a), -.18, .22 * math.sin(a)), sides=7, steps=3, tone=.04))
        balls.append(((end[0], y + .15, end[2]), (k * .92, .62 * k, k * .92)))
        b = a + 1.0
        balls.append(((end[0] + .75 * math.cos(b), y - .25, end[2] + .75 * math.sin(b)), (k * .66, .44 * k, k * .66)))
    balls.append(((.08, 12.3, .05), (.85, .62, .85)))
    t.add(foliage(balls, (("leaf_dark", .30), ("tank_rib", .22), ("leaf_dark", .24), ("leaf_dark", .10)), 720, .75, .12, (.55, .30, -.80), .35, 6, core=("leaf_dark", .10), deep=.76))
    return grown(t, (5.76, 13.24, 5.36))


def willow():
    """A weeping willow: every twig starts on the dome, runs over it and then falls straight, nearly to the ground."""
    t = m.Thing("nature_willow_a", smooth_angle=60, ao_reach=1.2, ao_strength=.26)
    t.add(limb([(0, 0, 0), (0, .3, 0), (.16, 1.2, 0), (0, 2.4, .05)], [.44, .33, .27, .26], "bark", 10))
    rnd = random.Random(4)
    dome, mid = (2.50, 1.50, 2.55), (0, 4.42, 0)
    t.add(m.blob((0, 4.72, 0), (1.92, .86, 1.95), "leaf_dark", subdiv=1, jitter=.07, seed=2))
    for f in t.nodes[t.name][-80:]:
        f.mat, f.tone = "core", f.tone - .06
    for i in range(6):
        a = math.tau * i / 6 + .2
        t.add(bough((0, 2.2 + .1 * (i % 3), .05), (math.cos(a) * 1.5, 4.4, math.sin(a) * 1.5), .15, .05, bend=(-.05 * math.cos(a), .25, -.05 * math.sin(a)), steps=3))
    many = 104
    for i in range(many):
        u = .985 - .97 * i / many
        a = i * 2.39996 + rnd.uniform(-.1, .1)
        c, s = math.cos(a), math.sin(a)
        fat = rnd.uniform(.94, 1.05) + .05 * math.sin(5 * a) - (.30 if i % 6 == 5 else 0)
        low = rnd.uniform(.45, 1.5) + (1.0 if i % 6 == 5 else 0) + (.7 if i % 4 == 3 else 0)
        start = math.acos(u)
        arc = (math.pi / 2 - start) * 2.10
        full = arc + mid[1] - low
        def line(d):
            if d < arc:
                q = start + d / 2.10
                return (c * dome[0] * fat * math.sin(q), mid[1] + dome[1] * fat * math.cos(q), s * dome[2] * fat * math.sin(q))
            return (c * dome[0] * fat, mid[1] - (d - arc), s * dome[2] * fat)
        p = m.add(mid, m.mul(m.sub(line(0), mid), .5))
        n = max(4, round(full / .46))
        for k in range(n):                                    # narrow leaves, each growing from the middle of the last one
            turn = 1 if k % 2 else -1
            d = full * min(1.04, (k + 1.75) / n)
            e = line(d)
            w = .10 * turn
            e = (e[0] - s * w + .03 * c, e[1], e[2] + c * w + .03 * s)
            over = d < arc + .2
            t.add(flake(p, e, .105 if over else .066, (("lime", -.02), ("leaf", .10), ("leaf", 0), ("leaf", .05), ("leaf_dark", .06))[(i * 2 + k // 3) % 5][0], up=(c * .9, .8 if over else .1, s * .9), at=.5,
                        tone=(-.02, .10, 0, .05, .06)[(i * 2 + k // 3) % 5] - (.10 if i % 6 == 5 else 0)))
            p = m.mul(m.add(p, e), .5)
    for i in range(90):                                       # the leaves on top, combed outwards
        u = 1 - .62 * (i + .5) / 90
        a, q = i * 2.39996 + .7, math.sqrt(1 - u * u)
        d = (q * math.cos(a), u, q * math.sin(a))
        e = tuple(c + v * w for c, v, w in zip(mid, d, dome))
        side = m.norm((d[0], -.5 * (1 - u) - .02, d[2]))
        t.add(flake(m.add(mid, m.mul(m.sub(e, mid), .71)), m.add(m.add(mid, m.mul(m.sub(e, mid), .97)), m.mul(side, .62)), .13, ("leaf", "lime", "leaf")[i % 3], up=d, at=.62, tone=(.06, -.04, .0)[i % 3]))
    return grown(t)


def aloe():
    """An aloe in winter: a rosette of thick grey-green leaves and candles of small tubes that hang down when they open."""
    t = cm("nature_aloe_a", 40, .4)
    rnd = random.Random(7)
    t.add(m.lathe([(0, 0), (9, 0), (8, 12), (5, 24), (0, 27)], 8, "thatch", exact=True))
    for ring, (count, out, up, wide) in enumerate(((11, 58, 22, 8), (9, 44, 42, 7.5), (6, 22, 52, 6))):
        for i in range(count):
            a = math.tau * i / count + ring * .3
            c, s = math.cos(a), math.sin(a)
            o, h = out * rnd.uniform(.9, 1.08), up * rnd.uniform(.9, 1.1)
            t.add(leaf((c * 5, 4 + ring * 6, s * 5), (c * o * .55, 8 + h * .75, s * o * .55), (c * o, 6 + h + ring * 6, s * o), wide, ("tank_rib", "leaf", "tank_rib")[i % 3], .30))
    for x, z, h in ((0, 0, 116), (-10, 5, 94), (9, -6, 101)):  # the candles: open below, still red buds on top
        t.add(m.tube((x * .3, 18, z * .3), (x, h - 28, z), 1.5, "bark", segments=6, r1=1.3), m.tube((x, h - 30, z), (x, h - 1, z), 1.9, "brick", segments=6, r1=.5))
        n = 58
        for i in range(n):
            q = (i + .5) / n
            a, y = i * 2.39996, h - 33 + 32 * q
            c, s = math.cos(a), math.sin(a)
            far, fall = 7.0 * (1 - q) ** .55 + 1.0, 6.4 * (1 - q) - 2.2
            sw = "lamp_amber" if q < .16 else ("orange" if q < .52 else ("lamp_red" if q < .80 else "red"))
            t.add(flake((x + c * .15, y + 1.2 - 1.6 * q, z + s * .15), (x + c * far, y - fall, z + s * far), 1.35, sw, at=.6, fold=-.8, tone=rnd.uniform(-.05, .05)))
    return metres(t)


def protea():
    """A king protea bush: leathery leaves on red stalks all the way up, and wide bowls of pointed bracts round a woolly dome."""
    t = cm("nature_protea_king_a", 60, .4)
    rnd = random.Random(5)
    heads = ((0, 1, 84, 1.0, 26), (-26, -5, 60, .74, 34), (25, -6, 56, .64, 20))
    stems = []
    for x, z, h, k, tip in heads:
        path = [(x * .15, 0, z * .15), (x * .75, h * .5, z * .75), (x, h - 9 * k, z - 2 * k), (x, h - 2 * k, z)]
        t.add(limb(path, [2.2, 1.8, 1.7 * k + .3, 2.6 * k], "wood_dark", 8))
        stems.append((path, h - 12 * k, 1.0))
        g = m.lathe([(0, -6), (3.6, -5), (6.4, -1), (7.2, 4), (6.4, 9), (4, 12.6), (0, 14)], 12, "sign_white", colours=["maroon", "pink", "peach", "cream", "sign_white", "peach"])
        for ring, (n, r, up, base, wide) in enumerate(((13, 19, 9, -2, 3.4), (13, 17, 15, -1, 3.4), (12, 13.6, 18.6, 0, 3.0), (11, 10.6, 19.4, 1, 2.4))):
            for i in range(n):
                a = math.tau * (i + .5 * (ring % 2)) / n
                c, s = math.cos(a), math.sin(a)
                g += leaf((c * 4, base - 3, s * 4), (c * r * .74, base + up * .42, s * r * .74), (c * r, base + up, s * r), wide, ("red", "pink", "pink", "peach")[ring], .22)
        for f in g:
            f.pts = [tuple(q * k for q in p) for p in f.pts]
        t.add(m.move(m.rotate(g, "x", tip), x, h, z))
    for x, z, h in ((-13, 9, 44), (15, 9, 40), (-12, -13, 50), (13, -13, 47), (0, 14, 34)):     # young shoots without a flower
        path = [(x * .2, 0, z * .2), (x * .75, h * .55, z * .75), (x, h, z)]
        t.add(limb(path, [1.6, 1.3, .8], "wood_dark", 6))
        stems.append((path, h, .95))
    for k, (path, top, big) in enumerate(stems):
        n = max(9, round(top / 3.6))
        for i in range(n):
            y = 5 + (top - 5) * (i + .5) / n
            j = next(q for q in range(len(path) - 1) if path[q + 1][1] >= y)
            u = (y - path[j][1]) / (path[j + 1][1] - path[j][1])
            p = m.add(path[j], m.mul(m.sub(path[j + 1], path[j]), u))
            a = i * 2.39996 + k * 1.3
            c, s = math.cos(a), math.sin(a) * .82
            far = 14.5 * big * rnd.uniform(.85, 1.1)
            tip = (p[0] + c * far, y + 9.5, p[2] + s * far)
            if any(m.length(m.sub(tip, (hx, hh + 7 * hk, hz + 4 * hk))) < 17 * hk and hx != path[-1][0] for hx, hz, hh, hk, _ in heads):
                continue
            stalk = (p[0] + c * far * .30, y + 2.6, p[2] + s * far * .30)
            stem = m.bar(p, m.add(stalk, (c, .4, s)), .55, "brick")
            LEAVES.add(stem[0].part)
            t.add(stem)
            t.add(leaf(stalk, (p[0] + c * far * .66, y + 6.8, p[2] + s * far * .66), tip, 4.0 * big, ("leaf_dark", "leaf", "leaf_dark")[i % 3], .16))
    return metres(t)


def fynbos():
    """Three kinds in one clump: feathery reeds, a pincushion and heath bells."""
    t = cm("nature_fynbos_a", 60, .5)
    rnd = random.Random(4)
    for i in range(90):                                       # the leafy heart
        a, r = i * 2.4, 34 * math.sqrt((i + .4) / 90)
        c, s = math.cos(a), math.sin(a)
        h = 46 - .5 * r + rnd.uniform(-7, 8)
        t.add(_on_ground(leaf((c * r * .35, 0, s * r * .35), (c * r * .8, h * .6, s * r * .8), (c * r * 1.15, h, s * r * 1.15), 2.6, ("leaf_dark", "leaf", "teal", "leaf")[i % 4], .35)))
    for i in range(15):                                       # reeds
        a, r = i * 2.4 + 1.25, 6 + 1.3 * i
        c, s = math.cos(a), math.sin(a)
        h = rnd.uniform(62, 82)
        t.add(_on_ground(m.tube((c * r * .5, -.3, s * r * .5), (c * r, h, s * r), .5, "ochre", segments=5)), leaf((c * r, h - 1, s * r), (c * r * 1.02, h + 3, s * r * 1.02), (c * r * 1.1, h + 9, s * r * 1.1), 1.5, "wood", .8))
    for x, z, h in ((-15, 15, 50), (14, 19, 45), (3, -4, 60), (-22, -8, 48), (22, -4, 50)):
        t.add(_on_ground(m.tube((x * .4, -.4, z * .4), (x, h, z), .9, "leaf", segments=7)), m.blob((x, h + 2, z), (3.4, 3, 3.4), "red", subdiv=1, smooth=True))
        for i in range(26):                                   # a pincushion: long pins bent at the tip
            u = 1 - 1.15 * (i + .5) / 26
            q, a = math.sqrt(1 - u * u), i * 2.4
            d = (q * math.cos(a), u, q * math.sin(a))
            t.add(m.tube(m.add((x, h + 2, z), m.mul(d, 2)), m.add((x, h + 3, z), m.mul(d, 8)), .34, "orange", segments=3, r1=.5))
    for i in range(16):                                       # heath bells along a twig
        a, r = i * 2.4 + .7, 24 + rnd.uniform(-3, 12)
        x, z, h = r * math.cos(a), r * math.sin(a), rnd.uniform(38, 56)
        t.add(_on_ground(m.tube((x * .5, -.3, z * .5), (x, h, z), .5, "leaf_dark", segments=4)))
        for k in range(5):
            b, y = k * 2.4, h - 3.6 * k
            q = .5 + .5 * y / h                               # where the twig is at this height
            t.add(m.lathe([(0, y - 3), (1.5, y - 2.4), (1.1, y), (0, y + .6)], 6, ("pink", "purple", "sign_white")[i % 3], at=(x * q + 1.2 * math.cos(b), 0, z * q + 1.2 * math.sin(b)), exact=True))
    return metres(t)


def strelitzia():
    t = cm("nature_strelitzia_a", 40, .4)
    rnd = random.Random(21)
    for i in range(13):
        a = i * 2.4
        c, s = math.cos(a), math.sin(a)
        h, o = rnd.uniform(72, 112), rnd.uniform(18, 40)
        mid = (c * o * .55, h * .62, s * o * .55)
        t.add(limb([(c * 5, 0, s * 5), mid], [1.6, 1.2], "leaf_dark", 5))
        t.add(leaf(m.mul(mid, .97), (c * o * .85, h * .84, s * o * .85), (c * o * 1.25, h, s * o * 1.25), 9.5, ("leaf_dark", "leaf")[i % 2], .16))
    for x, z, h, turn in ((-8, 20, 112, 20), (17, 13, 98, -35), (4, -16, 122, 150)):
        t.add(limb([(x * .62, 0, z * .62), (x, h, z)], [1.5, 1.2], "leaf", 5))
        head = limb([(-3, 0, 0), (8, 2.4, 0), (22, 3.4, 0)], [(2.4, 2.6), (2.2, 2.2), (.3, .3)], "maroon", 5)
        for ang, sw in ((52, "orange"), (74, "orange"), (100, "orange")):
            q = math.radians(ang)
            head += leaf((3, 2, 0), (3 + 10 * math.cos(q), 2 + 10 * math.sin(q), 0), (3 + 19 * math.cos(q), 2 + 19 * math.sin(q), 0), 2.4, sw, .4, up=(0, 0, 1))
        head += leaf((4, 2, 0), (13, 7, 0), (23, 11, 0), 1.6, "blue", .6, up=(0, 0, 1))
        t.add(m.move(m.rotate(head, "y", turn), x, h, z))
    return metres(t)


def prickly_pear():
    t = cm("nature_prickly_pear_a", 50, .4)

    def pad(x, y, z, r, turn, lean, seed):
        out = m.prism([(r * .78 * math.sin(math.tau * i / 10), r + r * math.cos(math.tau * i / 10)) for i in range(10)], -4, 4, ("leaf", "leaf_dark")[seed % 2], bevel=1.6)
        if seed > 2:
            for k in (-1, 0, 1):
                out += m.blob((k * r * .42, 2 * r - abs(k) * r * .19 + 1.6, 0), (3.6, 5.4, 3.6), ("red", "orange", "pink")[(seed + k) % 3], subdiv=0)
        return m.move(m.rotate(m.rotate(out, "z", lean), "y", turn), x, y, z)

    def edge(x, y, z, r, turn, lean, far=1.9):
        """A point just inside the rim at the top of a pad."""
        a, b = math.radians(lean), math.radians(turn)
        return x - far * r * math.sin(a) * math.cos(b), y + far * r * math.cos(a), z + far * r * math.sin(a) * math.sin(b)

    pads = ((0, -4, 0, 27, 0, 4), (-20, -4, 8, 22, 26, 22), (20, -4, -6, 23, -20, -24), (-6, 44, 0, 22, 25, 16), (12, 42, 3, 21, -20, -22),
                (-36, 34, 8, 18, 38, 24), (38, 34, -10, 19, -28, -20), (-14, 80, 2, 17, 10, 8), (26, 74, 6, 16, -35, -18))
    for i, p in enumerate(pads):
        if i in (5, 6):                                       # the outer two grow from the tops of the outer two below
            p = edge(*pads[i - 4], far=1.8) + p[3:]
        t.add(_on_ground(pad(*p, i)))
    return metres(t)


def blade(points, wides, sw, thick=.18, up=(0, 1, 0), tone=0.0):
    """A long arching leaf with a keel: closed, three-sided, pointed at the end. wides: half width at every point but the last."""
    part, last = _leaf_part(), (1.0, 0.0, 0.0)
    rings = []
    for i, w in enumerate(wides):
        d = m.norm(m.sub(points[i + 1], points[max(0, i - 1)]))
        s = m.cross(d, up)
        last = s = m.norm(s) if m.length(s) > .05 else last
        n = m.cross(s, d)
        p = points[i]
        rings.append((m.add(p, m.mul(s, w)), m.sub(p, m.mul(s, w)), m.add(p, m.mul(n, -w * thick * 2))))
    fs = [rings[0][::-1]]
    for a, b in zip(rings, rings[1:]):
        for i in range(3):
            j = (i + 1) % 3
            fs += [(a[i], a[j], b[j]), (a[i], b[j], b[i])]
    a = rings[-1]
    fs += [(a[i], a[(i + 1) % 3], points[-1]) for i in range(3)]
    return m.outward([m.Face(f, sw, tone, "main", False, part) for f in fs])


def sugarcane():
    """A stool of sugar cane: thick stems with a ring every hand's breadth, dry leaves hanging low, a full green top."""
    t = m.Thing("nature_sugarcane_a", smooth_angle=50, ao_reach=.5, ao_strength=.30)
    rnd = random.Random(3)
    for i in range(12):
        a, r = i * 2.4, .40 * math.sqrt((i + .3) / 12)
        x, z = r * math.cos(a), r * math.sin(a)
        h, dx, dz = rnd.uniform(1.45, 1.85), rnd.uniform(-.14, .14) + .25 * x, rnd.uniform(-.14, .14) + .25 * z
        at = lambda y: (x + dx * (y / h) ** 1.5, y, z + dz * (y / h) ** 1.5)
        pts, rad = [(x, 0, z)], [.033]
        joints = 8
        for k in range(1, joints + 1):                        # a joint: the stem swells into a pale ring
            y = h * k / joints
            pts += [at(y - .016), at(y + .012)]
            rad += [.031, .037]
        pts, rad = pts[:-1], rad[:-1]
        t.add(limb(pts, rad, "lime", 6, colour=lambda b, k, i=i: "mortar" if b % 2 else ("lime", "lime", "thatch")[i % 3], helper=(0, 0, 1), tone=-.10))
        for k in range(3):                                    # dry leaves
            b = a + k * 2.2 + 1
            y = h * (.42 + .13 * k)
            c, s = math.cos(b), math.sin(b)
            p = at(y)
            t.add(blade([p, (p[0] + c * .12, y + .06, p[2] + s * .12), (p[0] + c * .22, y - .28, p[2] + s * .22), (p[0] + c * .20, y - .62, p[2] + s * .20)], [.020, .026, .020], ("sand", "thatch")[k % 2], up=(c * .7, .7, s * .7)))
        for k in range(8):                                    # the green top, a fan that arches over
            b = a + k * 2.39996
            c, s = math.cos(b), math.sin(b)
            y = h * (.80 + .20 * k / 7) - .02
            long, rise = rnd.uniform(.58, .74) * (1 - .05 * k), .34 + .06 * k
            p = at(y)
            t.add(blade([p, (p[0] + c * long * .35, y + rise * .85, p[2] + s * long * .35), (p[0] + c * long * .80, y + rise, p[2] + s * long * .80), (p[0] + c * long * 1.22, y + rise - .42, p[2] + s * long * 1.22)],
                        [.020, .036, .030], ("leaf", "leaf", "lime", "leaf_dark")[(k + i) % 4]))
    return grown(t)


def mealie_plants():
    t = m.Thing("nature_mealie_plants_a", smooth_angle=50, ao_reach=.5, ao_strength=.30)
    rnd = random.Random(9)
    for i in range(6):                                        # a piece of a row: two lines of three, 40 cm apart
        x, z = -.44 + .44 * (i % 3), -.35 + .70 * (i // 3)
        h = rnd.uniform(1.85, 2.15)
        t.add(m.tube((x, 0, z), (x, h, z), .026, "leaf", segments=5, r1=.003))
        for k in range(6):
            b = (0 if k % 2 else math.pi) + rnd.uniform(-.5, .5) + i
            c, s = math.cos(b), math.sin(b)
            y = .30 + k * .22
            t.add(leaf((x, y, z), (x + c * .30, y + .33, z + s * .30), (x + c * .62, y + .10, z + s * .62), .045, ("leaf", "leaf_dark", "lime")[k % 3], .3))
        b = i * 2.0
        c, s = math.cos(b), math.sin(b)
        cob = ((x + c * .03, .92, z + s * .03), (x + c * .10, 1.06, z + s * .10), (x + c * .13, 1.20, z + s * .13))
        t.add(limb(cob, [.030, .046, .012], "lime", 6))
        t.add(m.blob((x + c * .137, 1.225, z + s * .137), (.022, .035, .022), "wood", subdiv=0))
        for k in range(4):                                    # the plume on top
            d = math.tau * k / 4 + i
            t.add(m.tube((x, h - .03, z), (x + .15 * math.cos(d), h + .19, z + .15 * math.sin(d)), .010, "sand", segments=3))
    return grown(t)


def grass():
    """Red grass of the Highveld: thin blades that arch over, and light, feathery heads that nod on thin stalks."""
    t = cm("nature_grass_tuft_a", 40, .4)
    rnd = random.Random(12)
    for i in range(58):
        a, r = i * 2.39996, 4.6 * math.sqrt(i / 58)
        c, s = math.cos(a), math.sin(a)
        o, h = rnd.uniform(12, 29) * (.45 + .7 * i / 58), rnd.uniform(24, 47) - 9 * i / 58
        t.add(_on_ground(blade([(c * r, 0, s * r), (c * (r + o * .30), h * .72, s * (r + o * .30)), (c * (r + o * .72), h, s * (r + o * .72)), (c * (r + o * 1.15), h - o * rnd.uniform(.05, .42), s * (r + o * 1.15))],
                               [.8, .75, .5], ("sand", "thatch", "lime", "sand", "ochre", "leaf")[i % 6], .4, tone=rnd.uniform(-.06, .06))))
    for i in range(11):
        a, r = i * 2.39996 + .8, .6 + .32 * i
        c, s = math.cos(a), math.sin(a)
        h, o = rnd.uniform(50, 62), rnd.uniform(9, 20)
        top = (c * (r + o), h, s * (r + o))
        t.add(limb([(c * r, .1, s * r), (c * (r + o * .35), h * .6, s * (r + o * .35)), top], [.42, .36, .26], "sand", 3))
        nod = m.norm((c * .75, .75, s * .75))
        end = m.add(top, m.mul(nod, 8.5))
        t.add(m.tube(top, end, .24, "wood", segments=3, exact=True))
        for k in range(9):                                    # spikelets, looser towards the tip
            q = k / 8
            b = k * 2.39996
            p = m.add(top, m.mul(m.sub(end, top), q))
            t.add(flake(p, m.add(p, (nod[0] * 3.6 + 1.7 * math.cos(b), 3.0 - 1.2 * q, nod[2] * 3.6 + 1.7 * math.sin(b))), .85 - .2 * q, ("brick_light", "wood", "skin_warm")[k % 3], fold=-.6))
    return metres(t, (.539, .693, .528))


def _on_ground(faces):
    """Nothing below the ground, so that whatever stands beside it stands on it too."""
    for f in faces:
        f.pts = [(x, max(0.0, y), z) for x, y, z in f.pts]
    return faces


def termites():
    t = m.Thing("nature_termite_mound_a", smooth_angle=45, ao_reach=.6, ao_strength=.34)
    for x, z, r, h, seed in ((0, 0, .55, 1.65, 1), (.42, .16, .36, .95, 2), (-.42, -.10, .32, .78, 3), (.05, .42, .30, .50, 4)):
        rnd = random.Random(seed)
        rows = [(0, 0), (r * 1.25, 0), (r, h * .16), (r * .82, h * .42), (r * .52, h * .70), (r * .30, h * .92), (0, h)]
        mound = m.lathe(rows, 11, "brick_light", at=(x, 0, z), smooth=True, exact=True)
        push = {}
        for f in mound:
            f.pts = [push.setdefault(m_key(p), (p[0] + rnd.uniform(-.055, .055) * r * (p[1] > .01), p[1], p[2] + rnd.uniform(-.055, .055) * r * (p[1] > .01))) for p in f.pts]
        t.add(mound)
    for i, (x, z) in enumerate(((.85, .35), (-.78, .30), (-.60, -.55), (.62, -.45))):
        for k in range(3):
            a = k * 2.1 + i
            t.add(_on_ground(leaf((x, 0, z), (x + .05 * math.cos(a), .20, z + .05 * math.sin(a)), (x + .16 * math.cos(a), .36, z + .16 * math.sin(a)), .022, ("thatch", "sand")[k % 2], .4)))
    return grown(t)


def m_key(p):
    return tuple(round(c, 5) for c in p)


def _clip(polys, n, d):
    """A convex solid (list of outlines) cut by the plane n . p = d; what lies beyond it goes."""
    out, edge = [], []
    for poly in polys:
        far = [m.dot(p, n) - d for p in poly]
        new = []
        for i, p in enumerate(poly):
            j = (i + 1) % len(poly)
            if far[i] <= 1e-9:
                new.append(p)
            if (far[i] <= 1e-9) != (far[j] <= 1e-9):
                (a, fa), (b, fb) = sorted(((p, far[i]), (poly[j], far[j])))
                x = m.add(a, m.mul(m.sub(b, a), fa / (fa - fb)))
                new.append(x)
                edge.append(x)
        if len(new) > 2:
            out.append(new)
    if edge:
        c, u = m.centroid(edge), m.norm(m.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
        v = m.cross(n, u)
        ring = []
        for x in sorted(edge, key=lambda x: math.atan2(m.dot(m.sub(x, c), v), m.dot(m.sub(x, c), u))):
            if not ring or m.length(m.sub(x, ring[-1])) > 1e-7:
                ring.append(x)
        if len(ring) > 2 and m.length(m.sub(ring[0], ring[-1])) < 1e-7:
            ring.pop()
        if len(ring) > 2:
            out.append(ring)
    return out


def stone(centre, radii, sws, planes=20, seed=1, rough=.16, crack=None, turn=0.0, dark="interior", floor=0.0):
    """Rock with flat faces and sharp edges, cut out of a block by many planes.

    sws     colours, picked face by face; the last one for the undersides
    rough   0: rounded like a river stone; .3: a broken block
    crack   (normal, where, half width): the stone is split there, with darkness in the gap
    turn    degrees about y; floor: everything lower is cut off flat"""
    rnd = random.Random(seed)
    at = lambda i, j, k: (1.3 * i, 1.3 * j, 1.3 * k)
    block = [[at(*q) for q in face] for face in (((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
                                                 ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), ((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)))]
    for i in range(planes):
        u = 1 - 2 * (i + .5) / planes
        a = i * 2.39996 + seed + rnd.uniform(-.3, .3)
        q = math.sqrt(1 - u * u)
        n = m.norm((q * math.cos(a) + rnd.uniform(-.15, .15), u + rnd.uniform(-.15, .15), q * math.sin(a) + rnd.uniform(-.15, .15)))
        block = _clip(block, n, 1 - rnd.uniform(0, rough))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def finish(polys, colours, k=1.0):
        joined, part, fs = [], m.new_part(), []
        def same(p):                                          # corners that nearly meet become one, so no slivers are left
            for q in joined:
                if m.length(m.sub(p, q)) < .07:
                    return q
            joined.append(p)
            return p
        for poly in polys:
            ring = []
            for p in map(same, poly):
                if p not in ring:
                    ring.append(p)
            if len(ring) < 3:
                continue
            pts = [m.mul((p[0] * radii[0], p[1] * radii[1], p[2] * radii[2]), k) for p in ring]
            pts = [m.add(centre, (x * c + z * s, y, z * c - x * s)) for x, y, z in pts]
            up = m.norm(m.newell(pts))[1]
            sw = colours[-1] if up < -.35 else colours[rnd.randrange(max(1, len(colours) - 1))]
            tone = rnd.uniform(-.05, .05)
            fs += [m.Face([pts[0], pts[i], pts[i + 1]], sw, tone, "main", False, part) for i in range(1, len(pts) - 1)]
        for f in fs:
            f.pts = [(x, max(floor, y), z) for x, y, z in f.pts]
        return m.outward([f for f in fs if m.length(m.newell(f.pts)) > 1e-9 * max(radii) ** 2])

    if not crack:
        return finish(block, sws)
    n, d, gap = m.norm(crack[0]), crack[1], crack[2]
    return finish(_clip(block, n, d - gap), sws) + finish(_clip(block, m.mul(n, -1), -d - gap), sws) + finish(block, [dark], .86)


def fit(t, size):
    """The whole thing stretched a little to exactly this size."""
    pts = [p for f in t.nodes[t.name] for p in f.pts]
    k = [w / (max(p[i] for p in pts) - min(p[i] for p in pts)) for i, w in enumerate(size)]
    for f in t.nodes[t.name]:
        f.pts = [tuple(c * q for c, q in zip(p, k)) for p in f.pts]
    return t


def rocks():
    """A group of broken grey rocks, one split by frost, with grass between them."""
    t = m.Thing("nature_rocks_a", smooth_angle=20, ao_reach=.6, ao_strength=.36)
    grey, dark, warm = ("concrete", "concrete", "mortar", "concrete_dark"), ("concrete_dark", "ash", "concrete_dark", "bark"), ("ash", "concrete", "ash", "concrete_dark")
    for x, z, rx, ry, rz, sws, n, seed, crack, turn in ((-.05, -.18, .84, .78, .70, grey, 22, 21, ((1, .22, .25), .22, .022), 14), (.90, .16, .50, .44, .44, dark, 18, 5, None, 40), (-.90, .16, .48, .36, .46, warm, 18, 8, None, -20),
                                                        (.34, .68, .30, .20, .26, grey, 15, 12, None, 70), (-.36, .74, .22, .15, .20, dark, 14, 31, None, 10), (-.98, -.42, .24, .19, .22, dark, 14, 17, None, 33), (.74, .76, .13, .09, .12, warm, 12, 3, None, 0)):
        t.add(stone((x, ry * .62, z), (rx, ry, rz), sws, n, seed, .20, crack, turn))
    for i, (x, z) in enumerate(((-.62, .62), (.62, .52), (1.22, -.28), (-.52, -.72), (.12, .92), (-1.26, .52))):
        for k in range(6):
            b = k * 2.1 + i
            o, h = .07 + .02 * (k % 3), .30 - .035 * k
            t.add(_on_ground(blade([(x, 0, z), (x + o * .5 * math.cos(b), h * .62, z + o * .5 * math.sin(b)), (x + o * 1.7 * math.cos(b), h, z + o * 1.7 * math.sin(b))], [.013, .012], ("leaf", "thatch", "lime")[(k + i) % 3], .4)))
    return grown(t, (2.75, 1.09, 1.93))


def mountain():
    """A flat-topped mountain for the far end of a scene, 120 m wide: scale it up as far as you need.
    Upright cliffs in layers, cut by gullies, stand on long green slopes; the top is a level field of rock and bush."""
    t = m.Thing("nature_mountain_flat_a", smooth_angle=38, ao_reach=10.0, ao_strength=.36)
    rnd = random.Random(12)
    n, rows = 92, []
    where = [(.16, 1.0), (.27, .45), (.335, .7), (.44, .5), (.53, .75), (.62, .55), (.70, .8), (.77, 1.0), (.845, .6), (.93, .55), (.045, .55)]   # gullies: place round the mountain, depth
    gully = [sum(deep * max(0.0, 1 - abs(((i / n - at + .5) % 1) - .5) / .021) for at, deep in where) for i in range(n)]
    column = [rnd.uniform(-1, 1) for _ in range(n)]
    # height, half width, how far to the front, how far to the back (a longer, greener slope), how round, gully, roughness
    plan = ((0, 60.0, 23.6, 32.0, 1.0, .5, .25), (2.6, 53.5, 20.4, 28.6, .95, 1.1, .3), (6.2, 47.6, 17.6, 24.6, .88, 1.6, .35), (10.0, 42.8, 15.4, 20.8, .80, 2.0, .4), (13.6, 39.4, 13.8, 17.4, .74, 2.3, .4),
            (14.6, 38.4, 13.2, 16.6, .72, 2.6, .45), (19.4, 37.6, 12.6, 13.0, .70, 2.9, .45), (20.1, 36.7, 11.9, 12.2, .70, 2.7, .45), (24.6, 36.1, 11.4, 10.6, .68, 2.7, .45), (25.2, 35.3, 10.8, 9.9, .68, 2.4, .4),
            (28.0, 34.8, 10.4, 9.4, .68, 2.1, .35), (28.9, 33.6, 9.5, 8.4, .68, 1.7, .3))
    for y, hx, front, behind, e, cut, wild in plan:
        row = []
        for i in range(n):
            a = math.tau * i / n
            c, s = math.cos(a), math.sin(a)
            hz = front if s > 0 else behind
            x, z = hx * math.copysign(abs(c) ** e, c), hz * math.copysign(abs(s) ** e, s)
            w = m.norm((x / hx ** 2, 0, z / hz ** 2))
            back = cut * gully[i] - wild * column[i] - rnd.uniform(-.25, .25) * wild
            row.append((x - w[0] * back, y + (rnd.uniform(-.25, .25) if 0 < y < 28 else 0) + (.22 * math.sin(3 * a + 1) if y > 28 else 0), z - w[2] * back))
        rows.append(row)
    part, fs = m.new_part(), []
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            h = (i + 1) % n
            deep = gully[i] + gully[h] > .55
            wash = max(gully[(i + d) % n] * (1 - abs(d) / 4) for d in range(-3, 4))           # bush widens out below each gully
            for tri in ((a[i], a[h], b[h]), (a[i], b[h], b[i])):
                q = .5 + .30 * math.sin(i * .55 + k * 1.9) + .20 * math.sin(i * 1.27 - k * 2.3) + rnd.uniform(-.28, .28)     # patches, not specks
                behind = math.sin(math.tau * (i + .5) / n) < -.25
                if k < 4 or (behind and k < 7):               # the slopes: bush creeps up the gullies, scree comes down between them
                    bushy = wash > (.62, .45, .30, .16, .1, .1, .1)[k] or (k >= 3 and math.sin(i * .55) > -.2)
                    sw = "leaf_dark" if bushy else "leaf"
                    tone = .02 * column[i]
                elif k in (6, 8):                             # ledges with bush on them
                    sw, tone = ("leaf_dark" if q < .55 else "concrete_dark"), 0
                else:
                    sw, tone = ("concrete_dark" if deep else "concrete"), (.03 if k == 5 else (-.03 if k == 7 else 0)) + .035 * column[i]
                fs.append(m.Face(list(tri), sw, tone, "main", k < 3, part))
    rim = rows[-1]
    inner = [(p[0] * .80 + rnd.uniform(-.8, .8), 29.12 + rnd.uniform(-.16, .20), p[2] * .55 + rnd.uniform(-.4, .4)) for p in rim[::4]]
    for i in range(len(inner)):
        j = (i + 1) % len(inner)
        for k in range(4):
            fs.append(m.Face([rim[4 * i + k], rim[(4 * i + k + 1) % n], inner[i if k < 2 else j]], "concrete_dark" if i % 6 == 2 else "leaf", 0.0, "main", False, part))
        fs.append(m.Face([rim[4 * i + 2], inner[j], inner[i]], "leaf", 0.0, "main", False, part))
    ridge = [(-22, 29.35, 0), (0, 29.4, .4), (22, 29.3, -.2)]
    pick = lambda p: 0 if p[0] < -11 else (1 if p[0] < 11 else 2)
    for i, p in enumerate(inner):
        q = inner[(i + 1) % len(inner)]
        u, v = pick(p), pick(q)
        fs.append(m.Face([p, q, ridge[v]], "leaf_dark" if 5 < i % 12 < 9 else "leaf", 0.0, "main", False, part))
        if u != v:
            fs.append(m.Face([p, ridge[v], ridge[u]], "leaf", 0.0, "main", False, part))
    fs += [m.Face([rows[0][(i + 1) % n], rows[0][i], (0, 0, 0)], "leaf", 0.0, "main", False, part) for i in range(n)]
    t.add(m.outward(fs))
    return grown(t)


THINGS = {
    "nature_acacia_a": acacia, "nature_baobab_a": baobab, "nature_marula_a": marula, "nature_bluegum_a": bluegum, "nature_willow_a": willow,
    "nature_aloe_a": aloe, "nature_protea_king_a": protea, "nature_fynbos_a": fynbos, "nature_strelitzia_a": strelitzia,
    "nature_prickly_pear_a": prickly_pear, "nature_sugarcane_a": sugarcane, "nature_mealie_plants_a": mealie_plants,
    "nature_grass_tuft_a": grass, "nature_termite_mound_a": termites, "nature_rocks_a": rocks, "nature_mountain_flat_a": mountain,
}
