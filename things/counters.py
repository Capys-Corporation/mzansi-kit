"""Shop fittings and counter appliances. Dimensions here are centimetres."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.food import loft
from things.market import glass, loaf, stool


def rod(a, b, r, sw="steel", n=6):
    return m.tube(a, b, r, sw, segments=n, exact=True)


def turn(profile, sw, at, n=12, axis="y", colours=None):
    return m.lathe(profile, n, sw, at, axis, exact=True, colours=colours)


def feet(t, x, z, h=4, r=2):
    for a in (-x, x):
        for b in (-z, z):
            t.add(rod((a, 0, b), (a, h + .5, b), r, "rubber", 8))


def bakery():
    t = cm("shop_display_bakery_a")
    t.add(m.box(-55, 55, 0, 9, -28, 28, "wood_dark"),
          m.box(-60, 60, 8, 46, -32, 32, "wood", 2),
          m.box(-61, 61, 44, 49, -33, 33, "wood_dark", 1),
          m.box(-60, 60, 121, 126, -32, 21, "wood_dark", 1))
    for x in range(-52, 53, 13):
        t.add(m.box(x-5.8, x+5.8, 11, 42, 31, 34, "bread", .7))
    for s in (-1, 1):
        x = 57*s
        t.add(m.box(x-2, x+2, 47, 123, -31, -26, "wood_dark"),
              m.prism([(26, 47), (31, 47), (20, 123), (15, 123)], x-2, x+2, "wood_dark", "x"),
              glass(m.prism([(-28, 48), (28, 48), (17, 122), (-28, 122)], x-.4, x+.4, "glass", "x")))
    t.add(glass(m.prism([(28, 48), (29, 48), (18, 122), (17, 122)], -57, 57, "glass", "x")),
          m.box(-54, 54, 119, 122, 8, 13, "lamp_white"))
    for i, y in enumerate((51, 76, 100)):
        z = 25 - 4*i
        t.add(m.box(-56, 56, y-2.5, y, -28, z, "cream", .5),
              m.box(-57, 57, y-3, y+.6, z-.6, z+2, "wood_dark"))
    for i in range(6):
        t.add(loaf(-43+17*i, 50.7, 0, 15, 16, 34, "bread" if i < 3 else "ochre",
                   "ochre" if i < 3 else "wood", 4-i))
    for j in range(2):
        for i in range(7):
            x = -45+15*i
            t.add(m.blob((x, 80, 9-22*j), (6.8, 4.8, 10), "sand", top_sw="bread", smooth=True))
            icing = ("pink", "cream", "wood_dark")[(i+j) % 3]
            t.add(turn([(0, 0), (5, 0), (6.7, 3), (6, 5), (4, 6.3), (0, 6.7)], "bread",
                       (x, 99.7, 8-18*j), 9, colours=["bread", "bread", "bread", icing, icing]))
    return metres(t)


def nails():
    t = cm("shop_table_nails_a")
    t.add(m.box(-55, 55, 71, 75, -23, 23, "white", 1.6),
          m.box(-52, -23, 4, 72, -20, 20, "jac_light", 1),
          m.box(-50, -25, 0, 5, -18, 18, "charcoal"))
    for y in (17, 38, 59):
        t.add(m.box(-51, -24, y-9, y+9, 19, 22, "white", .7),
              m.box(-42, -33, y, y+2, 21, 24, "steel", .6))
    for z in (-17, 17):
        t.add(rod((46, 72, z), (49, 0, z), 2, "steel", 10))
    for s in (-1, 1):
        t.add(stool(6*s, 48*s, 46, 18, "purple", "steel"))
    # D-shaped upholstered wrist rest
    t.add(m.prism([(-8, 74.6), (-8, 78), (-6, 81), (-3, 83), (3, 83),
                   (6, 81), (8, 78), (8, 74.6)], -13, 23, "pink", "x", 1.3))
    for i in range(3):
        z = -13+8*i
        y = 87-5*i
        t.add(m.box(-51, -25, 74.6, y, z-4.1, z+4, "purple"))
        for j, sw in enumerate(("maroon", "red", "pink", "peach", "jac", "teal")):
            t.add(turn([(0, 0), (1.7, 0), (1.7, 3.2), (.95, 3.8), (.85, 7.6), (0, 7.6)],
                       sw, (-48.5+4.2*j, y-.25, z), 7, colours=[sw, sw, sw, "black", "black"]))
    base, elbow, head = (44, 79, -13), (49, 118, -10), (13, 110, 1)
    t.add(rod((44, 74.6, -13), (44, 79, -13), 8, "purple", 16),
          rod(base, elbow, 1.5, "charcoal"), rod(elbow, head, 1.5, "charcoal"))
    for x, y, z in (base, elbow, head):
        t.add(rod((x, y, z-2), (x, y, z+2), 3, "jac", 10))
    shade = turn([(0, 0), (9, 0), (9, 2), (4, 8), (2, 10), (0, 10)], "purple",
                 (0, -10, 0), 16, colours=["lamp_white", "jac_light", "purple", "purple", "purple"])
    t.add(m.move(m.rotate(shade, "z", -22), *head))
    return metres(t)


def magazines():
    t = cm("shop_rack_magazines_a")
    colours = ("teal", "orange", "purple", "red", "navy", "lime")
    for x in (-37, 37):
        t.add(m.box(x-2, x+2, 0, 5, -32, 32, "charcoal", 1),
              rod((x, 3, 24), (x, 139, -13), 2, "navy"),
              rod((x, 3, -27), (x, 105, -4), 1.6, "navy"))
    for i in range(4):
        y, z = 12+32*i, 22-8.7*i
        rack = m.box(-38, 38, 0, 32.7, -3.2, 0, "navy")
        rack += m.box(-38, 38, -.8, 1, -1, 7, "steel")
        rack += rod((-38, 9, 6), (38, 9, 6), 1, "steel")
        for x in (-36, -12, 12, 36):
            rack += m.box(x-.7, x+.7, 0, 13, -.45, 6.5, "steel")
        for j, x in enumerate((-24, 0, 24)):
            sw = colours[(i*2+j) % 6]
            accent = colours[(i*2+j+3) % 6]
            # Printed shapes share the paper surface.
            cover = [("cream", [m.rect(-9, 25, 6, 28)]),
                     (accent, [m.ngon(3, 19, 4.4, 10)]),
                     ("sand" if j != 1 else "sky", [[(-10, 4), (-10, 14), (-4, 21), (10, 8), (10, 4)]])]
            if (i+j) % 3 == 1:
                cover[1:] = [(accent, [m.rect(-8, 7, 8, 22)]),
                             ("peach", [m.ngon(-2, 16, 4, 12)]),
                             ("cream", [m.rect(4, 9, 6, 19)])]
            elif (i+j) % 3 == 2:
                cover[1:] = [(accent, [[(-10, 20), (10, 11), (10, 4), (-10, 13)]]),
                             ("white", [m.ngon(4, 18, 3, 6)])]
            book = m.prism(m.rect(-10.6, .7, 10.6, 30), .1, 4.8, "white",
                           paint_hi=dict(regions=[(sw, [m.rect(-10.6, .7, 10.6, 30)])] + cover))
            rack += m.move(book, x, 0, 0)
        t.add(m.move(m.rotate(rack, "x", -15), 0, y, z))
    return metres(t)


def sunglasses():
    t = cm("shop_stand_glasses_a")
    t.add(turn([(0, 0), (21, 0), (21, 2), (18, 4), (5, 6), (3, 9), (3, 34), (0, 34)],
               "charcoal", (0, 0, 0), 16),
          m.box(-8, 8, 31, 144, -8, 8, "cream", 1))
    for y in (30, 143):
        t.add(rod((0, y, 0), (0, y+3, 0), 17, "wood", 16))
    for side in range(4):
        group = m.box(-.85, .85, 32, 144, 7, 10, "wood")
        for i in range(6):
            y = 42+i*18
            sw = ("maroon", "navy", "black", "wood_dark")[(i+side) % 4]
            group += rod((0, y, 9), (0, y, 16), .65, "steel", 5)
            group += m.box(-7.5, 7.5, y+.4, y+1.2, 15, 16, sw)
            for s in (-1, 1):
                lens = [(s*x, y+h) for x, h in ((.8, 1), (7.3, 1), (7, -2.3), (5.6, -3.7),
                                                   (3, -3.9), (1.2, -2.4))]
                group += m.prism(lens, 15.3, 16.3, ("charcoal", "purple", "navy")[i % 3])
                group += m.prism([(s*4, y+.8), (s*7.7, y+1.9), (s*7.2, y-.4)],
                                 13, 16.6, sw)
                group += rod((s*7, y+.8, 15.6), (s*7, y+.3, 7.5), .36, sw, 4)
        t.add(m.rotate(group, "y", 90*side))
    t.add(rod((0, 145, 0), (0, 156, 0), 1.6),
          m.box(-10, 10, 151, 174, -2, 1, "wood", 1),
          m.box(-8.6, 8.6, 152.5, 172.5, 0, 3, "glass", .6))
    return metres(t)


def vents(t, y, z, w, count, step):
    for i in range(count):
        h = y+i*step
        t.add(m.box(-w, w, h, h+step*.47, z-1, z+1.5, "charcoal"))


def slush():
    t = cm("shop_machine_slush_a", reach=.14)
    feet(t, 17, 18)
    t.add(m.box(-22, 22, 4, 32, -23, 23, "galv", 1.5),
          m.box(-22.5, 22.5, 30, 35, -24, 24, "navy", 1),
          m.box(-21, 21, 4, 8, 22, 38, "navy", .8))
    vents(t, 10, -24, 16, 6, 3)
    for j in range(11):
        x = -18+j*3.6
        t.add(m.box(x-1, x+1, 7.5, 9, 24, 37, "steel"))
    for s, sw, light in [(-1, "pink", "peach"), (1, "lime", "yellow")]:
        x = s*11
        t.add(m.box(x-9, x+9, 34, 71, -23, -12, "navy", 1),
              glass(m.box(x-10, x+10, 34, 72, -14, 24, "glass", 3)),
              m.box(x-8.8, x+8.8, 34.5, 62, -13, 22.7, sw, 3),
              m.box(x-10.6, x+10.6, 70, 75, -23, 25, "navy", 1.5),
              m.box(x-7, x+7, 74, 77, -17, 18, "galv", 1))
        for i in range(6):
            t.add(m.blob((x+(-1)**i*2, 61, i*5.2-9), (6, 3+i%3, 5), sw, 1, .12, i, top_sw=light, smooth=True))
        t.add(rod((x, 42, 21), (x, 42, 28), 5, "white", 12),
              rod((x, 43, 27), (x, 43, 32), 3, "navy", 10),
              rod((x, 42, 29), (x, 34, 29), 2, "steel", 10),
              rod((x, 43, 31), (x, 54, 34), 1, "charcoal"),
              rod((x-4, 54, 34), (x+4, 54, 34), 2, sw, 10),
              rod((x, 23, 22), (x, 23, 24), 2, "navy", 10),
              rod((x, 23, 23.5), (x, 23, 25), 1.3, "lamp_green", 8))
    return metres(t)


def popcorn():
    t = cm("shop_machine_popcorn_a", reach=.18)
    feet(t, 22, 16, 3)
    t.add(m.box(-27, 27, 3, 17, -20, 20, "red", 1),
          m.box(-27.5, 27.5, 15, 19, -20.5, 20.5, "cream", .7),
          m.box(-28, 28, 64, 74, -21, 21, "red", 1),
          m.box(-29, 29, 72, 76, -22, 22, "cream", 1),
          m.box(-25, 25, 75, 79, -18, 18, "red", 1.5))
    for s in (-1, 1):
        x, z = s*25, s*18
        for a in (-25, 25):
            t.add(m.box(a-1.6, a+1.6, 18, 65, z-1.6, z+1.6, "red"))
        t.add(glass(m.box(-25, 25, 18, 65, z-.3, z+.3, "glass")),
              glass(m.box(x-.3, x+.3, 18, 65, -18, 18, "glass")),
              rod((s*12, 47, 0), (s*12, 65, 0), 1, "charcoal"),
              rod((s*10, 47, 0), (s*14, 47, 0), 1.7))
    t.add(turn([(0, 39), (8, 39), (11, 42), (12, 51), (12.7, 52), (12, 53), (0, 54)],
               "steel", (0, 0, 0), 18, colours=["black", "charcoal", "steel", "charcoal", "galv", "galv"]),
          rod((0, 53, 0), (0, 65, 0), 1.8, "black"),
          rod((10, 50, 3), (19, 54, 7), 1.2, "wood_dark"),
          m.box(-20, 20, 5, 13, -21.5, -19, "cream", .8),
          m.box(-5, 5, 8, 10, -24, -21, "charcoal", .5))
    for x in (-5, 5):
        t.add(m.box(x-1, x+1, 35, 45, -20, -17.6, "charcoal", .5))
    # A continuous mound under the individual popped kernels.
    rng = random.Random(17)
    t.add(m.box(-23, 23, 18, 24, -16, 16, "cream", 2),
          m.blob((0, 23, 0), (22, 9, 15), "cream", smooth=True))
    for i in range(12):
        for j in range(9):
            x, z = i*3.8-21+rng.random(), j*3.6-15+rng.random()
            y = 23+8*math.sqrt(max(0, 1-(x/22)**2-(z/15)**2))
            t.add(m.blob((x, y, z), (2.9, 2.5, 2.8), rng.choice(["white", "cream", "cream"]),
                         0, .21, i*9+j, low_sw="cream", smooth=True))
            if (i+3*j) % 8 == 0:
                t.add(m.blob((x+.9, y+1.6, z+.5), (1.6, 1.7, 1.4), "white",
                             0, .15, i+j, smooth=True))
    for i in range(9):
        x = i*6-24
        t.add(rod((x, 65, 21.3), (x, 65, 20), 3, "cream", 10))
    return metres(t)


def pizza():
    t = cm("shop_oven_pizza_a")
    t.add(m.box(-61, 61, 0, 86, -60, 54, "mortar", 2),
          m.box(-68, 68, 84, 93, -66, 104, "concrete_dark", 2),
          m.box(-58, 58, 92, 94, -55, 102, "charcoal"))
    t.add(m.box(-63, 63, 0, 8, -62, 56, "concrete_dark", 1),
          m.box(-44, 44, 14, 74, 53, 57, "charcoal", 1),
          m.frame(-48, 48, 10, 78, 54, 60, 5, "brick_dark"))
    for x in range(-35, 36, 14):
        t.add(rod((x, 23, 56), (x, 23, 64), 7, "wood", 9))
    # Masonry courses around the hearth, leaving a clear tunnel through the front.
    for i, (r, R) in enumerate(((61, 61), (61, 60), (60, 58), (58, 54),
                                (54, 48), (48, 40), (40, 28), (28, 10))):
        n = 18 if i < 6 else 12
        y = 93+i*8
        start = .48 if i < 4 else i%2*math.pi/n
        sweep = math.tau-.96 if i < 4 else math.tau
        for j in range(n):
            offset = .46 if i < 4 and i%2 else 0
            a = start+sweep*(j+(offset if j else 0))/n+.003
            b = start+sweep*(j+1+(offset if j+1 < n else 0))/n-.003
            def ring(radius, height):
                return [(d*math.sin(u), height, d*math.cos(u))
                        for d, u in ((radius, a), (radius, b), (radius-8, b), (radius-8, a))]
            shade = (-.14, .12, .06, -.05, .18)[(j+3*i) % 5]
            t.add(loft([ring(r, y-.3), ring(R, y+8.1)], "brick_light",
                       tone=lambda u, k: shade, smooth=False))
    t.add(rod((0, 154, 0), (0, 158, 0), 20, "brick", 16),
          turn([(0, 135), (10, 135), (10, 164), (8, 166), (8, 196), (10, 196),
                (10, 199), (6, 199), (6, 185), (0, 185)], "charcoal", (0, 0, 27), 16))
    for s in (-1, 1):
        for i in range(2):
            t.add(m.box(29*s-6, 29*s+6, 93+i*8, 101.3+i*8, 34, 66, "sand", .6))
    for i in range(11):
        a, b = math.pi*i/11, math.pi*(i+1)/11
        arch = [(r*math.cos(u), 108+h*math.sin(u)) for r, h, u in
                ((23, 17, a), (35, 28, a), (35, 28, b), (23, 17, b))]
        t.add(m.prism(arch, 31, 67, "cream" if i == 5 else "sand", bevel=.5))
    for z in (21, 30):
        t.add(rod((-22, 96, z), (21, 97, z+4), 3.6, "wood_dark", 8))
    for i, h in enumerate((12, 18, 10, 22, 15, 16, 9)):
        x = -18+i*6
        base = 97+.6*(i%2)
        for z, k, sw in ((30, 1, "ember"), (34, .58, "yellow")):
            t.add(m.prism([(x-5, base), (x-3, 102), (x+3*(-1)**i, 98+h*k),
                           (x+4, 102), (x+5, base)], z-2+.6*(i%2), z+3+.6*(i%2), sw))
    # A round peel resting on the landing
    t.add(rod((34, 93.5, 85), (34, 95.5, 85), 19, "galv", 20),
          rod((34, 95, 98), (51, 97, 151), 1.6, "wood", 10),
          turn([(0, 95.2), (15, 95.2), (16, 96.5), (15, 98.5), (13, 98), (0, 98)],
               "bread", (34, 0, 85), 18, colours=["bread"]*4+["cream"]))
    for i in range(7):
        a = i*math.tau/7
        x, z = 34+9*math.cos(a), 85+9*math.sin(a)
        t.add(rod((x, 97.6, z), (x, 99.6, z), 2.5, "red", 8))
    return metres(t)


def fryer():
    t = cm("shop_fryer_chips_a", reach=.12)
    feet(t, 23, 16, 3)
    t.add(m.box(-29, 29, 3, 20, -22, 22, "galv", 1.2),
          m.box(-28, 28, 18, 36, -22, -12, "steel", 1),
          m.box(-28.6, 28.6, 34, 38, -22.5, -11.5, "charcoal", .7),
          m.box(-28, 28, 19, 24.5, 19, 22.5, "galv"))
    for x in (-27.1, 0, 27.1):
        t.add(m.box(x-1.5, x+1.5, 19, 24, -14, 21, "galv"))
    vents(t, 7, -23, 21, 4, 2.5)
    rng = random.Random(12)
    for x, y in ((-14, 15), (14, 27)):
        t.add(m.box(x-12.4, x+12.4, 19, 21, -13, 19.5, "ochre"),
              rod((x, 31, -13), (x, 31, -9), 3.3, "black", 12),
              rod((x+7, 31, -13), (x+7, 31, -11), 1.2, "lamp_red", 8),
              m.box(x-9, x+9, y, y+1, -10, 15, "galv_dark"))
        for h in (y+.6, y+5, y+10):
            for a in (-9, 9):
                t.add(rod((x+a, h, -10), (x+a, h, 15), .5))
            for z in (-10, 15):
                t.add(rod((x-9, h, z), (x+9, h, z), .5))
        for s in (-1, 1):
            for j in range(8):
                a = x+9*s
                z = -10+25*j/7
                t.add(rod((a, y, z), (a, y+10, z), .33, "steel", 4))
            for j in range(1, 6):
                a = x-9+3*j
                t.add(rod((a, y, 2.5+12.5*s), (a, y+10, 2.5+12.5*s), .33, "steel", 4))
            t.add(rod((x+6*s, y+9, -10), (x+6*s, y+9, -14), .7),
                  rod((x+6*s, y+5, 15), (x, y+15, 26), .65))
        t.add(rod((x, y+14.8, 25.6), (x, y+18, 44), 1.8, "maroon", 10))
        if x > 0:
            for j in range(36):
                a, z = x-7+j%6*2.8, -8+j//6*4
                t.add(rod((a, y+.6, z), (a+rng.uniform(-2, 2), y+rng.uniform(10, 16),
                                         z+rng.uniform(-3, 3)), 1.2, rng.choice(["bread", "yellow", "sand"]), 4))
    return metres(t)


def fish(sw):
    # Silvery belly, dark back and a forked tail. The visible flank faces up.
    rings = [[(x*w, 3.5+y*h, z) for x, y in m.ngon(0, 0, 1, 10)]
             for z, w, h in [(-21, 1.4, 1), (-13, 5, 3), (-3, 7.4, 4.3),
                             (7, 6, 3.4), (12, 4.5, 2.6), (17, 1, .8)]]
    body = loft(rings, "galv", colour=lambda i, k: sw if k in (0, 9) else
                "white" if k in (4, 5) else "steel" if i == 3 else None)
    body += m.prism([(-1, -19), (-7, -28), (0, -25), (6, -28), (1, -19)], 3, 4.4, sw, "y")
    body += m.prism([(4, 5), (10, -6), (5, -4)], 3, 4, sw, "y")
    body += m.prism([(1, 8), (-2, 6), (0, -1)], 6, 8, sw, "y")
    body += rod((1.3, 5, 11), (1.3, 7, 11), 1.7, "cream", 9)
    body += rod((1.3, 6.8, 11), (1.3, 8, 11), 1, "black", 8)
    return body


def counter():
    t = cm("shop_counter_fish_a")
    t.add(m.box(-69, 69, 0, 10, -32, 32, "charcoal"),
          m.box(-74, 74, 8, 72, -37, 37, "steel", 2),
          m.prism([(-37, 70), (-37, 94), (37, 74), (37, 70)], -74, 74, "navy", "x"),
          m.box(-71, 71, 12, 66, 36, 39, "navy", 1))
    vents(t, 18, -38, 54, 8, 4)
    for x in range(-60, 61, 15):
        t.add(m.box(x-4, x+4, 17, 61, 38, 41, "teal", 1))
    tray = m.box(-76, 76, -5, 1, -40, 40, "galv", 1)
    tray += m.box(-72, 72, 0, 6, -36, 36, "white", 2)
    tray += m.rotate(m.frame(-76, 76, -40, 40, 0, 9, 4.5, "galv"), "x", -90)
    rng = random.Random(28)
    for i in range(6):
        x = -55+22*i
        tray += m.move(m.rotate(fish(("navy", "teal", "galv_dark")[i%3]), "y", 13), x, 4, 2+i%2*4)
    for i in range(64):
        x, z = rng.uniform(-67, 67), rng.uniform(-32, 32)
        tray += m.blob((x, 5.5, z), (4, 2.4, 4), "white" if i%4 else "glass", 0, .16, i)
    for x, z in [(-60, 24), (-14, 27), (36, 26), (59, -23), (2, -26)]:
        tray += turn([(0, 5), (3, 6), (4.5, 9), (4.5, 10), (3.6, 10), (0, 10)], "yellow",
                     (x, 0, z), 10, colours=["yellow", "yellow", "yellow", "white", "lamp_amber"])
    for x in (-44, 18):
        tray += rod((x, 5, -30), (x, 21, -30), .8, "charcoal")
        tray += m.box(x-10, x+10, 16, 28, -31, -29, "cream", .6)
    t.add(m.move(m.rotate(tray, "x", 15), 0, 86, 0))
    return metres(t)


def safe():
    t = cm("shop_safe_a")
    t.add(m.box(-28, 28, 0, 7, -23, 23, "charcoal"),
          m.box(-29.5, 29.5, 5.5, 85.5, -26, -19, "navy", 1))
    for x in (-27, 27):
        t.add(m.box(x-3, x+3, 5, 86, -23, 23, "navy", 1))
    for y in (8, 83):
        t.add(m.box(-26, 26, y-2.7, y+2.7, -22, 22.5, "navy", .8))
    for y in (32, 57):
        t.add(m.box(-25, 25, y, y+2, -20, 19, "galv_dark", .5))
    t.add(m.frame(-28.5, 28.5, 6.5, 84.5, 20, 26, 6, "charcoal"))
    for y in (18, 72):
        t.add(rod((27, y-7, 28), (27, y+7, 28), 3.6, "steel", 12))
    door = m.box(-26, 26, 9, 82, 27.5, 34, "navy", 1.4)
    door += m.box(-21, 21, 13, 78, 22, 30, "charcoal", 1)
    for y in (21, 44, 67):
        door += rod((-20, y, 24), (-29, y, 24), 2, "steel", 10)
    door += turn([(0, 33), (8, 33), (8, 36), (6, 37), (6, 40), (0, 40)], "steel",
                 (0, 63, 0), 24, "z", ["steel", "steel", "black", "black", "charcoal"])
    for i in range(12):
        tick = m.box(-.35, .35, 66.6, 68.4, 39.5, 41.2, "cream")
        door += m.rotate(tick, "z", 30*i, (0, 63, 0))
    door += rod((0, 63, 39), (0, 63, 43), 2.8, "steel", 12)
    door += rod((0, 36, 33), (0, 36, 44), 4, "galv", 16)
    door += turn([(11, 40), (13, 39.5), (14, 41), (13, 43), (11, 42.5)],
                 "galv", (0, 36, 0), 24, "z")
    for a in (0, 120, 240):
        door += m.rotate(rod((0, 36, 41), (0, 48, 41), 1.4, "galv", 8), "z", a, (0, 36, 0))
    t.add(m.rotate(door, "y", 22, (27, 0, 28)))
    return metres(t)


THINGS = {
    "shop_display_bakery_a": bakery,
    "shop_table_nails_a": nails,
    "shop_rack_magazines_a": magazines,
    "shop_stand_glasses_a": sunglasses,
    "shop_machine_slush_a": slush,
    "shop_machine_popcorn_a": popcorn,
    "shop_oven_pizza_a": pizza,
    "shop_fryer_chips_a": fryer,
    "shop_counter_fish_a": counter,
    "shop_safe_a": safe,
}
