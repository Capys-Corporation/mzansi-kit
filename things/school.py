"""The school, in centimetres."""
import math
import random

from kit import mesh as m
from things.common import cm, corrugations, metres, on_side, window
from things.sport import book, cells, flat_book, grounded, loft, ribbon, sheet, soft, stroke


def _turned(faces):
    """What was made for the front wall, for the back wall."""
    return m.rotate(faces, "y", 180)


def _downpipe(x, z, top, out, sw="sign_white"):
    """From the gutter at the eaves back to the wall and down to the ground; out: which way the wall looks (1 or -1)."""
    g = m.path_tube([(x, top, z + out * .30), (x, top - .16, z + out * .30), (x, top - .42, z + out * .05), (x, .16, z + out * .05), (x, .05, z + out * .16)], .045, sw, sides=6, up=(1, 0, 0))
    for y in (.9, 1.9):
        g += m.box(x - .07, x + .07, y, y + .05, *sorted((z - out * .01, z + out * .115)), "galv_dark")
    return g


def _gutter(x0, x1, y, z, out, sw="sign_white"):
    """A half-round channel under the edge of a roof, open at the top."""
    line = [(.07 * math.cos(math.radians(a)), .07 * math.sin(math.radians(a))) for a in range(180, 361, 36)]
    line += [(.052 * math.cos(math.radians(a)), .052 * math.sin(math.radians(a))) for a in range(360, 179, -36)]
    return m.prism([(z + out * .07 + a, y + b) for a, b in line], x0, x1, sw, axis="x")


def _louvre(w, h, sw="sign_white"):
    """An air vent for a gable, facing +z, its middle on 0, 0."""
    g = m.frame(-w / 2, w / 2, -h / 2, h / 2, -.02, .05, .05, sw) + m.box(-w / 2, w / 2, -h / 2, h / 2, -.02, .006, "interior")
    n = max(3, int(h / .11))
    for i in range(n):
        y = -h / 2 + h * (i + .5) / n
        g += m.move(m.rotate(m.box(-w / 2, w / 2, -.01, .01, -.035, .035, sw), "x", 38), 0, y, .03)
    return g


def desk_double():
    t = cm("school_desk_double_a")
    for x in (-52, 52):                                       # iron side frames, desk and bench in one
        t.add(m.box(x - 1.8, x + 1.8, 0, 3.2, -47, 31, "charcoal", bevel=.6))
        t.add(m.tube((x, 1.6, 17), (x, 71.6, 22), 1.8, "charcoal", segments=5))
        t.add(m.tube((x, 1.6, -5), (x, 69.4, 0), 1.8, "charcoal", segments=5))
        t.add(m.tube((x, 1.6, -35), (x, 43, -35), 1.8, "charcoal", segments=5))
        t.add(m.path_tube([(x, 41.4, -46), (x, 41.4, -24), (x, 30, -8), (x, 24, 19)], 1.5, "charcoal", sides=6, up=(1, 0, 0)))
        t.add(m.tube((x, 68.2, -4), (x, 71.4, 28), 1.5, "charcoal", segments=5))
    t.add(m.tube((-52, 14, 17.8), (52, 14, 17.8), 1.5, "charcoal", segments=5))
    top = m.box(-60, 60, 0, 4, -21, 21, "wood", bevel=.8)
    for x in (-29, 29):                                       # a groove for the pens and an old inkwell hole
        top += m.box(x - 15, x + 11, 3, 4.5, 15.6, 17, "wood_dark", bevel=.3) + m.lathe([(1.7, 3.4), (2.9, 3.4), (2.9, 4.9), (1.9, 4.9)], 9, "wood_dark", at=(x + 17, 0, 16.3)) + m.lathe([(0, 3), (1.9, 3), (1.9, 4.3), (0, 4.3)], 9, "black", at=(x + 17, 0, 16.3))
    top += m.move(m.rotate(flat_book(15, 21, 1.6, "blue"), "y", 12), -30, 3.9, -3) + m.move(m.rotate(m.tube((-6, .7, 0), (7, .7, 0), .5, "yellow", segments=6) + m.tube((7, .7, 0), (8.6, .7, 0), .5, "cream", segments=6, r1=.1), "y", 60), -12, 3.8, -2)
    t.add(m.move(m.rotate(top, "x", -7), 0, 70, 13))
    t.add(m.box(-55, 55, 55.4, 57.4, -1, 24, "wood_dark"), m.box(-55, 55, 57, 60, 22.4, 24, "wood_dark"))                         # the shelf for books
    t.add(m.box(-60, 60, 42, 45.5, -48, -21, "wood", bevel=.8))
    y = 57.3                                                  # exercise books and a reader on the shelf
    for sw, h, turn in (("red", 2.4, 4), ("teal", 2.0, -5), ("yellow", 1.6, 3)):
        t.add(m.move(m.rotate(flat_book(16, 20, h, sw), "y", 180 + turn), 29, y, 10))
        y += h - .02
    t.add(m.move(m.rotate(flat_book(15, 21, 3, "orange"), "y", 176), -34, 57.3, 10))
    return metres(t)


def desk_single():
    t = cm("school_desk_single_a")
    t.add(m.box(-30, 30, 69, 72, 0, 46, "wood", bevel=.7))
    t.add(m.box(-26, 26, 55.6, 57, 9, 41, "galv"), m.box(-26, 26, 56.6, 61, 9, 10, "galv"), *[m.box(*sorted((s * 26, s * 24.8)), 56.6, 61, 9, 41, "galv") for s in (-1, 1)])     # a steel tray from leg to leg
    for x in (-26, 26):
        t.add(m.tube((x, 1.5, -1), (x, 1.5, 47), 1.4, "steel", segments=6))
        for z in (8, 40):
            t.add(m.tube((x, 1.4, z), (x, 70, z), 1.4, "steel", segments=5))
        for z in (-1, 47):                                    # rubber feet
            t.add(m.lathe([(0, 0), (1.9, 0), (1.9, 2.6), (1.4, 3.2), (0, 3.2)], 7, "rubber", at=(x, 0, z + (1.2 if z < 0 else -1.2))))
    t.add(m.tube((-26, 20, 40), (26, 20, 40), 1.2, "steel", segments=5))
    # the chair, pushed out a little, its back behind
    seat = [[(-19 + 38 * i / 6, 42.4 - 1.1 * math.sin(math.pi * i / 6) * (1 if j < 4 else .4) - (.9 if j == 5 else 0), -46 + 7.4 * j) for j in range(6)] for i in range(7)]
    t.add(sheet(seat, 1.6, "blue"))
    back = [[(-18 + 36 * i / 6, y, -48.6 - .176 * (y - 60) - 2.0 * math.sin(math.pi * i / 6)) for y in (59, 63, 69, 75, 77)] for i in range(7)]
    t.add(sheet(back, 1.4, "blue"))
    for x in (-17, 17):
        t.add(m.tube((x, .9, -10), (x * .88, 41.8, -13), 1.3, "steel", segments=5))
        t.add(m.path_tube([(x, .9, -53), (x * .9, 41, -44.4), (x * .9, 76, -50.6)], 1.3, "steel", sides=6, up=(1, 0, 0)))
        t.add(m.tube((x * .89, 40.6, -13), (x * .9, 40.6, -44), 1.1, "steel", segments=5))
        for z in (-9.9, -53.2):
            t.add(m.lathe([(0, 0), (1.8, 0), (1.7, 2.8), (0, 2.8)], 7, "rubber", at=(x, 0, z)))
    t.add(m.tube((-15, 41, -13), (15, 41, -13), 1.1, "steel", segments=5))
    t.add(m.move(m.rotate(flat_book(17, 24, 2.2, "red"), "y", 6), -7, 71.9, 25), m.move(m.rotate(flat_book(15, 21, 1.8, "yellow"), "y", 186), 2, 56.9, 26))
    t.add(m.tube((11, 72.5, 18), (15, 72.5, 32), .6, "teal", segments=6), m.tube((15, 72.5, 32), (15.5, 72.5, 33.7), .6, "cream", segments=6, r1=.12))
    return metres(t)


def chalkboard():
    t = cm("school_chalkboard_a")
    white, chalk = "sign_white", []
    line = lambda pts, sw=white, w=1.7: chalk.append((sw, [stroke(pts, w)]))
    ring = lambda x, y, r, sw=white, n=14, w=1.7: chalk.append((sw, [m.ngon(x, y, r, n, 90), m.ngon(x, y, r - w, n, 90)]))
    bow = lambda x, y, a, b, r0, r1, n=7: [(x + r0 * math.cos(math.radians(a + (b - a) * i / n)), y + r1 * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    # a sum: 2 + 3 = 5, and the same sum in apples under it
    line(bow(-98, 162, 165, -20, 6, 6) + [(-104, 148), (-91, 148)])
    line([(-82, 157), (-70, 157)]), line([(-76, 163), (-76, 157.9)]), line([(-76, 156.1), (-76, 151)])
    line(bow(-55, 162.6, 160, -78, 5.6, 4.9) + bow(-55, 153, 82, -160, 6.2, 5.4))
    line([(-42, 160), (-30, 160)]), line([(-42, 154), (-30, 154)])
    line([(-9, 167), (-18, 167), (-19, 159)] + bow(-14.4, 154.4, 118, -150, 6.6, 6.4))
    for i, x in enumerate((-101, -91, -63, -53, -43)):
        chalk.append(("red" if i < 2 else "lamp_amber", [m.ngon(x, 128, 4, 10)]))
        line([(x, 132.6), (x + 1.4, 136)], "lamp_green", 1.2)
    line([(-82, 128), (-72, 128)], w=1.4), line([(-77, 133), (-77, 128.8)], w=1.4), line([(-77, 127.2), (-77, 123)], w=1.4)
    line([(-108, 112), (-12, 112)], w=1.0)
    line([(2, 176), (2, 106)], w=.9)                          # shapes to learn: a triangle, a square and a circle
    chalk.append((white, [[(16, 142), (44, 142), (30, 168)], [(19.2, 143.8), (40.8, 143.8), (30, 163.8)]]))
    chalk.append(("sky", [m.rect(54, 142, 78, 166), m.rect(55.8, 143.8, 76.2, 164.2)]))
    ring(99, 154, 12.6, "yellow")
    for k, x in enumerate((30, 66, 99)):                      # lines to write on under every shape
        for i in range(2):
            line([(x - 12, 130 - 10 * i), (x + 12 - 5 * i, 130 - 10 * i)], w=1.1)
    # the board hangs on the two front legs and leans back with them
    B = []
    B += m.recolour(m.prism(m.rect(-120, 98, 120, 182), .6, 5, "tank_green", paint_hi=dict(regions=chalk)), "bread", lambda f, n, c: n[2] < -.9)
    B += m.frame(-118.6, 118.6, 99.4, 180.6, .8, 7.6, 5, "wood")
    for x in (-40, 40):                                       # battens behind it
        B += m.box(x - 4, x + 4, 97, 183, -1.4, 1.2, "wood")
    B += m.box(-114, 114, 136, 143, -1.4, 1.2, "wood")
    B += m.box(-118, 118, 91, 93.4, 5, 15, "wood", bevel=.4) + m.box(-118, 118, 93, 95.4, 13.4, 15, "wood", bevel=.3)       # the ledge
    for x, sw in ((-60, "sign_white"), (-46, "yellow"), (52, "sign_white"), (30, "sky")):
        B += m.tube((x, 94.3, 9), (x + 7, 94.3, 10), 1.0, sw, segments=6)
    B += m.box(70, 86, 93.0, 96, 7, 12.4, "cream", bevel=.5) + m.box(70, 86, 95.8, 98.6, 7, 12.4, "wood_dark", bevel=.6)
    for x in (-104, 104):
        B += m.box(x - 3, x + 3, 0, 187, -6.2, -1.2, "wood_dark", bevel=.6)
    B += m.box(-104, 104, 34, 39, -5, -2.4, "wood_dark")
    lean = 11
    m.move(m.rotate(B, "x", -lean), 0, .7, 0)
    t.add(B)
    top = 180 * math.cos(math.radians(lean)), -180 * math.sin(math.radians(lean)) - 5.6
    for x in (-104, 104):                                     # the back legs, their hinge and a chain that holds them
        t.add(loft([[(x + a * 3, y, z + b * 2.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z in ((0, -66), (top[0], top[1] - 1))], "wood_dark", smooth=False))
        t.add(m.tube((x - 4.4, top[0] - 3, top[1] - .6), (x + 4.4, top[0] - 3, top[1] - .6), 1.3, "steel", segments=7))
        t.add(m.path_tube([(x, 52, -13), (x, 45, -26), (x, 45, -40), (x, 52, -54)], .6, "steel", sides=5, up=(1, 0, 0)))
    t.add(m.box(-104, 104, 30, 35, -61.4, -58.6, "wood_dark"))
    return metres(t)


def bag():
    t = cm("school_bag_a", 60)
    def slab(x, z0, z1, y0, y1, sw, soft_=1.0, k=20):
        """A stuffed bag shape: round corners, fuller in the middle."""
        rows = []
        for y, f in ((y0, .84), (y0 + .06 * (y1 - y0), .95), (y0 + .3 * (y1 - y0), 1.0), (y0 + .65 * (y1 - y0), .99), (y0 + .9 * (y1 - y0), .92), (y0 + .98 * (y1 - y0), .80), (y1, .60)):
            rows.append([(x * f * math.copysign(abs(math.cos(a)) ** .42, math.cos(a)), y, (z0 + z1) / 2 + (z1 - z0) / 2 * f * soft_ * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))) for a in (math.tau * (i + .5) / k for i in range(k))])
        return loft(rows, sw)
    t.add(slab(15, -9.4, 8, 0, 39, "blue"), slab(12, 2, 12.4, 2.4, 18, "navy"))
    lid = [(-10.6, 34), (-11, 37.6), (-8, 40.4), (0, 41.0), (6, 40), (9.6, 36), (10.4, 31), (11.0, 27.4), (13.2, 23.4), (13.8, 20.4)]          # the flap: over the top and down the front
    line = soft(lid, 2)
    t.add(sheet([[(15.9 * q * (1 - .10 * (i / (len(line) - 1)) ** 3), y - 1.5 * abs(q) ** 6, z) for q in (-1, -.93, -.6, 0, .6, .93, 1)] for i, (z, y) in enumerate(line)], 1.3, "navy"))
    for x in (-6.6, 6.6):                                     # two thin straps, each through its buckle
        t.add(ribbon([(x, 28.6, 11.1), (x, 24, 13.9), (x, 19.6, 14.6), (x, 14, 13.5), (x, 10.4, 12.4)], 2.4, .5, "yellow", (1, 0, 0), steps=2))
        t.add(m.move(m.rotate(m.frame(x - 1.5, x + 1.5, -1.1, 1.1, -.35, .35, .5, "steel"), "x", 8), 0, 16.0, 14.3))
    t.add(m.path_tube([(-5.0, 39.6, -6), (-4.4, 43.0, -6.6), (0, 43.9, -6.8), (4.4, 43.0, -6.6), (5.0, 39.6, -6)], .8, "black", sides=6, up=(0, 0, 1)))
    for s in (-1, 1):                                         # padded straps to carry it by
        t.add(ribbon([(s * 5, 37.6, -8), (s * 6.4, 36, -13), (s * 8, 28, -15.4), (s * 9, 18, -15.2), (s * 10, 10, -12.8), (s * 11, 5, -7.6)], 4.4, 1.1, "charcoal", (1, 0, 0), steps=2))
    t.add(m.box(-9.4, 9.4, 26, 28.4, -16.6, -15.6, "charcoal"), m.box(-1.6, 1.6, 25.6, 28.8, -17.3, -15.2, "black", bevel=.3))
    # the water bottle in its own side pocket
    t.add(m.lathe([(0, 4), (3.0, 4), (3.0, 17), (2.4, 19.4), (1.6, 20.2), (1.6, 21), (1.9, 21), (1.9, 23.4), (0, 23.8)], 9, "lamp_green", at=(16.4, 0, -.6), colours=["lamp_green"] * 5 + ["sign_white"] * 4))
    t.add(m.lathe([(0, 2.6), (3.2, 2.6), (3.7, 4), (3.7, 12.6), (3.95, 12.6), (3.95, 13.6), (2.9, 13.6), (2.9, 8), (0, 8)], 9, "navy", at=(16.2, 0, -.6), colours=["navy", "navy", "navy", "yellow", "yellow", "yellow", "navy", "navy"]))
    return metres(t)


def books():
    t = cm("school_books_a")
    y = 0
    for sw, w, d, h, turn in (("red", 21.5, 30, 3.4, 184), ("blue", 21, 28, 2.4, -6), ("lamp_green", 19, 25, 3.2, 8), ("orange", 16, 22, 1.8, 166)):
        t.add(m.move(m.rotate(book(w, d, h, sw, .4), "y", turn), 0, y, 0))
        y += h - .02
    # a soft pencil case; its zip runs along the top and ends in a small tag
    k, rows = 14, []
    for i in range(9):
        q = -1 + 2 * i / 8
        f = max(1 - abs(q) ** 5 * .55, .2)
        rows.append([(9.4 * q, 3.0 + 2.9 * f * math.cos(a), 3.3 * f * math.sin(a)) for a in (math.tau * (j - .5) / k if j not in (0, 1) else (j - .5) * .24 for j in range(k))])
    pouch = loft(rows, "purple", lambda i, j: "sign_white" if j == 0 and 0 < i < 7 else "purple") + m.box(8.0, 10.6, 4.6, 5.0, -.5, .5, "yellow", bevel=.15)
    t.add(m.move(m.rotate(grounded(pouch), "y", 28), 21, 0, 8))
    for i, sw in enumerate(("yellow", "red", "sky")):         # sharpened, with a rubber at the end
        a, b = (11 + i * 4, .72, 17 + i * 2.9), (25 + i * 4, .72, 20 + i * 2.9)
        d = m.norm(m.sub(b, a))
        at = lambda q: m.add(b, m.mul(d, q))
        t.add(m.tube(a, b, .75, sw, segments=6, smooth=False), m.tube(m.add(a, m.mul(d, .1)), m.sub(a, m.mul(d, .9)), .75, "steel", segments=6), m.tube(m.sub(a, m.mul(d, .8)), m.sub(a, m.mul(d, 1.9)), .7, "pink", segments=6))
        t.add(m.tube(at(-.05), at(1.7), .75, "cream", segments=6, r1=.28, smooth=False), m.tube(at(1.65), at(2.4), .29, sw if sw != "yellow" else "charcoal", segments=6, r1=.06, smooth=False))
    apple = [(0, .9), (1.0, .35), (1.9, .1), (2.9, .7), (3.8, 2.2), (4.15, 3.8), (3.95, 5.2), (3.1, 6.3), (1.9, 6.6), (.9, 6.1), (0, 5.4)]
    t.add(m.lathe(apple, 12, "red", at=(-.5, y - .12, 0)), m.path_tube([(-.5, y + 5.2, 0), (-.4, y + 6.8, 0), (.2, y + 7.9, .2)], .24, "wood_dark", sides=5))
    leaf = [[(-.4 + 3.0 * q, y + 6.9 + 1.0 * math.sin(2.4 * q), w * .95 * math.sin(math.pi * min(q * .94 + .05, 1))) for w in (-1, 0, 1)] for q in (0, .3, .6, .85, 1)]
    t.add(sheet(leaf, .16, "leaf"))
    return metres(t)


def bell():
    t = cm("school_bell_a", 50, .14)
    # Follow the skirt back inside all the way up to the clapper mount.
    t.add(m.lathe([(0, 14.7), (3.8, 14), (5.4, 12), (6, 8), (7.4, 4), (9.5, 0),
                   (10.4, 0), (10.4, .7), (9.9, 1.3), (9.2, 1.6), (8.2, 3.5),
                   (7, 7), (6.4, 12.5), (5.5, 14.4), (4, 15.7), (2.3, 16.3), (0, 16.3)],
                  32, "ochre", colours=["wood_dark"]*5 + ["yellow"]*4 + ["ochre"]*4 + ["yellow"]))
    t.add(m.lathe([(0, .6), (1.7, 1.2), (2.1, 2.6), (1.7, 4), (.5, 4.5),
                   (.5, 15), (0, 15)], 16, "charcoal", exact=True))
    t.add(m.lathe([(0, 16), (2.2, 16), (2.2, 17.6), (1.6, 18), (1.4, 20), (2, 25),
                   (1.75, 28), (2.5, 29.5), (2.5, 30.5), (1.8, 31.9), (0, 32.4)],
                  20, "wood_dark", exact=True, colours=["yellow"]*3 + ["wood_dark"]))
    for y, r in ((2.5, 9.1), (11.8, 6.85), (19, 1.8)):
        t.add(m.lathe([(r-.7, y-.3), (r, y-.3), (r, y+.3), (r-.7, y+.3)], 24, "yellow"))
    return metres(t)


def gate():
    t = cm("school_gate_a", 45)
    ys = [0]                                                  # brick pillars, the mortar painted in the face itself
    for i in range(12):
        ys += [ys[-1] + 16.8] + ([ys[-1] + 18.75] if i < 11 else [])
    tint = ("brick", "brick_light", "brick", "brick_dark", "brick", "brick", "brick_light")
    for n, x in enumerate((-190, 190)):
        def paint(side, a, b, c, n=n):
            row = sum(1 for y in ys[1:] if y < b)
            left = (a if side in ("front", "back") else c) - (x if side in ("front", "back") else 0) < 0
            return "mortar" if row % 2 else tint[(row * 3 + 5 * left + 2 * len(side) + n) % 7]
        t.add(cells([x - 22, x + (4 if n else -4), x + 22], ys, [-22, 3, 22], paint))
        t.add(m.box(x - 27, x + 27, ys[-1] - 1, 232, -27, 27, "concrete", bevel=2), loft([[(x + a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, y in ((24, 231), (7, 240))], "concrete", smooth=False))
    for s in (-1, 1):                                         # two leaves of steel bars, hung on the pillars
        for y in (14, 100, 186):
            t.add(m.box(min(s * 4, s * 162), max(s * 4, s * 162), y, y + 6, -3, 3, "tank_green"))
        for i in range(9):
            x = s * (6 + 154 * i / 8)
            end = i in (0, 8)
            t.add(m.tube((x, 5 if end else 17, 0), (x, 198 if end else 203, 0), 2.6 if end else 1.5, "tank_green", segments=4, smooth=False))
            if not end:
                t.add(m.tube((x, 202.6, 0), (x, 211, 0), 2.6, "tank_green", segments=4, r1=.4, smooth=False))
        for y in (24, 176):
            t.add(m.tube((s * 164.6, y - 7, 0), (s * 164.6, y + 7, 0), 2.4, "steel", segments=6), m.box(*sorted((s * 163, s * 170)), y - 2, y + 2, -3, 3, "steel"))
        t.add(m.tube((s * 8, 0, 4.4), (s * 8, 40, 4.4), 1.3, "steel", segments=6), m.box(*sorted((s * 5, s * 11)), 30, 35, 0, 7, "steel"))                 # the bolt that drops into the ground
    t.add(m.box(-15, 15, 108, 113, 2.2, 6.4, "steel", bevel=.6), m.box(-4, 4, 98, 109, 3, 7.6, "lamp_amber", bevel=1))                      # a slide and a padlock
    band = [("navy", [m.rect(-196, 270, 196, 314)]), ("sign_white", [m.rect(-150, 294, 150, 304)]), ("yellow", [m.rect(-110, 279, 110, 286)])]
    t.add(m.prism(m.rect(-205, 262, 205, 322), 4.2, 9, "sign_white", paint_hi=dict(regions=band)))
    for x in (-190, 190):
        t.add(m.tube((x, 234, 0), (x, 318, 0), 4.4, "galv", segments=6))
    for y in (274, 310):                                      # what holds the board up, behind it
        t.add(m.box(-204, 204, y - 3, y + 3, 1, 4.6, "galv"))
    for x in (-95, 0, 95):
        t.add(m.box(x - 3, x + 3, 263, 321, 1.6, 4.6, "galv"))
    return metres(t)


def classroom_prefab():
    t = m.Thing("school_classroom_prefab_a", smooth_angle=40, ao_reach=0.8, ao_strength=0.32)
    W, D, Y0, H = 3.6, 2.9, 0.45, 3.0
    for x in (-3.3, -1.1, 1.1, 3.3):                          # it stands on blocks
        for z in (-2.6, 0, 2.6):
            t.add(m.box(x - .2, x + .2, 0, Y0, z - .2, z + .2, "concrete"))
    windows = ((-3.1, -1.9), (-1.5, -.3), (2.05, 3.25))
    behind = ((-3.05, -1.75), (-.65, .65), (1.75, 3.05))      # seen from outside, at the back
    hole = lambda rows: ([("interior", [m.rect(a + W, 1.0, b + W, 2.0)]) for a, b in rows], [])
    t.add(m.walls(-W, W, Y0, H + .02, -D, D, "cream", paint={"front": hole(windows), "back": hole(behind)}, levels=(.5,)))
    t.add(m.box(-W - .03, W + .03, Y0 - .06, Y0 + .16, -D - .03, D + .03, "blue"))
    for a, b in windows:
        t.add(window(a, Y0 + 1.0, b, Y0 + 2.0, D, frame="sign_white", panes=2, sill=None, bars=4, bar_sw="sign_white"))
    for a, b in behind:
        t.add(_turned(window(a, Y0 + 1.0, b, Y0 + 2.0, D, frame="sign_white", panes=3, sill=None, bars=0)))
    for x in (-1.7, .24, 1.75):                               # thin strips over the joints between the wall panels
        t.add(m.box(x - .035, x + .035, Y0 + .1, H - .02, D - .01, D + .028, "sand"))
    for x in (-1.2, 1.2):
        t.add(m.box(x - .035, x + .035, Y0 + .1, H - .02, -D - .028, -D + .01, "sand"))
    for s in (-1, 1):
        for z in (-1.0, 1.0):
            t.add(m.box(*sorted((s * (W - .01), s * (W + .028))), Y0 + .1, H - .02, z - .035, z + .035, "sand"))
        for z in (-D, D):                                     # corner posts
            t.add(m.box(s * W - .05, s * W + .05, Y0 + .1, H - .03, z - .05, z + .05, "sign_white"))
        t.add(on_side(m.move(_louvre(.7, .3), 0, H + .10, 0), "left" if s > 0 else "right", s * W))
    # one end has a window, the other an air conditioner on brackets
    t.add(on_side(window(-.6, Y0 + 1.0, .6, Y0 + 2.0, .012, frame="sign_white", panes=2, sill=None) + m.box(-.6, .6, Y0 + 1.0, Y0 + 2.0, -.01, .014, "interior"), "left", W))
    cool = m.box(-.42, .42, 1.2, 1.78, .06, .38, "sign_white", bevel=.02) + m.lathe([(0, .37), (.21, .37), (.21, .41), (.16, .41), (.16, .385), (0, .385)], 12, "charcoal", at=(-.12, 1.49, 0), axis="z") + m.box(.18, .36, 1.3, 1.68, .37, .405, "galv_dark")
    cool += [f for x in (-.3, .3) for f in m.box(x - .03, x + .03, 1.12, 1.21, -.01, .36, "steel")] + m.path_tube([(.34, 1.74, .2), (.34, 1.9, .12), (.34, 1.98, .04), (.34, 2.0, -.02)], .03, "black", sides=5)
    t.add(on_side(cool, "right", -W))
    t.add(m.box(.5, 1.45, Y0 + .02, Y0 + 2.05, D - .01, D + .06, "blue"), m.frame(.5, 1.45, Y0 + .1, Y0 + 2.05, D - .01, D + .085, .06, "sign_white"), m.box(1.28, 1.36, Y0 + 1.0, Y0 + 1.12, D + .05, D + .12, "steel"))
    t.add(m.box(.72, 1.23, Y0 + 1.35, Y0 + 1.8, D + .05, D + .085, "glass"))
    wave = corrugations(-W - .25, W + .25, .45, .05)
    for s in (-1, 1):
        t.add(m.strip(wave, .02, 0, 1, "galv", lambda x, h, k, s=s: (x, H + .62 + h - k * .62, s * k * (D + .35))))
        t.add(_gutter(-W - .2, W + .2, H - .01, s * (D + .29), s), _downpipe(s * (W - .22), s * D, H - .02, s))
    t.add(m.prism([(-.24, H + .60), (0, H + .70), (.24, H + .60), (.24, H + .575), (0, H + .66), (-.24, H + .575)], -W - .26, W + .26, "galv_dark", axis="x"))      # the ridge
    for x in (-W, W - .08):
        t.add(m.prism([(-D, H), (D, H), (0, H + .57)], x, x + .08, "cream", axis="x"))
    for i in range(3):                                        # steps and two rails
        t.add(m.box(.35, 1.6, 0, Y0 - i * .15, D + .06 + i * .3, D + .36 + i * .3, "concrete"))
    for x in (.3, 1.65):
        t.add(m.path_tube([(x, 0, D + .9), (x, .95, D + .9), (x, 1.4, D + .1), (x, 1.4, D - .01)], .03, "blue", sides=5, up=(1, 0, 0)))
    return t.settle()


def classroom_brick():
    t = m.Thing("school_classroom_brick_a", smooth_angle=40, ao_reach=1.0, ao_strength=0.34)
    W, D, H = 6.0, 3.2, 3.0
    front = D
    holes = ((-4.45, -3.2), (-2.7, -.25), (.25, 2.7), (3.2, 4.45))                                          # two classrooms, each with a door at its outer end
    behind = ((-5.5, -3.3), (-2.75, -.5), (.5, 2.75), (3.3, 5.5))
    side = ((-1.5, .1),)
    cut = lambda rows, off, a=1.0, b=2.2: ([("interior", [m.rect(x0 + off, a, x1 + off, b)]) for x0, x1 in rows], [])
    t.add(m.walls(-W, W, 0, H, -D, front, "brick", paint={"front": cut(holes, W), "back": cut(behind, W, 1.3), "left": cut(side, D)}, levels=(.9,)))
    t.add(m.box(-W - .02, W + .02, 0, .14, -D - .022, front + .022, "concrete"))
    for a, b in holes:
        t.add(window(a, 1.0, b, 2.2, front, frame="sign_white", panes=4 if b - a > 2 else 2, sill="concrete", bars=0))
    for a, b in behind:
        t.add(_turned(window(a, 1.3, b, 2.2, D, frame="sign_white", panes=4, sill="concrete", bars=0)))
    t.add(on_side(window(-1.5, 1.0, .1, 2.2, 0, frame="sign_white", panes=3, sill="concrete", bars=0), "left", W))
    for x in (-5.18, 5.18):                                   # the doors, with a small pane, and a blank number board next to each
        s = 1 if x > 0 else -1
        t.add(m.box(x - .47, x + .47, .12, 2.15, front - .01, front + .06, "blue"), m.frame(x - .47, x + .47, .20, 2.15, front - .01, front + .10, .06, "sign_white"))
        t.add(m.box(*sorted((x - s * .38, x - s * .30)), 1.05, 1.18, front + .05, front + .13, "steel"), m.box(x - .2, x + .2, 1.45, 1.95, front + .05, front + .085, "glass"))
        t.add(m.box(x - .22, x + .22, 2.3, 2.56, front - .01, front + .04, "yellow"))
    t.add(m.box(-W - .1, W + .1, 0, .14, front, front + 1.9, "concrete"))                                  # the corridor outside
    for i in range(5):                                        # its posts stand between the windows
        x = -5.9 + 2.95 * i
        t.add(m.box(x - .07, x + .07, .12, 2.72, front + 1.63, front + 1.77, "sign_white"), m.box(x - .12, x + .12, .12, .5, front + 1.58, front + 1.82, "concrete", bevel=.02))
    t.add(m.box(-W - .1, W + .1, 2.64, 2.80, front + 1.60, front + 1.80, "blue"))
    wave = corrugations(-W - .3, W + .3, .70, .06)
    ridge, back = (0.2, H + 1.15), -D - .4
    t.add(m.strip(wave, .02, 0, 1, "galv_dark", lambda x, h, k: (x, ridge[1] + h - k * (ridge[1] - 2.84), ridge[0] + k * (front + 2.1 - ridge[0]))))
    t.add(m.strip(wave, .02, 0, 1, "galv_dark", lambda x, h, k: (x, ridge[1] + h - k * (ridge[1] - H + .02), ridge[0] + k * (back - ridge[0]))))
    t.add(m.prism([(-.12, H + 1.10), (.2, H + 1.235), (.52, H + 1.10), (.52, H + 1.07), (.2, H + 1.19), (-.12, H + 1.07)], -W - .31, W + .31, "charcoal", axis="x"))
    t.add(_gutter(-W - .25, W + .25, H - .04, back + .06, -1), _gutter(-W - .25, W + .25, 2.85, front + 2.0, 1))
    t.add(_downpipe(-W + .25, -D, H - .05, -1), _downpipe(W - .25, -D, H - .05, -1), _downpipe(0, -D, H - .05, -1))
    t.add(m.box(-W, W, H - .01, H + .368, front - .06, front, "brick"), m.box(-W, W, H - .01, H + .09, -D, -D + .06, "brick"))
    for x in (-W, W - .12):
        t.add(m.prism([(-D, H - .02), (front, H - .02), (front, H + .401), (.2, H + 1.172), (-D, H + .125)], x, x + .12, "brick", axis="x"))
        t.add(m.prism([(front - .02, 2.62), (front + 1.8, 2.62), (front + 1.8, 2.84), (front - .02, H + .02)], x + .02, x + .10, "sign_white", axis="x"))
    t.add(on_side(m.move(_louvre(.8, .4), 0, H + .42, 0), "left", W, .2), on_side(m.move(_louvre(.8, .4), 0, H + .42, 0), "right", -W, .2))
    # the other end: a fire hose on its reel and a tap with a drain
    reel = m.lathe([(0, 0), (.09, 0), (.09, .04), (.33, .04), (.33, .07), (.27, .08), (.27, .19), (.33, .20), (.33, .23), (.08, .23), (.08, .26), (0, .26)], 16, "red", at=(-1.2, 1.45, -.01), axis="z", colours=["red"] * 5 + ["black"] + ["red"] * 5)
    reel += m.path_tube([(-.94, 1.35, .13), (-.90, .9, .12), (-.86, .7, .16)], .025, "black", sides=6) + m.tube((-.86, .72, .16), (-.85, .55, .17), .035, "steel", segments=7)
    tap = m.path_tube([(1.4, .05, .06), (1.4, 1.0, .06), (1.4, 1.02, .2), (1.4, .9, .22)], .028, "galv", sides=6, up=(1, 0, 0)) + m.box(1.32, 1.48, 1.05, 1.08, .06, .16, "blue") + m.tube((1.4, 1.0, .12), (1.4, 1.06, .12), .015, "steel", segments=5)
    tap += m.box(1.05, 1.75, 0, .22, -.02, .5, "concrete", bevel=.03) + m.box(1.14, 1.66, .18, .245, .06, .42, "concrete_dark")
    t.add(on_side(reel + tap, "right", -W))
    return t.settle()


def tuckshop():
    t = m.Thing("school_tuckshop_a", smooth_angle=45, ao_reach=0.6, ao_strength=0.32)
    W, D, H = 1.7, 1.3, 2.6
    a, b, y0, y1 = -1.25, 1.25, 1.0, 2.05
    dark = lambda x0, x1, u, v, off: ([("interior", [m.rect(x0 + off, u, x1 + off, v)])], [((0, .9), (2 * off, .9))])
    t.add(m.walls(-W, W, 0, H, -D, D, "yellow", paint={"front": dark(a, b, y0, y1, W), "right": dark(-.6, .4, 1.2, 1.95, D), "back": dark(-1.3, -.5, 1.35, 1.95, W)}, levels=(.9,)))
    t.add(m.box(-W - .02, W + .02, 0, .5, -D - .022, D + .022, "red"))
    t.add(m.frame(a, b, y0, y1, D - .01, D + .06, .07, "sign_white"))
    t.add(m.box(a - .1, b + .1, y0 - .13, y0 - .06, D - .01, D + .42, "wood", bevel=.015))
    for x in (-1.0, 0, 1.0):                                  # brackets under the counter
        t.add(m.prism([(D - .01, y0 - .12), (D + .34, y0 - .12), (D - .01, y0 - .46)], x - .025, x + .025, "wood_dark", axis="x"))
    rnd = random.Random(3)
    for shelf in (y0 + .02, y0 + .52):                        # goods on two shelves behind the hatch
        t.add(m.box(a + .08, b - .08, shelf - .03 if shelf > y0 + .1 else y0 - .03, shelf, D - .005, D + .035, "wood"))
        x = a + .06
        while x < b - .25:
            w, h = rnd.uniform(.14, .24), rnd.uniform(.18, .34)
            t.add(m.box(x, x + w, shelf - .004, shelf + h, D - .01, D + .045, rnd.choice(("red", "orange", "sky", "lime", "pink", "yellow", "blue"))))
            x += w + rnd.uniform(.03, .09)
    flap = m.box(a, b, 0, .05, 0, 1.0, "red")
    t.add(m.move(m.rotate(flap, "x", 18), 0, y1 + .12, D - .01))
    for x in (a + .1, b - .1):
        t.add(m.bar((x, y1 - .3, D - .01), (x, y1 - .09, D + .80), .018, "charcoal"))
    for i, sw in enumerate(("lamp_green", "orange", "red")):
        t.add(m.lathe([(0, 0), (.05, 0), (.05, .17), (.02, .23), (0, .23)], 6, sw, at=(.75 + .13 * i, y0 - .064, D + .22)))
    t.add(m.box(-.95, -.45, y0 - .064, y0 + .08, D + .1, D + .32, "wood_dark"))
    for i in range(4):
        t.add(m.blob((-.86 + .11 * i, y0 + .11, D + .21), (.055, .055, .055), ("red", "lime")[i % 2], subdiv=0))
    wave = corrugations(-W - .2, W + .2, .36, .045)
    t.add(m.strip(wave, .02, 0, 1, "galv", lambda x, h, k: (x, H + .30 + h - k * .28, D + .35 - k * (2 * D + .6))))
    for x in (-W, W - .06):
        t.add(m.prism([(-D, H - .01), (D, H - .01), (D, H + .291), (-D, H + .064)], x, x + .06, "yellow", axis="x"))
    t.add(m.box(-W, W, H - .01, H + .258, D - .06, D, "yellow"), m.box(-W, W, H - .01, H + .032, -D, -D + .06, "yellow"))
    # the menu, painted on a board on the left side: what there is, and dots for what it costs
    menu = [("cream", [m.ngon(-.30, 1.92, .085, 9)]), ("red", [m.ngon(-.30, 1.92, .05, 8)]),
            ("lamp_amber", [[(-.36, 1.52), (-.24, 1.52), (-.24, 1.68), (-.27, 1.72), (-.27, 1.78), (-.33, 1.78), (-.33, 1.72), (-.36, 1.68)]]),
            ("pink", [[(-.355, 1.24), (-.245, 1.24), (-.245, 1.37), (-.27, 1.41), (-.33, 1.41), (-.355, 1.37)]]), ("bread", [m.rect(-.315, 1.15, -.285, 1.24)]),
            ("bread", [[(-.38, .93), (-.22, .93), (-.22, 1.02), (-.25, 1.07), (-.35, 1.07), (-.38, 1.02)]])]
    for i, n in enumerate((2, 3, 1, 4)):
        menu += [("sign_white", [m.ngon(-.08 + .12 * k, 1.92 - .305 * i, .032, 7)]) for k in range(n)]
    board = m.prism(m.rect(-.5, .82, .5, 2.10), -.01, .035, "charcoal", paint_hi=dict(regions=menu)) + m.frame(-.5, .5, .82, 2.10, -.01, .06, .05, "sign_white")
    t.add(on_side(board, "left", W, .1))
    # the right side: a window behind burglar bars
    t.add(on_side(window(-.6, 1.2, .4, 1.95, 0, frame="sign_white", panes=2, sill="concrete", bars=5), "right", -W))
    # behind: the door, a small high window, a gutter with its pipe, and empty crates
    t.add(_turned(window(-1.3, 1.35, -.5, 1.95, D, frame="sign_white", panes=2, sill="concrete", bars=4)))
    rear = m.box(.2, 1.05, .06, 2.05, D - .01, D + .05, "blue") + m.frame(.2, 1.05, .12, 2.05, D - .01, D + .085, .06, "sign_white") + m.box(.28, .36, 1.0, 1.12, D + .04, D + .11, "steel") + m.box(.1, 1.15, 0, .14, D - .01, D + .4, "concrete", bevel=.015)
    rear += [f for y in (.35, 1.25) for f in m.box(.33, .92, y, y + .62, D + .04, D + .072, "teal")]
    for i, sw in enumerate(("red", "tank_green")):
        rear += m.box(-1.16, -.66, .003 + .3 * i, .3 + .3 * i, D + .05, D + .38, sw, bevel=.012) + [f for x in (-1.06, -.9, -.74) for f in m.box(x - .05, x + .05, .09 + .3 * i, .2 + .3 * i, D + .37, D + .40, "black")]
    t.add(_turned(rear), _gutter(-W - .15, W + .15, H - .0, -D - .20, -1), _downpipe(W - .12, -D, H - .02, -1))
    return t.settle()


def flagpole():
    """A bare pole with its rope, a ball on top and whitewashed stones round the foot; the flag is yours to add."""
    t = cm("school_flagpole_a", 60, .5)
    t.add(m.prism(m.ngon(0, 0, 66, 8, 22.5), 0, 16, "concrete", axis="y", bevel=2), m.prism(m.ngon(0, 0, 40, 8, 22.5), 15.6, 34, "sign_white", axis="y", bevel=2))
    t.add(m.lathe([(0, 33), (13, 33), (13, 36), (8, 38), (8, 48), (0, 48)], 12, "steel"))
    t.add(m.tube((0, 34, 0), (0, 588, 0), 5.6, "sign_white", segments=10, r1=3.6))
    t.add(m.lathe([(0, 586), (6.4, 586), (6.4, 589), (3, 590), (3, 592), (0, 592)], 10, "steel"), m.blob((0, 598, 0), (7, 7, 7), "lamp_amber", subdiv=2, smooth=True))
    ux, uz = .766, -.643                                      # the way the wind blows
    at = lambda q, y, side=0.0: (ux * q - uz * side, y, uz * q + ux * side)
    t.add(m.tube(at(0, 580), at(13, 580), 1.7, "steel", segments=6))                                       # the arm the rope runs over
    t.add(m.path_tube([at(5, 124), at(10.4, 134), at(10.4, 572), at(11, 580)], 1.0, "wood", sides=5), m.path_tube([at(5, 128), at(6.8, 140), at(6.8, 572), at(7, 580)], 1.0, "wood", sides=5))
    t.add(m.box(-3, 3, 118, 138, -3, 3, "galv"), m.tube(at(0, 122), at(9, 122), 1.4, "galv", segments=6), m.tube(at(0, 134), at(9, 134), 1.4, "galv", segments=6))
    for y in (430, 446):                                      # two clips on the rope, waiting for a flag
        t.add(m.tube(at(9.6, y), at(14, y - 1), 1.7, "galv", segments=6))
    for i in range(10):                                       # whitewashed stones round it
        a = math.tau * (i + .5) / 10
        t.add(m.move(grounded(m.blob((0, 0, 0), (13, 9, 11), "sign_white", subdiv=0, jitter=.08, seed=i)), 76 * math.cos(a), 0, 86 * math.sin(a)))
    return metres(t)


def taps():
    """A row of taps over a tiled trough on brick feet, as schools have them outside."""
    t = cm("school_taps_a")
    ys = [0]
    for i in range(6):
        ys += [ys[-1] + 6.6] + ([ys[-1] + 7.8] if i < 5 else [])
    for x in (-92, 0, 92):
        t.add(cells([x - 14, x + 14], ys, [-22, 22], lambda side, a, b, c: "mortar" if sum(1 for y in ys[1:] if y < b) % 2 else ("brick", "brick_light", "brick_dark")[(int(b) // 8 + int(x) // 40) % 3]))
    # the trough is hollow: concrete outside, white tiles inside
    outer = lambda k, y: [(a * (122 - k), y, b * (28 - k)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    rows = [outer(3, 45), outer(0, 47), outer(0, 69), outer(1.4, 70.4), outer(4.6, 70.4), outer(6, 69), outer(10, 54)]
    t.add(loft(rows, "concrete", lambda i, k: "sign_white" if i == 5 else "concrete", ends=("concrete", "sign_white"), smooth=False))
    xs = [-122 + 244 * i / 16 for i in range(17)]             # the splash wall behind, tiled in front
    tys = [66, 75, 84, 93, 102, 108]
    t.add(cells(xs, tys, [-28, -19.6], lambda side, a, b, c: "concrete" if side in ("top", "bottom") else ("blue" if b < 75 else "cream") if side != "front" else ("sky" if b > 102 or (round((a + 122) / 15.25 - .5) + tys.index(max(y for y in tys if y < b))) % 2 else "sign_white")))
    t.add(m.box(-124, 124, 107.6, 112, -30, -17.4, "concrete", bevel=1.2))
    t.add(m.tube((-108, 98, -16.6), (108, 98, -16.6), 1.7, "galv", segments=6), m.tube((107, 98, -16.6), (113, 98, -16.6), 1.7, "galv", segments=6), m.tube((112, 98, -16.6), (112, 98, -31.4), 1.7, "galv", segments=6))
    t.add(m.tube((112, 0, -30.4), (112, 99.6, -30.4), 1.7, "galv", segments=6), m.lathe([(0, 0), (3, 0), (3, 7), (0, 7)], 8, "lamp_amber", at=(112, 40, -30.4)), m.box(105, 119, 45, 46.6, -31.4, -29.4, "red", bevel=.4), m.box(109, 115, 78, 81, -32.6, -27, "steel"))      # the supply pipe behind it, with its stop valve
    for x in (-104, -26, 26, 104):
        t.add(m.box(x - 1, x + 1, 95.6, 100.4, -20.4, -14.4, "steel"))
    for i in range(4):                                        # brass taps: body, spout turned down, cross handle
        x = -78 + 52 * i
        t.add(m.path_tube([(x, 98, -17), (x, 98, -6), (x, 96.6, -3.4), (x, 91, -2.6)], 1.7, "lamp_amber", sides=7, up=(1, 0, 0)), m.lathe([(0, 90.2), (2.1, 90.2), (2.1, 92), (0, 92)], 8, "lamp_amber", at=(x, 0, -2.6)))
        t.add(m.lathe([(0, 97), (2.3, 97), (2.3, 101), (1.1, 102), (1.1, 105), (0, 105)], 8, "lamp_amber", at=(x, 0, -10)), m.move(m.rotate(m.box(-4.6, 4.6, 104.4, 106.2, -.9, .9, "lamp_amber", bevel=.3) + m.box(-.9, .9, 104.5, 106.1, -4.6, 4.6, "lamp_amber", bevel=.3), "y", 20 + 30 * i), x, 0, -10))
    t.add(m.tube((26, 91, -2.6), (26, 54, -2.4), .7, "sky", segments=6), m.lathe([(0, 53.6), (5, 53.6), (3, 56), (0, 56)], 12, "sky", at=(26, 0, -2.4)))              # one was left running
    t.add(m.lathe([(0, 53), (3.4, 53), (3.4, 56.4), (0, 56.4)], 10, "steel", at=(-46, 0, 0)))
    t.add(m.path_tube([(-46, 47, 0), (-46, 30, 0), (-46, 24, 5), (-40, 24, 9), (-38, 32, 9), (-32, 34, 9), (-30, 26, 9), (-30, 0, 9)], 2.6, "sign_white", sides=7))         # the drain with its bend
    t.add(m.lathe([(0, 0), (6, 0), (5.4, 2.4), (0, 2.4)], 10, "concrete_dark", at=(-30, 0, 9)))
    return metres(t)


def climbing_frame():
    t = cm("school_climbing_frame_a", 60, .5)
    colours = ("red", "blue", "yellow")
    for i in range(3):                                        # a tunnel of three arches with rungs
        x = -90 + 90 * i
        arch = [(x, 170 * math.sin(math.pi * k / 8), 120 * -math.cos(math.pi * k / 8)) for k in range(9)]
        t.add(m.path_tube(arch, 3.2, colours[i], sides=6))
    for k in range(1, 8):
        y, z = 170 * math.sin(math.pi * k / 8), 120 * -math.cos(math.pi * k / 8)
        t.add(m.tube((-90, y, z), (90, y, z), 2.4, "yellow" if k % 2 else "red", segments=6))
    return metres(t)


def swings():
    t = cm("school_swings_a", 60, .5)
    for x in (-170, 170):
        for s in (-1, 1):
            t.add(m.tube((x, 0, s * 95), (x, 232, 0), 4.0, "blue", segments=6))
        t.add(m.tube((x, 105, -52), (x, 105, 52), 2.6, "blue", segments=6))
    t.add(m.tube((-178, 232, 0), (178, 232, 0), 4.6, "red", segments=7))
    for x, a in ((-105, 0), (0, 16), (105, -9)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        for dx in (-21, 21):
            t.add(m.tube((x + dx, 230, 0), (x + dx, 230 - 178 * c, 178 * s), 1.1, "steel", segments=4))
        seat = m.box(-24, 24, -2.5, 2, -10, 10, "black", bevel=1.2)
        t.add(m.move(m.rotate(seat, "x", -a), x, 230 - 180 * c, 180 * s))
    return metres(t)


THINGS = {
    "school_desk_double_a": desk_double, "school_desk_single_a": desk_single, "school_chalkboard_a": chalkboard, "school_bag_a": bag,
    "school_books_a": books, "school_bell_a": bell, "school_gate_a": gate, "school_classroom_prefab_a": classroom_prefab,
    "school_classroom_brick_a": classroom_brick, "school_tuckshop_a": tuckshop, "school_flagpole_a": flagpole, "school_taps_a": taps,
    "school_climbing_frame_a": climbing_frame, "school_swings_a": swings,
}
