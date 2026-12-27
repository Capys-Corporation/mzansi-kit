"""The veld: grass, thorn, stone, water and what grows beside it, and two things for the yard. In metres, unless it says cm."""
import math
import random

from kit import mesh as m
from things.common import cm
from things.growing import GOLD, _bleached, _sawn, _tree
from things.outside import _mound
from things.plants import _leaf_part, _on_ground, blade, bough, flake, foliage, grown, leaf, limb, metres, stone
from things.road import _cell, _conform, _cut


def spike(a, b, r, sw, tone=0.0):
    """A thorn: three sides and a point (four triangles)."""
    part = _leaf_part()
    d = m.norm(m.sub(b, a))
    u = m.norm(m.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)))
    v = m.cross(d, u)
    ring = [m.add(a, m.add(m.mul(u, r * math.cos(q)), m.mul(v, r * math.sin(q)))) for q in (0, math.tau / 3, 2 * math.tau / 3)]
    return m.outward([m.Face(f, sw, tone, "main", False, part) for f in (ring[::-1], [ring[0], ring[1], b], [ring[1], ring[2], b], [ring[2], ring[0], b])])


def slim(faces):
    """Thin round pieces that run into each other (a stem in its flower head) keep their thickness: `grown` leaves them alone, as it does leaves."""
    part = _leaf_part()
    for f in faces:
        f.part = part
    return faces


def _underside(faces, sw):
    """What the ground has cut off flat gets one colour, so that stones lying against each other do not flicker from below."""
    for f in faces:
        if max(p[1] for p in f.pts) < 1e-6:
            f.sw = sw
    return faces


def grass_dry():
    """A clump of tall thatching grass in winter. A field needs hundreds of them, so it is made of few, broad blades."""
    t = cm("nature_grass_dry_a", 40, .5)
    rnd = random.Random(8)
    n = 26
    for i in range(n):                                        # the long blades: steep in the middle, arching over at the rim
        a, q = i * GOLD, math.sqrt((i + .5) / n)
        c, s = math.cos(a), math.sin(a)
        r, o, h = 8 * q, 10 + 38 * q * rnd.uniform(.8, 1.1), rnd.uniform(60, 74) - 20 * q
        put = lambda k, y: (c * (r + o * k), y, s * (r + o * k))
        t.add(_on_ground(blade([put(0, 0), put(.24, h * .56), put(.60, h * .92), put(1, h * (1.06 - .34 * q))], [1.7, 1.6, 1.1],
                               ("sand", "thatch", "sand", "ochre", "cream", "thatch")[i % 6], .4, tone=rnd.uniform(-.06, .06))))
    for i in range(24):                                       # short ones that close the foot
        a, r = i * GOLD + .6, 4 + 8 * math.sqrt(i / 24)
        c, s = math.cos(a), math.sin(a)
        o = rnd.uniform(14, 30)
        t.add(_on_ground(flake((c * r * .5, 0, s * r * .5), (c * (r + o), rnd.uniform(18, 40), s * (r + o)), 2.0, ("thatch", "sand", "thatch", "ochre")[i % 4], up=(c, .3, s), tone=-.04)))
    for i in range(9):                                        # stalks with loose, rusty heads
        a, r = i * GOLD + 1.1, 1.5 + .5 * i
        c, s = math.cos(a), math.sin(a)
        foot, top = (c * r, .1, s * r), (c * (r + 6 + 2.4 * i), rnd.uniform(76, 84) - 1.4 * i, s * (r + 6 + 2.4 * i))
        t.add(m.tube(foot, top, .6, "sand", segments=3, r1=.4, exact=True, smooth=False))
        way = m.norm(m.sub(top, foot))
        for k in range(3):
            b, p = a + k * 2.1, m.add(top, m.mul(way, -1.2 - 5 * k))
            t.add(flake(p, m.add(p, m.add(m.mul(way, 11 - k), (4.4 * math.cos(b), 0, 4.4 * math.sin(b)))), 1.6, ("bread", "skin_warm", "wood")[(i + k) % 3], fold=-.6))
    return metres(t)


def shrub_thorn():
    """A thorn bush: grey stems from one foot into a tangled dome, small leaves, and long white thorns that stand out in pairs."""
    t = _tree("nature_shrub_thorn_a")
    rnd = random.Random(14)
    balls = [((0, .92, 0), (.46, .34, .46))]
    for i, (r, y, k) in enumerate(((.46, .62, .36), (.48, .60, .33), (.44, .70, .35), (.50, .56, .34), (.45, .66, .36))):
        a = math.tau * i / 5 + .3
        balls.append(((r * math.cos(a), y, r * math.sin(a)), (k, k * .86, k)))
    t.add(foliage(balls, (("leaf", .06), ("leaf", -.02), "leaf_dark"), 520, .115, .036, (.8, .5, .3), .8, 7, core=("leaf_dark", .04), low=-.8, deep=.80))
    for i in range(11):                                       # stems: seen under the dome, their ends stick out of it
        a, u = i * GOLD, 1 - .80 * (i + .5) / 11
        out = math.sqrt(1 - u * u)
        c, s = math.cos(a), math.sin(a)
        far = (c * (.10 + .78 * out), .30 + 1.04 * u, s * (.10 + .78 * out))
        t.add(_on_ground(limb([(c * .06, 0, s * .06), (c * (.10 + .30 * out), .30 + .16 * u, s * (.10 + .30 * out)), far], [.034, .024, .006], ("ash", "bark", "ash")[i % 3], 5)))
    for c, r in balls:                                        # thorns in pairs, all over the outside
        for k in range(26):
            u, a = 1 - 1.5 * (k + .5) / 26, k * GOLD + c[0] * 9
            q = math.sqrt(1 - u * u)
            d = (q * math.cos(a), u, q * math.sin(a))
            p = tuple(x + v * w * .56 for x, v, w in zip(c, d, r))
            if any(b is not c and sum(((x - y) / (.95 * w)) ** 2 for x, y, w in zip(p, b, e)) < 1 for b, e in balls):
                continue
            side = m.norm(m.cross(d, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), .3)))
            for j in (1, -1):
                t.add(spike(p, m.add(p, m.add(m.mul(d, .285), m.mul(side, .075 * j))), .010, "sign_white", .10))
    return grown(t)


def tree_dead():
    """A dead tree that has stood through many fires and summers: grey, ridged wood, broken ends, no leaf left."""
    t = _tree("nature_tree_dead_a")
    rnd = random.Random(23)
    t.add(_on_ground(_bleached([(0, -.02, 0), (.05, .45, .02), (-.05, 1.2, -.02), (.06, 1.95, .03)], [(.27, .27), (.175, .175), (.15, .15), (.135, .135)], 3, 12, 1.2)))
    for i in range(5):                                        # roots
        a = i * math.tau / 5 + .4
        c, s = math.cos(a), math.sin(a)
        t.add(_on_ground(limb([(c * .12, .22, s * .12), (c * .30, .07, s * .30), (c * .50, -.01, s * .50)], [.09, .06, .02], "ash" if i % 2 else "concrete_dark", 6)))
    main = [((.03, 1.85, 0), (.62, 2.75, .30), (.95, 3.65, .42), .115, 11), ((.02, 1.80, .02), (-.52, 2.55, .22), (-1.18, 3.25, .62), .105, 5), ((.05, 1.90, .02), (-.12, 2.9, -.30), (.10, 3.85, -.52), .11, 8),
            ((-.02, 1.25, 0), (-.50, 1.62, -.42), (-.98, 1.95, -.95), .075, 2), ((0, 1.5, 0), (.55, 1.72, -.34), (1.18, 2.15, -.72), .08, 14)]
    for k, (a, b, c, r, seed) in enumerate(main):
        t.add(_bleached([a, b, c], [(r, r), (r * .74, r * .74), (r * .42, r * .42)], seed, 7, 1.0))
        way = m.sub(c, b)
        for j, (q, turn) in enumerate(((.10, 1), (.55, -1), (1.0, 1), (1.0, -1))[:3 if k == 3 else 4]):
            p = m.add(b, m.mul(way, q * .98))
            side = m.norm(m.cross(way, (rnd.uniform(-.6, .6), 1, rnd.uniform(-.6, .6))))
            d = m.norm(m.add(m.mul(m.norm(way), .75), m.add(m.mul(side, .75 * turn), (0, .28, 0))))
            long = rnd.uniform(.48, .72) * (1.0 if q < 1 else .85)
            mid, end = m.add(p, m.mul(d, long * .5)), m.add(p, m.add(m.mul(d, long), (0, rnd.uniform(-.02, .14), 0)))
            t.add(limb([p, m.add(mid, (0, -.04, 0)), end], [r * .36, r * .26, r * .10], ("concrete", "ash", "mortar", "concrete_dark")[(j + k) % 4], 5))
            for w in (1, -1):                                 # twigs
                e = m.norm(m.add(m.mul(d, .8), m.add(m.mul(m.cross(d, side), .55 * w), m.mul(side, .3 * w))))
                z = m.add(mid, (0, -.03, 0)) if w > 0 else m.add(p, m.mul(m.sub(end, p), .85))
                t.add(m.tube(z, m.add(z, m.mul(e, rnd.uniform(.24, .38))), r * .16, ("ash", "concrete_dark")[j % 2], segments=4, r1=.004, exact=True))
    for a, b, r in (((.0, 1.0, .0), (.30, 1.14, .16), .045), ((.0, .78, .0), (-.28, .98, .14), .04)):       # stumps of branches that broke off
        t.add(limb([a, b], [r * 1.25, r], "concrete_dark", 7, colour=lambda i, k: "concrete_dark"), spike(b, m.add(b, m.mul(m.norm(m.sub(b, a)), .09)), r * .8, "concrete_dark"))
    return grown(t)


def boulder():
    """One granite boulder, rounded by the weather; a slab has split off its side and leans there, orange lichen on its shoulder."""
    t = cm("nature_boulder_a", 22, .6)
    warm, pale = ("mortar", "sand", "mortar", "concrete", "mortar", "concrete_dark"), ("mortar", "concrete", "sand", "concrete_dark")
    big = stone((-6, 60, -4), (92, 74, 76), warm, 62, 6, .07, None, 14)
    for f in big:                                             # lichen and old rain streaks take whole faces
        x, y, z = m.centroid(f.pts)
        if (x + 60) ** 2 + (y - 104) ** 2 + (z - 24) ** 2 < 27 ** 2 or (x - 44) ** 2 + (y - 112) ** 2 + (z + 30) ** 2 < 24 ** 2:
            f.sw, f.tone = "ochre", f.tone - .02
        elif 24 < y < 96 and abs(x + 4 + .2 * y) < 13:
            f.sw = "concrete_dark"
    t.add(_underside(big, "concrete_dark"), _underside(_on_ground(m.rotate(stone((62, 34, 52), (42, 46, 15), pale, 26, 14, .10, None, 22, floor=-30), "x", -13, about=(62, 0, 52))), "concrete_dark"))
    for c, r, sd in (((104, 10, 20), (19, 16, 17), 5), ((-96, 10, 44), (17, 14, 15), 8), ((6, 7, 82), (14, 11, 12), 12), ((26, 5, 90), (8, 7, 8), 15), ((-84, 7, -52), (15, 12, 14), 19)):
        t.add(_underside(stone(c, r, pale, 16, sd, .10), "concrete_dark"))
    for x, z in ((-70, 66), (96, 48), (-16, 80), (84, -44)):
        for i in range(8):
            a = i * GOLD
            t.add(_on_ground(flake((x, 0, z), (x + 16 * math.cos(a), 36 - 2 * i, z + 13 * math.sin(a)), 2.0, ("sand", "thatch", "ochre")[i % 3], up=(math.cos(a), .3, math.sin(a)))))
    return metres(t)


def koppie():
    """A small hill of piled granite, the kind that stands alone in flat veld: boulders on boulders, grass and bushes in the gaps."""
    t = _tree("nature_koppie_a")
    t.smooth_angle, t.ao_reach, t.ao_strength = 24, 1.6, .5
    warm, pale, deep = ("mortar", "sand", "mortar", "concrete", "bark"), ("mortar", "concrete", "sand", "mortar", "bark"), ("skin_warm", "sand", "mortar", "bark")
    rocks = [((-1.6, 1.4, -.6), (5.6, 3.0, 4.6), warm, 5), ((3.4, 1.1, .4), (4.4, 2.6, 4.0), pale, 11), ((-5.6, .9, .9), (3.4, 2.2, 3.2), pale, 17),                               # the big ones at the foot
             ((.4, .7, 4.4), (3.0, 1.9, 2.5), warm, 23), ((-3.4, .6, 4.6), (2.2, 1.6, 2.0), deep, 29), ((4.4, .6, 4.4), (2.3, 1.5, 2.1), deep, 31), ((7.2, .6, .6), (2.2, 1.6, 2.2), warm, 37), ((-8.0, .4, -.6), (1.8, 1.2, 1.8), deep, 41),
             ((1.6, .8, -4.6), (3.2, 2.0, 2.4), warm, 43), ((-3.6, .7, -4.8), (2.6, 1.8, 2.2), pale, 47), ((6.0, .5, -3.6), (2.0, 1.4, 1.9), pale, 53),
             ((-2.4, 4.3, -.6), (3.0, 1.9, 2.7), pale, 59), ((1.6, 3.9, -.4), (2.4, 1.6, 2.3), warm, 61), ((-.2, 3.0, 2.4), (2.0, 1.3, 1.7), deep, 67), ((-5.2, 3.0, .2), (1.6, 1.1, 1.6), warm, 71), ((4.6, 3.6, .4), (1.6, 1.2, 1.5), pale, 73),
             ((-1.2, 6.2, -.6), (1.9, 1.2, 1.7), warm, 79), ((1.2, 5.6, -.2), (1.1, .8, 1.1), deep, 83), ((-.9, 7.4, -.5), (.95, .72, .9), pale, 89),
             ((-7.2, .2, 4.6), (1.0, .8, 1.0), warm, 97), ((8.6, .2, 3.4), (.9, .7, .9), pale, 101), ((2.2, .2, 7.0), (.9, .7, .8), deep, 103), ((-1.6, .2, 7.2), (.7, .5, .7), pale, 107), ((-6.0, .2, -5.4), (1.0, .7, .9), deep, 109)]
    for i, (c, r, sws, seed) in enumerate(rocks):
        t.add(_underside(stone(c, r, sws, 26 if i < 3 or i in (11, 12) else 18, seed, .11, None, seed * 13 % 50 - 25), "bark"))
    bushes = [((-3.2, 2.2, 4.4), .75), ((2.6, 2.0, 5.2), .7), ((3.0, 4.4, 1.6), .7), ((-5.4, 2.6, 2.8), .6), ((6.0, 2.2, 2.4), .7), ((-4.6, 3.4, -2.6), .8), ((4.0, 2.6, -3.2), .85), ((-.6, 2.6, -4.6), .8), ((-3.6, 5.2, 1.4), .5)]
    for i, (c, r) in enumerate(bushes):
        t.add(foliage([(c, (r, r * .8, r)), ((c[0] + r * .7, c[1] - r * .3, c[2]), (r * .65, r * .55, r * .65))], ("leaf", ("leaf", -.06), "leaf_dark"), 34, r * .62, r * .19, (.9, .3, .4), .5, i + 3, low=-.6))
    for k, (x, y, z, h) in enumerate(((-1.7, 3.2, 3.0, 1.9), (5.6, 3.0, -1.0, 1.7), (-6.6, 1.9, -1.0, 1.6))):       # a candle tree on the ledges
        t.add(m.tube((x, y - .8, z), (x, y + .5, z), .13, "bark", segments=6, r1=.10))
        for i in range(7):
            a = i * GOLD
            o = .42 + .05 * (i % 3) if i else 0
            top = y + h * (1 - .05 * (i % 4))
            t.add(limb([(x, y + .3, z), (x + o * math.cos(a), y + .62, z + o * math.sin(a)), (x + o * 1.25 * math.cos(a), top, z + o * 1.25 * math.sin(a))], [.07, .10, .06], ("leaf_dark", "leaf")[i % 2], 5))
    for i in range(22):                                       # dry grass round the foot
        a = i * math.tau / 22 + .2 * math.sin(i * 7)
        x, z = 8.7 * math.cos(a) * (1 - .04 * (i % 3)), 6.7 * math.sin(a) * (1 - .05 * (i % 2))
        for j in range(4):
            b = j * GOLD + i
            t.add(_on_ground(flake((x, 0, z), (x + .55 * math.cos(b), .95 - .1 * j, z + .55 * math.sin(b)), .10, ("sand", "thatch", "ochre")[(i + j) % 3], up=(math.cos(b), .3, math.sin(b)))))
    return grown(t)


# ---------------------------------------------------------------- water, cut to meet road_tile_bridge_low_a
HALF, PAVE, WET, WATER, BANK = 6.0, .15, .06, 2.3, 2.9        # half a tile, its verge, the water and half its width, where the bank ends
SKY = ("sky", -.20)


def _ground(half, regions, look, base, height, marks=()):
    """One closed solid on y = 0 whose top follows height(x, z), painted like the road tiles. marks: (side, [places]) where
    something reaches the edge."""
    at = {s: sorted(v) for s, v in marks}
    ring = []
    for s, put, way in (("+z", lambda v: (v, half), 1), ("+x", lambda v: (half, v), -1), ("-z", lambda v: (v, -half), -1), ("-x", lambda v: (-half, v), 1)):
        ring.append(put(-half * way))
        ring += [put(v) for v in at.get(s, [])[::way]]
    cells = _conform([_cell(tri, key) for tri, key in m.paint_triangles(ring, base, regions)])
    up = lambda p: (p[0], round(height(*p), 5), p[1])
    part, faces, edges = m.new_part(), [], {}
    for around, key in cells:
        for i, a in enumerate(around):
            edges[a, around[(i + 1) % len(around)]] = key
        faces += [m.Face([up(p) for p in tri], *look[key], "main", False, part) for tri in _cut(around)]
    for (a, b), key in edges.items():
        if (b, a) not in edges:                               # the outside: a wall down to the ground, and a slice of the underside
            low = [(a[0], 0.0, a[1]), (b[0], 0.0, b[1])]
            faces.append(m.Face([low[0], low[1], up(b), up(a)], *look[key], "main", False, part))
            faces.append(m.Face([low[1], low[0], (0.0, 0.0, 0.0)], "wood_dark", 0.0, "main", False, part))
    return m.outward(faces)


def _ripple(x, z, long, wide, turn=0.0):
    """A soft, curved streak on the water, long along z."""
    c, s = math.cos(turn), math.sin(turn)
    pts = [(-.2, -1), (.35, -.55), (.6, 0), (.3, .55), (-.25, 1), (-.25, .5), (-.05, 0), (-.2, -.5)]
    return [(x + wide * a * c + long * b * s, z + long * b * c - wide * a * s) for a, b in pts]


def tile_water():
    """Open water, four metres square; its edges are even, so that squares join without a line."""
    rnd = random.Random(12)
    spots = [(-1.25, -1.2), (.1, -1.45), (1.35, -1.0), (-.65, -.35), (.75, -.2), (-1.45, .45), (.1, .7), (1.45, .75), (-.75, 1.4), (.85, 1.5)]
    regions = [("deep", [_ripple(x + .3, z + .18, .46, .30, 1.2 + rnd.uniform(-.3, .3))]) for x, z in spots[1::2]]
    regions += [("ripple", [_ripple(x, z, rnd.uniform(.30, .44), .15, 1.45 + rnd.uniform(-.35, .35))]) for x, z in spots]
    look = {"water": SKY, "ripple": ("sky", -.08), "deep": ("sky", -.25)}
    t = m.Thing("nature_tile_water_a", smooth_angle=30, ao_reach=.05, ao_strength=0.0)
    t.add(_ground(2.0, regions, look, "water", lambda x, z: WET))
    return t.settle()


def _sedge(x, z, y, k, seed, sws=("leaf", "lime", "sand", "leaf_dark", "thatch")):
    """A tuft beside the water."""
    rnd, out = random.Random(seed), []
    for i in range(10):
        a, lean = i * GOLD, (.05 + .028 * i) * k
        c, s = math.cos(a), math.sin(a)
        out += flake((x + .2 * lean * c, y - .03, z + .2 * lean * s), (x + lean * 1.5 * c, y + k * rnd.uniform(.40, .52) * (1 - .035 * i), z + lean * 1.5 * s), .030 * k, sws[(i + seed) % len(sws)], up=(c, .3, s))
    return out


def tile_river():
    """Twelve metres of river between two banks. It leaves the tile exactly as it leaves the low bridge."""
    rnd = random.Random(19)
    zs = [-6, -5.2, -4.3, -3.4, -2.5, -1.6, -.7, .2, 1.1, 2.0, 2.9, 3.8, 4.7, 5.4, 6]
    free = lambda z: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, (HALF - abs(z)) / 3.4)))
    mid = {z: .85 * free(z) * math.sin(z * .62 + .5) for z in zs}
    wet = {(s, z): s * (WATER + (0 if abs(z) == HALF else rnd.uniform(-.20, .10) * min(1, 2 * free(z) + .3))) + mid[z] for s in (1, -1) for z in zs}
    dry = {(s, z): s * (BANK + (0 if abs(z) == HALF else rnd.uniform(-.06, .30) * free(z))) + mid[z] for s in (1, -1) for z in zs}

    def line(table, s, z):
        z = min(HALF, max(-HALF, z))
        a, b = next((a, b) for a, b in zip(zs, zs[1:]) if a <= z <= b)
        return table[s, a] + (table[s, b] - table[s, a]) * (z - a) / (b - a)

    def height(x, z):
        s = 1 if x > line(wet, 1, z) - 1 else -1
        a, b = line(wet, s, z), line(dry, s, z)
        return WET + (PAVE - WET) * min(1.0, max(0.0, (x - a) / (b - a)))

    band = lambda table: [(table[-1, z], z) for z in zs] + [(table[1, z], z) for z in zs[::-1]]
    regions = [("dry", [_ripple(x, z, .9, .75, a)]) for x, z, a in ((4.7, 3.2, .3), (-4.6, -3.4, -.4), (-4.7, 2.6, .9))]
    regions += [("bare", [_ripple(x, z, .7, .7, a)]) for x, z, a in ((4.6, -2.8, .8), (-4.9, .2, .2))]
    regions += [("shore", [band(dry)]), ("water", [band(wet)])]
    rocks = [(.75, -1.5, .30, 3), (.35, -1.15, .19, 4), (-.75, 2.3, .26, 6)]       # stones in the stream part the water
    for x, z, r, _ in rocks[::2]:
        regions.append(("foam", [[(x - r * 1.5, z + r * 1.9), (x - r * 1.25, z - .2 * r), (x - .5 * r, z - r * 1.5), (x + .7 * r, z - r * 1.4), (x + r * 1.5, z - .1 * r), (x + r * 1.35, z + r * 2.1), (x + r * .7, z + r * 1.1), (x - r * .6, z + r * 1.2)]]))
    for x, z, a in ((-1.2, -4.6, 0), (.9, -4.9, .1), (.0, -3.4, .25), (1.6, -3.0, .2), (-1.1, -.6, -.35), (1.9, .3, -.3), (.6, 1.0, -.2), (1.4, 3.3, .1), (-1.4, 4.4, 0), (.5, 4.7, .05), (.2, 3.0, .15), (-.2, -.2, -.3)):
        regions.append(("ripple", [_ripple(x, z, .52, .13, a)]))
    look = {"verge": ("thatch", -.10), "dry": ("thatch", -.03), "bare": ("thatch", -.18), "shore": ("wood", -.20), "water": SKY, "ripple": ("sky", -.08), "foam": ("sign_white", -.10)}
    body = _ground(HALF, regions, look, "verge", height, [(s, (-BANK, -WATER, WATER, BANK)) for s in ("+z", "-z")])
    for f in body:                                            # stop the build when a side would not meet the next tile
        if m.norm(m.newell(f.pts))[1] < .5:
            continue
        for ax in (0, 2):
            for sign in (1, -1):
                on = [p for p in f.pts if abs(p[ax] - sign * HALF) < 1e-6]
                if len(on) < 2:
                    continue
                q = abs(sum(p[2 - ax] for p in on)) / len(on)
                want = "sky" if ax == 2 and q < WATER else "wood" if ax == 2 and q < BANK else "thatch"
                for p in on:
                    d = abs(p[2 - ax]) if ax == 2 else HALF
                    if f.sw != want or abs(p[1] - (WET + (PAVE - WET) * min(1.0, max(0.0, (d - WATER) / (BANK - WATER))))) > 2e-4:
                        raise ValueError("the river does not meet its neighbour at %s: %s" % (p, f.sw))
    t = m.Thing("nature_tile_river_a", smooth_angle=30, ao_reach=.05, ao_strength=0.0)
    t.add(body)
    for x, z, r, sd in rocks:
        t.add(m.move(stone((0, r * .30, 0), (r, r * .75, r * .9), ("concrete", "mortar", "concrete_dark"), 14, sd, .10, None, 20 * sd), x, WET, z))
    n = 0
    for s in (1, -1):                                         # stones and tufts along both banks
        for i, z in enumerate((-4.9, -4.1, -3.0, -1.9, -.9, .4, 1.5, 2.4, 3.5, 4.4, 5.1)):
            z += .25 * s
            a, b = line(wet, s, z), line(dry, s, z)
            n += 1
            if (i + (s > 0)) % 3 == 0:
                r = (.24, .17, .30)[n % 3]
                t.add(stone((a + (b - a) * .35, height(a + (b - a) * .35, z) + r * .2, z), (r, r * .62, r * .85), (("ash", "concrete"), ("mortar", "concrete_dark"), ("concrete", "ash"))[n % 3], 12, n, .10, None, n * 31))
            else:
                x = a + (b - a) * (.95 if i % 2 else 1.5)
                t.add(_sedge(x, z, height(x, z), (1.0, .8, 1.2)[n % 3], n))
    for i, (x, z) in enumerate(((4.9, -4.8), (4.3, .9), (-4.4, 4.8), (-5.0, -1.3), (5.1, 4.9))):
        t.add(_sedge(x, z, PAVE, .6, 50 + i, ("sand", "thatch", "ochre", "leaf", "sand")))
    return t.settle()


# ---------------------------------------------------------------- beside the water, and in flower
def reeds():
    """Bulrushes: tall flat leaves, stiff stems, and the brown heads that everybody knows."""
    t = cm("nature_reeds_a", 50, .5)
    rnd = random.Random(9)
    for i in range(44):
        a, r = i * GOLD, 25 * math.sqrt((i + .5) / 44)
        c, s = math.cos(a), math.sin(a)
        h, o = rnd.uniform(105, 160) - r * .9, rnd.uniform(5, 13) + r * .75
        droop = .86 if i % 4 == 0 else 1.02
        t.add(_on_ground(blade([(c * r, 0, s * r), (c * (r + o * .35), h * .62, s * (r + o * .35)), (c * (r + o), h * droop, s * (r + o))], [1.9, 1.5], ("leaf", "leaf", "leaf_dark", "lime", "leaf", "sand")[i % 6], .35, up=(c, .2, s), tone=rnd.uniform(-.06, .04))))
    for i in range(12):
        a, r = i * GOLD + .8, 21 * math.sqrt((i + .3) / 12)
        c, s = math.cos(a), math.sin(a)
        h, o = rnd.uniform(132, 176), 3 + r * .35
        foot, top = (c * r, 0, s * r), (c * (r + o), h, s * (r + o))
        d = m.norm(m.sub(top, foot))
        at = lambda k: m.add(top, m.mul(d, k))
        t.add(_on_ground(slim(m.tube(foot, at(-28), .95, ("leaf", "sand")[i % 3 == 0], segments=4, r1=.8, exact=True))))
        t.add(slim(limb([at(-30), at(-28.4), at(-12), at(-10)], [1.2, 2.6, 2.6, 1.0], ("skin_dark", "wood_dark")[i % 2], 8)), slim(m.tube(at(-11), at(0), .6, "thatch", segments=4, r1=.2, exact=True)))
    return metres(t)


def restio():
    """Cape reeds: a fountain of fine green stems with brown sheaths and small brown heads at the tips."""
    t = cm("nature_restio_a", 50, .5)
    rnd = random.Random(27)
    n = 84
    for i in range(n):
        a, q = i * GOLD, math.sqrt((i + .5) / n)
        c, s = math.cos(a), math.sin(a)
        r, o, h = 8 * q, 4 + 34 * q ** 1.5 * rnd.uniform(.85, 1.1), rnd.uniform(96, 114) - 34 * q ** 2
        a0, a1, a2 = (c * r, 0, s * r), (c * (r + o * .32), h * .56, s * (r + o * .32)), (c * (r + o), h, s * (r + o))
        sw, tone = ("leaf", "leaf", "leaf_dark", "lime")[i % 4], rnd.uniform(-.06, .05)
        t.add(_on_ground(blade([a0, a1, a2], [.75, .6], sw, .5, up=(c, .2, s), tone=tone)))
        d = m.norm(m.sub(a2, a1))
        p = m.sub(a2, m.mul(d, 9))
        t.add(flake(p, m.add(a2, m.mul(d, 5)), 1.5, ("wood", "skin_dark", "bread")[i % 3], fold=-.7, at=.5))
        if i % 3 == 0:
            p = m.add(a0, m.mul(m.sub(a1, a0), .8))
            t.add(flake(p, m.add(p, m.mul(m.norm(m.sub(a1, a0)), 7)), 1.25, "wood", fold=-.9))
    return metres(t)


def cosmos():
    """Cosmos along a Highveld road in autumn: pink, white and dark red on thin stems with leaves like threads."""
    t = cm("nature_cosmos_a", 50, .4)
    rnd = random.Random(6)
    n = 18
    for i in range(n):
        a, r = i * GOLD, 61 * math.sqrt((i + .4) / n)
        x, z = r * math.cos(a), r * math.sin(a)
        h = rnd.uniform(56, 84) - r * .18
        top = (x + rnd.uniform(-7, 7), h, z + rnd.uniform(-5, 7))
        t.add(m.tube((x, 0, z), top, .55, "leaf", segments=3, r1=.4, exact=True, smooth=False))
        lean = m.norm((rnd.uniform(-.45, .45), 1, rnd.uniform(-.05, .75)))
        u = m.norm(m.cross((0, 0, 1), lean))
        v = m.cross(lean, u)
        spot = lambda b, far, up: m.add(top, m.add(m.mul(lean, up), m.add(m.mul(u, far * math.cos(b)), m.mul(v, far * math.sin(b)))))
        k = rnd.uniform(.9, 1.12)
        sw = (("pink", .02), ("sign_white", 0), ("pink", .10), ("maroon", .04), ("pink", -.05), ("sign_white", 0), ("pink", .06))[i % 7]
        for j in range(8):
            b = j * math.tau / 8 + a
            t.add(flake(spot(b, .6, 0), spot(b, 8.8 * k, 1.5 + .7 * (j % 2)), 3.3 * k, sw[0], up=lean, fold=-.10, at=.70, tone=sw[1] + .03 * (j % 2)))
        t.add(limb([m.sub(top, m.mul(lean, .8)), m.add(top, m.mul(lean, 1.5))], [2.2, 1.3], "lamp_amber", 5))
        for j in range(4):                                    # leaves like threads
            q, b = .16 + .18 * j, a + j * 2.2
            p = m.add((x, 0, z), m.mul(m.sub(top, (x, 0, z)), q))
            t.add(flake(p, m.add(p, (13 * math.cos(b), 9, 13 * math.sin(b))), .85, ("leaf", "lime", "leaf_dark")[(i + j) % 3], fold=-.6))
            t.add(flake(p, m.add(p, (10 * math.cos(b + 1.1), 12, 10 * math.sin(b + 1.1))), .8, "leaf", fold=-.6))
    for i in range(6):                                        # buds
        a, r = i * GOLD + 2, 14 + 7.5 * i
        x, z, h = r * math.cos(a), r * math.sin(a), rnd.uniform(42, 62)
        t.add(m.tube((x, 0, z), (x + 3, h, z), .5, "leaf", segments=3, exact=True, smooth=False), m.blob((x + 3, h + .8, z), (1.9, 2.3, 1.9), ("pink", "leaf")[i % 2], subdiv=0, jitter=.01))
    return metres(t)


def vygie():
    """A carpet of vygies in flower: fat grey-green leaves under a sheet of shining pink."""
    t = cm("nature_vygie_a", 60, .3)
    rnd = random.Random(33)
    reach = lambda a: 68 + 4.5 * math.sin(3 * a + 1) + 2.5 * math.sin(5 * a)
    high = lambda a, q: 8.6 * max(0.0, 1 - q ** 2.6) + .9 * math.sin(4 * a + 9 * q) * q * (1 - q) * 4
    t.add(_mound(0, 0, 0, reach, high, "leaf_dark", 4, 20, tone=lambda a, q: .06 * math.sin(7 * a + 20 * q)))
    n, k = 84, 8
    for i in range(n):
        a, q = i * GOLD, .95 * math.sqrt((i + .5) / n)
        r = reach(a) * q
        x, z, y = r * math.sin(a), r * math.cos(a), high(a, q)
        lean = m.norm((math.sin(a) * q * .55 + rnd.uniform(-.12, .12), 1, math.cos(a) * q * .55 + rnd.uniform(-.12, .12)))
        u = m.norm(m.cross((0, 0, 1), lean))
        v = m.cross(lean, u)
        spot = lambda b, far, up: tuple(max(.05, w) if e == 1 else w for e, w in enumerate(m.add((x, y, z), m.add(m.mul(lean, up), m.add(m.mul(u, far * math.cos(b)), m.mul(v, far * math.sin(b)))))))
        big, part = rnd.uniform(7.6, 9.4), _leaf_part()
        up_ = 1.1 * (i % 3)
        ring = [spot(math.pi * j / k + a, big if j % 2 == 0 else big * .62, up_ + (3.8 if j % 2 == 0 else 2.9)) for j in range(2 * k)]
        top, low = spot(0, 0, up_ + 2.8), spot(0, 0, -2.4)
        sw, tone = (("pink", -.02), ("pink", .06), ("pink", -.09), ("purple", .08), ("pink", .02), ("pink", -.05), ("pink", .08))[i % 7]
        t.add(m.outward([m.Face(f, sw, tone + (.04 if g else -.06) + (.03 if j % 4 < 2 else 0), "main", False, part) for j in range(2 * k) for g, f in ((1, (ring[j], ring[(j + 1) % (2 * k)], top)), (0, (ring[(j + 1) % (2 * k)], ring[j], low)))]))
        t.add(spike(spot(0, 0, up_ + 2.2), spot(0, 0, up_ + 5.4), 2.8, "yellow"))
    for i in range(70):                                       # fingers of leaf between the flowers and round the rim
        a, q = i * GOLD + 1.2, math.sqrt((i + .5) / 70)
        r = reach(a) * q * 1.0
        x, z = r * math.sin(a), r * math.cos(a)
        y = high(a, min(1, q))
        t.add(_on_ground(flake((x, max(0, y - 1), z), (x + 4.6 * math.sin(a + 1.4 * math.sin(i)), y + 4.4 - 2 * q, z + 4.6 * math.cos(a + 1.4 * math.sin(i))), 1.3, ("leaf", "lime", "leaf")[i % 3], fold=-.8, at=.6)))
    return metres(t)


def cycad():
    """A cycad: a stout, scaly stem, a wheel of stiff, dark, blue-green fronds, and one big orange cone in the heart."""
    t = cm("nature_cycad_a", 50, .5)
    rnd = random.Random(16)
    t.add(m.lathe([(0, 0), (21, 0), (22.5, 12), (21, 30), (20, 46), (14, 56), (0, 60)], 12, "wood_dark", exact=True, smooth=True))
    for row in range(6):                                      # the feet of old fronds, in rows round the stem
        y, r = 4 + 8.4 * row, 21.4 - .3 * row
        for i in range(10):
            a = math.tau * (i + .5 * (row % 2)) / 10
            c, s = math.cos(a), math.sin(a)
            t.add(_on_ground(flake((c * (r - 2.5), y - 4, s * (r - 2.5)), (c * (r + 3.4), y + 7, s * (r + 3.4)), 6.0, ("bark", "wood", "bark")[(i + row) % 3], up=(c, 0, s), fold=.5, at=.55)))
    for i in range(19):
        a = i * GOLD
        lift = 1.12 - .92 * (i / 18) ** .8                    # young ones stand, old ones lie out
        c, s = math.cos(a), math.sin(a)
        long = rnd.uniform(92, 100)
        out, up = math.cos(lift), math.sin(lift)
        at = lambda q: (c * (9 + long * q * out + 5 * q * q * out), 54 + long * q * up * .92 - 30 * q ** 2.4 * (1.15 - up) + 6 * q, s * (9 + long * q * out + 5 * q * q * out))
        t.add(limb([at(0), at(.35), at(.7), at(1)], [1.9, 1.4, 1.0, .35], "lime" if i < 5 else "leaf", 4, smooth=False))
        for j in range(10):
            q = .16 + .84 * j / 10
            p, d = at(q), m.norm(m.sub(at(min(1, q + .05)), at(q - .05)))
            side = m.norm(m.cross(d, (0, 1, 0)))
            n = m.cross(side, d)
            size = 25 * (1 - .55 * abs(q - .42) / .58 - .30 * max(0, q - .7) / .3)
            for w in (1, -1):
                e = m.add(p, m.add(m.mul(side, w * size * .84), m.add(m.mul(d, size * .46), m.mul(n, size * .24))))
                t.add(flake(p, e, 2.7, ("leaf_dark" if i % 3 else "tank_green") if i > 4 else "leaf", up=n, fold=-.25, at=.45, tone=rnd.uniform(-.03, .07)))
    t.add(m.lathe([(0, 52), (8, 54), (10.6, 64), (10, 78), (6.6, 89), (0, 94)], 10, "orange", exact=True, smooth=True, tone=-.08))
    for row in range(6):
        y = 59 + 5.6 * row
        r = (10.2, 10.6, 10.4, 9.6, 8.2, 6.2)[row]
        for i in range(8):
            a = math.tau * (i + .5 * (row % 2)) / 8
            c, s = math.cos(a), math.sin(a)
            t.add(flake((c * (r - 2), y - 3.4, s * (r - 2)), (c * (r + 1.6), y + 3.8, s * (r + 1.6)), 3.8, ("orange", "ochre")[(i + row) % 2], up=(c, 0, s), fold=.5, at=.5))
    return metres(t)


def camelthorn():
    """A camel thorn in the Kalahari with a giant nest of sociable weavers hanging in it like a haystack."""
    t = _tree("nature_camelthorn_nest_a")
    rnd = random.Random(44)
    t.add(_on_ground(limb([(0, -.02, 0), (.05, .5, 0), (-.05, 1.3, .05), (.10, 2.0, .02)], [.44, .29, .26, .27], "bark", 10, colour=lambda i, k: ("bark", "wood_dark")[(k * 3 + i) % 4 == 0])))
    forks = [((-.95, 3.1, .15), (-2.35, 4.35, .35)), ((.95, 3.2, .5), (2.1, 4.5, 1.1)), ((.55, 3.1, -.75), (1.3, 4.5, -2.0)), ((-.45, 3.0, -.8), (-1.3, 4.5, -1.9)), ((.1, 3.4, .85), (-.3, 4.7, 2.0)), ((.1, 3.6, 0), (.1, 5.0, 0))]
    for i, (b, c) in enumerate(forks):
        t.add(limb([(.08, 1.85, .02), b, c], [.19, .13, .07], ("bark", "wood_dark")[i % 3 == 2], 7))
        for j in (1, -1):
            d = m.norm((c[0] - .8 * j * c[2] * .4, 1.1, c[2] + .8 * j * c[0] * .4))
            t.add(bough(m.add(b, m.mul(m.sub(c, b), .5)), m.add(c, m.mul(d, .55)), .06, .03, "bark", sides=5))
    balls = [((0, 5.25, 0), (1.55, .62, 1.45)), ((-2.35, 4.75, .35), (1.45, .58, 1.3)), ((2.2, 4.9, 1.1), (1.5, .60, 1.35)), ((1.4, 4.85, -2.0), (1.45, .56, 1.3)), ((-1.4, 4.85, -2.0), (1.45, .58, 1.3)), ((-.4, 5.05, 2.1), (1.5, .58, 1.3)), ((3.0, 4.55, -.5), (.9, .42, .9)), ((-3.1, 4.5, -.9), (.85, .42, .85))]
    t.add(foliage(balls, (("leaf", .05), "leaf", "leaf_dark"), 520, .46, .11, (.7, .6, .25), .55, 5, low=-.75, deep=.76))
    heap = [((-1.35, 3.62, .55), (1.25, .72, 1.05)), ((-.45, 3.72, .75), (.95, .66, .95)), ((-2.05, 3.72, .35), (.85, .60, .80))]       # the nest: a thatched roof, a flat underside
    for i, (c, r) in enumerate(heap):
        b = m.blob(c, r, "thatch", subdiv=2, jitter=.05, seed=20 + i, smooth=True)
        for f in b:
            f.pts = [(x, max(y, c[1] - r[1] * .62), z) for x, y, z in f.pts]
            f.tone, f.mat = -.04 if m.norm(m.newell(f.pts))[1] > -.5 else -.16, "core"
        t.add([f for f in m.outward([f for f in b if m.length(m.newell(f.pts)) > 1e-7])])
    for i, (c, r) in enumerate(heap):                         # straw all over it, hanging down over the edge
        for k in range(64):
            u, a = 1 - 1.62 * (k + .5) / 64, k * GOLD + i
            q = math.sqrt(1 - u * u)
            d = (q * math.cos(a), u, q * math.sin(a))
            p = tuple(x + .97 * v * w for x, v, w in zip(c, d, r))
            if any(e is not c and sum(((x - y) / (.95 * w)) ** 2 for x, y, w in zip(p, e, g)) < 1 for e, g in heap):
                continue
            way = m.norm((d[0] * .9 + rnd.uniform(-.35, .35), -.75 - .5 * max(0, -u) + .3 * u, d[2] * .9 + rnd.uniform(-.35, .35)))
            t.add(flake(m.sub(p, m.mul(way, .10)), m.add(p, m.mul(way, rnd.uniform(.26, .42))), .055, ("sand", "thatch", "ochre", "wood", "sand")[k % 5], up=d, tone=rnd.uniform(-.08, .05)))
    for i in range(15):                                       # the doors of the birds, underneath
        a, r = i * GOLD, math.sqrt((i + .5) / 15)
        x, z = -1.25 + 1.45 * r * math.cos(a), .58 + .62 * r * math.sin(a)
        low = min(c[1] - w[1] * .62 for c, w in heap if ((x - c[0]) / w[0]) ** 2 + ((z - c[2]) / w[2]) ** 2 < .8) if any(((x - c[0]) / w[0]) ** 2 + ((z - c[2]) / w[2]) ** 2 < .8 for c, w in heap) else None
        if low:
            t.add(m.lathe([(0, 0), (.085, 0), (.11, .16), (0, .16)], 7, "interior", at=(x, low - .05, z), exact=True))
    return grown(t)


# ---------------------------------------------------------------- the yard
def _billet(r, long, sides, seed, split=0):
    """A piece of firewood lying along z, its ends sawn: round, or split in two or in four."""
    rnd = random.Random(seed)
    if split:
        far = math.pi if split == 2 else math.pi / 2
        n = 6 if split == 2 else 4
        ring = [(0.0, 0.0)] + [(r * rnd.uniform(.95, 1.04) * math.cos(far * k / n), r * rnd.uniform(.95, 1.04) * math.sin(far * k / n)) for k in range(n + 1)]
        ring = [(x, y - (.42 * r if split == 2 else .5 * r)) for x, y in ring]
    else:
        n = sides
        ring = [(r * rnd.uniform(.94, 1.05) * math.cos(math.tau * k / n), r * rnd.uniform(.94, 1.05) * math.sin(math.tau * k / n)) for k in range(n)]
    part, fs = m.new_part(), []
    k = len(ring)
    a, b = [(x, y, -long / 2) for x, y in ring], [(x, y, long / 2) for x, y in ring]
    bark = ("bark", "wood_dark", "bark", "ash")[seed % 4]
    for i in range(k):
        j = (i + 1) % k
        cut = split and (i == 0 or i == k - 1)
        fs.append(m.Face([a[i], a[j], b[j], b[i]], "sand" if cut else bark, rnd.uniform(-.05, .03), "main", False, part))
    for ends, flip in ((a, True), (b, False)):
        fs += _sawn(ends, part, ("bark", "sand", "bread") if not split else ("sand", "bread"), (1, .86, .36) if not split else (1, .40), flip)
    return m.outward(fs)


def woodpile():
    """Firewood stacked between two poles, and the block it is chopped on, with a split log and chips."""
    t = m.Thing("yard_woodpile_a", smooth_angle=30, ao_reach=.12, ao_strength=.5)
    rnd = random.Random(3)
    r, x0 = .068, -.70
    for row in range(5):
        n = 7 - row % 2
        for i in range(n):
            k = row * 7 + i
            x, y = x0 + r + (row % 2) * r + i * 2 * r, r * .98 + row * r * 1.70
            split = (0, 0, 2, 0, 4, 0, 2, 0, 0)[k % 9] if row else 0
            log = _billet(r * (1.03 if not split else 1.22 if split == 2 else 1.42), rnd.uniform(.37, .42), 8, k + 1, split)
            t.add(m.move(m.rotate(log, "z", {0: 0, 2: rnd.uniform(-20, 20), 4: 45}[split]), x, y - (.012 if split else 0), rnd.uniform(-.018, .018) - .06))
    t.add(m.box(x0 + .05, x0 + 14 * r - .05, 0, .50, -.17, .05, "interior"))                                           # it is dark between the logs
    for x in (x0 - .030, x0 + 14 * r + .030):                 # the poles that hold the pile
        for z in (-.17, .05):
            t.add(limb([(x, 0, z), (x + .004, .4, z), (x, .74, z)], [.034, .031, .029], "wood", 7))
    bx, bz, n = .56, .06, 14
    ring = lambda y, k: [(bx + k * .185 * (1 + .05 * math.sin(3 * a + 1)) * math.cos(a), y, bz + k * .185 * (1 + .05 * math.sin(3 * a + 1)) * math.sin(a)) for a in (math.tau * j / n for j in range(n))]
    part, rows = m.new_part(), [ring(0, 1.12), ring(.08, 1.0), ring(.38, .97)]
    fs = [m.Face([a[j], b[j], b[(j + 1) % n], a[(j + 1) % n]], ("bark", "wood_dark")[j % 3 == 0], .03 * (-1) ** j, "main", False, part) for a, b in zip(rows, rows[1:]) for j in range(n)]
    fs += _sawn(rows[-1][::-1], part, ("bark", "sand", "bread", "sand"), (1, .88, .56, .28), False) + [m.Face(rows[0], "bark", 0.0, "main", False, part)]
    t.add(m.outward(fs))
    t.add(m.move(m.rotate(m.rotate(_billet(.068, .30, 9, 51, 2), "x", -90), "y", 20), bx - .05, .38 + .148, bz - .03))     # half a log stands on the block
    t.add(m.move(m.rotate(_billet(.075, .34, 9, 52, 2), "y", 64), bx + .02, .030, bz + .29))                                # the other half fell off
    for i in range(12):                                       # chips
        a = i * GOLD
        x, z = bx - .08 + (.20 + .012 * i) * math.cos(a), bz + .16 + (.13 + .008 * i) * math.sin(a)
        if math.hypot(x - bx, z - bz) > .23:
            t.add(m.move(m.rotate(m.box(-.030, .030, 0, .012, -.012, .012, ("sand", "bread", "peach")[i % 3]), "y", 50 * i), x, 0, z))
    _on_ground(t.nodes[t.name])
    return t.settle()


def veg_bed():
    """A bed of spinach behind the house: three ridges of dark soil inside a border of old bricks set on their edge."""
    t = m.Thing("yard_veg_bed_a", smooth_angle=40, ao_reach=.12, ao_strength=.5)
    rnd = random.Random(21)
    W, D = 1.50, .75                                          # half the bed
    xs = [-W + .036 + (2 * W - .072) * i / 12 for i in range(13)]
    zs = [-D + .036 + (2 * D - .072) * i / 12 for i in range(13)]
    rows = (-.43, 0, .43)
    level = lambda x, z: .10 + .075 * math.cos((z + .0) / .43 * math.tau) * (1 if abs(z) < .645 else .4) + .010 * math.sin(x * 9 + z * 5)
    part = m.new_part()
    g = [[(x, level(x, z), z) for z in zs] for x in xs]
    soil = [m.Face([g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]], "wood_dark", .02 * math.sin(i * 2.1 + j * 3.3), "main", True, part) for i in range(12) for j in range(12)]
    rim = [g[i][0] for i in range(13)] + [g[12][j] for j in range(1, 13)] + [g[i][12] for i in range(11, -1, -1)] + [g[0][j] for j in range(11, 0, -1)]
    low = [(x, 0, z) for x, _, z in rim]
    k = len(rim)
    soil += [m.Face([rim[i], rim[(i + 1) % k], low[(i + 1) % k], low[i]], "wood_dark", 0.0, "main", False, part) for i in range(k)]
    soil += [m.Face([low[i], low[(i + 1) % k], (0, 0, 0)], "wood_dark", 0.0, "main", False, part) for i in range(k)]
    t.add(m.outward(soil))
    for sz in (1, -1):                                        # the border: bricks on their long edge, a little out of line
        for i in range(13):
            x = -W + .115 + (2 * W - .23) * i / 12
            b = m.box(-.111, .111, 0, .16, -.036, .036, "brick", tone=rnd.uniform(-.12, .10))
            t.add(m.move(m.rotate(b, "y", rnd.uniform(-2, 2)), x, rnd.uniform(-.012, 0), sz * (D - .036)))
    for sx in (1, -1):
        for i in range(6):
            z = -D + .19 + (2 * D - .38) * i / 5
            b = m.box(-.036, .036, 0, .16, -.111, .111, "brick", tone=rnd.uniform(-.12, .10))
            t.add(m.move(m.rotate(b, "y", rnd.uniform(-2, 2)), sx * (W - .036), rnd.uniform(-.012, 0), z))
    for f in t.nodes[t.name]:
        f.pts = [(x, max(0.0, y), z) for x, y, z in f.pts]
    for r, z in enumerate(rows):
        for i in range(6):
            x = -1.20 + .48 * i + rnd.uniform(-.03, .03)
            y, k = level(x, z) - .02, rnd.uniform(.90, 1.08) * (.75 if (r * 6 + i) % 5 == 4 else 1)
            for j in range(5):                                # broad, wavy leaves on thick white stalks, the outer ones bending over
                a = j * GOLD + i + r
                c, s = math.cos(a), math.sin(a)
                q = j / 4
                at = lambda out, up: (x + out * k * c, y + up * k, z + out * k * s)
                base, neck = at(.012, 0), at(.035 + .035 * q, .15 - .02 * q)
                t.add(spike(base, at(.055 + .07 * q, .28 - .05 * q), .013 * k, "sign_white", -.04))
                t.add(slim(limb([neck, at(.07 + .06 * q, .27 - .05 * q), at(.11 + .10 * q, .36 - .10 * q), at(.15 + .14 * q, .39 - .18 * q)],
                                [(.008, .022 * k), (.012, .072 * k), (.011, .070 * k), (.006, .022 * k)], ("leaf_dark", "leaf", "leaf_dark")[(i + j) % 3], 4, helper=(-s, 0, c), smooth=False, tone=rnd.uniform(-.03, .06))))
    return grown(t)


THINGS = {
    "nature_grass_dry_a": grass_dry, "nature_shrub_thorn_a": shrub_thorn, "nature_tree_dead_a": tree_dead, "nature_boulder_a": boulder, "nature_koppie_a": koppie,
    "nature_tile_water_a": tile_water, "nature_tile_river_a": tile_river, "nature_reeds_a": reeds, "nature_restio_a": restio, "nature_cosmos_a": cosmos,
    "nature_vygie_a": vygie, "nature_cycad_a": cycad, "nature_camelthorn_nest_a": camelthorn, "yard_woodpile_a": woodpile, "yard_veg_bed_a": veg_bed,
}
