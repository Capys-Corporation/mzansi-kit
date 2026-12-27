"""Things for a room: the lounge, the kitchen, the bedroom, and the clinic. In centimetres."""
import math
import random

from kit import mesh as m
from things.build import solid
from things.common import cm, metres
from things.gear import _soft as soft_rect
from things.housing import _beam, _holed, _ring, disc, loft
from things.sport import cells, sheet, soft


# ---------------------------------------------------------------- shapes for a room
def pair(faces):
    return faces + m.mirror_x(faces)


def cushion(x0, x1, y0, y1, z0, z1, sw, r=4.0, crown=1.5, corner=7.0, n=3, flat=False):
    """Something stuffed: round corners, round edges, a little higher in the middle. flat: the underside is square."""
    def ring(i, y):
        return [(a, y, b) for a, b in soft_rect(x0 + i, z0 + i, x1 - i, z1 - i, max(corner - .6 * i, .8), n)][::-1]
    under = [ring(0, y0)] if flat else [ring(r, y0), ring(r * .3, y0 + r * .3), ring(0, y0 + r)]
    half = .5 * min(x1 - x0, z1 - z0)
    dome = lambda q, up: [(a, y1 + crown * up, b) for a, b in soft_rect(x0 + q * half, z0 + q * half, x1 - q * half, z1 - q * half, (1 - q) * half * (.45 + .5 * q), n)][::-1]
    return loft(under + [ring(0, y1 - r), ring(r * .3, y1 - r * .3), ring(r, y1)] + ([dome(.42, .62)] if crown > 1.8 else []) + [dome(.68, 1)], sw)


def slab(outline, y0, y1, sw, bevel=0.0):
    """A flat plate from an outline of (x, z)."""
    return m.prism(outline, y0, y1, sw, axis="y", bevel=bevel)


def plate_with_hole(outline, holes, y0, y1, sw):
    """A level plate with openings right through it; outlines as (x, z)."""
    g = solid([(x, -z) for x, z in outline], sw, holes=[[(x, -z) for x, z in h] for h in holes], z0=y0, z1=y1, inside=sw)
    return m.rotate(g, "x", -90)


def tub(x0, x1, z0, z1, top, deep, sw, wall=.8, r=5.0, narrow=2.0, inside=None):
    """An open bowl with round corners, hanging from `top` down: a sink, a tray, a drawer."""
    ring = lambda i, y: [(a, y, b) for a, b in soft_rect(x0 + i, z0 + i, x1 - i, z1 - i, max(r - .5 * i, .6), 3)][::-1]
    w, low = wall, top - deep
    rows = [ring(narrow + 2, low), ring(narrow, low + 1.6), ring(0, top), ring(w, top), ring(narrow + w, low + 1.6 + w), ring(narrow + 2 + w, low + w)]
    return loft(rows, sw, (lambda i, k, h: inside if i >= 3 else sw) if inside else None, high=inside)


def raised(x0, x1, y0, y1, z, sw, panel, edge=5.0, thick=2.0):
    """A cupboard door with a panel in it, its back on z."""
    return m.box(x0, x1, y0, y1, z - .4, z + thick, sw, bevel=.5) + m.box(x0 + edge, x1 - edge, y0 + edge, y1 - edge, z, z + thick + 1.3, panel, bevel=.9)


def knob(x, y, z, sw="lamp_amber", r=1.5, out=3.2):
    return m.lathe([(0, -.4), (r * .5, -.4), (r * .5, out * .4), (r, out * .6), (r * .9, out * .9), (0, out)], 8, sw, at=(x, y, z), axis="z", exact=True)


def bow_handle(x0, x1, y, z, sw="steel", r=.7, out=2.8):
    return m.path_tube([(x0, y, z - .3), (x0, y, z + out), (x1, y, z + out), (x1, y, z - .3)], r, sw, sides=4, up=(0, 1, 0))


def saucer(r, sw="sign_white", rim=None, h=None, n=16, y=0.0, at=(0, 0)):
    """A plate lying flat."""
    h = h or r * .16
    return m.lathe([(0, y), (r * .5, y), (r, y + h), (r * .97, y + h + .5), (r * .70, y + h * .55 + .4), (r * .5, y + .7), (0, y + .7)], n, sw, at=(at[0], 0, at[1]), exact=True, colours=[sw, sw, rim or sw, rim or sw, sw, sw])


def cup(x, y, z, sw="sign_white", rim=None, r=3.4, h=5.6, turn=0, n=12):
    """A tea cup with its ear."""
    g = m.lathe([(0, 0), (r * .55, 0), (r * .85, h * .4), (r, h), (r * .9, h), (r * .72, h * .45), (0, h * .2)], n, sw, exact=True, colours=[sw, sw, rim or sw, sw, sw, sw])
    g += m.path_tube([(r * .84, h * .82, 0), (r * 1.55, h * .78, 0), (r * 1.5, h * .38, 0), (r * .78, h * .3, 0)], .42, sw, sides=4, up=(0, 0, 1))
    return m.move(m.rotate(g, "y", turn), x, y, z)


# ---------------------------------------------------------------- the lounge
def display_cabinet():
    """The lounge's pride: plates and cups for visitors behind glass."""
    t = cm("gear_cabinet_display_a", 45, .35)
    t.add(m.box(-56, 56, 0, 7, -19, 17, "wood_dark"), m.box(-59, 59, 6, 80, -21, 18, "wood"), m.box(-60.5, 60.5, 79, 83, -22, 21.4, "wood_dark", bevel=1))
    for s in (-1, 1):                                         # two doors, two drawers
        a, b = sorted((s * 1.2, s * 57))
        t.add(raised(a, b, 9, 58, 18, "wood", "wood_dark", 6), raised(a, b, 60.5, 77, 18, "wood", "wood_dark", 4), knob(s * 4.2, 36, 19.8), knob(s * 29, 68.8, 20.8))
        t.add(m.box(*sorted((s * 53, s * 57)), 82, 178, -21, 10, "wood"))
    t.add(m.box(-54, 54, 83.4, 177.4, -18.8, -16.8, "cream"), m.box(-54, 54, 83.2, 177.4, -21, -18.6, "wood"), m.box(-1.6, 1.6, 83, 177, 6, 9.4, "wood_dark"), m.box(-57, 57, 177, 182, -21, 10, "wood"))
    for y in (112, 144):
        t.add(m.box(-54, 54, y - 1.6, y, -19, 6, "wood"))
    # a cornice that steps out, with a low curved crest on it
    t.add(m.prism([(-22, 182), (11, 182), (15.6, 187), (15.6, 189.4), (-22, 189.4)], -60.5, 60.5, "wood_dark", axis="x"))
    crest = [(-46, 189), (46, 189), (44, 191.6), (30, 193), (14, 197.6), (0, 199.4), (-14, 197.6), (-30, 193), (-44, 191.6)]
    t.add(m.prism(crest, 8.6, 12.6, "wood_dark", bevel=.8))
    for s in (-1, 1):                                         # the glass doors
        a, b = sorted((s * .5, s * 56.6))
        t.add(m.frame(a + 5, b - 5, 89, 172, 9.6, 12.4, 5, "wood_dark"), m.box(a + 4.6, b - 4.6, 88.6, 172.4, 10.4, 11.2, "glass", mat="glass"), knob(s * 3.6, 128, 12.4, out=2.6))
    # the best plates stand up against the back, the cups in front of them
    def standing(x, y, r, rim, heart):
        g = saucer(r, "sign_white", rim, n=16) + m.lathe([(0, .3), (r * .34, .3), (r * .34, 1.5), (0, 1.5)], 8, heart, exact=True)
        g = m.move(m.rotate(g, "x", 78), 0, r - .4, 0)
        return m.move(g, x, y, -15) + m.box(x - r * .5, x + r * .5, y - .3, y + 1.6, -9, -7.2, "wood_dark")
    for x, r, rim, heart in ((-39, 11.5, "blue", "sky"), (-13, 11.5, "red", "pink"), (13, 11.5, "blue", "sky"), (39, 11.5, "red", "pink")):
        t.add(standing(x, 144, r, rim, heart))
    for i, x in enumerate((-40, -20, 0, 20, 40)):
        t.add(m.move(saucer(6.2, "sign_white", "blue", n=10), x, 111.8, -6), cup(x, 112.6, -6, rim="blue", turn=-35, n=8))
    pot = m.lathe([(0, 0), (4.6, 0), (7.6, 4), (8, 7.6), (5.6, 12), (3.4, 13), (3.4, 14), (1, 15.4), (1.5, 17), (0, 17.8)], 12, "sign_white", exact=True, colours=["blue", "sign_white", "sign_white", "sign_white", "sign_white", "blue", "blue", "sign_white", "sign_white"])
    pot += m.tube((6.4, 6, 0), (12.4, 11.6, 0), 1.5, "sign_white", segments=6, r1=.9) + m.path_tube([(-6.6, 10.6, 0), (-11.6, 10.4, 0), (-11.4, 4.8, 0), (-7.2, 4.2, 0)], .8, "sign_white", sides=5, up=(0, 0, 1))
    t.add(m.move(pot, 0, 82.8, -5))
    for x, sw in ((-42, "red"), (-31, "red"), (31, "red"), (42, "red")):       # stemmed glasses
        t.add(m.lathe([(0, 0), (3.2, 0), (3.2, .5), (.7, 1.2), (.7, 7), (3.4, 11), (3.7, 16), (3.1, 16), (2.6, 11.4), (0, 9)], 8, "sky", at=(x, 82.8, -4), exact=True, colours=["sign_white"] * 4 + [sw, "sky", "sky", "sky", sw]))
    t.add(m.lathe([(0, 0), (3, 0), (3.8, 4), (2.4, 9), (3, 11), (2.2, 11), (0, 6)], 10, "teal", at=(-20.5, 82.8, -6), exact=True), m.lathe([(0, 0), (3, 0), (3.8, 4), (2.4, 9), (3, 11), (2.2, 11), (0, 6)], 10, "teal", at=(20.5, 82.8, -6), exact=True))
    return metres(t)


# ---------------------------------------------------------------- the kitchen
def kitchen_unit():
    """A steel sink top on a cupboard: a bowl, a drainer with grooves, a tall mixer tap."""
    t = cm("gear_kitchen_unit_a", 45, .35)
    t.add(m.box(-86, 86, 0, 10, -24, 22, "charcoal"), m.box(-89, 89, 9, 62, -28, 27, "wood"))
    for x0, x1 in ((-89, -87), (-31, -29), (29, 31), (87, 89)):
        t.add(m.box(x0, x1, 61, 87, -28, 27, "wood"))
    t.add(m.box(-88, 88, 61, 87, 25, 27, "wood"), m.box(-88, 88, 61, 87, -28, -26, "wood"))
    for i in range(3):                                        # three doors, a bank of drawers on the right
        x0 = -88.4 + 44.4 * i
        t.add(raised(x0, x0 + 43.2, 11, 84, 27, "cream", "white", 5.5), bow_handle(x0 + 7, x0 + 17, 79, 29.2) if i % 2 else bow_handle(x0 + 26, x0 + 36, 79, 29.2))
    for y0, y1 in ((11, 34), (35.4, 52), (53.4, 68), (69.4, 84)):
        t.add(m.box(44.8, 88.4, y0, y1, 26.6, 29, "cream", bevel=.5), m.box(49, 84.2, y0 + 3, y1 - 3, 27, 30.2, "white", bevel=.7), bow_handle(60, 73, (y0 + y1) / 2, 30))
    # the steel top: one sheet with the opening for the bowl, a lip in front, an upstand behind
    hole = soft_rect(-27, -19, 23, 19, 6, 4)
    t.add(plate_with_hole([(-90, -29), (90, -29), (90, 31), (-90, 31)], [hole], 86.4, 89, "galv"), m.box(-90, 90, 88, 93, -30, -27.4, "galv", bevel=.6), m.box(-90, 90, 84.6, 88.4, 29.6, 31.4, "galv", bevel=.6))
    t.add(tub(-27.6, 23.6, -19.6, 19.6, 88.2, 17, "galv", wall=.9, r=6.4), m.lathe([(0, 0), (3.6, 0), (3.6, .9), (2.6, .9), (2.4, .5), (0, .5)], 12, "steel", at=(-2, 72, 0), exact=True, colours=["steel", "steel", "steel", "black", "black"]))
    for i in range(7):                                        # ridges of the drainer
        z = -15 + 5 * i
        t.add(m.prism([(z - 1, 88.6), (z + 1, 88.6), (z, 90.2)], 31, 83, "steel", axis="x"))
    t.add(m.lathe([(0, 88.6), (3, 88.6), (2.6, 90.6), (1.7, 91.6), (1.7, 96), (0, 96)], 12, "steel", at=(-2, 0, -23), exact=True))
    t.add(m.path_tube(soft([(-2, 95, -23), (-2, 112, -23), (-2, 119, -20), (-2, 121.4, -13), (-2, 119, -6), (-2, 113, -4)], 3), 1.15, "steel", sides=8, up=(1, 0, 0)))
    for s, sw in ((-1, "red"), (1, "blue")):
        t.add(m.tube((-2, 93.6, -23), (-2 + s * 6, 94.4, -23), 1.1, "steel", segments=6), m.lathe([(0, 92.6), (2.1, 92.6), (2.4, 95.4), (1.8, 96.6), (0, 96.8)], 8, "steel", at=(-2 + s * 7, 0, -23), exact=True), disc(-2 + s * 7, 96.4, -23, 1.2, 1.1, sw, n=6))
    # plates in a rack, a bottle without a label, a cloth over a door
    for z in (-13, 11):
        t.add(m.tube((36, 90, z), (72, 90, z), .5, "sign_white", segments=6), m.tube((36, 98, z), (72, 98, z), .5, "sign_white", segments=6), *[m.tube((x, 88.6, z), (x, 98.3, z), .5, "sign_white", segments=6) for x in (36, 72)])
    for x in (36, 45, 54, 63, 72):
        t.add(m.tube((x, 90, -13), (x, 90, 11), .5, "sign_white", segments=6))
    for i, sw in enumerate(("sky", "yellow", "sky", "red")):
        t.add(m.move(m.rotate(saucer(11, "sign_white", sw, n=16), "z", 78), 43 + 7 * i, 99.9, 0))
    t.add(cup(80, 88.9, 20, "red", turn=30, r=4, h=8), m.lathe([(0, 0), (3.2, 0), (3.4, 2), (3.4, 13), (1.3, 17), (1.3, 20), (.7, 20.4), (.7, 22), (0, 22)], 12, "lamp_green", at=(-42, 88.6, -20), exact=True, colours=["lamp_green"] * 4 + ["sign_white"] * 4), m.box(-55, -46, 88.4, 91.6, -23, -17, "yellow", bevel=.8))
    grid = [[(-64 + 26 * q / 6 + .3 * math.sin(q * 2 + i), y, z + (.5 + .8 * i / 5) * math.sin(q * 1.9) * (i > 1)) for q in range(7)] for i, (z, y) in enumerate([(27.8, 89.6), (31.4, 90.2), (33.6, 87.4), (33.6, 79), (33.4, 70), (33.6, 61)])]
    t.add(sheet(grid, .7, "sign_white", lambda i, j: "red" if j in (1, 4) or i == 4 else "sign_white"))
    # behind, where the wall would be: two water pipes and the waste
    for x, sw in ((-16, "red"), (-2, "blue")):
        t.add(m.path_tube([(x, 62, -27.4), (x, 62, -30), (x, 20, -30), (x, 14, -30)], .9, "ochre", sides=6), disc(x, 44, -30, 1.6, 2, sw, n=6))
    t.add(m.tube((-9, 40, -27), (-9, 40, -30.6), 2.6, "sign_white", segments=10), m.box(-28, 10, 30, 58, -28.8, -27, "wood_dark"))
    return metres(t)


def stove():
    """Four plates and an oven. The oven door is a loose part that turns on its lower edge."""
    t = cm("gear_stove_oven_a", 45, .35)
    X, B, F = 29.6, -27, 27
    t.add(m.box(-X, X, 5, 29, B, F, "sign_white", bevel=.6), m.box(-27, 27, 0, 6, -24, 22, "charcoal"))
    t.add(m.box(-X, X, 71, 86, B, F, "sign_white"), pair(m.box(25, X, 28, 72, B, F, "sign_white")), m.box(-26, 26, 28, 72, B, -24, "sign_white"))
    t.add(m.box(-25.4, 25.4, 28.6, 71.4, -24.6, -22.6, "charcoal"), pair(m.box(23.4, 25.4, 28.6, 71.4, -23, F - .8, "charcoal")), m.box(-24, 24, 28.6, 30.6, -23, F - .8, "charcoal"), m.box(-24, 24, 69.6, 71.6, -23, F - .8, "charcoal"))
    for i in range(9):                                        # the rack, with a loaf in its tin on it
        t.add(m.tube((-21 + 5.25 * i, 44, -20), (-21 + 5.25 * i, 44, 22), .45, "steel", segments=4))
    for z in (-20, 1, 22):
        t.add(m.tube((-23.8, 43.6, z), (23.8, 43.6, z), .55, "steel", segments=5))
    t.add(tub(-13, 13, -7, 7, 52, 7.6, "galv_dark", wall=.7, r=2, narrow=1.4), cushion(-12, 12, 47, 56, -6, 6, "bread", r=3, crown=1.4, corner=3))
    t.add(m.box(-30, 30, 85, 88, -29, 28.6, "sign_white", bevel=1), m.box(-30, 30, 87, 96, -30, -27, "sign_white", bevel=.8))
    for x, z, r in ((-14, -12, 8.4), (14, -12, 10), (-14, 13, 10), (14, 13, 8.4)):
        t.add(m.lathe([(0, 87.4), (r + 1.2, 87.4), (r + 1.2, 88.8), (r, 89), (r, 90), (r - .8, 90.4), (r * .3, 90.4), (r * .3, 89.9), (0, 89.9)], 22, "charcoal", at=(x, 0, z), exact=True, colours=["steel", "steel", "steel", "charcoal", "charcoal", "charcoal", "charcoal", "galv_dark"]))
    t.add(m.box(-28.4, 28.4, 73, 84.4, 26.4, 28.4, "galv", bevel=.5))
    for i in range(6):
        x = -23 + 7.4 * i
        t.add(m.lathe([(0, 0), (2.7, 0), (2.7, 1.2), (2.2, 3.4), (0, 3.4)], 12, "charcoal", at=(x, 78, 27.8), axis="z", exact=True), m.box(x - .45, x + .45, 78, 80.4, 30.6, 32.2, "sign_white"))
    for x, sw in ((20.4, "lamp_red"), (24.4, "lamp_amber")):
        t.add(disc(x, 78, 28, 1.3, 1.6, sw, "z", 8))
    t.add(m.box(-28.4, 28.4, 7, 27.4, 26.6, 29, "sign_white", bevel=.6), bow_handle(-16, 16, 22, 29, r=.9, out=3.2))
    door = _holed([(-28.4, 29.2), (28.4, 29.2), (28.4, 71.2), (-28.4, 71.2)], [(-18, 37), (18, 37), (18, 59), (-18, 59)], 27, 30, "sign_white", "z")
    door += m.box(-18.6, 18.6, 36.4, 59.6, 28, 28.8, "glass", mat="glass") + m.frame(-18, 18, 37, 59, 29.4, 30.8, 1.8, "charcoal") + bow_handle(-22, 22, 66.6, 30, r=1, out=3.6)
    door += pair(m.tube((22, 29.8, 26.6), (27, 29.8, 26.6), .9, "steel", segments=6))
    t.part("door", (0, 29.8, 26.6), door)
    # behind: a steel plate with slots, the cable going down to the floor
    t.add(m.box(-25, 25, 12, 78, -28.8, -26.6, "galv", bevel=.4), *[m.box(-16, 16, 56 + 4 * i, 58 + 4 * i, -29.8, -28.4, "charcoal") for i in range(4)], m.box(14, 22, 18, 26, -31, -28.4, "charcoal", bevel=.6))
    t.add(m.path_tube(soft([(18, 19, -30.4), (18, 8, -30.8), (16, 1.6, -30.4), (6, 1.0, -29), (-6, 1.0, -28.8)], 3), 1.0, "black", sides=6))
    return metres(t)


# ---------------------------------------------------------------- the bedroom
def double_bed():
    """A made bed: a patchwork quilt that hangs down both sides, the sheet turned over it, two pillows."""
    t = cm("gear_bed_double_a", 55, .5)
    for s in (-1, 1):
        t.add(m.box(*sorted((s * 65, s * 71.6)), 0, 92, -101, -94, "wood_dark", bevel=.8), m.lathe([(0, 91.6), (3, 91.6), (3.8, 95), (2.6, 98), (0, 99)], 10, "wood_dark", at=(s * 68.3, 0, -97.5), exact=True))
        t.add(m.box(*sorted((s * 65, s * 71.6)), 0, 55, 94, 100.6, "wood_dark", bevel=.8), m.box(*sorted((s * 66.6, s * 70)), 22, 38, -95, 95, "wood"))
    arch = lambda high, low, n=9: [(-66 + 132 * i / (n - 1), low + (high - low) * math.sin(math.pi * i / (n - 1)) ** .8) for i in range(n)]
    t.add(m.prism([(66, 34), (-66, 34)] + arch(104, 84), -99.4, -95.6, "wood", bevel=.8), m.prism([(56, 62), (-56, 62)] + [(x * .85, y - 8) for x, y in arch(104, 86)], -100.6, -94.2, "wood_dark", bevel=.8))
    t.add(m.prism([(66, 20), (-66, 20)] + arch(60, 48), 95.6, 99.4, "wood", bevel=.8), m.prism([(54, 27), (-54, 27)] + [(x * .82, y - 7) for x, y in arch(60, 50)], 94.4, 100.8, "wood_dark", bevel=.6))
    t.add(m.box(-67, 67, 30, 37, -95.8, 95.8, "wood"), cushion(-67.6, 67.6, 36, 58.7, -95, 95, "sign_white", r=4, crown=.5, corner=8))
    # the quilt: one sheet of cloth in squares, wavy where it hangs free
    line = [(-73.6, 19), (-73.2, 30), (-72.6, 41), (-71.4, 52), (-67, 58.6), (-55, 60.2), (-36, 60.8), (-18, 61.2), (0, 61.4)]
    line = line + [(-x, y) for x, y in line[-2::-1]]
    rows, n = [], 21
    for i in range(n):
        z, row = -48 + 141 * i / (n - 1), []
        for k, (x, y) in enumerate(line):
            loose = max(0.0, (57 - y) / 38)
            wave = 2.0 * loose * math.sin(z * .19 + (1.4 if x > 0 else 0)) + .6 * loose
            row.append((x + math.copysign(wave, x) if x else 0, y + .35 * math.sin(z * .11 + x * .07) * (1 - loose) + .8 * loose * math.sin(z * .1), z + .6 * loose * math.sin(z * .4)))
        rows.append(row)
    sws = ("teal", "yellow", "maroon", "sky", "cream", "orange", "navy", "pink")
    patch = lambda i, k: "sign_white" if i < 3 else sws[((i - 3) // 3 * 3 + (k + 1) // 2 * 5 + (i - 3) // 3 * (k // 4)) % 8]
    t.add(sheet(rows, 1.5, "teal", patch))
    for x, a in ((-32.6, 3), (32.6, -4)):
        p = cushion(-28, 28, 0, 11, -18, 18, "sign_white", r=5, crown=3.4, corner=6)
        t.add(m.move(m.rotate(m.rotate(p, "x", 16), "y", a), x, 60.4, -73))
    p = cushion(-17, 17, 0, 8, -17, 17, "yellow", r=3.6, crown=3, corner=4)
    t.add(m.move(m.rotate(p, "x", 58), 0, 73, -58))
    return metres(t)


def armchair():
    """Of the same family as the sofa: the same plum cloth, the same feet, a crochet cover over the back."""
    t = cm("gear_armchair_a", 55, .35)
    t.add(m.box(-28, 28, 10, 34, -38, 39, "maroon", bevel=3))
    back = [(-44, 9), (-44, 74), (-41, 81), (-35, 84.4), (-29, 83), (-24, 77), (-22, 34), (-22, 9)]
    t.add(m.prism([(z, y) for z, y in back], -40, 40, "maroon", axis="x", bevel=3))
    arm = [(24.4, 10), (45, 10), (45.4, 50), (44.6, 56.4), (41, 60.4), (35, 61.4), (29, 60.4), (25.4, 56.4), (24.4, 50)]
    for s in (-1, 1):
        t.add(m.prism([(s * x, y) for x, y in arm], -41, 43, "maroon", bevel=2.6), disc(s * 35, 50.6, 42.4, 3.0, 1.8, "wood_dark", "z", 10))
        for z in (-36, 35):
            t.add(m.lathe([(0, 0), (2.4, 0), (3.6, 11), (0, 11)], 10, "wood_dark", at=(s * 36, 0, z), exact=True))
    t.add(cushion(-24.2, 24.2, 33, 47, -24, 43.6, "seat", r=4.4, crown=2.2, corner=6))
    b = cushion(-24, 24, 0, 13, -18.4, 18.4, "seat", r=4, crown=2.2, corner=6)
    t.add(m.move(m.rotate(m.rotate(b, "x", 90), "x", -7), 0, 63.4, -23.6))
    # the crochet cover lies over the top of the back; its hem runs in points
    prof = [(-44.7, 66), (-44.7, 75), (-41.6, 81.8), (-35.2, 85.1), (-28.6, 84.6), (-20, 84), (-13.4, 81.4), (-10, 77.6), (-7.4, 70.6), (-6.4, 61)]
    grid = []
    for i, (z, y) in enumerate(prof):
        grid.append([(-16 + 4 * k, y - (2.6 * (1 if k % 2 else -1) if i in (0, 9) else 0), z) for k in range(9)])
    t.add(sheet(grid, .9, "cream", lambda i, k: "sign_white" if i in (0, 8) or k in (0, 7) else "cream"))
    c = cushion(-17, 17, 0, 8, -17, 17, "teal", r=3.6, crown=3, corner=4)
    t.add(m.move(m.rotate(m.rotate(c, "x", 66), "y", 14), 13, 62.6, 2))
    return metres(t)


def coffee_table():
    """A low table with turned legs. On it a crocheted doily and a china swan full of sweets."""
    t = cm("gear_table_coffee_a", 50, .3)
    t.add(slab(soft_rect(-50, -30, 50, 30, 7, 4), 40.6, 44.4, "wood", bevel=.9), m.box(-41, 41, 33.6, 41, 20.4, 22.6, "wood_dark"), m.box(-41, 41, 33.6, 41, -22.6, -20.4, "wood_dark"))
    leg = [(0, 0), (2.0, 0), (2.6, 1.6), (1.9, 3.6), (2.4, 9), (3.1, 11), (3.1, 16), (2.2, 18), (2.9, 24), (2.1, 30), (3.0, 32), (3.0, 41), (0, 41)]
    for s in (-1, 1):
        t.add(m.box(*sorted((s * 38.4, s * 40.6)), 33.6, 41, -21, 21, "wood_dark"))
        for z in (-21.6, 21.6):
            t.add(m.lathe(leg, 10, "wood_dark", at=(s * 39.6, 0, z), exact=True))
    t.add(slab(soft_rect(-39, -21, 39, 21, 2, 1), 12, 14, "wood", bevel=.5))
    for i, (sw, w, d, a) in enumerate((("teal", 21, 28, 82), ("yellow", 20, 27, 96), ("red", 20, 27, 88))):       # magazines
        t.add(m.move(m.rotate(slab(m.rect(-w / 2, -d / 2, w / 2, d / 2), 0, 1.5, "sign_white") + slab(m.rect(-w / 2 - .2, -d / 2 - .2, w / 2 + .2, d / 2 + .2), 1.4, 2.4, sw), "y", a), -16, 13.9 + 2.3 * i, 0))
    basket = m.lathe([(0, 0), (8, 0), (10.4, 5), (10.8, 9), (9.8, 9), (9.2, 5), (0, 1.4)], 14, "thatch", at=(20, 13.9, 0), exact=True, colours=["thatch", "ochre", "thatch", "thatch", "bark", "bark"])
    for i, sw in enumerate(("pink", "sky", "lime")):         # wool, and the hook
        basket += m.blob((20 + 4.4 * math.cos(2.1 * i), 20.4, 4.4 * math.sin(2.1 * i)), (4.6, 4.4, 4.6), sw, subdiv=1, smooth=True)
    t.add(basket)
    # the doily: a round lace with a scalloped edge, the wood showing through its petals
    edge, holes = [], []
    for i in range(12):
        a = math.tau * i / 12
        edge += [((19.4 if k % 3 else 17.2) * math.cos(a + math.tau * k / 36), (19.4 if k % 3 else 17.2) * math.sin(a + math.tau * k / 36)) for k in range(3)]
        c, q = math.cos(a + math.tau / 24), math.sin(a + math.tau / 24)
        at = lambda r, w: (r * c - w * q, r * q + w * c)
        holes.append(("wood", [[at(8.4, 0), at(11.4, 1.3), at(14.2, 0), at(11.4, -1.3)]]))
    ring = ("cream", [m.ngon(0, 0, 7.6, 24), m.ngon(0, 0, 6.4, 24)])
    t.add(m.prism([(x * 1.3, z) for x, z in edge], 44, 45.4, "sign_white", axis="y", paint_hi=dict(regions=[(sw, [[(x * 1.3, z) for x, z in r] for r in rs]) for sw, rs in holes + [ring]])))
    # the swan
    oval = lambda w, l, y, z=0.0, tail=0.0: [(w * math.sin(math.tau * k / 16), y + tail * max(0.0, -math.cos(math.tau * k / 16)) ** 4, z + l * math.cos(math.tau * k / 16)) for k in range(16)]
    g = loft([oval(3, 5, 0), oval(5.4, 7.6, 1.4), oval(7, 10, 4.4, -.4, 1.6), oval(6.6, 10.6, 7.4, -.8, 4.4), oval(5.8, 9.4, 7.5, -.8, 3.8), oval(4.4, 7, 4, -.4), oval(2, 4, 2.6)], "sign_white")
    path = soft([(0, 4.4, 8), (0, 8.4, 11), (0, 13, 9.4), (0, 16.4, 6), (0, 20, 5.8), (0, 21.6, 8.6), (0, 20.4, 11.2)], 3)
    fat = [2.6 - 1.4 * min(1, i / 9) + (.55 if i >= len(path) - 4 else 0) for i in range(len(path))]
    rows = []
    for i, p in enumerate(path):
        d = m.norm(m.sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        n = m.cross((1, 0, 0), d)
        rows.append([m.add(p, m.add((fat[i] * math.cos(math.tau * k / 8), 0, 0), m.mul(n, fat[i] * math.sin(math.tau * k / 8)))) for k in range(8)])
    g += loft(rows, "sign_white") + m.tube((0, 20.6, 10.8), (0, 18.8, 14), 1.1, "orange", segments=6, r1=.3) + pair(m.blob((1.5, 21.2, 10), (.5, .5, .5), "black", subdiv=0, jitter=.01))
    for i, sw in enumerate(("red", "yellow", "lime", "purple", "orange")):
        a = math.tau * i / 5
        g += m.blob((2.6 * math.cos(a), 4.7, -1.6 + 4 * math.sin(a)), (2.0, 1.8, 2.0), sw, subdiv=1, smooth=True)
    t.add(m.move(m.rotate(g, "y", 62), 0, 45.2, 0))
    return metres(t)


def curtains():
    """Two heavy drapes on rings and a lace between them. Each drape is a loose part: make it wider and the curtain closes."""
    t = cm("gear_curtains_a", 60, .3)
    top = 214
    t.add(m.tube((-85, top, 0), (85, top, 0), 1.5, "wood_dark", segments=8), m.tube((-79, top - 5, -4.4), (79, top - 5, -4.4), .7, "steel", segments=6))
    for s in (-1, 1):
        t.add(m.lathe([(0, 0), (1.7, 0), (2.4, 1), (1.6, 2), (3.4, 4.6), (2.6, 7.2), (0, 8.4)], 12, "wood_dark", at=(84, top, 0), axis="x", exact=True) if s > 0 else m.mirror_x(m.lathe([(0, 0), (1.7, 0), (2.4, 1), (1.6, 2), (3.4, 4.6), (2.6, 7.2), (0, 8.4)], 12, "wood_dark", at=(84, top, 0), axis="x", exact=True)))
        t.add(m.box(s * 80 - 2.4, s * 80 + 2.4, top - 9, top + 5, -8.4, -6.4, "wood_dark", bevel=.6), m.box(s * 80 - 1, s * 80 + 1, top - 2.4, top + .6, -7, 1.4, "wood_dark"), m.box(s * 79 - .8, s * 79 + .8, top - 6.4, top - 1.6, -5.4, -3.6, "wood_dark"))
    # the lace: small folds, a band of flowers and points along its hem
    ys = (210.2, 200, 178, 156, 134, 112, 96, 84, 72)
    n, rows = 36, []
    for i, y in enumerate(ys):
        rows.append([(-60 + 120 * k / n, y - ((3.4 if k % 3 == 1 else (1.6 if k % 3 == 2 else 0)) if i == len(ys) - 1 else 0), -4.4 + (.9 + .1 * i) * math.sin(math.tau * k / 6)) for k in range(n + 1)])
    look = lambda i, k: "cream" if i in (0, 5, 7) else "sign_white"
    t.add(sheet(rows, .7, "sign_white", look))
    for s, node in ((1, "curtain_left"), (-1, "curtain_right")):
        a, b, folds, n, rows = 79.0, 41.0, 5, 25, []
        for i, (y, deep, wide) in enumerate(((210.4, 1.2, .94), (203, 1.5, .94), (194, 2.6, .97), (150, 3.4, 1.0), (90, 3.8, 1.02), (30, 4.2, 1.05), (0, 4.4, 1.06))):
            row = []
            for k in range(n + 1):
                u = k / n
                x = a - (a - b) * u * wide
                row.append((s * x, y, .6 + deep * math.sin(math.tau * folds * u + .5 * math.sin(3 * u + i * .3)) + .4))
            rows.append(row if s > 0 else row[::-1])
        trim = (lambda k: k == 22) if s > 0 else (lambda k: k == 2)
        g = sheet(rows, .8, "maroon", lambda i, k, trim=trim: "yellow" if trim(k) else "maroon")
        for q in range(6):
            x = a - (a - b) * .94 * (q + .25) / 5.3
            g += _ring(s * x, top - 1.0, 0, 2.7, .5, "ochre", "x", 9, 3)
        t.part(node, (s * 80, top, 0), g)
    return metres(t)


def chair_stack():
    """Five of the white garden chairs, one in the other, as they wait in every hall."""
    from things.yard import chair
    one = []
    for f in [f for fs in chair().nodes.values() for f in fs]:      # in triangles: some of its bent faces split either way
        one += [m.Face([f.pts[0], f.pts[k], f.pts[k + 1]], f.sw, f.tone, f.mat, f.smooth, f.part) for k in range(1, len(f.pts) - 1)]
    span = {}
    for f in one:
        span.setdefault(f.part, []).extend(p[0] for p in f.pts)
    keep = {q for q, xs in span.items() if max(xs) > -.15}
    right = [f for f in one if min(span[f.part]) > .15]          # arm and leg of the good side, for both sides
    one = [f for f in one if f.part in keep] + m.mirror_x(right)
    t = m.Thing("gear_chairs_stacked_a", smooth_angle=48, ao_reach=.16, ao_strength=.28)
    for i in range(5):
        t.add(m.move(m.copy(one), 0, .095 * i, .016 * i))
    return t.settle()


def _punched(r, wall, ys, n, holes, sw, inside, size=1.5):
    """A round wall with real holes punched through it. holes: the set of (row, cell); one closed solid."""
    part, fs = m.new_part(), []
    at = lambda q, a, y: (q * math.sin(math.tau * a / n), y, q * math.cos(math.tau * a / n))
    def put(pts, c, soft_=True):
        fs.append(m.Face(pts, c, 0.0, "main", soft_, part))
    for i, (y0, y1) in enumerate(zip(ys, ys[1:])):
        for k in range(n):
            quads = [[at(q, k, y0), at(q, k + 1, y0), at(q, k + 1, y1), at(q, k, y1)] for q in (r, r - wall)]
            c = sw(i) if callable(sw) else sw
            if (i, k) not in holes:
                put(quads[0], c), put(quads[1][::-1], inside)
                continue
            rims = []
            for f, q in enumerate(quads):
                mid = m.centroid(q)
                u, v = m.norm(m.sub(q[1], q[0])), (0, 1, 0)
                rim = [m.add(mid, m.add(m.mul(u, size * math.cos(math.radians(a))), m.mul(v, size * math.sin(math.radians(a))))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5, 157.5, 202.5)]
                rims.append(rim)
                for e in range(4):                            # corner e, side e
                    g = [[q[e], rim[2 * e], rim[(2 * e - 1) % 8]], [q[e], q[(e + 1) % 4], rim[2 * e + 1], rim[2 * e]]]
                    for face in g:
                        put(face if f == 0 else face[::-1], c if f == 0 else inside, False)
            for e in range(8):
                put([rims[0][e], rims[0][(e + 1) % 8], rims[1][(e + 1) % 8], rims[1][e]], "ember", False)
    for y, turn in ((ys[0], False), (ys[-1], True)):
        for k in range(n):
            q = [at(r, k, y), at(r - wall, k, y), at(r - wall, k + 1, y), at(r, k + 1, y)]
            put(q[::-1] if turn else q, "charcoal", False)
    return m.outward(fs)


def brazier():
    """The imbawula: a tin drum punched full of holes, coals alight in it, with a wire handle. It burns outside, never in a
    closed room."""
    t = cm("gear_brazier_a", 50, .25)
    for i in range(3):                                        # it stands on three pieces of brick
        a = math.tau * i / 3 + .5
        t.add(m.move(m.rotate(m.box(-5.4, 5.4, 0, 6.2, -4, 4, ("brick", "brick_dark", "brick")[i], bevel=.5), "y", math.degrees(a)), 13 * math.sin(a), 0, 13 * math.cos(a)))
    n = 20
    holes = {(i, k) for i in (1, 2, 3) for k in range(n) if (k + i) % 2 == 0}
    t.add(_punched(17, .9, [6, 10.4, 17, 23.6, 30.2, 36, 43], n, holes, lambda i: ("charcoal", "wood_dark", "wood_dark", "wood_dark", "bark", "bark")[i], "charcoal", 1.75))
    t.add(m.lathe([(0, 6.4), (16.4, 6.4), (16.4, 7.6), (14.6, 7.8), (14.6, 35), (0, 36)], n, "ember", exact=True, colours=["charcoal", "charcoal", "charcoal", "ember", "ember"]))
    for y in (10.4, 36, 43):                                  # beads rolled into the tin
        t.add(_ring(0, y, 0, 17.0, .7, "bark" if y > 20 else "charcoal", "y", n, 4))
    rnd = random.Random(5)
    for i in range(15):                                       # the coals, white where they are hottest
        r, a = (0 if i == 0 else 6.6 if i < 6 else 12), math.tau * i / (5 if i < 6 else 9) + .3
        s = rnd.uniform(2.9, 3.8)
        t.add(m.blob((r * math.sin(a), 36.8 + (2.4 if i == 0 else 1.6 if i < 6 else .6), r * math.cos(a)), (s, s * .8, s), ("ember", "charcoal", "lamp_amber", "charcoal", "ember", "ash")[i % 6], subdiv=0, jitter=.14, seed=i + 3, top_sw="ash" if i % 5 == 3 else None))
    for x, z, h, w, sw, a in ((0, 0, 15, 3.6, "orange", 10), (5.6, 3, 10, 2.6, "lamp_amber", 60), (-5.4, 3.4, 11, 2.8, "lamp_amber", 170), (1.4, -6, 11.6, 2.8, "ember", 260)):
        rows = []
        for q, k in ((0, .5), (.14, .92), (.3, 1), (.5, .78), (.72, .44), (.9, .16), (1, .03)):
            dx = 1.5 * math.sin(3.4 * q)
            rows.append([(dx + w * k * math.cos(math.tau * e / 8), h * q, w * k * .8 * math.sin(math.tau * e / 8)) for e in range(8)])
        t.add(m.move(m.rotate(loft([r[::-1] for r in rows], sw), "y", a), x, 37.4, z))
    for s in (-1, 1):
        t.add(m.box(*sorted((s * 16.4, s * 18.4)), 37, 42, -1.6, 1.6, "charcoal", bevel=.4))
    t.add(m.path_tube(soft([(-18.2, 39.4, 0), (-19.2, 45, 0), (-15, 55, 0), (-6, 60.6, 0), (6, 60.6, 0), (15, 55, 0), (19.2, 45, 0), (18.2, 39.4, 0)], 1), .5, "steel", sides=5, up=(0, 0, 1)), m.tube((-5.4, 60.7, 0), (5.4, 60.7, 0), 1.2, "wood", segments=7))
    return metres(t)


# ---------------------------------------------------------------- the clinic
def _keys(x0, z0, nx, nz, y, w=2.0, d=1.8, sw="ash", step=2.6):
    return [f for i in range(nx) for k in range(nz) for f in m.box(x0 + step * i, x0 + step * i + w, y - .5, y + .7, z0 + step * k, z0 + step * k + d, sw)]


def reception():
    """A counter to stand at, a lower end for a wheelchair, and behind them the desk where the nurse sits."""
    t = cm("care_desk_reception_a", 45, .5)
    S = 36                                                    # where the high part ends
    t.add(m.box(-96, 96, 0, 8, -34, 30, "charcoal"))
    t.add(m.box(-98, S, 7, 106, 12, 34, "sign_white"), m.box(-98, 98, 7, 73, 12, 34, "sign_white"), m.box(-100, S + 2.4, 105, 110, 6, 41, "wood", bevel=1.2), m.box(S + 2, 100, 72.4, 77, 4, 44, "wood", bevel=1.2))
    for i in range(3):                                        # panels along the front
        a = -95 + 44 * i
        t.add(m.box(a, a + 40, 14, 99, 33, 36.4, "teal" if i % 2 == 0 else "sky", bevel=.8))
    t.add(m.box(S + 5, 95, 14, 67, 33, 36.4, "teal", bevel=.8))
    # the desk behind it, with a cupboard of drawers at one end and shelves at the other
    t.add(m.box(-98, 98, 71, 75, -40, 14, "cream", bevel=.8), m.box(-98, -94, 7, 72, -38, 14, "sign_white"), m.box(94, 98, 7, 72, -38, 14, "sign_white"), m.box(46, 95, 7, 72, -36, 13, "sign_white"))
    for y0, y1 in ((10, 34), (36, 52), (54, 69)):
        t.add(m.box(48, 93, y0, y1, -38.4, -35, "teal", bevel=.6), m.box(63, 78, (y0 + y1) / 2 - 1, (y0 + y1) / 2 + 1, -40.4, -38, "steel"))
    t.add(m.box(-94, -50, 38, 40.4, -34, 13, "sign_white"), m.box(-52, -49, 7, 72, -34, 13, "sign_white"))
    for i in range(9):                                        # folders on the shelves
        t.add(m.box(-92 + 4.3 * i, -88.3 + 4.3 * i, 40, 64 + (i * 7 % 3), -26, 2, ("sand", "sand", "sky", "sand", "pink", "sand", "yellow", "sand", "sky")[i]), m.box(-92 + 4.3 * i, -88.3 + 4.3 * i, 7.6, 32 + (i * 5 % 3), -26, 2, ("sand", "yellow", "sand", "sand", "sky", "sand", "sand", "pink", "sand")[i]))
    # screen, keys, telephone, a rack of files standing on the desk
    t.add(m.move(m.rotate(m.box(-23, 23, 0, 28, -1.4, 1.4, "charcoal", bevel=.6) + m.prism(m.rect(-21, 2, 21, 26), -2.6, -1, "sky", paint_lo=dict(regions=[("sign_white", [m.rect(-19, 4, 4, 22)]), ("teal", [m.rect(7, 4, 19, 12)]), ("yellow", [m.rect(7, 14, 19, 22)])])), "x", -6), -18, 83, 3), m.box(-21, -15, 74, 92, 4, 6.4, "charcoal"), m.box(-28, -8, 74.6, 76.2, -3, 9, "charcoal", bevel=.5))
    t.add(m.box(-36, 0, 74.6, 76.4, -28, -14, "charcoal", bevel=.5), _keys(-34.4, -26.6, 13, 4, 76.4, step=2.6))
    t.add(m.box(12, 30, 74.6, 79, -26, -8, "charcoal", bevel=1), _keys(19.6, -22, 3, 4, 79, step=3, sw="sign_white"), m.tube((15, 81.4, -26), (15, 81.4, -8), 1.6, "charcoal", segments=7), m.box(12.8, 17.2, 78.6, 82.6, -27, -21.6, "charcoal", bevel=.8), m.box(12.8, 17.2, 78.6, 82.6, -12.4, -7, "charcoal", bevel=.8))
    t.add(m.box(-88, -50, 74.6, 77, -18, 8, "steel"), *[m.box(-88 + 5.2 * i, -87 + 5.2 * i, 76, 88, -18, 8, "steel") for i in range(8)], *[m.box(-86.4 + 5.2 * i, -83.4 + 5.2 * i, 76.6, 100 + (i * 5 % 4), -16, 6, ("sand", "sky", "sand", "yellow", "sand", "pink", "sand")[i]) for i in range(7)])
    # on the counter: a clipboard with its pen, a pump bottle, files that wait their turn, a bell
    board = m.box(-11, 11, 0, 1.2, -15, 15, "wood_dark", bevel=.3) + m.box(-10, 10, .8, 2.6, -14, 12, "sign_white") + m.box(-4, 4, 1, 3.8, -15.4, -12, "steel", bevel=.4)
    t.add(m.move(m.rotate(board, "y", 14), -72, 109.8, 24), m.tube((-55, 111, 16), (-53, 111, 30), .8, "blue", segments=6))
    t.add(m.lathe([(0, 0), (3.8, 0), (4, 1), (4, 12), (2, 14.6), (1.2, 15), (1.2, 18), (0, 18)], 12, "sky", at=(-36, 109.8, 28), exact=True, colours=["sky", "sky", "sky", "sign_white", "sign_white", "sign_white", "sign_white"]), m.box(-37.2, -29.6, 127, 129.6, 26.8, 29.2, "sign_white", bevel=.4))
    for i, sw in enumerate(("sand", "yellow", "sand", "sky", "sand")):
        t.add(m.move(m.rotate(m.box(-16, 16, 0, 2.4, -12, 12, sw, bevel=.3), "y", (3, -5, 2, 7, -2)[i]), 8, 109.8 + 2.3 * i, 22))
    t.add(m.lathe([(0, 0), (4.6, 0), (4.6, 1), (4, 1.4), (3.6, 3.4), (1.6, 4.8), (.7, 5), (.7, 6.2), (0, 6.4)], 12, "ochre", at=(-14, 109.8, 32), exact=True, colours=["charcoal", "charcoal", "ochre", "ochre", "ochre", "steel", "steel", "steel"]))
    return metres(t)


def waiting_bench():
    """Four moulded seats on one steel beam."""
    t = cm("care_bench_waiting_a", 55, .35)
    t.add(m.box(-96, 96, 33, 38.4, -6, 1, "charcoal", bevel=.8))
    for x in (-62, 62):                                       # legs: a post on a long foot
        t.add(m.box(x - 2.6, x + 2.6, 3, 35, -5.4, .4, "steel", bevel=.6), m.prism([(-29, 1.6), (-27, 5), (-6, 7.4), (2, 7.4), (24, 5), (26, 1.6)], x - 2.8, x + 2.8, "steel", axis="x", bevel=.6), *[m.lathe([(0, 0), (3, 0), (3, 1.4), (1.4, 2), (0, 2)], 10, "rubber", at=(x, 0, z), exact=True) for z in (-25, 22)])
    line = soft([(24, 41.4), (22.6, 43.8), (17, 44.4), (4, 42.8), (-10, 42.6), (-18, 45), (-22.4, 52), (-25, 64), (-28, 76), (-28.8, 79.4)], 2)
    for i in range(4):
        x = -72 + 48 * i
        rows = []
        for k, (z, y) in enumerate(line):
            u = k / (len(line) - 1)
            w = 22.6 - 2.6 * max(0, (u - .86) / .14) ** 2 - 1.6 * max(0, (.1 - u) / .1) ** 2
            dish = 2.2 if .1 < u < .95 else 1.0
            rows.append([(x + w * q, y + (dish * abs(q) ** 2.5 if u < .6 else 0), z + (dish * abs(q) ** 2.5 if u >= .5 else 0)) for q in (-1, -.8, -.4, 0, .4, .8, 1)])
        t.add(sheet(rows, 1.5, "blue"))
        for s in (-1, 1):                                     # a bracket on either side of the seat's middle
            t.add(m.prism([(-10, 37.6), (5, 37.6), (-2.5, 42.4)], x + s * 10 - 1.6, x + s * 10 + 1.6, "charcoal", axis="x"))
    for x in (-97, 97):                                       # an arm at each end
        t.add(m.path_tube([(x * .985, 35.4, -3), (x, 35.4, -16), (x, 63, -18), (x, 63, 14)], 1.3, "steel", sides=6, up=(1, 0, 0)), m.box(x - 2.2, x + 2.2, 62, 65, -18, 16, "charcoal", bevel=.9))
    return metres(t)


def _bottle(x, y, z, r, h, sw="wood_dark", cap="sign_white", band="sign_white", n=7):
    return m.lathe([(0, 0), (r, 0), (r, h * .16), (r, h * .56), (r, h * .68), (r * .42, h * .8), (r * .42, h * .84), (r * .56, h * .84), (r * .56, h), (0, h)], n, sw, at=(x, y, z), exact=True, colours=[sw, sw, band, sw, sw, sw, cap, cap, cap])


def _carton(x, y, z, w, h, d, sw="sign_white", band=None):
    """A plain box, perhaps with a band of colour round it; no words."""
    x0, x1, z0, z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2
    if not band:
        return m.box(x0, x1, y, y + h, z0, z1, sw)
    return cells([x0, x1], [y, y + h * .22, y + h * .5, y + h], [z0, z1], lambda side, a, b, c: band if side not in ("top", "bottom") and h * .22 < b - y < h * .5 else sw)


def medicine_shelf():
    """Open steel shelves in the dispensary. Every box and bottle is plain."""
    t = cm("care_shelf_medicine_a", 45, .3)
    for x in (-59, 59):
        for z in (-18.6, 18.6):
            t.add(m.box(x - 1.6, x + 1.6, 0, 200, z - 1.6, z + 1.6, "steel"), m.box(x - 2.4, x + 2.4, 0, 1.6, z - 2.4, z + 2.4, "charcoal"))
    shelves = (12, 58, 97, 132, 165, 196)
    for y in shelves:
        t.add(m.box(-60, 60, y - 3, y, -20, 20, "galv"))
    t.add(_beam((-58, 14, -19.4), (58, 192, -19.4), 2.6, .8, "steel"), _beam((58, 14, -20.6), (-58, 192, -20.6), 2.6, .8, "steel"))
    rnd, bands = random.Random(11), ("teal", "blue", "orange", "pink", "lamp_green", "purple")
    x = -56                                                   # the big cartons below
    for w, h, sw in ((34, 30, "sand"), (30, 34, "bread"), (44, 26, "sand")):
        t.add(m.box(x, x + w, 11.8, 12 + h, -15, 15, sw), m.box(x + w / 2 - 2.4, x + w / 2 + 2.4, 13, 12.6 + h, -16, 16, "cream"))
        x += w + 2
    t.add(m.box(20, 46, 37.8, 48, -10, 10, "sign_white"))
    def row(y, x0, x1, kind, seed, high):
        g, x, i = [], x0, seed
        while True:
            w = (rnd.uniform(9, 14) if kind == "box" else 7.0)
            if x + w > x1:
                break
            if kind == "box":
                h = rnd.uniform(.55, .95) * high
                g += _carton(x + w / 2, y - .2, rnd.uniform(-1, 3), w - .8, h, 20, "sign_white", bands[i % 6])
                if h < high * .64:
                    g += _carton(x + w / 2, y + h - .3, 1, w - 2, high * .3, 17, "sign_white", bands[(i + 2) % 6])
            else:
                g += _bottle(x + w / 2, y - .2, 8 - 5 * (i % 2), 3.0, high * (.8 + .16 * (i % 3 == 0)), "wood_dark" if kind == "brown" else "sign_white", "sign_white" if kind == "brown" else bands[i % 6], "cream" if kind == "brown" else bands[(i + 3) % 6])
            x += w + .5
            i += 1
        return g
    t.add(row(58, -56, 10, "box", 0, 30), row(58, 14, 57, "white", 1, 24), row(97, -56, -14, "brown", 2, 20), row(97, 26, 57, "box", 3, 26), row(132, -20, 57, "box", 5, 24), row(165, -56, -6, "white", 0, 19), row(165, 28, 57, "brown", 1, 19))
    # trays with small things: rolled bandages, tubes
    for x0, x1, y, sw in ((-11, 23, 97, "sky"), (-56, -24, 132, "sky"), (-3, 25, 165, "teal")):
        t.add(tub(x0, x1, -9, 15, y + 8.6, 8.8, sw, wall=.8, r=2, narrow=1.2))
        n = int((x1 - x0) / 10.6)
        for i in range(n):
            t.add(m.lathe([(0, 0), (3.6, 0), (3.6, 9.4), (1.2, 9.4), (1.2, 8.6), (0, 8.6)], 8, "sign_white", at=(x0 + 6 + 10 * i, y + .6, 3 + 5 * (i % 2)), exact=True, colours=["sign_white", "sign_white", "cream", "ash", "ash"]))
    return metres(t)


def ward_screen():
    """Three frames on wheels, hinged together, with a pleated cloth in each."""
    t = cm("care_screen_curtain_a", 55, .35)
    H, W = 176, 62
    def leaf(first, last):
        g = []
        for x in ([0] if first else []) + [W]:
            g += m.tube((x, 11, 0), (x, H, 0), 1.5, "sign_white", segments=8)
        for y in (H - 1.6, 22):
            g += m.tube((0, y, 0), (W, y, 0), 1.3, "sign_white", segments=8)
        rows, n = [], 25
        for y, deep in ((H - 4.6, .8), (H - 8, 1.0), (H - 16, 2.0), (100, 2.3), (36, 2.0), (29, 1.0), (25.4, .8)):
            rows.append([(3.4 + (W - 6.8) * k / n, y, deep * math.sin(math.tau * k / 5)) for k in range(n + 1)])
        g += sheet(rows, .7, "teal", lambda i, k: "sky" if i in (0, 5) else "teal")
        for k in range(5):                                    # tapes round the rods
            x = 6 + (W - 12) * k / 4
            for y0, y1 in ((H - 7, H + .6), (20, 28)):
                g += m.box(x - .9, x + .9, y0, y1, -2.1, 2.1, "sign_white")
        return g
    def castor(x, z, a):
        g = m.lathe([(0, -1.4), (4, -1.4), (4.4, -.8), (4.4, .8), (4, 1.4), (0, 1.4)], 12, "charcoal", at=(0, 4.4, 1.6), axis="x", exact=True)
        g += pair(m.box(1.6, 2.4, 3.6, 11.4, -.4, 3.2, "steel")) + m.box(-2.4, 2.4, 9.4, 11.6, -2.4, 3.2, "steel")
        return m.move(m.rotate(g, "y", a), x, 0, z)
    t.add(m.move(leaf(True, False), -W / 2, 0, 0))
    ends = [(-W / 2, 0), (W / 2, 0)]
    for s, a in ((1, 40), (-1, 40)):
        wing = leaf(False, True)
        m.rotate(wing, "y", -a)
        m.move(wing, W / 2, 0, 0)
        if s < 0:
            wing = m.mirror_x(wing)
        t.add(wing)
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        ends.append((s * (W / 2 + W * c), W * q))
    for i, (x, z) in enumerate(ends):
        t.add(castor(x, z, (20, -35, 60, -50)[i]), m.lathe([(0, 0), (1.9, 0), (1.9, 2), (0, 3)], 10, "charcoal", at=(x, H - .6, z), exact=True))
        # a cross foot, so that it cannot tip
        t.add(m.box(x - 1.4, x + 1.4, 11, 14, z - 1.4, z + 1.4, "steel"))
    return metres(t)


# ---------------------------------------------------------------- the two buildings
def fire_station():
    """A fire station of a small town: two bays deep enough for the engine, one door up and one down, a wing for the crew
    with its board left blank, and the tower where wet hoses hang to dry."""
    from things.town import aircon, behind, door, pane, sidewin
    t = cm("rescue_fire_station_a", 40, 1.0)
    Y, F, B = 12, 314, -430                                   # floor, front and back of the walls
    t.add(m.box(-600, 600, 0, Y, -455, 345, "concrete"), m.prism([(344, 0), (455, 0), (455, 1), (344, Y)], -585, 245, "concrete_dark", axis="x"))
    # the engine hall
    front = [(-580, Y - 1), (-540, Y - 1), (-540, 372), (-190, 372), (-190, Y - 1), (-150, Y - 1), (-150, 372), (200, 372), (200, Y - 1), (240, Y - 1), (240, 470), (-580, 470)]
    t.add(solid(front, "cream", z0=290, z1=F, inside="cream", paint=[("brick", [m.rect(-579, Y - .5, -541, 90)]), ("brick", [m.rect(-189, Y - .5, -151, 90)]), ("brick", [m.rect(201, Y - .5, 239, 90)])]))
    t.add(m.box(-580, -556, Y - 1, 470, B, 291, "cream"), m.box(-583, -553, Y - 1, 90, B - 3, 291, "brick"), m.box(216, 240, Y - 1, 470, B, 291, "cream"), m.box(-557, 217, Y - 1, 470, B, B + 22, "cream"), m.box(-583, 243, Y - 1, 90, B - 3, B + 20, "brick"))
    t.add(m.box(-556, 216, Y - 1, 440, B + 20, B + 26, "galv_dark"), m.box(-557, -551, 90, 440, B + 22, 291, "galv_dark"), m.box(211, 217, Y - 1, 440, B + 22, 291, "galv_dark"))
    t.add(m.box(-596, 256, 462, 510, B - 16, 334, "red", bevel=3), m.box(-580, 240, 508, 514, B, 318, "concrete_dark"))
    for x in (-440, -60):                                     # vents that turn in the wind
        t.add(m.lathe([(0, 0), (20, 0), (20, 14), (32, 22), (36, 34), (30, 46), (0, 52)], 14, "galv", at=(x, 512, -200), exact=True))
    # the doors: one rolled up under its lintel, one shut
    for node, x0, low in (("door_left", -540, 326), ("door_right", -150, Y)):
        g = m.box(x0 - 6, x0 + 356, low, 380, 270, 282, "red") + m.box(x0 + 1, x0 + 349, low, low + 14, 266, 286, "charcoal", bevel=1)
        n = int((372 - low) / 30)
        for i in range(n):
            y = low + 32 + 30 * i
            if y < 372 and not 190 < y < 236:
                g += m.box(x0 + 1, x0 + 349, y - 4, y, 280, 285, "maroon")
        if low < 100:
            for i in range(5):                                # a row of small panes
                g += m.box(x0 + 22 + 64 * i, x0 + 72 + 64 * i, 192, 230, 279, 286, "sign_white") + m.box(x0 + 27 + 64 * i, x0 + 67 + 64 * i, 197, 225, 283, 288.4, "sky")
            g += m.box(x0 + 160, x0 + 190, 40, 48, 281, 292, "steel", bevel=1.4)
        t.part(node, (x0 + 175, 376, 276), g)
        for x in (x0 - 7, x0 + 349):                          # its rails
            t.add(m.box(x, x + 8, Y - 1, 384, 264, 292, "steel"))
    for x in (-565, -170, 220):                               # posts keep the big wheels off the wall
        t.add(m.tube((x, 0, 352), (x, 96, 352), 9, "yellow", segments=10), m.tube((x, 60, 352), (x, 76, 352), 9.6, "black", segments=10))
    for x in (-365, 25):                                      # a lamp over each door, and the red one between
        t.add(m.box(x - 26, x + 26, 396, 412, 312, 340, "charcoal", bevel=2), m.box(x - 20, x + 20, 391, 397, 318, 336, "lamp_white"))
    t.add(m.box(-186, -154, 396, 404, 312, 346, "charcoal", bevel=1.6), m.lathe([(0, 0), (12, 0), (12, 12), (8, 20), (0, 23)], 14, "lamp_red", at=(-170, 403, 331), exact=True))
    # what shows inside through the open door: coats and helmets on their pegs, a shelf
    t.add(m.box(-530, -200, 236, 246, B + 24, B + 40, "wood"), m.box(-530, -200, Y, 60, B + 24, B + 70, "wood"))
    for i in range(6):
        x = -502 + 55 * i
        t.add(m.box(x - 17, x + 17, 110, 226, B + 28, B + 52, "yellow", bevel=5), m.box(x - 17.6, x + 17.6, 132, 141, B + 27, B + 53, "reflect"), m.box(x - 17.6, x + 17.6, 172, 181, B + 27, B + 53, "reflect"), m.lathe([(0, 0), (20, 0), (20, 3), (14, 5), (12, 16), (0, 21)], 12, "red", at=(x, 245, B + 50), exact=True), m.box(x - 14, x - 3, 58, 92, B + 36, B + 60, "black", bevel=2) + m.box(x + 3, x + 14, 58, 92, B + 36, B + 60, "black", bevel=2))
    # the wing of the crew
    t.add(m.box(238, 580, Y - 1, 330, B, 250, "cream"), m.box(243, 583, Y - 1, 90, B - 3, 253, "brick"), m.box(242, 598, 322, 356, B - 16, 270, "red", bevel=3), m.box(246, 582, 354, 360, B, 254, "concrete_dark"))
    t.add(door(275, 375, 224, 253, "red", y0=Y, glass="sky"), m.box(256, 394, 246, 256, 246, 330, "sign_white", bevel=2), pane(430, 550, 122, 230, 253, bars=1), m.box(262, 388, Y - 1, Y + 10, 251, 312, "concrete_dark"))
    t.add(m.box(300, 560, 266, 314, 248, 258, "red"), m.box(306, 554, 272, 308, 254, 261, "sign_white"))              # the blank board
    t.add(sidewin(30, 150, 122, 230, 580, bars=1), sidewin(-140, -20, 122, 230, 580, bars=1))
    # the tower
    t.add(m.box(330, 510, 328, 580, -330, -150, "cream"), m.box(316, 524, 576, 600, -344, -136, "red", bevel=3))
    for q in range(5):
        y = 440 + 22 * q
        t.add(m.box(365, 475, y, y + 9, -152, -143, "charcoal"), m.box(365, 475, y, y + 9, -337, -328, "charcoal"), m.box(508, 517, y, y + 9, -295, -185, "charcoal"), m.box(323, 332, y, y + 9, -295, -185, "charcoal"))
    t.add(m.tube((420, 598, -240), (420, 640, -240), 5, "steel", segments=8), m.lathe([(0, 0), (6, 0), (10, 8), (26, 34), (22, 34), (0, 12)], 14, "red", at=(420, 628, -240), axis="z", exact=True), m.box(408, 432, 616, 640, -258, -238, "charcoal", bevel=2))
    for x in (456, 492):                                      # the ladder up to it
        t.add(m.tube((x, 356, -142), (x, 586, -142), 2.4, "steel", segments=6))
    # the left side: high windows; a hose reel in its box and the filling pipe for the engine
    t.add(sidewin(-330, -210, 300, 390, -583, bars=1), sidewin(-120, 0, 300, 390, -583, bars=1), sidewin(90, 210, 300, 390, -583, bars=1))
    reel = m.box(-40, 40, 100, 180, -4, 18, "red", bevel=2) + disc(0, 140, 16, 27, 6, "sign_white", "z", 18) + disc(0, 140, 20, 9, 6, "charcoal", "z", 12)
    t.add(m.move(m.rotate(reel, "y", -90), -581, 0, 60), m.path_tube([(-598, 0, -200), (-598, 70, -200), (-598, 230, -200), (-578, 236, -200)], 6, "red", sides=8), m.box(-606, -590, 78, 94, -208, -192, "ochre", bevel=2))
    # the back: doors, windows, pipes, an air conditioner, the drum the crew trains with
    t.add(behind(door(-60, 40, 224, -B + 3, "red", y0=Y, glass="lamp_white")), m.box(-74, 94, 250, 260, B - 60, B + 4, "red", bevel=2), behind(door(-460, -370, 224, -B + 3, "red", y0=Y)))
    for x, w, bars in ((-520, 120, 1), (-340, 120, 1), (120, 70, 0)):
        t.add(pane(x, x + w, 280, 380, B - 1, bars=bars, back=True))
    t.add(pane(290, 350, 170, 230, B - 1, bars=0, back=True), pane(490, 550, 170, 230, B - 1, bars=0, back=True), aircon(-150, 150, -B + 1, back=True))
    for x, top in ((-540, 470), (200, 470), (560, 326)):
        t.add(m.tube((x, Y - 1, B - 11), (x, top, B - 11), 6, "sign_white", segments=8), m.box(x - 14, x + 14, top - 26, top, B - 22, B + 2, "sign_white", bevel=2), *[m.box(x - 9, x + 9, y, y + 5, B - 14, B + 2, "steel") for y in (120, top * .6)])
    # beside the drive the stand pipe where the engine fills its tank: a red pipe, a wheel to open it, a brass mouth
    t.add(m.lathe([(0, 0), (13, 0), (13, 4), (7, 6), (6, 8), (6, 74), (9, 76), (9, 86), (3, 89), (3, 98), (0, 98)], 12, "red", at=(420, Y - 1, 312), exact=True), m.path_tube([(420, 92, 312), (420, 92, 334), (420, 80, 342), (420, 70, 342)], 5, "red", sides=8), m.tube((420, 60, 342), (420, 72, 342), 6.6, "ochre", segments=10))
    t.add(_ring(420, Y + 95, 312, 12, 1.8, "charcoal", "y", 14, 5), m.box(408, 432, Y + 93.6, Y + 96.4, 310, 314, "charcoal"), m.box(418, 422, Y + 93.6, Y + 96.4, 300, 324, "charcoal"))
    return metres(t)


def hospital():
    """A small hospital on two floors: a ramp and a wide canopy for the ambulance, a green cross, the white H on blue."""
    from things.town import aircon, behind, door, pane, sidewin
    t = cm("town_hospital_a", 40, 1.0)
    F, B, G, U, T = 200, -400, 16, 330, 636                   # front, back, ground floor, upper floor, top of the walls
    t.add(m.box(-900, 900, 0, G, -450, 440, "concrete"), m.box(-860, 860, G - 1, T, B, F, "sign_white"), m.box(-863, 863, G - 1, 96, B - 3, F + 3, "blue"), m.box(-864, 864, U - 14, U + 10, B - 4, F + 4, "sky"))
    t.add(m.box(-874, 874, T - 4, T + 26, B - 14, F + 14, "blue", bevel=3), m.box(-852, 852, T + 24, T + 29, B + 8, F - 8, "concrete_dark"))
    # the middle comes forward and stands a little higher; on it the sign
    t.add(m.box(-190, 190, G - 1, 676, F - 20, 260, "cream"), m.box(-204, 204, 672, 700, F - 34, 274, "blue", bevel=3), m.box(-193, 193, G - 1, 96, F - 20, 263, "blue"))
    H = [(-34, -46), (-16, -46), (-16, -9), (16, -9), (16, -46), (34, -46), (34, 46), (16, 46), (16, 9), (-16, 9), (-16, 46), (-34, 46)]
    t.add(m.prism(m.rect(-76, 516, 76, 656), 256, 268, "blue", paint_hi=dict(regions=[("lamp_white", [[(x, y + 586) for x, y in H]])])))
    t.add(pane(-140, -20, 390, 480, 260, bars=1), pane(20, 140, 390, 480, 260, bars=1))
    # the canopy; an ambulance (2.4 m high) stands under it
    t.add(m.box(-250, 250, 318, 350, 250, 436, "sign_white", bevel=3), m.box(-254, 254, 326, 342, 248, 440, "blue", bevel=2), m.box(-60, 60, 310, 320, 330, 380, "lamp_white"))
    for x in (-224, 224):
        t.add(m.tube((x, G - 1, 404), (x, 322, 404), 11, "sign_white", segments=12), m.box(x - 18, x + 18, G - 1, G + 26, 386, 422, "blue", bevel=2))
    cross = lambda r, w: [(-w, -r), (w, -r), (w, -w), (r, -w), (r, w), (w, w), (w, r), (-w, r), (-w, w), (-r, w), (-r, -w), (-w, -w)]
    sign = m.box(-46, 46, -46, 46, 0, 8, "sign_white", bevel=1.4) + m.prism(cross(34, 11.6), 6, 12, "lamp_green")
    t.add(m.move(sign, 0, 396, 432), m.box(-30, 30, 340, 354, 430, 442, "charcoal"))
    # wide glass doors
    t.add(m.box(-120, 120, G - 1, 262, 256, 268, "charcoal"), m.box(-108, -4, G + 4, 240, 262, 272, "sky"), m.box(4, 108, G + 4, 240, 262, 272, "sky"), pair(m.box(10, 15, 100, 160, 268, 278, "steel")), m.box(-108, 108, 246, 256, 262, 272, "lamp_white"))
    # ramp and steps
    t.add(m.prism([(438, 0), (700, 0), (438, G)], 80, 240, "concrete_dark", axis="x"), m.box(-240, 60, 0, 8, 438, 476, "concrete_dark"))
    for x in (88, 232):
        t.add(*[m.tube((x, 0 if z > 440 else G - 1, z), (x, 96 + G * (690 - z) / 260, z), 3, "steel", segments=6) for z in (690, 565, 446)], m.tube((x, 96, 694), (x, 96 + G, 442), 3.4, "steel", segments=6), m.tube((x, 52, 690), (x, 52 + G, 446), 2.4, "steel", segments=6))
    # the wards: rows of windows, some with the blind half down
    for side in (0, 1):
        for k, y in ((0, 130), (1, 436)):
            for i in range(4):
                for s in (-1, 1):
                    x = s * (286 + 146 * i)
                    if side and k == 0 and (s, i) in ((1, 0), (-1, 2)):
                        continue                              # doors at the back
                    t.add(pane(x - 52, x + 52, y, y + 116, B if side else F, bars=1, back=bool(side)))
                    drop = (0, 40, 0, 66, 24, 0, 52, 0)[(i * 3 + k * 5 + (s > 0) + 2 * side) % 8]
                    if drop:
                        q = (B - 8.6, B) if side else (F, F + 8.6)
                        t.add(m.box(x - 50, x - 3.4, y + 116 - drop, y + 114, *q, "cream"), m.box(x + 3.4, x + 50, y + 116 - drop, y + 114, *q, "cream"))
    for x in (-110, 0, 110):
        t.add(pane(x - 40, x + 40, 470, 552, B, bars=0, back=True))
    # the ends: a window on each floor, two of them
    for y in (130, 436):
        t.add(sidewin(-300, -190, y, y + 116, -860, bars=1), sidewin(-10, 100, y, y + 116, -860, bars=1), sidewin(-10, 100, y, y + 116, 860, bars=1), sidewin(-300, -190, y, y + 116, 860, bars=1))
    # the back: a door for the kitchen, one for the laundry, pipes, coolers, the tank of water and the tall chimney
    t.add(behind(door(-338, -234, 230, -B, "blue", y0=G, glass="lamp_white")), m.box(210, 362, 254, 264, B - 48, B + 4, "blue", bevel=2), behind(door(526, 630, 230, -B, "blue", y0=G)), m.box(-654, -502, 254, 264, B - 48, B + 4, "blue", bevel=2))
    t.add(behind(door(-60, 60, 236, -B, "steel", y0=G, leaves=2)), m.box(-90, 90, 256, 268, B - 48, B + 4, "blue", bevel=2))
    for x, y in ((-215, 140), (-360, 330 + 20), (360, 350), (505, 350)):
        t.add(aircon(-x, y, -B, back=True))
    for x in (-840, -170, 170, 840):
        t.add(m.tube((x, G - 1, B - 12), (x, T, B - 12), 7, "sign_white", segments=8), m.box(x - 15, x + 15, T - 30, T - 2, B - 24, B + 2, "sign_white", bevel=2), *[m.box(x - 10, x + 10, y, y + 5, B - 14, B + 2, "steel") for y in (300,)])
    for x in (-840, 840):
        t.add(m.tube((x, G - 1, F + 12), (x, T, F + 12), 7, "sign_white", segments=8), m.box(x - 15, x + 15, T - 30, T - 2, F - 2, F + 24, "sign_white", bevel=2), *[m.box(x - 10, x + 10, y, y + 5, F - 2, F + 14, "steel") for y in (300,)])
    # on the roof: the lift's room, two big coolers
    t.add(m.box(-120, 120, T + 26, 740, -330, -110, "sign_white"), m.box(-132, 132, 736, 752, -342, -98, "blue", bevel=3), m.box(-60, 20, T + 28, 726, -112, -104, "blue"), *[m.box(118, 126, T + 50 + 14 * i, T + 57 + 14 * i, -270, -170, "charcoal") for i in range(4)])
    for x in (-560, 480):
        t.add(m.box(x - 90, x + 90, T + 28, T + 90, -250, -130, "galv", bevel=3), *[m.lathe([(0, 0), (34, 0), (34, 10), (28, 10), (26, 5), (0, 5)], 16, "galv_dark", at=(x + s * 44, T + 88, -190), exact=True, colours=["galv_dark", "galv_dark", "galv_dark", "charcoal", "charcoal"]) for s in (-1, 1)])
    # two benches, two green tubs
    for s in (-1, 1):
        x = s * 420
        t.add(m.box(x - 90, x + 90, G + 38, G + 44, 268, 312, "wood", bevel=1), m.box(x - 90, x + 90, G + 60, G + 88, 262, 268, "wood", bevel=1), *[m.box(x + q - 4, x + q + 4, G - 1, G + 39, 270, 308, "steel") + m.box(x + q - 4, x + q + 4, G - 1, G + 84, 266, 272, "steel") for q in (-70, 70)])
        t.add(m.lathe([(0, 0), (30, 0), (40, 44), (34, 44), (33, 36), (0, 36)], 14, "concrete_dark", at=(s * 600, G - 1, 300), exact=True, colours=["concrete_dark"] * 4 + ["bark"]), m.blob((s * 600, G + 76, 300), (44, 46, 44), "leaf", subdiv=1, jitter=.16, seed=3 + s, smooth=False), m.blob((s * 600 + 16, G + 102, 306), (28, 28, 28), "tank_green", subdiv=1, jitter=.16, seed=8 + s, smooth=False))
    return metres(t)


THINGS = {
    "gear_cabinet_display_a": display_cabinet, "gear_kitchen_unit_a": kitchen_unit, "gear_stove_oven_a": stove, "gear_bed_double_a": double_bed,
    "gear_armchair_a": armchair, "gear_table_coffee_a": coffee_table, "gear_curtains_a": curtains, "gear_chairs_stacked_a": chair_stack,
    "gear_brazier_a": brazier, "care_desk_reception_a": reception, "care_bench_waiting_a": waiting_bench, "care_shelf_medicine_a": medicine_shelf,
    "care_screen_curtain_a": ward_screen, "rescue_fire_station_a": fire_station, "town_hospital_a": hospital,
}
