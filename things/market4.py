"""Trades that need one table on the pavement or one corner of a room, in centimetres: clothes, telephones, shoes, hair, sewing.
No brand on anything, no price, no money."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.food import knife, loft, on_ground, rope, sheet
from things.gear import _soft, cord
from things.housing import foot
from things.market import glass, pocket, stool
from things.market2 import _scale, trestle, umbrella


def cloth(rows, sw, folds=5, deep=.6, n=16, colour=None, seed=1):
    """Hanging cloth: outlines (height, half width, half depth, how much it folds), soft all round."""
    ring = lambda y, w, d, k: [(w * math.cos(math.tau * i / n) * (1 + .02 * k * math.sin(3 * i + seed)), y + .5 * k * math.sin(folds * math.tau * i / n + seed), d * math.copysign(abs(math.sin(math.tau * i / n)) ** .7, math.sin(math.tau * i / n)) + deep * k * math.sin(folds * math.tau * i / n * .5 + seed) * abs(math.sin(math.tau * i / n))) for i in range(n)]
    return loft([ring(*r) for r in rows], sw, colour=colour)


def hanger(sw="charcoal"):
    """The hook at (0, 0): it hangs over a rail there; the arms are 9 to 12 cm lower."""
    return loft(rope([(-1.7, .2, 0), (-1.3, 1.6, 0), (.2, 2.2, 0), (1.6, 1.2, 0), (1.5, -.7, 0), (.2, -2.4, 0), (0, -8.6, 0)], [.42] * 7, 4, up=(0, 0, 1)), sw) + m.path_tube([(-18, -14, 0), (0, -8, 0), (18, -14, 0)], .7, sw, sides=4)


def shirt(sw, trim=None, long=56, w=22, seed=1):
    """A top on its hanger, hook at the origin."""
    body = cloth([(-9.6, 7.0, 2.2, 0), (-11.6, 13, 2.8, 0), (-14, 18.6, 3.0, 0), (-19, w - 1.5, 3.4, .1), (-32, w - 2.5, 3.4, .5), (-14 - long * .7, w - 2, 3.4, .9), (-12 - long, w - 1.0, 3.2, 1.1)], sw, seed=seed,
                 colour=(lambda i, k: trim if i in (0, 4) else None) if trim else None)
    for s in (-1, 1):
        body += loft(rope([(s * 15.5, -14.4, 0), (s * 20.5, -20, 0), (s * 25.5, -31, .4)], [(3.2, 5.0), (3.0, 6.0), (3.0, 6.6)], 7, up=(0, 0, 1)), sw)
    return hanger() + body


def dress(sw, trim, seed=1, long=92):
    body = cloth([(-9.6, 7.0, 2.2, 0), (-11.6, 12, 2.8, 0), (-14, 17.0, 3.0, 0), (-20, 17.5, 3.6, .1), (-38, 14.0, 3.4, .3), (-41, 14.0, 3.4, .3), (-60, 19, 4.0, 1.0), (-80, 24, 4.4, 1.6), (-86, 25.5, 4.6, 1.8), (-10 - long, 27, 4.8, 2.0)], sw, folds=7, seed=seed, n=20,
                 colour=lambda i, k: trim if i in (0, 4, 7) else None)
    for s in (-1, 1):
        body += loft(rope([(s * 14, -14.4, 0), (s * 18.5, -18, 0), (s * 21.5, -24, .4)], [(3.0, 4.6), (3.2, 5.6), (3.0, 5.6)], 7, up=(0, 0, 1)), sw)
    return hanger() + body


def trousers(sw, seed=1):
    out = hanger() + m.box(-17, 17, -15.6, -14, -.8, .8, "charcoal")
    out += cloth([(-14.4, 17, 2.8, 0), (-19, 17.6, 3.2, 0), (-32, 19.4, 3.8, .2), (-39, 19.6, 3.6, .2)], sw, seed=seed, colour=lambda i, k: "wood_dark" if i == 0 else None)
    for s in (-1, 1):
        out += loft([[(s * 9.4 + a * math.cos(math.tau * i / 12) + s * dx, y, d * math.sin(math.tau * i / 10)) for i in range(10)] for y, a, d, dx in ((-37, 9.8, 3.5, 0), (-60, 8.4, 3.2, .3), (-84, 7.4, 3.0, .6), (-108, 7.2, 3.0, .8))], sw)
    return out


def folded(x, y, z, w, d, sw, high=3.6, turn=0.0):
    """One folded thing in a pile: the fold to the front, soft edges."""
    line = [(-d / 2, 0), (d / 2 - 1.4, 0), (d / 2 - .3, high * .22), (d / 2, high * .5), (d / 2 - .3, high * .8), (d / 2 - 1.4, high), (-d / 2, high * .94)]
    return m.move(m.rotate(m.prism(line, -w / 2, w / 2, sw, axis="x", bevel=.5), "y", turn), x, y, z)


def shoe(sw, sole="sign_white", long=26.0, laces=True, inside="interior", n=14):
    """A shoe standing at the origin, its toe to +z."""
    k = long / 28
    F = lambda w, f, b, y: [(p[0] * k, p[1] * k, p[2] * k) for p in foot(w, f, b, y, n)]
    out = loft([F(4.5, 14.2, -13.6, 0), F(4.9, 14.7, -14.1, .7), F(4.9, 14.7, -14.1, 2.4), F(4.6, 14.2, -13.8, 2.8)], sole)
    out += loft([F(4.3, 13.8, -13.2, 2.3), F(4.6, 13.6, -13.4, (4.6, 4.4, 5)), F(4.2, 10.0, -13.2, (6.6, 6.0, 7)), F(3.9, 5.6, -13, (8.0, 7.4, 9)), F(3.4, 2.0, -12.8, (9.8, 9.0, 11.4)), F(2.9, 1.2, -12.2, (9.6, 8.8, 11.2)), F(2.6, .2, -11.8, (6, 6, 6))], sw,
                colour=lambda i, j: inside if i > 4 else None, caps=(sw, inside))
    if laces:
        for i in range(3):
            z, y = (8.6 - 2.5 * i) * k, (7.7 + .95 * i) * k
            out += m.path_tube([(-2.2 * k, y - .7, z), (0, y + .15, z + .2), (2.2 * k, y - .7, z)], .34 * k, "sign_white", sides=4)
    return out


def stall_clothes():
    t = cm("shop_stall_clothes_a", 60, .4)
    X, H = 94, 176
    for s in (-1, 1):                                         # the rail: two trestle ends, a bar, a stay
        for z in (-1, 1):
            t.add(m.tube((s * X, H - 6, z * 2.0), (s * X, 0, z * 34 - 14), 1.5, "steel", segments=6))
        t.add(m.tube((s * X, 40, -14 - 26.6), (s * X, 40, -14 + 27.4), 1.1, "steel", segments=5), m.box(s * X - 2.4, s * X + 2.4, H - 9, H + 1, -4, 4, "charcoal", bevel=.6))
    t.add(m.tube((-X - 4, H, 0), (X + 4, H, 0), 1.6, "steel", segments=8), m.tube((-X, 40, -40), (X, 40, -40), 1.1, "steel", segments=5))
    row = (dress("jac", "yellow", 1), shirt("orange", None, 54, 22, 2), shirt("sign_white", "teal", 56, 22, 3), trousers("navy", 4), dress("teal", "pink", 5), shirt("lime", None, 52, 21, 6), trousers("sand", 7), shirt("pink", "sign_white", 50, 21, 8), dress("maroon", "peach", 9))
    for i, g in enumerate(row):
        t.add(m.move(m.rotate(g, "y", (-52, -46, -50, -48, -44, -50, -46, -50, -30)[i]), -78 + 19.2 * i, H + .1, 0))
    # the tarp on the pavement, a stone on each corner; piles of folded things, shoes and hats
    rnd = random.Random(4)
    bump = [[rnd.uniform(0, 1) for _ in range(9)] for _ in range(13)]
    t.add(sheet(lambda u, v: (-98 + 196 * u, 2.3 + .9 * bump[min(12, int(u * 12.01))][min(8, int(v * 8.01))], -30 + 82 * v), 9, 4, 2.2, "blue", tone=lambda i, j: .03 * ((i + j) % 2)))
    for x, z in ((-93, 47), (93, 47), (-93, -25), (93, -25)):
        t.add(on_ground(m.blob((x, 5, z), (5.4, 3.8, 4.6), "concrete_dark", subdiv=1, jitter=.1, seed=int(x + z), smooth=False), 3.0))
    piles = (("navy", "blue", "navy", "sky"), ("sign_white", "peach", "sign_white", "sky", "lime"), ("charcoal", "ash", "charcoal"), ("yellow", "red", "orange", "yellow"))
    for i, pile in enumerate(piles):
        for k, sw in enumerate(pile):
            t.add(folded(-74 + 31 * i + rnd.uniform(-.8, .8), 3.1 + 3.5 * k, 26 + rnd.uniform(-.8, .8), 25, 30, sw, 3.7, rnd.uniform(-4, 4)))
    for i, (sw, sole) in enumerate((("red", "sign_white"), ("sign_white", "teal"))):
        for s in (-1, 1):
            t.add(m.move(m.rotate(shoe(sw, sole, n=11), "y", 6 * s), 50 + 25 * i + 5.6 * s, 3.0, 30))
    return metres(t)


def _phone(sw, screen="sky", k=1.0):
    """A plain telephone lying face up, long side along z; no maker's look."""
    part = m.prism(_soft(-3.6, -7.5, 3.6, 7.5, 1.0, 3), 0, .95, sw, axis="y", bevel=.15, paint_hi=dict(regions=[(screen, [_soft(-3.1, -6.5, 3.1, 6.5, .5, 2)])]))
    return _scale(part, k)


def stall_phone():
    """Phones mended while you wait: a lamp with a lens, a mat, tiny tools, a board of covers behind."""
    t = cm("shop_stall_phone_a", 50, .35)
    H = 76
    t.add(trestle(-62, 62, -24, 28, H))
    t.add(m.box(-63.5, 63.5, 42, H - .6, 26, 29.2, "jac_deep"), m.box(-63.5, 63.5, 42, 47, 25, 31.6, "jac_light"))
    # a big picture of what is done here: a telephone with a spanner across it
    spanner = [(-16, -2), (6, -2), (9, -5), (15, -5), (12, -2), (10, -2), (10, 2), (12, 2), (15, 5), (9, 5), (6, 2), (-16, 2)]
    c, s = math.cos(.7), math.sin(.7)
    art = [("charcoal", [_soft(-7, 49.6, 7, 73.4, 2, 3)]), ("sky", [_soft(-5.4, 53, 5.4, 71, 1, 2)]), ("orange", [[(a * c * .8 - b * s * .8, 61.5 + a * s * .8 + b * c * .8) for a, b in spanner]])]
    t.add(m.prism(m.rect(-19, 48.4, 19, 74.6), 28, 31.6, "sign_white", axis="z", paint_hi=dict(regions=art)))
    t.add(umbrella(-14, -46, 222, 64, ("jac_light", "cream"), n=8))
    # the board of covers, on two legs behind the table
    for x in (-16, 66):
        t.add(m.box(x - 2, x + 2, 0, 176, -38, -34, "wood_dark"), m.box(x - 2, x + 2, 0, 4, -52, -20, "wood_dark"))
    t.add(m.box(-20, 70, 104, 178, -34.4, -31.4, "sign_white", bevel=.6))
    looks = ("pink", "teal", "lamp_amber", "navy", "lime", "red", "jac", "sky", "charcoal", "peach")
    for i in range(7):
        for j in range(4):
            if (i, j) in ((3, 1), (6, 2)):
                continue
            x, y, sw = -12.2 + 12.4 * i, 166 - 17.4 * j, looks[(i * 3 + j * 4) % 10]
            t.add(m.prism(_soft(x - 4.4, y - 7.6, x + 4.4, y + 7.6, 1.5, 1), -31.6, -29.3, sw, axis="z", bevel=.4, paint_hi=dict(regions=[("black", [m.ngon(x, y + 4.4, 1.0, 6)])])))
            t.add(m.bar((x, y + 7.8, -32), (x, y + 7.8, -26.6), .4, "steel"))
    # on the table: the mat, a phone open with its cover beside it, the tray of parts
    t.add(m.box(-26, 22, H - .1, H + 2.0, -14, 20, "teal", bevel=.5))
    y = H + 1.9
    t.add(m.move(m.rotate(_phone("charcoal", "sky", 1.15), "y", 12), -14, y, 4))
    inside = [("galv", [m.rect(-2.9, -1.0, .8, 5.8)]), ("tank_green", [[(-2.9, -6.6), (2.9, -6.6), (2.9, 5.8), (1.4, 5.8), (1.4, -1.8), (-2.9, -1.8)]]), ("ochre", [m.rect(-2.2, -5.6, -.4, -3.4)]), ("black", [m.rect(.6, -5.8, 2.2, -3.6)]), ("galv", [m.rect(1.8, 0, 2.6, 4.4)])]
    t.add(m.move(m.rotate(_scale(m.prism(_soft(-3.6, -7.5, 3.6, 7.5, 1.0, 3), 0, .95, "sign_white", axis="y", bevel=.15, paint_hi=dict(regions=inside)), 1.15), "y", -8), 1, y, 4))
    t.add(m.move(m.rotate(m.prism(_soft(-4.1, -8.6, 4.1, 8.6, 1.1, 3), 0, 1.0, "red", axis="y", bevel=.2), "y", 32), 14, y, 6))
    holes = [(-13 + 9 * i + .8, -13 + 9 * i + 8.2, -6.4 + 6.6 * j + .6, -6.4 + 6.6 * j + 6, 2.4) for i in range(3) for j in range(2)]
    t.add(m.move(m.rotate(pocket(-13.4, 14.6, -7, 7.6, 0, 3.6, holes, "galv", "charcoal"), "x", -90), 43, H - .1, 10))
    for i, (x, z, sw) in enumerate(((34, 13, "ochre"), (43, 13, "red"), (52, 13, "steel"), (34, 6.6, "steel"), (43, 6.6, "lamp_green"), (52, 6.6, "ochre"))):
        for k in range(2):
            t.add(m.box(x - 1.6 + 2.6 * k, x + .2 + 2.6 * k, H + .8, H + 2.6 + .5 * k, z - 3.4 + .8 * k, z - 1.2 + 1.2 * k, sw))
    # small screwdrivers in a stand, a fine brush, a soldering iron
    t.add(m.box(26, 58, H - .1, H + 5, -16, -8, "wood", bevel=.6))
    for i, sw in enumerate(("red", "yellow", "blue", "lamp_green", "orange", "charcoal")):
        x = 29 + 5.2 * i
        t.add(m.tube((x, H + 4, -12), (x, H + 9, -12), .5, "steel", segments=5), m.lathe([(0, 0), (.9, 0), (1.25, 1.6), (1.1, 6.4), (.8, 7.2), (0, 7.3)], 8, sw, at=(x, H + 8.6, -12), exact=True))
    # the lamp with a ring of light round its lens, on a jointed arm
    t.add(m.lathe([(0, 0), (8, 0), (8, 1.4), (6.6, 2.6), (0, 3)], 14, "sign_white", at=(-46, H - .1, -10)))
    t.add(m.path_tube([(-46, H + 2, -10), (-48, H + 32, -13)], .9, "sign_white", sides=6), m.path_tube([(-48, H + 32, -13), (-22, H + 44, 0)], .9, "sign_white", sides=6), m.blob((-48, H + 32, -13), (1.9, 1.9, 1.9), "charcoal", smooth=True), m.blob((-22, H + 43.4, 0), (1.9, 1.9, 1.9), "charcoal", smooth=True))
    lens = m.lathe([(6.6, -1.4), (9.2, -1.6), (9.8, 0), (9.0, 1.8), (6.6, 1.4), (6.6, -1.4)], 22, "sign_white", exact=True, colours=["lamp_white", "sign_white", "sign_white", "sign_white", "sign_white"]) + glass(m.lathe([(0, -.7), (6.8, -.3), (6.8, .3), (0, .7)], 18, "glass"))
    t.add(m.move(m.rotate(m.rotate(lens, "z", 6), "x", 16), -13, H + 39.6, 3), m.tube((-22, H + 43, 0), (-20.4, H + 41, 1), 1.0, "sign_white", segments=6))
    t.add(cord([(-52, H + .8, -14), (-55, H + .7, -20), (-57, H - 3, -27.4), (-56, 40, -30), (-54, 6, -34), (-44, .8, -42)], .6, "charcoal", 3, 5))
    for i, (x, z, a) in enumerate(((-52, 12, 10), (-40, 15, -14))):         # two that wait
        t.add(m.move(m.rotate(_phone(("navy", "sign_white")[i], ("charcoal", "sky")[i], 1.15), "y", a), x, H - .1, z))
    t.add(stool(20, -62 + 4, 48, 14, "red"))
    return metres(t)


def stall_cobbler():
    """The shoe mender: a low bench, an iron last with a shoe on it upside down, mended pairs behind."""
    t = cm("shop_stall_cobbler_a", 50, .3)
    H = 46
    t.add(m.box(-58, 58, H - 5, H, -16, 24, "wood", bevel=1.0), m.box(-54, 54, 14, 16.4, -13, 21, "wood_dark"))
    for x in (-52, 52):
        for z in (-11, 19):
            t.add(m.box(x - 3, x + 3, 0, H - 4.6, z - 3, z + 3, "wood_dark"))
    t.add(m.box(-56, 56, H - 12, H - 4.6, 20.4, 23, "wood_dark"))
    # the last: an iron foot on a stem in a block of wood; the shoe lies on it, sole up, half of a new sole on
    x, z = -14, 6
    t.add(m.lathe([(0, 0), (9, 0), (9.6, 1), (9.6, 9), (8.8, 10), (0, 10)], 14, "bark", at=(x, H - .1, z), colours=["bark", "bark", "bark", "bark", "sand"]))
    t.add(m.lathe([(0, 9), (4.6, 9), (3.0, 12), (2.2, 17), (2.4, 24), (0, 24)], 12, "charcoal", at=(x, H, z)))
    iron = loft([foot(3.6, 11, -10, y, 16) for y in (0, 2.4)], "charcoal")
    t.add(m.move(m.rotate(iron, "y", 70), x, H + 22.4, z))
    up = shoe("brick_dark", "wood", 28, laces=False)
    m.rotate(up, "x", 180)
    t.add(m.move(m.rotate(up, "y", 250), x, H + 34.4, z))
    # hammer, knife, pincers, tins of tacks, thread, glue, a sheet of rubber with a sole cut out of it
    ham = m.tube((0, 0, 0), (22, 0, 0), 1.1, "wood", segments=7) + m.lathe([(0, -5.4), (2.4, -5.4), (2.4, -3.8), (1.4, -2.4), (1.6, 2), (1.0, 5.4), (0, 5.6)], 10, "steel", at=(22, 0, 0), axis="z", exact=True)
    t.add(m.move(m.rotate(ham, "y", 24), 8, H + 2.2, 15))
    cut = [(a, b) for a, _, b in foot(4.3, 12, -11, 0, 16)]
    t.add(m.prism(m.rect(-52, -12, -30, 18), H - .1, H + 1.5, "charcoal", axis="y", paint_hi=dict(regions=[("wood", [[(a - 41, b + 2) for a, b in cut]])])))
    t.add(m.move(m.rotate(knife(17, "steel", "wood"), "y", 70), -36, H + 1.4, 12))
    for i, (x, z, sw) in enumerate(((26, 14, "galv"), (36, 16, "teal"), (46, 13, "galv"))):
        t.add(m.lathe([(0, 0), (4, 0), (4, 4), (3.5, 4), (3.4, 3), (0, 3)], 12, sw, at=(x, H - .1, z), exact=True, colours=[sw, sw, sw, sw, "charcoal" if i != 1 else "ochre"]))
    for i, sw in enumerate(("sign_white", "wood_dark", "red")):
        x = 30 + 8 * i
        t.add(m.lathe([(0, 0), (2.7, 0), (2.7, .8), (1.9, 1.2), (1.9, 6), (2.7, 6.4), (2.7, 7.2), (0, 7.2)], 10, sw, at=(x, H - .1, -4), exact=True, colours=["sand", "sand", "sand", sw, "sand", "sand", "sand"]))
    t.add(m.lathe([(0, 0), (4.4, 0), (4.4, 9), (3.2, 10), (3.2, 11.4), (0, 11.4)], 12, "lamp_amber", at=(14, H - .1, -8), exact=True, colours=["lamp_amber", "lamp_amber", "lamp_amber", "galv", "galv"]), m.tube((14, H + 10, -8), (17, H + 19, -7), .6, "wood", segments=6))
    # behind: two shelves of pairs that are ready
    for x in (-54, 54):
        t.add(m.box(x - 2.4, x + 2.4, 0, 118, -38, -33.6, "wood_dark"), m.box(x - 2.4, x + 2.4, 0, 74, -23, -19, "wood_dark"))
    for y in (72, 103):
        t.add(m.box(-59, 59, y, y + 2.6, -39.4, -18.4, "wood"))
    for x in (-54, 54):
        t.add(m.box(x - 2.2, x + 2.2, 70, 104, -23, -19.6, "wood_dark"))
    pairs = (("black", "wood_dark"), ("wood", "cream"), ("red", "black")), (("navy", "sign_white"), ("brick_dark", "wood_dark"), ("teal", "sign_white"))
    for j, y in enumerate((74.4, 105.4)):
        for i, (sw, sole) in enumerate(pairs[j]):
            for s in (-1, 1):
                t.add(m.move(shoe(sw, sole, 21, laces=((i + j) % 3 == 1 - j), n=9), -36 + 36 * i + 4.7 * s, y, -29))
    # the box to sit on, a basket of offcuts, a pair that waits on the ground
    t.add(m.box(-22, 8, 0, 30, -78 + 24, -78 + 50 - 6, "teal", bevel=1.4), m.box(-23, 9, 30, 34, -55, -33 + .6, "wood", bevel=1))
    for s, a in ((-1, 14), (1, -4)):
        t.add(m.move(m.rotate(shoe("sand", "wood_dark", 26), "y", a), 34 + 6 * s, 0, 40))
    return metres(t)


def barber_chair():
    """One place in a barber's shop: the chair turned to the door, the mirror with its shelf behind it."""
    t = cm("shop_barber_chair_a", 50, .35)
    # the cabinet, the shelf, the mirror with its lamps
    zb = -58
    t.add(m.box(-46, 46, 6, 80, zb, zb + 22, "wood", bevel=.8), m.box(-43, 43, 0, 6.4, zb + 2, zb + 19, "charcoal"), m.box(-49, 49, 79.6, 84, zb - 1, zb + 27, "sign_white", bevel=1.0))
    for i in range(3):
        a = -44 + 29.6 * i
        t.add(m.box(a, a + 28.4, 9, 76, zb + 21.6, zb + 24, "cream", bevel=.6), m.box(a + 9, a + 19.4, 66, 68, zb + 23.6, zb + 26.6, "steel"))
    t.add(m.box(-45, 45, 83.6, 198, zb, zb + 5, "charcoal", bevel=1.0))
    shine = [("sign_white", [[(-26, 110), (-20, 110), (10, 170), (4, 170)]]), ("sign_white", [[(-14, 110), (-11.4, 110), (18.6, 170), (16, 170)]])]
    t.add(m.prism(m.rect(-40, 92, 40, 193), zb + 4, zb + 7.0, "sky", axis="z", paint_hi=dict(regions=shine), tone=.08))
    for s in (-1, 1):
        for i in range(5):
            t.add(m.lathe([(0, 0), (1.6, 0), (2.4, 1.6), (1.6, 3.6), (0, 4.0)], 9, "lamp_white", at=(s * 42.5, 98 + 22 * i, zb + 4.6), axis="z", exact=True))
    # on the shelf: clippers on their stand, combs in a jar, a spray bottle, a brush, towels
    y = 83.9
    clip = m.box(-2.6, 2.6, 0, 13, -2, 2, "charcoal", bevel=.9) + m.box(-2.4, 2.4, 12.6, 15.2, -1.2, 1.4, "steel", bevel=.3) + m.box(-.7, .7, 4, 7.6, 1.6, 2.6, "red")
    for q in range(5):
        clip += m.box(-2.2 + .95 * q, -1.7 + .95 * q, 15, 16.4, -.4, .6, "steel")
    t.add(m.box(-18, -2, y, y + 2.6, zb + 9, zb + 19, "steel", bevel=.6), m.move(m.rotate(clip, "x", -9), -10, y + 2.2, zb + 14))
    t.add(cord([(-10, y + 3.6, zb + 12), (-10, y + 3.2, zb + 8), (-20, y + .8, zb + 9), (-30, y + .8, zb + 14), (-47, y + .7, zb + 9), (-50.6, y - 4, zb + 8), (-50, 40, zb + 6), (-48, 14, zb + 4)], .55, "black", 3, 5))
    t.add(m.lathe([(0, 0), (3.6, 0), (3.6, 11), (3.1, 11), (3.1, 9), (0, 9)], 12, "teal", at=(8, y, zb + 14), exact=True))
    for i, (dx, dz, sw) in enumerate(((-1.4, 0, "charcoal"), (1.2, .8, "red"), (.4, -1.2, "sign_white"))):
        t.add(m.move(m.rotate(m.box(-1.5, 1.5, 0, 17, -.35, .35, sw), "z", (8, -9, 2)[i]), 8 + dx, y + 3, zb + 14 + dz))
    t.add(m.lathe([(0, 0), (3.8, 0), (4, 1), (4, 10), (1.4, 13.4), (1.4, 15), (0, 15)], 12, "sky", at=(20, y, zb + 13), exact=True), m.box(18.6, 25, y + 14.4, y + 17, zb + 12, zb + 14, "sign_white", bevel=.4))
    for i, sw in enumerate(("sign_white", "jac_light", "sign_white")):
        t.add(folded(36, y + 3.1 * i - .05, zb + 13, 19, 16, sw, 3.3, (2, -3, 1)[i]))
    t.add(m.lathe([(0, 0), (2.6, 0), (2.6, 6), (0, 6.4)], 10, "wood", at=(-30, y, zb + 14), exact=True), m.lathe([(0, 6), (2.4, 6), (3.6, 12), (0, 12.6)], 10, "cream", at=(-30, y, zb + 14), exact=True))
    # the chair
    c = m.lathe([(0, 0), (27, 0), (28, 1), (28, 2.4), (24, 4), (8, 5.4), (7, 7), (0, 7)], 14, "steel") + m.tube((0, 6, 0), (0, 30, 0), 6.4, "steel", segments=12) + m.tube((0, 27, 0), (0, 38, 0), 8.4, "charcoal", segments=12)
    c += m.box(-24, 24, 37, 42, -24, 22, "charcoal", bevel=1) + m.box(-25, 25, 41.6, 52, -22, 27, "maroon", bevel=3.4)
    back = m.box(-24, 24, 0, 48, -5, 5, "maroon", bevel=3.4) + m.box(-21, 21, 3, 45, -7.4, -4.4, "charcoal", bevel=1.0)
    for x in (-8, 8):
        back += m.tube((x, 46, -1), (x, 58, -1), 1.0, "steel", segments=6)
    back += m.box(-13, 13, 55, 67, -4, 4, "maroon", bevel=3)
    for yy in (16, 32):                                       # stitched across
        back += m.box(-20.6, 20.6, yy - .5, yy + .5, 4.4, 5.9, "seat")
    c += m.move(m.rotate(back, "x", -11), 0, 48, -21)
    for s in (-1, 1):
        c += m.path_tube([(s * 27, 40, 14), (s * 28.6, 52, 16), (s * 28.6, 67, 14), (s * 28.6, 67, -16), (s * 27, 56, -25)], 1.5, "steel", sides=7) + m.box(*sorted((s * 25.4, s * 31.6)), 67, 71.4, -17, 16, "maroon", bevel=1.8) + m.box(*sorted((s * 24, s * 28)), 38.4, 41.6, 11, 17, "steel")
        c += m.tube((s * 14, 40, 20), (s * 14, 17, 42), 1.4, "steel", segments=7)
    c += m.move(m.rotate(m.box(-20, 20, -1.4, 1.4, -8, 8, "steel", bevel=.8), "x", 28), 0, 16.4, 43) + m.box(-20.6, 20.6, 11.8, 14.4, 49, 51.6, "charcoal", bevel=.5)
    c += m.tube((0, 34, -3), (31, 30, -10), 1.1, "steel", segments=6) + m.blob((32, 29.8, -10), (2.4, 2.4, 2.4), "charcoal", smooth=True)
    t.add(m.move(m.rotate(c, "y", 32), 4, 0, 16))
    return metres(t)


def sewing_table():
    """A tailor's table: the machine at work on a length of print, rolls of cloth behind it."""
    t = cm("shop_sewing_table_a", 50, .3)
    H = 74
    t.add(m.box(-60, 60, H - 3.4, H, -34, 26, "wood", bevel=.7), m.box(-54, 54, H - 12, H - 3, -29, 20, "wood_dark"))
    for x in (-54, 54):
        t.add(m.box(x - 2.4, x + 2.4, 0, H - 3, -30, -25, "charcoal"), m.box(x - 2.4, x + 2.4, 0, H - 3, 16, 21, "charcoal"), m.box(x - 1.6, x + 1.6, 12, 16, -26, 17, "charcoal"))
    t.add(m.box(-52.6, 52.6, 12, 16, -7, -4, "charcoal"))
    # the machine: bed, pillar, arm, head, needle, hand wheel, thread
    M, y = "sign_white", H - .1
    x0 = -30
    t.add(m.box(x0 - 4, x0 + 44, y, y + 7, -9, 9, M, bevel=1.2), m.box(x0 + 29, x0 + 43, y + 6, y + 30, -6.6, 6.6, M, bevel=2.0), m.box(x0 - 1, x0 + 43, y + 24, y + 35, -6, 6, M, bevel=2.4), m.box(x0 - 2, x0 + 9, y + 15, y + 33, -5.4, 6.4, M, bevel=2.0))
    t.add(m.box(x0 + 1, x0 + 41, y + 28, y + 30.6, 5.4, 6.8, "teal"), m.box(x0 - 3, x0 + 12, y + 6.6, y + 7.8, -4, 5, "steel"))
    t.add(m.tube((x0 + 3.4, y + 8, .4), (x0 + 3.4, y + 16, .4), .5, "steel", segments=6), m.tube((x0 + 5.6, y + 10, .4), (x0 + 5.6, y + 16, .4), .8, "steel", segments=6), m.box(x0 + 2.4, x0 + 7.2, y + 8.4, y + 10.2, -2, 3.4, "steel", bevel=.3))
    t.add(m.lathe([(0, 0), (6.8, 0), (7.4, .8), (7.4, 2.6), (6.4, 3.2), (0, 3.2)], 14, "charcoal", at=(x0 + 42.6, y + 26, 0), axis="x"), m.tube((x0 + 45.4, y + 26, 0), (x0 + 47.4, y + 26, 0), 2.2, "steel", segments=8))
    for i, sw in enumerate(("lamp_amber", "pink")):
        q = x0 + 26 + 8 * i
        t.add(m.tube((q, y + 34, 0), (q, y + 43, 0), .5, "steel", segments=5), m.lathe([(0, 0), (2.4, 0), (2.2, .8), (1.9, 6.0), (2.2, 6.8), (0, 6.8)], 10, sw, at=(q, y + 34.8, 0), exact=True, colours=["cream", "cream", sw, "cream", "cream"]))
    t.add(m.path_tube([(x0 + 26, y + 41, .6), (x0 + 14, y + 37, 1), (x0 + 5, y + 34.4, 5), (x0 + 3.6, y + 24, 7.0), (x0 + 3.4, y + 14, 2)], .22, "lamp_amber", sides=3))
    t.add(m.lathe([(0, 0), (2.6, 0), (2.4, 1.6), (0, 1.6)], 10, "charcoal", at=(x0 + 36, y + 19, 6.2), axis="z", exact=True))
    # the cloth under the needle: it lies on the table and hangs over the front in folds
    def lie(u, v):
        s = 60 * v
        x = x0 + 3 + (u - .5) * (26 + 10 * max(0, v - .4))
        wave = math.sin(u * 15 + 1)
        if s < 14:
            return (x, y + 8.8, -9 + s)
        if s < 32:
            q = (s - 14) / 18
            return (x, y + 8.8 - 6.4 * q * q * (3 - 2 * q) + .5 * wave * q, 5 + 22.6 * q)
        return (x + .8 * wave, y + 2.4 - (s - 32) * 1.02, 27.8 + 1.0 * wave * (s - 32) / 28 + min(1.2, (s - 32) * .5))
    t.add(sheet(lie, 11, 12, .9, "jac_deep", colour=lambda i, j: "sign_white" if (i % 3 == 1 and j % 2 == 0) else None))
    # rolls of cloth on a low rack at the back
    for x in (-55, 55):
        t.add(m.box(x - 1.6, x + 1.6, H - .2, H + 40, -33, -30, "wood_dark"), m.box(x - 1.6, x + 1.6, H - .2, H + 26, -14, -11.4, "wood_dark") if x > 0 else [])
    t.add(m.box(-56.6, 56.6, H + 27, H + 29.4, -33.4, -12, "wood"), m.box(52, 56.6, H + 26.4, H + 29, -14.6, -11.2, "wood_dark"), m.box(-56.6, -53.4, H - .2, H + 28, -14.4, -11.4, "wood_dark"))
    for i, (sw, band, yy, z, r, x) in enumerate((("orange", "yellow", 34.8, -27.4, 5.5, 0), ("teal", "sign_white", 34.6, -17.4, 5.3, 2), ("pink", "maroon", 43.8, -22.4, 5.4, -3))):
        L = 47
        t.add(m.lathe([(0, -L - 5), (1.7, -L - 5), (1.7, -L), (r * .97, -L), (r, -L + .6), (r, -L * .72), (r, -L * .64), (r, L * .64), (r, L * .72), (r, L - .6), (r * .97, L), (1.7, L), (1.7, L + 5), (0, L + 5)], 18, sw, at=(x, H + yy - .2, z), axis="x", exact=True, colours=["wood_dark", "sand", band, sw, sw, band, sw, band, sw, sw, band, "sand", "wood_dark"]))
    # shears, a pin cushion, a tape measure, reels, chalk
    for s in (-1, 1):
        blade = m.prism([(0, -.8), (11, -.2), (11.4, .2), (0, .8)], .4 * (s > 0), .7 + .4 * (s > 0), "steel", axis="y") + m.path_tube([(0, .6, 0), (-3, .7, s * 1.2), (-6, .8, s * 3.2), (-9.4, .8, s * 2.8), (-9.6, .8, s * .9), (-6, .8, s * .8), (-3, .7, s * .4)], .55, "red", sides=5)
        t.add(m.move(m.rotate(m.rotate(blade, "y", 7 * s), "y", 24), 30, y + .1, 16))
    t.add(m.lathe([(0, 0), (3, 0), (4.4, 2), (3.8, 4.6), (1.2, 5.4), (0, 5.0)], 12, "maroon", at=(46, y, 8), exact=True))
    for i in range(6):
        a = i * 1.1
        t.add(m.tube((46 + 1.6 * math.cos(a), y + 4.4, 8 + 1.6 * math.sin(a)), (46 + 2.8 * math.cos(a), y + 7.6, 8 + 2.8 * math.sin(a)), .16, "steel", segments=4, exact=True), m.blob((46 + 2.9 * math.cos(a), y + 7.8, 8 + 2.9 * math.sin(a)), (.5, .5, .5), ("yellow", "sign_white", "sky")[i % 3], subdiv=0))
    t.add(m.path_tube([(20, y + .5, 21), (28, y + .5, 23.4), (36, y + .5, 21.4), (42, y + .6, 24), (43.6, y - .2, 27), (44, y - 9, 27.4), (43, y - 24, 27.4)], .7, "yellow", sides=4))
    for i, sw in enumerate(("red", "sky", "lime", "sign_white", "purple")):
        t.add(m.lathe([(0, 0), (2, 0), (2, .6), (1.5, .9), (1.5, 4.2), (2, 4.5), (2, 5.1), (0, 5.1)], 9, sw, at=(26 + 5.4 * i, y, -6), exact=True, colours=["sand", "sand", "sand", sw, "sand", "sand", "sand"]))
    # the pedal on the floor, the stool pushed in
    t.add(m.prism([(-8, 0), (8, 0), (8, 3), (-8, 7)], x0 - 2, x0 + 14, "charcoal", axis="x", bevel=.6))
    t.add(cord([(x0 + 40, y + 3, -8.6), (x0 + 42, y + 2.6, -14), (x0 + 44, y - 1, -36), (x0 + 40, 40, -37), (x0 + 24, 3, -26), (x0 + 10, 1.2, -14), (x0 + 6, 3, -7)], .5, "black", 3, 5))
    return metres(t)


THINGS = {
    "shop_stall_clothes_a": stall_clothes, "shop_stall_phone_a": stall_phone, "shop_stall_cobbler_a": stall_cobbler,
    "shop_barber_chair_a": barber_chair, "shop_sewing_table_a": sewing_table,
}
