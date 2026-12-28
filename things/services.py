"""Farm, shop, clinic, school and yard. Measurements in centimetres."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.housing import egg, loft
from things.indoors import cushion
from things.sport import ribbon, sheet

SIDES = (-1, 1)


def milk():
    t = cm("farm_milk_cans_a")
    for x in (-42, 42):
        for z in (-17, 17):
            t.add(m.box(x-4, x+4, 0, 29, z-4, z+4, "wood_dark", .7))
        t.add(m.box(x-5, x+5, 24, 32, -24, 24, "wood"))
    for z in (-17, 17):
        t.add(m.box(-44, 44, 10, 17, z-2, z+2, "wood"))
    for i in range(5):
        t.add(m.box(-52, 52, 31.7, 35, 10*i-24.6, 10*i-15.4, "wood", .45, tone=.07*(i % 3)))
    # Two sizes of churn. Rolled foot, shoulder seam, neck and overlapping lid.
    for x, scale, turn in ((-24, 1, -12), (24, .88, 21)):
        profile = [(0, 0), (18, 0), (18, 3), (17.3, 4), (17.3, 40), (17.7, 41),
                   (17.7, 42), (11, 50), (11, 54), (12.3, 54.5), (12.3, 56), (10, 57), (0, 57.6)]
        g = m.lathe(profile, 20, "galv", exact=True, colours=["steel", "galv_dark", "steel", "galv",
                    "white", "steel", "galv", "steel", "charcoal", "galv_dark", "galv", "steel"])
        for s in SIDES:
            g += m.box(*sorted((16*s, 18.5*s)), 33, 40, -4, 4, "galv_dark", .7)
            g += m.path_tube([(17*s, 36, -2.8), (21*s, 36, -2.8), (22*s, 45, -2.8),
                              (22*s, 45, 2.8), (21*s, 36, 2.8), (17*s, 36, 2.8)], .94, "steel", 4)
        g += m.path_tube([(-5, 57, 0), (-4, 61, 0), (4, 61, 0), (5, 57, 0)], 1, "galv_dark", 6)
        for f in g:
            f.pts = [m.mul(p, scale) for p in f.pts]
        t.add(m.move(m.rotate(g, "y", turn), x, 34.8, 0))
    return metres(t)


def saddle():
    t = cm("farm_saddle_a")
    for x in (-37, 37):
        for s in SIDES:
            t.add(m.rotate(m.box(x-3, x+3, -2, 89, -4, 4, "wood", .6), "x", s*16, (0, 87, 0)))
        t.add(m.box(x-2, x+2, 26, 32, -20, 20, "wood_dark"))
    t.add(m.box(-46, 46, 84, 93, -5, 5, "wood_dark", .8))
    # Cross sections from high cantle through the waist to the pommel.
    rows = []
    for x, w, y in [(-26, 10, 106), (-25, 14, 109), (-22, 16, 109.7), (-18, 18, 105),
                    (-14, 18, 101), (-10, 17, 99),
                    (0, 13, 97), (8, 9, 98), (16, 8, 102), (19, 10, 104), (22, 11, 104), (24, 12, 101)]:
        rows.append([(x, y+h, w*z) for z, h in [(-1, -4), (-.96, -1), (-.65, 0), (0, .3), (.65, 0),
                    (.96, -1), (1, -4), (.92, -6), (.54, -7), (-.54, -7), (-.92, -6)]])
    t.add(loft(rows, "wood_dark", lambda i, k, h: "wood" if k in (0, 5) else None))
    for s in SIDES:
        flap = [(-19, 90), (-8, 91), (18, 93), (29, 84), (27, 74), (16, 59), (11, 56),
                (5, 55), (-1, 56), (-5, 59), (-8, 65), (-10, 71)]
        g = m.prism(flap, 4, 7, "wood", bevel=.8)
        g += m.prism([(-23, 98), (-10, 94), (6, 92), (18, 99), (22, 91), (11, 83), (-12, 84), (-22, 90)],
                     6, 10, "wood_dark", bevel=1)
        g += m.prism([(14, 87), (21, 91), (26, 83), (22, 75), (15, 68), (12, 71)],
                     6, 10, "wood_dark", bevel=1.4, tone=.12)
        g += ribbon([(8, 90, 9), (7, 80, 11), (4, 57, 12), (3, 49, 12)], 3.4, .8, "bark", (1, 0, 0))
        g += m.tube((8, 90, 9), (8, 90, 11.3), 1.5, "ochre")
        g += m.path_tube([(-3, 37, 12), (-2, 45, 12), (1, 49, 12), (5, 49, 12),
                          (8, 45, 12), (9, 37, 12)], .85, "steel", 6, up=(0, 0, 1))
        g += m.box(-4, 10, 36, 38, 9, 15, "galv_dark", .55)
        # The leather drapes over the rail, then the iron hangs vertically.
        for f in g:
            f.pts = [(x, y, z+max(0, min(32, 94-y))*.2) for x, y, z in f.pts]
        t.add(g if s == 1 else m.mirror_x(m.rotate(g, "y", 180)))
    return metres(t)


def pump():
    t = cm("farm_pump_hand_a")
    t.add(m.box(-55, 61, 0, 11, -48, 48, "concrete", 1.6),
          m.box(53, 105, 0, 9, -12, 12, "concrete_dark"))
    for s in SIDES:
        t.add(m.box(38, 105, 7, 15, s*10-2, s*10+2, "concrete"),
              m.rotate(m.box(15, 42, 8, 15.7, 14*s-2, 14*s+2, "concrete"), "y", s*20, (29, 0, 14*s)))
    t.add(m.lathe([(0, 10), (18, 10), (18, 15), (12, 16), (9, 27), (9, 76), (12, 78), (12, 82),
                   (10, 83), (10, 109), (11, 110), (11, 114), (0, 114)], 18, "navy", exact=True,
                  colours=["navy", "navy", "blue", "navy", "blue", "navy", "navy", "steel", "blue", "navy", "navy"]))
    for x in (-10, 10):
        for z in (-10, 10):
            t.add(m.tube((x, 14, z), (x, 18, z), 1.65, "steel", 6, exact=True))
    t.add(m.path_tube([(6, 93, 0), (29, 93, 0), (35, 89, 0), (35, 81, 0)], 4.5, "blue", 10, up=(0, 0, 1)),
          m.lathe([(0, 81.5), (5, 81.5), (5, 76), (3.7, 76), (3.7, 80), (0, 80)], 14, "navy",
                  at=(35, 0, 0), colours=["navy", "navy", "steel", "charcoal"], exact=True))
    for s in SIDES:
        t.add(m.prism([(1, 111), (10, 111), (21, 125), (20, 132), (14, 134), (10, 131)],
                      5*s-1.5, 5*s+1.5, "navy"))
    t.add(m.tube((0, 112, 0), (0, 128, 0), 2.3, "steel"),
          m.prism([(21, 126), (21, 131), (0, 129), (-45, 106), (-73, 101), (-73, 97), (-44, 100), (1, 123)],
                  -3.7, 3.7, "blue", bevel=1),
          m.tube((16, 129, -9), (16, 129, 9), 3.2, "steel", 10),
          m.tube((0, 126, -5), (0, 126, 5), 2, "galv_dark"),
          m.tube((-69, 99.7, 0), (-95, 95, 0), 4.4, "wood_dark", 8))
    return metres(t)


def board():
    t = cm("shop_board_pavement_a")
    for s in SIDES:
        g = m.frame(-29.7, 29.7, 17, 101.2, -.8, 2.8, 4, "wood")
        g += m.frame(-28, 28, 19, 99.2, -.2, 2.1, 2.2, "sand")
        g += m.box(-29, 29, 18, 100, 0, 1.4, "charcoal")
        for x in (-31.7, 31.7):
            g += m.box(x-2, x+2, 0, 13, -.8, 2.8, "wood")
            g += m.box(x-2.4, x+2.4, -.2, 4, -1.3, 3.3, "rubber", .4)
        t.add(m.rotate(m.move(m.rotate(g, "x", -15, (0, 105, 0)), 0, 0, 3.15), "y", 90-90*s))
    for x in (-23, 23):
        t.add(m.tube((x-6, 105, 0), (x+6, 105, 0), 3.5, "galv_dark", 9))
    for s in SIDES:
        for z in (-17, 17):
            t.add(m.tube((32*s, 49, z), (35*s, 49, z), 1.3, "steel"))
        for i in range(15):
            z = (i-7)*2.20
            y = 45+4*(z/17)**2
            link = m.frame(-1, 1, -.53, .53, -.26, .26, .56, "galv_dark")
            link = m.rotate(link, "y", 90)
            t.add(m.move(m.rotate(m.rotate(link, "z", 80*(i%2)), "x", -1.5*z), 34.5*s, y, z))
    return metres(t)


def coffee():
    t = cm("shop_cart_coffee_a")
    t.add(m.box(-61, 61, 25, 87, -32, 32, "maroon", 3), m.box(-69, 69, 85, 91, -39, 39, "wood_dark", 2),
          m.box(-62, 62, 24, 30, -33, 33, "wood"))
    for s in SIDES:
        z = s*37
        for i in range(12):
            x = i*9-54
            t.add(m.box(x, x+8.5, 33, 81, 31*s-2, 31*s+2, "brick_dark", tone=.08*(i%2)))
        # Spoked wheels at one end, two small swivels under the other.
        t.add(m.lathe([(23, -2), (26, -2), (26, 2), (23, 2)], 20, "rubber", (-37, 26, z), "z", exact=True),
              m.tube((-37, 26, 29*s), (-37, 26, 42*s), 4.8, "steel", 8),
              m.tube((48, 8, 24*s-3), (48, 8, 24*s+3), 8, "charcoal", 10),
              m.box(44, 52, 9, 27, 24*s-2, 24*s+2, "steel"))
        for i in range(5):
            t.add(m.move(m.rotate(m.box(-24, 24, -.9, .9, -1, 1, "galv"), "z", 36*i), -37, 26, z))
        for x in (-59, 59):
            t.add(m.box(x-1.8, x+1.8, 89, 190, 32*s-1.8, 32*s+1.8, "wood"))
        t.add(m.box(-71, 71, 187, 190.5, 32*s-1, 32*s+1, "wood_dark"))
    t.add(m.path_tube([(58, 78, -23), (87, 84, -23), (87, 84, 23), (58, 78, 23)], 2, "steel", 6))
    # Sewn awning, barrel roof with the ends falling into a scalloped hem.
    grid = []
    for i in range(21):
        x = 7.5*i-75
        dip = 3*math.sin(math.pi*(i%2)/2)
        grid.append([(x, y-.36*dip, z) for z, y in [(-49, 168-dip), (-48, 181), (-32, 193),
                     (0, 208), (32, 193), (48, 181), (49, 168-dip)]])
    t.add(sheet(grid, .7, "cream", lambda i, j: "cream" if (i//2)%2 else "seat"))
    # Single-group espresso machine, drip grate, pressure dial and steam wand.
    t.add(m.box(-49, 0, 90, 96, -20, 22, "steel", 1.6), m.box(-49, 0, 94, 130, -20, 0, "bark", 2),
          m.box(-50, 1, 118, 135, -21, 20, "wood_dark", 3), m.box(-46, -3, 134, 137, -17, 16, "galv"),
          m.tube((-26, 113, 10), (-26, 120, 10), 7, "steel", 9),
          m.tube((-26, 115, 12), (-10, 115, 28), 1.9, "charcoal"),
          m.tube((-26, 126, 18), (-26, 126, 22), 5, "galv", 9),
          m.tube((-26, 126, 21), (-26, 126, 24), 3.8, "cream", 8),
          m.bar((-26, 125, 24), (-24, 128, 24), .5, "black"),
          m.path_tube([(-42, 121, 11), (-42, 109, 11), (-47, 104, 18), (-47, 100, 18)], 1, "steel", 6))
    for x in (-42, -8):
        t.add(m.tube((x, 126, 18), (x, 126, 25), 3, "charcoal"))
    for x in range(-40, -9, 5):
        t.add(m.box(x, x+2, 95, 97, 3, 18, "charcoal"))
    for x, z, y, h in [(-26, 10, 96, 8), (17, 14, 90, 18), (30, 17, 90, 14), (44, 14, 90, 20)]:
        profile = [(0, 0), (3, 0), (4.5, 8)]
        for k in range(8, h, 3):
            profile.extend([(4.9, k+.3), (4.3, k+1)])
        profile.extend([(4.9, h+.4), (4, h+.4), (3, h-6), (0, h-6)])
        t.add(m.lathe(profile, 10, "cream", (x, y, z), exact=True))
    t.add(m.lathe([(0, 90), (9, 90), (9, 105), (6, 108), (6, 117), (10, 126), (10, 128), (0, 128)],
                  12, "maroon", (31, 0, -10), exact=True, colours=["steel", "maroon", "maroon", "steel", "wood_dark", "galv"]))
    return metres(t)


def dentist():
    t = cm("care_chair_dentist_a")
    t.add(m.box(-31, 31, 0, 7, -48, 47, "galv", 3), m.box(-22, 22, 5, 20, -30, 22, "white", 4),
          m.tube((0, 17, 0), (0, 51, 0), 14, "steel", 10), m.box(-26, 26, 43, 53, -28, 27, "white", 4),
          cushion(-28, 28, 51, 62, -25, 24, "teal", n=2))
    # Local z runs up the back, down the calf rest and out to the shoe guard.
    back = m.box(-21, 21, -6, 1, -2, 69, "white", 3)
    back += cushion(-25, 25, -1, 10, 0, 68, "teal", n=2)
    back += m.box(-5, 5, -4, 0, 61, 86, "steel")
    back += cushion(-14, 14, -2, 10, 74, 94, "teal", n=2)
    t.add(m.move(m.rotate(m.rotate(back, "x", -48), "y", 180), 0, 55, -20))
    leg = m.box(-21, 21, -5, 1, -3, 68, "white", 2)
    leg += cushion(-24, 24, -1, 9, -2, 49, "teal", n=2)
    leg += m.box(-22, 22, -1, 8, 47, 72, "navy", 3)
    leg += m.box(-22, 22, 3, 17, 68, 73, "navy", 2)
    t.add(m.move(m.rotate(leg, "x", 29), 0, 53, 21))
    for s in SIDES:
        x = 30*s
        t.add(m.tube((x, 52, -17), (22*s, 52, -17), 5, "galv", 8),
              m.path_tube([(x, 52, -17), (x, 73, -19), (x, 75, 12)], 2.5, "white", 6),
              m.box(x-4, x+4, 73, 80, -22, 17, "teal", 2.7))
    # Column and hinged lamp arm.
    t.add(m.box(-46, -16, 8, 17, -24, -9, "galv"),
          m.tube((-42, 12, -17), (-42, 158, -17), 3.6, "white", 9))
    joints = [(-42, 155, -17), (-33, 174, 18), (0, 152, 3)]
    for a, b in zip(joints, joints[1:]):
        t.add(m.tube(a, b, 3, "white"))
    for x, y, z in joints:
        t.add(m.tube((x-4, y, z), (x+4, y, z), 5, "galv_dark", 8))
    lamp = m.box(-14, 14, -5, 5, -8, 8, "white", 4)
    lamp += m.box(-11, 11, -7, -4, -6, 6, "lamp_white", 1)
    for x in (-17, 17):
        lamp += m.box(x-1, x+1, -1, 2, -7, 7, "navy")
        lamp += m.box(min(.7*x, x), max(.7*x, x), 0, 2, -2, 2, "steel")
    t.add(m.tube((0, 152, 3), (0, 137, 3), 2, "steel"), m.move(m.rotate(lamp, "x", 37), 0, 139, 3))
    t.add(m.path_tube([(-42, 73, -17), (-48, 73, 6), (-48, 82, 6)], 3, "white", 6),
          m.lathe([(0, 80), (7, 80), (14, 89), (14, 91), (12, 91), (5, 83), (0, 83)], 16, "white", (-48, 0, 6), exact=True),
          m.path_tube([(-42, 87, -17), (-48, 100, -17), (-48, 100, 4), (-48, 97, 4)], 1, "steel", 6),
          m.path_tube([(16, 13, 0), (47, 13, 0), (47, 91, 0), (47, 91, 29)], 3, "galv", 6),
          m.box(30, 65, 90, 95, 16, 42, "white", 2), m.box(33, 62, 94, 97, 19, 39, "galv"))
    for z in (23, 30, 35):
        t.add(m.tube((39, 97, z), (55, 97, z), .85, "steel"), m.tube((37, 97, z), (46, 97, z), 1.3, "navy"))
    return metres(t)


def wash():
    t = cm("care_stand_handwash_a")
    for x in (-25, 25):
        t.add(m.box(x-1.8, x+1.8, 3, 11, 3, 9, "navy"))
        t.add(m.box(x-2, x+2, 0, 5, -34, 49, "navy"))
        for z, h in [(-30, 102), (1, 102), (42, 77.5)]:
            t.add(m.box(x-1.6, x+1.6, 3, h, z-1.6, z+1.6, "navy"))
    t.add(m.box(-27, 27, 98, 103, -33, 4, "navy"),
          m.box(-20, 20, 102.5, 143, -31, 1, "sky", 4),
          m.frame(-9, 9, 142, 148, -19, -13, 3, "sky"),
          m.tube((12, 141, -7), (12, 147, -7), 5, "navy", 10))
    for z in (1, 42):
        t.add(m.box(-26, 26, 74, 78, z-1.4, z+1.4, "navy"))
    for x in (-22, 22):
        t.add(m.box(x-2, x+2, 76, 81, 0, 43, "navy"))
    t.add(m.lathe([(0, 65), (12, 65), (18, 69), (22, 81), (23, 81), (23, 83), (20, 83), (16, 71),
                   (11, 68), (0, 68)], 20, "galv", (0, 0, 22), exact=True,
                  colours=["steel", "steel", "steel", "white", "navy", "navy", "galv", "galv", "galv_dark"]),
          m.box(-27, -17, 79, 82, 29, 47, "navy"), m.box(-26, -18, 81, 86, 32, 44, "pink", 2))
    # Pull-down tap with a side extension to clear the basin.
    t.add(m.tube((0, 111, 0), (0, 111, 17), 3.3, "white", 9),
          m.tube((0, 105, 15), (0, 117, 15), 2.8, "white"),
          m.tube((-3, 117, 15), (26, 117, 15), 1.5, "red"),
          m.tube((24, 117, 15), (24, 8, 15), .9, "steel"),
          m.tube((-25, 7, 6), (25, 7, 6), 1.7, "steel"),
          m.path_tube([(24, 9, 15), (24, 7, 6), (8, 7, 6), (8, 10, 49)], 1.6, "galv_dark", 4, up=(0, 1, 0)),
          m.rotate(m.box(0, 16, 8, 12, 43, 59, "red", 1), "x", -4, (8, 10, 49)))
    for z in (47, 51, 55):
        t.add(m.box(2, 14, 11, 13, z, z+1, "maroon"))
    return metres(t)


def library():
    t = cm("school_trolley_books_a")
    for x in (-44, 44):
        t.add(m.path_tube([(x, 12, -22), (x, 99, -22), (x, 99, 22), (x, 12, 22)], 1.8, "navy", 6, up=(1, 0, 0)),
              m.tube((x, 99, -13), (x, 99, 13), 2.4, "wood", 8))
        for z in (-22, 22):
            t.add(m.box(x-2, x+2, 5, 15, z-2, z+2, "steel"),
                  m.tube((x-2.5, 5, z), (x+2.5, 5, z), 5, "rubber", 8),
                  m.tube((x-3, 5, z), (x+3, 5, z), 2.5, "galv", 6))
    rng = random.Random(73)
    covers = ["maroon", "teal", "wood", "blue", "ochre", "tank_green", "brick", "navy", "purple"]
    for y in (16, 56):
        t.add(m.box(-44, 44, y-2, y+1, -6, 6, "navy"))
        for s in SIDES:
            # Lipped steel trays rise towards the reader. Books share their slope.
            g = m.box(-45, 45, -2, 0, 0, 25, "navy")
            g += m.box(-44.6, 44.6, -1, 2, 24, 26, "navy")
            g += m.box(-42, 42, -2.5, 26, 5, 6.5, "navy")
            for x in (-42, 42):
                g += m.prism([(1, -1), (24, -1), (24, 8), (6, 22), (4.8, 22)], x-.8, x+.8, "navy", axis="x")
            x = -41
            while x < 36:
                width = rng.uniform(3.3, 5.2)
                h = rng.uniform(19, 30)
                d = rng.uniform(12, 17)
                sw = rng.choice(covers)
                # Cream leaves within the cover, with a library label on the spine.
                book = m.prism(m.rect(x, 6.4, x+width, d+6.4), -.2, h, sw, axis="y",
                               paint_hi=dict(regions=[("cream", [m.rect(x+.24, 6.65, x+width-.24, d+6)])]))
                for face in book:
                    if all(p[2] < 6.41 for p in face.pts):
                        face.sw = "cream"
                g += book
                if rng.random() < .55:
                    g += m.box(x+1.06, x+width-1.06, 4, 6, d+5.1, d+7.6, "white")
                x += width+.15
            t.add(m.move(m.rotate(m.rotate(g, "x", -10), "y", 90-90*s), 0, y, 0))
    return metres(t)


def wire():
    t = cm("gear_bowl_wire_a", 65, .09)
    # Each course is a ridge. Carry the coloured runs round as the radius
    # increases, matching their position on both faces of the wirework.
    rows = []
    n = 36
    steps = 28
    for side in (1, -1):
        for i in (range(steps+1) if side == 1 else reversed(range(steps+1))):
            a = 1.39*i/steps
            r = 2.3+12.7*math.sin(a)
            y = 11.8*(1-math.cos(a))
            row = []
            for k in range(n):
                angle = math.tau*k/n + .097*i
                relief = .24 + .13*(i%2) + .043*(-1)**(k+i//2)
                if i == 0:
                    relief = .27
                radius = r + side*relief*math.sin(a)
                row.append((radius*math.sin(angle), y-side*relief*math.cos(a), radius*math.cos(angle)))
            rows.append(row)
    colours = ["navy", "teal", "teal", "sky", "cream", "yellow", "orange", "maroon", "maroon",
               "navy", "purple", "pink", "orange", "yellow", "cream", "navy", "blue", "sky"]

    def strand(i, k, half):
        j = min(i, 2*steps-i)
        if j >= steps-2:
            return "navy" if j > steps-2 else "cream"
        return colours[k%18]

    weave = loft(rows, "navy", strand)
    for i, f in enumerate(weave):
        f.tone = (.07 if i%n%2 else -.05) + (.04 if (i//n)%2 else -.04)
    t.add(weave)
    return metres(t)


def fire():
    t = cm("yard_fire_pit_a", 40, .45)
    rng = random.Random(67)
    for i in range(13):
        a = i*math.tau/13
        stone = m.blob((0, 0, 0), (14, rng.uniform(8, 13), 11), rng.choice(["bark", "ash", "concrete_dark"]),
                       1, .18, i, low_sw="charcoal")
        for f in stone:
            f.pts = [(x, max(0, y+7), z+48) for x, y, z in f.pts]
        t.add(m.rotate(stone, "y", math.degrees(a)))
    t.add(m.lathe([(0, 0), (41, 0), (38, 3), (26, 5), (19, 5), (0, 6)], 16, "ash", exact=True,
                  colours=["ash", "ash", "ash", "charcoal", "ember"]))
    for a in (0, 61, 123):
        t.add(m.rotate(m.tube((-27, 6, 6), (20, 19, 1), 5.4, "charcoal", 6, r1=4), "y", a))
    for x, z, h, lean in [(0, 0, 53, 8), (-10, 5, 37, -6), (11, 6, 29, 5), (1, 12, 27, -4), (0, -10, 40, 7)]:
        rows = [egg(w, w*.8, y, z, n=7, x=x+dx) for w, y, dx in
                [(5, 4, 0), (9, 14, 0), (6, h*.64, lean*.4), (3, h*.8, -lean*.22), (.6, h, lean)]]
        t.add(loft(rows, "ember", lambda i, k, b: "yellow" if i==1 and k%3 else None))
    # Split bark, sapwood and heartwood all belong to the same solid stump.
    for a, h in [(8, 39), (96, 44), (192, 41), (277, 38)]:
        rings = []
        base = [rng.uniform(-2, 3) for _ in range(16)]
        lean = rng.uniform(-4, 4)
        width = rng.uniform(.92, 1.16)
        for r, y in [(20, 0), (19, 6), (17, h-5), (17, h), (15, h), (11, h), (10, h), (5, h)]:
            rings.append([((r+math.sin(5*k)*.85+base[k]*(1-y/h))*width*math.sin(k*math.tau/16)+lean*y/h, y,
                           (r+math.sin(5*k)*.85+base[k]*(1-y/h))*width*math.cos(k*math.tau/16)) for k in range(16)])

        def bark(i, k, b):
            if i < 3:
                return "wood_dark" if k%5 in (1, 3) else "bark"
            return ["wood_dark", "sand", "wood", "bread"][i-3]

        stump = loft(rings, "wood", bark, high="wood", smooth=False)
        t.add(m.rotate(m.move(stump, 0, 0, 109), "y", a))
    return metres(t)


THINGS = {
    "farm_milk_cans_a": milk,
    "farm_saddle_a": saddle,
    "farm_pump_hand_a": pump,
    "shop_board_pavement_a": board,
    "shop_cart_coffee_a": coffee,
    "care_chair_dentist_a": dentist,
    "care_stand_handwash_a": wash,
    "school_trolley_books_a": library,
    "gear_bowl_wire_a": wire,
    "yard_fire_pit_a": fire,
}
