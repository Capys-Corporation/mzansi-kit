"""Street trade and the food that goes with it, in centimetres: stalls, a mender's bench, a barber's corner; plates, pots and
bowls. No brand on anything, no price, no money."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh
from things.common import cm, metres
from things.food import (_bowl, _drumstick, _plate, chunk, grains, loft, mound, on_ground, paint, paper, rope, sheet, shreds, spoon, spots, stew, wors)
from things.gear import cord
from things.market import _scoop, gas_bottle, raw_chop, raw_leg, raw_steak

_new = lambda name, smooth=55, reach=.22: cm(name, smooth, reach)


# ---------------------------------------------------------------- food
def _heap(cx, cz, r, h, sw, y=.85, squash=1.0, **kw):
    """A helping on a plate: steep at its foot, round on top."""
    q = kw.pop("power", .62)
    return m.move(mound(r, lambda x, z: h * max(0, 1 - (x * x + (z / squash) ** 2) / (r * 1.03) ** 2) ** q, sw, y=y, squash=squash, **kw), cx, 0, cz)


def _over(cx, cz, r, h, y=.85, q=.62):
    """Spots on such a helping: at(rnd) for shreds and grains."""
    def at(rnd, reach=.92):
        a, p = rnd.uniform(0, math.tau), r * reach * math.sqrt(rnd.random())
        return (cx + p * math.cos(a), y + h * max(0, 1 - (p / (r * 1.03)) ** 2) ** q + .06, cz + p * math.sin(a))
    return at


def seven_colours():
    """Sunday lunch: rice with gravy, roast chicken, beetroot, butternut, spinach, potato salad and coleslaw."""
    t = _new("food_sevencolours_a", 60)
    t.add(m.lathe([(0, 0), (9.4, 0), (12.7, .55), (14.6, 1.8), (14.9, 2.3), (14.3, 2.3), (9.4, .9), (0, .9)], 28, "sign_white", colours=["sign_white", "sign_white", "sign_white", "teal", "teal", "sign_white", "sign_white"]))
    at = lambda i, r=7.7: (r * math.sin(math.radians(60 * i + 8)), r * math.cos(math.radians(60 * i + 8)))
    rnd = random.Random(4)
    # rice, at the back
    x, z = at(3)
    t.add(_heap(x, z, 5.2, 4.4, "sign_white", rings=5, sides=18, seed=2, rough=.13, tone=lambda i, k: .12 + .03 * ((i * 5 + k * 3) % 3 - 1)))
    t.add(grains(64, _over(x, z, 5.2, 4.4), 1.35, ("sign_white", "white", "cream"), 3, .30))
    # butternut, mashed, with the turns of the spoon in it
    x, z = at(2)
    turns = lambda u, v: 3.3 * max(0, 1 - (u * u + v * v) / 24.5) ** .6 + .34 * math.sin(2.1 * math.hypot(u, v) - math.atan2(v, u)) * (math.hypot(u, v) < 4.4)
    t.add(m.move(mound(4.9, turns, "orange", y=.85, rings=7, sides=18, tone=lambda i, k: .10), x, 0, z))
    # spinach, cooked soft
    x, z = at(1)
    f = Flesh().ball((x, 1.5, z), (4.2, 1.5, 4.2), 1)
    for i in range(13):
        a, r = i * 2.4, 3.7 * math.sqrt((i + .4) / 13)
        f.ball((x + r * math.cos(a), 2.5 - .06 * r * r, z + r * math.sin(a)), (1.25, .75, .95) if i % 2 else (.9, .8, 1.3), .5)
    t.add(f.skin("leaf_dark", [("leaf", lambda a, b, c: np.sin(a * 1.9 + c) + np.sin(c * 2.3 - a) - .55), ("cream", lambda a, b, c: np.sin(a * 2.6 - 1.1 * c + 2) + np.sin(c * 1.7 + a * .6) - 1.72)], cell=.42, faces=400))
    # coleslaw: cabbage and carrot, cut fine
    x, z = at(0)
    t.add(_heap(x, z, 4.6, 2.5, "cream", rings=4, sides=16, seed=5, rough=.12, tone=lambda i, k: .12))
    t.add(shreds(40, _over(x, z, 4.6, 2.6), 2.9, .22, ("sign_white", "orange", "white", "lime", "sign_white", "ember", "cream"), 6, curl=.42, lie=.22))
    # beetroot in slices, one leaning on the next, in their own juice
    x, z = at(5)
    t.add(_heap(x, z, 4.6, .55, "maroon", rings=2, sides=18, seed=3, power=.3))
    for i in range(6):
        a = i * math.tau / 5
        r = 2.3 if i < 5 else 0
        s = m.lathe([(0, -.32), (2.3, -.32), (2.4, .1), (2.2, .32), (1.5, .34), (1.25, .34), (0, .34)], 11, "maroon", exact=True, colours=["maroon", "maroon", "maroon", "maroon", "purple", "maroon"], tone=.05)
        t.add(m.move(m.rotate(m.rotate(s, "z", -23 if r else 6), "y", -math.degrees(a)), x + r * math.cos(a), 2.1 + .05 * i + (.55 if not r else 0), z + r * math.sin(a)))
    # potato salad: cubes in mayonnaise, a little parsley
    x, z = at(4)
    f = Flesh().ball((x, 1.6, z), (4.3, 1.9, 4.3), 1)
    for i in range(16):
        a, r = i * 2.4 + 1, 3.8 * math.sqrt((i + .4) / 16)
        f.ball((x + r * math.cos(a), 3.0 - .085 * r * r, z + r * math.sin(a)), (.95, .85, .95), .35)
    t.add(f.skin("cream", [("yellow", lambda a, b, c: np.sin(a * 2.2 + .6) + np.sin(c * 2.0 + b) - 1.35)], cell=.42, faces=380, tone=.14))
    t.add(shreds(12, _over(x, z, 4.4, 2.75), .9, .16, ("leaf", "lamp_green", "leaf"), 9, lie=.1))
    # the chicken in the middle: a thigh and a drumstick, roasted, and gravy running down the rice
    thigh = chunk((0, 0, 0), (4.0, 2.0, 3.1), "ochre", seed=6, sub=2, square=2.4, rough=.018)
    thigh = paint(thigh, [("wood", lambda a, b, c: b - .75 + .5 * np.sin(a * 1.5 + 1) * np.sin(c * 1.8)), ("brick_dark", lambda a, b, c: b - 1.55 + .35 * np.sin(a * 2.3) + .3 * np.sin(c * 2.9 + 1))])
    t.add(m.move(m.rotate(m.rotate(thigh, "z", 12), "y", 30), -1.2, 4.0, -.6))
    leg = _drumstick((0, 0, 0), 0)
    t.add(m.move(m.rotate(m.rotate(leg, "x", 9), "y", 52), 2.0, 4.0, 1.9))
    x, z = at(3)
    dish = lambda a, b: .85 + 4.4 * max(0, 1 - (a * a + b * b) / 28.7) ** .62
    g = Flesh().ball((x, dish(0, 0) - .1, z), (2.0, .38, 1.9), .5)                    # it lies on the heap as thin as it is, in three runs
    for run in (((.4, .8), (1.0, 2.2), (1.5, 3.6), (1.7, 4.6)), ((-.8, .4), (-2.2, .9), (-3.6, 1.2), (-4.5, 1.6)), ((.6, -.6), (1.4, -2.0), (1.8, -3.4)), ((-.6, -.6), (-1.6, -2.2), (-2.0, -3.0))):
        g.tube([(x + a, dish(a, b), z + b) for a, b in run], [(1.15 - .12 * j, .34) for j in range(len(run))], .6)
    t.add(g.skin("wood_dark", cell=.36, faces=300, tone=.10))
    return metres(t)


def samp_beans():
    """Samp and beans, cooked till it is creamy, in an enamel bowl."""
    t = _new("food_samp_beans_a", 60)
    bowl = [(0, 0), (6.4, 0), (6.6, .8), (9.6, 2.6), (12.2, 5.6), (13.4, 8.2), (13.9, 8.6), (13.6, 9.0), (12.9, 8.6), (11.6, 5.8), (0, 5.4)]
    t.add(m.lathe(bowl, 32, "sign_white", colours=["sign_white"] * 5 + ["blue"] * 3 + ["sign_white"] * 2))
    rnd = random.Random(8)
    f = Flesh().ball((0, 6.6, 0), (12.0, 3.0, 12.0), 1)
    top = lambda x, z: 6.6 + 3.0 * math.sqrt(max(.02, 1 - (x * x + z * z) / 144))
    bits = []
    for i in range(82):
        a, r = i * 2.4, 11.2 * math.sqrt((i + .4) / 82)
        x, z = r * math.cos(a) + rnd.uniform(-.2, .2), r * math.sin(a) + rnd.uniform(-.2, .2)
        what = ("sign_white", "brick", "sign_white", "cream", "wood", "sign_white", "sign_white", "maroon", "cream")[i % 9]
        s = (1.10, .72, .92) if what in ("sign_white", "cream") else (1.12, .66, .70)
        if rnd.random() < .5:
            s = (s[2], s[1], s[0])
        bits.append(((x, top(x, z) + .16, z), s, what))
    t.add(stew(f, bits, "sand", .44, 2100, k=.28, tone=.12))
    s = spoon(23.0, 2.9, 1.1, 8.0, "wood", .62, .95, .7, .5)
    t.add(m.move(m.rotate(m.rotate(s, "z", 27), "y", 24), 1.0, 8.5, 1.4))
    return metres(t)


def _caterpillar(long, bend, rnd):
    """A dried mopane worm along x, lying: ringed, grey to black, with small pale spots along its sides."""
    n, k = 9, 5
    pts = [(long * (i / (n - 1) - .5), 0, bend * (1 - (2 * i / (n - 1) - 1) ** 2)) for i in range(n)]
    fat = [.40, .66, .58, .72, .62, .72, .60, .58, .32]
    lift, dark = rnd.uniform(-.06, .06), rnd.random() < .5
    row = ("wood_dark", "charcoal", "ash", "charcoal", "charcoal", "ash", "charcoal", "charcoal") if dark else ("wood_dark", "bark", "charcoal", "ash", "charcoal", "bark", "charcoal", "bark")
    spot = rnd.randrange(5)
    return loft(rope(pts, [(r, r * .92) for r in fat], k), "charcoal", colour=lambda i, s: ("sand" if (i in (2, 5) and s == spot) else row[i]), tone=lambda i, s: lift + (.06 if row[i] == "charcoal" else -.12), caps=("wood_dark", "charcoal"))


def mopane():
    """Mopane worms, dried, in a clay bowl: a delicacy from the north of the country."""
    t = _new("food_mopane_a", 60)
    bowl = [(0, 0), (4.6, 0), (4.9, .5), (7.6, 2.0), (9.3, 4.4), (9.7, 5.6), (9.5, 6.0), (9.0, 5.7), (8.3, 4.2), (0, 3.6)]
    t.add(m.lathe(bowl, 30, "tile_dark", colours=["tile_dark", "tile_dark", "tile_dark", "tile_dark", "cream", "tile_dark", "tile_dark", "tile_dark", "maroon"]))
    rnd = random.Random(11)
    high = lambda x, z: 3.1 * max(0, 1 - (x * x + z * z) / 78) ** .6
    t.add(mound(7.0, high, "bark", y=3.5, rings=3, sides=16, rough=.15))
    n = 48
    for i in range(n):
        a, r = i * 2.4, 7.4 * math.sqrt((i + .3) / n)
        x, z = r * math.cos(a), r * math.sin(a)
        worm = _caterpillar(rnd.uniform(4.0, 5.2), rnd.uniform(-.9, .9), rnd)
        m.rotate(worm, "x", rnd.uniform(-30, 30))
        m.rotate(worm, "z", rnd.uniform(-10, 10) - 2.6 * r * math.cos(a - (turn := a + math.pi / 2 + rnd.uniform(-.45, .45) if r > 5 else rnd.uniform(0, math.tau))))
        t.add(m.move(m.rotate(worm, "y", -math.degrees(turn)), x, 4.35 + high(x, z), z))
    for x, z, a in ((9.9, 6.3, 30), (6.2, 9.6, 160)):
        t.add(m.move(m.rotate(on_ground(_caterpillar(4.8, .8, rnd)), "y", a), x, 0, z))
    return metres(t)


def morogo_pot():
    """Morogo, wild greens cooked down with onion and tomato, in an iron pot."""
    t = _new("food_morogo_pot_a", 60)
    pot = [(0, 0), (8.4, 0), (10.6, 1.6), (12.2, 5.4), (12.0, 9.4), (11.6, 10.8), (12.6, 11.4), (12.6, 12.0), (11.2, 12.0), (10.9, 10.6), (10.9, 8.6), (0, 8.4)]
    t.add(m.lathe(pot, 30, "charcoal", tone=.05))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 11.6, 9.0, -3.0), (s * 14.6, 9.8, -2.4), (s * 14.6, 9.8, 2.4), (s * 11.6, 9.0, 3.0)], .75, "charcoal", sides=8))
    rnd = random.Random(5)
    f = Flesh().ball((0, 8.8, 0), (10.6, 3.2, 10.6), 1)
    top = lambda x, z: 8.8 + 3.2 * math.sqrt(max(.02, 1 - (x * x + z * z) / 112))
    for i in range(30):
        a, r = i * 2.4, 9.2 * math.sqrt((i + .4) / 30)
        x, z = r * math.cos(a), r * math.sin(a)
        f.ball((x, top(x, z), z), (rnd.uniform(1.4, 2.6), .85, rnd.uniform(1.2, 2.2)), .5)
    t.add(f.skin("leaf_dark", [("leaf", lambda x, y, z: np.sin(x * 1.3 + z * .8) + np.sin(z * 1.7 - x * .5 + 2) - .75), ("tank_green", lambda x, y, z: np.sin(x * 1.1 - z * 1.3 + 4) + np.sin(z * .9 + x * 1.6) - 1.15)], cell=.55, faces=1100))
    for i in range(24):                                       # leaves that kept their shape, limp on the heap
        a, r = i * 2.4 + .9, 8.4 * math.sqrt((i + .5) / 24)
        x, z, q = r * math.cos(a), r * math.sin(a), rnd.uniform(0, math.tau)
        long, wide, bend = rnd.uniform(4.2, 6.4), rnd.uniform(1.0, 1.7), rnd.uniform(.4, 1.1)

        def at(u, v, x=x, z=z, q=q, long=long, wide=wide, bend=bend):
            s, w = (u - .5) * long, (v - .5) * 2 * wide * math.sin(math.pi * (.08 + .88 * u)) ** .8
            px, pz = x + s * math.cos(q) - w * math.sin(q), z + s * math.sin(q) + w * math.cos(q)
            return (px, top(px, pz) + .95 + .25 * math.sin(u * 7 + q) - .35 * bend * abs(2 * v - 1), pz)
        t.add(sheet(at, 4, 2, .26, ("leaf_dark", "leaf", "leaf_dark", "tank_green")[i % 4], tone=lambda i, j, k=rnd.uniform(-.06, .08): k))
    on = lambda q: (lambda a, r: (r * math.cos(a), top(r * math.cos(a), r * math.sin(a)) + 1.15, r * math.sin(a)))(q.uniform(0, math.tau), 8.6 * math.sqrt(q.random()))
    t.add(shreds(26, on, 3.0, .24, ("sign_white", "cream", "peach"), 7, curl=.7, lie=.12))
    for i in range(13):                                       # tomato
        c = on(rnd)
        t.add(chunk((c[0], c[1] - .1, c[2]), (1.15, .62, .9), ("lamp_red", "red", "orange")[i % 3], seed=i, sub=0, square=3, rough=.08, turn=(0, 47 * i, 0)))
    s = spoon(22.0, 2.6, 1.0, 7.0, "wood", .75, 1.0, .5, .6)
    t.add(m.move(m.rotate(m.rotate(s, "z", 33), "y", 40), .5, 11.8, 0))
    return metres(t)


def _dish(rows, sw, colours, n=36, p=4.5):
    out = []
    for y, w, d in rows:
        row = []
        for i in range(n):
            a = math.tau * (i + .5) / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
            row.append((w * q * c, y, d * q * s))
        out.append(row)
    return loft(out, sw, colour=lambda i, k: colours[i], caps=(sw, colours[-1]))


def bobotie():
    """Bobotie: spiced mince under a baked yellow custard with bay leaves; one helping is out."""
    t = _new("food_bobotie_a", 50)
    t.add(_dish([(0, 13.2, 8.4), (.7, 14.0, 9.2), (6.4, 15.6, 10.6), (7.0, 16.6, 11.6), (7.6, 16.6, 11.6), (7.5, 15.2, 10.2), (1.2, 13.4, 8.6)], "teal", ["teal", "teal", "teal", "teal", "sign_white", "sign_white", "sign_white"]))
    for s in (-1, 1):
        t.add(m.box(*sorted((s * 16.0, s * 18.4)), 6.2, 7.6, -4, 4, "teal", bevel=.5))
    # the outline of what is left: a corner is out, front right
    n, p = 40, 4.5
    def edge(w, d):
        out = []
        for i in range(n):
            a = math.tau * (i + .5) / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
            out.append((w * q * c, d * q * s))
        return out
    cx, cz = 4.2, 1.2
    def left(w, d):
        pts = [q for q in edge(w, d) if not (q[0] > cx and q[1] > cz)]
        k = next(i for i, q in enumerate(edge(w, d)) if q[0] > cx and q[1] > cz)
        ring = edge(w, d)
        i0 = next(i for i in range(n) if not (ring[i][0] > cx and ring[i][1] > cz) and (ring[i - 1][0] > cx and ring[i - 1][1] > cz))
        run = [ring[(i0 + j) % n] for j in range(n) if not (ring[(i0 + j) % n][0] > cx and ring[(i0 + j) % n][1] > cz)]
        return run + [(ring[(i0 + len(run)) % n][0] * .5 + run[-1][0] * .5, cz), (cx + .9, cz + .1), (cx + .1, cz + .9), (cx, run[0][1])]
    base = left(13.6, 8.8)
    low = [(a, 1.1, b) for a, b in base]
    mid = [(a, 5.0, b) for a, b in left(14.3, 9.35)]
    t.add(loft([low, mid], "wood", smooth=False, tone=lambda i, k: .04 * (k % 3 - 1)))
    rnd = random.Random(6)
    for i in range(34):                                       # the mince crumbles at the cut; a raisin, a sliver of almond
        along, h = rnd.uniform(0, 1), rnd.uniform(1.5, 4.6)
        c = (cx + along * 9.4, h, cz + .1) if i % 2 else (cx + .1, h, cz + along * 7.4)
        s = rnd.uniform(.55, .95)
        t.add(chunk(c, (s, s * .75, s * .9), ("wood", "meat", "brick", "wood", "maroon", "brick", "sand")[i % 7], seed=i, sub=0, square=2.6, rough=.12))
    for i in range(12):                                       # crumbs on the bottom
        t.add(chunk((rnd.uniform(5.6, 11.8), 1.45, rnd.uniform(2.6, 7.4)), (.65, .45, .55), ("wood", "meat", "yellow")[i % 3], seed=60 + i, sub=0, square=2.6, rough=.12))
    # the custard: thick, gold, browned in patches
    line = left(14.75, 9.75)
    marks = []
    inside = lambda x, z, r, k=1.3: abs(x) + k * r < 13.4 and abs(z) + k * r < 8.4 and not (x + k * r > cx - .6 and z + k * r > cz - .6)
    for i in range(400):
        x, z, r = rnd.uniform(-13, 13), rnd.uniform(-8, 8), rnd.uniform(.35, 1.25)
        if inside(x, z, r) and all(math.hypot(x - a, z - b) > 1.27 * (r + q) + .12 for a, b, q in marks):
            marks.append((x, z, r))
        if len(marks) > 44:
            break
    spots_ = [(("bread", "ochre", "ochre")[i % 3], [[(x + r * (1 + .25 * math.sin(3 * a + i)) * math.cos(a), z + r * .85 * (1 + .25 * math.sin(2 * a + i)) * math.sin(a)) for a in (math.tau * k / 9 for k in range(9))]]) for i, (x, z, r) in enumerate(marks)]
    t.add(m.prism(line, 4.95, 6.75, "yellow", axis="y", bevel=.35, tone=.10, paint_hi=dict(regions=spots_)))
    for x, z, a in ((-8.2, -2.8, 24), (-3.4, 4.0, -38), (5.4, -3.8, -14)):
        leaf = [(-3.7, 0), (-2.4, .72), (-.4, 1.12), (1.7, .82), (3.7, 0), (1.7, -.82), (-.4, -1.12), (-2.4, -.72)]
        t.add(m.move(m.rotate(m.rotate(m.prism(leaf, -.1, .42, "leaf_dark", axis="y", tone=.04) + m.box(-4.3, 3.2, .38, .84, -.14, .14, "leaf"), "z", 3), "y", a), x, 6.75, z))
    return metres(t)


def amasi_bowl():
    """Amasi: thick sour milk over crumbly pap."""
    t = _new("food_amasi_bowl_a", 60)
    bowl = [(0, 0), (4.6, 0), (4.9, .6), (7.6, 2.0), (9.4, 4.4), (10.0, 6.8), (9.8, 7.2), (9.4, 6.8), (8.7, 4.6), (0, 4.2)]
    t.add(m.lathe(bowl, 32, "ochre", colours=["ochre", "ochre", "brick", "brick", "ochre", "ochre", "cream", "cream", "cream"]))
    f = Flesh().ball((0, 5.3, 0), (8.9, .75, 8.9), .8)         # the milk, thick enough to hold its curds
    for i in range(20):
        a, r = i * 2.4 + 1.2, 7.6 * math.sqrt((i + .5) / 20)
        f.ball((r * math.cos(a), 5.75, r * math.sin(a)), (.95 + .3 * (i % 3), .42, .8 + .25 * (i % 2)), .5)
    t.add(f.skin("sign_white", cell=.42, faces=700, tone=.16))
    rnd = random.Random(3)
    g = Flesh().ball((-2.2, 5.4, -1.6), (4.6, 2.5, 4.0), 1)    # the pap: crumbs, large and small
    for i in range(44):
        a, u = i * 2.4, 1 - .95 * (i + .5) / 44
        q = math.sqrt(1 - u * u)
        s = rnd.uniform(.55, 1.05)
        g.ball((-2.2 + 4.5 * q * math.cos(a), 5.4 + 2.5 * u, -1.6 + 3.9 * q * math.sin(a)), (s, s * .8, s), .22)
    t.add(g.skin("cream", [("sand", lambda x, y, z: np.sin(x * 2.1 + z) + np.sin(z * 2.7 - x + y) - 1.35)], cell=.36, faces=1300, tone=.10))
    for i in range(16):
        a, r = rnd.uniform(-.4, 1.9), rnd.uniform(3.4, 6.8)
        t.add(chunk((r * math.cos(a), 6.15, r * math.sin(a)), (.55, .42, .5), "cream", seed=i, sub=0, square=2.6, rough=.12))
    # a runnel of milk over the pap
    h = Flesh().tube([(-1.4, 8.1, -1.6), (-.2, 7.9, .2), (.6, 6.9, 1.9), (1.2, 5.9, 3.2)], [(1.5, .55), (1.5, .55), (1.3, .5), (1.6, .4)], .8).ball((-1.9, 8.05, -1.9), (2.1, .6, 1.8), .8)
    t.add(h.skin("sign_white", cell=.42, faces=260, tone=.18))
    s = spoon(14.5, 1.9, .8, 5.0, "steel", .4, .85, .9, .3)
    t.add(m.move(m.rotate(m.rotate(s, "z", 27), "y", -34), 2.6, 5.9, 2.2))
    return metres(t)


def _scale(faces, k):
    for f in faces:
        f.pts = [m.mul(p, k) for p in f.pts]
    return faces


def braai_raw():
    """The tray that goes out to the fire: wors, chops, a steak and chicken, not yet cooked."""
    t = _new("food_braai_raw_a", 50)
    rows = [(0, 19.6, 12.4), (.5, 20.2, 13.0), (2.8, 21.6, 14.2), (3.2, 22.4, 15.0), (3.6, 22.4, 15.0), (3.4, 21.0, 13.6), (.9, 19.6, 12.4)]
    t.add(_dish(rows, "steel", ["steel", "steel", "steel", "steel", "galv", "galv", "galv"], p=5))
    y = .85
    pts = []
    for i in range(46):
        a = .6 + i / 45 * math.tau * 3.1
        r = 1.4 + 6.0 * i / 45 + 1.0 * max(0, i / 45 - .93) / .07
        pts.append((-11.4 + r * math.cos(a), y + 1.1, -3.6 + r * math.sin(a)))
    t.add(wors(pts, 1.08, "seat", 8, 5))
    for i, (x, z, q, tip) in enumerate(((2.2, -7.6, 196, 0), (3.6, 8.2, 172, 0), (2.8, .4, 184, 0))):
        c = m.rotate(m.rotate(raw_chop(0, i, 1.24), "z", -tip), "y", q)
        t.add(m.move(on_ground(c, 0), x, y + (1.45 if tip else 0), z))
    t.add(m.move(raw_steak(8, 3, 1.16), -11.6, y, 8.6))
    for i, (x, z, q) in enumerate(((14.6, -8.6, 84), (14.2, -2.8, 96), (14.6, 3.0, 86))):
        leg = raw_leg(i)
        t.add(m.move(m.rotate(_scale(leg, .72), "y", q), x - .6, y + 2.9, z))
    # half a lemon, a sprig of rosemary
    lemon = m.lathe([(0, -2.4), (.7, -2.3), (1.9, -1.6), (2.6, -.4), (2.65, .1), (2.3, .12), (2.05, .12), (0, .12)], 16, "yellow", colours=["yellow"] * 5 + ["cream", "lamp_amber"])
    t.add(m.move(m.rotate(m.rotate(lemon, "x", 48), "y", 20), 14.6, y + 2.0, 9.4))
    stem = [(-2.0, y + 2.2, 9.4), (1.4, y + 2.4, 7.6), (5.0, y + 2.4, 7.0), (8.6, y + 2.3, 8.6)]
    t.add(m.path_tube(stem, .22, "bark", sides=4))
    for i in range(26):
        q = i / 25 * 2.98
        k = min(2, int(q))
        p = m.add(stem[k], m.mul(m.sub(stem[k + 1], stem[k]), q - k))
        a = i * 2.4
        d = (.9 + .2 * math.cos(a), .9 * math.sin(a) * .6 + .3, 1.1 * math.cos(a))
        t.add(m.tube(p, m.add(p, m.mul(d, 1.25)), .17, ("leaf_dark", "leaf")[i % 2], segments=4, r1=.05, exact=True))
    return metres(t)


def spice_sacks():
    """Four open sacks at the spice trader's: turmeric, dried chillies, masala and coriander seed; two scoops."""
    t = cm("food_spice_sacks_a", 60, .25)
    rnd = random.Random(8)
    n = 16
    looks = (("thatch", "yellow", 27), ("sand", "red", 24), ("thatch", "tile", 27.5), ("sand", "ochre", 23.5))
    for q, (sack, spice, high) in enumerate(looks):
        x, r = -37.2 + 24.8 * q, 12.4
        rows = []
        for h, k in ((0, .84), (.03, .95), (.16, 1.02), (.42, 1.04), (.68, 1.0), (.86, .93), (.89, .99), (.95, 1.05), (1.0, 1.03), (1.02, .96), (.95, .89), (.84, .87)):
            rows.append([(x + r * k * (1 + .022 * math.sin(3 * a + q) + rnd.uniform(-.012, .012)) * math.cos(a), high * h + (.5 * math.sin(4 * a + q * 2) if h > .86 else 0), r * k * (1 + .022 * math.sin(2 * a + q)) * math.sin(a)) for a in (math.tau * i / n for i in range(n))])
        t.add(loft(rows, sack, tone=lambda i, k: (.022 if (i + k) % 2 else -.022), caps=(sack, "wood_dark")))
        y0 = high * .84
        top = lambda a, b, h=(7.6 if q % 2 == 0 else 4.6): h * max(0, 1 - (a * a + b * b) / 118) ** .85
        if q in (0, 2):                                       # ground: a smooth peak with a little slide in it
            t.add(m.move(mound(10.7, lambda a, b, top=top: top(a, b) + .22 * math.sin(a * 1.3 + b) , spice, y=y0, rings=5, sides=18, seed=q, rough=.10, tone=lambda i, k: .05 * math.sin(i * 1.4 + k * .9)), x, 0, 0))
        elif q == 1:                                          # dried chillies
            t.add(m.move(mound(10.7, top, "maroon", y=y0 - .6, rings=4, sides=18), x, 0, 0))
            for i in range(24):
                a, p = i * 2.4, 8.8 * math.sqrt((i + .4) / 24)
                c, turn, long = (x + p * math.cos(a), y0 + top(p, 0) - .05 + rnd.uniform(0, .25), p * math.sin(a)), rnd.uniform(0, math.tau), rnd.uniform(4.4, 6.0)
                b = rnd.uniform(-.9, .9)
                pod = loft(rope([(-long * .5, 0, 0), (-long * .32, .15, b * .5), (0, .3, b), (long * .3, .1, b * .5), (long * .5, -.2, -b * .3)], [.5, 1.0, .95, .62, .14], 4), ("red", "sign_red", "maroon")[i % 3])
                pod += m.tube((-long * .48, 0, 0), (-long * .48 - 1.1, .3, -.2), .18, "leaf", segments=4, exact=True)
                t.add(m.move(m.rotate(m.rotate(pod, "z", rnd.uniform(-16, 16)), "y", math.degrees(turn)), *c))
        else:                                                 # whole seed
            t.add(m.move(mound(10.7, top, "ochre", y=y0 - .2, rings=4, sides=18, rough=.22, smooth=False, colour=lambda i, k: ("ochre", "bread", "sand", "ochre")[(i * 3 + k) % 4]), x, 0, 0))
            for i in range(46):
                a, p = i * 2.4, 9.8 * math.sqrt((i + .4) / 46)
                s = rnd.uniform(.60, .84)
                t.add(m.lathe([(0, -s), (s * .9, -s * .3), (s * .8, s * .45), (0, s)], 5, ("bread", "sand", "ochre", "thatch")[i % 4], at=(x + p * math.cos(a), y0 + top(p, 0) + .1, p * math.sin(a)), exact=True))
    for x, y, turn, tip in ((-37, 30.4, -30, 26), (12.6, 31.0, -48, 24)):
        s = _scoop("steel", "wood_dark")
        t.add(m.move(m.rotate(m.rotate(_scale(s, .72), "z", tip), "y", turn), x, y, 1.4))
    return metres(t)


# ---------------------------------------------------------------- the street
def umbrella(x, z, high, r, colours, foot=True, n=8, drop=.34):
    """A market umbrella: canvas on ribs, a hanging edge, the pole down into a block of concrete."""
    ring = lambda q, y: [(x + q * math.cos(math.tau * (i + .5) / n), y, z + q * math.sin(math.tau * (i + .5) / n)) for i in range(n)]
    top, rim = high - 4, high - 4 - drop * r
    rows = [[(x, top + 1, z)], ring(r * .52, top - drop * r * .42), ring(r * .985, rim), ring(r, rim - 14), ring(r * .985, rim - 14), ring(r * .965, rim - 1.5), ring(r * .52, top - drop * r * .42 - 2.4), [(x, top - 2.6, z)]]
    out = loft(rows, colours[0], colour=lambda i, k: colours[k % 2], smooth=False)
    out += m.tube((x, 0 if not foot else 6, z), (x, high - 1, z), 2.2, "sign_white", segments=8) + m.lathe([(0, 0), (3.2, 0), (2.6, 3), (0, 5)], 8, "sign_white", at=(x, high - 5, z), exact=True)
    low = top - drop * r * .52 - 34
    out += m.lathe([(0, 0), (4, 0), (4, 5), (0, 5)], 8, "galv", at=(x, low, z), exact=True)
    for i in range(n):
        a = math.tau * (i + .5) / n
        p = (x + r * .54 * math.cos(a), top - drop * r * .44 - 2.6, z + r * .54 * math.sin(a))
        out += m.bar((x + 3 * math.cos(a), low + 3, z + 3 * math.sin(a)), p, 1.0, "galv")
    if foot:
        out += m.box(x - 19, x + 19, 0, 9, z - 19, z + 19, "concrete", bevel=2) + m.tube((x, 8, z), (x, 24, z), 3.2, "galv", segments=8)
    return out


def trestle(x0, x1, z0, z1, high, sw="wood", legs="galv_dark"):
    """A folding table: a board on two pairs of splayed steel legs."""
    out = m.box(x0, x1, high - 3, high, z0, z1, sw, bevel=.6)
    zc, w = (z0 + z1) / 2, (z1 - z0) / 2
    for x in (x0 + 14, x1 - 14):
        for s in (-1, 1):
            out += m.tube((x, high - 2.6, zc + s * (w - 9)), (x, 0, zc + s * (w - 3)), 1.5, legs, segments=6)
        out += m.tube((x, 26, zc - w + 4.6), (x, 26, zc + w - 4.6), 1.1, legs, segments=5)
        out += m.tube((x, 40, zc), (x + (18 if x < (x0 + x1) / 2 else -18), high - 2.6, zc), 1.0, legs, segments=5) + m.tube((x, 40, zc - w + 5.6), (x, 40, zc + w - 5.6), 1.0, legs, segments=5)
    return out


def _ball(c, r, seed, raw=False):
    """A vetkoek: fried brown, paler in a ring where it floated."""
    a, b = ("cream", "sign_white") if raw else ("ochre", "sand")
    rnd = random.Random(seed)
    out = m.lathe([(0, -.64), (.72, -.50), (1.0, -.10), (.97, .14), (.62, .56), (0, .70)], 8, a, exact=True, colours=[a, a, b, a, a], tone=rnd.uniform(-.06, .05))
    kx, kz = r * rnd.uniform(.94, 1.08), r * rnd.uniform(.92, 1.05)
    for f in out:
        f.pts = [(p[0] * kx, p[1] * r, p[2] * kz) for p in f.pts]
    return m.move(m.rotate(m.rotate(out, "z", rnd.uniform(-12, 12)), "y", rnd.uniform(0, 90)), *c)


def stall_vetkoek():
    t = cm("shop_stall_vetkoek_a", 50, .4)
    H = 78
    t.add(trestle(-88, 88, -30, 30, H))
    t.add(umbrella(12, -38, 226, 96, ("teal", "cream")))
    # a cloth over the front edge, in checks
    n = 12
    drop = lambda u, v: (-87 + 174 * u, H + .9 - 27 * max(0, v - .22) / .78, 26 + 5.2 * min(1, v / .22) + (.8 + 1.4 * v) * math.sin(u * math.tau * 6) * (v > .3))
    t.add(sheet(drop, 24, 3, .5, "sign_white", colour=lambda i, j: "orange" if (i // 2 + j) % 2 else "sign_white"))
    # the ring burner, the wide pan of oil, vetkoeke swimming in it
    x, z = -52, -3
    for i in range(3):
        a = math.tau * i / 3 + .5
        t.add(m.path_tube([(x + 25 * math.cos(a), H - .2, z + 25 * math.sin(a)), (x + 22 * math.cos(a), H + 9, z + 22 * math.sin(a)), (x + 9 * math.cos(a), H + 9, z + 9 * math.sin(a))], 1.0, "charcoal", sides=5, up=(-math.sin(a), 0, math.cos(a))))
    t.add(m.lathe([(0, 2.6), (10, 2.6), (12, 4), (12, 6), (10, 6.6), (0, 6.6)], 12, "steel", at=(x, H, z)), m.tube((x, H - .2, z), (x, H + 4, z), 4, "charcoal", segments=8))
    for i in range(10):
        a = math.tau * (i + .5) / 10
        t.add(m.lathe([(0, 0), (1.2, .9), (.9, 2.0), (0, 3.6)], 5, "sky", at=(x + 9.5 * math.cos(a), H + 6.3, z + 9.5 * math.sin(a)), exact=True))
    t.add(m.lathe([(0, 9.4), (20, 9.4), (25.5, 12.6), (28, 19), (28.6, 19.6), (27.4, 20), (25, 16.4), (0, 16.4)], 14, "charcoal", at=(x, H, z), colours=["black", "black", "charcoal", "charcoal", "steel", "steel", "lamp_amber"]))
    for s in (-1, 1):
        t.add(m.path_tube([(x + s * 27.4, H + 17.4, z - 5), (x + s * 32, H + 19.6, z - 4), (x + s * 32, H + 19.6, z + 4), (x + s * 27.4, H + 17.4, z + 5)], .9, "charcoal", sides=6))
    for i, (a, r) in enumerate(((.3, 15), (1.5, 14.5), (2.6, 15.5), (3.9, 15), (5.1, 15), (0, 1))):
        t.add(_ball((x + r * math.cos(a), H + 17.6, z + r * math.sin(a)), 6.2, i, raw=i in (2,)))
    lift = m.tube((0, 0, 0), (38, 0, 0), .8, "steel", segments=6) + m.lathe([(0, -.5), (6, -.5), (7, .5), (6.4, .9), (0, .3)], 12, "steel", at=(-5, 0, 0))
    t.add(m.move(m.rotate(m.rotate(lift, "z", 27), "y", 42), x + 9, H + 19.5, z + 8))
    # the baking tray with paper, piled high
    x, z = 14, 3
    t.add(m.move(m.rotate(m.frame(-24, 24, -16, 16, 0, 4.4, 1.4, "galv"), "x", -90), x, H - .1, z), m.box(x - 24.4, x + 24.4, H - .1, H + 2.3, z - 16.4, z + 16.4, "galv"))
    t.add(m.box(x - 22.4, x + 22.4, H + 2.2, H + 5.6, z - 14.4, z + 14.4, "sign_white", bevel=.6))
    k = 0
    for layer, (nx, nz) in enumerate(((4, 3), (3, 2), (2, 1))):
        for i in range(nx):
            for j in range(nz):
                t.add(_ball((x + (i - (nx - 1) / 2) * 11.4, H + 8.0 + 6.9 * layer, z + (j - (nz - 1) / 2) * 10.4), 6.1, 20 + k))
                k += 1
    # dough in an enamel basin under a cloth
    x, z = 62, -8
    t.add(m.lathe([(0, 0), (11, 0), (19, 12), (20, 12.4), (19.4, 13), (18, 11.6), (0, 9)], 14, "sign_white", at=(x, H - .1, z), colours=["sign_white", "sign_white", "blue", "blue", "sign_white", "cream"]))
    t.add(m.move(mound(17.4, lambda a, b: 7.5 * max(0, 1 - (a * a + b * b) / 320) ** .5, "cream", rings=4, sides=16, tone=lambda i, k: .14), x, H + 10, z))
    # mince in a pot with a spoon, and paper bags
    x, z = 50, 19
    t.add(m.lathe([(0, 0), (8, 0), (8.4, .8), (8.4, 9.4), (8.8, 9.8), (7.8, 9.8), (7.8, 7.6), (0, 7.6)], 12, "red", at=(x, H - .1, z), colours=["red"] * 6 + ["meat"]))
    t.add(m.move(mound(7.7, lambda a, b: 2.6 * max(0, 1 - (a * a + b * b) / 62) ** .6, "meat", rings=4, sides=14, rough=.45, smooth=False, colour=lambda i, k: ("meat", "brick", "meat", "orange", "brick")[(i * 3 + k * 2) % 5]), x, H + 7.4, z))
    t.add(m.tube((x + 2, H + 8, z), (x + 13, H + 21, z + 3), .7, "wood", segments=6))
    for i in range(3):
        t.add(m.move(m.rotate(m.box(-8, 8, 0, 1.0, -5.5, 5.5, "sand", tone=.05 * i), "y", 8 * i - 6), 73, H - .1 + .95 * i, 20))
    # under the table: the gas, a bucket of water with a lid, the crate to sit on
    t.add(gas_bottle(-58, -8, 15, 42))
    t.add(cord([(-58, 45, -8), (-50, 52, -16), (-44, 60, -30), (-46, 74, -33), (-50, H + 3, -31.6), (-52, H + 3.6, -14)], .9, "orange", 3, 6))
    t.add(m.lathe([(0, 0), (12, 0), (15, 30), (15.8, 30), (15.8, 33), (3, 34), (0, 34)], 12, "sky", at=(50, 0, -6), colours=["sky", "sky", "sign_white", "sign_white", "sign_white", "sign_white"]))
    t.add(m.box(-30, 4, 0, 30, -86, -58, "wood", bevel=1.5), *[m.box(-31, 5, y, y + 6, -87, -57, "wood_dark") for y in (4, 20)])
    return metres(t)


THINGS = {
    "shop_stall_vetkoek_a": stall_vetkoek,
    "food_sevencolours_a": seven_colours, "food_samp_beans_a": samp_beans, "food_morogo_pot_a": morogo_pot, "food_bobotie_a": bobotie,
    "food_amasi_bowl_a": amasi_bowl, "food_mopane_a": mopane, "food_braai_raw_a": braai_raw, "food_spice_sacks_a": spice_sacks,
}
