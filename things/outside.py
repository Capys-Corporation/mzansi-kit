"""Street, park, playground, building site and farmyard things, in centimetres. No brands, no writing: every sign is blank."""
import math
import random

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.animals import tube
from things.common import cm, metres
from things.housing import _beam, _ring, disc
from things.plants import _puff, leaf


def pair(faces):
    return faces + m.mirror_x(faces)


def _sheet(rows, back, sw, closed=False, colour=None, tone=0.0, smooth=True):
    """Cloth, straw, thin iron: rows of points, and behind each of them the point `back(p)`. closed: every row runs round."""
    part, fs = m.new_part(), []
    a, b = rows, [[back(p) for p in row] for row in rows]
    n, k = len(rows), len(rows[0])

    def put(q, name):
        fs.append(m.Face(q, name, tone, "main", smooth, part))

    for i in range(n - 1):
        for j in range(k if closed else k - 1):
            h, name = (j + 1) % k, colour(i, j) if colour else sw
            put([a[i][j], a[i][h], a[i + 1][h], a[i + 1][j]], name)
            put([b[i][h], b[i][j], b[i + 1][j], b[i + 1][h]], name)
            if i == 0:
                put([a[0][h], a[0][j], b[0][j], b[0][h]], name)
            if i == n - 2:
                put([a[-1][j], a[-1][h], b[-1][h], b[-1][j]], name)
            if not closed and j == 0:
                put([a[i][0], a[i + 1][0], b[i + 1][0], b[i][0]], name)
            if not closed and j == k - 2:
                put([a[i + 1][-1], a[i][-1], b[i][-1], b[i + 1][-1]], name)
    return m.outward(fs)


def _mound(x, y, z, reach, height, sw, rings=8, n=28, tone=None):
    """A heap of something loose: reach(angle) is how far it runs, height(angle, q) how high it is, q = 1 at the foot."""
    part = m.new_part()
    spot = lambda i, j: (x + reach(math.tau * j / n) * i / rings * math.sin(math.tau * j / n), y + (height(math.tau * j / n, i / rings) if 0 < i < rings else 0),
                         z + reach(math.tau * j / n) * i / rings * math.cos(math.tau * j / n))
    ring, top = [[spot(i, j) for j in range(n)] for i in range(rings + 1)], (x, y + height(0, 0), z)
    fs = [m.Face(ring[-1][::-1], sw, 0.0, "main", True, part)]
    for j in range(n):
        h = (j + 1) % n
        shade = lambda i: tone(math.tau * (j + .5) / n, (i + .5) / rings) if tone else 0.0
        fs.append(m.Face([top, ring[1][j], ring[1][h]], sw, shade(0), "main", True, part))
        fs += [m.Face([ring[i][j], ring[i + 1][j], ring[i + 1][h], ring[i][h]], sw, shade(i), "main", True, part) for i in range(1, rings)]
    return m.outward(fs)


def _peak(q):
    """The slope of a sand heap: a soft top, a straight side, and a foot that runs out flat."""
    u = (math.sqrt(q * q + .012) - .1095) / (math.sqrt(1.012) - .1095)
    return max(0.0, 1 - u) ** 1.22


def _loop(x, y, r, w):
    """Three arrows that chase each other round a triangle: the outlines."""
    out, c = [], [(x + r * math.cos(math.radians(90 - 120 * i)), y + r * math.sin(math.radians(90 - 120 * i))) for i in range(3)]
    for i in range(3):
        here, u, v = c[i], [c[i - 1][k] - c[i][k] for k in (0, 1)], [c[(i + 1) % 3][k] - c[i][k] for k in (0, 1)]
        out_from = lambda d: max(((-d[1], d[0]), (d[1], -d[0])), key=lambda n: n[0] * (here[0] - x) + n[1] * (here[1] - y))
        side = math.hypot(*u)
        nu, nv = [[k / side * w for k in out_from(d)] for d in (u, v)]
        at = lambda d, q, n=(0, 0), k=0: (here[0] + d[0] * q + n[0] * k, here[1] + d[1] * q + n[1] * k)
        mid = ((here[0] - x) / r, (here[1] - y) / r)
        out.append([at(u, .38, nu, 1), at(u, 0, nu, 1), at(v, 0, nv, 1), at(v, .20, nv, 1), at(v, .20, nv, 2.3), at(v, .46), at(v, .20, nv, -2.3), at(v, .20, nv, -1), (here[0] - 2 * w * mid[0], here[1] - 2 * w * mid[1]), at(u, .38, nu, -1)])
    return out


def postbox():
    t = cm("street_postbox_a", 50, .3)
    # Turn the cast foot, pillar, collars and domed cap as one.
    profile = [(0, 0), (22, 0), (22, 4), (21, 5), (21, 14), (19, 16),
               (19, 23), (20, 24), (20, 26), (19, 27), (19, 110),
               (20, 111), (20, 114), (23, 115), (23, 118), (21, 119),
               (20, 123), (16, 127), (10, 130), (4, 131), (3, 134), (0, 134)]
    t.add(m.lathe(profile, 24, "red", colours=["charcoal"] * 5 + ["red"]))
    # Recess the letter opening under a projecting rain hood.
    t.add(m.box(-11.3, 11.3, 98.7, 104.3, 14, 19.8, "black"),
          m.frame(-11, 11, 99, 104, 12, 22, 2.5, "maroon"),
          m.prism([(13, 104.5), (25, 104.5), (25, 106), (14, 109)], -15.7, 15.7, "red", axis="x", bevel=.5),
          m.box(-13, 13, 38, 81, 13, 19.8, "maroon", bevel=1),
          m.box(-11, 11, 40, 79, 19, 22, "red", bevel=.9),
          m.box(-9, 9, 84, 94, 15, 20.7, "sign_white", bevel=.5),
          disc(7, 60, 21, 2.6, 2.6, "maroon", "z", 8),
          disc(7, 60, 23, 1.4, 2, "steel", "z", 6))
    for y in (46, 70):
        t.add(m.tube((-12, y - 4, 21), (-12, y + 4, 21), 1.5, "maroon", segments=8),
              m.box(-12, -5, y - 1.6, y + 1.6, 20, 24.2, "maroon"))
    for i in range(12):
        t.add(m.rotate(m.box(-1, 1, 5.5, 13, 19, 21.7, "charcoal"), "y", i * 30))
    return metres(t)


def hydrant():
    """A pillar hydrant as it stands here: a plain pipe from a concrete block, a valve with a hand wheel, one outlet."""
    t = cm("street_hydrant_a", 45, .25, .28)
    t.add(m.box(-23, 23, 0, 6, -18.7, 18.7, "concrete", bevel=1.2))
    t.add(m.lathe([(0, 5), (10.5, 5), (10.5, 8), (0, 8)], 16, "red"), m.lathe([(0, 7), (5, 7), (5, 40), (0, 40)], 16, "red"), m.lathe([(0, 37), (9, 37), (9, 39.6), (9, 42.2), (0, 42.2)], 16, "red"))
    for y in (8, 42.2):
        for i in range(6):
            a, r = math.tau * (i + .5) / 6, 8.2 if y < 10 else 7.1
            t.add(m.tube((r * math.sin(a), y - 1, r * math.cos(a)), (r * math.sin(a), y + 1.3, r * math.cos(a)), 1.1, "steel", segments=6, exact=True, smooth=False))
    # the valve: a round body, its bonnet, the brass spindle and the wheel
    t.add(m.lathe([(0, 41), (5.4, 41), (8.6, 46), (8.8, 51), (6.4, 56), (7.6, 56.4), (7.6, 59), (4.6, 59.6), (3.4, 65), (0, 65)], 18, "red"), m.tube((0, 64, 0), (0, 76, 0), 1.3, "ochre", segments=9))
    t.add(_ring(0, 73, 0, 9.6, 1.25, "charcoal", "y", 24, 8), m.lathe([(0, 71.4), (2.8, 71.4), (2.8, 74.8), (0, 74.8)], 10, "charcoal"), m.lathe([(0, 74), (1.9, 74), (1.9, 76.8), (0, 76.8)], 6, "steel", exact=True, smooth=False))
    for i in range(5):
        a = math.tau * i / 5
        t.add(m.tube((0, 72.6, 0), (9.4 * math.sin(a), 73, 9.4 * math.cos(a)), .85, "charcoal", segments=6))
    # the outlet, bent down a little, with the lugs of the hose coupling and its cap on a chain
    g = m.lathe([(0, 0), (4.6, 0), (4.2, 8), (0, 8)], 16, "red", axis="z") + m.lathe([(0, 7), (6, 7), (6, 9), (4.9, 9.6), (4.9, 13), (5.8, 13.4), (5.8, 15), (4.2, 15), (4.2, 10), (0, 10)], 16, "ochre", axis="z", colours=["ochre"] * 7 + ["black"] * 2)
    for s in (-1, 1):
        g += m.box(*sorted((s * 4.6, s * 8)), -1.3, 1.3, 9.4, 12.4, "ochre", bevel=.4)
    t.add(m.move(m.rotate(g, "x", 18), 0, 49.5, 4))
    chain = [(6.8, 46, 5.4), (9.2, 40, 8), (10.8, 33, 9.4), (11.2, 27.5, 9.6)]
    t.add(m.path_tube(chain, .5, "steel", sides=5), m.move(m.rotate(m.lathe([(0, 0), (5.2, 0), (5.2, 3), (2, 3.6), (2, 5), (0, 5)], 14, "ochre", axis="z"), "y", 48), 7.8, 23, 6.6), m.tube((3.6, 23, 3.6), (9, 23, 8.4), .8, "steel", segments=6))
    return metres(t)


def planter():
    """A round concrete planter, full: low green leaves with open flowers standing in them."""
    t = cm("street_planter_a", 50, .4)
    t.add(m.lathe([(0, 0), (36, 0), (38, 3), (49, 40), (46.6, 41), (47.2, 43.4), (50, 44), (51, 47), (56, 48.4), (56, 55), (55, 56), (49, 56), (47, 50), (0, 50)], 28, "concrete", colours=["concrete_dark"] + ["concrete"] * 11 + ["bark"]))
    t.add(_mound(0, 49, 0, lambda a: 45 + 2 * math.sin(3 * a), lambda a, q: 16 * (1 - q ** 2.4), "leaf_dark", 4, 20))
    rnd, shape = random.Random(4), lambda r: 49 + 16 * (1 - (r / 46) ** 2.4)
    for i in range(102):                                      # leaves, standing out of the middle and hanging at the rim
        a, r = i * 2.39996, 44.5 * math.sqrt((i + .5) / 102)
        x, z, lean = r * math.sin(a), r * math.cos(a), r / 46
        b = a + rnd.uniform(-.7, .7)
        reach, up = 6 + 6 * lean, 10 - 8 * lean + rnd.uniform(-1, 1.6)
        y = shape(r) - 2.5
        t.add(leaf((x, y, z), (x + .45 * reach * math.sin(b), y + .75 * up + 1, z + .45 * reach * math.cos(b)), (x + reach * math.sin(b), y + up, z + reach * math.cos(b)), 3.9, ("leaf", "leaf", "tank_rib", "lime", "leaf")[i % 5], thick=.14))
    for i in range(23):
        a, r = i * 2.39996 + .5, 41 * math.sqrt((i + .4) / 23)
        x, z, sw = r * math.sin(a), r * math.cos(a), ("pink", "yellow", "purple", "sign_white", "orange")[i % 5]
        y, turn = shape(r) + 8.4 - 3 * r / 46 + rnd.uniform(-1.6, 1.6), rnd.uniform(0, 1)
        star = [(q * math.cos(math.tau * (k + turn) / 15), q * math.sin(math.tau * (k + turn) / 15)) for k in range(15) for q in [(2.7, 5.6, 5.6)[k % 3]]]
        g = m.prism(star, -.3, .4, sw, axis="y") + m.lathe([(0, .2), (2, .2), (1.4, 1.5), (0, 1.8)], 6, "ochre" if sw != "sign_white" else "yellow", exact=True)
        lean = 34 * r / 46
        m.rotate(m.rotate(g, "x", lean), "y", math.degrees(a))
        t.add(m.move(g, x, y, z), m.tube((x * .97, shape(r) - 2, z * .97), (x, y, z), .55, "leaf", segments=5, exact=True))
    return metres(t)


def bicycle_rack():
    t = cm("street_bicycle_rack_a", 50, .3)
    for i in range(5):
        x = -100 + 50 * i
        t.add(m.path_tube([(x, 1, -26), (x, 60, -26), (x, 74, -20), (x, 80, -8), (x, 80, 8), (x, 74, 20), (x, 60, 26), (x, 1, 26)], 2.4, "steel", sides=9, up=(1, 0, 0)), *[disc(x, 0, z, 6, 1.6, "galv", n=10) for z in (-26, 26)])
    t.add(*[m.box(-112, 112, 0, 3, z - 3, z + 3, "steel") for z in (-26, 26)])
    return metres(t)


def cash_machine():
    """A free-standing cash machine without a name: a leaning screen between two side panels, the keys on a shelf below it."""
    t = cm("street_cash_machine_a", 40, .4)
    side = [(-41, 3), (34, 3), (37, 80), (53, 84), (54, 92), (40, 103), (34, 170), (40, 178), (40, 206), (-41, 206)]
    t.add(m.prism([(-40, 2), (30, 2), (32, 78), (50, 85), (51, 89), (32, 98), (26, 104), (18, 172), (30, 178), (30, 202), (-40, 202)], -43, 43, "galv", axis="x"))
    t.add(pair(m.prism(side, 42, 47, "teal", axis="x", bevel=1.2)), m.box(-48, 48, 0, 7, -42, 38, "charcoal", bevel=1), m.box(-43, 43, 200, 205, -40, 38, "charcoal"))
    # the lit board on top: blank but for a picture of a bank card
    card = [("blue", [m.rect(-15, 184, 15, 198)]), ("navy", [m.rect(-15, 192.5, 15, 195.5)]), ("yellow", [m.rect(-11.5, 187, -5, 190.5)])]
    t.add(m.prism(m.rect(-42.4, 180, 42.4, 201), 28, 38, "lamp_white", axis="z", paint_hi=dict(regions=card)))

    def on_screen(g):
        return m.move(m.rotate(g, "x", -math.degrees(math.atan2(8, 68))), 0, 104, 26)

    show = [("sign_white", [m.rect(-18, 52, 18, 57)])] + [("sign_white", [m.rect(*q)]) for y in (30, 37.5, 45) for q in ((-18, y - 2, -3, y + 2), (3, y - 2, 18, y + 2))]
    g = m.box(-27, 27, 21, 65, -2, 2.4, "black", bevel=.8) + m.prism(m.rect(-21.5, 25, 21.5, 61), 0, 4.6, "blue", axis="z", paint_hi=dict(regions=show))
    for i in range(3):
        g += pair(m.box(29.5, 35, 28 + 7.5 * i, 32 + 7.5 * i, -1, 2.6, "steel", bevel=.6))
    g += m.box(11, 37, 3, 16, -1, 2.6, "charcoal", bevel=.8) + m.box(15, 33, 8, 11, 1, 5, "lamp_green") + m.box(-37, -11, 3, 16, -1, 2.6, "charcoal", bevel=.8) + m.box(-33, -15, 8.4, 10.6, 1, 4.8, "sign_white")
    t.add(on_screen(g))
    pad = m.box(-17, 17, -2, 1.6, -8.6, 8.6, "charcoal", bevel=.6)
    for r in range(4):
        for i in range(4):
            sw = "sign_white" if i < 3 else ("lamp_red", "yellow", "lamp_green", "ash")[r]
            pad += m.box(-14.6 + 7.6 * i, -8.6 + 7.6 * i, 1, 3.8, -7.4 + 3.9 * r, -4.4 + 3.9 * r, sw, bevel=.5)
    t.add(m.move(m.rotate(pad, "x", math.degrees(math.atan2(9, 19))), 0, 94, 41.5))
    # under the shelf: the shutter, and the door of the safe
    t.add(m.box(-22, 22, 60, 73, 28, 35, "charcoal", bevel=1), m.box(-17, 17, 64.6, 68.6, 33, 37.4, "steel", bevel=.5), m.box(-36, 36, 12, 54, 26, 33.6, "steel", bevel=1), m.tube((24, 33, 32), (24, 33, 36.6), 3.2, "charcoal", segments=10), m.box(-30, 10, 18, 20, 30, 35.6, "galv_dark"), m.box(-30, 10, 23, 25, 30, 35.6, "galv_dark"))
    # behind: the service door with its hinges, handle and two locks, and the vents above it
    t.add(m.box(-34, 34, 12, 148, -43, -38, "steel", bevel=1), m.box(22, 28, 74, 92, -46, -42, "charcoal", bevel=.8), *[m.tube((25, y, -45), (25, y, -42), 2.6, "ochre", segments=9) for y in (66, 100)])
    t.add(*[m.tube((-35, y - 7, -42), (-35, y + 7, -42), 1.8, "galv_dark", segments=8) for y in (32, 80, 128)], *[m.move(m.rotate(m.box(-28, 28, -2.6, 2.6, -1, 1, "charcoal"), "x", 32), 0, 160 + 7 * i, -40.6) for i in range(5)])
    for x in (-46.4, 46.4):
        t.add(*[m.box(x - 1.8, x + 1.8, 20 + 7 * i, 23 + 7 * i, -28, 4, "charcoal") for i in range(4)])
    return metres(t)


def vending():
    """A drinks and snacks machine: a lit window you look into, the keys beside it, and vents and a cable at the back."""
    t = cm("street_vending_machine_a", 40, .4)
    band = [("sky", [[(4, 20), (76, 74), (76, 100), (4, 46)]]), ("sign_white", [[(4, 52), (76, 106), (76, 113), (4, 59)]])]
    flip = [(sw, [[(80 - x, y) for x, y in ring] for ring in rings]) for sw, rings in band]
    t.add(m.walls(-48, -43, 4, 184, -42, 38, "blue", paint={"right": (band, ())}), m.walls(23, 48, 4, 184, -42, 38, "blue", paint={"left": (flip, ())}))
    t.add(m.box(-43, 23, 4, 46, -42, 38, "blue"), m.box(-43, 23, 174, 184, -42, 38, "blue"), m.box(-43, 23, 46, 174, -42, 8, "sign_white"), m.box(-43, 23, 46, 174, -42.2, -30, "blue"), m.box(-46, 46, 0, 5, -40, 35, "charcoal"))
    sws = ("red", "yellow", "tank_green", "orange", "purple", "teal", "pink", "lime")
    for r in range(5):
        y = 51 + 24 * r
        t.add(m.box(-44, 24, y - 3, y, 6, 31, "galv"), m.box(-44, 24, y - 3.4, y + 1.4, 30, 32.6, "charcoal"))
        for i in range(6):
            sw, x = sws[(i * 3 + r) % 8], -37.5 + 11 * i
            if r % 2:                                         # tins, with a pale lid
                t.add(m.lathe([(0, 0), (3.6, 0), (4, 1), (4, 12.6), (3.2, 14), (0, 14)], 10, sw, at=(x, y - .4, 22), exact=True, colours=["steel", sw, sw, sw, "sign_white"]))
            elif r == 0:                                      # bottles
                t.add(m.lathe([(0, 0), (3.8, 0), (3.8, 10), (1.5, 14), (1.5, 17), (0, 17)], 10, sw, at=(x, y - .4, 22), exact=True, colours=[sw, sw, sw, "sign_white", "sign_white"]))
            else:                                             # packets
                # Sealed ends, full shoulders and a plain paper band.
                packet = [(-4.5, 0), (4.5, 0), (3.9, 2), (4.8, 6), (4, 13), (4.5, 16),
                          (-4.5, 16), (-4, 13), (-4.8, 7), (-3.9, 2)]
                bands = [("cream", [m.rect(-3.7, 6, 3.7, 9)]), ("sand", [m.rect(-4, 14.6, 4, 15.4)])]
                t.add(m.move(m.prism(packet, 18, 25, sw, paint_hi=dict(regions=bands)), x, y - .4, 0))
        for i in range(6):
            x = -37.5 + 11 * i
            t.add(m.box(x - 2.6, x + 2.6, y - 2.3, y, 31.5, 33.1, "cream"))
    t.add(m.box(-43, 23, 170.6, 174.4, 16, 34, "lamp_white"), m.box(-43.4, 23.4, 45.6, 174.4, 36, 37.2, "glass", mat="glass"))
    t.add(m.frame(-40.6, 20.6, 48.6, 171.4, 33, 40, 2.8, "charcoal"))
    # the flap you take it from, and the column with the little screen, the keys and the slots
    t.add(m.box(-36, 16, 14, 34, 35, 40, "charcoal", bevel=1), m.move(m.rotate(m.box(-32, 12, -13, 0, -1, 1, "black", bevel=.4), "x", -8), 0, 31, 40.6))
    t.add(m.box(26, 45, 78, 160, 36, 40, "charcoal", bevel=1), m.prism(m.rect(28.6, 142, 42.4, 155), 38, 42, "black",
          paint_hi=dict(regions=[("lamp_green", [m.rect(30, 150, 40, 152), m.rect(30, 146, 36, 148)])])), m.box(30, 41, 90, 94, 38, 42, "steel", bevel=.6), m.box(33, 38, 80, 86, 38, 42, "ochre", bevel=.6))
    for r in range(4):
        for i in range(3):
            t.add(m.box(28.8 + 4.7 * i, 32.6 + 4.7 * i, 101 + 9 * r, 107.6 + 9 * r, 38, 42, "sign_white"))
    t.add(m.box(31, 40, 91, 93, 41, 44, "black"),
          m.frame(-32, 12, 17, 31, 39, 44, 2, "galv_dark"))
    for i in range(4):
        t.add(m.box(23, 43, 14 + 4 * i, 16 + 4 * i, 37, 41, "navy"))
    # the back: a grille over the cooler, the closed top half, feet and the cable
    t.add(m.box(-38, 38, 100, 172, -44.4, -40, "navy", bevel=.8), m.box(-38, 38, 14, 88, -44.4, -40, "charcoal", bevel=.8), *[m.tube((-35, 20 + 6.2 * i, -44.8), (35, 20 + 6.2 * i, -44.8), 1.3, "steel", segments=6, exact=True) for i in range(11)])
    t.add(m.path_tube([(30, 92, -41), (30, 92, -46), (33, 60, -47), (34, 6, -47), (39, .9, -46)], .9, "black", sides=6))
    for x in (-20, 20):
        for i in range(5):
            t.add(m.box(x - 13, x + 13, 134 + i * 5, 136 + i * 5, -47, -44, "charcoal"))
    return metres(t)


def shopping_trolley():
    t = cm("shop_trolley_shopping_a", 50, .3)
    for q, y in ((0, 48), (.33, 60), (.66, 72), (1, 84)):
        w, z0, z1 = 18 + 8 * q, -30 - 6 * q, 42 + 10 * q
        t.add(m.path_tube([(-w, y, z0), (-w, y, z1), (w, y, z1 - .01), (w, y, z0), (-w + .4, y, z0)], 1.0 if q in (0, 1) else .5, "steel", sides=6, up=(0, 1, 0)))
    for i in range(11):
        k = -30 + 72 * i / 10
        t.add(pair(m.tube((18, 48, k), (26, 84, -36 + 88 * i / 10), .5, "steel", segments=5)))
        if i < 7:
            x = -18 + 6 * i
            t.add(m.tube((x, 48, -30), (x, 48, 42), .5, "steel", segments=5), m.tube((x, 48, 42), (x * 26 / 18, 84, 52), .5, "steel", segments=5), m.tube((x, 48, -30), (x * 26 / 18, 84, -36), .5, "steel", segments=5))
    t.add(pair(m.path_tube([(24, 84, -36), (23, 98, -46)], 1.6, "steel", sides=7) + m.path_tube([(18, 48, -26), (20, 26, -34), (21, 12, -34), (18, 11, 44), (18, 48, 36)], 1.6, "steel", sides=7, up=(1, 0, 0))), m.tube((-26, 98, -46), (26, 98, -46), 2.4, "red", segments=9), m.tube((-20, 14, -34), (20, 14, -34), 1.4, "steel", segments=7), m.tube((-18, 12, 40), (18, 12, 40), 1.4, "steel", segments=7))
    for x, z in ((20, -34), (18, 40)):
        t.add(pair(m.lathe([(0, -1.8), (5.6, -1.8), (5.6, 1.8), (0, 1.8)], 10, "rubber", at=(x, 5.6, z - 3), axis="x") + m.box(x - 2.6, x + 2.6, 6, 13, z - 3.6, z - .4, "charcoal")))
    return metres(t)


def pallet_boxes():
    t = cm("yard_pallet_boxes_a", 40, .4)
    for x in (-54, 0, 54):
        t.add(m.box(x - 5, x + 5, 2, 12, -50, 50, "wood_dark"))
    for i in range(7):
        t.add(m.box(-60, 60, 11.6, 14, -50 + 14.6 * i, -38 + 14.6 * i, "wood"))
    for z in (-44, 0, 44):
        t.add(m.box(-60, 60, 0, 2.4, z - 6, z + 6, "wood"))
    rnd = random.Random(9)
    for k, (nx, nz) in enumerate(((3, 2), (3, 2), (2, 2))):
        w, d = (112 if k < 2 else 78) / nx, (92 if k < 2 else 80) / nz
        for i in range(nx):
            for j in range(nz):
                x, z = (i - (nx - 1) / 2) * w, (j - (nz - 1) / 2) * d
                g = m.box(-w / 2 + .6, w / 2 - .6, 0, 32, -d / 2 + .6, d / 2 - .6, "sand", bevel=.7) + m.box(-w / 2 + .5, w / 2 - .5, 0.6, 32.6, -3, 3, "bread")
                t.add(m.move(m.rotate(g, "y", rnd.uniform(-2, 2)), x, 14 + 32.8 * k, z))
    return metres(t)


def pallet():
    t = cm("yard_pallet_a", 40, .3)
    for x in (-54, 0, 54):
        for z in (-44, 0, 44):
            t.add(m.box(x - 5, x + 5, 2, 12, z - 6, z + 6, "wood_dark"))
        t.add(m.box(x - 6, x + 6, 0, 2.4, -50, 50, "wood"), m.box(x - 5.6, x + 5.6, 9.8, 12.2, -50, 50, "wood_dark"))
    for i in range(7):
        t.add(m.box(-60, 60, 12, 14.4, -50 + 14.6 * i, -38 + 14.6 * i, "wood", tone=(.03, -.02, 0)[i % 3]))
    return metres(t)


def _tyre(x, y, z, r, w, tilt=0, sw="rubber"):
    rows = [(r * .56, -w * .36), (r * .62, -w * .5), (r * .86, -w * .5), (r, -w * .30), (r, w * .30), (r * .86, w * .5), (r * .62, w * .5), (r * .56, w * .36)]
    g = m.lathe(rows, 18, sw)
    if tilt:
        m.rotate(g, "x", tilt)
    return m.move(g, x, y, z)


def tyres():
    """Worn car tyres with their tread: four on a heap and one leaning against it."""
    t = cm("yard_tyres_stack_a", 40, .4)

    def tyre(r=32, w=20, lugs=15):
        """Round the tread run blocks with black grooves between them, set at a slant; two more grooves run right round."""
        rows = [(.80, -.30), (.60, -.36), (.64, -.5), (.86, -.5), (.965, -.42), (1, -.30), (1, -.15), (1, -.08), (1, .08), (1, .15), (1, .30), (.965, .42), (.86, .5), (.64, .5), (.60, .36), (.80, .30)]
        part, fs = m.new_part(), []

        def at(k, i):
            q, h = rows[k]
            a = math.tau * ((i // 2 + (.26 if i % 2 else 0)) + .9 * abs(h)) / lugs
            return (r * q * math.sin(a), w * h, r * q * math.cos(a))

        for k in range(16):
            h = (k + 1) % 16
            for i in range(2 * lugs):
                j = (i + 1) % (2 * lugs)
                groove = k in (6, 8) or (i % 2 == 0 and 3 <= k <= 11)
                last = [at(k, i), at(k, j if j else 2 * lugs), at(h, j if j else 2 * lugs), at(h, i)]
                fs.append(m.Face(last, "black" if groove else "charcoal" if 3 <= k <= 11 else "rubber", 0.0 if groove or not 3 <= k <= 11 else .02, "main", True, part))
        return m.outward(fs)

    for i, (x, z) in enumerate(((0, 0), (2, -1), (-1.4, 1.6), (1, 1))):
        t.add(m.move(m.rotate(tyre(), "y", 17 * i), x, 10 + 19.9 * i, z))
    t.add(m.move(m.rotate(tyre(), "z", -61), 52.6, 30.9, 2))
    return metres(t)


def tyre_garden():
    """A tyre painted and planted with vegetables."""
    t = cm("yard_tyre_garden_a", 50, .3)
    for x, z, sw, crop in ((-38, 0, "yellow", "spinach"), (38, 6, "teal", "flowers"), (0, -56, "pink", "spinach")):
        t.add(_tyre(x, 11, z, 34, 22, sw=sw), m.lathe([(0, 2), (21, 2), (21, 17), (0, 19)], 14, "bark", at=(x, 0, z)))
        for i in range(7):
            a, r = i * 2.4, 5.4 * math.sqrt(i)
            px, pz = x + r * math.cos(a), z + r * math.sin(a)
            if crop == "spinach":
                for k in range(4):
                    b = k * 1.57 + i
                    t.add(tube([(px, 17, pz), (px + 3 * math.cos(b), 27, pz + 3 * math.sin(b)), (px + 9 * math.cos(b), 34, pz + 9 * math.sin(b))], [(1, .5), (3.6, .6), (1, .3)], ("leaf", "leaf_dark")[(i + k) % 2], 6, 3, helper=(math.cos(b), .3, math.sin(b))))
            else:
                t.add(m.tube((px, 17, pz), (px, 33, pz), .6, "leaf", segments=6), m.blob((px, 35, pz), (4.6, 3, 4.6), ("orange", "red", "sign_white")[i % 3], subdiv=1, smooth=True), m.blob((px, 37.4, pz), (1.6, 1, 1.6), "yellow", subdiv=1, smooth=True), _puff(px, 21, pz, 4.4, 4, "leaf", i))
    return metres(t)


def brick_stack():
    t = cm("yard_bricks_stack_a", 40, .3)
    rnd = random.Random(12)
    for k in range(7):
        turn = k % 2
        nx, nz = (4, 6) if not turn else (9, 3)
        w, d = (22.4, 14.4) if not turn else (10.2, 28.6)
        for i in range(nx):
            for j in range(nz):
                if k == 6 and (i + j) % 3 == 0:
                    continue
                x, z = (i - (nx - 1) / 2) * w, (j - (nz - 1) / 2) * d
                t.add(m.box(x - w / 2 + .4, x + w / 2 - .4, 7.4 * k, 7.4 * k + 7.4, z - d / 2 + .4, z + d / 2 - .4, ("brick", "brick_light", "brick", "brick_dark")[rnd.randrange(4)]))
    for x, z, a in ((64, 20, 30), (58, 44, -50), (72, 48, 80)):
        t.add(m.move(m.rotate(m.box(-11, 11, 0, 7.2, -5.2, 5.2, "brick"), "y", a), x, 0, z))
    return metres(t)


def cement_mixer():
    t = cm("yard_cement_mixer_a", 50, .4)
    drum = m.lathe([(16, 54), (18, 54), (34, 22), (34, -4), (16, -28), (0, -30), (0, -26), (14, -25), (31, -3), (31, 21)], 16, "orange", colours=["orange", "orange", "orange", "orange", "orange", "concrete", "concrete", "concrete", "concrete"])
    t.add(m.move(m.rotate(drum, "z", -38), 0, 92, 0), m.move(m.rotate(m.lathe([(33, -8), (37, -8), (37, 0), (33, 0)], 20, "charcoal"), "z", -38), 0, 92, 0))
    for z in (-42, 42):
        t.add(m.path_tube([(-44, 2, z), (-8, 92, z), (8, 92, z), (44, 14, z)], 3, "blue", sides=8, up=(0, 0, 1)), m.tube((0, 92, z), (0, 92, z * .8), 5, "charcoal", segments=10))
    t.add(m.tube((-44, 3, -42), (-44, 3, 42), 3, "blue", segments=8), m.tube((44, 14, -52), (44, 14, 52), 2.4, "steel", segments=8), m.tube((24, 54, -42), (24, 54, 42), 2.6, "blue", segments=8), m.box(-34, -8, 34, 62, -16, 16, "charcoal", bevel=2), m.tube((-26, 48, -42), (-26, 48, 42), 2.6, "blue", segments=8))
    for z in (-52, 52):
        t.add(m.lathe([(0, -4), (14, -4), (14, 4), (0, 4)], 14, "rubber", at=(44, 14, z), axis="z"), m.lathe([(0, -5), (6, -5), (6, 5), (0, 5)], 10, "yellow", at=(44, 14, z), axis="z"))
    t.add(_ring(0, 100, 50, 20, 1.6, "charcoal", "z", 18), m.tube((0, 92, 42), (0, 92, 52), 2.4, "steel", segments=8), m.tube((0, 82, 50), (0, 118, 50), 1.4, "charcoal", segments=6))
    return metres(t)


def scaffold():
    t = cm("yard_scaffold_a", 40, .6)
    for x in (-120, 120):
        for z in (-40, 40):
            t.add(m.tube((x, 0, z), (x, 420, z), 2.6, "galv", segments=8), m.box(x - 8, x + 8, 0, 1.6, z - 8, z + 8, "steel"), m.tube((x, 0, z), (x, 14, z), 3.8, "steel", segments=8))
            for y in (40, 200, 320, 410):                     # the clamps
                t.add(m.box(x - 4.6, x + 4.6, y - 4.4, y + 4.4, z - 4.6, z + 4.6, "galv_dark"))
        for y in (40, 200, 320, 410):
            t.add(m.tube((x, y, -44), (x, y, 44), 2.4, "galv", segments=8))
    for z in (-40, 40):
        for y in (40, 200, 320, 410):
            t.add(m.tube((-126, y, z), (126, y, z), 2.4, "galv", segments=8))
        t.add(m.tube((-120, 42, z), (120, 198, z), 2.2, "galv", segments=7))
    for i in range(4):
        t.add(m.box(-132, 132, 201.6, 206, -39 + 19.7 * i, -21 + 19.7 * i, "wood" if i % 2 else "sand"))
    t.add(m.box(-120, 120, 204, 222, -40, -36.6, "wood_dark"))
    foot, top = (0, 79), (346, 40.4)                          # the ladder: (height, depth), it rests on the rail at 3.2 m
    at = lambda y: foot[1] + (top[1] - foot[1]) * y / top[0]
    for x in (84, 108):
        t.add(m.tube((x, 0, at(0)), (x, 346, at(346)), 2, "yellow", segments=7))
    for i in range(12):
        y = 22 + 28 * i
        t.add(m.tube((84, y, at(y)), (108, y, at(y)), 1.6, "yellow", segments=6))
    t.add(m.lathe([(0, 205.6), (13, 205.6), (16, 232), (14.6, 232), (12, 218), (0, 218)], 14, "charcoal", at=(-70, 0, 6), colours=["charcoal"] * 4 + ["concrete"]), m.path_tube([(-70 + 15.4 * math.cos(math.pi * i / 16), 231 + 13 * math.sin(math.pi * i / 16), 6 + 5 * math.sin(math.pi * i / 16)) for i in range(17)], .6, "steel", sides=5))
    return metres(t)


def sand_heap():
    """Building sand, tipped off and already dug into, with the spade left standing."""
    t = cm("yard_sand_heap_a", 60, .3, .24)
    rnd = random.Random(6)
    ripple = [rnd.uniform(-1, 1) for _ in range(6)]
    reach = lambda a: 1 / math.sqrt((math.sin(a) / 72) ** 2 + (math.cos(a) / 65) ** 2) * (1 + .035 * sum(r * math.sin((k + 2) * a + k) for k, r in enumerate(ripple[:3])))
    bite = lambda a, q: max(0.0, math.cos((a - .55) * 1.7)) ** 2 * max(0.0, 1 - ((q - .62) / .34) ** 2) if abs(a - .55) < .92 else 0.0
    high = lambda a, q: 54 * _peak(q) * (1 + .05 * math.sin(3 * a + 1) * q) * (1 - .62 * bite(a, q)) + .5
    shade = lambda a, q: .03 - .11 * min(1.0, 1.4 * bite(a, q)) + rnd.uniform(-.012, .012)
    t.add(_mound(0, 0, 0, reach, high, "sand", 10, 36, shade))
    t.add(_mound(36, 0, 48, lambda a: 21 + 2 * math.sin(2 * a), lambda a, q: 10 * _peak(q) + .3, "sand", 4, 18, lambda a, q: -.10 + rnd.uniform(-.02, .02)))
    for i in range(12):                                       # clods that rolled down
        a = .55 + rnd.uniform(-1.5, 1.5)
        r, s = rnd.uniform(.80, .97) * reach(a), rnd.uniform(1.3, 2.8)
        t.add(m.blob((r * math.sin(a), high(a, r / reach(a)) + s * .3, r * math.cos(a)), (s, s * .8, s), "sand", subdiv=0, jitter=.2, seed=i))
    spade = m.prism([(-10.5, 31), (-12, 16), (-8.4, 5), (0, -2), (8.4, 5), (12, 16), (10.5, 31)], -.8, .8, "steel", axis="z", bevel=.3) + pair(m.box(2, 11, 30, 32.2, -1.6, 1.6, "steel", bevel=.5)) + m.tube((0, 20, 0), (0, 46, 0), 2.7, "steel", segments=9, r1=2.3)
    spade += m.tube((0, 40, 0), (0, 98, 0), 1.9, "wood", segments=9) + pair(m.path_tube([(0, 95, 0), (6, 102, 0), (6.4, 110, 0)], 1.3, "charcoal", sides=7, up=(0, 0, 1))) + m.tube((-7.4, 110, 0), (7.4, 110, 0), 1.9, "wood", segments=9)
    t.add(m.move(m.rotate(m.rotate(spade, "z", 13), "x", -7), 4, 30, -4))
    return metres(t)


def slide():
    t = cm("school_slide_a", 45, .5)
    bed = [(-40, 184), (-6, 178), (60, 132), (140, 72), (188, 42), (226, 34)]
    t.add(m.prism(bed + [(z, y - 5) for z, y in bed[::-1]], -26, 26, "yellow", axis="x"), pair(m.prism([(z, y + 18) for z, y in bed] + [(z, y - 6) for z, y in bed[::-1]], 25, 30, "red", axis="x")))
    t.add(m.box(-32, 32, 178, 184, -92, -36, "blue"), pair(m.tube((29, 0, -88), (29, 250, -88), 3, "blue", segments=9) + m.tube((29, 0, -40), (29, 250, -40), 3, "blue", segments=9) + m.tube((29, 248, -88), (29, 248, -40), 3, "blue", segments=9) + m.tube((29, 214, -88), (29, 214, -40), 2.4, "blue", segments=8)))
    t.add(pair(m.tube((24, 0, -152), (24, 182, -92), 3, "red", segments=9) + m.tube((26, 0, 200), (26, 38, 200), 3, "blue", segments=9) + m.tube((26, 0, 110), (26, 92, 110), 3, "blue", segments=9)))
    for i in range(7):
        q = (i + .6) / 7
        t.add(m.box(-23, 23, 182 * q - 2, 182 * q + 2, -152 + 60 * q - 7, -152 + 60 * q + 7, "yellow", bevel=.6))
    return metres(t)


def seesaw():
    t = cm("school_seesaw_a", 45, .4)
    beam = m.box(-150, 150, -5, 5, -8, 8, "red", bevel=1.4)
    for s in (-1, 1):
        beam += m.box(*sorted((s * 118, s * 150)), 4, 9, -13, 13, "yellow", bevel=1.4) + m.path_tube([(s * 104, 4, -7), (s * 104, 26, -9), (s * 104, 26, 9), (s * 104, 4, 7)], 1.8, "blue", sides=8, up=(1, 0, 0))
    t.add(m.move(m.rotate(beam, "z", 13), 0, 50, 0), m.tube((0, 48, -18), (0, 48, 18), 4, "steel", segments=10))
    for z in (-15, 15):
        t.add(_beam((-26, 1.75, z), (0, 52, z), 8, 8, "blue"), _beam((26, 1.75, z), (0, 52, z), 8, 8, "blue"))
    t.add(*[_tyre(s * 134, 6, 0, 22, 12) for s in (-1, 1)])
    return metres(t)


def merry_go_round():
    t = cm("school_merry_go_round_a", 45, .4)
    t.add(m.lathe([(0, 12), (120, 12), (122, 15), (120, 18), (0, 18)], 24, "yellow", colours=["charcoal", "red", "red", "yellow"]), m.lathe([(0, 0), (20, 0), (16, 13), (0, 13)], 14, "steel"), m.lathe([(0, 17), (12, 17), (9, 84), (0, 88)], 14, "blue"))
    for i in range(6):
        a = math.tau * i / 6
        c, s = math.cos(a), math.sin(a)
        t.add(m.path_tube([(8 * c, 74, 8 * s), (60 * c, 86, 60 * s), (104 * c, 82, 104 * s), (112 * c, 70, 112 * s), (113 * c, 17, 113 * s)], 2.4, ("red", "tank_green")[i % 2], sides=9, up=(-s, 0, c)))
        d = m.prism([(-4, 26), (4, 26), (12, 112), (-12, 112)], 17.4, 20.2, ("orange", "sky")[i % 2], axis="y")
        t.add(m.rotate(d, "y", 30 + 60 * i))
    return metres(t)


def sandpit():
    t = cm("school_sandpit_a", 45, .4, .26)
    rnd = random.Random(2)
    for a in range(4):                                        # the frame, and a board to sit on over every corner
        t.add(m.rotate(m.box(-126, 110.4, 0, 24, 110, 126, "wood", bevel=.9), "y", 90 * a), m.rotate(m.prism([(-125, 125), (-125, 78), (-78, 125)], 23, 27.4, "wood", axis="y", bevel=.6, tone=.05), "y", 90 * a))
    n = 14                                                    # the sand: never quite level, and one big heap in it
    def level(x, z):
        d = math.hypot(x + 40, (z + 34) * 1.05) / 46
        return 13 + 1.6 * math.sin(x * .05 + 1) * math.cos(z * .045) + (24 * _peak(d) if d < 1 else 0) - (4 * max(0, 1 - math.hypot(x - 6, z + 2) / 20))
    at = lambda i: -112 + 224 * i / n
    t.add(_sheet([[(at(j), level(at(j), at(i)), at(i)) for j in range(n + 1)] for i in range(n + 1)], lambda p: (p[0], 0.0, p[2]), "sand", tone=.05))
    t.add(m.lathe([(0, 11), (11, 11), (14, 35), (15, 35), (15, 36.6), (13, 36.6), (10.4, 18), (0, 18)], 14, "red", at=(34, 0, 20)), m.path_tube([(34 + 14 * math.cos(math.pi * i / 16), 34.4 + 13 * math.sin(math.pi * i / 16), 20 + 4 * math.sin(math.pi * i / 16)) for i in range(17)], .8, "yellow", sides=6))
    spade = m.prism([(-4, -14), (4, -14), (4.6, -4), (2, 0), (-2, 0), (-4.6, -4)], -.7, .9, "blue", axis="y", bevel=.3) + m.tube((0, .4, -2), (0, 1.8, 14), 1.3, "blue", segments=8) + m.tube((-4, 1.8, 14), (4, 1.8, 14), 1.4, "blue", segments=8)
    t.add(m.move(m.rotate(m.rotate(spade, "x", -4), "y", 50), 2, 14.2, 56))
    for x, z in ((70, -50), (50, -74), (84, -80)):            # sand cakes turned out of the bucket
        t.add(m.lathe([(0, 10), (13, 10), (10, 27), (0, 27)], 14, "sand", at=(x, 0, z)))
    t.add(m.tube((70, 26, -50), (70, 42, -50), .5, "wood", segments=5), m.prism([(70, 42), (79, 38.6), (70, 35)], -50.4, -49.6, "red", axis="z"))
    return metres(t)


def fountain():
    """Two bowls over a basin. The water stands in the bowls and runs over their rims."""
    t = cm("street_fountain_a", 50, .7, .28)
    rnd = random.Random(3)
    t.add(m.lathe([(0, 0), (170, 0), (170, 12), (150, 14), (150, 52), (158, 54), (158, 62), (136, 62), (134, 24), (0, 24)], 32, "concrete"), m.lathe([(0, 22), (135, 22), (135, 48), (0, 48)], 32, "sky", tone=.08))
    t.add(m.lathe([(0, 20), (30, 20), (30, 52), (18, 60), (14, 90), (15, 120), (26, 130), (62, 140), (78, 152), (80, 157), (77, 159), (72, 156), (44, 144), (0, 142)], 28, "concrete"), m.lathe([(0, 145), (46, 145.4), (70.5, 154), (0, 154)], 28, "sky", tone=.08))
    t.add(m.lathe([(0, 140), (12, 140), (13, 158), (8, 166), (7, 188), (12, 196), (30, 202), (38, 209), (39, 212), (36, 213), (32, 209), (14, 203), (0, 203)], 24, "concrete"), m.lathe([(0, 204), (15, 204), (32.6, 210), (0, 210)], 24, "sky", tone=.08), m.lathe([(0, 203), (3, 203), (2, 214), (0, 214)], 9, "charcoal", exact=True))
    fall = lambda r0, r1, y0, peak, y1, n=6: [(r0 + (r1 - r0) * s, y0 + up * s - (up + y0 - y1) * s * s) for up in [2 * peak + 2 * math.sqrt(peak * (peak + y0 - y1))] for s in [i / n for i in range(n + 1)]]

    def stream(a, path, r0, r1):
        pts = [(r * math.sin(a), y, r * math.cos(a)) for r, y in path]
        n = len(pts) - 1
        g = tube(pts, [(.7 * r0, 1.5 * (r0 + (r1 - r0) * i / n)) for i in range(n + 1)], "sky", 5, 1, helper=(math.cos(a), 0, -math.sin(a)))
        for f in g:                                           # water, not a pipe: flat, and light on its dark side too
            f.tone = .16
        t.add(g)
        x, y, z = pts[-1]
        t.add(m.lathe([(0, -1), (3 * r1, -1), (1.8 * r1, 1.4), (0, 2)], 9, "sign_white", at=(x, y, z), exact=True))

    for i in range(10):
        stream(math.tau * i / 10, fall(74, 104 + rnd.uniform(-5, 5), 157.4, 1.5, 48), 1.9, 3.0)
    for i in range(8):
        stream(math.tau * (i + .5) / 8, fall(1.6, 60, 212, 26, 154, 7), 1.2, 1.9)
    return metres(t)


def picnic():
    t = cm("street_picnic_table_a", 40, .5)
    for i in range(5):
        z = -38 + 15.4 * i
        bolts = [("galv_dark", [m.ngon(x + 4, z + 7, 1, 8)]) for x in (-62, 62)]
        t.add(m.prism(m.rect(-90, z, 90, z + 14), 72, 76, "wood", axis="y", bevel=.55,
                      tone=.04 * (i % 3 - 1), paint_hi=dict(regions=bolts)))
    for s in (-1, 1):
        for i in range(2):
            z = s * (62 + 15 * i)
            t.add(m.box(-90, 90, 42, 46, z - 6.6, z + 6.6, "wood", bevel=.55, tone=.05 * i))
        for x in (-62, 62):
            leg = [(s * z, y) for z, y in ((61, 0), (71, 0), (27, 73), (17, 73))]
            t.add(m.prism(leg, x - 2.5, x + 2.5, "wood_dark", axis="x", bevel=.4))
    for x in (-62, 62):
        t.add(m.box(x - 7, x - 2, 34, 43, -84, 84, "wood_dark"), m.box(x + 2, x + 7, 63, 73, -37, 37, "wood_dark"))
        # Knee braces run up from each seat bearer to the middle of the top.
        t.add(_beam((x - 4, 41, 0), (.24 * x, 73, 0), 6, 5, "wood_dark"))
        for side in (-1, 1):
            for y, z, start, stop in ((39, 43, -8, -6), (68, 26, 6, 8)):
                t.add(m.tube((x + start, y, side * z), (x + stop, y, side * z), 1.65, "steel", segments=6, exact=True))
    # A rolled lip, with a little of the inside showing between the fruit.
    t.add(m.lathe([(0, 75.6), (11, 75.6), (18, 80), (20, 84), (18.6, 84), (16, 81), (10, 78), (0, 78)],
                  18, "teal", at=(-20, 0, 0), exact=True))
    for i, sw in enumerate(("red", "orange", "lime", "red", "orange")):
        x, z = -20 + 9.3 * math.cos(i * math.tau / 5), 9.3 * math.sin(i * math.tau / 5)
        t.add(m.blob((x, 82.7, z), (5.7, 5, 5.7), sw, smooth=True))
        if sw != "orange":
            t.add(m.bar((x, 86, z), (x + 1, 89, z), .55, "wood_dark"))
    t.add(m.blob((-20, 87, 0), (5.6, 5.2, 5.6), "lime", smooth=True))
    return metres(t)


def park_bench():
    """Wooden slats on two iron sides, each side one flowing line: leg, seat, back, and an arm rest that curls."""
    t = cm("street_bench_iron_a", 50, .4)
    line = lambda x, pts: [(x, y, z) for z, y in pts]
    soft = lambda pts, k=3: [p[:2] for p in curve([(a, b, 0) for a, b in pts], [1] * len(pts), k)[0]]
    back = soft([(-31, 0), (-25, 14), (-19, 30), (-18, 44), (-22, 62), (-31, 92)])
    front = soft([(30, 0), (25, 13), (23, 28), (24.6, 44), (26, 56), (22, 65), (12, 68), (-6, 67), (-23.4, 64)])
    for x in (-66, 66):
        t.add(m.path_tube(line(x, back), 2.5, "charcoal", sides=8, up=(1, 0, 0)), m.path_tube(line(x, front), 2.3, "charcoal", sides=8, up=(1, 0, 0)))
        t.add(m.path_tube(line(x, soft([(-18.6, 42), (-8, 40), (6, 40.6), (24.4, 43)])), 2.2, "charcoal", sides=8, up=(1, 0, 0)), _ring(x, 29.6, 2.5, 9, 1.3, "charcoal", "x", 18, 6), m.tube((x, 27, -20.6), (x, 28.6, -6), 1.4, "charcoal", segments=7), m.tube((x, 28.6, 11), (x, 27, 23.4), 1.4, "charcoal", segments=7))
        t.add(m.box(x - 5, x + 5, 0, 1.6, -35, -27, "charcoal", bevel=.4), m.box(x - 5, x + 5, 0, 1.6, 26, 34, "charcoal", bevel=.4))
    for i, (z, y) in enumerate(((-11, 41.8), (0.4, 41.9), (11.6, 43.1), (22.4, 44.8))):
        t.add(m.move(m.rotate(m.box(-80, 80, 0, 3.4, -4.8, 4.8, "wood", bevel=.7, tone=(.03, -.02)[i % 2]), "x", (3, -2, -7, -3)[i]), 0, y, z))
    for i, (z, y) in enumerate(((-19, 57), (-22.6, 70), (-26.6, 83))):
        t.add(m.move(m.rotate(m.box(-80, 80, -5, 5, 0, 3.2, "wood", bevel=.7, tone=(-.02, .03)[i % 2]), "x", (-13, -17, -18)[i]), 0, y, z))
    return metres(t)


def bin_recycle():
    """Three bins, each with a picture of what goes in: paper, tins, glass."""
    t = cm("street_bins_recycling_a", 40, .4)
    for x, sw in ((-62, "blue"), (0, "yellow"), (62, "tank_green")):
        art = [("sign_white", [m.rect(x - 17, 50, x + 17, 90)])] + [("sign_white", [ring]) for ring in _loop(x, 25, 16, 2.1)]
        if x < 0:                                             # a page with its corner turned and lines on it
            art += [("charcoal", [[(x - 10, 55), (x + 10, 55), (x + 10, 78), (x + 3, 85), (x - 10, 85)]])] + [("sign_white", [m.rect(x - 7, y, x + (7 if y < 76 else 0), y + 2)]) for y in (59, 64.5, 70, 77)]
        elif x == 0:                                          # a tin
            art += [("charcoal", [[(-8, 57), (-6, 55), (6, 55), (8, 57), (8, 82), (6, 85), (-6, 85), (-8, 82)]]), ("sign_white", [m.rect(-8, 80, 8, 81.4)]), ("red", [m.rect(-8, 62, 8, 74)])]
        else:                                                 # a bottle
            art += [("charcoal", [[(x - 7, 53), (x + 7, 53), (x + 7, 70), (x + 2.8, 77), (x + 2.8, 87), (x - 2.8, 87), (x - 2.8, 77), (x - 7, 70)]]), ("lime", [m.rect(x - 7, 58, x + 7, 67)])]
        t.add(m.prism([(x - 24, 3), (x + 24, 3), (x + 28, 100), (x - 28, 100)], -24, 24, sw, axis="z", bevel=2, paint_hi=dict(regions=art)))
        t.add(m.box(x - 30, x + 30, 99, 106, -27, 27, sw, bevel=2), m.prism([(-26, 105), (25, 105), (21, 112), (10, 116), (-18, 116), (-26, 112)], x - 28, x + 28, sw, axis="x", bevel=2.4))
        mouth = m.box(-15, 15, -2.4, 2.4, -1, 1, "black", bevel=.6) if x < 0 else m.lathe([(0, -1), (5.6, -1), (5.6, 1), (0, 1)], 14, "black", axis="z")
        t.add(m.box(x - 17, x + 17, 100, 114.6, 14, 28.6, "charcoal", bevel=1.4), m.move(mouth, x, 107.3, 28.8))
        # behind: the hinge of the lid, two stiffening ribs, a grip and the hook-on bar
        t.add(*[m.tube((x + s * 18 - 5, 106, -27), (x + s * 18 + 5, 106, -27), 2.4, "charcoal", segments=9) for s in (-1, 1)], *[m.box(x + s * 14 - 2, x + s * 14 + 2, 10, 90, -27, -23, sw, bevel=.8) for s in (-1, 1)])
        t.add(m.path_tube([(x - 11, 84, -23), (x - 11, 84, -29), (x + 11, 84, -29), (x + 11, 84, -23)], 1.5, "charcoal", sides=7, up=(0, 1, 0)), m.box(x - 10, x + 10, 12, 34, -26.4, -23, "charcoal", bevel=.8))
    t.add(m.box(-96, 96, 0, 4, -30, 30, "charcoal", bevel=.8))
    return metres(t)


def sandbag_wall():
    """Filled bags laid like bricks: each sags over the two below it and ends in a tied neck."""
    t = cm("yard_sandbags_a", 60, .3)
    rnd = random.Random(3)

    def bag(sw, tone):
        rows = ((-25, 7, 4, 7.6), (-23, 11.4, 10.6, 7), (-15, 14.6, 16, 7), (0, 15.4, 17.6, 7), (14, 14.4, 15.6, 7), (20, 10.4, 10.6, 7.4), (22.6, 3, 4.6, 8), (24.4, 2.4, 3.8, 8.4), (27, 5, 6.4, 8))
        part, fs, ring = m.new_part(), [], []
        for k, (x, w, h, mid) in enumerate(rows):
            out = 0 if k < 6 else (3, 5, 9)[k - 6]            # the neck flops to the front
            ring.append([(x, max(0, mid + (.6 if s > 0 else .42) * h * (abs(s) ** (1 if s > 0 else .6)) * (1 if s > 0 else -1)), out + w * (1 if c > 0 else -1) * abs(c) ** .75) for c, s in [(math.cos(math.tau * i / 10 + .3), math.sin(math.tau * i / 10 + .3)) for i in range(10)]])
        for k in range(len(rows) - 1):
            for i in range(10):
                j = (i + 1) % 10
                fs.append(m.Face([ring[k][i], ring[k][j], ring[k + 1][j], ring[k + 1][i]], "wood_dark" if k == 6 else sw, tone, "main", True, part))
        fs += [m.Face(ring[0][::-1], sw, tone, "main", True, part), m.Face(ring[-1], sw, tone, "main", True, part)]
        return m.outward(fs)

    for k in range(4):
        n = 5 - k % 2
        for i in range(n):
            g = bag("sand" if rnd.random() < .72 else "mortar", rnd.uniform(-.07, .05))
            if i < n / 2 - 1:
                g = m.move(m.mirror_x(g), 0, 0, 0)
            m.rotate(m.rotate(g, "z", rnd.uniform(-2.4, 2.4)), "y", rnd.uniform(-5, 5))
            t.add(m.move(g, (i - (n - 1) / 2) * 45.4, 14.6 * k, rnd.uniform(-1.2, 1.2)))
    for f in t.nodes[t.name]:
        f.pts = [(x, max(0.0, y), z) for x, y, z in f.pts]
    return metres(t)


def jerrycan():
    t = cm("yard_jerrycans_a", 50, .3)
    for x, z, sw, a in ((-22, 0, "yellow", 6), (12, 4, "sky", -12), (44, -4, "sign_white", 20)):
        body = [(-14, 0), (14, 0), (14, 29), (10, 32), (-3, 33), (-6, 36), (-12, 36), (-14, 31)]
        g = m.prism(body, -9, 9, sw, bevel=1.9)
        g += m.path_tube([(-7, 34, 0), (-2, 39.5, 0), (9, 39.5, 0), (12, 29, 0)], 2.1, sw, sides=8, up=(0, 0, 1))
        g += m.lathe([(0, 35), (3, 35), (3, 38), (3.9, 38), (3.9, 39), (3.6, 39.4),
                      (3.6, 41.5), (3, 42), (0, 42)], 12, "red", at=(-9, 0, 0), exact=True, colours=[sw, sw, "red"])
        # Pressed crosses on both broad faces and stacking rails at the foot.
        cross = [(-10, 6), (-7, 6), (0, 13), (7, 6), (10, 6), (10, 9), (3, 16), (10, 23),
                 (10, 26), (7, 26), (0, 19), (-7, 26), (-10, 26), (-10, 23), (-3, 16), (-10, 9)]
        for s in (-1, 1):
            g += m.prism(cross, *sorted((s * 8, s * 10)), sw, bevel=.42, tone=.075)
            g += m.box(-12, 12, 2, 4, *sorted((s * 8, s * 9.8)), sw, tone=-.07)
        t.add(m.move(m.rotate(g, "y", a), x, 0, z))
    return metres(t)


def water_trough():
    t = cm("farm_trough_water_a", 45, .4)
    t.add(m.prism([(-34, 5), (34, 5), (40, 45), (-40, 45)], -100, 100, "concrete", axis="x", bevel=2))
    for x in (-74, 74):
        t.add(m.box(x - 12, x + 12, 0, 8, -39, 39, "concrete_dark", bevel=1.5))
    # A single cast lip, with stiffening ribs following the rake of the sides.
    lip = m.frame(-94, 94, -33, 33, -52, -42, 9, "concrete", tone=.08)
    t.add(m.rotate(lip, "x", 90))
    for x in (-74, 0, 74):
        rib = m.prism([(32, 7), (36, 7), (42, 43), (37, 43)], x - 5, x + 5, "concrete", axis="x", bevel=1)
        t.add(rib, m.rotate(m.copy(rib), "y", 180))
    glints = [m.rect(x, z, x + w, z + 1.4) for x, z, w in [(-80, -20, 33), (-56, -15, 15), (-18, 16, 42), (14, 11, 18)]]
    t.add(m.prism(m.rect(-95, -34, 95, 34), 43, 47.5, "sky", axis="y", paint_hi=dict(regions=[("glass", [g]) for g in glints])))
    # The riser is strapped to the end. A handwheel works the valve.
    t.add(m.path_tube([(106, 0, 0), (106, 72, 0), (82, 72, 0), (82, 65, 0)], 2.2, "galv", sides=8, up=(0, 0, 1)))
    for y in (12, 36):
        t.add(m.box(98, 108.8, y, y + 4, -6, 6, "galv_dark", bevel=.8))
    t.add(m.lathe([(0, 65), (4, 66), (5, 71), (4, 76), (2, 78), (1.5, 86), (0, 86)], 12, "galv_dark", at=(106, 0, 0)),
          _ring(106, 85, 0, 8, 1.4, "blue", "y", 16),
          m.tube((98, 85, 0), (114, 85, 0), 1.1, "blue"), m.tube((106, 85, -8), (106, 85, 8), 1.1, "blue"),
          m.lathe([(0, 66), (3, 66), (3, 61), (1.8, 61), (1.8, 64), (0, 64)], 10, "galv_dark", at=(82, 0, 0)))
    return metres(t)


def hay_bales():
    """Three square bales tied with twine in front of a round one, all of the same straw: rough, layered, with stalks out."""
    t = cm("farm_hay_bales_a", 40, .4)
    rnd = random.Random(5)
    straw = ("bread", "cream", "ochre", "cream", "bread", "thatch")
    wisp = lambda: ("sand",) * 12 + ("bread",)
    stalk = lambda p, q, sw: m.tube(p, q, .6, sw, segments=3, exact=True, smooth=False)

    def bale():
        """Bands of straw run round a block, thinner where the twine bites; every patch has a tone of its own."""
        edge = [(z, h) for h, z in ((h, 23) for h in (1, 8, 15, 22, 29, 36))] + [(21.6, 41), (11, 41.8), (0, 41.8), (-11, 41.8), (-21.6, 41)] + [(-23, h) for h in (36, 29, 22, 15, 8, 1)] + [(-20, 0), (20, 0)]
        n, part, fs, rows = len(edge), m.new_part(), [], []
        for x, k in ((-44, 0), (-45, .55), (-43.4, .94), (-32, 1.02), (-20, .955), (-7, 1.02), (7, 1.02), (20, .955), (32, 1.02), (43.4, .94), (45, .55), (44, 0)):
            j = lambda: rnd.uniform(-.7, .7) if k > .9 else rnd.uniform(-.4, .4)
            rows.append([(x + 1.6 * j(), 20.9 + (h - 20.9) * k + (j() if 1 < h else 0), z * k + j()) for z, h in edge] if k else [(x, 20.9, 0)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j, sw, tone = (i + 1) % n, rnd.choice(wisp()), rnd.uniform(-.11, .07)
                quad = [a[0], b[i], b[j]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]]
                fs.append(m.Face(quad if len(a) > 1 else quad[::-1], sw, tone, "main", False, part))
        return m.outward(fs)

    for x, y, z, a in ((-48, 0, 0, 0), (48, 0, 4, 4), (0, 40.6, 2, -8)):
        g = bale()
        for i in range(18):                                   # stalks that stick out, most of them along the edges
            u, v, dx, dv, s = rnd.uniform(-40, 40), rnd.uniform(-20, 20), rnd.uniform(-7, 7), rnd.uniform(-2, 2), rnd.choice((-1, 1))
            g += [lambda: stalk((u, 39.6, s * 21), (u + dx, 43.4 + dv * .4, s * 24.6), straw[i % 6]), lambda: stalk((u, 20 + v * .8, s * 21.4), (u + dx, 20 + v + dv, s * 26), straw[i % 6]),
                  lambda: stalk((s * 42, 20 + v * .7, v * .7), (s * 47.6, 20 + v * .8 + dv, v * .7 + dx), straw[i % 6])][i % 3]()
        for s in (-20, 20):
            g += m.path_tube([(s, .8, 0), (s, .8, -22.6), (s, 41, -22.6), (s, 41, 22.6), (s, .8, 22.6), (s, .8, .01)], .9, "orange", sides=4, up=(1, 0, 0))
        t.add(m.move(m.rotate(g, "y", a), x, y, z))
    end = [(0, 52), (14, 52), (15, 50.4), (30, 50.6), (31, 52.4), (45, 52), (46, 50.6), (61, 49.6)]
    side = [(65 + rnd.uniform(-.2, .8), 45 - 11.25 * i) for i in range(9)]
    row = [(r, -h) for r, h in end] + [(r, h) for r, h in side[::-1]] + [(r, h) for r, h in end[::-1]]
    roll = m.lathe(row, 28, "sand", at=(10, 65.4, -100), axis="x", smooth=False)
    for i, f in enumerate(roll):                              # the ends are coiled: light and dark rings
        k = min(range(8), key=lambda q: abs(end[q][0] + 5 - math.hypot(m.centroid(f.pts)[1] - 65.4, m.centroid(f.pts)[2] + 100)))
        flat = abs(m.norm(m.newell(f.pts))[0]) > .7
        f.sw, f.tone = "sand", rnd.uniform(-.07, .05) if not flat else (.05, .05, .05, -.09, -.09, .05, .05, -.05)[k] + rnd.uniform(-.03, .03)
    t.add(roll)
    for i in range(56):
        a, x, b = rnd.uniform(0, math.tau), rnd.uniform(-42, 42), rnd.uniform(-.17, .17)
        t.add(stalk((10 + x, 65.4 + 63.6 * math.cos(a), -100 + 63.6 * math.sin(a)), (10 + x + rnd.uniform(-7, 7), 65.4 + (66.4 if i % 4 else 68.6) * math.cos(a + b), -100 + (66.4 if i % 4 else 68.6) * math.sin(a + b)), straw[i % 6]))
    for f in t.nodes[t.name]:
        f.pts = [(x, max(0.0, y), z) for x, y, z in f.pts]
    return metres(t)


def plough():
    t = cm("farm_plough_a", 50, .4)
    t.add(m.path_tube([(0, 44, 90), (0, 46, 30), (0, 40, -10), (0, 28, -30)], 4, "red", sides=9, up=(1, 0, 0)), m.box(-3, 3, 4, 42, -22, -6, "steel", bevel=1))
    share = tube([(-2, 3, 30), (4, 8, 6), (15, 20, -22), (26, 32, -44)], [(3, 2), (13, 2), (17, 2), (12, 1.4)], "steel", 10, 4, helper=(1, .5, 0))
    t.add(share, m.box(-4, 1, 0, 6, -44, 22, "charcoal", bevel=1))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 2, 32, -20), (s * 14, 56, -70), (s * 24, 82, -122), (s * 25, 86, -140)], 2.4, "wood", sides=8))
        t.add(m.tube((s * .7, 5, -36), (s * 17, 64, -86), 1.4, "red"),
              m.tube((s * 23.9, 81.6, -121), (s * 25.1, 86.2, -141), 3.3, "wood_dark", segments=10))
    t.add(m.tube((-14, 54, -66), (14, 54, -66), 1.8, "steel", segments=8),
          m.tube((-4, 34, -17), (4, 34, -17), 2.5, "charcoal", segments=8))
    # Open iron depth wheel, fork, hub and draw eye.
    t.add(m.lathe([(14, -3), (16.5, -3), (17, -2), (17, 2), (16.5, 3), (14, 3)],
                  20, "charcoal", at=(0, 17, 78), axis="x", exact=True),
          m.tube((-4.4, 17, 78), (4.4, 17, 78), 4, "steel", segments=10),
          pair(m.prism([(73, 48), (83, 48), (82, 15), (78, 12), (74, 15)], 3.5, 6, "red", axis="x")),
          m.tube((-7.5, 17, 78), (7.5, 17, 78), 2, "steel", segments=8),
          _ring(0, 44, 95, 5, 1.4, "steel", "x", 12))
    for i in range(8):
        a = i * math.pi / 4
        t.add(m.tube((0, 17 + 3 * math.sin(a), 78 + 3 * math.cos(a)),
                     (0, 17 + 15 * math.sin(a), 78 + 15 * math.cos(a)), 1.2, "red", segments=4))
    return metres(t)


def beehive():
    t = cm("farm_beehives_a", 45, .4)
    for x, z, sw in ((-40, 0, "sign_white"), (40, 10, "yellow")):
        for y, h, colour in ((24, 24, sw), (48, 24, "sky" if x < 0 else "orange"), (72, 15, sw)):
            # Shaded finger holds cut into the end grain.
            mid = y + h * .55
            grip = [(x + u, mid + v) for u, v in [(-9, 2), (9, 2), (7, -1), (4, -2), (-4, -2), (-7, -1)]]
            paint = dict(regions=[("wood_dark", [grip])])
            t.add(m.prism(m.rect(x - 24, y, x + 24, y + h), z - 20, z + 20, colour,
                          bevel=.85, paint_hi=paint, paint_lo=paint, smooth=False))
            for dx in (-24, 24):
                t.add(m.box(x + dx - 1.5, x + dx + 1.5, mid, mid + 3, z - 10, z + 10, colour, tone=-.11))
        t.add(m.box(x - 26, x + 26, 86, 90, z - 22, z + 22, "wood_dark"),
              m.box(x - 27, x + 27, 89, 93, z - 23, z + 23, "galv", bevel=1),
              m.box(x - 25, x + 25, 19, 24.3, z - 22, z + 21, "wood", bevel=.8),
              m.box(x - 16, x + 16, 24, 27, z + 19, z + 21.5, "black"),
              m.prism([(z + 19, 24.5), (z + 30, 23), (z + 30, 21), (z + 19, 22)], x - 19, x + 19, "wood", axis="x", tone=.15))
        for dx in (-17, 17):
            t.add(m.box(x + dx - 1, x + dx + 1, 92, 93.7, z - 21, z + 21, "galv", bevel=.4))
        for dx in (-21, 21):
            t.add(m.box(x + dx - 2, x + dx + 2, 10, 16, z - 15, z + 15, "wood_dark", tone=.12))
            for dz in (-17, 17):
                t.add(m.box(x + dx - 3, x + dx + 3, 0, 20, z + dz - 3, z + dz + 3, "wood_dark", bevel=.45))
    return metres(t)


def farm_gate():
    t = cm("farm_gate_a", 40, .5)
    for x in (-160, 160):
        profile = [(0, 0), (9, 0), (9, 12), (9.6, 12), (9.6, 16), (9, 16),
                   (9, 133), (9.6, 133), (9.6, 137), (9, 137), (9, 147), (7, 150), (0, 150)]
        t.add(m.lathe(profile, 14, "bark", at=(x, 0, 0), exact=True, smooth=False,
                      colours=["bark"] * 2 + ["galv_dark"] * 3 + ["bark"] + ["galv_dark"] * 3 + ["bark", "wood_dark", "wood"]))
    for y in (24, 48, 72, 96, 120):
        t.add(m.tube((-146, y, 0), (146, y, 0), 2.6, "galv", segments=8))
    for x in (-146, 146):
        t.add(m.tube((x, 22, 0), (x, 122, 0), 3, "galv", segments=8))
    t.add(m.tube((-146, 24, 0), (0, 120, 0), 2.2, "galv", segments=7), m.tube((0, 120, 0), (0, 24, 0), 2.2, "galv", segments=7))
    t.add(m.tube((0, 120, 0), (146, 24, 0), 2.2, "galv", segments=7))
    # Strap hinges and two pintles on the left post.
    for y in (24, 120):
        t.add(m.tube((-159, y, 0), (-144, y, 0), 3, "steel", segments=8),
              m.tube((-148, y - 7, 0), (-148, y + 7, 0), 3.8, "galv_dark", segments=8),
              m.box(-146, -120, y - 4, y + 4, -3.3, 3.3, "galv_dark", bevel=.7))
        for x in (-139, -125):
            t.add(m.tube((x, y, -4.6), (x, y, 4.6), 1.6, "steel", segments=6, exact=True))
    # A slide bolt runs through two guides and into the keeper.
    for x in (121, 141, 156):
        t.add(m.box(x - 3, x + 3, 91, 101, 0, 8, "galv_dark", bevel=.6))
    t.add(m.path_tube([(113, 108, 5), (113, 96, 5), (161, 96, 5)], 1.9, "steel", sides=8, up=(0, 0, 1)))
    t.add(m.box(-30, 30, 74, 106, 1, 4.8, "sign_white", bevel=.6))
    for x in (-24, 24):
        t.add(m.tube((x, 96, -3.6), (x, 96, 6), 1.5, "galv_dark", segments=6, exact=True))
    return metres(t)


def tent():
    """A ridge tent with its door tied open: poles, guy ropes and pegs, a window at the back, and a fire in front."""
    t = cm("yard_tent_camping_a", 40, .5)
    half = [(124, .6), (92, 34), (60, 68), (28, 105)]
    zs = (-124, -64, 0, 60, 112)
    rows = [[(x, y - s, z) for x, y in half] + [(0, 141 - .6 * s, z)] + [(-x, y - s, z) for x, y in half[::-1]] for z, s in zip(zs, (0, 1.6, 2.2, 1.6, 0))]
    t.add(_sheet(rows, lambda p: (p[0] * .985, max(0.0, p[1] - 1.8), p[2]), "tank_green", colour=lambda i, j: "tank_rib" if j in (0, 7) else "tank_green"))
    t.add(m.box(-114, 114, 0, 1.4, -116, 104, "navy"))
    for s in (-1, 1):
        t.add(m.prism([(s * 50, 1), (s * 115, 1), (s * 57, 60), (0, 131), (0, 112)], 101, 103, "orange", axis="z"))
        t.add(m.tube((s * 5, 108, 105.4), (s * 52, 6, 105.4), 4.4, "yellow", segments=9, r1=5.4), *[_ring(s * (5 + 47 * q), 108 - 102 * q, 105.4, 5.2 + .6 * q, .8, "charcoal", "y", 12, 5) for q in (.35, .75)])
    glass = [("sign_white", [[(-27, 48), (27, 48), (18, 86), (-18, 86)]]), ("charcoal", [[(-22, 52), (22, 52), (14.4, 82), (-14.4, 82)]]), ("sign_white", [m.rect(-1.2, 52.2, 1.2, 81.8)]), ("yellow", [m.rect(-106, 1.6, 106, 7)])]
    t.add(m.prism([(-115, 1), (115, 1), (57, 63), (0, 134), (-57, 63)], -115, -113, "orange", axis="z", paint_lo=dict(regions=glass)))
    # inside: two sleeping bags with their pillows
    for x, sw in ((-34, "blue"), (34, "maroon")):
        t.add(m.box(x - 25, x + 25, 1, 13, -96, 66, sw, bevel=5), m.box(x - 19, x + 19, 9, 20, -106, -78, "cream", bevel=4))
    t.add(*[m.tube((0, 0, z), (0, 146, z), 1.7, "steel", segments=9) for z in (-119, 108)], m.tube((0, 135.6, -120), (0, 135.6, 109), 1.6, "steel", segments=8))
    ropes = [((0, 144, 108), (s * 52, 158)) for s in (-1, 1)] + [((0, 144, -119), (s * 52, -148)) for s in (-1, 1)] + [((s * 118, 8, z), (s * 160, z * 1.06)) for s in (-1, 1) for z in (-116, -4, 104)]
    for p, (x, z) in ropes:
        t.add(m.tube(p, (x, 2.6, z), .7, "cream", segments=5), m.tube((x - (1.6 if x > 0 else -1.6), 0, z), (x + (2.4 if x > 0 else -2.4), 7, z * 1.004), 1.1, "steel", segments=6))
    # the fire: a ring of stones, crossed logs and tongues of flame
    rnd, cx, cz = random.Random(7), 92, 192
    t.add(m.lathe([(0, 0), (19, 0), (17, 2), (0, 2.6)], 14, "charcoal", at=(cx, 0, cz)))
    for i in range(10):
        a = math.tau * i / 10
        t.add(m.blob((cx + 20 * math.cos(a), 3, cz + 20 * math.sin(a)), (6 + rnd.uniform(-.7, .9), 5 + rnd.uniform(-1, 1), 6), ("ash", "concrete_dark")[i % 2], subdiv=1, jitter=.1, seed=i, smooth=True))
    for i in range(5):
        a = math.tau * i / 5 + .3
        t.add(m.tube((cx + 15 * math.cos(a), 4, cz + 15 * math.sin(a)), (cx - 4 * math.cos(a), 17, cz - 4 * math.sin(a)), 2.7, "wood_dark", segments=8, r1=2.2))
    for x, z, h, w, sw, b in ((0, 0, 37, 7, "ember", 3), (6, 3, 25, 5, "lamp_amber", -3), (-6, 3, 27, 5, "lamp_amber", 3), (1, 7, 20, 4.6, "yellow", 2), (0, -7, 27, 5, "ember", -4), (8, -4, 17, 4, "yellow", -2)):
        t.add(tube([(cx + x, 2, cz + z), (cx + x, 2 + h * .32, cz + z), (cx + x + b, 2 + h * .68, cz + z), (cx + x + b * .3, 2 + h, cz + z)], [w * .6, w, w * .5, .3], sw, 8, 3))
    for f in t.nodes[t.name]:
        f.pts = [(x, max(0.0, y), z) for x, y, z in f.pts]
    return metres(t)


def cooler_chairs():
    t = cm("yard_camp_chairs_a", 45, .4)
    for x, a, sw in ((-62, 20, "blue"), (62, -20, "red")):
        g = m.box(-24, 24, 42, 45, -20, 22, sw, bevel=1) + m.move(m.rotate(m.box(-24, 24, 0, 48, -1.5, 1.5, sw, bevel=1), "x", -14), 0, 44, -20)
        for s in (-1, 1):
            g += m.tube((s * 25, 0.8, 22), (s * 25, 92, -33), 1.5, "steel", segments=8) + m.tube((s * 27, 0.9, -24), (s * 27, 62, 24), 1.5, "steel", segments=8) + m.box(s * 27 - 3, s * 27 + 3, 60, 63, -22, 26, "charcoal", bevel=.8)
        t.add(m.rotate(m.move(g, x, 0, 0), "y", a, about=(x, 0, 0)))
    t.add(m.box(-26, 26, 0, 32, -14, 18, "sign_white", bevel=2), m.box(-27, 27, 31, 38, -15, 19, "tank_green", bevel=2), m.path_tube([(-24, 26, 2), (-31, 26, 2), (-31, 34, 2), (-31, 44, 2), (31, 44, 2), (31, 26, 2), (24, 26, 2)], 1.2, "charcoal", sides=7, up=(0, 0, 1)))
    return metres(t)


def beach_umbrella():
    t = cm("yard_beach_umbrella_a", 45, .5)
    # eight straight panels between eight ribs, a little slack in the middle, with a flap hanging from the rim
    rows = []
    for r, y, slack in ((1.6, 219, 0), (40, 212.6, .8), (74, 201, 1.6), (103, 187, 2.4), (127, 172, 3.4), (127.6, 163, 6)):
        rib = lambda i: (r * math.sin(math.tau * i / 8), y, r * math.cos(math.tau * i / 8))
        rows.append([p for i in range(8) for a, b in [(rib(i), rib(i + 1))] for p in (a, ((a[0] + b[0]) / 2, y - slack, (a[2] + b[2]) / 2))])
    t.add(_sheet(rows, lambda p: (p[0] * .985, p[1] - (1.6 if p[1] > 170 else 0), p[2] * .985), "red", closed=True, smooth=False, colour=lambda i, j: ("red", "sign_white")[(j // 2) % 2]))
    t.add(m.tube((0, 0, 0), (0, 221, 0), 2.4, "sign_white", segments=9), m.lathe([(0, 217), (4, 217), (3, 221), (0, 224)], 10, "red"), m.lathe([(0, 176), (4.4, 176), (4.4, 182), (0, 182)], 10, "steel"), m.lathe([(0, 118), (3.4, 118), (3.4, 126), (0, 126)], 10, "steel"))
    for i in range(8):
        a = math.tau * i / 8
        t.add(m.tube((2 * math.sin(a), 179, 2 * math.cos(a)), (73 * math.sin(a), 200, 73 * math.cos(a)), .7, "steel", segments=5))
    t.add(_mound(0, 0, 0, lambda a: 26 + 2 * math.sin(3 * a), lambda a, q: 11 * _peak(q) + .3, "sand", 5, 20))
    lines = [(sw, [m.rect(-93, z - 4, -29, z + 4)]) for z, sw in ((-12, "yellow"), (0, "sign_white"), (100, "sign_white"), (112, "yellow"))]
    t.add(m.prism(m.rect(-96, -20, -26, 120), 0, 2.4, "teal", axis="y", paint_hi=dict(regions=lines)))
    t.add(*[m.box(-94 + 7.6 * i, -90 + 7.6 * i, 0, 1.6, z0, z0 + 6, "sign_white") for i in range(9) for z0 in (-25, 119)])
    ball = m.lathe([(17 * math.sin(math.pi * k / 12), -17 * math.cos(math.pi * k / 12)) for k in range(13)], 24, "sign_white")
    for i, f in enumerate(ball):
        f.sw = "sign_white" if len(f.pts) == 3 else ("blue", "sign_white", "yellow", "sign_white", "red", "sign_white")[(i % 24) // 4]
    t.add(m.move(m.rotate(m.rotate(ball, "z", 28), "x", 24), 50, 17, 50))
    return metres(t)


def pool():
    t = cm("yard_pool_splash_a", 50, .5)
    t.add(m.lathe([(0, 0), (148, 0), (156, 10), (156, 22), (150, 29), (150, 40), (156, 46), (156, 58), (148, 66), (136, 66), (130, 58), (130, 30), (0, 30)], 28, "sky", colours=["blue", "blue", "blue", "blue", "sign_white", "yellow", "yellow", "yellow", "yellow", "yellow", "sign_white", "sky"]))
    glint = []
    for r, a, w in ((112, .3, .5), (104, 2.2, .42), (118, 3.7, .4), (84, 1.2, .4), (80, 5.2, .5), (52, 3.4, .5), (110, 4.8, .3), (30, .6, .7)):
        arc = [(r + 2.2 * math.sin(math.pi * k / 8), a + w * k / 8) for k in range(9)] + [(r - 1.6 * math.sin(math.pi * k / 8), a + w * k / 8) for k in range(7, 0, -1)]
        glint.append(("sign_white", [[(q * math.cos(b), q * math.sin(b)) for q, b in arc]]))
    t.add(m.prism(m.ngon(0, 0, 131, 28), 28, 48, "sky", axis="y", tone=.10, paint_hi=dict(regions=glint)))
    t.add(_ring(-36, 52, 20, 26, 9, "orange", "y", 24, 10))
    mat = m.box(-55, 55, 0, 4, 168, 230, "orange", bevel=1.2)
    t.add(mat, *[m.box(x - 5, x + 5, .4, 6, 167, 231, "sign_white", bevel=1) for x in (-38, 38)])
    f = Flesh()                                               # a rubber duck
    f.ball((60, 54, -20), (13, 9, 16), 3).ball((60, 66, -10), (7.4, 7, 7.4), 2.4).tube([(60, 58, -32), (60, 64, -40)], [(6, 4), (2, 1.6)], 3)
    t.add(f.skin("yellow", [], cell=1.9, faces=420), m.blob((60, 65.4, -2), (3.4, 1.4, 3), "orange", subdiv=1, smooth=True), *[m.blob((60 + s * 3.4, 68.4, -4.4), (1, 1.2, .8), "black", subdiv=1, smooth=True) for s in (-1, 1)])
    return metres(t)


def trampoline():
    """A garden trampoline. The eight net poles stand along the eight legs and are clamped to them."""
    t = cm("yard_trampoline_a", 45, .5, .24)
    t.add(m.lathe([(0, 84), (120, 84), (120, 86.4), (0, 86.4)], 32, "charcoal"), m.lathe([(118, 81), (150, 81), (152, 84), (150, 89), (118, 90)], 32, "blue"), _ring(0, 82, 0, 149, 3, "galv", "y", 32, 5))
    pole = lambda i, r, y: (r * math.sin(math.tau * (i + .5) / 8), y, r * math.cos(math.tau * (i + .5) / 8))
    for i in range(0, 8, 2):
        t.add(m.path_tube([pole(i, 150, 82), pole(i, 152, 2.6), pole(i + 1, 152, 2.6), pole(i + 1, 150, 82)], 2.6, "galv", sides=8))
    for i in range(8):
        t.add(m.tube(pole(i, 157, 10), pole(i, 157, 92), 2.2, "galv", segments=8, exact=True), m.tube(pole(i, 157, 88), pole(i, 157, 260), 3.3, "yellow", segments=10, exact=True), m.tube(pole(i, 157, 259), pole(i, 157, 262), 3.8, "blue", segments=9, r1=2.6, exact=True))
        t.add(*[m.tube(pole(i, 148.6, y), pole(i, 161, y), 3.0, "charcoal", segments=7, exact=True) for y in (28, 64)])
        # the net: a veil of fine mesh between the poles, with its cords
        a, b = pole(i, 154, 0), pole(i + 1, 154, 0)
        at = lambda q, y: (a[0] + (b[0] - a[0]) * q, y, a[2] + (b[2] - a[2]) * q)
        g = _sheet([[at(q, y) for q in (0.01, .99)] for y in (88, 254)], lambda p: (p[0] * .997, p[1], p[2] * .997), "charcoal", smooth=False)
        for f in g:
            f.mat = "glass"
        t.add(g)
        cord = lambda p, q, r=.34: m.tube(p, q, r, "charcoal", segments=3, exact=True, smooth=False)
        t.add(*[cord(at(k / 10, 87), at(k / 10, 254)) for k in range(1, 10)], *[cord(at(0, y), at(1, y)) for y in range(100, 250, 15)], m.tube(at(0, 254), at(1, 254), 1.3, "blue", segments=6))
    for f in t.nodes[t.name]:
        f.pts = [(1.05 * x, y, 1.05 * z) for x, y, z in f.pts]
    return metres(t)


def dog_house():
    """A kennel of upright planks under a corrugated roof, with a real doorway and a blanket inside."""
    t = cm("yard_dog_house_a", 45, .4, .36)
    rnd = random.Random(9)
    shade = lambda: rnd.uniform(-.06, .05)
    gable = lambda x: 84.4 - abs(x) * 41 / 52
    arch = lambda x: 34 + math.sqrt(max(0, 18 ** 2 - x * x)) if abs(x) <= 18 else 0
    cuts = (-38, -28, -18, -9, 0, 9, 18, 28, 38)
    for a, b in zip(cuts, cuts[1:]):
        xs = [a + (b - a) * i / 4 for i in range(5)]
        door = abs(a + b) / 2 < 18
        low = [(x, arch(x)) for x in xs] if door else [(a, 5), (b, 5)]
        t.add(m.prism(low + [(b, gable(b)), (a, gable(a))], 40, 43.4, "wood", axis="z", bevel=.5, tone=shade()))
        t.add(m.prism([(a, 5), (b, 5), (b, gable(b)), (a, gable(a))], -49.4, -46, "wood", axis="z", bevel=.5, tone=shade()))
    t.add(m.box(-37, 37, 4, 50, -46.4, -45, "wood_dark"), m.box(-37, 37, 14, 19, -51.4, -48, "wood_dark", bevel=.5), m.box(-37, 37, 42, 47, -51.4, -48, "wood_dark", bevel=.5))
    for i in range(9):
        z = -46 + 86 * i / 9
        t.add(pair(m.box(35, 38.4, 5, 53, z, z + 86 / 9, "wood", bevel=.5, tone=shade())))
    trim = [(18.6 * math.cos(math.pi * i / 14), 34 + 18.6 * math.sin(math.pi * i / 14)) for i in range(15)]
    t.add(m.path_tube([(18.6, 7, 43.4)] + [(x, y, 43.4) for x, y in trim] + [(-18.6, 7, 43.4)], 1.5, "sign_white", sides=6))
    # the roof: two sheets of corrugated iron, a ridge, and the bone over the door
    for s in (-1, 1):
        n = 24
        rows = [[(s * d * 52, 87 - d * 41 + (1.3 if i % 2 else 0), -56 + 110 * i / n) for i in range(n + 1)] for d in (0, 1)]
        t.add(_sheet(rows, lambda p: (p[0], p[1] - 1.8, p[2]), "red", smooth=False))
        t.add(_beam((0, 84.6, -47), (s * 48, 46.8, -47), 5, 3, "wood_dark"), _beam((0, 84.6, 42), (s * 48, 46.8, 42), 5, 3, "wood_dark"))
    t.add(m.prism([(-9, 79), (0, 86.2), (9, 79), (9, 82), (0, 89.6), (-9, 82)], -57, 55, "maroon", axis="z"))
    bone = lambda r: m.tube((-7, 0, 0), (7, 0, 0), r, "cream", segments=8) + [f for x in (-8, 8) for z in (-1.8, 1.8) for f in m.blob((x, 0, z), (2.4, 2.2, 2.2), "cream", subdiv=1, smooth=True)]
    t.add(m.move(m.rotate(bone(1.7), "x", 90), 0, 61, 44.6), m.move(m.rotate(bone(1.6), "y", 30), -34, 2.2, 70))
    t.add(m.box(-40, 40, 0, 6, -52, 46, "wood_dark", bevel=.6), m.box(-28, 28, 5, 11, -40, 30, "teal", bevel=2.4))
    t.add(m.lathe([(0, 0), (14, 0), (11, 8), (9.6, 8), (9, 3), (0, 3)], 14, "blue", at=(44, 0, 66), colours=["blue"] * 4 + ["brick_dark"]), *[m.blob((44 + 5 * math.cos(i * 2.4) * math.sqrt(i / 5), 4.4, 66 + 5 * math.sin(i * 2.4) * math.sqrt(i / 5)), (2.4, 2, 2.4), "brick_dark", subdiv=0, jitter=.1, seed=i) for i in range(7)])
    return metres(t)


def letterbox():
    """A brick pillar with a tin letterbox on it: the slot in front, the little door you empty it by at the back."""
    t = cm("yard_letterbox_a", 45, .3, .28)
    rnd, half, rise = random.Random(8), 15.5, 92 / 11
    wide = 2 * half

    def bricks(turn):
        out = []
        for k in range(11):
            cut = wide * (.67 if (k + turn) % 2 else .33)
            for a, b in ((.12, cut - .45), (cut + .45, wide - .12)):
                out.append((("brick", "brick", "brick_light", "brick_dark", "tile")[rnd.randrange(5)], [m.rect(a, k * rise + .45, b, (k + 1) * rise - .45)]))
        return out, ()

    t.add(m.walls(-half, half, 0, 92, -half, half, "mortar", paint={"front": bricks(0), "left": bricks(1), "back": bricks(0), "right": bricks(1)}))
    t.add(m.prism(m.rect(-18, -18, 18, 18), 91, 97, "concrete", axis="y", bevel=1.4))
    t.add(m.box(-13, 13, 96, 121, -14.6, 14.6, "tank_green", bevel=1), m.prism([(-12.6, 120.4), (12.6, 120.4), (0, 130)], -14, 14, "tank_green", axis="z"))
    for s in (-1, 1):                                         # a folded tin roof with a fold along its ridge
        t.add(_sheet([[(0, 131, z) for z in (-18, 18)], [(s * 16.6, 119.4, z) for z in (-18, 18)]], lambda p: (p[0], p[1] - 1.6, p[2]), "charcoal", smooth=False))
    t.add(m.tube((0, 130.6, -18), (0, 130.6, 18), 1.2, "charcoal", segments=8))
    t.add(m.box(-10, 10, 110.4, 117, 13, 16.2, "tank_rib", bevel=.5), m.box(-8, 8, 112.6, 114.4, 15, 18, "black"), m.box(-7.6, 7.6, 100, 107, 13.6, 16.4, "sign_white", bevel=.4))
    t.add(m.box(-10, 10, 99, 117.6, -17, -13.6, "tank_rib", bevel=.6), m.tube((7, 108, -16), (7, 108, -18), 1.5, "steel", segments=9), *[m.tube((-10.4, y - 2, -16), (-10.4, y + 2, -16), 1.1, "steel", segments=7) for y in (103, 113.4)])
    return metres(t)


THINGS = {
    "street_postbox_a": postbox, "street_hydrant_a": hydrant, "street_planter_a": planter, "street_bicycle_rack_a": bicycle_rack, "street_cash_machine_a": cash_machine,
    "street_vending_machine_a": vending, "street_fountain_a": fountain, "street_picnic_table_a": picnic, "street_bench_iron_a": park_bench, "street_bins_recycling_a": bin_recycle,
    "shop_trolley_shopping_a": shopping_trolley, "yard_pallet_a": pallet, "yard_pallet_boxes_a": pallet_boxes, "yard_tyres_stack_a": tyres, "yard_tyre_garden_a": tyre_garden,
    "yard_bricks_stack_a": brick_stack, "yard_cement_mixer_a": cement_mixer, "yard_scaffold_a": scaffold, "yard_sand_heap_a": sand_heap, "yard_sandbags_a": sandbag_wall,
    "yard_jerrycans_a": jerrycan, "yard_tent_camping_a": tent, "yard_camp_chairs_a": cooler_chairs, "yard_beach_umbrella_a": beach_umbrella, "yard_pool_splash_a": pool,
    "yard_trampoline_a": trampoline, "yard_dog_house_a": dog_house, "yard_letterbox_a": letterbox, "school_slide_a": slide, "school_seesaw_a": seesaw,
    "school_merry_go_round_a": merry_go_round, "school_sandpit_a": sandpit, "farm_trough_water_a": water_trough, "farm_hay_bales_a": hay_bales, "farm_plough_a": plough,
    "farm_beehives_a": beehive, "farm_gate_a": farm_gate,
}
