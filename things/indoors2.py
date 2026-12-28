"""Things for a room, second part: clinic, office, fire and school things. In centimetres."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.gear import _soft as soft_rect
from things.gear import cord
from things.housing import _beam, _ring, disc, loft
from things.indoors import bow_handle, cushion, pair, plate_with_hole, slab, tub
from things.sport import cells, ribbon, sheet, soft


def _star(r, sw="steel", high=10.0, wheel=3.0, n=5):
    """The foot of a stand: arms like a star, a castor under each."""
    g = m.lathe([(0, high - 3), (3.2, high - 3), (3.2, high + 2), (2, high + 4), (0, high + 4)], 10, sw, exact=True)
    for i in range(n):
        a = math.tau * i / n
        c, d = math.sin(a), math.cos(a)
        g += m.tube((0, high, 0), (r * c, wheel * 2 + 1.2, r * d), 1.7, sw, segments=6, r1=1.3)
        g += m.tube((r * c, wheel, r * d), (r * c, wheel * 2 + 2, r * d), 1.1, sw, segments=5) + m.lathe([(0, -1.4), (wheel, -1.4), (wheel, 1.4), (0, 1.4)], 10, "charcoal", at=(r * c, wheel, r * d), axis="x", exact=True)
    return g


# ---------------------------------------------------------------- the clinic
def vitals():
    """A monitor on a rolling stand: the heart's line on the screen, the arm cuff on its hook, a clip for the finger."""
    t = cm("care_monitor_vitals_a", 50, .3)
    t.add(_star(27), m.tube((0, 10, 0), (0, 116, 0), 1.7, "steel", segments=8))
    lines = []
    lines += [(sw, [m.rect(5, y, 12.4, y + 3.6)]) for y, sw in ((6, "lamp_green"), (-1, "yellow"), (-8, "lamp_white"))]
    g = m.box(-16.4, 16.4, -13.4, 13.4, -4.6, 4, "sign_white", bevel=1.4) + m.prism(m.rect(-14.2, -9.6, 14.2, 11.6), 3, 4.6, "navy", paint_hi=dict(regions=lines))
    trace = [("lamp_green", [(-12.4, 7), (-8, 7), (-6.8, 8.6), (-5.6, 7), (-4.6, 5.8), (-3.2, 10.6), (-1.8, 4.4), (-.8, 7), (2.4, 7)]), ("yellow", [(-12.4 + 1.5 * i, 1.5 * math.sin(1.25 * i)) for i in range(11)]), ("lamp_white", [(-12.4 + 1.5 * i, -6 + 1.1 * math.sin(.9 * i + 1)) for i in range(11)])]
    for sw, line in trace:
        for a, b in zip(line, line[1:]):
            g += _beam((*a, 5.2), (*b, 5.2), 1.0, 1.6, sw)
    for i, sw in enumerate(("lamp_green", "sky", "sky", "sky", "lamp_red")):
        g += m.box(-13 + 5.6 * i, -9.4 + 5.6 * i, -12.4, -10.6, 3.4, 5.2, sw)
    g += m.path_tube([(-9, 12.6, 0), (-9, 17, 0), (9, 17, 0), (9, 12.6, 0)], 1, "charcoal", sides=6, up=(0, 0, 1)) + m.box(-9, 9, -6, 7, -5.8, -4, "galv", bevel=.4)
    for i in range(4):
        g += m.box(-7, 7, -4 + 2.6 * i, -2.8 + 2.6 * i, -6.4, -5.4, "charcoal")
    t.add(m.move(m.rotate(g, "x", -10), 0, 126, 1), m.box(-4, 4, 112, 117, -4, 4, "charcoal", bevel=.8))
    # a basket for the leads
    t.add(tub(-15, 15, 2, 20, 92, 11, "sky", wall=.8, r=3), m.box(-3, 3, 82, 88, -2.4, 3.4, "steel", bevel=.5), cushion(-10, 6, 82, 89, 5, 17, "navy", r=2.4, crown=1, corner=3))
    # the cuff hangs open from a hook on one side, its coiled tube runs up to the monitor
    for s in (-1, 1):
        t.add(m.path_tube([(0, 106, 0), (s * 17, 106, 0), (s * 19.6, 107, 0), (s * 20, 109.4, 0)], .8, "steel", sides=6, up=(0, 0, 1)))
    t.add(m.box(-2.6, 2.6, 103.6, 108.4, -2.6, 2.6, "charcoal", bevel=.6))
    arc = [(-19 + 6.8 * math.cos(math.radians(a)), 0, 7.4 * math.sin(math.radians(a))) for a in range(130, 441, 24)]
    band = [[(x, y, z) for x, _, z in arc] for y in (90, 92, 101, 103.4)]
    t.add(sheet(band, 1.5, "navy", lambda i, k: "sky" if k in (0, 1, 2) and i == 1 else "navy"), m.tube((-19.4, 102, 7), (-19.4, 106.8, 0), .8, "navy", segments=5))
    coil = [(-14 - 1.7 * math.cos(1.1 * i) + .1 * i, 98 - 7 * math.sin(math.pi * i / 34) + 17 * i / 34, 6 + 1.7 * math.sin(1.1 * i)) for i in range(35)]
    t.add(m.path_tube([(-15.4, 97, 5.6)] + coil + [(-9.4, 118.6, 3.6)], .5, "charcoal", sides=4))
    clip = m.box(-2, 2, -3.2, 3.2, -1.6, -.2, "sky", bevel=.5) + m.box(-2, 2, -3.2, 3.2, .3, 1.7, "sign_white", bevel=.5) + m.box(-1.4, 1.4, -.6, .8, -.6, .8, "charcoal")
    t.add(m.move(clip, 19.6, 98, 0), cord([(19.6, 100.6, 0), (19.6, 106, .8), (18, 110.4, 2.2), (15.4, 108.4, 3.8), (13, 104.4, 4.8), (10, 107, 5), (9, 118, 3)], .4, "charcoal", 3, 4))
    return metres(t)


def baby_scale():
    """The scale of baby day: a curved tray with a cloth in it, a read-out in front, on a small steel trolley."""
    t = cm("care_scale_baby_a", 50, .3)
    for x in (-24, 24):
        for z in (-15, 15):
            t.add(m.tube((x, 5, z), (x, 73, z), 1.3, "steel", segments=7), m.lathe([(0, -1.3), (3, -1.3), (3, 1.3), (0, 1.3)], 10, "charcoal", at=(x, 3, z), axis="x", exact=True))
        t.add(m.path_tube([(x, 30, -15), (x, 30, 15)], 1, "steel", sides=5))
    t.add(tub(-26, 26, -17, 17, 32, 4, "galv", wall=.8, r=2, narrow=.6), m.box(-26, 26, 72, 75, -17, 17, "galv", bevel=.8))
    for i, sw in enumerate(("yellow", "sky", "sign_white")):  # folded blankets, a pile of nappies
        t.add(cushion(-21, 3, 28.6 + 4.6 * i, 33.6 + 4.6 * i, -12, 12, sw, r=1.9, crown=.4, corner=3))
    for i in range(3):
        t.add(cushion(7, 22, 28.6 + 3.6 * i, 32.6 + 3.6 * i, -10, 9, "white", r=1.7, crown=.3, corner=3, n=2))
    t.add(m.prism([(-14, 74.6), (15, 74.6), (15, 77.4), (9.6, 82.6), (-14, 82.6)], -20, 20, "sign_white", axis="x", bevel=.9))
    face = m.prism(m.rect(-9, -2.2, 9, 2.4), -.6, .7, "charcoal", bevel=.2, paint_hi=dict(regions=[("lamp_green", [m.rect(-7.4, -1.2, 3.4, 1.4)]), ("lamp_red", [m.ngon(6.2, .1, 1.0, 8)])]))
    t.add(m.move(m.rotate(face, "x", -46), 0, 80, 12.6), m.box(-7, 7, 82, 85.4, -6, 6, "galv"))
    def dish(lift, edge, sw, colour=None, thick=1.4):
        rows = []
        for i in range(11):
            x = -29 + 5.8 * i
            rows.append([(x * edge, 85.4 + lift + 7.4 * abs(x / 29) ** 3.2 + 4.6 * abs(q) ** 3, 16.4 * edge * q * (1 - .22 * abs(x / 29) ** 5)) for q in (1, .82, .5, 0, -.5, -.82, -1)])
        return sheet(rows, thick, sw, colour)
    t.add(dish(0, 1, "sign_white"), dish(1.4, .8, "pink", lambda i, k: "sign_white" if i in (1, 8) else "pink", 1.0))
    return metres(t)


def stretcher():
    """The ambulance's stretcher: its back raised, three straps, folding legs on four wheels."""
    t = cm("care_stretcher_a", 50, .4)
    H = 60
    for s in (-1, 1):
        t.add(m.tube((s * 25, H, -92), (s * 25, H, 92), 1.8, "steel", segments=8), _beam((s * 22, H - 2, -62), (s * 22, 15, 62), 3.4, 2.2, "steel"), _beam((s * 19, H - 2, 62), (s * 19, 15, -62), 3.4, 2.2, "steel"))
        t.add(m.tube((s * 18, 37.4, 0), (s * 24, 37.4, 0), 2.2, "charcoal", segments=8), m.tube((s * 20.6, 16, -70), (s * 20.6, 16, 70), 1.6, "steel", segments=7))
        # the side rail, folded up
        t.add(m.path_tube([(s * 26.6, H, -34), (s * 27.4, H + 19, -28), (s * 27.4, H + 19, 22), (s * 26.6, H, 28)], 1.1, "steel", sides=6, up=(1, 0, 0)), m.tube((s * 27, H + 9, -31), (s * 27, H + 9, 25), .8, "steel", segments=5), *[m.tube((s * 26.8, H, z), (s * 27.4, H + 19, z), .8, "steel", segments=5) for z in (-13, 7)])
        for z in (-64, 64):
            t.add(m.lathe([(0, -1.8), (6, -1.8), (9, -1.8), (9.6, -1), (9.6, 1), (9, 1.8), (6, 1.8), (0, 1.8)], 16, "rubber", at=(s * 20.6, 9.6, z), axis="x", exact=True, colours=["galv", "rubber", "rubber", "rubber", "rubber", "rubber", "galv"]))
            t.add(m.prism([(z - 3, 18), (z + 3, 18), (z + 1.6, 8.4), (z - 1.6, 8.4)], s * 20.6 + 2.4, s * 20.6 + 3.6, "charcoal", axis="x"), m.prism([(z - 3, 18), (z + 3, 18), (z + 1.6, 8.4), (z - 1.6, 8.4)], s * 20.6 - 3.6, s * 20.6 - 2.4, "charcoal", axis="x"), m.box(s * 20.6 - 3.6, s * 20.6 + 3.6, 17, 19.4, z - 3.4, z + 3.4, "charcoal"), m.tube((s * 20.6 - 3.4, 9.6, z), (s * 20.6 + 3.4, 9.6, z), 1.2, "steel", segments=6))
    for z in (-70, 70):
        t.add(m.tube((-20.6, 16, z), (20.6, 16, z), 1.4, "steel", segments=7))
    for z in (-92, -46, 0, 46, 92):
        t.add(m.tube((-25, H, z), (25, H, z), 1.5, "steel", segments=6))
    t.add(m.path_tube([(-15, H, 92), (-15, H + 1, 98), (15, H + 1, 98), (15, H, 92)], 1.3, "steel", sides=6, up=(0, 1, 0)), m.tube((-10, H + 1, 98), (10, H + 1, 98), 2, "charcoal", segments=8))
    # the mattress: a flat part and a back that is raised, with a small pillow
    t.add(m.box(-23, 23, H + 1, H + 3, -30, 90, "charcoal"), cushion(-22.6, 22.6, H + 2.4, H + 10, -28, 90, "orange", r=2.6, crown=.6, corner=7))
    back = m.box(-22, 22, .6, 2.6, -62, 0, "charcoal") + cushion(-22.6, 22.6, 2, 9.6, -63, -.6, "orange", r=2.6, crown=.6, corner=7) + cushion(-16, 16, 9.4, 14.4, -58, -36, "sign_white", r=2.4, crown=2, corner=4)
    t.add(m.move(m.rotate(back, "x", 34), 0, H + 1, -28), *[_beam((x, H, -66), (x, H + 24, -61), 2, 1.4, "steel") for x in (-16, 16)])
    # straps, each over the top and down to the rails, with its buckle
    for z, y in ((62, H + 10.8), (22, H + 10.8), (-14, H + 10.8)):
        line = [(-26.8, H - 2, z), (-27.4, H + 3, z), (-24.4, y - 1.8, z), (-20, y + .2, z), (0, y + .8, z), (20, y + .2, z), (24.4, y - 1.8, z), (27.4, H + 3, z), (26.8, H - 2, z)]
        t.add(ribbon(line, 4.6, .8, "black", (0, 0, 1)), m.box(-3.4, 3.4, y + .4, y + 2.4, z - 3, z + 3, "steel", bevel=.5), m.box(-1.6, 1.6, y + 1, y + 3.3, z - 1.4, z + 1.4, "lamp_red", bevel=.4))
    t.add(cushion(-19, 19, H + 10, H + 17, 72, 89, "sky", r=2.6, crown=.8, corner=4))
    return metres(t)


# ---------------------------------------------------------------- the office
def _leg_chair(sw="teal", frame="charcoal", n=1):
    """A plain chair for visitors: an upholstered seat and back on a steel frame. It looks to +z."""
    g = cushion(-22, 22, 42, 47.4, -21, 22, sw, r=2.2, crown=1, corner=6, n=n)
    b = cushion(-21, 21, 0, 5, -14, 14, sw, r=2, crown=1, corner=5, n=n)
    g += m.move(m.rotate(m.rotate(b, "x", 90), "x", -9), 0, 74, -25.4)
    for s in (-1, 1):
        g += m.path_tube([(s * 20, 0, 21), (s * 19, 41.6, 18), (s * 19, 41.6, -19), (s * 20, 0, -27)], 1.5, frame, sides=4, up=(1, 0, 0)) + m.tube((s * 16, 40.6, -18), (s * 16, 80, -27.4), 1.2, frame, segments=5)
    return g


def service_counter():
    """A window in a wall where one stands in a queue: glass to talk through, a slot for papers, a board for the number.
    Both sides are finished; several stand side by side."""
    t = cm("office_counter_window_a", 40, .5)
    W = 75
    from things.build import solid
    hole = m.rect(-58, 108, 58, 188)
    t.add(solid(m.rect(-W, 0, W, 240), "cream", holes=[hole], z0=-7, z1=7, inside="cream", paint=[("teal", [m.rect(-74.5, .5, 74.5, 12)])], behind=[("teal", [m.rect(-74.5, .5, 74.5, 12)])]))
    t.add(m.box(-W + 2.4, W - 2.4, 102, 107.8, -34, 32, "wood"), m.box(-66, 66, 16, 98, 6, 9.6, "teal", bevel=1))
    for x in (-62, 0, 62):                                    # brackets under the counter on both sides
        for s in (-1, 1):
            t.add(m.prism([(s * 6, 102.4), (s * 27, 102.4), (s * 6, 84)], x - 2.4, x + 2.4, "wood_dark", axis="x"))
    t.add(m.frame(-54, 54, 112, 184, -8.6, 8.6, 4.4, "wood"), m.box(-55, 55, 120, 185, -.8, .8, "glass", mat="glass"), m.box(-54.6, 54.6, 118, 121.4, -2, 2, "steel"))
    for x in (-54, 54):
        t.add(m.box(x - 1.6, x + 1.6, 107, 121, -2, 2, "steel"))
    t.add(m.box(-1.6, 1.6, 121, 184.4, -2.6, 2.6, "steel"))
    # the voice comes through a ring of small holes; papers pass over a steel tray sunk in the counter
    for x in (-27, 27):
        for s in (1, -1):
            g = disc(x, 150, 2.0, 8.4, 1.2, "steel", "z", 18) + [f for i in range(7) for f in disc(x + (4.8 * math.cos(math.tau * i / 6) if i else 0), 150 + (4.8 * math.sin(math.tau * i / 6) if i else 0), 2.6, 1.3, 2.4, "black", "z", 6)]
            t.add(g if s > 0 else m.rotate(g, "y", 180))
        t.add(m.tube((x, 150, -2.2), (x, 150, 2.2), 8, "steel", segments=12, exact=True))
        t.add(tub(x - 16, x + 16, -13, 13, 109.2, 3.4, "steel", wall=1, r=3, narrow=3, inside="galv_dark"))
    # over the window the board: dashes, no number
    t.add(m.box(-34, 34, 198, 226, 6, 15, "charcoal", bevel=1.2), *[m.box(-24 + 18 * i, -12 + 18 * i, 210.4, 213.6, 14, 16.4, "lamp_red") for i in range(3)], m.box(-34, 34, 198, 226, -9.4, -6, "charcoal", bevel=.8))
    # what lies there: a pen on its chain, forms in a holder; behind, a stamp with its pad and a tray of files
    t.add(m.lathe([(0, 0), (2.6, 0), (2.2, 1.6), (0, 1.8)], 10, "steel", at=(64, 107.6, 25), exact=True), cord([(64, 108.8, 25), (60, 108.4, 28), (54, 108.4, 24), (50, 108.4, 28), (45, 108.6, 26)], .5, "steel", 3, 5), m.tube((46, 108.8, 26), (34, 108.8, 24), .9, "blue", segments=6))
    t.add(m.move(m.rotate(m.box(-10, 10, 0, 28, -1, 1, "sky", bevel=.3) + m.box(-8.6, 8.6, 1, 26, .4, 3.4, "sign_white") + m.box(-10, 10, 0, 9, 2.6, 4.6, "sky", bevel=.3), "x", -14), -60, 107.4, 18), m.box(-70, -50, 107.4, 109.4, 11, 26, "sky", bevel=.4))
    t.add(m.box(44, 58, 107.4, 109.6, -30, -20, "navy", bevel=.4), m.lathe([(0, 0), (3, 0), (3, 1.6), (1.1, 3), (1.1, 6), (2, 7.6), (1.6, 9.6), (0, 10)], 10, "wood_dark", at=(37, 107.6, -25), exact=True, colours=["black", "black", "wood_dark"] + ["wood_dark"] * 5))
    for i, sw in enumerate(("sand", "sky", "sand")):
        t.add(m.move(m.rotate(m.box(-14, 14, 0, 3, -9, 9, sw, bevel=.4), "y", (3, -5, 6)[i]), -45, 107.4 + 2.8 * i, -22.4))
    return t_joins(t)


def t_joins(t):
    t.scale(.01)
    return t.settle(joins=True)


def filing_cabinet():
    """Four drawers on rails, each a loose part; the second stands open, full of folders."""
    t = cm("office_cabinet_files_a", 45, .3)
    X, Z = 23, 30
    t.add(m.box(-X, -X + 1.6, 3, 131, -Z, Z - 2, "steel"), m.box(X - 1.6, X, 3, 131, -Z, Z - 2, "steel"), m.box(-X + 1, X - 1, 3, 131, -Z, -Z + 1.6, "steel"), m.box(-X - .2, X + .2, 130, 132.4, -Z - .2, Z, "steel", bevel=.6), m.box(-X + 1, X - 1, 3, 5, -Z, Z - 2, "steel"), m.box(-X + 1, X - 1, 0, 4, -Z + 2, Z - 5, "charcoal"))
    for y in (36, 67, 98.4):
        t.add(m.box(-X + 1, X - 1, y - .8, y + .8, Z - 6, Z - 2, "steel"))
    for i in range(4):
        y, out = 5.4 + 31.3 * i, 38 if i == 2 else 0
        g = m.box(-22.4, 22.4, y, y + 30, Z - 2.6, Z, "galv", bevel=.6)
        g += m.box(-9, 9, y + 20, y + 26, Z - .4, Z + 1.0, "steel", bevel=.3) + m.box(-7.6, 7.6, y + 21, y + 25, Z, Z + 1.8, "sign_white")
        g += m.box(-8, 8, y + 9, y + 11.4, Z + 2, Z + 3.4, "charcoal", bevel=.4) + pair(m.box(5.8, 8, y + 9, y + 11.4, Z - .4, Z + 3, "charcoal"))
        g += m.box(-20, 20, y + 2, y + 3, -24, Z - 2.2, "steel") + m.box(-20, 20, y + 2.4, y + 21, -24, -23, "steel") + pair(m.box(19, 20, y + 2.4, y + 22, -24, Z - 2.2, "steel")) if i == 2 else m.box(-20, 20, y + 2, y + 22, -24, Z - 2.2, "steel")
        g += pair(m.box(19.8, 21.6, y + 14, y + 16, -24, Z - 2.4, "charcoal"))
        if i == 2:
            for k in range(14):
                q = -20 + 3.3 * k
                sw = ("sand", "sand", "sky", "sand", "yellow", "sand", "pink")[k % 7]
                f = m.box(-18.4, 18.4, 0, 21, 0, 1.3, sw) + m.box(-17.6 + 11 * (k % 3), -8.2 + 11 * (k % 3), 20, 23.4, .2, 1.1, sw)
                g += m.move(m.rotate(f, "x", -9 if k > 3 else -5), 0, y + 2.1, q + 3)
        m.move(g, 0, 0, out)
        t.part("drawer_%d" % (i + 1), (0, y, out), g)
    t.add(m.lathe([(0, 0), (1.3, 0), (1.3, 1.6), (0, 1.6)], 10, "ochre", at=(16.6, 121.4 + 7.4, Z - .4), axis="z", exact=True))
    # a plant in a pot and a pile of files on top
    t.add(m.lathe([(0, 0), (5.4, 0), (7, 9), (7.6, 9), (7.6, 11), (6.4, 11), (6.2, 9.4), (0, 9.4)], 12, "tile", at=(-11, 132.2, -8), exact=True, colours=["tile"] * 6 + ["bark"]))
    for i in range(11):                                       # its leaves bend over
        a = math.tau * i / 11
        r, h = (10, 15) if i % 2 else (13, 8)
        c, d = math.cos(a), math.sin(a)
        t.add(ribbon([(-11 + 1.5 * c, 140.6, -8 + 1.5 * d), (-11 + r * .4 * c, 141 + h * .8, -8 + r * .4 * d), (-11 + r * .8 * c, 141 + h, -8 + r * .8 * d), (-11 + r * 1.1 * c, 141 + h * .6, -8 + r * 1.1 * d)], 2.6, .5, "leaf" if i % 2 else "lime", (-d, 0, c), steps=2))
    for i, (sw, a) in enumerate((("sand", 4), ("sky", -5), ("sand", 8))):
        t.add(m.move(m.rotate(m.box(-8, 8, 0, 2.2, -11, 11, sw, bevel=.3), "y", a), 11, 132.3 + 2.1 * i, 4))
    return metres(t)


def printer():
    """The office machine that copies, scans and prints: paper drawers below, the pages come out in the middle, the lid
    on top stands a little open."""
    t = cm("office_printer_a", 45, .35)
    for x in (-24, 24):
        for z in (-22, 20):
            t.add(m.lathe([(0, -1.4), (2.6, -1.4), (2.6, 1.4), (0, 1.4)], 10, "charcoal", at=(x, 2.6, z), axis="x", exact=True), m.box(x - 2.2, x + 2.2, 4.4, 7, z - 2.2, z + 2.2, "charcoal"))
    t.add(m.box(-30, 30, 6, 60, -28, 26, "sign_white", bevel=1.4), m.box(-30, 30, 59, 76, -28, 27, "sign_white", bevel=1.4))
    for i, (y0, y1) in enumerate(((9, 24), (25.6, 40.6), (42.2, 57))):
        t.add(m.box(-28, 28, y0, y1, 25, 28, "galv", bevel=.7), m.box(-9, 9, y1 - 5, y1 - 2.4, 27, 29.4, "charcoal", bevel=.5), m.box(22, 24, y0 + 3, y1 - 6, 27, 28.8, "lamp_green" if i else "sky"))
    # the hollow where the pages land
    t.add(m.box(-29.5, -24, 75, 93, -27.5, 25, "sign_white"), m.box(-24, 29.5, 75, 93, -27.5, -20, "sign_white"), m.box(-24.4, 28, 75.4, 77, -21, 24, "charcoal"), m.prism([(-20, 76.6), (22, 76.6), (22, 78.4), (-20, 81.4)], -20, 24, "charcoal", axis="x"))
    pages = slab(m.rect(-15, -10.5, 15, 10.5), 0, .65, "sign_white")
    t.add(m.move(m.rotate(pages, "x", 4.1), 2, 79.4, 6))
    t.add(m.box(-31, 31, 92, 100, -29, 27, "sign_white", bevel=1.2), m.box(-26, 24, 99, 101, -22, 21, "charcoal"), m.box(-23.4, 21.4, 100, 101.9, -19.4, 18.4, "sky"))
    # The original on the glass, with a picture and short lines of print.
    ink = [("sky", [m.rect(-12, -7, -2, 6)]),
           ("galv_dark", [m.rect(0, j, 12 if j < 4 else 8, j + .7) for j in range(-7, 7, 3)])]
    page = m.prism(m.rect(-15, -10.5, 15, 10.5), 0, .5, "sign_white", axis="y", paint_hi=dict(regions=ink))
    t.add(m.move(page, -5, 101.7, 5))
    # the panel: a small screen, keys, a green button
    p = m.box(-17, 13, 0, 2.6, -7, 7, "charcoal", bevel=.7) + m.box(-15, -2, 2, 3.6, -5, 5, "sky") + m.box(-13.8, -9, 3, 4.6, -3.4, 3.4, "sign_white") + m.box(6.8, 11, 2, 4, 1.4, 5, "lamp_green", bevel=.5)
    p += [f for i in range(3) for k in range(3) for f in m.box(.2 + 2.2 * i, 1.8 + 2.2 * i, 2, 3.7, -5 + 2.2 * k, -3.4 + 2.2 * k, "sign_white")]
    t.add(m.move(m.rotate(p, "x", 28), 12, 96, 31), m.box(2, 22, 91.4, 95.6, 24, 32, "charcoal", bevel=.6))
    # the side tray, folded out, with paper on it
    side_ = m.box(0, 30, 0, 1.6, -15, 15, "galv", bevel=.4) + m.box(2, 27, 1.2, 2.4, -10.5, 10.5, "sign_white") + pair(m.box(-.6, .6, 0, 1, -1, 1, "galv"))
    for z in (-11.6, 11.6):
        side_ += m.box(1, 16, 1, 4, z - .85, z + .85, "galv_dark", bevel=.35)
    t.add(m.box(29, 32, 10, 58, -24, 22, "galv", bevel=.8),
          m.box(29, 33, 59, 66, -17, 17, "charcoal", bevel=1))
    for i in range(6):
        t.add(m.box(31, 33.6, 16 + 3 * i, 17.4 + 3 * i, -18, 4, "charcoal"))
    for z in (-13, 13):
        t.add(m.tube((32, 48, z), (44, 70, z), .9, "galv_dark", segments=6))
    t.add(m.move(m.rotate(side_, "z", 26), 28.6, 62, 0))
    lid = m.box(-30.4, 30.4, 0, 6, 0, 52, "sign_white", bevel=1.4) + m.box(-26, 24, -1.2, .4, 5, 47, "white") + m.box(-28, -2, 5, 11.4, 4, 48, "sign_white", bevel=1.6) + m.box(4, 28, 5.4, 7.6, 8, 44, "galv", bevel=.6) + m.move(m.rotate(m.box(-1, 26, 0, 1.4, -14, 14, "galv", bevel=.4), "z", 16), -1, 9.4, 26)
    # The feed throat, side fences and a small stack move with the lid.
    lid += m.box(-3.6, -1, 6, 10.8, 13, 39, "charcoal")
    stack = m.box(-1, 22, 1, 2.3, -10.5, 10.5, "white")
    for z in (-11.4, 11.4):
        stack += m.prism([(0, 1), (15, 1), (12, 4), (0, 4)], z - .75, z + .75, "galv_dark")
    lid += m.move(m.rotate(stack, "z", 16), -1, 9.4, 26)
    t.part("lid", (0, 101, -27), m.move(m.rotate(lid, "x", -14), 0, 101.4, -27))
    t.add(pair(m.box(16, 24, 98, 104, -30.6, -26, "charcoal", bevel=.6)))
    # behind: a plate with slots, the cable
    t.add(m.box(-24, 24, 12, 54, -30, -27, "galv", bevel=.5), *[m.box(-18, 6, 36 + 4 * i, 38 + 4 * i, -31.4, -29.4, "charcoal") for i in range(4)], m.path_tube(soft([(16, 20, -29), (16, 18, -32), (17, 6, -32.4), (14, .9, -31), (2, .9, -30), (-8, .9, -31)], 3), .8, "black", sides=5))
    # Service door, catch and a second row of vents behind the fuser.
    t.add(m.box(-26, 26, 63, 90, -30.2, -27, "galv", bevel=.9),
          m.box(-8, 8, 82, 86, -32, -29, "charcoal", bevel=.6),
          m.box(-14, 14, 64, 70, 26, 29, "charcoal", bevel=.8))
    for i in range(9):
        t.add(m.box(-20 + i * 5, -18 + i * 5, 67, 76, -32, -29, "charcoal"))
    for i in range(4):
        t.add(m.box(-32, -29, 63 + i * 3, 64.5 + i * 3, -18, 10, "galv_dark"))
    return metres(t)


def water_cooler():
    """A bottle upside down on a cooler, two taps over a drip tray, paper cups at the side."""
    t = cm("office_cooler_water_a", 50, .3)
    side_ = [(-16, 3), (16, 3), (16, 55), (15, 58), (7, 58.6), (7, 82), (15, 84), (16, 86), (16, 97), (-16, 97)]
    t.add(m.prism(side_, -16, 16, "sign_white", axis="x", bevel=1.2), m.box(-14, 14, 0, 4, -14, 13, "charcoal"))
    t.add(m.box(-13, 13, 60.6, 82, 5.6, 8.4, "galv", bevel=.5), m.box(-12, 12, 57, 60, 6, 15, "charcoal", bevel=.6), *[m.box(-10 + 4 * i, -8 + 4 * i, 59, 60.9, 7.6, 14, "steel") for i in range(6)])
    for x, sw in ((-6, "blue"), (6, "red")):
        t.add(m.box(x - 2, x + 2, 74, 78, 7, 13, "sign_white", bevel=.7), m.tube((x, 71, 11.4), (x, 75, 11.4), 1.2, "sign_white", segments=7), m.box(x - 1.8, x + 1.8, 77, 79, 9.4, 15.6, sw, bevel=.5))
    t.add(m.box(-11, 11, 88, 94, 15, 17.4, "sky", bevel=.6), *[m.box(q - .9, q + .9, 90, 92, 16.6, 18.4, sw) for q, sw in ((-6, "blue"), (0, "lamp_green"), (6, "red"))])
    t.add(m.box(-12.6, 12.6, 9, 50, 15, 17.4, "sign_white", bevel=1), m.box(8, 10, 28, 36, 16.8, 18.6, "steel", bevel=.4))
    t.add(m.lathe([(0, 96), (15, 96), (14, 99.4), (6.6, 99.4), (6, 98), (0, 98)], 20, "sign_white", exact=True))
    # the bottle: ribs, a shoulder below, the water standing two thirds up
    body = [(0, 97.6), (3.4, 97.6), (3.4, 101), (6, 102.6), (12, 106), (13.6, 109), (13.6, 114), (12.9, 115), (13.6, 116), (13.6, 122), (12.9, 123), (13.6, 124), (13.6, 129), (13.6, 131), (12.9, 132), (13.6, 133), (13.6, 139), (12.4, 141.4), (9, 142), (8.4, 141.2), (0, 141.2)]
    t.add(m.lathe(body, 20, "sky", exact=True, colours=["blue"] * 12 + ["sky"] * 9), m.box(-5, 5, 140.6, 143.4, -1.4, 1.4, "sky", bevel=.6))
    # cups in a tube on the side
    t.add(m.lathe([(0, 60), (3.8, 60), (3.8, 86), (3.2, 86), (3.2, 64), (0, 64)], 12, "sky", at=(20, 0, -2), exact=True), m.box(15, 17.6, 64, 68, -4, 0, "charcoal"), m.box(15, 17.6, 78, 82, -4, 0, "charcoal"))
    t.add(m.lathe([(0, 50), (2.2, 50), (3.2, 58.4), (3.4, 58.4), (3.4, 60.6), (0, 60.6)], 12, "sign_white", at=(20, 0, -2), exact=True))
    # behind: the black pipe of the cooler, zigzag on its wires, and the cable
    pts = []
    for i in range(8):
        y = 80 - 8 * i
        pts += [(11 * (-1) ** i, y, -18), (11 * (-1) ** (i + 1), y, -18)]
    t.add(m.path_tube([(11, 86, -15.6)] + pts + [(-11, 18, -15.6)], .7, "black", sides=5, up=(0, 0, 1)), *[m.box(q - .5, q + .5, 20, 84, -18.4, -15.6, "charcoal") for q in (-8, 0, 8)])
    t.add(m.path_tube(soft([(12, 14, -15.4), (13, 12, -17.6), (13, 3, -18), (10, .8, -17), (0, .8, -17.6)], 3), .7, "black", sides=5))
    return metres(t)


def meeting_table():
    """A long table with six chairs; a jug, glasses and note pads wait for the meeting."""
    t = cm("office_table_meeting_a", 50, .5)
    top = [(-140, -34), (-132, -44), (-70, -50), (0, -52), (70, -50), (132, -44), (140, -34), (140, 34), (132, 44), (70, 50), (0, 52), (-70, 50), (-132, 44), (-140, 34)]
    t.add(slab(top, 71.6, 75.6, "wood", bevel=.9), m.box(-96, 96, 60, 71.8, -2, 2, "wood_dark"))
    for x in (-88, 88):
        t.add(m.box(x - 3, x + 3, 3, 72, -22, 22, "wood_dark", bevel=.8), m.box(x - 5, x + 5, 0, 4, -34, 34, "charcoal", bevel=1.2))
    for s in (-1, 1):
        for i, x in enumerate((-84, 0, 84)):
            c = _leg_chair()
            t.add(m.move(m.rotate(c, "y", (180 if s > 0 else 0) + (4, -3, 6)[i] * s), x + (3, 0, -2)[i], 0, s * (62 + (0, 4, -2)[i])))
            p = m.box(-10.5, 10.5, 0, 1.2, -14, 14, "sign_white") + m.box(-10.5, 10.5, 0, 2.2, -15.4, -13, ("blue", "red", "yellow")[i]) + m.tube((13.4, .9, -8), (14.6, .9, 6), .7, "navy", segments=5)
            t.add(m.move(m.rotate(p, "y", (0 if s > 0 else 180) + 5 * i - 6), x + 2, 75.4, s * 32))
    t.add(slab(soft_rect(-20, -11, 20, 11, 4, 3), 75.4, 76.8, "steel"), m.lathe([(0, 0), (5, 0), (6, 2), (6.4, 10), (5, 16), (4.6, 18.6), (5.4, 21), (4.8, 21), (4, 18), (4.8, 14), (0, 14)], 14, "sky", at=(-8, 76.6, 0), exact=True, colours=["glass"] * 9 + ["sky"]), m.path_tube([(-13.4, 92, 0), (-18, 92, 0), (-18, 82, 0), (-14, 80, 0)], .8, "glass", sides=5, up=(0, 0, 1)))
    for x, z in ((3, -5), (3, 5), (12, -5), (12, 5)):
        t.add(m.lathe([(0, 0), (2.8, 0), (3.4, 10), (2.9, 10), (2.4, 1.4), (0, 1.4)], 10, "glass", at=(x, 76.6, z), exact=True))
    return metres(t)


# ---------------------------------------------------------------- fire
def hose_reel():
    """The red reel on the wall, with its valve and the nozzle in its clip."""
    t = cm("rescue_hose_reel_a", 50, .3)
    C = 45
    t.add(m.box(-9, 9, 22, 68, -14, -11.4, "charcoal", bevel=.6), m.tube((0, C, -12), (0, C, 15.6), 3, "steel", segments=10))
    def flange(z):
        g = m.lathe([(6, 0), (28.4, 0), (30, .8), (30, 2.2), (28.4, 3), (25, 3), (23.4, 1.8), (11, 1.8), (9.6, 3), (6, 3)], 28, "red", at=(0, C, z), axis="z", exact=True)
        return g
    t.add(flange(-8), flange(9))
    # the hose, turn beside turn
    prof = [(10, -6)]
    for i in range(5):
        z = -5.2 + 2.95 * i
        prof += [(20.4, z), (22.4, z + .5), (23, z + 1.45), (22.4, z + 2.4)]
    prof += [(20.4, 9.6), (10, 9.6)]
    t.add(m.lathe(prof, 28, "black", at=(0, C, 0), axis="z", exact=True))
    t.add(m.lathe([(0, 0), (8, 0), (8, 2), (5, 3.4), (0, 3.4)], 18, "sign_white", at=(0, C, 11.6), axis="z", exact=True), disc(0, C, 14.4, 2.6, 2.4, "steel", "z", 8))
    # water comes up a pipe behind, through a valve with a red lever
    t.add(m.path_tube([(-19, 0, -11), (-19, 12, -11), (-19, 24, -11), (-8, 34, -11), (0, C, -11)], 1.9, "red", sides=8), m.tube((-19, 6.6, -11), (-19, 15, -11), 3, "ochre", segments=8), m.tube((-19, 10.8, -11), (-19, 10.8, -5.6), 1.2, "steel", segments=6), m.box(-29, -17.4, 9.6, 12, -7, -5, "red", bevel=.6), m.lathe([(0, 0), (4, 0), (4, 1.6), (0, 1.6)], 12, "red", at=(-19, 0, -11), exact=True))
    # the end of the hose: over the guide, up to the nozzle in its clip
    t.add(m.path_tube(soft([(21.4, C - 3, 2), (22.8, 30, 4), (25, 17, 7), (29.4, 9, 8.6), (34.6, 13, 8), (35.4, 24, 6.4), (35.4, 34, 5.6)], 3), 1.35, "black", sides=7))
    t.add(m.lathe([(0, 0), (1.9, 0), (1.9, 5), (2.6, 6), (2.6, 9), (1.7, 10), (1.2, 18), (1.6, 19), (.9, 19), (0, 16)], 12, "ochre", at=(35.4, 32, 5.6), exact=True, colours=["steel", "steel", "red", "red", "red", "ochre", "ochre", "ochre", "black"]))
    t.add(m.box(30.6, 34.4, 35, 41, 4.4, 6.8, "steel", bevel=.4), m.box(29.4, 32, 34, 42, -12, 6, "charcoal", bevel=.4), m.box(7, 32, 36, 40, -14, -11.4, "charcoal", bevel=.4))
    return metres(t)


def extinguisher():
    """A nine-kilogram extinguisher: a plain label with three small pictures of what burns."""
    t = cm("rescue_extinguisher_a", 50, .2)
    n = 28
    ring = lambda r, y: [(r * math.sin(math.tau * (k - .5) / n), y, r * math.cos(math.tau * (k - .5) / n)) for k in range(n)]
    prof = [(8.6, 0), (9.2, .8), (9.2, 3), (9.0, 3.6), (9.0, 14), (9.0, 16), (9.0, 21), (9.0, 26), (9.0, 28), (9.0, 38), (9.0, 41), (8.2, 45.4), (6.2, 48.4), (3.4, 50.2), (2.4, 50.6), (2.4, 52.4)]
    def paint(i, k, half):
        k = k if k < n / 2 else k - n
        if i < 3:
            return "black"
        if -5 <= k <= 4 and 4 <= i <= 8:
            if i == 6 and k in (-4, -3, -1, 0, 2, 3):
                return {-4: "orange", -3: "orange", -1: "yellow", 0: "yellow", 2: "sky", 3: "sky"}[k]
            return "blue" if i == 8 else "sign_white"
        return "red"
    t.add(loft([ring(r, y) for r, y in prof], "red", paint, low="black"))
    t.add(m.lathe([(0, 51), (2.8, 51), (2.8, 54.6), (2, 55.4), (2, 57), (0, 57)], 12, "ochre", exact=True), m.box(-1.6, 1.6, 53.4, 58, -3, 4, "charcoal", bevel=.5))
    # two levers one above the other, the pin with its ring, the gauge
    t.add(m.prism([(-3, 56), (8, 57.4), (12.4, 55.6), (12.8, 56.8), (8.4, 59.2), (-3, 58.2)], -1.4, 1.4, "charcoal", axis="x", bevel=.3))
    t.add(m.prism([(-3.4, 58.4), (0, 58.6), (8, 62.6), (13.4, 63), (13.4, 64.4), (7.6, 64.2), (-3.4, 60.6)], -1.4, 1.4, "red", axis="x", bevel=.3), m.tube((-2, 58.6, -1.6), (2.4, 58.6, -1.6), .5, "steel", segments=6))
    t.add(_ring(4.2, 56.9, -1.6, 1.8, .32, "yellow", "x", 12, 5), m.tube((-3, 58.6, -1.6), (4.6, 58.6, -1.6), .45, "yellow", segments=5))
    t.add(m.lathe([(0, 0), (1.9, 0), (1.9, 1.3), (1.5, 1.3), (1.4, 1.0), (0, 1.0)], 14, "steel", at=(0, 53.4, 3.2), axis="z", exact=True, colours=["steel", "steel", "steel", "steel", "lamp_green"]))
    # the hose bends out and down to its clip; the nozzle hangs beside the tank
    t.add(m.path_tube(soft([(-1, 54, 0), (-4.6, 54.4, 0), (-9.6, 51, .4), (-11.4, 44, .8), (-11, 32, .8), (-11, 24, .8)], 3), 1.05, "black", sides=8), m.lathe([(0, 13), (2.4, 13), (1.4, 24.6), (0, 24.6)], 12, "black", at=(-11, 0, .8), exact=True))
    t.add(m.box(-12.8, -8.4, 28, 30, -1.2, 2.8, "charcoal", bevel=.4), _ring(0, 29, 0, 9.0, .45, "charcoal", "y", 28, 4))
    return metres(t)


def fire_beaters():
    """What every farm has ready in the dry months: rubber flaps on long poles, in a rack at the shed door."""
    t = cm("rescue_beater_veld_a", 45, .4)
    for s in (-1, 1):                                         # the rack
        t.add(m.box(*sorted((s * 48, s * 53)), 0, 118, -13, -8, "wood_dark", bevel=.6), m.box(*sorted((s * 48, s * 53)), 0, 5, -19, 19, "wood_dark", bevel=.6), _beam((s * 50.5, 4, 15), (s * 50.5, 74, -8.4), 4, 3, "wood_dark"))
    t.add(m.box(-54, 54, 100, 106, -9, -5, "wood", bevel=.6), m.box(-50, 50, 3, 6, -6, 12, "wood", bevel=.5), m.box(-50, 50, 5, 9, 10, 12.6, "wood", bevel=.5))
    for x in (-45, -24, 0, 24, 45):                      # pegs that hold the poles apart
        t.add(m.tube((x - 1, 103, -6), (x - 1, 104, 4), 1.1, "wood_dark", segments=6))
    # a red board with a flame on it, no words
    flame = [(0, 15), (-5, 9), (-7.4, 2), (-6.4, -5), (-2.4, -9), (2.4, -9), (6.4, -5), (7.2, 1), (4.4, 6), (3.4, 2.6), (1.6, 8)]
    heart = [(0, 3), (-3.2, -2), (-2.6, -6), (0, -8), (2.6, -6), (3.2, -2.6)]
    t.add(m.prism(m.rect(-17, -13, 17, 20), 0, 2.2, "red", bevel=0, paint_hi=dict(regions=[("sign_white", [m.rect(-15.4, -11.4, 15.4, 18.4)]), ("red", [m.rect(-14.2, -10.2, 14.2, 17.2)]), ("lamp_amber", [flame]), ("sign_white", [heart])])))
    board = [f for f in t.nodes[t.name] if f.part == t.nodes[t.name][-1].part]
    m.move(board, 0, 52, -4)
    t.add(m.box(-50, 50, 54, 58, -9.6, -3.6, "wood", bevel=.5))
    rnd = random.Random(4)
    for i, x in enumerate((-36, -12, 12, 36)):              # each its own length, so you see four and not one wide brush
        lean = -5.6
        g = m.tube((0, 0, 0), (0, 146, 0), 1.6, "wood", segments=8) + m.box(-3, 3, 134, 144, -2.6, 2.6, "steel", bevel=.6)
        w, up = 9.5, (0, -17, 3, -11)[i]
        g += m.box(-w, w, 141, 146, -1.6, 1.6, "steel", bevel=.5)
        for q in (-7, 7):
            g += m.tube((q, 143.5, -2.4), (q, 143.5, 2.4), .9, "charcoal", segments=6)
        for k in range(4):                                    # the flap is cut into strips; each falls its own way
            a = -w + 19 * k / 4
            bend = rnd.uniform(1.5, 5)
            line = [(0, 142.6), (.4, 152), (bend * .3, 162), (bend * .8, 172), (bend * 1.5 + .4, 181 + rnd.uniform(-1.5, 1))]
            g += ribbon([(a + 2.4, y, z) for z, y in line], 4.3, 1.1, "rubber", (1, 0, 0), steps=2)
        for f in g:                                           # a shorter pole: all that is at its top comes down
            f.pts = [(p[0], p[1] + up if p[1] > 100 else p[1], p[2]) for p in f.pts]
        m.rotate(g, "x", lean)
        m.rotate(g, "z", (1.5, -1, .6, -1.4)[i])
        t.add(m.move(g, x, 5.7, 8))
    return metres(t)


# ---------------------------------------------------------------- school
def _stool():
    g = m.lathe([(0, 56), (14.6, 56), (15.4, 57), (15.4, 59), (14.6, 60), (0, 60)], 20, "wood", exact=True) + _ring(0, 24, 0, 13.6, .9, "steel", "y", 14, 4)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        g += m.tube((9.4 * math.sin(a), 56.6, 9.4 * math.cos(a)), (16.4 * math.sin(a), 1, 16.4 * math.cos(a)), 1.2, "steel", segments=6) + m.lathe([(0, 0), (1.8, 0), (1.6, 2.4), (0, 2.4)], 8, "rubber", at=(16.4 * math.sin(a), 0, 16.4 * math.cos(a)), exact=True)
    return g


def _flask(x, z, y, r, h, sw):
    """A cone-shaped flask, the coloured liquid standing half up."""
    return m.lathe([(0, 0), (r, 0), (r, .8), (r * .62, h * .42), (r * .3, h * .74), (r * .3, h * .94), (r * .4, h), (r * .26, h), (r * .2, h * .8), (0, h * .8)], 10, "glass", at=(x, y, z), exact=True, colours=[sw, sw, sw, "sign_white", "sign_white", "sign_white", "sign_white", "sign_white", "sign_white"])


def lab_bench():
    """A bench for science: a dark top, a sink with a tall tap, gas taps, a burner under a beaker, and a stool."""
    t = cm("school_lab_bench_a", 45, .35)
    Y = 90
    t.add(m.box(-86, 24, 8, 86.4, -32, 26, "wood"), m.box(-84, 22, 0, 9, -28, 22, "charcoal"), m.box(83, 87, 0, 86.4, -32, 28, "wood"), m.box(23, 84, 60, 86.4, -32, -28, "wood"), m.box(23, 84, 78, 86.4, 24, 27, "wood"))
    hole = soft_rect(-74, -20, -34, 16, 4, 4)
    t.add(plate_with_hole([(-90, -36), (90, -36), (90, 36), (-90, 36)], [hole], 86, Y, "charcoal"))
    # room for the bowl: the cupboard is lower there
    t.add(tub(-74.6, -33.4, -20.6, 16.6, Y - .8, 3.2, "sign_white", wall=.9, r=4.4, narrow=.5), m.lathe([(0, 0), (3, 0), (3, .8), (0, .8)], 12, "black", at=(-54, Y - 3.4, -2), exact=True))
    for i in range(3):
        a = -85 + 36.4 * i
        t.add(m.box(a, a + 34.6, 11, 84, 25.6, 28.4, "cream", bevel=.6), bow_handle(a + (22 if i % 2 == 0 else 4), a + (30 if i % 2 == 0 else 12), 78, 28.2, out=2.2))
    # the tap of a laboratory: a tall bend with two side nozzles
    t.add(m.lathe([(0, 0), (3.2, 0), (2.6, 2.4), (1.6, 3.4), (0, 3.4)], 12, "steel", at=(-54, Y - .2, -27), exact=True), m.path_tube(soft([(-54, Y, -27), (-54, Y + 22, -27), (-54, Y + 29, -24), (-54, Y + 31, -17), (-54, Y + 28, -11), (-54, Y + 22, -10)], 3), 1.2, "steel", sides=8, up=(1, 0, 0)), m.lathe([(0, 0), (.8, 0), (1.5, 5), (0, 5)], 8, "steel", at=(-54, Y + 18, -10), exact=True))
    for s in (-1, 1):
        t.add(m.tube((-54, Y + 11, -27), (-54 + s * 6, Y + 11, -27), 1, "steel", segments=6), m.box(-54 + s * 6 - .9, -54 + s * 6 + .9, Y + 8, Y + 14, -28.4, -25.6, "blue", bevel=.4))
    # gas taps in yellow
    t.add(m.lathe([(0, 0), (3, 0), (2.4, 1.6), (1.4, 2.4), (1.4, 8), (0, 8)], 12, "yellow", at=(10, Y - .2, -26), exact=True))
    for s in (-1, 1):
        t.add(m.tube((10, Y + 6.4, -26), (10 + s * 7, Y + 6.4, -24), 1, "yellow", segments=7, r1=.7), m.box(10 + s * 3.6 - 1.8, 10 + s * 3.6 + 1.8, Y + 7, Y + 8.6, -25.8, -24.2, "charcoal", bevel=.3))
    # a burner with its blue flame under a beaker on a tripod
    bx, bz = 26, 2
    t.add(m.lathe([(0, 0), (4.6, 0), (4.2, 1.4), (1.6, 2.2), (.95, 3), (.95, 9), (1.2, 9), (1.2, 10), (0, 10)], 12, "steel", at=(bx, Y - .2, bz), exact=True), m.lathe([(0, 0), (.9, 0), (1.4, 1.8), (.7, 4.4), (0, 6)], 8, "sky", at=(bx, Y + 9.6, bz), exact=True), cord([(bx - 1, Y + 1.4, bz - 1), (bx - 6, Y + .9, bz - 6), (bx - 4, Y + .9, bz - 16), (bx - 8, Y + 4, bz - 24), (bx - 9.4, Y + 6.4, bz - 26)], .7, "orange", 2, 4))
    t.add(_ring(bx, Y + 16.4, bz, 6.2, .5, "charcoal", "y", 12, 4), slab(m.rect(bx - 7, bz - 7, bx + 7, bz + 7), Y + 16.6, Y + 17.4, "galv"), disc(bx, Y + 17, bz, 4, .9, "sign_white", n=12))
    for i in range(3):
        a = math.tau * i / 3 + .4
        t.add(m.tube((bx + 6.2 * math.sin(a), Y + 16.4, bz + 6.2 * math.cos(a)), (bx + 8.4 * math.sin(a), Y - .4, bz + 8.4 * math.cos(a)), .5, "charcoal", segments=5))
    t.add(m.lathe([(0, 0), (4.6, 0), (4.8, .6), (4.8, 6), (4.8, 10), (5.2, 11), (4.4, 11), (4.2, 6.4), (0, 6.4)], 14, "glass", at=(bx, Y + 17.7, bz), exact=True, colours=["sky", "sky", "sky", "sign_white", "sign_white", "sign_white", "sign_white", "sky"]))
    t.add(_flask(47, -8, Y - .1, 7, 17, "pink"), _flask(60, 4, Y - .1, 5.6, 13.6, "lime"), _flask(73, -10, Y - .1, 7.6, 19, "orange"))
    # test tubes in a rack
    t.add(m.box(44, 74, Y - .2, Y + 1.4, -29, -21, "wood"), m.box(44, 74, Y + 8, Y + 9.4, -29, -21, "wood"), *[m.box(x, x + 1.6, Y, Y + 9.6, -29, -21, "wood") for x in (43.4, 73)])
    for i, sw in enumerate(("blue", "red", "yellow", "lamp_green", "purple")):
        t.add(m.lathe([(0, 0), (1, .2), (1.4, 1.2), (1.4, 6), (1.4, 14), (1.8, 14.4), (1.2, 14.4), (0, 12)], 8, "sign_white", at=(48.6 + 5.2 * i, Y + 1.2, -25), exact=True, colours=[sw, sw, sw] + ["sign_white"] * 4))
    t.add(m.move(_stool(), 54, 0, 22))
    # behind: a panel, the pipes of the sink and a yellow gas pipe
    t.add(m.box(-80, 18, 14, 82, -34.2, -31.6, "wood_dark"), m.tube((-60, 30, -34), (-60, 30, -36.4), 2.6, "sign_white", segments=10), m.tube((-48, 0, -35.6), (-48, 40, -35.6), 1, "ochre", segments=6), m.tube((-48, 39, -35.6), (-48, 39, -33), 1, "ochre", segments=6), m.tube((10, 0, -35.6), (10, 70, -35.6), 1, "yellow", segments=6), m.tube((10, 69, -35.6), (10, 69, -33), 1, "yellow", segments=6))
    return metres(t)


def _big_pot(x, z, y, r, h, fill, lid=False):
    g = m.lathe([(0, 0), (r * .94, 0), (r, 1.4), (r, h * .84), (r, h - 1), (r + 1, h - .6), (r + 1, h + .4), (r - .9, h + .4), (r - .9, h - 5), (0, h - 5)], 18, "galv", at=(x, y, z), exact=True, colours=["galv"] * 7 + ["steel", fill])
    for s in (-1, 1):
        g += m.path_tube([(x + s * (r - .4), y + h * .74, z - 5), (x + s * (r + 4.4), y + h * .78, z - 5), (x + s * (r + 4.4), y + h * .78, z + 5), (x + s * (r - .4), y + h * .74, z + 5)], 1.1, "steel", sides=4)
    if lid:
        g += m.lathe([(0, 0), (r + 1.2, 0), (r + 1.2, 1.2), (r * .6, 3.4), (0, 4)], 24, "galv", at=(x, y + h, z), exact=True) + m.path_tube([(x - 4, y + h + 3, z), (x - 4, y + h + 7, z), (x + 4, y + h + 7, z), (x + 4, y + h + 3, z)], .9, "charcoal", sides=6, up=(0, 0, 1))
    return g


def school_meals():
    """The table at break: pap in one big pot, beans in the other, bowls in stacks and a crate of oranges."""
    t = cm("school_table_feeding_a", 50, .4)
    X, Z, Y = 96, 38, 76
    for x in (-74, 74):                                       # trestles
        for s in (-1, 1):
            t.add(_beam((x, 72, s * 5), (x, 0, s * 33), 5, 4, "wood_dark"))
        t.add(m.box(x - 2, x + 2, 26, 30, -24, 24, "wood_dark"), m.box(x - 3, x + 3, 67, 72.4, -30, 30, "wood_dark"))
    t.add(m.box(-74, 74, 27, 30, -2, 2, "wood_dark"), m.box(-94, 94, 71.6, 75, -36, 36, "wood"))
    # the oilcloth: blue and white checks in the cloth itself, hanging a hand down on every side
    nx, nz = 11, 4
    xs, zs = [-X + 2 * X * i / nx for i in range(nx + 1)], [-Z + 2 * Z * i / nz for i in range(nz + 1)]
    look = lambda side, x, y, z: ("sky" if (int((x + X) / (2 * X / nx)) + int((z + Z) / (2 * Z / nz)) + (side in ("front", "back", "left", "right"))) % 2 else "sign_white")
    t.add(cells(xs, [66, Y], zs, look))
    pap = m.lathe([(0, 0), (19, 0), (17, 3.4), (11, 6.8), (4, 8), (0, 8.2)], 16, "white", at=(-60, Y + 24, -4), exact=True) + m.blob((-65, Y + 30, -8), (7, 3.4, 6), "white", subdiv=1, jitter=.05, seed=4, smooth=True)
    t.add(_big_pot(-60, -4, Y - .2, 21, 30, "white"), pap)
    t.add(_big_pot(-4, -6, Y - .2, 19, 27, "sausage"))
    for i in range(16):
        r, a = 14.6 * math.sqrt((i + .5) / 16), 2.4 * i
        t.add(m.blob((-4 + r * math.cos(a), Y + 21.8, -6 + r * math.sin(a)), (3, 1.7, 2.2), ("wood", "sausage", "wood_dark")[i % 3], subdiv=0, jitter=.08, seed=i))
    # ladles stand in the pots, the lid leans against one
    for x, z, y0, dx in ((-52, 4, Y + 27, 10), (3, 1, Y + 21, 12)):
        t.add(m.tube((x, y0, z), (x + dx, y0 + 27, z + 3), .8, "steel", segments=6), m.path_tube([(x + dx, y0 + 26.6, z + 3), (x + dx + 1.2, y0 + 30, z + 3.4), (x + dx + 3.4, y0 + 29.6, z + 3.4)], .7, "steel", sides=5), m.lathe([(0, -2), (3.4, -1), (4.6, 2), (4, 2), (3, -.2), (0, -1)], 10, "steel", at=(x, y0, z), exact=True))
    for x, z, k, sw in ((32, -20, 5, "orange"), (32, 3, 7, "teal"), (52, -20, 5, "yellow"), (52, 3, 4, "red")):       # bowls, one in the other
        prof = [(0, 0), (4.4, 0)]
        for i in range(k):
            prof += [(9.0, 6.4 + 2.2 * i), (8.2, 6.6 + 2.2 * i)]
        top = 6.5 + 2.2 * (k - 1)
        prof += [(7.4, top - 3), (4.4, top - 5.4), (0, top - 5.4)]
        t.add(m.lathe(prof, 10, sw, at=(x, Y - .2, z), exact=True))
    t.add(m.lathe([(0, 0), (6, 0), (6.8, 12), (6.1, 12), (5.6, 4), (0, 4)], 12, "blue", at=(20, Y - .2, 25), exact=True))
    for i in range(7):                                        # spoons
        a = math.tau * i / 7
        q = (20 + 4.4 * math.cos(a), Y + 19, 25 + 4.4 * math.sin(a))
        t.add(m.tube((20 + 1.6 * math.cos(a), Y + 4, 25 + 1.6 * math.sin(a)), q, .4, "steel", segments=4), m.lathe([(0, -2.4), (1.4, -.6), (1.4, 1), (0, 2.6)], 6, "steel", at=(q[0], q[1] + 2, q[2]), exact=True))
    crate = []
    for y in (0, 5.6, 11.2):
        crate += m.frame(64.6, 93.4, -14.4, 18.4, y, y + 3.8, 1.2, "bread")
    crate = m.rotate(crate, "x", -90)
    for f in crate:
        f.pts = [(p[0], p[1] + Y - .1, p[2] + 2) for p in f.pts]
    t.add(crate, m.box(64, 94, Y - .2, Y + 1.2, -17, 17, "bread"), m.box(66, 92, Y + 1, Y + 8.4, -14, 14, "orange"), *[m.box(x - 1.4, x + 1.4, Y - .2, Y + 16, z - 1.4, z + 1.4, "wood") for x in (65.6, 92.4) for z in (-15, 15)])
    for i in range(9):
        x, z = 71 + 8 * (i % 3), -10.4 + 10 * (i // 3)
        t.add(m.lathe([(0, -4.2), (3.1, -3), (4.4, 0), (3.1, 3), (0, 4.1)], 8, "orange" if i % 5 else "lamp_amber", at=(x, Y + 11.4 + (i * 7 % 3), z), exact=True))
    return metres(t)


THINGS = {
    "care_monitor_vitals_a": vitals, "care_scale_baby_a": baby_scale, "care_stretcher_a": stretcher, "office_counter_window_a": service_counter,
    "office_cabinet_files_a": filing_cabinet, "office_printer_a": printer, "office_cooler_water_a": water_cooler, "office_table_meeting_a": meeting_table,
    "rescue_hose_reel_a": hose_reel, "rescue_extinguisher_a": extinguisher, "rescue_beater_veld_a": fire_beaters, "school_lab_bench_a": lab_bench,
    "school_table_feeding_a": school_meals,
}
