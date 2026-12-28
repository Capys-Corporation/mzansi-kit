"""Music, sport, games and the clinic, in centimetres. No club's colours, no maker's name, no red cross."""
import math

from kit import mesh as m
from things.animals import tube
from things.common import cm, metres
from things.housing import _beam, _ring, disc
from things.sport import cells, grounded, loft, ribbon, soft


def pair(faces):
    return faces + m.mirror_x(faces)


# ---------------------------------------------------------------- music
def _arc(x, z, r, a, b, n=8):
    return [(x + r * math.cos(math.radians(a + (b - a) * i / n)), z + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def _neck(x0, x1, y0, y1, z0, z1, frets, sw, board):
    """A neck with its frets lying in the finger board."""
    zs = [z0]
    for z in frets:
        zs += [z, z + .5]
    return cells([-x1, x1], [y0, y1 - .9, y1], zs + [z1], lambda side, x, y, z: sw if y < y1 - .9 or side in ("front", "back", "bottom") else ("steel" if any(f < z < f + .5 for f in frets) else board))


def _guitar(body, neck="wood_dark"):
    """Lies on its back, neck to +z; about 100 long."""
    half = soft([(0, -48), (9, -47), (16, -41.6), (18.6, -32), (17, -22.6), (12.8, -15), (11.6, -8.6), (13.2, -2), (12.4, 4), (8.6, 8.2), (3, 9.4), (0, 9.5)], 2)
    ring = half[:-1] + [(-x, z) for x, z in half[:0:-1]]
    top = dict(regions=[("wood_dark", [m.ngon(0, -11, 6.4, 18)]), ("cream", [m.ngon(0, -11, 5.8, 18)]), ("black", [m.ngon(0, -11, 5.0, 18)])])
    g = m.prism(ring, 0, 9, body, axis="y", bevel=.6, paint_hi=top)
    m.recolour(g, "wood_dark", lambda f, n, c: abs(n[1]) < .5)
    g += _neck(-2.7, 2.7, 6.4, 10.2, -3.6, 46.4, [6 + 40 * (1 - .92 ** i) / (1 - .92 ** 13) for i in range(13)][:12], "wood", neck)
    g += m.box(-7.4, 7.4, 8.6, 10.3, -31.4, -27.8, neck, bevel=.4) + m.box(-3.4, 3.4, 10.0, 10.9, -29.6, -28.9, "sign_white") + m.box(-2.7, 2.7, 9.6, 10.75, 45.4, 46.2, "sign_white")
    head = m.prism([(-2.7, 46), (2.7, 46), (3.9, 49), (3.5, 58), (1.6, 59.4), (-1.6, 59.4), (-3.5, 58), (-3.9, 49)], 5.6, 8.4, neck, axis="y", bevel=.4)
    g += m.rotate(head, "x", 5, about=(0, 8, 46))
    for i in range(6):
        x = -2 + .8 * i
        s, z = (-1 if i < 3 else 1), 50 + 3 * (i % 3 if i < 3 else 2 - i % 3)
        g += m.tube((x * 1.4, 10.86, -29.2), (x, 10.72, 45.8), .12, "steel", segments=3) + m.tube((x, 10.7, 45.6), (s * 2.4, 8.3, z), .12, "steel", segments=3)
        g += m.tube((s * 2.4, 7.2, z), (s * 2.4, 8.9, z), .5, "steel", segments=6) + m.tube((s * 3, 6.6, z), (s * 5, 6.6, z), .4, "steel", segments=6) + m.box(*sorted((s * 4.8, s * 6.4)), 5.5, 7.7, z - .5, z + .5, "sign_white", bevel=.3)
    return g


def guitar():
    t = cm("party_guitar_a", 45, .3)
    g = m.rotate(m.rotate(_guitar("ochre"), "x", -78), "y", 180)
    t.add(m.move(g, 0, 48.7, 6))
    # the stand: a bent tube the guitar leans on, two padded hooks under it, two legs behind
    t.add(m.path_tube([(-7, 7.4, 28.2), (-7, 2.2, 27.4), (-7, 1.2, 25), (-7, 1.2, 15.4), (-6.4, 44, 5.4), (-4, 50, 4.0), (4, 50, 4.0), (6.4, 44, 5.4), (7, 1.2, 15.4), (7, 1.2, 25), (7, 2.2, 27.4), (7, 7.4, 28.2)], 1.2, "black", sides=8))
    for s in (-1, 1):
        t.add(m.path_tube([(0, 48.6, 3.6), (s * 3, 46, 2.2), (s * 13, 1.2, -9.4)], 1.2, "black", sides=8), m.tube((s * 7, 1.7, 26), (s * 7, 1.7, 17), 1.7, "charcoal", segments=8), m.lathe([(0, -.4), (1.7, -.4), (1.6, 3), (0, 3)], 8, "rubber", at=(s * 12.9, 0, -9.2)))
    t.add(m.tube((-6.8, 24, 10.1), (6.8, 24, 10.1), .9, "black", segments=6))
    return metres(t)


def tin_guitar():
    """The guitar made from an oil tin, a plank and fishing line."""
    t = cm("party_guitar_tin_a", 45, .3)
    ring = _arc(10.4, -10.6, 2.4, 0, 90, 4) + _arc(-10.4, -10.6, 2.4, 90, 180, 4) + _arc(-10.4, -41.4, 2.4, 180, 270, 4) + _arc(10.4, -41.4, 2.4, 270, 360, 4)
    face = [("yellow", [m.rect(-11.6, -33.4, 11.6, -17.4)]), ("red", [m.rect(-11.6, -31.6, 11.6, -19.2)]),
            ("steel", [m.ngon(7, -25.4, 3.7, 14)]), ("black", [m.ngon(7, -25.4, 3.1, 14)]), ("steel", [m.ngon(-7, -25.4, 3.7, 14)]), ("black", [m.ngon(-7, -25.4, 3.1, 14)])]
    t.add(m.prism(ring, .9, 9, "blue", axis="y", bevel=.5, paint_hi=dict(regions=face)))
    side = lambda q, y0, y1: _arc(11.2 + q, y1 - 1.4 + q, 1.4, 0, 90, 3) + _arc(-11.2 - q, y1 - 1.4 + q, 1.4, 90, 180, 3) + _arc(-11.2 - q, y0 + 1.4 - q, 1.4, 180, 270, 3) + _arc(11.2 + q, y0 + 1.4 - q, 1.4, 270, 360, 3)
    for z in (-44.2, -9):                                     # the rolled rims at both ends of the tin
        t.add(m.prism(side(1.1, .9 + .2, 9 - .1), z, z + 1.2, "steel", axis="z"))
    t.add(m.lathe([(0, -46.6), (1.9, -46.6), (1.9, -44.6), (2.5, -44.6), (2.5, -43), (0, -43)], 10, "sign_white", at=(7.4, 5.4, 0), axis="z"))           # its screw cap
    t.add(m.path_tube([(-9, 5, -43.6), (-9, 5.4, -46), (0, 5.8, -46.4), (3, 5.4, -46), (3, 5, -43.6)], .4, "steel", sides=5))
    t.add(_neck(-2.4, 2.4, 7.6, 11, -14, 44, [2 + 6.6 * i - .22 * i * i for i in range(6)], "wood", "wood"))
    t.add(m.prism([(-2.4, 43.6), (2.4, 43.6), (3.6, 46), (3.4, 55.4), (-3.4, 55.4), (-3.6, 46)], 7, 10.4, "wood", axis="y", bevel=.3))
    t.add(m.prism([(-39.2, 8.8), (-35.4, 8.8), (-36.6, 12.1), (-37.6, 12.1)], -4.6, 4.6, "wood_dark", axis="x"), m.box(-2.4, 2.4, 10.8, 11.9, 42.2, 43.2, "wood_dark"))
    for i in range(4):
        x, s, z = -1.65 + 1.1 * i, (-1 if i < 2 else 1), (47, 51.6, 51.6, 47)[i]
        t.add(m.tube((x, 12.1, -37.2), (x, 11.9, 42.7), .14, "sign_white", segments=3), m.tube((x, 12.1, -37.2), (x * 1.5, 8.9, -41.4), .14, "sign_white", segments=3), m.tube((x, 11.85, 42.6), (s * 1.9, 10.5, z), .14, "sign_white", segments=3))
        t.add(m.tube((s * 1.9, 8, z), (s * 1.9, 11.3, z), .6, "wood_dark", segments=7), m.tube((s * 3, 8.8, z), (s * 6.4, 8.8, z), .6, "wood_dark", segments=6), m.box(*sorted((s * 6, s * 8)), 8, 9.6, z - 1.1, z + 1.1, "wood_dark", bevel=.3), m.tube((x * 1.5, 8.6, -41.4), (x * 1.5, 9.8, -41.4), .3, "steel", segments=5))
    return metres(t)


def keyboard():
    t = cm("party_keyboard_a", 40, .3)
    t.add(m.box(-62, 62, 78, 86, -17, 17, "charcoal", bevel=1.2), m.box(-57, 57, 84, 87.4, 0, 16, "sign_white"), m.box(-57, 57, 85, 87.8, -14, -3, "black"), m.box(-16, 16, 87, 89, -13, -5, "sky", bevel=.3))
    n = 28
    for i in range(1, n):
        x = -57 + 114 * i / n
        t.add(m.box(x - .2, x + .2, 86, 88.2, 0, 16, "ash"))
        if i % 7 not in (3, 0):
            t.add(m.box(x - 1.2, x + 1.2, 87, 90, 0, 9.6, "black"))
    for i in range(5):
        t.add(disc(-50 + 7 * i, 87.6, -8.4, 1.8, 1.6, ("red", "yellow", "steel", "steel", "steel")[i], n=10), disc(24 + 6 * i, 87.6, -8.4, 1.8, 1.6, "steel", n=10))
    for z in (-14, 14):
        t.add(_beam((-44, 0, z), (34, 78, z), 4, 4, "steel"), _beam((44, 0, z), (-34, 78, z), 4, 4, "steel"))
    for x in (-44, 44):
        t.add(m.box(x - 3, x + 3, 0, 4, -22, 22, "charcoal", bevel=1))
    return metres(t)


def drum_kit():
    t = cm("party_drum_kit_a", 50, .5)
    def drum(x, y, z, r, h, sw, axis="y", tilt=0):
        g = m.lathe([(0, 0), (r, 0), (r, h), (0, h)], 14, sw, colours=["sign_white", sw, "sign_white"]) + m.lathe([(r - .4, -.6), (r + 1, -.6), (r + 1, 2), (r - .4, 2)], 14, "steel") + m.lathe([(r - .4, h - 2), (r + 1, h - 2), (r + 1, h + .6), (r - .4, h + .6)], 14, "steel")
        if axis == "z":
            m.rotate(g, "x", 90)
        if tilt:
            m.rotate(g, "x", tilt)
        return m.move(g, x, y, z)
    def cymbal(x, y, z, r):
        g = m.lathe([(0, 0), (r, 0), (r, .7), (4, 2.6), (0, 4)], 16, "lamp_amber")
        out = m.move(m.rotate(g, "x", 12), x, y, z) + m.tube((x, 0, z - 4), (x, y + 6, z), 1, "steel", segments=8)
        for i in range(3):
            a = math.tau * i / 3
            out += m.tube((x, 22, z - 3), (x + 17 * math.cos(a), 0.6, z - 3 + 17 * math.sin(a)), .9, "steel", segments=6)
        return out
    t.add(drum(0, 28, -6, 27, 36, "red", "z"), drum(-17, 66, 4, 15, 18, "red", tilt=-18), drum(17, 66, 4, 16, 19, "red", tilt=-18), drum(52, 16, -26, 20, 30, "red"), drum(-46, 50, -26, 18, 12, "steel"))
    t.add(m.tube((0, 50, 12), (0, 66, 8), 1.6, "steel", segments=8), m.tube((-46, 0, -26), (-46, 50, -26), 1.4, "steel", segments=8))
    for x, z in ((38, -14), (66, -14), (52, -46)):
        t.add(m.tube((x, 0, z), (x, 40, z), 1, "steel", segments=7))
    for a in (0, 2.1, 4.2):
        t.add(m.tube((-46, 14, -26), (-46 + 15 * math.cos(a), .6, -26 + 15 * math.sin(a)), 1, "steel", segments=7))
    t.add(cymbal(-62, 104, 14, 23), cymbal(60, 112, 10, 26), m.lathe([(0, 78), (17, 78), (17, 79), (3, 80.6), (0, 81)], 16, "lamp_amber", at=(-72, 0, -18)), m.lathe([(0, 81), (3, 81.4), (17, 83), (17, 84), (0, 84)], 16, "lamp_amber", at=(-72, 0, -18)), m.tube((-72, 0, -18), (-72, 92, -18), 1, "steel", segments=8))
    for a in (0.4, 2.5, 4.6):
        t.add(m.tube((-72, 20, -18), (-72 + 13 * math.cos(a), .6, -18 + 13 * math.sin(a)), .8, "steel", segments=6))
    t.add(m.lathe([(0, 46), (16, 46), (17, 49), (16, 53), (0, 54)], 14, "black", at=(0, 0, -66)), m.tube((0, 0, -66), (0, 47, -66), 2, "steel", segments=8), *[m.tube((0, 20, -66), (17 * math.cos(a), .6, -66 + 17 * math.sin(a)), 1.2, "steel", segments=7) for a in (0.5, 2.6, 4.7)])
    for x in (-27, 27):
        t.add(m.tube((x, 24, 6), (x * 1.3, 0.6, 22), 1, "steel", segments=7))
    for f in t.nodes[t.name]:                                 # every leg stands flat
        f.pts = [(x, 0 if y < .75 else y, z) for x, y, z in f.pts]
    return metres(t)


def trumpet():
    t = cm("party_trumpet_a", 60, .2)
    # the bell is open: the skin goes out along the flare, round the rim and back inside
    bell = [(0, -20), (.75, -20), (.75, -6), (.85, 4), (1.1, 11), (1.6, 17), (2.4, 22), (3.5, 25.4), (4.9, 27.4), (6.35, 28.3), (6.45, 28.7), (6.1, 28.7), (4.6, 27.5), (3.2, 25.2), (2.1, 21.6), (1.3, 16.4), (.8, 10), (0, 8)]
    t.add(m.lathe(bell, 21, "lamp_amber", at=(0, 14, 0), axis="z", colours=["lamp_amber"] * 11 + ["ochre", "ochre", "bark", "black", "black", "black"]))
    bow = lambda y, z, r, way: [(0, y + r * math.cos(q) * way, z + r * math.sin(q) * way) for q in (math.pi * i / 6 for i in range(7))]
    first = [(0, 14, -13)] + bow(9, -19, 5, 1)[:1] + [(0, y, -38 - z) for _, y, z in bow(9, -19, 5, 1)[1:]] + [(0, 4, 5)]
    t.add(tube(first, [.75] * len(first), "lamp_amber", 8, 1))
    second = [(0, 4, 4)] + bow(7.5, 13, -3.5, 1)[:1] + [(0, y, 26 - z) for _, y, z in bow(7.5, 13, -3.5, 1)[1:]] + [(0, 11, -33)]
    t.add(tube(second, [.72] * len(second), "lamp_amber", 8, 1))
    t.add(m.lathe([(0, 1), (.8, 1), (.75, -1), (1.45, -3.6), (1.5, -4), (1.1, -4), (.4, -2.6), (0, -2.4)], 12, "steel", at=(0, 11, -33), axis="z", colours=["steel"] * 5 + ["ash", "black"]))
    for i in range(3):
        z = -8 + 5 * i
        t.add(m.lathe([(0, 1.0), (1.2, 1.0), (1.2, 0), (0, 0)][::-1], 10, "steel", at=(0, 0, z)), m.lathe([(0, .8), (1.7, .8), (1.7, 2.4), (1.5, 2.4), (1.5, 14.4), (1.7, 14.4), (1.7, 16), (0, 16.2)], 10, "lamp_amber", at=(0, 0, z)), m.tube((0, 15.8, z), (0, 18.4, z), .5, "steel", segments=7), m.lathe([(0, 0), (1.35, 0), (1.4, .5), (1.1, .8), (0, .6)], 10, "sign_white", at=(0, 18.2, z)))
    t.add(m.tube((0, 5, -3), (2.6, 5, -3), .72, "lamp_amber", segments=8), m.tube((0, 4.4, -15), (0, 13.6, -15), .45, "lamp_amber", segments=6), m.tube((0, 4.4, 9.5), (0, 13.1, 9.5), .45, "lamp_amber", segments=6), _ring(1.9, 14, 6, 1.4, .3, "lamp_amber", "z", 14, 5))
    return metres(t)


def microphone():
    t = cm("party_microphone_a", 50, .3)
    t.add(m.lathe([(0, 0), (15, 0), (15, 1.6), (4, 3.4), (0, 3.4)], 16, "charcoal"), m.tube((0, 3, 0), (0, 90, 0), 1.5, "charcoal", segments=9), m.tube((0, 88, 0), (0, 146, 0), 1, "steel", segments=9), m.tube((0, 86, 0), (0, 92, 0), 2.2, "black", segments=9))
    mic = m.lathe([(0, 0), (1.3, 0), (2, 16), (2.4, 17), (0, 17)], 12, "charcoal") + m.blob((0, 19.4, 0), (3.2, 3.6, 3.2), "steel", subdiv=2, smooth=True) + m.lathe([(2.4, 17.6), (3.5, 17.6), (3.5, 19), (2.4, 19)], 14, "red")
    t.add(m.move(m.rotate(mic, "x", 52), 0, 145, -6), m.box(-1.8, 1.8, 143, 149, -4, 3, "black", bevel=.4))
    return metres(t)


def concertina():
    t = cm("party_concertina_a", 40, .2)
    for s in (-1, 1):
        t.add(m.lathe([(0, 0), (8.6, 0), (8.6, 4), (0, 4)], 6, "red", at=(s * 13 - (4 if s < 0 else 0), 9, 0), axis="x", exact=True), m.lathe([(0, 0), (7.2, 0), (7.2, .8), (0, .8)], 6, "steel", at=(s * 17 - (.6 if s < 0 else .2), 9, 0), axis="x", exact=True), m.path_tube([(s * 17, 13, -5), (s * 20.4, 13.6, -3), (s * 20.4, 13.6, 3), (s * 17, 13, 5)], .8, "bark", sides=7))
        for i in range(6):
            t.add(m.tube((s * 17.4, 5 + 3 * (i // 3), -3 + 3 * (i % 3)), (s * 19, 5 + 3 * (i // 3), -3 + 3 * (i % 3)), .7, "sign_white", segments=7))
    n = 10
    rows = []
    for i in range(n + 1):
        rows.append((7 if i % 2 else 8.2, -13 + 26 * i / n))
    t.add(m.lathe([(0, -13)] + rows + [(0, 13)], 6, "black", at=(0, 9, 0), axis="x", exact=True, smooth=False, colours=["black"] + [("black", "maroon")[i % 2] for i in range(n)] + ["black"]))
    return metres(t)


def rattles():
    """A pair of gourd shakers and a rain stick, plain."""
    t = cm("party_shakers_a", 60, .2)
    shape = [(0, 0), (1.4, 0), (1.7, .7), (1.35, 1.6), (1.35, 11), (1.7, 13.4), (2.9, 15.6), (4.9, 18), (6.6, 20.8), (7.3, 23.6), (7.0, 26.6), (5.6, 29.4), (3.2, 31.4), (0, 32.2)]
    for x, z, sw, band, a in ((-24.6, 9.4, "ochre", "red", 135), (4.4, 9.4, "bread", "teal", 131)):
        g = m.lathe(shape, 16, sw, colours=["wood_dark"] * 5 + ["wood_dark", sw, sw, band, "cream", sw, sw, sw])
        t.add(m.move(grounded(m.rotate(m.rotate(g, "x", 90 - 14.6), "y", a)), x, 0, z))
    # the rain stick: a bamboo pipe with knots, wrapped in coloured thread, with the pins that slow the seeds
    knots = [(0, -28.6), (2.5, -28.6)]
    for q in (-16, 0, 16):
        knots += [(2.5, q - .8), (2.85, q), (2.5, q + .8)]
    stick = m.lathe(knots + [(2.5, 28.6), (0, 28.6)], 14, "bread", axis="x", exact=True)
    for q, w, sw in ((-26.9, 1.9, "red"), (-21.6, 1.3, "teal"), (-19, .7, "yellow"), (19, .7, "yellow"), (21.6, 1.3, "teal"), (26.9, 1.9, "red")):
        stick += m.lathe([(2.2, q - w), (3.1, q - w), (3.1, q + w), (2.2, q + w)], 14, sw, axis="x", exact=True)
    for i in range(16):
        a, x = 1.1 * i, -13.6 + 1.82 * i
        stick += m.rotate(m.move(m.lathe([(0, 2.3), (.42, 2.3), (0, 2.95)], 5, "wood_dark", exact=True), x, 0, 0), "x", math.degrees(a))
    t.add(m.move(grounded(stick), 0, 0, 20.2))
    return metres(t)


# ---------------------------------------------------------------- sport and games
def basketball():
    t = cm("sport_basketball_hoop_a", 45, .4)
    t.add(m.box(-50, 50, 0, 24, -90, -20, "charcoal", bevel=3), m.path_tube([(0, 20, -56), (0, 250, -56), (0, 300, -40), (0, 324, -4)], 6, "blue", sides=10), m.box(-90, 90, 290, 395, -4, 0, "sign_white", bevel=1))
    for x0, x1, y0, y1 in ((-90, 90, 290, 296), (-90, 90, 389, 395), (-90, -84, 290, 395), (84, 90, 290, 395), (-30, 30, 312, 317), (-30, 30, 352, 357), (-30, -25, 312, 357), (25, 30, 312, 357)):
        t.add(m.box(x0, x1, y0, y1, -1, 2.4, "red"))
    t.add(_ring(0, 305, 32, 23, 1.4, "orange", "y", 22, 8), m.box(-8, 8, 300, 310, 0, 10, "orange"))
    for i in range(12):
        a, b = math.tau * i / 12, math.tau * (i + .5) / 12
        p = lambda q, r, y: (r * math.cos(q), y, 32 + r * math.sin(q))
        c = math.tau * (i - .5) / 12
        for e in (b, c):
            t.add(m.tube(p(a, 23, 304), p(e, 18, 286), .5, "sign_white", segments=4), m.tube(p(e, 18, 286), p(a, 14, 266), .5, "sign_white", segments=4))
    t.add(m.blob((44, 12, 30), (12, 12, 12), "orange", subdiv=2, smooth=True), _ring(44, 12, 30, 11.9, .5, "black", "y", 22, 5), _ring(44, 12, 30, 11.9, .5, "black", "x", 22, 5), _ring(44, 12, 30, 11.9, .5, "black", "z", 22, 5))
    return metres(t)


def _racket(sw, trim):
    """One frame from the grip, up the throat, round the head and back; it lies flat, the head to +z."""
    a, b, c = 12.4, 16.2, 18.4                                # half width and half length of the head, and its middle
    loop = [(a * math.sin(q), c - b * math.cos(q)) for q in (math.radians(52 + 256 * i / 20) for i in range(21))]
    path = [(.9, -14), (1.5, -10.4), (3.6, -5.2), (6.7, .9)]
    path = path + loop + [(-x, z) for x, z in path[::-1]]
    n = len(path)
    rows = []
    for i, (x, z) in enumerate(path):
        p, q = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        dx, dz = q[0] - p[0], q[1] - p[1]
        k = math.hypot(dx, dz)
        ox, oz = dz / k, -dx / k                              # outwards
        w, h = (.95, 1.15) if 4 <= i < n - 4 else (.85, 1.2)
        rows.append([(x + ox * w * u, 1.2 + h * v, z + oz * w * u) for u, v in ((1, -.45), (1, .45), (.45, 1), (-.7, 1), (-1, .5), (-1, -.5), (-.7, -1), (.45, -1))])
    g = loft(rows, sw, lambda i, k: trim if i < 3 or i >= n - 4 or 11 <= i < 16 else sw)
    bridge = [(a * math.sin(q), c - b * math.cos(q)) for q in (math.radians(-54 + 108 * i / 8) for i in range(9))]
    g += tube([(x, 1.2, z) for x, z in bridge], [(.7, .95)] * 9, sw, 8, 1, helper=(0, 1, 0))
    g += m.lathe([(0, -30.4), (1.75, -30.4), (1.8, -29), (1.45, -27.8), (1.35, -14), (1.55, -13.8), (1.55, -12.4), (0, -12.4)], 8, "charcoal", at=(0, 1.55, 0), axis="z", exact=True, phase=22.5, colours=["black", "charcoal", "charcoal", "charcoal", "black", "black", "black"])
    for i in range(10):                                       # strings, woven inside the ring
        q = -9.45 + 2.1 * i
        w = (b - .5) * math.sqrt(1 - (q / (a - .2)) ** 2)
        g += m.tube((q, 1.2, c - w), (q, 1.2, c + w), .13, "sign_white", segments=3)
    for i in range(13):
        q = -13.2 + 2.2 * i
        w = (a - .5) * math.sqrt(1 - (q / (b - .2)) ** 2)
        g += m.tube((-w, 1.24, c + q), (w, 1.24, c + q), .13, "sign_white", segments=3)
    return g


def tennis():
    t = cm("sport_tennis_set_a", 50, .2)
    for x, a, sw, trim in ((-15, -14, "blue", "sign_white"), (13.6, 16, "red", "charcoal")):
        t.add(m.move(grounded(m.rotate(_racket(sw, trim), "y", a)), x, 0, 0))
    for x, z, turn in ((-1, 33, 10), (4.6, 39.4, 70), (-33.6, -13, 130)):
        ball = m.blob((0, 0, 0), (3.3, 3.3, 3.3), "lime", subdiv=2, smooth=True)
        seam = [(3.27 * math.cos(q) * math.cos(.44 * math.cos(2 * q) + .0), 3.27 * math.sin(.62 * math.sin(2 * q)), 3.27 * math.sin(q) * math.cos(.62 * math.sin(2 * q))) for q in (math.tau * i / 24 for i in range(24))]
        from_middle = [m.mul(m.norm(p), 3.24) for p in seam]
        rows = []
        for i, p in enumerate(from_middle):
            d, n = m.norm(m.sub(from_middle[(i + 1) % 24], from_middle[i - 1])), m.norm(p)
            v = m.cross(d, n)
            rows.append([m.add(p, m.add(m.mul(n, .14 * u), m.mul(v, .2 * w))) for u, w in ((1, 0), (-.6, 1), (-.6, -1))])
        t.add(m.move(m.rotate(m.rotate(ball + loft(rows, "sign_white", ring=True), "x", 50), "y", turn), x, 3.3, z))
    return metres(t)


def swimming():
    t = cm("sport_swim_float_a", 50, .2)
    half = soft([(10, 24), (14.4, 20), (15.4, 13), (15, 5), (12.6, .6), (12.4, -4), (14.8, -8.6), (15.2, -16), (14.4, -21), (11, -22.6)], 2)          # bites in the sides to hold it by
    nose = [(5, 25.6), (0, 26), (-5, 25.6)]
    ring = half[::-1] + nose + [(-x, z) for x, z in half]
    paint = dict(regions=[("yellow", [m.rect(-10.4, -13.6, 10.4, -10.4)]), ("yellow", [m.rect(-10.4, -8.4, 10.4, -7)]), ("sign_white", [[(-9, 9), (0, 16.4), (9, 9), (9, 12.6), (0, 20), (-9, 12.6)]])])
    t.add(m.prism(ring, 0, 3.2, "orange", axis="y", bevel=.7, paint_hi=paint))
    x0 = 33.6                                                 # goggles, set down on their edge, the strap lying behind
    for s in (-1, 1):
        rows = []
        for y, a, b in ((1.4, 3.1, 2.1), (.9, 3.5, 2.35), (0, 3.6, 2.4), (-1.6, 3.2, 2.2), (-1.6, 2.7, 1.8), (-.1, 2.8, 1.8), (1.0, 2.7, 1.75)):
            rows.append([(x0 + s * 4.2 + a * math.cos(q), 2.45 + b * math.sin(q) * (1 + .12 * s * math.cos(q)), y) for q in (math.tau * i / 16 for i in range(16))])
        t.add(loft(rows, "blue", ring=True))
        t.add(loft([[(x0 + s * 4.2 + 2.9 * math.cos(q), 2.45 + 1.95 * math.sin(q) * (1 + .12 * s * math.cos(q)), z) for q in (math.tau * i / 16 for i in range(16))] for z in (-.3, .5)], "sky"))
    t.add(m.path_tube([(x0 - 1.2, 2.7, .3), (x0, 3.3, .7), (x0 + 1.2, 2.7, .3)], .35, "blue", sides=6))
    strap = [(x0 + 7.4, 2.5, .2), (x0 + 9.4, 2.4, -1.4), (x0 + 10.8, 1.8, -5), (x0 + 9.4, 1.0, -11), (x0 + 4, .8, -15), (x0 - 4, .8, -15), (x0 - 9.4, 1.0, -11), (x0 - 10.8, 1.8, -5), (x0 - 9.4, 2.4, -1.4), (x0 - 7.4, 2.5, .2)]
    t.add(ribbon(strap, 1.5, .28, "charcoal", (0, 1, 0), steps=3), m.box(x0 - 1.4, x0 + 1.4, .85, 2.3, -15.7, -14.8, "blue", bevel=.2))
    return metres(t)


def weights():
    t = cm("sport_weights_bench_a", 45, .4)
    t.add(m.box(-15, 15, 42, 50, -60, 60, "black", bevel=2), m.box(-4, 4, 34, 43, -56, 56, "red"), m.box(-26, 26, 0, 5, 44, 51, "red"), m.box(-4, 4, 4, 36, 44, 51, "red"), m.box(-34, 34, 0, 5, -56, -49, "red"))
    for s in (-1, 1):
        t.add(m.box(s * 32 - 3, s * 32 + 3, 4, 95.7, -56, -49, "red"), m.box(s * 32 - 3, s * 32 + 3, 90, 98, -49, -42, "red"), m.box(s * 32 - 3, s * 32 + 3, 90, 102, -58, -54, "red"))
        for x, r in ((66, 20), (72, 20), (78, 13)):
            t.add(m.lathe([(0, -2.4), (r, -2.4), (r, 2.4), (0, 2.4)], 16, "charcoal" if r == 20 else "blue", at=(s * x, 97, -52), axis="x"))
    t.add(m.box(-4, 4, 4, 36, -56, -49, "red"), m.tube((-92, 97, -52), (92, 97, -52), 1.6, "steel", segments=9))
    for x, z in ((-46, 24), (-46, 40)):
        t.add(m.tube((x - 8, 6, z), (x + 8, 6, z), 1.5, "steel", segments=8), *[m.lathe([(0, -3), (6, -3), (6, 3), (0, 3)], 6, "charcoal", at=(x + s * 9, 5.2, z), axis="x", exact=True, phase=30) for s in (-1, 1)])
    return metres(t)


def table_tennis():
    t = cm("sport_table_tennis_a", 40, .5)
    t.add(m.box(-76, 76, 73, 76, -137, 137, "tank_green"), m.box(-1, 1, 75, 77, -136, 136, "sign_white"), *[m.box(s * 75 - 1, s * 75 + 1, 75, 77.4, -137, 137, "sign_white") for s in (-1, 1)], *[m.box(-76, 76, 75, 77.4, s * 136 - 1, s * 136 + 1, "sign_white") for s in (-1, 1)])
    for x in (-60, 60):
        for z in (-108, 108):
            t.add(m.box(x - 3, x + 3, 0, 74, z - 3, z + 3, "charcoal"))
        t.add(m.box(x - 2, x + 2, 60, 74, -108, 108, "charcoal"))
    t.add(m.box(-84, 84, 90, 92, -1, 1, "sign_white"), *[m.box(s * 84 - 1.4, s * 84 + 1.4, 72, 92, -2, 2, "steel") for s in (-1, 1)])
    for i in range(29):
        t.add(m.tube((-82 + 5.86 * i, 76, 0), (-82 + 5.86 * i, 91, 0), .28, "charcoal", segments=3))
    for i in range(3):
        t.add(m.tube((-84, 78.6 + 4 * i, 0), (84, 78.6 + 4 * i, 0), .28, "charcoal", segments=3))
    for x, z, sw in ((-30, 96, "red"), (28, -90, "black")):
        t.add(disc(x, 76, z, 8, 1.6, sw), m.box(x - 1.4, x + 1.4, 76, 78.4, z + 7, z + 17, "wood", bevel=.4))
    t.add(m.blob((-10, 78, 70), (2, 2, 2), "sign_white", subdiv=1, smooth=True))
    return metres(t)


def pool_table():
    t = cm("sport_pool_table_a", 40, .5)
    CX, CZ, CR, MX, MR = 58.5, 106.5, 6.8, 60.0, 6.0          # the pockets: at the corners and halfway along the sides
    near = lambda c: any(math.hypot(abs(c[0]) - x, abs(c[2]) - z) < q + .05 for x, z, q in ((CX, CZ, CR), (MX, 0, MR)))
    def holed(poly, y0, y1, sw, **more):                      # where a pocket is cut out, the cut is black
        return m.recolour(m.prism(poly, y0, y1, sw, axis="y", **more), "black", lambda f, n, c: abs(n[1]) < .5 and near(c))
    # The cloth wraps just inside the rail lining, leaving a small lip.
    right = _arc(MX, 0, MR - .3, -90, -270, 10) + _arc(CX, CZ, CR - .3, -77.3, -192.7, 9)
    left = [(-x, -z) for x, z in right]
    low = [(x, -z) for x, z in _arc(CX, CZ, CR - .3, -192.7, -77.3, 9)]
    cloth = low + right + [(-x, -z) for x, z in low] + left
    lines = [("sign_white", [m.rect(-59, 52.4, 59, 53)]), ("black", [m.ngon(0, -34, .8, 8)])]
    t.add(holed(cloth, 74.6, 82, "tank_green", paint_hi=dict(regions=lines)))
    for sz in (-1, 1):
        for sx in (-1, 1):
            rail = [(71, 0), (71, 118)] + _arc(CX, CZ, CR, 45, -102.7, 12) + _arc(MX, 0, MR, 120, 0, 8)
            dots = [("cream", [[(sx * x, sz * z) for x, z in m.ngon(64, q, .9, 6)]]) for q in (29, 53, 77)]
            t.add(holed([(sx * x, sz * z) for x, z in rail], 70, 88, "wood_dark", paint_hi=dict(regions=dots)))
            t.add(m.prism([(sx * x, sz * z) for x, z in ((57.2, 96.4), (57.2, 7), (53.4, 9.8), (53.4, 92.6))], 81.7, 86.4, "tank_rib", axis="y"))
        end = [(71, 118), (-71, 118)] + _arc(-CX, CZ, CR, 135, -12.7, 12) + _arc(CX, CZ, CR, 192.7, 45, 12)
        dots = [("cream", [[(x, sz * z) for x, z in m.ngon(q, 111.4, .9, 6)]]) for q in (-26, 0, 26)]
        t.add(holed([(x, sz * z) for x, z in end], 70, 88, "wood_dark", paint_hi=dict(regions=dots)))
        t.add(m.prism([(x, sz * z) for x, z in ((-48.6, 105.2), (48.6, 105.2), (44.8, 101.4), (-44.8, 101.4))], 81.7, 86.4, "tank_rib", axis="y"))
    for sx in (-1, 1):                                        # deep down the pocket: the dark bottom, and its bag under the table
        for x, z, q in ((CX, CZ, CR), (CX, -CZ, CR), (MX, 0, MR)):
            t.add(m.lathe([(0, 73), (q + .7, 73), (q + .7, 77.2), (0, 77.2)], 8, "black", at=(sx * x, 0, z), exact=True))
    t.add(m.box(-64, 64, 50, 75, -110, 96, "wood"), m.box(-60, 60, 44, 50.4, -106, 106, "wood_dark"))
    for x in (-46, 46):
        t.add(m.box(x - 18, x + 18, 50, 75, 96, 110, "wood"))
    for x in (-52, 52):
        for z in (-94, 94):
            t.add(m.lathe([(0, 0), (9, 0), (9, 4), (6, 6), (5, 12), (9, 28), (7, 34), (10, 38), (10, 46), (0, 46)],
                          9, "wood_dark", at=(x, 0, z), exact=True, colours=["black", "wood_dark", "bread", "wood_dark"]))
    # Ball return with a sloping sill, and brass corner guards.
    t.add(m.frame(-28, 28, 54, 66, 95, 111, 4, "wood_dark"),
          m.box(-28, 28, 54, 66, 95, 99, "black"),
          m.prism([(98, 52), (116, 52), (116, 56), (98, 55)], -29, 29, "wood", axis="x"))
    for sx in (-1, 1):
        for sz in (-1, 1):
            corner = [(60, 117), (70, 117), (70, 106), (72, 106), (72, 117), (70, 119), (60, 119)]
            t.add(m.prism([(sx * x, sz * z) for x, z in corner], 71, 87, "bread", axis="y"))
    rows = [("yellow",), ("red", "blue"), ("purple", "black", "orange"), ("maroon", "tank_rib", "yellow", "red"), ("orange", "blue", "purple", "tank_rib", "maroon")]
    for i, row in enumerate(rows):
        for j, sw in enumerate(row):
            centre = ((j - i / 2) * 6, 84.9, -34 - 5.2 * i)
            if (i == 4 and j != 0) or (i, j) in ((1, 0), (3, 2), (2, 2)):
                profile = [(2.9 * math.sin(k * math.pi / 6), -2.9 * math.cos(k * math.pi / 6)) for k in range(7)]
                t.add(m.lathe(profile, 8, sw, at=centre, exact=True, colours=["white", "white", sw, sw, "white"]))
            else:
                t.add(m.blob(centre, (2.9, 2.9, 2.9), sw, subdiv=1, smooth=True))
    t.add(m.blob((4, 84.9, 54), (2.9, 2.9, 2.9), "sign_white", subdiv=1, smooth=True))
    cue = lambda q: m.add((8, 85.4, 62), m.mul((20, 6.6, 108), q))                                           # it lies over the rail
    t.add(m.tube(cue(0), cue(.62), .65, "bread", segments=8, r1=1.1), m.tube(cue(.61), cue(1), 1.1, "maroon", segments=8, r1=1.5), m.tube(cue(-.006), cue(.004), .66, "blue", segments=8))
    return metres(t)


def foosball():
    t = cm("sport_table_soccer_a", 40, .5)
    t.add(m.box(-34, 34, 74, 80, -58, 58, "leaf"), pair(m.box(33, 38, 62, 94, -62, 62, "wood", bevel=.6)), m.box(-33, 33, 79, 80.8, -.6, .6, "sign_white"))
    for s in (-1, 1):
        t.add(m.box(-38, 38, 62, 94, *sorted((s * 57, s * 62)), "wood", bevel=.6), m.box(-10, 10, 79, 88, *sorted((s * 55, s * 57.8)), "black"))
    for x in (-32, 32):
        for z in (-54, 54):
            t.add(m.box(x - 5, x + 5, 0, 64, z - 5, z + 5, "wood_dark"))
    for i, (n, sw) in enumerate(((1, "red"), (2, "red"), (3, "blue"), (4, "red"), (4, "blue"), (3, "red"), (2, "blue"), (1, "blue"))):
        z = -49 + 14 * i
        out = 1 if sw == "red" else -1
        t.add(m.tube((-46, 90, z), (46, 90, z), .9, "steel", segments=7), m.tube((out * 46, 90, z), (out * 56, 90, z), 1.8, "black", segments=9))
        for k in range(n):
            x = (k - (n - 1) / 2) * 60 / (n + .6)
            t.add(m.box(x - 1.7, x + 1.7, 81.6, 93, z - 1.2, z + 1.2, sw, bevel=.4), m.blob((x, 94.6, z), (1.5, 1.8, 1.5), "skin_mid" if k % 2 else "skin_deep", subdiv=1, smooth=True))
    t.add(m.blob((6, 81.7, 8), (1.7, 1.7, 1.7), "sign_white", subdiv=1, smooth=True))
    return metres(t)


def skateboard():
    t = cm("sport_skateboard_a", 50, .2)
    zs = [0, 10, 18, 23, 27, 30, 32.6, 35, 37, 38.6, 39.7, 40.3]
    zs = [-z for z in zs[:0:-1]] + zs
    def row(z):
        q = abs(z)
        w = 10.2 if q <= 28 else 10.2 * math.sqrt(max(1 - ((q - 28) / 12.5) ** 2, .02))
        lift = 5.0 * (max(q - 23, 0) / 17.3) ** 1.6
        xs = (-1, -.72, -.3, .3, .72, 1)
        top = [(x * w, 10.2 + lift + (.7 if abs(x) == 1 else .25 if abs(x) > .5 else 0) * w / 10.2, z) for x in xs]
        return top + [(x, y - .62, z) for x, y, z in top[::-1]]
    rows = [row(z) for z in zs]
    deck = loft([[p for p in r[:6]] + [(x, y - .5, z) for x, y, z in r[6:]] for r in rows], "black", lambda i, k: "charcoal" if k < 5 else "bread" if k in (5, 11) else ("yellow" if k == 8 else "orange"), ends=("bread", "bread"))
    t.add(deck)
    for s in (-1, 1):                                         # two trucks and four wheels
        z = 22 * s
        t.add(m.box(-2.8, 2.8, 8.0, 9.25, z - 4, z + 4, "steel", bevel=.3), m.prism([(z - 2.6, 8.6), (z + 2.6, 8.6), (z + 1.4 - s * 1.2, 3.6), (z - 1.4 - s * 1.2, 3.6)], -1.9, 1.9, "steel", axis="x"))
        t.add(m.tube((-6.6, 3.5, z), (6.6, 3.5, z), 1.35, "steel", segments=8), m.tube((-10.6, 3.2, z), (10.6, 3.2, z), .55, "charcoal", segments=7), m.tube((0, 5, z + s * 1.4), (0, 8.8, z + s * .6), 1.5, "red", segments=8))
        t.add(pair(m.lathe([(0, -1.7), (1.4, -1.7), (1.4, -1.9), (2.6, -1.9), (3.2, -1.2), (3.2, 1.2), (2.6, 1.9), (1.4, 1.9), (1.2, 1.5), (0, 1.5)], 12, "yellow", at=(8.8, 3.2, z), axis="x", colours=["steel", "yellow", "yellow", "yellow", "yellow", "yellow", "yellow", "steel", "steel"])))
    return metres(t)


def chess():
    t = cm("sport_chess_board_a", 45, .2)
    t.add(m.box(-22, 22, 0, 2.4, -22, 22, "wood_dark", bevel=.4))
    for i in range(8):
        for j in range(8):
            x, z = -17.5 + 5 * i, -17.5 + 5 * j
            t.add(m.box(x - 2.5, x + 2.5, 2, 3, z - 2.5, z + 2.5, "cream" if (i + j) % 2 else "bark"))
    def man(x, z, sw, h, top):
        g = m.lathe([(0, 2.9), (1.7, 2.9), (1.6, 3.8), (.8, 4.4), (.6, h - 1.2), (1.1, h - .8), (0, h - .6)], 8, sw, at=(x, 0, z), exact=True)
        if top == "ball":
            return g + m.blob((x, h + .1, z), (1, 1.05, 1), sw, subdiv=1, smooth=True)
        if top == "tower":
            return g + m.lathe([(0, h - 1), (1.4, h - 1), (1.5, h + .7), (0, h + .7)], 8, sw, at=(x, 0, z), exact=True)
        if top == "horse":
            return g + m.move(m.prism([(-1.2, h - .9), (1.1, h - .9), (1, h + .4), (1.9, h + .6), (1.8, h + 1.5), (.4, h + 2.4), (-.8, h + 1.7)], x - .55, x + .55, sw, axis="x"), 0, 0, z)
        return g + m.lathe([(0, h - .9), (1.3, h + .8), (.5, h + 1.2), (.5, h + 1.9), (0, h + 2)], 8, sw, at=(x, 0, z), exact=True)
    order = ("tower", "horse", "cone", "cone", "cone", "cone", "horse", "tower")
    for i in range(8):
        for z, sw in ((-17.5, "black"), (17.5, "sign_white")):
            t.add(man(-17.5 + 5 * i, z, sw, 9.6 if i in (3, 4) else 7.6, order[i]))
        for z, sw in ((-12.5, "black"), (12.5 if i != 4 else 2.5, "sign_white")):
            t.add(man(-17.5 + 5 * i, z, sw, 6, "ball"))
    return metres(t)


def dominoes():
    t = cm("sport_dominoes_a", 40, .2)
    def tile(a, b, x, z, turn):
        g = m.box(-2.4, 2.4, 0, 1.4, -4.8, 4.8, "sign_white", bevel=.3) + m.box(-2, 2, 1.1, 1.7, -.15, .15, "black")
        spots = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (1, 1), (-1, 1), (1, -1), (-1, 0), (1, 0)]}
        for v, c in ((a, -2.4), (b, 2.4)):
            for sx, sz in spots[v]:
                g += m.lathe([(0, 1.1), (.42, 1.1), (.42, 1.72), (0, 1.72)], 6, "black", at=(sx * 1.2, 0, c + sz * 1.35), exact=True)
        return m.move(m.rotate(g, "y", turn), x, 0, z)
    line = ((6, 6, -20, 0, 0), (6, 4, -12.6, 0, 90), (4, 1, -2.8, 0, 90), (1, 5, 7, 0, 90), (5, 5, 14.4, 0, 0), (5, 2, 14.4, 9.8, 0), (2, 3, 14.4, 19.6, 0), (3, 0, 7, 22, 90))
    for q in line:
        t.add(tile(*q))
    for i, (a, b) in enumerate(((0, 6), (2, 4), (3, 3))):     # a hand, standing up
        t.add(m.move(m.rotate(tile(a, b, 0, 0, 0), "x", 82), -16 + 5.4 * i, 4.9, 20))
    return metres(t)


def kite():
    t = cm("sport_kite_a", 40, .2)
    quarter = lambda pts, sw: m.prism(pts if m._area2(pts) > 0 else pts[::-1], -.4, .4, sw, axis="z")
    g = quarter([(0, 6), (22, 6), (0, 30)], "red") + quarter([(0, 6), (0, 30), (-22, 6)], "yellow") + quarter([(0, 6), (0, -40), (22, 6)], "teal") + quarter([(0, 6), (-22, 6), (0, -40)], "purple")
    g += m.tube((0, -40, -.8), (0, 30, -.8), .6, "wood", segments=6) + m.tube((-22, 6, -.8), (22, 6, -.8), .6, "wood", segments=6)
    t.add(m.move(m.rotate(g, "x", -24), 0, 92, 0))
    tail = [(0, 55, 16), (6, 42, 20), (-4, 30, 24), (6, 18, 26), (-3, 7, 24), (4, 1, 14)]
    t.add(tube(tail, [.5] * 6, "cream", 6, 4))
    for i, (x, y, z) in enumerate(tail[1:-1]):
        for s in (-1, 1):
            t.add(tube([(x, y, z), (x + s * 3, y + 1, z), (x + s * 7, y + 2 * s, z)], [(.5, .6), (.6, 2.4), (.4, 3)], ("red", "yellow", "teal", "purple")[i], 6, 2, helper=(0, 0, 1)))
    t.add(m.path_tube([(0, 96, -2), (0, 60, -18), (0, 14, -26), (0, 3, -30)], .3, "sign_white", sides=5), m.tube((-5, 2.6, -30), (5, 2.6, -30), 2.6, "wood", segments=10), m.tube((-11, 2.6, -30), (11, 2.6, -30), 1, "wood_dark", segments=8))
    return metres(t)


def trophy():
    t = cm("sport_trophy_a", 60, .2)
    t.add(m.box(-9, 9, 0, 8, -9, 9, "bark", bevel=.8), m.box(-6, 6, 2, 6, 8.6, 9.8, "sign_white"), m.lathe([(0, 7.8), (7, 7.8), (6, 10), (1.8, 12), (1.6, 17), (3, 19), (8, 23), (10.4, 30), (11, 38), (11.6, 38.4), (11.6, 39.4), (10, 39.4), (9, 31), (0, 25)], 18, "lamp_amber"))
    t.add(pair(tube([(10.2, 36, 0), (17, 36.4, 0), (18, 30, 0), (13.4, 25.6, 0), (8.4, 24.4, 0)], [(1.2, .8)] * 5, "lamp_amber", 8, 4)))
    for i in range(3):
        a = 40 + 34 * i
        t.add(m.move(m.rotate(m.lathe([(0, 0), (3.6, 0), (3.6, .9), (0, .9)], 14, ("lamp_amber", "steel", "lamp_amber")[i]) + m.path_tube([(-1.6, .5, -3), (-2.4, .5, -12), (2.4, .5, -12), (1.6, .5, -3)], .7, ("blue", "red", "tank_green")[i], sides=5), "y", a), 24 - 10 * i, 0, 24 + 3 * i))
    return metres(t)


# ---------------------------------------------------------------- the clinic
def hospital_bed():
    t = cm("gear_bed_hospital_a", 45, .5)
    t.add(m.box(-46, 46, 46, 52, -100, 100, "galv"), m.box(-42, 42, 51, 64, -96, 42, "sky", bevel=2), m.move(m.rotate(m.box(-42, 42, 0, 13, 0, 58, "sky", bevel=2) + m.box(-28, 28, 11, 21, 26, 54, "sign_white", bevel=3.4), "x", -34), 0, 51, 40), m.box(-43.4, 43.4, 55, 66.4, -96.8, 6, "sign_white", bevel=2))
    for z in (-101, 101):
        t.add(m.box(-46, 46, 40, 92 if z > 0 else 80, z - 2, z + 2, "sign_white", bevel=1.6), m.box(-30, 30, 56, 76, z - 2.8, z + 2.8, "teal", bevel=1))
    for x in (-38, 38):
        for z in (-80, 80):
            t.add(m.tube((x, 12, z), (x, 47, z), 2.4, "steel", segments=8), m.lathe([(0, -2), (6, -2), (6, 2), (0, 2)], 12, "charcoal", at=(x, 6, z), axis="x"))
        t.add(m.box(x - 2, x + 2, 24, 28, -80, 80, "steel"))
    for s in (-1, 1):
        t.add(m.tube((s * 47, 82, -44), (s * 47, 82, 20), 1.6, "steel", segments=8), m.tube((s * 47, 70, -44), (s * 47, 70, 20), 1.2, "steel", segments=8), *[m.tube((s * 47, 48, z), (s * 47, 83, z), 1.4, "steel", segments=8) for z in (-44, -12, 20)])
    return metres(t)


def drip():
    t = cm("gear_drip_stand_a", 50, .3)
    for i in range(5):
        a = math.tau * i / 5
        c, d = math.cos(a), math.sin(a)
        t.add(m.tube((0, 10.4, 0), (30 * c, 7.6, 30 * d), 1.8, "steel", segments=7, r1=1.3), m.tube((29.4 * c, 3, 29.4 * d), (29.4 * c, 8.6, 29.4 * d), 1.1, "steel", segments=7), m.lathe([(0, -1.5), (3.2, -1.5), (3.2, 1.5), (0, 1.5)], 12, "charcoal", at=(29.4 * c, 3.2, 29.4 * d), axis="x", exact=True))
    t.add(m.lathe([(0, 7), (3.4, 7), (3.4, 12), (2.2, 14), (0, 14)], 10, "steel"), m.tube((0, 8, 0), (0, 108, 0), 1.7, "steel", segments=9), m.tube((0, 104, 0), (0, 189, 0), 1.2, "steel", segments=9), m.lathe([(0, 100), (2.5, 100), (2.5, 105), (0, 106)], 10, "charcoal"))
    t.add(m.path_tube([(-20, 193, 0), (-20.4, 189.4, 0), (-17, 187.6, 0), (0, 189, 0), (17, 187.6, 0), (20.4, 189.4, 0), (20, 193, 0)], .9, "steel", sides=7, up=(0, 0, 1)))
    # a soft bag: flat seams above and below, full in the middle, the fluid standing two thirds up
    rows = []
    for y, w, d in ((188.4, 1.9, .3), (186, 2.6, .3), (185, 5.8, .3), (182.4, 6.4, .5), (178, 6.6, 1.5), (173.6, 6.7, 2.2), (171, 6.8, 2.4), (166, 6.8, 2.7), (160, 6.7, 2.9), (155.6, 6.4, 2.4), (152.6, 5.6, 1.2), (150.6, 4.4, .4), (149.6, 4, .3)):
        rows.append([(17 + w * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), y, d * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in (math.tau * (i + .5) / 16 for i in range(16))])
    t.add(loft(rows, "sky", lambda i, k: "sign_white" if i < 5 or i >= 10 else ("cream" if i in (6, 7) and 2 <= k <= 4 else "sky")))
    t.add(m.tube((14.4, 146.4, 0), (14.4, 150.4, 0), .8, "blue", segments=7), m.lathe([(0, 137), (.7, 137), (1.5, 138.4), (1.5, 145), (.8, 146), (.8, 150.4), (0, 150.4)], 10, "sign_white", at=(18, 0, 0), colours=["sign_white", "sky", "sky", "sign_white", "sign_white", "sign_white"]))
    # the line: from the drip chamber through the pump, down in a loop and up to a clip on the pole
    t.add(m.path_tube(soft([(18, 137.6, 0), (18, 132, .4), (15, 126, 3), (8, 124.6, 5.2), (3, 122.6, 5.4)], 3), .42, "sign_white", sides=5), m.box(16.9, 19.1, 130.4, 133.6, -.8, 1.6, "blue", bevel=.3))
    t.add(m.box(-6.4, 6.4, 102, 123, 1.0, 9, "blue", bevel=1), m.box(-4.6, 4.6, 114, 120.6, 8, 11, "lamp_green"), *[m.box(-4.4 + 3.4 * i, -2.2 + 3.4 * i, 106.4, 108.6, 8, 11, ("sign_white", "sign_white", "lamp_red")[i]) for i in range(3)], m.box(-2.6, 2.6, 108, 117, -2.6, 1.6, "charcoal", bevel=.4))
    t.add(m.path_tube(soft([(2.6, 102.6, 5), (3.4, 92, 5.6), (7, 74, 8), (13, 62, 9), (19, 64, 7.4), (17, 77, 4.6), (9, 86, 2.4), (3.4, 88, 1.4), (2.0, 84, 3.2), (2.4, 77, 4.2)], 3), .42, "sign_white", sides=5))
    t.add(m.box(-2.2, 4.4, 86, 90, -2.2, 2.4, "charcoal", bevel=.5), m.tube((2.4, 77.4, 4.2), (2.5, 73.6, 4.4), .7, "blue", segments=7), m.tube((2.5, 74, 4.4), (2.6, 70, 4.6), .5, "cream", segments=6, r1=.3))
    return metres(t)


def crutches():
    t = cm("gear_crutches_a", 45, .3)
    for x, a in ((-10, 8), (12, -6)):
        g = []
        for s in (-1, 1):
            g += m.path_tube([(s * 1.6, 26, 0), (s * 5, 60, 0), (s * 6, 124, 0)], 1.2, "galv", sides=8, up=(0, 0, 1))
        g += m.tube((0, 3, 0), (0, 46, 0), 1.3, "steel", segments=8) + m.lathe([(0, 0), (2.4, 0), (2, 5), (0, 5)], 10, "rubber") + m.tube((-5.4, 86, 0), (5.4, 86, 0), 1.9, "charcoal", segments=9)
        g += m.box(-8.4, 8.4, 122, 128, -2.6, 2.6, "charcoal", bevel=1.6)
        t.add(m.move(m.rotate(m.rotate(g, "z", a), "x", -9), x, 0, 10))
    return metres(t)


def first_aid():
    """A green box with the white cross of a first-aid point: the red cross is a protected sign."""
    t = cm("gear_first_aid_box_a", 45, .2)
    ring = lambda y0, y1, a, b: ([(-17, y0), (17, y0)] if not a else _arc(-17 + a, y0 + a, a, 180, 270, 3) + _arc(17 - a, y0 + a, a, 270, 360, 3)) + ([(17, y1), (-17, y1)] if not b else _arc(17 - b, y1 - b, b, 0, 90, 3) + _arc(-17 + b, y1 - b, b, 90, 180, 3))
    k, y = 1.45, 7.0
    cross = [(-k, y - 4.6), (k, y - 4.6), (k, y - k), (4.6, y - k), (4.6, y + k), (k, y + k), (k, y + 4.6), (-k, y + 4.6), (-k, y + k), (-4.6, y + k), (-4.6, y - k), (-k, y - k)]
    t.add(m.prism(ring(0, 13, 1.4, 0), -7, 7, "tank_green", bevel=.7, paint_hi=dict(regions=[("sign_white", [cross])]), paint_lo=dict(regions=[("sign_white", [cross])])))
    t.add(m.prism(ring(13.6, 20, 0, 2.2), -7, 7, "tank_green", bevel=.7), m.box(-16, 16, 12.8, 13.8, -6, 6, "black"))
    t.add(m.path_tube([(-6, 19.4, 0), (-6, 22.6, 0), (-4.6, 24, 0), (4.6, 24, 0), (6, 22.6, 0), (6, 19.4, 0)], .9, "charcoal", sides=8, up=(0, 0, 1)), pair(m.box(4.8, 7.2, 19.4, 20.8, -1.6, 1.6, "charcoal", bevel=.3)))
    t.add(pair(m.box(9.6, 12.8, 10.6, 16, 6.4, 7.8, "steel", bevel=.3) + m.box(10.2, 12.2, 9.6, 11.4, 6.4, 8.2, "steel", bevel=.3)), pair(m.tube((8.6, 13.3, -7.1), (12.6, 13.3, -7.1), .7, "steel", segments=7)))
    # beside it: a bottle, a rolled bandage with its loose end, and a plaster
    t.add(m.lathe([(0, 0), (2.8, 0), (3, .4), (3, 1.6), (3, 6.6), (3, 9), (2.4, 10.6), (1.3, 11.4), (1.3, 11.8), (1.7, 11.8), (1.7, 13.6), (0, 13.8)], 12, "bark", at=(-26.6, 0, -2.6), colours=["bark", "bark", "bark", "sign_white", "bark", "bark", "bark", "bark", "sign_white", "sign_white", "sign_white"]))
    t.add(m.lathe([(0, 0), (3.6, 0), (3.8, .2), (3.8, 6.6), (3.6, 6.8), (2.9, 6.8), (2.9, 6.4), (2.2, 6.4), (2.2, 6.8), (1.4, 6.8), (1.4, 5.6), (0, 5.6)], 12, "sign_white", at=(25.4, 0, -1.6), colours=["sign_white"] * 5 + ["ash", "ash", "ash", "sign_white", "ash", "ash"]))
    t.add(ribbon([(25.4, 3.4, 2.0), (27.6, 3.4, 1.7), (30, 3.4, 2.4), (31.4, 3.4, 4.6), (30.4, 3.4, 6.4)], 6.7, .3, "sign_white", (0, 1, 0), steps=2))
    strip = _arc(4.1, 0, 1.25, -90, 90, 5) + _arc(-4.1, 0, 1.25, 90, 270, 5)
    t.add(m.move(m.rotate(m.prism(strip, 0, .45, "peach", axis="y", paint_hi=dict(regions=[("sign_white", [m.rect(-1.5, -.95, 1.5, .95)])])), "y", 12), -25, 0, 4.6))
    return metres(t)


def scale_baby():
    t = cm("gear_scale_clinic_a", 45, .3)
    t.add(m.box(-22, 22, 0, 7, -24, 24, "sign_white", bevel=1.6), m.box(-18, 18, 6.6, 8, -14, 22, "charcoal", bevel=.4), m.box(-4, 4, 6, 132, -24, -18, "sign_white", bevel=1), m.box(-18, 18, 120, 146, -25, -13, "sign_white", bevel=2), m.box(-13, 13, 129, 141, -14, -11.6, "lamp_green"))
    for i in range(3):
        t.add(disc(-8 + 8 * i, 124.6, -14, 1.7, 2.2, "teal", "z", 10))
    t.add(m.box(-1.6, 1.6, 130, 205, -24, -22, "yellow"), m.box(-8, 8, 176, 179, -25, 4, "teal", bevel=.6))
    for i in range(12):
        t.add(m.box(-1.6, .4, 148 + 4.6 * i, 148.8 + 4.6 * i, -23, -21.2, "black"))
    return metres(t)


def exam_couch():
    t = cm("gear_couch_exam_a", 45, .5)
    t.add(m.box(-32, 32, 66, 76, -92, 48, "teal", bevel=2), m.move(m.rotate(m.box(-32, 32, 0, 10, 0, 50, "teal", bevel=2), "x", -26), 0, 66, 46), m.box(-24, 24, 74.6, 77.4, -90, 46, "sign_white", bevel=.6))
    for x in (-27, 27):
        for z in (-82, 42):
            t.add(m.box(x - 2.4, x + 2.4, 0, 67, z - 2.4, z + 2.4, "sign_white"))
        t.add(m.box(x - 2, x + 2, 18, 22, -82, 42, "sign_white"), m.box(x - 2, x + 2, 60, 66, -84, 46, "sign_white"))
    for z in (-82, 42):
        t.add(m.box(-27, 27, 18, 22, z - 2, z + 2, "sign_white"))
    t.add(m.box(38, 74, 0, 20, -40, 0, "steel", bevel=1), m.box(38, 74, 19, 23, -41, 1, "black", bevel=.8), m.box(38, 74, 0, 10, -2, 26, "steel", bevel=1), m.box(38, 74, 9, 12.4, -2, 27, "black", bevel=.6))
    return metres(t)


THINGS = {
    "party_guitar_a": guitar, "party_guitar_tin_a": tin_guitar, "party_keyboard_a": keyboard, "party_drum_kit_a": drum_kit, "party_trumpet_a": trumpet,
    "party_microphone_a": microphone, "party_concertina_a": concertina, "party_shakers_a": rattles, "sport_basketball_hoop_a": basketball, "sport_tennis_set_a": tennis,
    "sport_swim_float_a": swimming, "sport_weights_bench_a": weights, "sport_table_tennis_a": table_tennis, "sport_pool_table_a": pool_table, "sport_table_soccer_a": foosball,
    "sport_skateboard_a": skateboard, "sport_chess_board_a": chess, "sport_dominoes_a": dominoes, "sport_kite_a": kite, "sport_trophy_a": trophy,
    "gear_bed_hospital_a": hospital_bed, "gear_drip_stand_a": drip, "gear_crutches_a": crutches, "gear_first_aid_box_a": first_aid, "gear_scale_clinic_a": scale_baby,
    "gear_couch_exam_a": exam_couch,
}
