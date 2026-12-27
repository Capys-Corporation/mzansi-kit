"""Shops. A spaza run from the front of a house: serving hatch with burglar
bars, painted walls and our own hand-lettered board. No brands."""
import random

from kit import mesh as m
from kit import letters
from things.common import corrugations, opening, pot_plant
from things.home import back_door, downpipe, hang, sash, vent, waste

X, Z = 2.8, 2.0              # half width, half depth of the house
H_BACK, H_FRONT = 2.45, 2.80


def _goods():
    """What you see on the shelves behind the bars."""
    rnd = random.Random(11)
    out = []
    colours = ["red", "blue", "lime", "sign_white", "orange", "sky", "yellow", "pink"]
    for shelf in (1.07, 1.40, 1.72):
        x = -2.04
        while x < -0.62:
            w = rnd.choice((0.18, 0.23, 0.28))
            h = rnd.choice((0.15, 0.20, 0.25))
            if shelf > 1.5:
                h = min(h, 0.20)
            sw = rnd.choice(colours)
            if rnd.random() < 0.3:
                out += m.tube((x + 0.07, shelf, Z + 0.045), (x + 0.07, shelf + h * 0.9, Z + 0.045), 0.055, sw,
                              segments=6, smooth=False)
                x += 0.19
            else:
                out += m.box(x, x + w, shelf, shelf + h, Z, Z + 0.075, sw)
                x += w + 0.055
    for shelf in (1.37, 1.69):
        out += m.box(-2.10, -0.45, shelf, shelf + 0.03, Z, Z + 0.10, "wood")
    return out


def _sign():
    cx, cy, w, h = -0.15, 3.09, 2.9, 0.66
    letters_ = [("sign_red", rings) for rings in letters.word("SPAZA", cx, cy, 0.42, stroke=0.235)]
    paint = [("blue", [m.rect(cx - w / 2 + 0.04, cy - h / 2 + 0.04, cx + w / 2 - 0.04, cy + h / 2 - 0.04)]),
             ("sign_white", [m.rect(cx - w / 2 + 0.11, cy - h / 2 + 0.11, cx + w / 2 - 0.11, cy + h / 2 - 0.11)])]
    for sx in (-1, 1):
        paint.append(("yellow", [m.ngon(cx + sx * 1.17, cy, 0.10, 8, 22.5)]))
    out = m.prism(m.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), Z + 0.27, Z + 0.33, "wood_dark",
                  axis="z", paint_hi=dict(regions=paint + letters_))
    return out


def spaza():
    t = m.Thing("shop_spaza_house_a", smooth_angle=45, ao_reach=0.55, ao_strength=0.34)
    dado, line = 0.90, 0.95

    def band(width):
        return [("teal", [m.rect(0, 0, width, dado)]), ("sign_white", [m.rect(0, dado, width, line)])]

    ox = -X
    front = band(2 * X) + opening(-2.15, 1.05, -0.40, 2.05, ox)
    front += [("blue", [m.rect(0.72 - ox, 0.0, 1.66 - ox, 2.08)]),
              ("navy", [m.rect(0.83 - ox, 1.20, 1.55 - ox, 1.92), m.rect(0.88 - ox, 1.25, 1.50 - ox, 1.87)]),
              ("navy", [m.rect(0.83 - ox, 0.22, 1.55 - ox, 1.02), m.rect(0.88 - ox, 0.27, 1.50 - ox, 0.97)])]
    # a sliced loaf, hand painted on the side wall for those who pass
    mural = [("sign_white", [m.rect(1.00, 1.12, 3.00, 2.12)]),
             ("bread", [[(1.28, 1.42), (2.72, 1.42), (2.72, 1.74), (2.60, 1.90), (2.40, 1.96), (1.60, 1.96),
                         (1.40, 1.90), (1.28, 1.74)]])]
    mural += [("sign_white", [[(x, 1.56), (x + 0.08, 1.56), (x + 0.22, 1.82), (x + 0.14, 1.82)]])
              for x in (1.60, 1.96, 2.32)]
    mural += [("red", [m.rect(1.28, 1.22, 2.72, 1.32)])]
    paint = {"front": (front, [((0.02, 2.2), (5.58, 2.2))]),
             "left": (band(2 * Z) + mural, ()), "right": (band(2 * Z), ()), "back": (band(2 * X), ())}
    t.add(m.walls(-X, X, 0.0, H_BACK, -Z, Z, "yellow", paint=paint, levels=(0.35,), skip=("bottom",)))
    t.add(m.painted_wall((-X, 0.0, -Z), (1, 0, 0), (0, 0, 1), 2 * X, 2 * Z, "concrete"))     # floor
    wedge = [(-Z, H_BACK), (Z, H_BACK), (Z, H_FRONT + 0.028), (-Z, H_BACK + 0.028)]       # right up to the sheet
    t.add(m.prism(wedge, -X, X, "yellow", axis="x"))

    # the hatch: frame, shelves, goods, counter, bars
    for x0, x1, y0, y1 in ((-2.24, -0.31, 2.05, 2.14), (-2.24, -2.15, 1.05, 2.05), (-0.40, -0.31, 1.05, 2.05)):
        t.add(m.box(x0, x1, y0, y1, Z - 0.01, Z + 0.17, "wood_dark"))
    t.add(m.box(-2.32, -0.23, 0.96, 1.05, Z - 0.01, Z + 0.36, "wood"))
    for x in (-2.05, -0.55):
        t.add(m.prism([(Z, 0.72), (Z + 0.28, 0.96), (Z, 0.96)], x - 0.025, x + 0.025, "wood_dark", axis="x"))
    t.add(m.move(_goods(), 0, 0, -0.003))
    for i in range(9):
        x = -2.15 + 1.75 * (i + 0.5) / 9
        t.add(m.bar((x, 1.27, Z + 0.152), (x, 2.05, Z + 0.152), 0.017, "sign_white"))
    for y in (1.27, 1.63):
        t.add(m.bar((-2.15, y, Z + 0.136), (-0.40, y, Z + 0.136), 0.020, "sign_white"))
    # two sweet jars and a loaf on the counter
    for x, sw in ((-1.95, "pink"), (-1.70, "orange")):
        t.add(m.tube((x, 1.05, Z + 0.26), (x, 1.21, Z + 0.26), 0.088, sw, segments=6, smooth=False))
        t.add(m.tube((x, 1.21, Z + 0.26), (x, 1.245, Z + 0.26), 0.06, "red", segments=6, smooth=False))
    t.add(m.box(-0.88, -0.52, 1.05, 1.19, Z + 0.17, Z + 0.33, "bread", bevel=0.05))

    # tin awning over the hatch, propped on two stays
    wave = corrugations(-2.36, -0.19, 0.31, 0.030)
    t.add(m.strip(wave, 0.014, 0.0, 1.0, "galv",
                  lambda s, h, k: (s, 2.245 - 0.11 * k + h, Z - 0.005 + 0.585 * k)))
    for x in (-2.30, -0.25):
        t.add(m.tube((x, 1.92, Z + 0.006), (x, 2.145, Z + 0.52), 0.018, "charcoal", segments=4))

    t.add(_sign())
    for x in (-1.35, -0.15, 1.05):                       # the board stands on the beam, with stays to the roof behind
        t.add(m.box(x - 0.03, x + 0.03, 2.78, 3.38, Z + 0.225, Z + 0.275, "wood_dark"))
        t.add(m.bar((x, 3.28, Z + 0.25), (x, 2.80, Z - 0.50), 0.024, "wood_dark"), m.box(x - 0.07, x + 0.07, 2.775, 2.86, Z - 0.56, Z - 0.44, "wood_dark"))

    # door with a security gate, and its step
    t.add(m.prism([(0.63, 0.0), (0.72, 0.0), (0.72, 2.08), (1.66, 2.08), (1.66, 0.0), (1.75, 0.0), (1.75, 2.17),
                   (0.63, 2.17)], Z - 0.01, Z + 0.09, "sign_white", axis="z"))
    for i in range(6):
        x = 0.74 + 0.90 * i / 5
        t.add(m.bar((x, 0.08, Z + 0.067), (x, 2.08, Z + 0.067), 0.017, "black"))
    for y in (0.35, 1.12, 1.86):
        t.add(m.bar((0.72, y, Z + 0.05), (1.66, y, Z + 0.05), 0.024, "black"))
    t.add(m.box(1.50, 1.58, 1.04, 1.13, Z + 0.06, Z + 0.10, "ochre"))
    t.add(m.box(0.60, 1.80, 0.0, 0.09, Z - 0.01, Z + 0.42, "concrete"))

    t.add(hang(sash(1.95, 1.20, 2.55, 1.90, curtain="lime", bars=3), "front", Z))
    t.add(hang(sash(-0.55, 1.15, 0.45, 1.95, curtain="orange", bars=5), "right", -X, -0.3))

    # the back of the house: the kitchen, for this is where the family lives
    back = back_door(1.20, "teal", "tank_rib", gate="black") + sash(-0.75, 1.15, 0.35, 1.95, net="sign_white", bars=5) + sash(-2.10, 1.45, -1.60, 1.95, panes=1) + waste(-0.20, 0.70) + waste(-1.85, 0.50) + vent(0.62, 0.30) + vent(-1.2, 0.30)
    t.add(hang(back, "back", -Z), m.box(-X - 0.16, X + 0.16, 2.375, 2.468, -Z - 0.29, -Z - 0.18, "galv_dark"), hang(downpipe(2.55, 2.40, 0.235, "galv"), "back", -Z))

    # a bench for the regulars, two crates, a plant
    t.add(m.box(1.82, 2.74, 0.40, 0.48, Z + 0.18, Z + 0.56, "wood"))
    for x in (1.90, 2.62):
        t.add(m.box(x, x + 0.07, 0.0, 0.40, Z + 0.22, Z + 0.52, "wood_dark"))
    for x0, y0, sw in ((-2.74, 0.0, "red"), (-2.70, 0.297, "blue")):
        t.add(m.box(x0, x0 + 0.46, y0, y0 + 0.30, Z + 0.10, Z + 0.46, sw))
        t.add(m.box(x0 + 0.07, x0 + 0.39, y0 + 0.17, y0 + 0.23, Z + 0.455, Z + 0.485, "black"))
    t.add(pot_plant(0.42, Z + 0.24, seed=5))

    # corrugated iron roof, held down with stones the way it is done
    def roof(s, h, k):
        z = Z + 0.28 - k * (2 * Z + 0.52)
        y = 2.835 + (z - Z) * (H_FRONT - H_BACK) / (2 * Z)
        return (s, y + h, z)

    t.add(m.strip(corrugations(-X - 0.18, X + 0.18, 0.46, 0.050), 0.016, 0.0, 1.0, "galv", roof))
    t.add(m.box(-X - 0.18, X + 0.18, 2.75, 2.862, Z + 0.22, Z + 0.28, "wood_dark"))
    rnd = random.Random(4)
    for x, z in ((-2.3, 0.9), (-0.9, -0.6), (0.7, 0.5), (2.2, -1.0)):
        y = 2.835 + (z - Z) * (H_FRONT - H_BACK) / (2 * Z) + 0.080
        t.add(m.blob((x, y, z), (0.17, 0.09, 0.13), "concrete_dark", subdiv=0, jitter=0.3,
                     seed=rnd.randrange(99)))
    t.add(m.box(-1.6, -1.38, 2.655, 2.79, -0.25, -0.14, "brick"))
    return t.settle()


THINGS = {"shop_spaza_house_a": spaza}
