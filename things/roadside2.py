"""More road signs and street things, in metres. Every symbol is drawn here from plain shapes; nothing is traced or copied."""
import math
import random

from kit import mesh as m
from kit import letters
from things.build import brick_box
from things.common import corrugations
from things.housing import loft
from things.sign import BACK, FACE, LOW, MID, _box_round, _circle, _glyphs, _nought, _plate, _post, _thing, _warning
from things.street import _hood


def warn_antelope():
    """Wild animals on the road. Our own buck, leaping to the right."""
    buck = [(33, 73), (30, 77.5), (21, 83.5), (15, 86), (6, 91), (8.5, 83), (6, 74), (1, 65), (-8, 58), (-22, 51), (-31, 48.5), (-37, 42), (-42, 41), (-37.5, 37.5), (-38, 28),
            (-43, 18), (-55, 5), (-50, 1.5), (-36, 13), (-29, 22), (-18, 28), (-6, 32), (9, 38), (17, 36), (17, 27), (10, 19), (13.5, 15), (23, 25), (24.5, 38), (36.5, 41), (36.5, 27), (41.5, 26.5),
            (42.5, 46), (28, 48.5), (23.5, 56), (23, 66), (27, 71)]
    leg = [(-34, 33), (-26, 24), (-28, 14), (-38, 3), (-33, 0), (-22, 12), (-19, 27)]
    horns = [[(x + a, y) for x, y in ((12, 84), (5.5, 93), (9.5, 101), (5, 111), (8.4, 112), (13.6, 101), (9.6, 93.5), (16, 85))] for a in (0,)]
    k = .0047
    shape = lambda ring: [((x + 3) * k, 2.145 + y * k) for x, y in ring]
    return _warning("sign_warn_antelope_a", [("black", [shape(r)]) for r in (buck, leg, *horns)])


def _child(x0, y0, k, skirt):
    """A child who runs to the right, one unit high with the feet at 0: a round head, a satchel on the back."""
    at = lambda ring: [(x0 + x * k, y0 + y * k) for x, y in ring]
    head = [(.06 + .125 * math.cos(math.tau * i / 12), .865 + .125 * math.sin(math.tau * i / 12)) for i in range(12)]
    top = [(.10, .73), (.17, .62), (.33, .645), (.34, .575), (.15, .545), (.115, .60)]
    foot, heel, bag = [(.175, .145), (.29, .145), (.29, .075), (.105, .075)], [(-.31, .13), (-.37, .215), (-.335, .24), (-.30, .21)], [(-.235, .47), (-.245, .70), (-.11, .71), (-.08, .735)]
    if skirt:
        body = top + [(.115, .46), (.205, .32), (.168, .32)] + foot + [(.095, .32), (-.07, .32), (-.12, .22)] + heel + [(-.17, .27), (-.15, .32), (-.215, .32), (-.125, .46)] + bag
    else:
        body = top + [(.115, .42), (.17, .33)] + foot + [(.095, .285), (-.02, .35), (-.10, .23)] + heel + [(-.185, .27), (-.12, .42)] + bag
    return [("black", [at(body)]), ("black", [at(head)])]


def warn_children():
    """Children on the road. Our own two, running to the right."""
    return _warning("sign_warn_children_a", _child(-.115, 2.133, .43, False) + _child(.135, 2.133, .315, True))


def _one(s):
    return .42, [[(.42 - s, 0), (.42, 0), (.42, 1), (.42 - s * .8, 1), (0, .74), (0, .74 - s * 1.05), (.42 - s, .74)]]


def _two(s):
    w, c = .66, .17
    return w, [[(0, 0), (w, 0), (w, s), (s * 1.55, s), (w, .50), (w, 1 - c), (w - c, 1), (c, 1), (0, 1 - c), (0, .70), (s, .70), (s, 1 - s - .06), (s + .06, 1 - s), (w - s - .06, 1 - s), (w - s, 1 - s - .06), (w - s, .57), (0, s)]]


def speed_120():
    """The limit on a freeway."""
    t = _thing("sign_speed_120_a")
    _post(t, 2.78, (2.22, 2.70))
    paint = [("sign_red", [_circle(MID, .437)]), ("sign_white", [_circle(MID, .345)])]
    paint += _glyphs([_one, _two, _nought], 0.0, MID, .325, "black", stroke=.185, gap=.12, squeeze=.86)
    t.add(_plate(_circle(MID, .45), paint))
    return t.settle()


def parking_sign():
    """A white P on blue."""
    t = _thing("sign_parking_a")
    _post(t, 2.78, (2.22, 2.70))
    w = .3375
    paint = [("sign_white", [_box_round(-w + .012, LOW + .012, w - .012, 2.898, .085)]), ("blue", [_box_round(-w + .042, LOW + .042, w - .042, 2.868, .06)])]
    high = .60
    paint.append(("sign_white", [[(-.195 + x * high, 2.155 + y * high) for x, y in ring] for ring in letters._p(.66, .20)]))
    t.add(_plate(_box_round(-w, LOW, w, 2.91, .095), paint))
    return t.settle()


def stopgo():
    """The board a flagman turns at roadworks: red says stop, green says go. No words, so any language will do."""
    t = m.Thing("road_stopgo_board_a", smooth_angle=45, ao_reach=.2, ao_strength=.25)
    cy, r = 1.72, .30
    disc = lambda k: m.ngon(0, cy, r * k, 28)
    t.add(m.prism(disc(1), -.011, .011, "galv", paint_hi=dict(regions=[("sign_white", [disc(.985)]), ("sign_red", [disc(.86)])]), paint_lo=dict(regions=[("sign_white", [disc(.985)]), ("lamp_green", [disc(.86)])])))
    for z in (-.026, .026):                                   # the pole is split round the board
        t.add(m.box(-.016, .016, 1.36, 1.55, z - .017, z + .017, "wood", bevel=.005))
        t.add(m.tube((0, 1.50, z), (0, 1.50, z * 1.75), .010, "galv_dark", segments=8))
    t.add(m.tube((0, .03, 0), (0, 1.41, 0), .0165, "wood", segments=12), m.tube((0, .92, 0), (0, 1.16, 0), .021, "charcoal", segments=12))
    t.add(m.lathe([(0, 0), (.022, 0), (.026, .012), (.024, .07), (0, .07)], 14, "rubber"))
    return t.settle()


def pedestrian_robot():
    """The lights for people on foot: the red one stands, the green one walks; below them the button."""
    t = m.Thing("street_robot_pedestrian_a", smooth_angle=50, ao_reach=.3, ao_strength=.30)
    t.add(m.tube((0, 0, 0), (0, .30, 0), .095, "charcoal", segments=10), m.tube((0, .28, 0), (0, 2.86, 0), .055, "yellow", segments=10), m.lathe([(0, 2.85), (.058, 2.85), (.045, 2.885), (0, 2.90)], 12, "charcoal"))
    for y in (2.16, 2.70):
        t.add(m.box(-.07, .07, y - .025, y + .025, -.075, .10, "galv_dark", bevel=.008))
    t.add(m.box(-.155, .155, 2.08, 2.78, .085, .25, "black", bevel=.018))
    c = lambda x, y, q, n=12: [(x + q * math.cos(math.tau * i / n), y + q * math.sin(math.tau * i / n)) for i in range(n)]
    stand = [c(0, .083, .024), [(-.046, .052), (.046, .052), (.052, -.022), (.034, -.022), (.028, .016), (.026, -.100), (.004, -.100), (.0, -.030), (-.004, -.100), (-.026, -.100), (-.028, .016), (-.034, -.022), (-.052, -.022)]]
    walk = [c(.008, .083, .024), [(-.018, .052), (.026, .052), (.040, .022), (.070, .004), (.060, -.012), (.024, .004), (.022, -.018), (.046, -.050), (.054, -.100), (.030, -.100), (.022, -.060), (.0, -.036), (-.022, -.066), (-.054, -.100), (-.072, -.084), (-.040, -.052), (-.022, -.014), (-.022, .016), (-.036, .000), (-.044, -.020), (-.060, -.012), (-.046, .024)]]
    for cy, sw, figure in ((2.60, "lamp_red", stand), (2.26, "lamp_green", walk)):
        t.add(m.prism(m.rect(-.127, cy - .137, .127, cy + .137), .24, .264, "charcoal", paint_hi=dict(regions=[("black", [m.rect(-.122, cy - .132, .122, cy + .132)])] + [(sw, [[(x * 1.12, cy + y * 1.12) for x, y in ring]]) for ring in figure])))
        roof = [(-.150, cy - .06), (-.150, cy + .150), (.150, cy + .150), (.150, cy - .06), (.136, cy - .06), (.136, cy + .137), (-.136, cy + .137), (-.136, cy - .06)]
        t.add(m.prism(roof, .245, .37, "black"))
    t.add(m.box(-.075, .075, .98, 1.24, .035, .125, "reflect", bevel=.016), m.tube((0, 1.06, .11), (0, 1.06, .150), .030, "charcoal", segments=10), m.tube((0, 1.06, .145), (0, 1.06, .162), .021, "sign_white", segments=10))
    t.add(m.prism([(-.045, 1.13), (.045, 1.13), (.045, 1.215), (-.045, 1.215)], .12, .137, "sign_white", paint_hi=dict(regions=[("blue", [[(-.012, 1.140), (.012, 1.140), (.012, 1.170), (.026, 1.170), (0, 1.205), (-.026, 1.170), (-.012, 1.170)][::1]])])))
    return t.settle()


def name_post():
    """Two street name blades, one for each street, left blank."""
    t = m.Thing("street_sign_name_a", smooth_angle=45, ao_reach=.2, ao_strength=.26)
    t.add(m.tube((0, 0, 0), (0, 2.70, 0), .038, "galv", segments=10), m.lathe([(0, 0), (.12, 0), (.11, .05), (.05, .075), (0, .075)], 16, "concrete"), m.lathe([(0, 2.69), (.046, 2.69), (.046, 2.72), (.020, 2.745), (0, 2.75)], 14, "galv_dark"))
    for y, turn in ((2.40, 0), (2.17, 90)):
        shape = _box_round(.045, y, .905, y + .20, .03)
        face = dict(regions=[("navy", [_box_round(.057, y + .012, .893, y + .188, .024)]), ("sign_white", [_box_round(.072, y + .027, .878, y + .173, .016)])])
        g = m.prism(shape, -.011, .011, "galv", paint_hi=face, paint_lo=face)
        for h in (y + .035, y + .165):                        # the clamps that hold it to the pole
            g += m.box(-.052, .125, h - .014, h + .014, -.032, .032, "galv_dark")
        t.add(m.rotate(g, "y", turn))
    return t.settle()


def billboard():
    """A large board on two steel poles, blank: the front is one flat face for your own picture."""
    t = m.Thing("street_billboard_blank_a", smooth_angle=45, ao_reach=.6, ao_strength=.28)
    w, low, high = 3.0, 3.0, 6.0
    for x in (-1.75, 1.75):
        t.add(m.tube((x, 0, -.22), (x, 5.82, -.22), .135, "galv", segments=12), m.box(x - .34, x + .34, 0, .16, -.56, .12, "concrete", bevel=.03), m.box(x - .22, x + .22, .15, .185, -.44, 0, "galv_dark", bevel=.008))
        for sx in (-1, 1):
            for sz in (-1, 1):
                t.add(m.tube((x + sx * .165, .17, -.22 + sz * .165), (x + sx * .165, .235, -.22 + sz * .165), .022, "galv_dark", segments=6))
        t.add(m.lathe([(0, 5.81), (.15, 5.81), (.13, 5.85), (0, 5.87)], 12, "galv_dark", at=(x, 0, -.22)))
    for y in (3.30, 4.50, 5.70):                              # rails across the back, uprights behind the sheets
        t.add(m.box(-2.92, 2.92, y - .05, y + .05, -.10, .0, "galv_dark"))
    for x in (-2.9, -1.0, 0, 1.0, 2.9):
        t.add(m.box(x - .035, x + .035, low + .08, high - .08, -.05, .03, "galv_dark"))
    t.add(m.prism(m.rect(-w, low, w, high), .02, .11, "charcoal", paint_hi=dict(regions=[("sign_white", [m.rect(-w + .10, low + .10, w - .10, high - .10)])]), paint_lo=dict(regions=[("galv", [m.rect(-w + .03, low + .03, w - .03, high - .03)])])))
    t.add(m.box(-2.9, 2.9, 2.62, 2.67, .06, .66, "galv_dark"))   # the walkway for whoever hangs the picture
    for x in (-2.6, -1.75, 0, 1.75, 2.6):
        t.add(m.prism([(-.10, 2.56), (-.10, 2.70), (.66, 2.63), (.66, 2.58)], x - .03, x + .03, "galv", axis="x"), m.box(x - .035, x + .035, 2.58, 3.32, -.09, -.01, "galv_dark"))
    t.add(m.box(-2.9, 2.9, 2.665, 2.72, .625, .665, "yellow"))
    for x in (-2.0, 0, 2.0):                                  # lamps that shine up at it
        t.add(m.path_tube([(x, 2.66, .60), (x, 2.70, .86), (x, 2.80, 1.02)], .022, "charcoal", sides=6))
        g = m.box(x - .19, x + .19, 2.76, 2.92, .96, 1.05, "charcoal", bevel=.015) + m.box(x - .16, x + .16, 2.785, 2.895, .935, .97, "lamp_white")
        t.add(m.rotate(g, "x", 38, (x, 2.84, 1.0)))
    for s in (-1, 1):                                         # a ladder up the back of one pole
        t.add(m.tube((1.75 + s * .19, .9, -.44), (1.75 + s * .19, 5.2, -.44), .020, "galv_dark", segments=6))
    for i in range(14):
        t.add(m.tube((1.55, 1.05 + .31 * i, -.44), (1.95, 1.05 + .31 * i, -.44), .014, "galv_dark", segments=5))
    for y in (1.2, 3.0, 4.9):
        for s in (-1, 1):
            t.add(m.box(1.75 + s * .19 - .016, 1.75 + s * .19 + .016, y - .016, y + .016, -.45, -.20, "galv_dark"))
        t.add(m.box(1.55, 1.95, y - .016, y + .016, -.235, -.20, "galv_dark"))
    return t.settle()


def utility_box():
    """The green box on the pavement that feeds a row of houses: two doors with louvres, a lock and the lightning mark."""
    t = m.Thing("street_box_utility_a", smooth_angle=45, ao_reach=.25, ao_strength=.30)
    t.add(m.box(-.47, .47, 0, .13, -.27, .27, "concrete", bevel=.02), m.box(-.42, .42, .12, 1.14, -.21, .19, "tank_green", bevel=.012))
    t.add(m.prism([(-.265, 1.13), (.255, 1.13), (.265, 1.155), (.235, 1.20), (-.225, 1.235), (-.265, 1.21)], -.465, .465, "tank_rib", axis="x", bevel=.010))
    for s in (-1, 1):
        a, b = sorted((s * .008, s * .395))
        t.add(m.box(a, b, .165, 1.10, .180, .212, "tank_rib", bevel=.006))
        c, d = sorted((s * .075, s * .330))
        for y0, n in ((.90, 5), (.22, 4)):                    # louvres high and low, tipped to keep the rain out
            for i in range(n):
                y = y0 + .034 * i
                t.add(m.prism([(.206, y), (.236, y), (.236, y + .006), (.206, y + .026)], c, d, "tank_green", axis="x"))
        for y in (.30, .63, .96):
            t.add(m.tube((s * .402, y - .04, .205), (s * .402, y + .04, .205), .013, "galv_dark", segments=8))
        side = m.box(-.13, .13, .82, 1.02, 0, .024, "tank_rib", bevel=.004)
        for i in range(4):
            side += m.box(-.11, .11, .845 + .042 * i, .862 + .042 * i, .018, .040, "charcoal")
        t.add(m.move(m.rotate(side, "y", 90 * s), s * .418, 0, -.01))
    t.add(m.box(.028, .056, .55, .70, .208, .238, "galv_dark", bevel=.005), m.tube((.042, .665, .23), (.042, .665, .262), .012, "steel", segments=8), m.box(.030, .108, .651, .679, .250, .268, "steel", bevel=.005))
    t.add(m.path_tube([(.028, .56, .228), (.028, .535, .246), (.042, .520, .250), (.056, .535, .246), (.056, .56, .228)], .0045, "steel", sides=5), m.box(.016, .068, .468, .522, .234, .262, "ochre", bevel=.005))
    tri = lambda k: [(-.20 + .105 * k * math.cos(math.radians(a)), .655 + .105 * k * math.sin(math.radians(a))) for a in (90, 210, 330)]
    bolt = [(-.190, .715), (-.222, .648), (-.202, .648), (-.214, .600), (-.176, .664), (-.197, .664), (-.180, .715)]
    t.add(m.prism(tri(1.06), .206, .230, "black", paint_hi=dict(regions=[("reflect", [tri(.90)]), ("black", [bolt])])))
    for z in (-.12, .08):                                     # the cables go down behind it
        t.add(m.tube((-.05 + z, .02, -.235), (-.05 + z, .42, -.235), .024, "charcoal", segments=8))
    t.add(m.box(-.24, .10, .38, .48, -.262, -.20, "galv_dark", bevel=.008), m.box(-.30, .30, .60, 1.04, -.234, -.20, "tank_rib", bevel=.006))
    return t.settle()


def rail_signal():
    """A colour light signal beside the line: red over green on a black board, a ladder and a step for whoever wipes the glass."""
    t = m.Thing("road_rail_signal_a", smooth_angle=45, ao_reach=.35, ao_strength=.30)
    t.add(m.box(-.30, .30, 0, .22, -.36, .24, "concrete", bevel=.03), m.box(-.17, .17, .21, .245, -.17, .17, "galv_dark", bevel=.006))
    for x in (-.12, .12):
        for z in (-.12, .12):
            t.add(m.tube((x, .24, z), (x, .29, z), .018, "galv_dark", segments=5))
    t.add(m.tube((0, .24, 0), (0, 4.34, 0), .070, "galv", segments=12), m.lathe([(0, 4.33), (.076, 4.33), (.060, 4.375), (0, 4.39)], 14, "galv_dark"))
    cy, r, half = 3.72, .30, .33                              # the board: an oblong with round ends
    ring = lambda q: [(q * math.cos(math.radians(a)), cy + half + q * math.sin(math.radians(a))) for a in range(0, 181, 20)] + [(q * math.cos(math.radians(a)), cy - half + q * math.sin(math.radians(a))) for a in range(180, 361, 20)]
    t.add(m.prism(ring(r), .062, .086, "charcoal", paint_hi=dict(regions=[("sign_white", [ring(r - .010)]), ("black", [ring(r - .042)])])))
    t.add(m.box(-.165, .165, cy - .46, cy + .46, .08, .24, "black", bevel=.02))
    for y, sw in ((cy + .215, "lamp_red"), (cy - .215, "lamp_green")):
        t.add(m.prism(m.ngon(0, y, .115, 18), .235, .262, sw), _hood(y))
    for y in (cy - .36, cy + .36):
        t.add(m.box(-.085, .085, y - .03, y + .03, -.085, .07, "galv_dark", bevel=.008))
    t.add(m.box(-.13, .13, 2.62, 2.86, .062, .084, "sign_white"), m.box(-.04, .04, 2.70, 2.78, -.02, .07, "galv_dark"))    # its number plate, left blank
    for x in (-.17, .17):                                     # the ladder behind
        t.add(m.tube((x, .05, -.30), (x, 4.12, -.30), .017, "galv_dark", segments=4))
    for i in range(11):
        t.add(m.tube((-.17, .45 + .335 * i, -.30), (.17, .45 + .335 * i, -.30), .012, "galv_dark", segments=4))
    for y in (1.0, 2.2, 4.0):
        t.add(m.box(-.18, .18, y - .015, y + .015, -.312, -.288, "galv_dark"), m.box(-.03, .03, y - .015, y + .015, -.30, -.05, "galv_dark"))
    t.add(m.box(-.28, .28, 2.96, 3.0, -.62, -.06, "galv_dark"))
    for x in (-.26, .26):
        t.add(m.path_tube([(x, 2.98, -.10), (x, 3.90, -.10), (x, 3.96, -.16), (x, 3.96, -.54), (x, 3.90, -.60), (x, 2.98, -.60)], .015, "yellow", sides=5), m.tube((x, 3.46, -.10), (x, 3.46, -.60), .012, "yellow", segments=5))
        t.add(m.tube((x * .9, 2.97, -.56), (0, 2.55, -.05), .014, "galv_dark", segments=5))
    t.add(m.box(-.16, .16, .62, 1.12, .055, .22, "galv", bevel=.015), m.box(-.13, .13, .65, 1.09, .212, .236, "galv"), m.box(.07, .10, .82, .90, .23, .258, "charcoal"))
    t.add(m.tube((0, .10, .14), (0, .64, .14), .024, "charcoal", segments=8), m.tube((.052, 1.10, -.055), (.052, 3.30, -.055), .013, "charcoal", segments=6))
    return t.settle()


def toilet_block():
    """Public toilets in face brick: a door for women and one for men, a wash basin between them, a tin roof that drains to the back."""
    t = m.Thing("street_toilet_block_a", smooth_angle=40, ao_reach=.6, ao_strength=.30)
    w, front, back, y0 = 1.95, 1.10, -1.10, .12
    t.add(m.box(-2.15, 2.15, 0, y0 + .01, -1.28, 1.62, "concrete", bevel=.02))
    doors = [(-1.30, "women"), (1.30, "men")]
    t.add(brick_box(-w, w, y0, 2.30, back, front, seed=4))
    for x, who in doors:
        t.add(m.frame(x - .43, x + .43, y0, y0 + 2.02, front - .02, front + .055, .06, "sign_white"))
        t.add(m.box(x - .43, x + .43, y0 + .02, y0 + 2.02, front - .02, front + .030, "teal"))
        for i in range(5):                                    # louvres low in the door
            t.add(m.prism([(front + .025, y0 + .20 + .065 * i), (front + .058, y0 + .20 + .065 * i), (front + .025, y0 + .245 + .065 * i)], x - .28, x + .28, "teal", axis="x"))
        s = -1 if x > 0 else 1                                # the handle is on the side of the basin
        t.add(m.box(x + s * .34 - .035, x + s * .34 + .035, y0 + .92, y0 + 1.10, front + .02, front + .052, "steel", bevel=.005), m.tube((x + s * .34, y0 + 1.03, front + .05), (x + s * .34 - s * .12, y0 + 1.03, front + .075), .014, "steel", segments=7))
        t.add(m.prism(_box_round(x - .15, y0 + 1.30, x + .15, y0 + 1.74, .03), front + .02, front + .055, "blue", paint_hi=dict(regions=[("sign_white", [r]) for r in _person(x, y0 + 1.345, .355, who == "women")])))
        t.add(m.box(x - .52, x + .52, y0 + 2.08, y0 + 2.20, front - .02, front + .04, "concrete"))       # lintel
    # the basin on its tiled splash, a tap, the trap below
    t.add(m.box(-.44, .44, .72, 1.50, front - .02, front + .028, "sign_white"))
    for i in range(1, 4):
        t.add(m.box(-.44 + .22 * i - .004, -.44 + .22 * i + .004, .74, 1.48, front, front + .034, "galv"))
    t.add(m.box(-.44, .44, 1.22, 1.23, front, front + .034, "galv"))
    bowl = [(0, .74), (.10, .74), (.20, .80), (.255, .92), (.262, .955), (.225, .955), (.205, .90), (.12, .83), (0, .825)]
    t.add(m.move(m.lathe(bowl, 20, "sign_white", exact=True, colours=["sign_white"] * 6 + ["galv", "galv_dark"]), 0, 0, front + .285), m.box(-.27, .27, .86, .955, front, front + .095, "sign_white", bevel=.012))
    t.add(m.path_tube([(0, .94, front + .06), (0, 1.09, front + .06), (0, 1.115, front + .10), (0, 1.11, front + .175), (0, 1.06, front + .19)], .015, "steel", sides=8), m.tube((-.05, 1.135, front + .06), (.05, 1.135, front + .06), .011, "red", segments=7), m.tube((0, 1.08, front + .06), (0, 1.14, front + .06), .012, "steel", segments=7))
    t.add(m.path_tube([(0, .76, front + .285), (0, .56, front + .285), (0, .50, front + .22), (0, .50, front - .01)], .024, "concrete_dark", sides=8))
    # vent slots under the roof, on all sides
    for s in (0, 180):
        for x in (-1.40, -.48, .48, 1.40) if s else (0,):
            g = m.box(x - .34, x + .34, 1.80, 2.12, front - .01, front + .03, "charcoal")
            for i in range(3):
                g += m.prism([(front + .025, 1.83 + .10 * i), (front + .070, 1.83 + .10 * i), (front + .025, 1.90 + .10 * i)], x - .34, x + .34, "concrete", axis="x")
            t.add(m.rotate(g, "y", s))
    for s in (1, -1):
        g = m.box(-.55, .55, 1.72, 2.08, w - .01, w + .03, "charcoal") + m.frame(-.55, .55, 1.72, 2.08, w - .01, w + .06, .05, "sign_white")
        for i in range(4):
            g += m.prism([(w + .025, 1.735 + .085 * i), (w + .055, 1.735 + .085 * i), (w + .025, 1.80 + .085 * i)], -.55, .55, "glass", axis="x")
        t.add(m.rotate(g, "y", 90 * s))
    # the roof: beams, a fascia, sheets; it falls to the gutter at the back
    top = lambda z: 2.52 + .085 * (z + 1.10)
    for x in (-w + .06, w - .06):
        t.add(m.prism([(back, 2.29), (front, 2.29), (front, top(front) - .03), (back, top(back) - .03)], x - .06, x + .06, "concrete", axis="x"))
    t.add(m.box(-w + .02, w - .02, 2.29, top(front) - .035, front - .12, front - .005, "concrete"), m.box(-w + .02, w - .02, 2.29, top(back) - .03, back + .005, back + .12, "concrete"))
    sheet = m.strip(corrugations(-2.10, 2.10, .30, .035), .020, -1.36, 1.44, "galv", lambda x, h, z: (x, top(z) + h, z))
    t.add(sheet, m.box(-2.12, 2.12, top(1.44) - .13, top(1.44) + .045, 1.42, 1.46, "teal"))
    for s in (-1, 1):
        t.add(m.prism([(-1.37, top(-1.37) - .11), (1.45, top(1.45) - .11), (1.45, top(1.45) + .05), (-1.37, top(-1.37) + .05)], *sorted((s * 2.085, s * 2.125)), "teal", axis="x"))
    gy = top(-1.36) - .02
    t.add(m.prism([(-1.33, gy), (-1.33, gy - .10), (-1.45, gy - .10), (-1.45, gy + .01), (-1.43, gy + .01), (-1.43, gy - .08), (-1.35, gy - .08), (-1.35, gy)], -2.12, 2.12, "sign_white", axis="x"))
    t.add(m.path_tube([(1.72, gy - .08, -1.39), (1.72, gy - .20, -1.39), (1.72, gy - .38, back - .07), (1.72, .34, back - .07), (1.72, .22, back - .17)], .042, "sign_white", sides=8), *[m.box(1.65, 1.79, y, y + .04, back - .115, back + .01, "galv_dark") for y in (.70, 1.60)])
    for x in (-1.0, .92):                                     # soil pipes with their vents above the roof
        t.add(m.tube((x, y0, back - .075), (x, 3.0, back - .075), .050, "concrete_dark", segments=10), m.lathe([(0, 2.99), (.075, 2.99), (.060, 3.05), (0, 3.06)], 12, "concrete_dark", at=(x, 0, back - .075)), m.box(x - .08, x + .08, 1.20, 1.24, back - .13, back + .01, "galv_dark"), m.box(x - .30, x + .02, .34, .43, back - .11, back + .01, "concrete_dark", bevel=.015))
    t.add(m.lathe([(0, y0), (.15, y0), (.15, y0 + .028), (0, y0 + .028)], 16, "charcoal", at=(0, 0, 1.38)))      # the drain in the floor
    return t.settle()


def _person(x, y, k, skirt):
    """The plain figure on a toilet door, k high."""
    at = lambda ring: [(x + a * k, y + b * k) for a, b in ring]
    head = [(.095 * math.cos(math.tau * i / 12), .90 + .095 * math.sin(math.tau * i / 12)) for i in range(12)]
    if skirt:
        half = [(.02, 0), (.10, 0), (.10, .26), (.24, .26), (.115, .66), (.205, .40), (.275, .425), (.165, .755), (.11, .785)]
    else:
        half = [(.015, 0), (.115, 0), (.115, .66), (.155, .66), (.155, .38), (.225, .38), (.225, .71), (.16, .785)]
    lift = .26 if skirt else .40
    return [at(half + [(-a, b) for a, b in half[::-1]] + [(-.02 if skirt else -.015, lift), (.02 if skirt else .015, lift)]), at(head)]


def _bag(x, z, r, high, seed, turn=0.0, lean=(0.0, 0.0), y=0.0, sw="black"):
    """A full refuse bag: soft lumps where the rubbish pushes out, folds that run up into the knot, the loose end above it."""
    rnd, n = random.Random(seed), 17
    a1, a2, a3 = (rnd.uniform(0, 6.3) for _ in range(3))
    rows = []
    #         radius, height, lumps, folds
    for k, h, lump, fold in ((.62, 0, .05, 0), (.90, .05, .07, .01), (1.02, .20, .10, .02), (1.0, .38, .11, .03), (.88, .56, .10, .05), (.64, .71, .07, .10), (.34, .82, .04, .16), (.13, .885, 0, .12), (.10, .92, 0, .10), (.22, .985, 0, .28), (.31, 1.06, 0, .38)):
        ring = []
        for i in range(n):
            a = math.tau * i / n
            q = r * k * (1 + lump * (math.sin(2 * a + a1 + 3 * h) + .8 * math.sin(3 * a + a2 - 4 * h)) + fold * (1 if i % 2 else -1))
            up = h * high + (.028 * math.sin(3 * a + a3) * high if h > 1 else 0) + (.02 * high * math.sin(2 * a + a3) if .1 < h < .8 else 0)
            ring.append((q * math.sin(a) + lean[0] * h * h, max(0.0, up), q * math.cos(a) + lean[1] * h * h))
        rows.append(ring)
    out = loft(rows, sw, high="rubber", tone=.10)
    tie = m.lathe([(.12 * r, .885 * high), (.19 * r, .885 * high), (.21 * r, .905 * high), (.19 * r, .925 * high), (.12 * r, .925 * high)], 12, "yellow", exact=True)
    out += m.move(tie, lean[0] * .82, 0, lean[1] * .82)
    return m.move(m.rotate(out, "y", turn), x, y, z)


def refuse_bags():
    """Bin day: black bags put out at the kerb."""
    t = m.Thing("street_bags_refuse_a", smooth_angle=60, ao_reach=.25, ao_strength=.34)
    t.add(_bag(-.28, .0, .225, .54, 3, 10, (-.03, .02)), _bag(.15, -.09, .235, .60, 5, 80, (.02, -.03)), _bag(.05, .23, .190, .44, 9, 200, (.03, .03)), _bag(.40, .14, .175, .42, 12, 140, (.04, 0)))
    return t.settle()


def solar_light():
    """A street light with its own panel: it burns when the power is off. Spikes round the pole guard the battery."""
    t = m.Thing("street_light_solar_a", smooth_angle=45, ao_reach=.3, ao_strength=.28)
    t.add(m.box(-.21, .21, 0, .12, -.21, .21, "concrete", bevel=.025), m.box(-.13, .13, .115, .145, -.13, .13, "galv_dark", bevel=.005))
    t.add(m.tube((0, .14, 0), (0, 4.95, 0), .062, "galv", segments=12, r1=.042))
    for x in (-.095, .095):
        for z in (-.095, .095):
            t.add(m.tube((x, .14, z), (x, .185, z), .014, "galv_dark", segments=6))
    # the arm and the lamp head, over the road at +z
    t.add(m.tube((0, 4.20, 0), (0, 4.34, 0), .066, "galv_dark", segments=10), m.path_tube([(0, 4.27, .02), (0, 4.42, .30), (0, 4.50, .62)], .028, "galv", sides=8))
    t.add(m.prism([(.52, 4.47), (.60, 4.455), (1.05, 4.505), (1.07, 4.53), (1.02, 4.56), (.66, 4.555), (.54, 4.53)], -.12, .12, "charcoal", axis="x", bevel=.012))
    t.add(m.rotate(m.box(-.092, .092, 4.448, 4.472, .66, 1.01, "lamp_white", bevel=.005), "x", -6.3, (0, 4.465, .62)))
    # the panel on its bracket, tipped to the sun
    cells = [("sign_white", [m.rect(-.44, -.30, .44, .30)])]
    for i in range(6):
        for k in range(4):
            a, b = -.43 + .1433 * i, -.29 + .145 * k
            cells.append(("navy", [m.rect(a + .006, b + .006, a + .1373, b + .139)]))
    g = m.prism(m.rect(-.47, -.33, .47, .33), -.022, .022, "galv", axis="y", paint_hi=dict(regions=cells))
    for x in (-.25, .25):
        g += m.box(x - .02, x + .02, -.055, -.018, -.30, .30, "galv_dark")
    g += m.box(-.29, .29, -.085, -.045, -.03, .03, "galv_dark")
    t.add(m.move(m.rotate(g, "x", 28), 0, 5.02, 0), m.tube((0, 4.90, 0), (0, 4.985, 0), .055, "galv_dark", segments=10))
    # battery box, its cable, the spikes below it
    t.add(m.box(-.15, .15, 3.42, 3.86, -.27, -.045, "galv", bevel=.015), m.box(-.12, .12, 3.46, 3.82, -.292, -.262, "galv", bevel=.008), m.box(.06, .09, 3.60, 3.68, -.312, -.285, "charcoal"))
    for y in (3.50, 3.78):
        t.add(m.box(-.075, .075, y - .02, y + .02, -.06, .066, "galv_dark", bevel=.006))
    t.add(m.path_tube([(.05, 3.85, -.12), (.05, 4.0, -.10), (.045, 4.14, -.052), (.036, 4.90, -.040)], .011, "charcoal", sides=6))
    t.add(m.tube((0, 3.04, 0), (0, 3.14, 0), .072, "galv_dark", segments=12))
    for i in range(12):
        a = math.tau * i / 12
        t.add(m.tube((.06 * math.sin(a), 3.09, .06 * math.cos(a)), (.25 * math.sin(a), 3.02 + .07 * (i % 2), .25 * math.cos(a)), .010, "galv_dark", segments=4, r1=.002))
    t.add(m.box(-.045, .045, .62, .95, .040, .066, "galv_dark", bevel=.004))
    return t.settle()


THINGS = {"sign_warn_antelope_a": warn_antelope, "sign_warn_children_a": warn_children, "sign_speed_120_a": speed_120, "sign_parking_a": parking_sign,
          "road_stopgo_board_a": stopgo, "street_robot_pedestrian_a": pedestrian_robot, "street_sign_name_a": name_post, "street_billboard_blank_a": billboard,
          "street_box_utility_a": utility_box, "road_rail_signal_a": rail_signal, "street_toilet_block_a": toilet_block, "street_bags_refuse_a": refuse_bags,
          "street_light_solar_a": solar_light}
