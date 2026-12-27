"""Shops you work in, in centimetres: the gas cage and the crates outside, the takeaway counter, the braai-shop grill, the mealie
drum. No brand on anything, no price, no money."""
import math
import random

import numpy as np

from kit import mesh as m
from things.common import cm, metres
from things.food import _leaf, chunk, knife, loft, mound, paint, wors
from things.home import bricks
from things.housing import _ring
from things.market import _round, gas_bottle, glass, pocket, raw_chop


def cage_gas():
    t = cm("shop_cage_gas_a", 50, .35)
    X, Z, y0, mid, top = 75, 38, 10, 82, 150
    for x in (-X + 2, X - 2):
        for z in (-Z + 2, Z - 2):
            t.add(m.box(x - 2, x + 2, 0, top, z - 2, z + 2, "charcoal"), m.box(x - 4.5, x + 4.5, 0, 1.4, z - 4.5, z + 4.5, "charcoal"))
    for y in (y0, mid):
        t.add(m.box(-X + .4, X - .4, y - 2.4, y, -Z + .6, Z - .6, "galv_dark"))
    for y in (y0 + 1, mid - 1, top - 2):
        for s in (-1, 1):
            t.add(m.box(-X + 3.6, X - 3.6, y - 2, y + 2, *sorted((s * (Z - .4), s * (Z - 3.6))), "charcoal"), m.box(*sorted((s * (X - .4), s * (X - 3.6))), y - 2, y + 2, -Z + 3.6, Z - 3.6, "charcoal"))
    # the mesh: welded wire on all four sides
    for s in (-1, 1):
        for i in range(1, 13):
            x = -X + 2 * X * i / 13
            t.add(m.bar((x, y0, s * (Z - 1.6)), (x, top - 1, s * (Z - 1.6)), .55, "steel"))
        for i in range(1, 7):
            z = -Z + 2 * Z * i / 7
            t.add(m.bar((s * (X - 1.6), y0, z), (s * (X - 1.6), top - 1, z), .55, "steel"))
        for y in (24, 38, 52, 66, 96, 110, 124, 138):
            t.add(m.bar((-X + 2, y, s * (Z - 2.0)), (X - 2, y, s * (Z - 2.0)), .55, "steel"), m.bar((s * (X - 2.0), y, -Z + 2), (s * (X - 2.0), y, Z - 2), .55, "steel"))
    # two gates in front, a hasp with a lock, hinges
    for s in (-1, 1):
        t.add(m.frame(*sorted((s * (X - 5.2), s * 2.4)), y0 + 5, top - 6, Z - .2, Z + 2.2, 2.0, "charcoal"))
        for y in (26, 82, 132):
            t.add(m.tube((s * (X - 2.6), y - 4, Z + 1.4), (s * (X - 2.6), y + 4, Z + 1.4), 1.5, "galv_dark", segments=6))
    t.add(m.box(-7, 7, 86, 90, Z + 1.8, Z + 3.6, "galv"))
    t.add(m.path_tube([(-1.7, 84, Z + 4.4), (-1.7, 89.4, Z + 4.4), (0, 91, Z + 4.4), (1.7, 89.4, Z + 4.4), (1.7, 84, Z + 4.4)], .6, "steel", sides=5), m.box(-3.2, 3.2, 78.6, 85, Z + 2.8, Z + 6.0, "ochre", bevel=.6))
    # the bottles, some places empty
    for i, z, sw in [(i, 17, "cream") for i in (0, 1, 2, 3)] + [(i, -17, ("galv", "cream", "galv")[i]) for i in (0, 1, 2)]:
        t.add(gas_bottle(-54 + 36 * i, z, 16.4, 58, sw, y0 - .1, 11))
    for i, z, sw in [(i, 17, "galv") for i in (0, 1, 3)] + [(i, -17, "cream") for i in (0, 2, 3)]:
        t.add(gas_bottle(-54 + 36 * i, z, 14.5, 44, sw, mid - .1, 10))
    # the roof of iron sheet, the two signs that belong on it
    n = 20
    wave = [(-X - 4 + (2 * X + 8) * i / n, 2.6 if i % 2 else 0.0) for i in range(n + 1)]
    t.add(m.strip(wave, 1.0, 0.0, 1.0, "galv", lambda s, h, k: (s, top + 1.6 + h - 3.2 * (k - .5), -Z - 5 + (2 * Z + 12) * k)))
    flame = [(0, 11.5), (2.4, 7.8), (4.6, 6.2), (5.0, 2.6), (3.0, -.6), (0, -1.6), (-3.0, -.6), (-5.0, 2.6), (-4.0, 5.4), (-2.4, 4.4), (-1.6, 8.0)]
    tri = lambda k, cy=4.2: [(k * a, cy + k * (b - 4.2)) for a, b in ((-15, -4.8), (15, -4.8), (0, 21.2))]
    sign = m.prism(m.rect(-19, -8, 19, 28), 0, 2.2, "sign_white", axis="z", paint_hi=dict(regions=[("red", [tri(1.0)]), ("yellow", [tri(.74, 5.6)]), ("black", [[(a * .82, 1.0 + b * .82) for a, b in flame]])]))
    t.add(m.move(sign, -37, 104, Z - 1.7))
    ring = [("red", [m.ngon(0, 0, 14, 28)]), ("sign_white", [m.ngon(0, 0, 10.8, 28)]), ("black", [m.rect(-8.2, -1.6, 4.6, 1.6)]), ("lamp_amber", [m.rect(4.6, -1.6, 7.6, 1.6)]), ("red", [[(-8.6, 6.7), (-6.7, 8.6), (8.6, -6.7), (6.7, -8.6)]])]
    t.add(m.move(m.prism(m.rect(-18, -18, 18, 18), 0, 2.2, "sign_white", axis="z", paint_hi=dict(regions=ring)), 37, 114, Z - 1.7))
    return metres(t)


def _crate(x, y, z, sw, turn=0.0, W=20, D=24, H=28):
    """An empty plastic crate: bands and posts, open between them, a hand hole in each end."""
    out = []
    for y0, y1, k in ((0, 7.5, .985), (11.5, 15.5, .985), (20.5, H, 1.0)):
        ring = []
        for q, s in ((y0, 0), (y1, 0), (y1, 1.6), (y0, 1.6)):          # a rectangle, its corners cut off
            a, b = W * k - s, D * k - s
            ring.append([(a, q, 3 - b), (a, q, b - 3), (a - 3, q, b), (3 - a, q, b), (-a, q, b - 3), (-a, q, 3 - b), (3 - a, q, -b), (a - 3, q, -b)])
        out += loft(ring, sw, loop=True)
    for s in (-1, 1):
        for a in (-.76, -.26, .26, .76):
            out += m.box(a * W - 1.5, a * W + 1.5, 1, H - 1, *sorted((s * (D * .985 - .4), s * (D * .985 - 1.5))), sw)
            out += m.box(*sorted((s * (W * .985 - .4), s * (W * .985 - 1.5))), 1, H - 1, a * D - 1.5, a * D + 1.5, sw)
    out += m.box(-W * .95, W * .95, 3.4, 4.8, -D * .95, D * .95, sw, tone=-.08)
    return m.move(m.rotate(out, "y", turn), x, y, z)


def crates_stack():
    t = cm("shop_crates_stack_a", 50, .3)
    rnd = random.Random(7)
    for x, row in ((-20.8, ("teal", "teal", "sand", "teal", "sand")), (20.8, ("sand", "sand", "teal"))):
        for k, sw in enumerate(row):
            t.add(_crate(x + rnd.uniform(-.6, .6), 27.6 * k, rnd.uniform(-1.2, 1.2), sw, rnd.uniform(-2, 2)))
    t.add(m.move(m.rotate(_crate(0, 0, 0, "galv_dark"), "y", 24), 21.5, 27.6 * 3, 1))
    return metres(t)


def tray(x0, x1, z0, z1, y, sw="steel", inside="galv", high=3.4, lip=1.6):
    """A baking tray lying at y."""
    w, d = (x1 - x0) / 2, (z1 - z0) / 2
    rows = [_round(0, w - lip, d - lip, 20, 7), _round(high, w, d, 20, 7), _round(high + .5, w, d, 20, 7), _round(high + .5, w - .6, d - .6, 20, 7), _round(1.0, w - lip - .5, d - lip - .5, 20, 7)]
    return m.move(loft(rows, sw, colour=lambda i, k: inside if i > 2 else None, caps=(sw, inside)), (x0 + x1) / 2, y, (z0 + z1) / 2)


def counter_takeaway():
    t = cm("shop_counter_takeaway_a", 45, .4)
    X, H = 100, 95
    holes = [(-94, -34, 12, 48, 40), (-94, -34, 53, 86, 40), (-28, 28, 12, 48, 40), (-28, 28, 53, 86, 40), (34, 94, 12, 48, 40), (34, 94, 53, 86, 40)]
    t.add(m.rotate(pocket(-X + 1, X - 1, 8, H - 3.6, -26, 24, holes, "cream"), "y", 180), m.box(-X + 4, X - 4, 0, 8.4, -20, 22, "charcoal"))
    # the front: painted boards below, a chequered band under the top
    for i in range(8):
        a = -X + 1 + 24.75 * i
        t.add(m.box(a + .4, a + 24.35, 9, 66, 25.6, 28.6, "maroon", bevel=.7, tone=(.02, -.03, 0)[i % 3]))
    n = 16
    checks = [("charcoal", [m.rect(-X + 1 + 2 * (X - 1) * i / n + .02, 69 + 9 * j + .02, -X + 1 + 2 * (X - 1) * (i + 1) / n - .02, 78 + 9 * j - .02)]) for i in range(n) for j in range(2) if (i + j) % 2]
    t.add(m.prism(m.rect(-X + .4, 68.4, X - .4, 88), 25, 28.8, "sign_white", axis="z", paint_hi=dict(regions=checks)))
    t.add(m.box(-X, X, H - 4, H, -34, 36, "steel", bevel=1.0))
    # the board over it: three blank panels in a wooden frame, on two posts behind
    for x in (-88, 88):
        t.add(m.box(x - 3, x + 3, H - .5, 236, -31, -25, "wood_dark"))
    t.add(m.box(-X, X, 182, 240, -25.4, -21, "wood_dark", bevel=.8))
    for i in range(3):
        x = -64.5 + 64.5 * i
        t.add(m.box(x - 30.4, x + 30.4, 186, 236, -21.4, -18.6, "charcoal"), m.box(x - 30.4, x + 30.4, 186, 236, -27.6, -25.0, "wood"))
    for x in (-60, 0, 60):                                    # lamps that light the board
        t.add(m.path_tube([(x, 239, -23), (x, 246, -22), (x, 247, -10), (x, 243, -6)], .9, "charcoal", sides=6, up=(1, 0, 0)), m.lathe([(0, 0), (2, 0), (5.4, -5), (5.0, -5.6), (0, -4.4)], 12, "ochre", at=(x, 244, -5), exact=True, colours=["ochre", "ochre", "ochre", "lamp_white"]))
    # the warmer: a glass box with two trays, a lamp inside, tongs beside it
    x0, x1, z0, z1, top = -90, -14, -22, 20, 152
    t.add(m.box(x0, x1, H - .2, H + 9, z0, z1, "steel", bevel=.8), m.box(x0, x1, top - 7, top, z0, z1, "steel", bevel=.8))
    for x in (x0 + 1.3, x1 - 1.3):
        for z in (z0 + 1.3, z1 - 1.3):
            t.add(m.box(x - 1.2, x + 1.2, H + 8, top - 6, z - 1.2, z + 1.2, "steel"))
    t.add(glass(m.box(x0 + 2, x1 - 2, H + 8.6, top - 6.6, z1 - 1.7, z1 - .9, "glass")))
    for x in (x0 + 1.3, x1 - 1.3):
        t.add(glass(m.box(x - .4, x + .4, H + 8.6, top - 6.6, z0 + 2, z1 - 2, "glass")))
    for i, sw in enumerate(("lamp_red", "charcoal")):
        t.add(m.lathe([(0, 0), (1.9, 0), (1.7, 1.8), (0, 1.8)], 10, sw, at=(-24 - 9 * i, H + 4.4, z1 - .3), axis="z"))
    t.add(m.box(x0 + 8, x1 - 8, top - 10, top - 6.6, -4, 2, "lamp_amber", tone=.2))
    t.add(tray(x0 + 3, x1 - 3, z0 + 3, z1 - 3, H + 8.8), m.box(x0 + 1.4, x1 - 1.4, H + 30.5, H + 32, z0 + 1, z1 - 2.4, "galv"), tray(x0 + 3, x1 - 3, z0 + 3, z1 - 3, H + 31.8))
    rnd = random.Random(5)
    for i in range(5):                                        # pies below, samoosas and russians above
        for j in range(2):
            t.add(_pie(-81 + 14.4 * i, H + 9.6, -8 + 13.6 * j, rnd.uniform(-8, 8)))
    for i in range(5):
        t.add(m.move(m.rotate(wors([(-9, 0, 0), (-3, .3, 1.0), (3, .3, 1.0), (9, 0, 0)], 2.1, "sausage", 7, i), "y", 90 + rnd.uniform(-8, 8)), -80 + 6.6 * i, H + 34.8, -1))
    for i in range(5):
        tri = m.prism([(-5.4, -3.4), (5.4, -3.4), (0, 6)], 0, 3.0, "bread", axis="y", bevel=.9)
        t.add(m.move(m.rotate(tri, "y", (0, 180)[i % 2] + rnd.uniform(-8, 8)), -42 + 4.6 * i, H + 32.8, (-7, 3)[i % 2]))
    # sauce, serviettes, a heap of paper bags and one order that waits
    for x, sw in ((2, "red"), (11, "ochre")):
        t.add(m.lathe([(0, 0), (3.4, 0), (3.6, 1), (3.6, 13), (2.8, 15), (1.5, 15.4), (.5, 20.4), (0, 20.5)], 12, sw, at=(x, H - .1, 22), exact=True))
    t.add(m.box(22, 35, H - .1, H + 11, 12, 24, "galv", bevel=.8), m.box(24, 33, H + 2, H + 9, 23, 25.4, "sign_white"))
    for i in range(3):
        t.add(m.move(m.rotate(m.box(-10, 10, 0, 1.6, -13, 13, "sand", tone=.05 * i), "y", 5 * i - 4), 82, H - .1 + 1.55 * i, 4))
    bag = [_round(h, w, d, 14, 5) for h, w, d in ((0, 9, 6), (.6, 9.6, 6.6), (12, 9.8, 6.8), (22, 9.8, 5.2), (25, 9.9, 2.0), (30, 9.9, 1.2))]
    t.add(m.move(m.rotate(loft(bag, "sand", tone=lambda i, k: .03 * (k % 2)), "y", -12), 55, H - .1, 12))
    # under the counter: stacks of boxes and cups
    for x in (-80, -62, -46):
        for k in range(3):
            t.add(m.box(x - 7.4, x + 7.4, 53 + 8.2 * k, 60.9 + 8.2 * k, -22, -6, "sign_white", bevel=1.0))
    for x in (-18, -4, 10):
        t.add(m.lathe([(0, 0), (3.4, 0), (4.6, 12), (4.6, 26), (0, 26)], 10, "lime", at=(x, 52.9, -15), exact=True, colours=["lime", "lime", "sign_white", "sign_white"]))
    for x, sw in ((44, "lamp_amber"), (62, "lamp_amber"), (80, "galv")):
        t.add(m.lathe([(0, 0), (7, 0), (7.6, 2), (7.6, 24), (6, 25.6), (0, 25.6)], 12, sw, at=(x, 11.9, -14), exact=True, colours=[sw, sw, sw, "sign_white", "sign_white"]))
    for x in (-64, 0):
        t.add(m.box(x - 21, x + 21, 11.9, 36, -22, 4, "wood", bevel=.8), m.box(x - 21.6, x + 21.6, 25, 30, -24, 4, "cream"))
    return metres(t)


def _pie(x, y, z, turn=0.0):
    """A square pie with a crimped edge and two cuts in its lid."""
    rows = [_round(h, w, w * .86, 16, 4) for h, w in ((0, 5.6), (.8, 6.3), (1.8, 6.3), (2.2, 5.2), (3.9, 4.6), (4.6, 3.2))]
    out = loft(rows, "bread", colour=lambda i, k: "ochre" if i > 2 else None, caps=("bread", "ochre"))
    for q in (-1.2, 1.2):
        out += m.box(q - .28, q + .28, 4.0, 5.2, -1.7, 1.7, "wood")
    return m.move(m.rotate(out, "y", turn), x, y, z)


def brickwork(x0, x1, y0, y1, seed=7, lay=24.0, course=8.6):
    """The pack's face brick, for a wall measured in centimetres."""
    return [(sw, [[(100 * a, 100 * b) for a, b in ring] for ring in rings]) for sw, rings in bricks(x0 / 100, x1 / 100, y0 / 100, y1 / 100, lay=(lay if x1 - x0 > 40 else 11.5) / 100, course=course / 100, seed=seed, share=.26)]


def grill_counter():
    """Where the meat you bought is braaied for you: a brick hearth under a steel hood, a serving top beside it."""
    t = cm("shop_grill_counter_a", 45, .4)
    X0, XM, X1, ZB, ZF = -125, 22, 125, -50, 40
    # the hearth: two piers, a slab over the wood store, low walls round the fire, the wall behind
    face = lambda x0, x1, y0, y1, s: dict(regions=brickwork(x0, x1, y0, y1, s))
    for x0, x1, s in ((X0, X0 + 24, 3), (XM - 24, XM, 4)):
        t.add(m.prism(m.rect(x0, 0, x1, 78), ZB + 12, ZF, "brick", axis="z", paint_hi=face(x0, x1, 0, 78, s)))
    t.add(m.prism(m.rect(X0, 0, XM, 172), ZB, ZB + 12.4, "brick", axis="z", paint_hi=face(X0, XM, 0, 172, 5), paint_lo=face(X0, XM, 0, 172, 6)))
    t.add(m.box(X0 - 1.6, XM + 1.6, 77.6, 85, ZB + 12, ZF + 2, "concrete", bevel=.8))
    for x0, x1 in ((X0, X0 + 12), (XM - 12, XM)):
        t.add(m.prism(m.rect(ZB + 12, 84.8, ZF, 104), x0, x1, "brick", axis="x", paint_lo=face(ZB + 12, ZF, 85, 104, 8), paint_hi=face(ZB + 12, ZF, 85, 104, 9)))
    t.add(m.prism(m.rect(X0 + 11.8, 84.8, XM - 11.8, 95), ZF - 11, ZF - .4, "brick", axis="z", paint_hi=face(X0 + 12, XM - 12, 85, 95, 2)))
    # wood in the store
    rnd = random.Random(9)
    for i, (x, y) in enumerate(((-92, 5.6), (-79, 5.6), (-66, 5.6), (-53, 5.6), (-40, 5.6), (-27, 5.6), (-14, 5.6), (-85.5, 15.8), (-72.5, 15.8), (-59.5, 15.8), (-46.5, 15.8), (-33.5, 15.8), (-79, 26), (-66, 26), (-53, 26))):
        r = 6.4 + rnd.uniform(-.4, .5)
        y += r - 5.8
        log = m.tube((x, y, ZB + 13), (x + rnd.uniform(-1, 1), y, ZF - 6 + rnd.uniform(-6, 4)), r, ("wood_dark", "bark")[i % 2], segments=6)
        t.add(m.recolour(log, "sand", lambda f, n, c: n[2] > .9))
    # coals, the grid, the meat
    t.add(m.box(X0 + 11, XM - 11, 84, 87.4, ZB + 12, ZF - 10, "charcoal"))
    for i in range(30):
        x, z = X0 + 18 + (XM - X0 - 36) * ((i % 10) + rnd.uniform(.1, .9)) / 10, ZB + 18 + (ZF - ZB - 34) * ((i // 10) + rnd.uniform(.1, .9)) / 3
        r = rnd.uniform(4.2, 6.4)
        t.add(m.blob((x, 88, z), (r, r * .62, r * .9), ("ember", "lamp_amber", "ember", "ash", "charcoal")[i % 5], subdiv=0, jitter=.14, seed=i))
    G = 100
    gx0, gx1, gz0, gz1 = X0 + 14, XM - 14, ZB + 15, ZF - 3
    t.add(m.move(m.rotate(m.frame(gx0, gx1, -gz1, -gz0, 0, 1.8, 1.8, "steel"), "x", -90), 0, G - 1.6, 0))
    for i in range(1, 22):
        x = gx0 + (gx1 - gx0) * i / 22
        t.add(m.bar((x, G - .7, gz0 - .5), (x, G - .7, gz1 + .5), .6, "steel"))
    for x in (gx0 + 8, gx1 - 8):                              # it stands on the front ledge and on irons in the wall
        t.add(m.box(x - 1.6, x + 1.6, 93, G - .2, ZF - 6, ZF - 3, "steel"), m.box(x - 1.6, x + 1.6, G - 4, G - .4, ZB + 11, ZB + 19, "steel"))
        t.add(m.path_tube([(x - 9, G, gz1 + 1), (x - 9, G + 3, gz1 + 7), (x + 9, G + 3, gz1 + 7), (x + 9, G, gz1 + 1)], .9, "charcoal", sides=5))
    pts = [((2.6 + 13.4 * i / 38) * math.cos(i / 38 * math.tau * 2.7) - 88, G + 2.2, (2.6 + 13.4 * i / 38) * math.sin(i / 38 * math.tau * 2.7) - 12) for i in range(39)]
    t.add(wors(pts, 2.1, "sausage", 7, 4))
    for k, (x, z, q) in enumerate(((-57, -20, 20), (-55, 4, -15), (-36, -14, 60))):
        t.add(m.move(_done(raw_chop(q, k, 2.0)), x, G - .3, z))
    for k, (x, z, q) in enumerate(((-38, 12, 80), (-14, -20, 95), (-13, -4, 84), (-14, 13, 97))):
        t.add(m.move(m.rotate(_leg(k), "y", q), x, G + 2.6, z))
    for z in (20, 26.6):
        t.add(wors([(-104 + 8 * i, G + 1.5, z + .9 * math.sin(i)) for i in range(5)], 2.0, "sausage", 7, int(z)))
    # the hood and its chimney; brackets hold it to the wall
    q = lambda y, k, zf: [((X0 + XM) / 2 + s * (XM - X0 - 8) / 2 * k, y, z) for s, z in ((-1, zf), (1, zf), (1, ZB + 11.6), (-1, ZB + 11.6))]
    t.add(loft([q(142, 1, ZF - 2), q(150, 1, ZF - 2), q(186, .22, ZB + 34), q(192, .22, ZB + 34)], "galv_dark", colour=lambda i, k: "galv" if i == 0 else None, smooth=False, caps=("charcoal", "galv_dark")))
    cx = (X0 + XM) / 2
    t.add(m.tube((cx, 190, ZB + 23), (cx, 214, ZB + 23), 8.6, "galv", segments=12), m.tube((cx, 200, ZB + 23), (cx, 202.4, ZB + 23), 10.4, "galv_dark", segments=12), m.lathe([(0, 0), (13, 0), (12.4, 1), (0, 7)], 14, "galv_dark", at=(cx, 217, ZB + 23)))
    for i in range(3):
        b = math.tau * i / 3
        t.add(m.bar((cx + 8 * math.cos(b), 211, ZB + 23 + 8 * math.sin(b)), (cx + 8 * math.cos(b), 218, ZB + 23 + 8 * math.sin(b)), .9, "galv_dark"))
    # tools hung from the hood's edge
    for x, sw in ((-104, "wood"), (-92, "wood"), (0, "wood")):
        t.add(m.tube((x, 146, ZF - 4), (x, 146, ZF + 2.6), .7, "charcoal", segments=5), m.tube((x, 147, ZF + 1.6), (x, 131, ZF + 1.6), 1.2, sw, segments=6), m.tube((x, 131.4, ZF + 1.6), (x, 112, ZF + 1.6), .7, "steel", segments=5))
    t.add(m.box(-95.4, -88.6, 106, 113.4, ZF + 1.2, ZF + 2.0, "steel"), m.bar((-104, 112.4, ZF + 1.6), (-101, 106, ZF + 1.6), .7, "steel"), m.bar((-104, 112.4, ZF + 1.6), (-107, 106, ZF + 1.6), .7, "steel"), m.box(-3, 3, 109, 113, ZF + .8, ZF + 2.4, "charcoal"))
    # the serving top: planks in front, a thick board, meat cut up on it, pap and relish
    t.add(m.prism(m.rect(X1 - 22, 0, X1, 84), ZB + 2, ZF - 4, "brick", axis="z", paint_hi=face(X1 - 22, X1, 0, 84, 11), paint_lo=face(X1 - 22, X1, 0, 84, 12)))
    for i in range(6):
        t.add(m.box(XM - .4, X1 - 21.6, 6 + 13 * i, 17.6 + 13 * i, ZF - 12, ZF - 8.4, "wood", tone=(.03, -.04, 0)[i % 3]))
    t.add(m.box(XM - .4, X1 - 21.6, 34, 37, ZB + 6, ZF - 11.6, "wood_dark"), m.box(XM + 1.8, X1 + 2, 83.6, 90, ZB + 2, ZF + 3, "wood_dark", bevel=1.2))
    y = 89.8
    t.add(m.box(38, 92, y, y + 4, -22, 24, "wood", bevel=1.0))
    for i in range(9):
        c = chunk((0, 0, 0), (4.2, 1.7, 3.0), "meat", seed=i, sub=1, square=3.4, rough=.05)
        m.recolour(c, "cream", lambda f, n, c_: n[0] > .6 and i % 2)
        t.add(m.move(m.rotate(c, "y", 40 * i), 50 + 9.5 * (i % 3) + rnd.uniform(-1, 1), y + 5.4, -8 + 9 * (i // 3) + rnd.uniform(-1, 1)))
    for i in range(6):
        t.add(m.move(m.rotate(m.tube((-1.4, 0, 0), (1.4, 0, 0), 2.0, "sausage", segments=8), "y", 30 * i), 83 + 3.4 * (i % 2), y + 5.9, -14 + 5.4 * i * .8))
    t.add(m.move(m.rotate(knife(30, "galv", "charcoal"), "y", -66), 46, y + 3.9, 18))
    for x, z, r, sw, food_, top in ((108, 14, 11, "sign_white", "sign_white", 5.4), (108, -14, 9.4, "red", "orange", 2.6)):
        t.add(m.lathe([(0, 0), (r * .5, 0), (r * .86, r * .42), (r, r * .82), (r * .93, r * .82), (r * .8, r * .5), (0, r * .5)], 13, sw, at=(x, y, z)))
        t.add(m.move(mound(r * .86, lambda u, v, r=r, top=top: top * max(0, 1 - (u * u + v * v) / (r * .88) ** 2) ** .6, food_, rings=4, sides=16, rough=.3, seed=int(r)), x, y + r * .58, z))
    t.add(m.lathe([(0, 0), (4.4, 0), (4.4, 20), (0, 20)], 12, "sign_white", at=(28, y, -28)), m.tube((28, y - .4, -28), (28, y + 26, -28), 1, "wood", segments=6))
    return metres(t)


def _leg(seed):
    """A drumstick off the fire."""
    out = m.lathe([(0, -7.0), (2.6, -6.2), (4.0, -3.6), (3.9, -.4), (2.4, 4.0), (1.4, 6.8), (0, 7.2)], 9, "ochre", axis="z", exact=True, colours=["ochre", "wood", "ochre", "ochre", "wood", "ochre"], tone=(.04, -.03, .0)[seed % 3])
    return out + m.lathe([(0, 6.0), (1.2, 6.4), (1.6, 7.8), (.9, 8.8), (0, 9.0)], 6, "cream", axis="z", exact=True)


def _done(faces):
    """The same cut, off the fire."""
    for f in faces:
        f.sw = {"seat": "meat", "peach": "wood_dark", "cream": "bread"}.get(f.sw, f.sw)
    return faces


def drum_mealies():
    """Half a steel drum on bricks, holes knocked in its foot for air, and mealies on the grid."""
    t = cm("shop_drum_mealies_a", 55, .25)
    for i in range(3):
        a = math.tau * i / 3 + .5
        t.add(m.move(m.rotate(m.box(-11, 11, 0, 8, -5.5, 5.5, ("brick", "brick_light", "brick")[i], bevel=.6), "y", 60 * i), 17 * math.cos(a), 0, 17 * math.sin(a)))
    R, y0, H = 28.5, 7.6, 84
    side = [(0, y0), (R, y0), (R + .9, y0 + .8), (R + .9, y0 + 2.4), (R, y0 + 3.4), (R, 25), (R, 30), (R + 1.4, 32), (R, 34), (R, 54), (R + 1.4, 56), (R, 58), (R, H - 2), (R + 1.0, H - 1), (R + .6, H), (R - 1, H - .4), (R - 1.4, 60), (0, 60)]
    shell = m.lathe(side, 24, "teal", colours=["teal"] * 14 + ["tile_dark", "charcoal", "charcoal"])
    rust = lambda x, y, z: .30 * (24 - y) / 10 + np.sin(3 * np.arctan2(z, x) + 1) * .09 + np.sin(7 * np.arctan2(z, x)) * .06 - 9 * (y > 59.99) * (np.hypot(x, z) < R - .5)
    burnt = lambda x, y, z: .22 * (y - 70) + np.sin(5 * np.arctan2(z, x) + 2) * .40 + np.sin(9 * np.arctan2(z, x)) * .15 - 9 * (np.hypot(x, z) < R - .5)
    t.add(paint(shell, [("tile_dark", rust), ("bark", burnt)], near=.04))
    for i in range(9):                                        # air holes, knocked in with a chisel
        t.add(m.move(m.rotate(m.prism(m.ngon(0, 0, 2.5, 8), R - 1.6, R + .5, "black", axis="z"), "y", 40 * i + 20), 0, 20.5, 0))
    rnd = random.Random(3)
    for i in range(22):                                       # coals
        a, r = i * 2.4, 20.5 * math.sqrt((i + .4) / 22)
        s = rnd.uniform(4.8, 6.6)
        t.add(m.blob((r * math.cos(a), 66 + rnd.uniform(-1, 2), r * math.sin(a)), (s, s * .8, s), ("ember", "lamp_amber", "charcoal", "ember", "ash")[i % 5], subdiv=0, jitter=.14, seed=i))
    t.add(m.tube((0, 59.8, 0), (0, 65, 0), 24, "charcoal", segments=14))
    for i in range(13):                                       # the grid
        x = -26 + 52 * i / 12
        z = math.sqrt(29.4 ** 2 - x * x)
        t.add(m.bar((x, H + .4, -z), (x, H + .4, z), .6, "steel"))
    t.add(_ring(0, H + .6, 0, 29.6, .9, "steel", axis="y", n=24, sides=5))
    for i, (z, turn, x) in enumerate(((-17, 8, 1), (-8.6, -6, -2), (0, 5, 1), (8.6, -4, -1), (17, 7, 2))):
        t.add(m.move(m.rotate(_cob(i), "y", turn + (180 if i % 2 else 0)), x, H + 3.2, z))
    # tongs hung on the rim
    t.add(m.path_tube([(-6, H - 1, R + 2.2), (-9, H - 20, R + 2.6), (-7, H - 36, R + 2.4)], .6, "steel", sides=5), m.path_tube([(-6, H - 1, R + 2.2), (-3, H - 20, R + 2.6), (-5, H - 36, R + 2.4)], .6, "steel", sides=5), m.path_tube([(-6, H - 2, R + 2.4), (-6, H + 1.4, R + 1.4), (-6, H + .8, R - 1)], .6, "steel", sides=5, up=(1, 0, 0)))
    return metres(t)


def _cob(seed, long=19.0, r=2.9, raw=False):
    """A mealie over the coals: rows of kernels, some black already, the husk pulled back for a handle."""
    rnd, n, k = random.Random(seed), 12, 8
    rows, x0 = [], -long * .5
    for i in range(n):
        q = i / (n - 1)
        fat = r * (1 - .62 * max(0, .5 - q) ** 1.5 * 2.2) * (1 if q < .92 else .9)
        rows.append([(x0 + long * q, fat * (1.06 if (j + i) % 2 else .95) * math.cos(math.tau * j / k), fat * (1.06 if (j + i) % 2 else .95) * math.sin(math.tau * j / k)) for j in range(k)])
    rows = [[(x0 - .8, 0, 0)]] + rows

    def colour(i, j):
        heat = math.sin(i * .8 + seed) + math.sin(j * 1.1 + i * .3 + seed) + rnd.uniform(-.7, .7)
        return "wood_dark" if heat > 1.35 and not raw else "ochre" if heat > .9 else ("yellow", "lamp_amber")[rnd.random() < .3]
    out = loft(rows, "yellow", colour=colour, smooth=False, caps=(None, "cream"))
    a = long * .5
    out += m.tube((a - .5, 0, 0), (a + 4.5, 0, 0), 1.1, "cream", segments=7)
    for s, up in ((-1, .6), (1, .8), (0, 1.6)):
        out += _leaf((a - .3, up * .8, s * 1.4), (a + 3.8, up * 1.2, s * 2.6), (a + 9.5, -1.2, s * 4.0), 1.9, ("lime", "leaf")[s == 0])
    return out


THINGS = {
    "shop_drum_mealies_a": drum_mealies, "shop_grill_counter_a": grill_counter, "shop_counter_takeaway_a": counter_takeaway,
    "shop_cage_gas_a": cage_gas, "shop_crates_stack_a": crates_stack,
}
