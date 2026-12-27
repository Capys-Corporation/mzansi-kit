"""More building parts, on the same grid as things/build.py: walls 2 m long and 2.7 m high, rooms in steps of 2 m, roof
slopes that climb 60 cm a metre from a wall line at z = 0, floors whose top lies 12.5 cm above their underside.

Inside walls are 10 cm thick and stand on the same line, so two of them reach from one outer wall to the other. What is
fixed to the outside of a wall (gutter, balcony, lean-to) has that outside face at z = 0: put it 10 cm in front of the
line of the wall. Doors turn about their own origin.
"""
import math
import random

from kit import mesh as m
from kit.proud import proud
from things.build import H, L, OUT, SLOPE, T, _foot, _slope, _surround, _wall, solid
from things.food import loft
from things.home import drain
from things.housing import ribbon
from things.plants import stone
from things.wall import _stand


def _ends(t, long=L):
    """Lift what lies almost flush, keep both ends exactly where the next piece joins on, and stand it on the ground."""
    for way in (-long / 2, long / 2):
        for node, faces in t.nodes.items():
            m.move(faces, way)
            if node != t.name:
                o = t.origins[node]
                t.origins[node] = (o[0] + way, o[1], o[2])
        if way < 0:
            proud(t, True)
    return _stand(t)


def _thing(name, smooth=40, reach=.5, strength=.26):
    return m.Thing(name, smooth_angle=smooth, ao_reach=reach, ao_strength=strength)


# ---------------------------------------------------------------- inside walls and their doors
HALF = .05                            # an inside wall is one brick on its side with plaster: 10 cm


def _skirting(*spans):
    """A wooden board with a slanting top along both sides of an inside wall."""
    out = []
    for a, b in spans:
        for s in (1, -1):
            ring = [(s * HALF, 0), (s * (HALF + .022), 0), (s * (HALF + .022), .085), (s * (HALF + .008), .105), (s * HALF, .105)]
            out += m.prism(ring, a, b, "wood", axis="x")
    return out


def _plug(x, y, s, double=True):
    """A wall socket for our round pins, with its switches. s: 1 in front, -1 behind."""
    w = .073 if double else .043
    marks = []
    for q in ((-.034, .034) if double else (0,)):
        marks += [("charcoal", [m.ngon(x + q + a, y + b, r, 8)]) for a, b, r in ((0, .008, .0062), (-.013, -.016, .0052), (.013, -.016, .0052))]
        marks.append(("red", [m.rect(x + q - .006, y + .024, x + q + .006, y + .034)]))
    paint = dict(regions=marks)
    z = sorted((s * (HALF - .003), s * (HALF + .021)))
    return m.prism(m.rect(x - w, y - .043, x + w, y + .043), *z, "lamp_white", bevel=.005, **{"paint_hi" if s > 0 else "paint_lo": paint})


def _switch(x, y, s):
    z = sorted((s * (HALF - .003), s * (HALF + .021)))
    q = sorted((s * (HALF + .015), s * (HALF + .043)))
    return m.box(x - .037, x + .037, y - .058, y + .058, *z, "lamp_white", bevel=.005) + m.box(x - .013, x + .013, y - .024, y + .024, *q, "ash", bevel=.006)


def _dado(*spans):
    """The lower part of the wall in a second colour that can be wiped clean, up to a dark line."""
    return [q for a, b in spans for q in (("sky", [m.rect(a + .0006, .003, b - .0006, 1.16)]), ("blue", [m.rect(a + .0006, 1.16, b - .0006, 1.20)]))]


def inner_wall():
    t = _thing("build_wall_inner_a")
    t.add(solid(m.rect(0, 0, L, H), "cream", paint=_dado((0, L)), z0=-HALF, z1=HALF), _skirting((0, L)))
    t.add(_plug(.42, .32, 1), _plug(1.52, .32, -1, False), _switch(1.80, 1.35, 1))
    return _ends(t)


DOOR = (.590, 1.410, 2.045)           # the clear opening of an inside door frame: a leaf of 813 x 2032 mm fits


def inner_door():
    """An open doorway in a wooden frame. The loose door hangs in it with its hinge side at x = .593."""
    t = _thing("build_wall_inner_door_a")
    a, b, top = DOOR
    g, k = .035, .075                                         # frame inside the wall, architrave on its face
    ring = [(0, 0), (a - g, 0), (a - g, top + g), (b + g, top + g), (b + g, 0), (L, 0), (L, H), (0, H)]
    t.add(solid(ring, "cream", paint=_dado((0, a - g), (b + g, L)), z0=-HALF, z1=HALF))
    t.add(_skirting((0, a - k), (b + k, L)))
    u = lambda w, out, z0, z1, sw="wood": m.prism([(a - w, 0), (a + out, 0), (a + out, top - out), (b - out, top - out), (b - out, 0), (b + w, 0), (b + w, top + w), (a - w, top + w)], z0, z1, sw)
    t.add(u(g + .004, 0, -HALF - .010, HALF + .010))
    for s in (1, -1):
        t.add(u(k, -.008, *sorted((s * (HALF - .003), s * (HALF + .024)))))
    t.add(u(.004, .014, -.036, .002))                         # the stop the door shuts against
    for y in (.25, 1.02, 1.80):                               # hinge plates let into the frame, and the keep of the lock
        t.add(m.box(a - .003, a + .0035, y - .05, y + .05, .012, .046, "steel"))
    t.add(m.box(b - .0035, b + .003, .97, 1.12, .012, .046, "steel"))
    t.add(_switch(1.62, 1.35, 1), _plug(.24, .32, -1), _switch(.36, 1.35, -1))
    return _ends(t)


def _lever(x, y, face, s, way=-1):
    """A plate with a lever and a key hole on a door face. s: which side; way: where the lever points."""
    q = lambda a, b: sorted((face + s * a, face + s * b))
    out = m.box(x - .024, x + .024, y - .11, y + .055, *q(-.003, .0208), "steel", bevel=.005)
    out += m.tube((x, y, face + s * .008), (x, y, face + s * .052), .011, "steel", segments=8)
    out += m.path_tube([(x, y, face + s * .048), (x + way * .03, y, face + s * .052), (x + way * .125, y - .004, face + s * .050)], .0095, "steel", sides=7, up=(0, 0, 1))
    return out + m.box(x - .005, x + .005, y - .080, y - .055, *q(.010, .0420), "black")


def door_panel():
    """A wooden door with six panels, made of real rails and stiles. It hangs on its origin."""
    t = _thing("build_door_panel_a", 40, .3, .28)
    w, h, d = .813, 2.032, .020
    xs, ys = (.105, .36, .453, .708), ((.20, .78), (.93, 1.50), (1.61, 1.91))
    holes = [m.rect(xs[i], y0, xs[i + 1], y1) for i in (0, 2) for y0, y1 in ys]
    t.add(solid(m.rect(0, 0, w, h), "wood", holes, z0=-d, z1=d, inside="wood"))
    for i in (0, 2):
        for y0, y1 in ys:                                     # a raised field in every opening, thinner at its edge
            a, b = xs[i] - .004, xs[i + 1] + .004
            t.add(m.box(a, b, y0 - .004, y1 + .004, -.0065, .0065, "wood", tone=-.10), m.box(a + .038, b - .038, y0 + .034, y1 - .034, -.0150, .0150, "wood", bevel=.0125, tone=.03))
    for s in (1, -1):
        t.add(_lever(w - .062, 1.04, s * d, s))
    for y in (.25, 1.02, 1.80):                               # the barrels of the hinges, on its own turning line
        t.add(m.lathe([(0, y - .05), (.0085, y - .05), (.0085, y + .05), (0, y + .05)], 8, "steel", at=(.0085, 0, d + .0135)), m.box(.003, .040, y - .042, y + .042, d - .004, d + .0205, "steel", bevel=.004))
    return _stand(t)


def door_steel():
    """The kitchen door of many homes: pressed steel in two halves, so the top can stand open while the bottom keeps the
    dogs out. Its frame fits the openings of the outside walls with a door."""
    t = _thing("build_door_steel_a", 40, .3, .28)
    a, b, top = -.4065, .4065, 2.045
    t.add(m.prism([(-.45, 0), (a - .003, 0), (a - .003, top), (b + .003, top), (b + .003, 0), (.45, 0), (.45, 2.10), (-.45, 2.10)], -.062, .062, "sign_white"))
    t.add(m.prism([(a - .006, 0), (a + .012, 0), (a + .012, top - .012), (b - .012, top - .012), (b - .012, 0), (b + .006, 0), (b + .006, top + .004), (a - .006, top + .004)], -.050, -.028, "sign_white"))
    t.add(m.box(a - .006, b + .006, 0, .016, -.062, .078, "concrete_dark"))
    for name, y0, y1, ribs in (("bottom", .020, 1.092, 5), ("top", 1.100, 2.040, 4)):
        leaf = m.box(a, b, y0, y1, -.026, .018, "tank_green", bevel=.003)
        step = (y1 - y0 - .16) / ribs
        for i in range(ribs):                                 # ribs pressed into the sheet, on both faces
            y = y0 + .08 + step * (i + .5)
            for face, s in ((.018, 1), (-.026, -1)):
                z = lambda q: face + s * q
                leaf += m.prism([(z(-.003), y - .072), (z(.0205), y - .042), (z(.0205), y + .042), (z(-.003), y + .072)], a + .075, b - .075, "tank_green", axis="x", tone=.05)
        for y in (y0 + .14, y1 - .14):                        # two hinges each: a barrel outside, a strap over the leaf
            leaf += m.lathe([(0, y - .05), (.012, y - .05), (.012, y + .05), (0, y + .05)], 10, "steel", at=(a - .002, 0, .030)) + m.box(a - .002, a + .068, y - .021, y + .021, .015, .040, "steel", bevel=.004)
        if name == "bottom":
            leaf += m.box(a + .002, b - .002, y1 - .028, y1 + .003, .010, .062, "tank_green", bevel=.006, tone=.06)     # the sill the top half shuts behind
            leaf += _lever(b - .052, .94, .018, 1) + _lever(b - .052, .94, -.026, -1)
        else:                                                 # a sliding bolt inside, and one outside with room for a padlock
            leaf += m.box(b - .175, b - .025, y0 + .045, y0 + .095, .014, .040, "steel", bevel=.004) + m.tube((b - .19, y0 + .07, .046), (b + .006, y0 + .07, .046), .0085, "galv_dark", segments=8) + m.tube((b - .12, y0 + .07, .046), (b - .12, y0 + .07, .078), .0075, "galv_dark", segments=6)
            leaf += m.box(a + .32, a + .36, y0 - .055, y0 + .115, -.052, -.024, "steel", bevel=.004) + m.tube((a + .34, y0 + .04, -.050), (a + .34, y0 + .04, -.075), .012, "steel", segments=8)
        t.part(name, (a - .002, y0, .030), leaf)
    return t.settle()


# ---------------------------------------------------------------- upstairs
def stairs():
    """Fifteen steps from one floor to the next, 2.7 m higher: the top step lies level with the floor upstairs."""
    t = _thing("build_stairs_straight_a", 40, .5, .28)
    n, rise, go, w = 15, .18, .25, .46
    Z, climb = n * go, rise / go
    nose = lambda z: rise + climb * (Z - z)                   # the line over the edges of the steps
    up, low = .05, -.30
    at = lambda y, off: Z - (y - off - rise) / climb
    band = [(Z, 0), (Z, nose(Z) + up), (at(n * rise, up), n * rise), (0, n * rise), (0, nose(0) + low), (at(0, low), 0)]
    for s in (1, -1):
        t.add(m.prism(band, *sorted((s * w, s * (w + .04))), "sign_white", axis="x"))
    for i in range(n):
        y, z = rise * (i + 1), Z - go * (i + 1)
        t.add(m.box(-w, w, y - .035, y, max(0, z - .004), z + go + (.022 if i else 0), "wood", bevel=.007))
        t.add(m.box(-w - .002, w + .002, y - rise + (.0 if i else 0), y - .030, z + go - .020, z + go, "sign_white"))
    slab = [(at(.004, low + .004), .004), (0, nose(0) + low + .004), (0, nose(0) + low + .03), (at(.004, low + .03), .004)]
    t.add(m.prism(slab, -w - .002, w + .002, "sign_white", axis="x", tone=-.03), m.box(-w - .002, w + .002, nose(0) + low + .005, n * rise - .030, 0, .02, "sign_white"))
    x, hand = w + .015, .93                                   # the hand rail, its two posts, and two bars on every step
    ends = (Z - .055, .055)
    for z, y0, y1 in ((ends[0], 0, nose(ends[0]) + hand + .10), (ends[1], nose(ends[1]) + low + .06, n * rise + hand + .12)):
        t.add(m.box(x - .050, x + .050, y0, y1, z - .050, z + .050, "wood", bevel=.008), m.box(x - .064, x + .064, y1 - .004, y1 + .028, z - .064, z + .064, "wood", bevel=.010))
    rail = lambda z, off: nose(z) + hand + off if z > .30 else nose(.30) + hand + off
    ring = [(ends[0], rail(ends[0], -.030)), (.30, rail(.30, -.030)), (ends[1], rail(.30, -.030)), (ends[1], rail(.30, .030)), (.30, rail(.30, .030)), (ends[0], rail(ends[0], .030))]
    t.add(m.prism(ring, x - .031, x + .031, "wood", axis="x", bevel=.010))
    for i in range(28):
        z = Z - .1875 - .125 * i
        if z < .12:
            break
        foot = min(nose(z) + up, n * rise)
        t.add(m.box(x - .014, x + .014, foot - .012, rail(z, -.020), z - .014, z + .014, "sign_white"))
    return t.settle()


# ---------------------------------------------------------------- roofs
RIDGE, EAVE = -2.0, .48


def _drop(z):
    return -SLOPE * (z - EAVE)


def _lie(plan, low, high, sw, tone=0.0):
    """A flat sheet or board of any outline (x, z) that lies in the slope of the roof, low to high over the line of the walls."""
    fs = m.prism(plan, low, high, sw, axis="y", tone=tone)
    for f in fs:
        f.pts = [(x, y + _drop(z), z) for x, y, z in f.pts]
    return fs


def _other_slope(faces):
    """The same work on the slope round the corner: mirrored in the line of the hip."""
    out = m.copy(faces)
    for f in out:
        f.pts = [(z + 2, y, x - 2) for x, y, z in f.pts][::-1]
        f.tone = f.tone[::-1] if isinstance(f.tone, tuple) else f.tone
    return out


def _hip_cap(sw, lift):
    """The rolled cap along the hip, its ends cut to the corner of the eaves and to the end of the ridge."""
    roll = [(.052 * math.cos(math.radians(a)), .073 + .050 * math.sin(math.radians(a))) for a in (205, 180, 155, 130, 110, 90, 70, 50, 25, 0, -25)]
    ring = [(-.17, .010)] + roll + [(.17, .010), (.165, 0), (0, .066), (-.165, 0)]
    n, far, part = len(ring), (EAVE - RIDGE) * math.sqrt(2), m.new_part()
    fall = SLOPE / math.sqrt(2)

    def spot(w, h, end):                                      # w across the hip, along it to where the edge of the roof cuts it off
        s = far - abs(w) if end else abs(w)
        return ((s + w) / math.sqrt(2), h + lift - fall * s + _drop(RIDGE), RIDGE + (s - w) / math.sqrt(2))

    a, b = [spot(w, h, 0) for w, h in ring], [spot(w, h, 1) for w, h in ring]
    fs = [m.Face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], sw, 0.0, "main", True, part) for i in range(n)]
    top, under = 6, n - 2                                     # the two points on the middle line
    for e, turn in ((a, True), (b, False)):
        for half in (e[:top + 1] + e[under:], e[top:under + 1]):
            fs.append(m.Face(half[::-1] if turn else half, sw, 0.0, "main", False, part))
    return m.outward(fs)


def roof_corner():
    """Where the roof turns the corner: two slopes that meet on a hip. It follows a row of roof slopes; the same piece,
    turned a quarter, closes the other half of the end of a house that is 4 m deep."""
    t = _thing("build_roof_corner_a", 55, .5, .24)
    wave = [(i / 30, .0225 - .0225 * math.cos(math.tau * i / 6)) for i in range(74)]

    def lay(x, h, k):
        z = (x + RIDGE) + k * (EAVE - x - RIDGE)
        return (x, .10 + _drop(z) + h, z)

    one = m.strip(wave, .02, 0, 1, "maroon", lay, smooth=True)
    one += _lie([(.03, -1.93), (2.36, EAVE - .083), (.03, EAVE - .083)], .066, .090, "galv")
    for z in (-1.75, -.95, -.15):
        one += _slope(z - .03, z + .03, .016, .066, _drop, "wood", .05, z + 1.99)
        for i in range(0, 10, 2):
            x = .1 + .2 * i
            if x < z + 1.80:
                one += m.box(x - .016, x + .016, .138 + _drop(z), .158 + _drop(z), z - .016, z + .016, "charcoal")
    for x in (.5, 1.5):
        one += _slope(x - 1.99, 0, -.085, .03, _drop, "wood", x - .025, x + .025)
    t.add(one, _other_slope(one))
    k = math.sqrt(2)                                          # the beam under the hip, from the ridge to the corner of the walls
    beam = m.prism([(.04, -.12), (2 * k, -.12), (2 * k, .055), (.04, .055)], -.028, .028, "wood", axis="x")
    for f in beam:
        f.pts = [(x, y + _drop(RIDGE) - SLOPE / k * z, z) for x, y, z in f.pts]
    t.add(m.move(m.rotate(beam, "y", 45), 0, 0, RIDGE), _hip_cap("maroon", .074))
    t.add(m.box(.03, 2.446, 0, .118, EAVE - .062, EAVE - .034, "sign_white"), m.box(2.418, 2.446, 0, .118, -1.97, EAVE - .062, "sign_white"))
    return _stand(t)


def roof_leanto():
    """A roof against the outside of a wall, on two gum poles: for a stall, a carport or an outside kitchen. It passes
    under the eaves of the roof slopes. z = 0 is the outside face of the wall."""
    t = _thing("build_roof_leanto_a", 55, .5, .24)
    deep, fall, n = 2.0, .15, 60
    line = lambda z: 2.335 - fall * z
    for i, (a, b, tone) in enumerate(((0, 24, 0), (24, 42, .05), (42, 60, -.03))):         # three sheets of iron
        wave = [(L * k / n, .0225 - .0225 * math.cos(math.tau * 10 * k / n)) for k in range(a, b + 1)]
        t.add(m.strip(wave, .02, 0, 1, "galv", lambda x, h, k: (x, line(.012 + k * (deep - .012)) + h, .012 + k * (deep - .012)), tone=tone, smooth=True))
    long = lambda x0, x1, z0, z1, low, high, sw="wood": m.prism([(z0, line(z0) + low), (z1, line(z1) + low), (z1, line(z1) + high), (z0, line(z0) + high)], x0, x1, sw, axis="x")
    for z in (.09, .98, 1.87):
        t.add(long(0, L, z - .025, z + .025, -.066, -.016))
        for i in range(0, 10, 2):
            x = .1 + .2 * i
            t.add(m.box(x - .016, x + .016, line(z) + .038, line(z) + .060, z - .016, z + .016, "charcoal"))
    for x in (.2, 1.8):
        t.add(long(x - .025, x + .025, 0, 1.95, -.176, -.064))
        t.add(m.tube((x, 0, 1.78), (x, line(1.78) - .20, 1.78), .066, "thatch", segments=12, r1=.056), m.lathe([(0, 0), (.15, 0), (.13, .05), (0, .06)], 12, "concrete", at=(x, 0, 1.78)))
    y = line(1.78) - .225
    t.add(m.tube((0, y, 1.78), (L, y, 1.78), .054, "thatch", segments=12))                 # the pole across, and the beam bolted to the wall
    t.add(m.box(0, L, line(0) - .32, line(.05) - .174, 0, .05, "wood"))
    for x in (.45, 1.0, 1.55):
        t.add(m.lathe([(0, .045), (.024, .045), (.024, .072), (0, .072)], 6, "charcoal", at=(x, line(0) - .25, 0), axis="z", smooth=False, exact=True))
    for x in (.2, 1.8):                                       # wire that ties pole to pole
        for q in (-.022, .022):
            t.add(m.path_tube([(x + q, y + .064 * math.sin(a), 1.78 + .070 * math.cos(a)) for a in (math.tau * k / 10 for k in range(11))], .006, "galv", sides=4, up=(1, 0, 0)))
    return _stand(t)


def roof_rusty():
    """The iron roof slope after thirty years by the sea, in two lengths of sheet: rust along the lower edge and at the lap
    half way, long streaks down the valleys from the screws, stones against the wind."""
    t = _thing("build_roof_sheet_rusty_a", 55, .5, .24)
    n, lap, part, fs = 80, .5, m.new_part(), []
    line = lambda q: RIDGE + (EAVE - RIDGE) * q                # q runs from the ridge (0) to the lower edge (1)

    def at(i, q, low=0.0, over=False):
        up = .010 * q / lap if over else 0.0                  # the upper sheet lies on the lower one
        return (L * i / n, .10 + _drop(line(q)) + .0225 - .0225 * math.cos(math.tau * 10 * i / n) + up - low, line(q))

    wave = lambda i, a, b, c: a * math.sin(math.tau * 2 * i / n + c) + b * math.sin(math.tau * 5 * i / n + 2 * c)
    # streaks: the line of the sheet they follow (every eighth is the floor of a valley), start, end
    first = {8: (.115, .290), 24: (.115, .400), 40: (.115, .250), 56: (.115, .345), 72: (.115, .300)}
    last = {16: (.755, .955), 48: (.755, .945), 64: (.755, .905)}
    drips = {8: .06, 24: .13, 40: .17, 56: .08, 72: .14}

    def near(i, marks):
        c = min(marks, key=lambda c: abs(c - i))
        return marks[c], abs(c - i)

    def streak(i, marks):
        """Four points on line i: outer edge, dark core from and to, outer edge. Away from a streak the four are one."""
        (a, b), d = near(i, marks)
        q = b - a
        if d == 0:
            return [a, a + .06 * q, a + .74 * q, b]
        if d == 1:
            return [a + .04 * q, a + .14 * q, a + .56 * q, a + .84 * q]
        if d == 2:
            return [a + .16 * q, a + .30 * q, a + .30 * q, a + .56 * q]
        return [sum(marks[min(marks)]) / 2] * 4

    rows = []                                                 # for every line of the sheet the heights of all edges on it
    for i in range(n + 1):
        drip, d = near(i, drips)
        run = drip * {0: 1, 1: .72, 2: .26}.get(d, 0)
        core = drip * {0: .62, 1: .34}.get(d, 0)
        q = [0.0] + streak(i, first) + [.432 + wave(i, .012, .007, .4), .466 + wave(i, .008, .005, 1.1), lap, lap, .522 + wave(i, .006, .004, 2) + core, .552 + wave(i, .009, .005, 2.6) + run]
        q += streak(i, last) + [.912 + wave(i, .012, .007, 3.3), .953 + wave(i, .008, .005, 4.1), 1.0]
        for k in range(1, len(q)):
            q[k] = max(q[k], q[k - 1])
        rows.append(q)
    CORE, HALO = "tile_dark", "wood"
    for i in range(n):
        for k in range(len(rows[0]) - 1):
            sw = "galv"
            for start, marks in ((1, first), (11, last)):
                if start <= k < start + 3:
                    far = max(near(i, marks)[1], near(i + 1, marks)[1])
                    sw = CORE if far <= 1 and k == start + 1 else (HALO if far <= 2 else "galv")
            sw = {5: HALO, 6: CORE, 7: CORE, 8: CORE, 9: HALO, 15: HALO, 16: CORE}.get(k, sw)
            ring = []
            for a, b in ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)):
                p = at(a, rows[a][b], over=b <= 7)
                if sw == "galv":
                    tone = (-.03 if b <= 7 else -.09) + (.05 if i >= n // 2 else 0)
                elif sw == HALO:                              # pale where it runs out into the grey
                    outer = b in (1, 4, 5, 10, 11, 14, 15) or (b < 5 and near(a, first)[1] == 2) or (10 < b < 15 and near(a, last)[1] == 2)
                    tone = .20 if outer else -.02
                else:
                    tone = -.20 if b in (7, 8, 17) else .03
                if not any(m.length(m.sub(p, o)) < 1e-6 for o, _ in ring):
                    ring.append((p, tone))
            for c in range(1, len(ring) - 1):
                tri = (ring[0], ring[c], ring[c + 1])
                fs.append(m.Face([p for p, _ in tri], sw, tuple(v for _, v in tri), "main", True, part))
        a, b, c, d = at(i, 0, .02), at(i + 1, 0, .02), at(i + 1, 1, .02), at(i, 1, .02)
        fs.append(m.Face([a, b, c, d], "galv", -.05, "main", True, part))
        fs += [m.Face([at(i, 0), at(i + 1, 0), b, a], "galv", 0, "main", False, part), m.Face([at(i + 1, 1), at(i, 1), d, c], CORE, -.1, "main", False, part)]
    for i in (0, n):
        ring = []
        for p in [at(i, q, over=k <= 7) for k, q in enumerate(rows[i])] + [at(i, 1, .02), at(i, 0, .02)]:
            if not ring or m.length(m.sub(p, ring[-1])) > 1e-6:
                ring.append(p)
        fs.append(m.Face(ring if i else ring[::-1], "galv", 0, "main", False, part))
    t.add(m.outward(fs))
    for z in (-1.75, -.95, -.15):
        t.add(_slope(z - .03, z + .03, .030, .084, _drop, "wood_dark", .05, L - .05))
        for i in range(0, 10, 2):
            x = L * (i + .5) / 10
            t.add(m.box(x - .016, x + .016, .138 + _drop(z), .172 + _drop(z), z - .016, z + .016, "brick_dark"))
    for x in (.5, 1.5):
        t.add(_slope(RIDGE + .03, 0.0, -.085, .034, _drop, "wood_dark", x - .025, x + .025))
    t.add(m.box(.03, L - .03, 0, .118, EAVE - .062, EAVE - .034, "wood_dark"))
    for x, z, r, seed in ((.42, -.62, .15, 4), (1.18, -1.22, .13, 8), (1.72, -.30, .16, 15), (.80, .12, .11, 21)):
        t.add(stone((x, .145 + _drop(z) + r * .46, z), (r, r * .62, r * .85), ("concrete", "ash", "concrete", "concrete_dark"), 14, seed, .2, None, seed * 31))
    return _stand(t)


def gutter():
    """A half-round gutter that hangs from the board of a roof slope, and its pipe back to the wall and down into a drain.
    z = 0 is the outside face of the wall."""
    t = _thing("build_gutter_a", 50, .3, .24)
    y, z, r, sw = 2.545, .412, .062, "galv"
    arc = lambda q: [(q * math.cos(math.pi + math.pi * i / 10), q * math.sin(math.pi + math.pi * i / 10)) for i in range(11)]
    t.add(ribbon(arc(r), .007, 0, L, sw, lambda s, h, x: (x, y + h, z + s), smooth=True))
    t.add(m.tube((0, y, z + r + .004), (L, y, z + r + .004), .009, sw, segments=8))
    for x in (.25, .95, 1.45):                                # straps, bent round it from the roof board
        t.add(ribbon([(-.066, .085), (-.066, .02)] + arc(r + .004) + [(r + .004, .016)], .008, x - .014, x + .014, "galv_dark", lambda s, h, q: (q, y + h, z + s)))
        t.add(m.tube((x, y + .004, z - r), (x, y + .004, z + r), .006, "galv_dark", segments=5))
    x, p = 1.72, .040
    t.add(m.lathe([(0, 0), (p + .012, 0), (p + .012, .05), (0, .05)], 12, sw, at=(x, y - r - .042, z)))
    t.add(m.path_tube([(x, y - r + .004, z), (x, y - .17, z), (x, y - .43, .072), (x, .36, .072), (x, .20, .13), (x, .10, .22)], p, sw, sides=12, up=(1, 0, 0)))
    for q in (.55, 1.25, 1.95):
        t.add(m.lathe([(0, q), (p + .010, q), (p + .010, q + .035), (0, q + .035)], 12, sw, at=(x, 0, .072)), m.box(x - .070, x + .070, q + .006, q + .029, 0, .028, sw))
    t.add(m.lathe([(0, 1.60), (p + .008, 1.60), (p + .008, 1.68), (0, 1.68)], 12, sw, at=(x, 0, .072)), drain(x))
    return _ends(t)


# ---------------------------------------------------------------- floors and a ceiling
def _floor(name):
    t = _thing(name, 40, .4, .2)
    t.add(m.box(0, L, 0, .10, -1, 1, "concrete_dark"))
    return t


def _lid(plan, sw, regions=(), bevel=0.0, tone=0.0, low=.10, high=.125):
    return m.prism(plan, low, high, sw, axis="y", bevel=bevel, tone=tone, paint_hi=dict(regions=list(regions)))


def floor_concrete():
    """Floated concrete, cast in four bays, with one crack and one patch."""
    t = _floor("build_floor_concrete_a")
    crack = [(.98, .30), (.80, .36), (.68, .33), (.52, .47), (.38, .50), (.27, .66), (.255, .655), (.365, .485), (.51, .452), (.675, .312), (.80, .342), (.98, .285)]
    patch = [(1.28, -.62), (1.62, -.70), (1.75, -.52), (1.68, -.30), (1.36, -.28), (1.24, -.44)]
    for i in (0, 1):
        for k in (0, 1):
            paint = [("concrete_dark", [crack])] if (i, k) == (0, 1) else [("ash", [patch])] if (i, k) == (1, 0) else []
            t.add(_lid(m.rect(i + .007, k - 1 + .007, i + .993, k - .007), "concrete", paint, .005, ((i + k) % 2) * .05 - .02))
    return _stand(t)


def floor_lino():
    """A lino floor in a check of 20 cm, with a metal strip where two lengths meet."""
    t = _floor("build_floor_lino_a")
    n, w = 10, L / 10
    squares = [("teal", [m.rect(max(.0006, i * w), max(-.9994, k * w - 1), min(L - .0006, (i + 1) * w), min(.9994, (k + 1) * w - 1))]) for i in range(n) for k in range(n) if (i + k) % 2]
    t.add(_lid(m.rect(0, -1, L, 1), "cream", squares))
    return _stand(t)


def floor_wood():
    """Pine boards, each one its own colour, the ends staggered."""
    t = _floor("build_floor_wood_a")
    rnd = random.Random(4)
    n, gap = 14, .0035
    wide = 2.0 / n
    for i in range(n):
        z = -1 + wide * i
        cuts = [0, (.62, 1.38, .30, 1.06)[i % 4], L] if i % 4 != 2 else [0, .30, 1.70, L]
        for a, b in zip(cuts, cuts[1:]):
            t.add(m.box(a + (gap if a else 0), b - (gap if b < L else 0), .10, .125, z + gap, z + wide - gap, "wood", tone=rnd.uniform(-.09, .13)))
    return _stand(t)


def floor_red():
    """Cement polished with red wax, as on the stoep of every old house: marked off in squares, round at its front edge."""
    t = _floor("build_floor_stoep_red_a")
    t.nodes[t.name] = m.box(0, L, 0, .10, -1, .945, "concrete_dark")
    edge = .955
    at = lambda p: p[0] + .9 * (p[2] + .996) / (edge + .992)      # the light falls slantwise over the floor
    knots = ((1.02, 0), (1.20, .08), (1.38, .22), (1.56, .08), (1.74, 0), (1.80, 0), (1.86, .12), (1.92, 0))

    def gloss(u):
        for (a, p), (b, q) in zip(knots, knots[1:]):
            if a <= u <= b:
                return p + (q - p) * (u - a) / (b - a)
        return 0.0

    shine = [("SHINE", [[(a, -.996), (b, -.996), (b - .9, edge - .004), (a - .9, edge - .004)]]) for (a, p), (b, q) in zip(knots, knots[1:]) if p or q]
    joints = [("JOINT", [m.rect(max(.002, q - .006), -.998, min(L - .002, q + .006), edge - .002)]) for q in (0, .5, 1.0, 1.5, 2.0)]
    joints += [("JOINT", [m.rect(.002, max(-.998, q - .006), L - .002, q + .006)]) for q in (-1, -.5, 0, .5)]
    base, top = -.21, []
    for f in _lid(m.rect(0, -1, L, edge), "maroon", shine + joints, tone=-.21):
        if f.sw == "JOINT":
            f.tone, f.sw = -.42, "maroon"
        elif f.sw == "SHINE":                                 # brightest along its middle, fading to both sides
            top += [m.Face([f.pts[0], f.pts[i], f.pts[i + 1]], "maroon", tuple(base + gloss(at(p)) for p in (f.pts[0], f.pts[i], f.pts[i + 1])), f.mat, f.smooth, f.part) for i in range(1, len(f.pts) - 1)]
            continue
        top.append(f)
    ring = [(.945, 0), (1.0, 0), (1.0, .088), (.994, .106), (.980, .119), (edge, .125), (.945, .10)]
    t.add(top, m.prism(ring, 0, L, "maroon", axis="x", tone=-.14, smooth=True))
    return _stand(t)


def ceiling():
    """Painted boards on battens with a tube light. Lay it on the walls: the boards come at the height of their top."""
    t = _thing("build_ceiling_a", 40, .4, .22)
    y, n = .092, 20
    ring = [(0, y + .022)]
    for i in range(n):                                        # a small groove between board and board
        a, b = L * i / n, L * (i + 1) / n
        ring += [(a + (.006 if i else 0), y), (b - (.006 if i < n - 1 else 0), y)] + ([(b, y + .008)] if i < n - 1 else [])
    ring.append((L, y + .022))
    t.add(m.recolour(m.prism(ring, -1, 1, "sign_white", axis="z"), "ash", lambda f, q, c: q[1] < -.2 and abs(q[0]) > .3))
    for z in (-.93, -.31, .31, .93):
        t.add(m.box(0, L, y + .0215, y + .058, z - .025, z + .025, "wood"))
    t.add(m.box(.38, 1.62, 0.040, y + .001, -.045, .045, "lamp_white", bevel=.008), m.tube((.40, .019, 0), (1.60, .019, 0), .0185, "lamp_white", segments=12, tone=.3))
    for x in (.392, 1.608):
        t.add(m.box(x - .016, x + .016, 0, .048, -.024, .024, "ash", bevel=.006))
    return _stand(t)


# ---------------------------------------------------------------- outside, against the wall
def balcony():
    """A concrete balcony with a red floor and a steel rail. z = 0 is the outside face of the wall it grows from."""
    t = _thing("build_balcony_a", 40, .4, .24)
    top, x0, x1, z1 = .16, .078, L - .078, .925
    tiles = [("red", [m.rect(.09 + .364 * i, .012 + .30 * k, .09 + .364 * i + .352, .012 + .30 * k + .288)]) for i in range(5) for k in range(3)]
    t.add(m.prism(m.rect(0, 0, L, 1.0), 0, top, "sign_white", axis="y", paint_hi=dict(regions=[("maroon", [m.rect(.08, .004, L - .08, .91)])] + tiles)))
    t.add(m.box(1.55, 1.62, top - .075, top - .03, .97, 1.10, "galv_dark"))                 # the spout for the rain
    post = lambda x, z: m.box(x - .021, x + .021, top - .004, top + 1.0, z - .021, z + .021, "charcoal") + m.box(x - .050, x + .050, top - .004, top + .021, z - .050, z + .050, "charcoal")
    for x, z in ((x0, .075), (x1, .075), (x0, z1), (x1, z1), (1.0, z1)):
        t.add(post(x, z))
    t.add(m.box(x0 - .028, x1 + .028, top + .995, top + 1.035, z1 - .032, z1 + .032, "charcoal", bevel=.008), m.box(x0, x1, top + .10, top + .13, z1 - .014, z1 + .014, "charcoal"))
    for x in (x0, x1):
        t.add(m.box(x - .032, x + .032, top + .995, top + 1.035, 0, z1 - .020, "charcoal", bevel=.008), m.box(x - .014, x + .014, top + .10, top + .13, .075, z1, "charcoal"))
        for i in range(7):
            z = .075 + (z1 - .075) * (i + 1) / 8
            t.add(m.box(x - .009, x + .009, top + .115, top + 1.0, z - .009, z + .009, "charcoal"))
    for i in range(18):
        x = x0 + (x1 - x0) * (i + .5) / 18
        t.add(m.box(x - .009, x + .009, top + .115, top + 1.0, z1 - .009, z1 + .009, "charcoal"))
    return _stand(t)


def ramp():
    """A ramp that climbs 1 in 12 to the height of the stoep and the steps, 35 cm, with a kerb and two rails on each side."""
    t = _thing("build_ramp_access_a", 40, .4, .24)
    W, top, flat, end = 1.5, .35, .40, 4.60
    y = lambda z: top if z <= flat else top - (z - flat) / 12
    marks = [(flat, flat + .30, "yellow")] + [(flat + .56 + .28 * i, flat + .585 + .28 * i, "concrete_dark") for i in range(12)] + [(end - .38, end - .08, "yellow")]
    # cut across at every mark: one long side with all those points on one line would fall apart into slivers
    cuts = [0] + sorted({z for a, b, _ in marks for z in (a, b)}) + [end]
    paint = {a: sw for a, _, sw in marks}
    rings = [[(.08, 0, z), (.08, y(z) if z < end else .006, z), (W - .08, y(z) if z < end else .006, z), (W - .08, 0, z)] for z in cuts]
    t.add(loft(rings, "concrete", colour=lambda i, k: paint.get(cuts[i]) if k == 1 else None, smooth=False))
    for a, b, x, s in ((0, .08, .04, 1), (W - .08, W, W - .04, -1)):
        t.add(m.prism([(0, 0), (0, top + .07), (flat, top + .07), (end, .076), (end, 0)], a, b, "concrete", axis="x"))
        for z in (.14, 1.18, 2.22, 3.26, 4.30):
            t.add(m.tube((x, y(z) + .05, z), (x, y(z) + .90, z), .021, "charcoal", segments=6))
        lo, hi = lambda z: y(z) + .66, lambda z: y(z) + .92
        t.add(m.path_tube([(x, lo(.14), .14), (x, lo(.14), .03), (x, hi(.14), .03), (x, hi(.14), flat), (x, hi(4.3), 4.3), (x, hi(4.3) - .02, 4.55), (x, lo(4.3) - .02, 4.55), (x, lo(4.3), 4.3)], .023, "charcoal", sides=8, up=(1, 0, 0)))
        t.add(m.path_tube([(x, lo(.1), .1), (x, lo(.1), flat), (x, lo(4.31), 4.31)], .019, "charcoal", sides=8, up=(1, 0, 0)))
    return _stand(t)


# ---------------------------------------------------------------- more outside walls
def wall_window_wide():
    """The wide steel window of so many flats and schools: small panes, two sashes that swing out."""
    x0, x1, y0, y1 = hole = (.2, 1.8, .9, 2.1)
    t = _wall("build_wall_window_wide_a", "a", hole)
    t.add(_foot((0, L)), _surround(x0, x1, y0 - .02, y1))
    sw, g = "tank_green", .034
    t.add(m.frame(x0 + g, x1 - g, y0 + .06 + g, y1 - g, -.045, .045, g + .004, sw))
    a, b, c, d = x0 + g, x1 - g, y0 + .06 + g, y1 - g
    n, rows = 6, 4
    for i in range(1, n):
        x = a + (b - a) * i / n
        w = .021 if i in (2, 4) else .010
        t.add(m.box(x - w, x + w, c - .004, d + .004, -.026 if i in (2, 4) else -.018, .038 if i not in (2, 4) else .042, sw))
    for k in range(1, rows):
        q = c + (d - c) * k / rows
        t.add(m.box(a - .004, b + .004, q - .010, q + .010, -.0175, .0375, sw))
    t.add(m.box(a - .004, b + .004, c - .004, d + .004, .004, .016, "glass", mat="glass"))
    for s in (0, 1):                                          # the sashes at both sides stand out a little, with stays inside
        p, q = (a + .012, a + (b - a) * 2 / n - .012) if not s else (a + (b - a) * 4 / n + .012, b - .012)
        t.add(m.frame(p + .018, q - .018, c + .024, d - .024, -.0175, .062, .018, sw))
        x = (q - .021) if not s else (p + .021)
        t.add(m.box(x - .011, x + .011, 1.44, 1.58, -.052, -.020, "ochre", bevel=.004), m.box((p + q) / 2 - .12, (p + q) / 2 + .12, c + .007, c + .027, -.052, -.015, "ochre", bevel=.004))
    t.add(m.box(x0 - .12, x1 + .12, .81, .966, T - .02, T + .10, "concrete", bevel=.012), m.box(x0 - .07, x1 + .07, .87, .966, -T - .025, -T + .06, "sign_white"))
    return _stand(t)


def wall_garage():
    """A piece of 3 m with a steel tip-up door. The door turns about its top edge, where its origin is."""
    t = _thing("build_wall_garage_a")
    W, x0, x1, y1 = 3.0, .28, 2.72, 2.14
    t.add(solid([(0, 0), (x0, 0), (x0, y1), (x1, y1), (x1, 0), (W, 0), (W, H), (0, H)], OUT["a"]))
    t.add(_foot((0, x0 - .10), (x1 + .10, W)), _surround(x0, x1, 0, y1))
    t.add(m.prism([(x0 - .004, 0), (x0 + .045, 0), (x0 + .045, y1 - .045), (x1 - .045, y1 - .045), (x1 - .045, 0), (x1 + .004, 0), (x1 + .004, y1 + .004), (x0 - .004, y1 + .004)], -.075, .055, "galv_dark"))
    t.add(m.box(x0 + .002, x1 - .002, 0, .018, -T + .004, T + .024, "concrete_dark"))
    a, b, low, high = x0 + .055, x1 - .055, .028, y1 - .055
    leaf = m.box(a, b, low, high, -.012, .016, "sign_white")
    n = 8
    step = (high - low - .10) / n
    for i in range(n):                                        # wide ribs, pressed out of the sheet
        y = low + .05 + step * (i + .5)
        leaf += m.prism([(.013, y - .108), (.042, y - .080), (.042, y + .080), (.013, y + .108)], a + .05, b - .05, "sign_white", axis="x")
    mid = low + .05 + step * 3.0
    leaf += m.box(1.44, 1.56, mid - .024, mid + .024, .012, .038, "charcoal", bevel=.006) + m.tube((1.5, mid, .03), (1.5, mid, .080), .012, "charcoal", segments=8) + m.box(1.43, 1.57, mid - .013, mid + .013, .070, .094, "charcoal", bevel=.006)
    leaf += m.box(a + .022, b - .022, low - .014, low + .019, -.034, .040, "charcoal", bevel=.006)
    for q in (a + .022, b - .072, (a + b) / 2 - .025):                # inside: a frame of steel angles, two arms and their springs
        leaf += m.box(q, q + .05, low + .02, high, -.050, -.008, "galv")
    for q in (low + .06, (low + high) / 2, high - .05):
        leaf += m.box(a + .022, b - .022, q, q + .045, -.046, -.008, "galv")
    for x, s in ((a + .047, 1), (b - .047, -1)):
        leaf += m.box(x - .018, x + .018, .62, 1.72, -.076, -.050, "charcoal") + m.lathe([(0, .74), (.022, .74), (.022, 1.36), (0, 1.36)], 10, "galv_dark", at=(x + s * .05, 0, -.066))
    t.part("door", (1.5, high, 0), leaf)
    return _stand(t)


def wall_hatch():
    """The serving hatch of a house shop: burglar bars with a gap for the goods, a counter, and a flap that keeps off the sun."""
    x0, x1, y0, y1 = hole = (.4, 1.6, 1.0, 1.92)
    t = _wall("build_wall_hatch_a", "a", hole)
    t.add(_foot((0, L)))
    t.add(m.frame(x0 + .04, x1 - .04, y0 + .04, y1 - .04, -.06, T + .022, .044, "blue"))
    t.add(m.box(x0 - .10, x1 + .10, y0 - .075, y0 - .002, T - .01, T + .26, "wood", bevel=.010), m.box(x0 - .06, x1 + .06, y0 - .065, y0 + .012, -T - .24, -T + .01, "wood", bevel=.010))
    for x in (x0 + .06, x1 - .06):                            # brackets under both shelves
        for s, d in ((1, .20), (-1, .18)):
            t.add(m.prism([(s * T, y0 - .072), (s * (T + d), y0 - .072), (s * T, y0 - .27)], x - .015, x + .015, "charcoal", axis="x"))
    for i in range(9):
        x = x0 + .04 + (x1 - x0 - .08) * (i + .5) / 9
        t.add(m.tube((x, 1.235, .03), (x, y1 - .036, .03), .009, "charcoal", segments=5))
    for y in (1.235, 1.56):
        t.add(m.box(x0 + .036, x1 - .036, y - .012, y + .012, .018, .042, "charcoal"))
    long, lean = .86, 68                                      # the flap, made shut and then swung up
    top, z = y1 + .035, T + .034
    flap = m.box(x0 - .03, x1 + .03, top - long, top, z - .010, z + .012, "blue")
    for y in (top - long + .03, top - .06):
        flap += m.box(x0 - .01, x1 + .01, y - .02, y + .02, z + .010, z + .034, "blue")
    for x in (x0 + .01, 1.0, x1 - .01):
        flap += m.box(x - .02, x + .02, top - long + .01, top - .01, z + .010, z + .034, "blue")
    for x in (x0 + .1, x1 - .1):
        flap += m.tube((x - .05, top + .004, z - .004), (x + .05, top + .004, z - .004), .013, "steel", segments=8)
    m.rotate(flap, "x", -lean, (0, top, z))
    k, c, s = long - .18, math.cos(math.radians(lean)), math.sin(math.radians(lean))
    for x in (x0 + .0, x1 - .0):                              # the two rods that hold it up
        flap += m.tube((x, 1.40, T + .012), (x, top - k * c, z + k * s), .010, "steel", segments=6)
    t.part("flap", (1.0, top, z), flap)
    return _stand(t)


def wall_iron():
    """Corrugated iron on a wooden frame, sheets from three places: the wall of many a home and workshop."""
    t = _thing("build_wall_iron_a", 55, .5, .24)
    n, z = 60, .024
    wave = lambda a, b, up=0.0: [(L * i / n, z + up + .0225 - .0225 * math.cos(math.tau * 10 * i / n)) for i in range(a, b + 1)]
    sheet = lambda a, b, y0, y1, sw, up=0.0, tone=0.0: t.add(m.strip(wave(a, b, up), .012, y0, y1, sw, lambda s, h, y: (s, y, h), tone=tone, smooth=True))
    for a, b, y0, y1, sw, tone in ((0, 21, .02, 1.72, "teal", 0), (0, 21, 1.72, H, "galv", 0), (21, 42, .02, H, "sky", 0), (42, 60, .02, .98, "maroon", 0), (42, 60, .98, H, "teal", .06)):
        sheet(a, b, y0, y1, sw, 0, tone)
    sheet(12, 30, .42, 1.12, "ochre", .036)                   # a patch over a hole
    for x in (.5, .9):
        for y in (.48, 1.06):
            t.add(m.box(x - .012, x + .012, y - .012, y + .012, z + .030, z + .105, "charcoal"))
    rails = (.14, 1.0, 1.80, 2.56)
    for y in rails:
        t.add(m.box(0, L, y - .038, y + .038, -.028, z - .012, "wood"))
        for i in range(0, 10, 2):
            x = .1 + .2 * i
            if not (.36 < x < 1.04 and .4 < y < 1.15):
                t.add(m.box(x - .013, x + .013, y - .013, y + .013, z + .040, z + .067, "charcoal"))
    for a, b in ((0, .038), (.962, 1.038), (L - .038, L)):    # posts; those at the ends are halves, the next piece brings the other
        t.add(m.box(a, b, 0, H, -.075, -.026, "wood", tone=-.05))
    for a, b in (((.05, .20), (.93, .96)), ((1.07, 1.04), (1.95, 1.76))):
        d = m.norm((b[0] - a[0], b[1] - a[1], 0))
        t.add(m.prism([(a[0] - d[1] * .03, a[1] + d[0] * .03), (a[0] + d[1] * .03, a[1] - d[0] * .03), (b[0] + d[1] * .03, b[1] - d[0] * .03), (b[0] - d[1] * .03, b[1] + d[0] * .03)], -.052, -.024, "wood", tone=.05))
    return _stand(t)


def wall_glass():
    """A glass front in dark aluminium, with the white band at chest height that stops people walking into it."""
    t = _thing("build_wall_glass_a")
    z, sw = HALF, "charcoal"
    for a, b in ((0, .03), (.97, 1.03), (L - .03, L)):        # uprights; those at the ends are halves
        t.add(m.box(a, b, 0, H, -z, z, sw))
    rows = ((0, .10), (2.10, 2.16), (H - .07, H))
    for a, b in ((.03, .97), (1.03, L - .03)):
        for y0, y1 in rows:
            t.add(m.box(a, b, y0, y1, -z + .012, z - .012, sw))
        for y0, y1, name in ((.10, 1.02, "glass"), (1.02, 1.09, "sign_white"), (1.09, 1.42, "glass"), (1.42, 1.49, "sign_white"), (1.49, 2.10, "glass"), (2.16, H - .07, "glass")):
            t.add(m.box(a, b, y0, y1, -.006, .006, name, mat="glass" if name == "glass" else "main"))
    return _stand(t)


def wall_half_done():
    """Hollow cement blocks, the wall racked back in steps, a line stretched for the next row and the trowel left on top."""
    t = _thing("build_wall_half_done_a", 40, .3, .28)
    rnd = random.Random(3)
    d, j, row, long = .095, .008, .20, .40
    ends = [2.0, 2.0, 2.0, 1.8, 1.6, 1.0, .8]

    def hollow(a, b, y0, y1, tone):
        w = (b - a - .10) / 2 if b - a > .3 else b - a - .07
        holes = [m.rect(x, -.062, x + w, .062) for x in ((a + .035, b - .035 - w) if b - a > .3 else (a + .035,))]
        fs = solid(m.rect(a, -d, b, d), "concrete", holes, z0=y0, z1=y1, inside="concrete", reveal="concrete_dark")
        for f in fs:
            f.tone = tone
        return m.rotate(fs, "x", -90)

    for r, end in enumerate(ends):
        over = ends[r + 1] if r + 1 < len(ends) else 0.0
        y0, y1 = row * r + (j if r else 0), row * (r + 1) - (j if r + 1 < len(ends) else 0)
        cuts = [0.0] + ([.2] if r % 2 else [])
        while cuts[-1] < end - .01:
            cuts.append(min(end, cuts[-1] + long))
        solid_to = 0.0
        for a, b in zip(cuts, cuts[1:]):
            p, q = a + (j if a else 0), b - (j if b < end or end < 2 else 0)
            tone = rnd.uniform(-.07, .06)
            if b > over + .01:
                t.add(hollow(p, q, y0, y1, tone))
                if a:                                         # the joint beside it
                    t.add(m.box(a - .0085, a + .0085, row * r + (.002 if r else 0), y1 - .022, -d + .021, d - .021, "mortar"))
            else:
                t.add(m.box(p, q, y0, y1, -d, d, "concrete", tone=tone))
                solid_to = b
        if solid_to:
            t.add(m.box(.021, solid_to - (.021 if solid_to == end else .024), row * r + (.001 if r else .021), row * (r + 1) + .015, -d + .021, d - .021, "mortar"))
        elif r:
            t.add(m.box(.021, end - .03, row * r - j - .004, row * r + j + .004, -d + .021, d - .021, "mortar"))
    top = row * len(ends)
    t.add(m.prism([(.80, 1.186), (.985, 1.186), (.965, 1.222), (.91, 1.240), (.83, 1.226)], -.075, .075, "mortar", axis="z", bevel=.012))     # mortar for the next block
    t.add(m.tube((.036, top + .16, d + .03), (1.93, top + .16, d + .03), .005, "reflect", segments=5))
    for x, y0 in ((.036, top - .2), (1.93, .36)):             # the line runs between two pins driven into the joints
        t.add(m.tube((x, y0, d + .03), (x, top + .21, d + .03), .010, "steel", segments=7), m.box(x - .012, x + .012, y0 + .03, y0 + .055, d - .006, d + .04, "steel"))
    blade = m.prism([(-.006, 0), (.006, 0), (.058, -.17), (.050, -.20), (-.050, -.20), (-.058, -.17)][::-1], -.003, .003, "steel", axis="z")
    blade = m.rotate(blade, "z", 180) + m.path_tube([(0, .19, 0), (0, .225, .004), (0, .235, .035), (0, .27, .045)], .006, "steel", sides=6, up=(1, 0, 0)) + m.lathe([(0, .26), (.013, .264), (.017, .31), (.012, .37), (0, .378)], 10, "wood", at=(0, 0, .045))
    t.add(m.move(m.rotate(m.rotate(blade, "x", -14), "z", -16), .885, 1.215, 0))         # the trowel stands in it
    return _stand(t)


THINGS = {
    "build_wall_inner_a": inner_wall, "build_wall_inner_door_a": inner_door, "build_door_panel_a": door_panel, "build_door_steel_a": door_steel,
    "build_floor_concrete_a": floor_concrete, "build_floor_lino_a": floor_lino, "build_floor_wood_a": floor_wood, "build_floor_stoep_red_a": floor_red, "build_ceiling_a": ceiling,
    "build_stairs_straight_a": stairs, "build_balcony_a": balcony, "build_ramp_access_a": ramp,
    "build_roof_corner_a": roof_corner, "build_roof_leanto_a": roof_leanto, "build_roof_sheet_rusty_a": roof_rusty, "build_gutter_a": gutter,
    "build_wall_window_wide_a": wall_window_wide, "build_wall_garage_a": wall_garage, "build_wall_hatch_a": wall_hatch, "build_wall_half_done_a": wall_half_done, "build_wall_iron_a": wall_iron, "build_wall_glass_a": wall_glass,
}
