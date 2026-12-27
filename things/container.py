"""Shops in painted shipping containers: the raised corner blocks, the ribbed steel and the panel cut
out and propped up as a shade. Invented signs, no brands, no faces."""
import math

from kit import mesh as m
from kit import shopletters
from things.common import pot_plant
from things.home import hang, sash
from things.shop import _goods

H = 2.59                  # outside height of the box
D = 1.22                  # half of its 2.44 m width
FOOT = 0.10               # it stands on concrete blocks


def _box(t, half, wall, frame, front_paint=()):
    """The steel box: walls, floor and roof, corner posts, rails and the eight corner blocks."""
    paint = {"front": (list(front_paint), ())}
    t.add(m.walls(-half, half, FOOT, FOOT + H, -D, D, wall, paint=paint))
    top = FOOT + H
    for x in (-half, half):
        for z in (-D, D):
            sx, sz = math.copysign(1, x), math.copysign(1, z)
            t.add(m.box(*sorted((x - sx * 0.11, x + sx * 0.03)), FOOT - 0.025, top + 0.025, *sorted((z - sz * 0.11, z + sz * 0.03)),
                        frame))
            for y0, y1 in ((FOOT - 0.055, FOOT + 0.13), (top - 0.11, top + 0.055)):
                t.add(m.box(*sorted((x - sx * 0.16, x + sx * 0.065)), y0, y1,
                            *sorted((z - sz * 0.16, z + sz * 0.065)), "charcoal"))
            t.add(m.box(*sorted((x - sx * 0.40, x)), 0.0, FOOT, *sorted((z - sz * 0.34, z)), "concrete"))
    for z0, z1 in ((D - 0.06, D + 0.04), (-D - 0.04, -D + 0.06)):
        for y0, y1 in ((FOOT - 0.025, FOOT + 0.12), (top - 0.10, top + 0.025)):
            t.add(m.box(-half + 0.12, half - 0.12, y0, y1, z0, z1, frame))
    for x0, x1 in ((half - 0.06, half + 0.04), (-half - 0.04, -half + 0.06)):
        for y0, y1 in ((FOOT - 0.025, FOOT + 0.12), (top - 0.10, top + 0.025)):
            t.add(m.box(x0, x1, y0, y1, -D + 0.12, D - 0.12, frame))


def _rib(x0, x1, y0, y1, z0, z1, sw, axis):
    """One raised rib of the corrugated wall: flat on the outside, sloped at both edges."""
    if axis == "z":          # on the front or back wall, z0 the wall and z1 the outer face
        k = (x1 - x0) * 0.22
        return m.prism([(x0, z0), (x1, z0), (x1 - k, z1), (x0 + k, z1)], y0, y1, sw, axis="y", tone=-0.09)
    k = (z1 - z0) * 0.22     # on an end wall, x0 the wall and x1 the outer face
    return m.prism([(x0, z0), (x1, z0 + k), (x1, z1 - k), (x0, z1)], y0, y1, sw, axis="y", tone=-0.09)


def _ribs(t, half, sw, front=(), back=True, ends=("left", "right")):
    y0, y1 = FOOT + 0.12, FOOT + H - 0.10
    for x0, x1 in front:
        t.add(_rib(x0, x1, y0, y1, D - 0.002, D + 0.045, sw, "z"))
    if back:
        n = int((2 * half - 0.3) / 0.56)
        for i in range(n):
            x = -half + 0.22 + i * (2 * half - 0.62) / max(1, n - 1)
            t.add(_rib(x, x + 0.18, y0, y1, -D + 0.002, -D - 0.045, sw, "z"))
    for side in ends:
        s = 1 if side == "left" else -1
        for i in range(4):
            z = -D + 0.22 + i * 0.58
            t.add(_rib(s * (half - 0.002), s * (half + 0.045), y0, y1, z, z + 0.26, sw, "x"))


def _board(x0, y0, x1, y1, z, ground, regions, frame=None, deep=0.05):
    """A painted board hung on a wall; regions are in the wall's own (x, y)."""
    out = m.prism(m.rect(x0, y0, x1, y1), z, z + deep, frame or ground, axis="z",
                  paint_hi=dict(regions=[(ground, [m.rect(x0 + 0.035, y0 + 0.035, x1 - 0.035, y1 - 0.035)])]
                                + regions))
    return out


def _props(xs, half, top, z, high=0.64):
    """The back of a board on the roof: two rails, and a post with a stay and its foot at every x."""
    out = []
    for y in (top + 0.12, top + high - 0.12):
        out += m.box(-half + 0.06, half - 0.06, y - 0.03, y + 0.03, z - 0.035, z + 0.01, "wood")
    for x in xs:
        out += m.box(x - 0.035, x + 0.035, top - 0.005, top + high - 0.03, z - 0.08, z - 0.03, "wood_dark")
        out += m.bar((x, top + high - 0.16, z - 0.06), (x, top + 0.02, z - 0.62), 0.026, "wood_dark") + m.box(x - 0.07, x + 0.07, top - 0.005, top + 0.045, z - 0.70, z - 0.56, "wood_dark")
    return out


def spaza_container():
    t = m.Thing("shop_spaza_container_a", smooth_angle=42, ao_reach=0.5, ao_strength=0.32)
    half, wall, frame = 3.03, "sky", "blue"
    ox = -half
    hx0, hx1, hy0, hy1 = -2.32, -0.12, 1.02, 2.12                      # the serving hatch
    paint = [("interior", [m.rect(hx0 - ox, hy0 - FOOT, hx1 - ox, hy1 - FOOT)])]
    _box(t, half, wall, frame, paint)
    _ribs(t, half, wall, front=[(-2.82, -2.62), (0.08, 0.28), (1.62, 1.72)])
    for x in (-2.20, -1.64, -1.08, -0.52):              # the ribs go on under the counter
        t.add(_rib(x, x + 0.24, FOOT + 0.12, hy0 - 0.11, D - 0.002, D + 0.045, wall, "z"))

    # the hatch: a frame, stocked shelves, bars and a counter
    for x0, x1, y0, y1 in ((hx0 - 0.09, hx1 + 0.09, hy1, hy1 + 0.09), (hx0 - 0.09, hx0, hy0, hy1),
                           (hx1, hx1 + 0.09, hy0, hy1)):
        t.add(m.box(x0, x1, y0, y1, D - 0.01, D + 0.10, frame))
    goods = _goods()                               # the spaza's shelves, moved to this hatch
    t.add(m.move(goods, dx=0.085, dy=0.01, dz=D - 2.003))
    t.add(m.box(-0.34, -0.20, 1.10, 1.34, D - 0.003, D + 0.075, "yellow"))
    t.add(m.box(-0.36, -0.18, 1.45, 1.62, D - 0.003, D + 0.075, "lime"))
    for i in range(7):
        x = hx0 + (hx1 - hx0) * (i + 0.5) / 7
        t.add(m.bar((x, 1.34, D + 0.142), (x, hy1, D + 0.142), 0.016, "sign_white"))
    t.add(m.bar((hx0, 1.34, D + 0.126), (hx1, 1.34, D + 0.126), 0.020, "sign_white"))
    t.add(m.box(hx0 - 0.14, hx1 + 0.14, hy0 - 0.10, hy0, D - 0.01, D + 0.36, "wood"))
    for x, sw in ((-2.10, "pink"), (-1.85, "orange"), (-1.60, "lime")):
        t.add(m.tube((x, hy0, D + 0.26), (x, hy0 + 0.17, D + 0.26), 0.085, sw, segments=6, smooth=False))
        t.add(m.tube((x, hy0 + 0.17, D + 0.26), (x, hy0 + 0.205, D + 0.26), 0.055, "red", segments=6,
                     smooth=False))
    t.add(m.box(-0.66, -0.28, hy0, hy0 + 0.15, D + 0.16, D + 0.32, "bread", bevel=0.05))

    # the cut-out panel, swung up on its hinge to make shade, and its two stays
    hinge_y, out, rise = hy1 + 0.15, 0.82, 0.20

    def flap(s, h, k):
        return (s, hinge_y + rise * k + h, D - 0.005 + (out + 0.055) * k)

    t.add(m.strip([(hx0 - 0.09, 0.0), (hx1 + 0.09, 0.0)], 0.045, 0.0, 1.0, "orange", flap))
    for x in (-2.02, -1.38, -0.74):
        t.add(m.strip([(x, 0.035), (x + 0.20, 0.035)], 0.035, 0.03, 0.96, "orange", flap))
    for x in (hx0 - 0.02, hx1 + 0.02):
        t.add(m.tube((x, hinge_y - 0.34, D + 0.05), (x, hinge_y + rise * 0.86 - 0.04, D + 0.05 + out * 0.86), 0.016,
                     "charcoal", segments=4))

    # the door with its security gate
    t.add(m.box(0.48, 1.56, FOOT, 2.34, D - 0.01, D + 0.072, "navy"))
    t.add(m.box(0.62, 1.42, 1.30, 2.02, D + 0.06, D + 0.097, "interior"))
    for i in range(5):
        x = 0.55 + 0.94 * i / 4
        t.add(m.bar((x, FOOT + 0.08, D + 0.116), (x, 2.26, D + 0.116), 0.017, "sign_white"))
    for y in (0.42, 1.20, 2.14):
        t.add(m.box(0.50, 1.54, y - 0.018, y + 0.018, D + 0.06, D + 0.112, "sign_white"))
    t.add(m.box(0.40, 1.64, 0.0, FOOT + 0.02, D - 0.01, D + 0.50, "concrete"))

    # a painted board of what is sold: a loaf, a carton and eggs
    loaf = [(1.90, 1.70), (2.34, 1.70), (2.34, 1.88), (2.28, 1.97), (2.18, 2.01), (2.06, 2.01), (1.96, 1.97),
            (1.90, 1.88)]
    carton = [(2.46, 1.62), (2.68, 1.62), (2.68, 1.94), (2.57, 2.08), (2.46, 1.94)]
    eggs = [("cream", [m.ngon(x, 1.27, 0.10, 8, 0, ry=0.13)]) for x in (2.06, 2.31, 2.56)]
    t.add(_board(1.76, 1.02, 2.88, 2.20, D - 0.004, "maroon",
                 [("bread", [loaf]), ("sign_white", [carton]), ("blue", [m.rect(2.46, 1.68, 2.68, 1.80)])] + eggs,
                 frame="sign_white", deep=0.07))

    # the name, on a board standing on the roof
    top = FOOT + H
    letters = [("yellow", rings) for rings in shopletters.word("SPAZA", 0.0, top + 0.34, 0.40, stroke=0.235)]
    for sx in (-1, 1):
        letters.append(("orange", [m.ngon(sx * 1.30, top + 0.34, 0.12, 8, 22.5)]))
    t.add(_board(-1.65, top + 0.02, 1.65, top + 0.64, D - 0.10, "navy", letters, frame="sign_white", deep=0.07), _props((-1.35, 0.0, 1.35), 1.65, top, D - 0.10))

    # crates of empties and a bench
    for x0, y0, sw in ((-3.00, 0.0, "yellow"), (-2.96, 0.30, "red")):
        t.add(m.box(x0, x0 + 0.46, y0, y0 + 0.30, D + 0.14, D + 0.50, sw))
        t.add(m.box(x0 + 0.07, x0 + 0.39, y0 + 0.17, y0 + 0.23, D + 0.495, D + 0.525, "black"))
    t.add(m.box(1.90, 2.86, 0.40, 0.48, D + 0.20, D + 0.56, "wood"))
    for x in (1.98, 2.70):
        t.add(m.box(x, x + 0.08, 0.0, 0.40, D + 0.24, D + 0.52, "wood_dark"))
    return t.settle()


def _hair(style, cx, cy):
    """A hair chart: the style alone round an empty face, no features and no person."""
    face = m.ngon(cx, cy - 0.035, 0.115, 10, 90, ry=0.145)
    neck = m.rect(cx - 0.055, cy - 0.245, cx + 0.055, cy - 0.15)
    if style == "round":
        hair = [m.ngon(cx, cy + 0.035, 0.235, 14, 0, ry=0.225)]
    elif style == "braids":
        hair = [[(cx - 0.215, cy - 0.24), (cx - 0.125, cy - 0.24), (cx - 0.11, cy - 0.04), (cx - 0.075, cy + 0.08),
                 (cx + 0.075, cy + 0.08), (cx + 0.11, cy - 0.04), (cx + 0.125, cy - 0.24), (cx + 0.215, cy - 0.24),
                 (cx + 0.19, cy + 0.10), (cx + 0.11, cy + 0.20), (cx - 0.11, cy + 0.20), (cx - 0.19, cy + 0.10)]]
    elif style == "knot":
        hair = [m.ngon(cx, cy + 0.215, 0.085, 10),
                [(cx - 0.155, cy - 0.02), (cx - 0.10, cy + 0.055), (cx + 0.10, cy + 0.055), (cx + 0.155, cy - 0.02),
                 (cx + 0.14, cy + 0.10), (cx + 0.07, cy + 0.155), (cx - 0.07, cy + 0.155), (cx - 0.14, cy + 0.10)]]
    else:                     # flat top with faded sides
        hair = [[(cx - 0.11, cy + 0.05), (cx + 0.11, cy + 0.05), (cx + 0.165, cy + 0.235), (cx - 0.165, cy + 0.235)]]
    # braids hang behind, open in the middle, so the face goes on first; the others are cut out of the hair
    if style == "braids":                  # plaits: thin partings down both sides and over the crown
        plaits = [("wood_dark", [m.rect(cx + x - 0.006, cy - 0.225, cx + x + 0.006, cy + 0.07)])
                  for x in (-0.155, 0.155)]
        plaits += [("wood_dark", [[(cx + x - 0.006, cy + 0.095), (cx + x + 0.006, cy + 0.095),
                                   (cx + x * 0.5 + 0.006, cy + 0.19), (cx + x * 0.5 - 0.006, cy + 0.19)]])
                   for x in (-0.09, 0.0, 0.09)]
        return [("wood", [neck]), ("wood", [face]), ("black", hair)] + plaits
    return [("black", [h]) for h in hair] + [("wood", [neck]), ("wood", [face])]


def _scissors(cx, cy, s, sw):
    out = []
    for side in (-1, 1):
        blade = [(cx - side * 0.05 * s, cy - 0.04 * s), (cx + side * 0.30 * s, cy + 0.42 * s),
                 (cx + side * 0.36 * s, cy + 0.38 * s), (cx + side * 0.06 * s, cy - 0.06 * s)]
        ring = m.ngon(cx - side * 0.17 * s, cy - 0.26 * s, 0.14 * s, 10)
        hole = m.ngon(cx - side * 0.17 * s, cy - 0.26 * s, 0.075 * s, 8)
        stem = [(cx - side * 0.03 * s, cy + 0.01 * s), (cx - side * 0.15 * s, cy - 0.14 * s),
                (cx - side * 0.09 * s, cy - 0.17 * s), (cx + side * 0.03 * s, cy - 0.04 * s)]
        out += [(sw, [blade]), (sw, [stem]), (sw, [ring, hole])]
    return out


def salon_container():
    t = m.Thing("shop_salon_container_a", smooth_angle=42, ao_reach=0.5, ao_strength=0.32)
    half, wall, frame = 1.50, "pink", "maroon"
    ox = -half
    paint = [("interior", [m.rect(-0.42 - ox, 0.0, 0.42 - ox, 2.04)])]
    _box(t, half, wall, frame, paint)
    _ribs(t, half, wall, front=[], ends=("right",))

    # a strip curtain half across the open doorway
    for i, x in enumerate((-0.36, -0.245, -0.13, -0.015)):
        t.add(m.box(x, x + 0.075, FOOT + 0.12 + 0.05 * (i % 2), 2.15, D - 0.004, D + 0.024,
                    ("yellow", "orange")[i % 2]))
    for x0, x1, y0, y1 in ((-0.51, 0.51, 2.14, 2.23), (-0.51, -0.42, FOOT, 2.14), (0.42, 0.51, FOOT, 2.14)):
        t.add(m.box(x0, x1, y0, y1, D - 0.01, D + 0.07, "sign_white"))
    t.add(m.box(-0.58, 0.58, 0.0, FOOT + 0.02, D - 0.01, D + 0.48, "concrete"))

    # window frame and sill
    t.add(hang(sash(0.62, 1.22, 1.30, 2.02, curtain="yellow", sill="sign_white"), "front", D))

    # hair charts on the front: two to the left of the door, one under the window
    for x0, y0, style in ((-1.36, 1.46, "round"), (-1.36, 0.70, "braids"), (0.60, 0.36, "flat")):
        t.add(_board(x0, y0, x0 + 0.74, y0 + 0.66, D - 0.004, "sign_white",
                     _hair(style, x0 + 0.37, y0 + 0.35), frame="teal", deep=0.05))

    # on the end wall the passer-by sees: scissors and a comb, big, and one more style
    zs = _board(-0.80, 1.00, 0.80, 2.30, 0.0, "sign_white", _scissors(-0.30, 1.72, 1.05, "maroon")
                + [("teal", [m.rect(0.20, 1.72, 0.66, 1.86)])]
                + [("teal", [m.rect(0.215 + i * 0.09, 1.46, 0.255 + i * 0.09, 1.72)]) for i in range(5)],
                frame="teal", deep=0.04)
    m.rotate(zs, "y", 90)
    t.add(m.move(zs, half - 0.004, 0, 0))

    # the board: HAIR SALON
    top = FOOT + H
    letters = [("sign_white", rings) for rings in shopletters.word("HAIR SALON", 0.0, top + 0.32, 0.34,
                                                                   stroke=0.23, gap=0.13)]
    t.add(_board(-1.48, top + 0.02, 1.48, top + 0.60, D - 0.10, "teal", letters, frame="sign_white", deep=0.07), _props((-1.1, 1.1), 1.48, top, D - 0.10, 0.60))

    # a bench for who is waiting and a plant
    t.add(m.box(0.52, 1.44, 0.34, 0.41, D + 0.34, D + 0.66, "wood"))
    for x in (0.60, 1.29):
        t.add(m.box(x, x + 0.07, 0.0, 0.34, D + 0.38, D + 0.62, "wood_dark"))
    t.add(pot_plant(-1.28, D + 0.30, seed=9, pot="orange"))
    return t.settle()


THINGS = {"shop_spaza_container_a": spaza_container, "shop_salon_container_a": salon_container}
