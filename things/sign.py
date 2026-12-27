"""Road signs. Every symbol is drawn here from plain shapes; nothing is traced or copied.
All plates stand on the same pole as the stop sign."""
import math

from kit import mesh as m
from kit import letters

FACE, BACK = 0.066, 0.040          # the plate: front and back, as on the stop sign
LOW = 2.01                         # lower edge of every plate
MID = 2.46                         # middle of a 900 plate
SIDE = 1.20                        # triangles
RISE = SIDE * math.sqrt(3) / 2


def _post(t, top, clamps):
    """The stop sign's pole: round galvanised tube, a concrete collar, clamps behind the plate."""
    t.add(m.tube((0, 0.0, 0), (0, top, 0), 0.042, "galv", segments=6))
    for y in clamps:
        t.add(m.box(-0.07, 0.07, y - 0.025, y + 0.025, -0.061, 0.045, "galv_dark"))
    t.add(m.tube((0, 0.0, 0), (0, 0.06, 0), 0.09, "concrete", segments=8, smooth=False))


def _plate(outline, regions):
    return m.prism(outline, BACK, FACE, "galv", axis="z", paint_hi=dict(regions=regions))


def _thing(name):
    return m.Thing(name, smooth_angle=50, ao_reach=0.2, ao_strength=0.25)


def _octagon(cy, half):
    return m.ngon(0.0, cy, half / math.cos(math.radians(22.5)), 8, 22.5)


def _circle(cy, r, n=20):
    return m.ngon(0.0, cy, r, n, 90.0)


# ---------------------------------------------------------------- figures and letters, one unit high
def _four(s):
    w = 0.66
    a = w - s - 0.13                  # left edge of the upright
    outline = [(a, 0.0), (a + s, 0.0), (a + s, 0.24), (w, 0.24), (w, 0.24 + s * 0.8), (a + s, 0.24 + s * 0.8),
               (a + s, 1.0), (a - 0.05, 1.0), (0.0, 0.24 + s * 0.8), (0.0, 0.24), (a, 0.24)]
    hole = [(a, 0.24 + s * 0.8), (s * 1.18, 0.24 + s * 0.8), (a, 1.0 - s * 1.55)]
    return w, [outline, hole]


def _six(s):
    w, c, b = 0.66, 0.17, 0.63
    outline = [(c, 0.0), (w - c, 0.0), (w, c), (w, b - c), (w - c, b), (s, b), (s, 0.70), (s + 0.07, 1 - s * 1.35),
               (s + 0.17, 1 - s), (w - 0.03, 1 - s), (w - 0.03, 1.0), (c + 0.05, 1.0), (c * 0.45, 0.88), (0.0, 0.70),
               (0.0, c)]
    hole = [(s + 0.03, s), (w - s - 0.03, s), (w - s, s + 0.03), (w - s, b - s - 0.03), (w - s - 0.03, b - s),
            (s + 0.03, b - s), (s, b - s - 0.03), (s, s + 0.03)]
    return w, [outline, hole]


def _nought(s):
    return 0.66, letters._o(0.66, s)


def _letter_r(s):
    w, c, mid = 0.72, 0.17, 0.42
    outline = [(0, 0), (s, 0), (s, mid), (w * 0.46, mid), (w - s * 1.15, 0), (w, 0), (w * 0.70, mid + 0.02),
               (w, mid + c), (w, 1 - c), (w - c, 1), (0, 1)]
    hole = [(s, mid + s), (w - s - 0.06, mid + s), (w - s, mid + s + 0.06), (w - s, 1 - s - 0.06),
            (w - s - 0.06, 1 - s), (s, 1 - s)]
    return w, [outline, hole]


def _glyphs(makers, cx, cy, height, sw, stroke=0.19, gap=0.14, squeeze=1.0):
    shapes = [make(stroke) for make in makers]
    x = cx - (sum(w for w, _ in shapes) + gap * (len(shapes) - 1)) * height * squeeze / 2
    out = []
    for w, rings in shapes:
        out.append((sw, [[(x + px * height * squeeze, cy - height / 2 + py * height) for px, py in ring]
                         for ring in rings]))
        x += (w + gap) * height * squeeze
    return out


# ---------------------------------------------------------------- the signs
def yield_sign():
    """A triangle on its point, wide red border, white inside."""
    t = _thing("sign_yield_a")
    cy = LOW + RISE * 2 / 3
    tri = lambda k, cut: _rounded([(-SIDE / 2, RISE / 3), (SIDE / 2, RISE / 3), (0.0, -RISE * 2 / 3)], k, cut, cy)
    _post(t, 2.92, (2.55, 2.85))
    t.add(_plate(tri(1.0, 0.045), [("sign_white", [tri(0.985, 0.04)]), ("sign_red", [tri(0.945, 0.035)]),
                                   ("sign_white", [tri(0.57, 0.01)])]))
    return t.settle()


def _rounded(corners, k, cut, cy):
    """A triangle scaled by k about its middle, with each corner cut off by `cut`."""
    pts = [(x * k, y * k) for x, y in corners]
    out = []
    for i, p in enumerate(pts):
        for q in (pts[i - 1], pts[(i + 1) % 3]):
            d = math.hypot(q[0] - p[0], q[1] - p[1])
            out.append((p[0] + (q[0] - p[0]) * cut / d, cy + p[1] + (q[1] - p[1]) * cut / d))
    return out


def fourway():
    """The stop sign with the plate "4" under it."""
    t = _thing("sign_stop_fourway_a")
    _post(t, 2.78, (1.80, 2.22, 2.70))
    paint = [("sign_white", [_octagon(MID, 0.444)]), ("sign_red", [_octagon(MID, 0.405)])]
    paint += [("sign_white", rings) for rings in
              letters.word("STOP", 0.0, MID, 0.335, stroke=0.205, gap=0.16, squeeze=0.66)]
    t.add(_plate(_octagon(MID, 0.45), paint))
    small = [("sign_white", [m.rect(-0.198, 1.602, 0.198, 1.988)]), ("sign_red", [m.rect(-0.165, 1.635, 0.165, 1.955)])]
    small += _glyphs([_four], 0.0, 1.795, 0.268, "sign_white", stroke=0.18)
    t.add(_plate(m.rect(-0.205, 1.595, 0.205, 1.995), small))
    return t.settle()


def speed_60():
    """White disc, broad red ring, black figures."""
    t = _thing("sign_speed_60_a")
    _post(t, 2.78, (2.22, 2.70))
    paint = [("sign_red", [_circle(MID, 0.437)]), ("sign_white", [_circle(MID, 0.332)])]
    paint += _glyphs([_six, _nought], 0.0, MID, 0.345, "black", stroke=0.19, gap=0.13, squeeze=0.88)
    t.add(_plate(_circle(MID, 0.45), paint))
    return t.settle()


def no_entry():
    """Red disc with a fine white edge and a white bar."""
    t = _thing("sign_noentry_a")
    _post(t, 2.78, (2.22, 2.70))
    paint = [("sign_white", [_circle(MID, 0.442)]), ("sign_red", [_circle(MID, 0.424)]),
             ("sign_white", [m.rect(-0.30, MID - 0.078, 0.30, MID + 0.078)])]
    t.add(_plate(_circle(MID, 0.45), paint))
    return t.settle()


def _box_round(x0, y0, x1, y1, r):
    """A rectangle with rounded corners."""
    out = []
    for cx, cy, start in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(4):
            a = math.radians(start + 30 * i)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def _minibus(cx, cy, k):
    """A minibus seen from the side, its nose to the left; k is its length in metres."""
    def pt(u, v):
        return (cx + u * k, cy + v * k)

    def arch(u):
        return [pt(u + 0.125, -0.13), pt(u + 0.09, -0.05), pt(u + 0.04, -0.018), pt(u - 0.04, -0.018),
                pt(u - 0.09, -0.05), pt(u - 0.125, -0.13)]

    body = [pt(-0.50, -0.13), pt(-0.50, 0.03), pt(-0.45, 0.08), pt(-0.33, 0.24), pt(-0.27, 0.27), pt(0.42, 0.27),
            pt(0.48, 0.22), pt(0.50, 0.05), pt(0.50, -0.13)] + arch(0.29) + arch(-0.29)
    windows = [[pt(-0.385, 0.075), pt(-0.285, 0.205), pt(-0.15, 0.205), pt(-0.15, 0.075)],
               [pt(-0.10, 0.075), pt(-0.10, 0.205), pt(0.14, 0.205), pt(0.14, 0.075)],
               [pt(0.19, 0.075), pt(0.19, 0.205), pt(0.40, 0.205), pt(0.43, 0.075)]]
    out = [("sign_white", [body] + windows)]
    for u in (-0.29, 0.29):
        out.append(("sign_white", [[pt(u + 0.082 * math.cos(math.radians(30 * i)),
                                       -0.132 + 0.082 * math.sin(math.radians(30 * i))) for i in range(12)]]))
    return out


def reserve_minibus():
    """The road or bay is for minibus taxis."""
    t = _thing("sign_reserve_minibus_a")
    _post(t, 2.78, (2.22, 2.70))
    w = 0.3375
    paint = [("sign_white", [_box_round(-w + 0.012, LOW + 0.012, w - 0.012, 2.898, 0.085)]),
             ("blue", [_box_round(-w + 0.042, LOW + 0.042, w - 0.042, 2.868, 0.06)])]
    paint += _minibus(0.0, 2.66, 0.565)
    paint += _glyphs([_letter_r], 0.0, 2.27, 0.34, "sign_white", stroke=0.19)
    t.add(_plate(_box_round(-w, LOW, w, 2.91, 0.095), paint))
    return t.settle()


def _warning(name, symbol):
    """A warning triangle: red border, white ground, black symbol. Returns the finished thing."""
    t = _thing(name)
    cy = LOW + RISE / 3
    tri = lambda k, cut: _rounded([(-SIDE / 2, -RISE / 3), (SIDE / 2, -RISE / 3), (0.0, RISE * 2 / 3)], k, cut, cy)
    _post(t, 2.80, (2.20, 2.66))
    paint = [("sign_red", [tri(0.975, 0.045)]), ("sign_white", [tri(0.70, 0.012)])]
    t.add(_plate(tri(1.0, 0.05), paint + symbol))
    return t.settle()


def warn_people():
    """People on foot ahead. A walking figure."""
    def scale(ring):                 # drawn on a figure 1 unit tall, feet at 0
        return [(x * 0.555, 2.158 + y * 0.555) for x, y in ring]

    head = [(0.03 + 0.092 * math.cos(math.radians(36 * i)), 0.895 + 0.092 * math.sin(math.radians(36 * i)))
            for i in range(10)]
    body = [(-0.02, 0.78), (0.10, 0.76), (0.17, 0.62), (0.30, 0.53), (0.265, 0.475), (0.11, 0.555), (0.085, 0.60),
            (0.075, 0.44), (0.19, 0.27), (0.215, 0.015), (0.115, 0.0), (0.085, 0.22), (-0.015, 0.355), (-0.085, 0.21),
            (-0.235, 0.0), (-0.32, 0.055), (-0.165, 0.255), (-0.095, 0.44), (-0.085, 0.63), (-0.15, 0.555),
            (-0.165, 0.42), (-0.245, 0.43), (-0.23, 0.60), (-0.12, 0.735)]
    return _warning("sign_warn_people_a", [("black", [scale(head)]), ("black", [scale(body)])])


def warn_hump():
    """A speed hump ahead."""
    shape = [(-0.30, 0.0), (0.30, 0.0), (0.30, 0.042), (0.215, 0.048), (0.155, 0.085), (0.085, 0.132), (0.0, 0.148),
             (-0.085, 0.132), (-0.155, 0.085), (-0.215, 0.048), (-0.30, 0.042)]
    hump = [(x * 0.97, 2.215 + y * 1.20) for x, y in shape]
    return _warning("sign_warn_hump_a", [("black", [hump])])


def keep_left():
    """A blue disc; the white arrow points down to the left, to the side you must pass."""
    t = _thing("sign_keep_left_a")
    _post(t, 2.78, (2.22, 2.70))
    arrow = [(-0.300, 0.0), (-0.055, 0.215), (-0.055, 0.082), (0.300, 0.082), (0.300, -0.082), (-0.055, -0.082),
             (-0.055, -0.215)]                    # pointing left, then turned 45 degrees down
    k = math.sqrt(0.5)
    turned = [((x - y) * k, MID + (x + y) * k) for x, y in arrow]
    t.add(_plate(_circle(MID, 0.45), [("sign_white", [_circle(MID, 0.442)]), ("blue", [_circle(MID, 0.418)]),
                                      ("sign_white", [turned])]))
    return t.settle()


def no_parking():
    """Red ring and a red bar from upper right to lower left, behind a black P."""
    t = _thing("sign_noparking_a")
    _post(t, 2.78, (2.22, 2.70))
    k, r, w = math.sqrt(0.5), 0.395, 0.036
    bar = [((a - b) * k, MID + (a + b) * k) for a, b in ((-r, -w), (r, -w), (r, w), (-r, w))]
    height, x0 = 0.44, -0.125
    letter = [[(x0 + x * height, MID - height / 2 + y * height) for x, y in ring] for ring in letters._p(0.66, 0.22)]
    t.add(_plate(_circle(MID, 0.45), [("sign_red", [_circle(MID, 0.440)]), ("sign_white", [_circle(MID, 0.365)]),
                                      ("sign_red", [bar]), ("black", letter)]))
    return t.settle()


def warn_cattle():
    """Cattle on the road. Our own cow, walking to the right."""
    cow = [(-0.50, 0.55), (-0.46, 0.62), (-0.10, 0.63), (0.16, 0.66), (0.27, 0.71), (0.30, 0.79), (0.35, 0.79),
           (0.36, 0.73), (0.44, 0.71), (0.55, 0.56), (0.52, 0.49), (0.41, 0.53), (0.33, 0.49), (0.25, 0.34),
           (0.24, 0.0), (0.15, 0.0), (0.13, 0.29), (-0.14, 0.27), (-0.19, 0.20), (-0.27, 0.27), (-0.30, 0.18),
           (-0.27, 0.0), (-0.37, 0.0), (-0.42, 0.20), (-0.44, 0.40), (-0.455, 0.14), (-0.49, 0.14)]
    shape = [((x - 0.025) * 0.45, 2.15 + y * 0.45) for x, y in cow]
    return _warning("sign_warn_cattle_a", [("black", [shape])])


def direction_blank():
    """A green direction board on two posts, with arrows for straight on and left and room for your own places."""
    t = _thing("sign_direction_blank_a")
    w, low, high = 1.80, 2.15, 4.05
    for x in (-1.15, 1.15):
        t.add(m.box(x - 0.055, x + 0.055, 0.0, high - 0.06, -0.12, -0.01, "galv"))
        t.add(m.box(x - 0.15, x + 0.15, 0.0, 0.08, -0.21, 0.09, "concrete"))
    for y in (2.45, 3.72):
        t.add(m.box(-1.70, 1.70, y - 0.045, y + 0.045, -0.02, FACE - 0.02, "galv_dark"))
    mid = (low + high) / 2
    up = [(-1.27, 3.90), (-1.51, 3.62), (-1.345, 3.62), (-1.345, 3.27), (-1.195, 3.27), (-1.195, 3.62), (-1.03, 3.62)]
    left = [(-1.56, 2.63), (-1.29, 2.88), (-1.29, 2.71), (-0.98, 2.71), (-0.98, 2.55), (-1.29, 2.55), (-1.29, 2.38)]
    paint = [("sign_white", [_box_round(-w + 0.03, low + 0.03, w - 0.03, high - 0.03, 0.12)]),
             ("tank_green", [_box_round(-w + 0.085, low + 0.085, w - 0.085, high - 0.085, 0.09)]),
             ("sign_white", [m.rect(-w + 0.18, mid - 0.018, w - 0.18, mid + 0.018)]),
             ("sign_white", [up]), ("sign_white", [left])]
    t.add(_plate(_box_round(-w, low, w, high, 0.14), paint))
    return t.settle()


THINGS = {"sign_keep_left_a": keep_left, "sign_noparking_a": no_parking, "sign_warn_cattle_a": warn_cattle,
          "sign_direction_blank_a": direction_blank, "sign_yield_a": yield_sign, "sign_stop_fourway_a": fourway, "sign_speed_60_a": speed_60,
          "sign_noentry_a": no_entry, "sign_reserve_minibus_a": reserve_minibus, "sign_warn_people_a": warn_people,
          "sign_warn_hump_a": warn_hump}
