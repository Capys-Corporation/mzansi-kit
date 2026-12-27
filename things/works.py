"""Vehicles that carry, pull and serve: an open taxi, a coach with its trailer, trucks, a clinic, carts. In centimetres where
nothing else is said. No maker's face, no badges, no company's colours, blank plates. The driver sits on the right (-x). All
wheels are loose parts that turn on their own middle; "rear2" is the axle behind "rear", "drive" is an axle under a tractor unit."""
import math

from kit import mesh as m
from things import bakkie, veh
from things.car import _bus_box, _seam, _seat as low_seat
from things.common import cm, metres
from things.fleet import cab, pair, seam, side, tail_bar, tanks, wheel
from things.housing import _beam, _ring, disc
from things.veh import arch, dark_arch, lettering, lip, rounded, steering


# ---------------------------------------------------------------- shared
def roll(t, name, x, z, r, w, hub="galv", body=6, sw="black", segs=18):
    """Two loose wheels and the axle that carries them."""
    for s, hand in ((1, "left"), (-1, "right")):
        t.part("wheel_%s_%s" % (name, hand), (s * x, r, z), wheel(s * x, z, r, w, hub, segs=segs))
    t.add(m.tube((-x, r, z), (x, r, z), body, sw, segments=8))


def under(t, z0, z1, axles, r=48, w=30, track=91, hub="galv", single=("front",), segs=18):
    """Two long rails on their axles. axles: {name: z}; all but the `single` ones carry broad double tyres."""
    t.add(pair(m.box(28, 42, 58, 78, z0, z1, "charcoal")))
    for name, z in axles.items():
        x, wide = (track, w) if name in single else (track - 5, w + 14)
        roll(t, name, x, z, r, wide, hub, segs=segs)
        t.add(pair(m.box(30, 40, r, 60, z - 14, z + 14, "black")))


def guards(t, zs, sw="charcoal", r=48, x0=62, x1=107):
    """A mudguard over every rear wheel, on two brackets."""
    for z in zs:
        t.add(lip(z, r, r + 3, 2.6, x0, x1, sw, 22, 158, 9), pair(m.box(34, x0 + 4, 2 * r + 1.6, 2 * r + 5, z - 3, z + 3, "charcoal")), pair(m.box(33, 38, 74, 2 * r + 4, z - 3, z + 3, "charcoal")))


def drop(t, test, node=None):
    """Take away whole pieces of a model: test(low corner, high corner, colour of its first face)."""
    faces, own = t.nodes[node or t.name], {}
    for f in faces:
        own.setdefault(f.part, []).append(f)
    gone = set()
    for part, fs in own.items():
        pts = [p for f in fs for p in f.pts]
        if test([min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)], fs[0].sw):
            gone.add(part)
    t.nodes[node or t.name] = [f for f in faces if f.part not in gone]
    return len(gone)


def rename(t, name):
    t.nodes = {(name if k == t.name else k): v for k, v in t.nodes.items()}
    t.origins = {(name if k == t.name else k): v for k, v in t.origins.items()}
    t.name = name
    return t


def bent(points, half, x0, x1, sw, bevel=0.0):
    """A flat arm seen from the side: a line of (z, y) with half its height at every point, x0 to x1 thick."""
    up, low = [], []
    for i, (p, h) in enumerate(zip(points, half)):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1])
        n = (-(b[1] - a[1]) / q * h, (b[0] - a[0]) / q * h)
        up.append((p[0] + n[0], p[1] + n[1]))
        low.append((p[0] - n[0], p[1] - n[1]))
    return m.prism(low + up[::-1], x0, x1, sw, axis="x", bevel=bevel)


def ram(a, b, r=5.0, out=.45, sw="charcoal"):
    """A hydraulic cylinder: the barrel, the bright rod that comes `out` of it, an eye at both ends."""
    q = m.add(a, m.mul(m.sub(b, a), 1 - out))
    done = m.tube(a, q, r, sw, segments=9) + m.tube(m.add(a, m.mul(m.sub(b, a), .8 - out)), b, r * .55, "steel", segments=8)
    for p in (a, b):
        done += m.tube((p[0] - r * 1.1, p[1], p[2]), (p[0] + r * 1.1, p[1], p[2]), r * 1.05, sw, segments=9)
    return done


def ladder(x0, x1, y0, y1, z, n, r=1.6, sw="steel"):
    """Upright, facing the z axis."""
    out = m.tube((x0, y0, z), (x0, y1, z), r * 1.2, sw, segments=6) + m.tube((x1, y0, z), (x1, y1, z), r * 1.2, sw, segments=6)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .6) / n
        out += m.tube((x0, y, z), (x1, y, z), r, sw, segments=5)
    return out


# ---------------------------------------------------------------- the open taxi
def _seat(x, z, floor):
    """A whole passenger seat, in metres: legs, cushion, back and head rest."""
    out = m.prism([(z - .11, floor + .44), (z + .12, floor + .40), (z + .05, 1.68), (z - .09, 1.71)], x - .19, x + .19, "seat", axis="x")
    out += m.prism([(z - .06, floor + .34), (z + .40, floor + .37), (z + .42, floor + .46), (z - .02, floor + .48)], x - .20, x + .20, "seat", axis="x", bevel=.02)
    out += m.prism([(z - .14, 1.735), (z + .01, 1.735), (z - .01, 1.83), (z - .13, 1.83)], x - .11, x + .11, "seat", axis="x")
    out += m.box(x - .05, x + .05, 1.67, 1.745, z - .075, z - .045, "charcoal")
    for q in (z + .02, z + .34):
        out += m.box(x - .17, x + .17, floor + .30, floor + .36, q - .02, q + .02, "charcoal") + m.both_sides(m.box(.13, .17, floor - .01, floor + .32, q - .02, q + .02, "charcoal")) if x == 0 else \
            m.box(x - .17, x + .17, floor + .30, floor + .36, q - .02, q + .02, "charcoal") + m.box(x - .17, x - .13, floor - .01, floor + .32, q - .02, q + .02, "charcoal") + m.box(x + .13, x + .17, floor - .01, floor + .32, q - .02, q + .02, "charcoal")
    return out


def open_taxi():
    """The plain taxi of the pack with its sliding door pushed back: a real way in, a step, a floor and whole seats. In metres."""
    t = rename(veh._full_taxi(), "veh_taxi_minibus_open_a")
    pts = [p for f in t.nodes[t.name] for p in f.pts]
    dz = min(p[2] for p in pts) + 2.71                        # it stands on its own middle now
    put = lambda faces: m.move(faces, 0, 0, dz)
    a, b, belt, half = .06, 1.02, 1.25, veh.WIDTH / 2        # the doorway
    near = lambda v, w: abs(v - w) < .012
    gone = drop(t, lambda lo, hi, sw: (sw == "white" and hi[2] - lo[2] > 5 and hi[1] < 1.3)                       # the closed body
                or (lo[0] > .80 and near(lo[2] - dz, a) and near(hi[2] - dz, b) and near(hi[1], 1.82))              # the pane of the door
                or (lo[0] > .80 and near(lo[2] - dz, -2.45) and near(hi[2] - dz, 2.22))                              # the belt rail
                or (lo[0] > .92 and near(lo[2] - dz, .78) and near(hi[2] - dz, .96))                                 # its handle
                or (sw == "seat" and -.45 < lo[2] - dz and hi[2] - dz < .66)
                or (sw == "charcoal" and near(lo[1], 1.67) and -.45 < lo[2] - dz and hi[2] - dz < .66))
    assert gone >= 16, gone
    F, R = veh.FRONT_AXLE, veh.REAR_AXLE
    nose = veh._arch(F) + [(2.50, .40), (2.62, .48), (2.66, .62), (2.65, .97), (2.59, 1.06), (2.32, 1.20), (2.25, belt)]
    tail = [(-2.62, belt), (-2.66, 1.17), (-2.66, .46), (-2.63, .40)] + veh._arch(R)
    whole = tail + nose
    front = lambda z: [(z, .40)] + nose + [(z, belt)]
    behind = lambda z: tail + [(z, .40), (z, belt)]
    line = veh._seam
    skirt = [("charcoal", [m.rect(-2.57, .485, -1.93, .575)])]
    right = skirt + [("charcoal", [m.rect(-.90, .485, 1.19, .575)]), ("reflect", [m.rect(-2.57, .865, 1.0, .915)]), line(1.10, .62, 1.10, 1.17), line(2.13, .86, 2.13, 1.14), line(1.11, .62, 1.22, .62),
                     ("galv_dark", [m.rect(-.62, .88, -.40, 1.06), m.rect(-.605, .895, -.415, 1.045)])]
    left_back = skirt + [("charcoal", [m.rect(-.90, .485, a - .08, .575)]), ("reflect", [m.rect(-2.57, .865, a - .08, .915)]), ("charcoal", [m.rect(-1.15, 1.085, a - .08, 1.12)])]
    body = m.prism(whole, -half, -.55, "white", axis="x", bevel=.07, paint_lo=dict(regions=right))
    body += m.prism(front(b + .05), -.70, .85, "white", axis="x", bevel=.07) + m.prism(behind(-.88), -.70, .85, "white", axis="x", bevel=.02)
    body += m.prism(front(b), .70, half, "white", axis="x", bevel=.07, paint_hi=dict(regions=[line(2.13, .86, 2.13, 1.14)])) + m.prism(behind(a), .74, half, "white", axis="x", bevel=.07, paint_hi=dict(regions=left_back))
    for zc in (R, F):
        m.recolour(body, "charcoal", lambda f, n, c: abs(math.hypot(c[2] - zc, c[1] - veh.WHEEL_R) - .42) < .035 and c[1] > .41 and abs(n[0]) < .3)
    m.recolour(body, "interior", lambda f, n, c: n[1] > .95 and abs(c[1] - belt) < .01)
    m.recolour(body, "interior", lambda f, n, c: -.95 < c[2] < 1.12 and abs(c[0]) < .80 and (n[0] > .5 or (n[0] < -.5 and c[0] > .5) or abs(n[2]) > .5) and f.sw == "white")
    t.add(put(body))
    # the floor inside with a rubber mat, the step with its yellow edge
    floor = .56
    t.add(put(m.box(-.58, .80, .47, floor, -.92, 1.10, "charcoal")), put(m.box(.70, .915, .385, .455, a - .04, b + .04, "charcoal", bevel=.01)), put(m.box(.895, .938, .392, .462, a + .02, b - .02, "reflect")))
    t.add(put(m.box(.765, .815, .44, floor + .015, a - .02, b + .02, "galv")))
    for z in (.42, -.42):
        for x in (-.44, -.04, .36) if z < 0 else (-.44, -.04):
            t.add(put(_seat(x, z, floor)))
    # a grab rail beside the way in
    t.add(put(m.path_tube([(.80, .95, b + .03), (.74, 1.0, b - .03), (.74, 1.70, b - .03), (.80, 1.76, b + .03)], .014, "yellow", sides=6)))
    for z0, z1 in ((-2.45, a), (b, 2.22)):
        t.add(put(m.box(.84, .964, 1.215, 1.27, z0, z1, "black")))
    # the door itself, pushed back on its rail; it slides 1.0 m to the front and 4 cm in
    z0, z1 = -1.10, .04
    sheet = [(z0 + .10, .47), (z1, .47), (z1, belt), (z0, belt), (z0, .72)]
    leaf = m.prism(sheet, .950, .992, "white", axis="x", bevel=.012, paint_hi=dict(regions=[("reflect", [m.rect(z0 + .02, .865, z1 - .02, .915)]), ("charcoal", [m.rect(z0 + .14, .485, z1 - .02, .575)])]))
    leaf += m.box(.945, .999, belt - .035, 1.28, z0, z1, "black") + m.box(.947, .994, 1.80, 1.86, z0, z1, "black")
    for q in (z0 + .035, z1 - .035):
        leaf += m.box(.948, .992, 1.26, 1.82, q - .035, q + .035, "black")
    leaf += m.box(.963, .977, 1.265, 1.815, z0 + .03, z1 - .03, "glass", mat="glass") + m.box(.985, 1.018, 1.01, 1.05, z1 - .26, z1 - .08, "charcoal")
    leaf += m.box(.80, .97, 1.085, 1.12, z0 + .10, z0 + .20, "charcoal") + m.box(.84, .97, 1.835, 1.86, z1 - .16, z1 - .06, "charcoal") + m.box(.84, .97, .50, .53, z1 - .16, z1 - .06, "charcoal")
    t.part("door_slide", (.97, .47, z1 + dz), put(leaf))
    return t.settle().scale(veh.SIZE)


# ---------------------------------------------------------------- trucks
def _hull(rows, sw, n=28, p=2.5, tone=0.0, colour=None):
    """A tank lying along z: rows of (z, half width, half height, height of its middle), squarish oval."""
    f = lambda c: math.copysign(abs(c) ** (2 / p), c)
    part, fs = m.new_part(), []
    rings = [[(a * f(math.sin(math.tau * (i + .5) / n)), y + b * f(math.cos(math.tau * (i + .5) / n)), z) for i in range(n)] for z, a, b, y in rows]
    for k, (u, v) in enumerate(zip(rings, rings[1:])):
        fs += [m.Face([u[i], v[i], v[(i + 1) % n], u[(i + 1) % n]], (colour(k, i) if colour else None) or sw, tone, "main", True, part) for i in range(n)]
    return m.outward(fs + [m.Face(rings[0], sw, tone, "main", True, part), m.Face(rings[-1][::-1], sw, tone, "main", True, part)])


def _tap(x, y, z):
    """A brass tap that looks back and down, with a blue lever."""
    return m.path_tube([(x, y, z), (x, y, z - 9), (x, y - 9, z - 11)], 2.1, "ochre", sides=8) + m.tube((x, y, z - 6), (x, y + 6, z - 6), 1.5, "ochre", segments=6) + m.box(x - 6, x + 6, y + 5, y + 7.4, z - 7.6, z - 4.4, "blue", bevel=.6)


def water_tanker():
    """An oval tank on three axles: hatches and a walkway on top, taps in a row behind for buckets, a hose on the side."""
    t = cm("veh_truck_tanker_water_a", 45, .7)
    under(t, -332, 190, {"front": 212, "rear": -140, "rear2": -250})
    cab(t, "sign_white", 142, 300)
    guards(t, (-140, -250))
    mid, a, b = 184, 113, 80
    ends = [(0, .80), (5, .93), (12, .985), (22, 1)]
    rows = [(-334 + d, a * k, b * k, mid) for d, k in ends] + [(126 - d, a * k, b * k, mid) for d, k in ends[::-1]]
    t.add(_hull(rows, "sky"))
    for z in (-300, -178, -30, 92):                             # hoops, each on a saddle that stands on the rails
        t.add(_hull([(z - 5, a + 2.4, b + 2.4, mid), (z + 5, a + 2.4, b + 2.4, mid)], "blue"))
        t.add(m.prism([(-74, 118), (-46, 77), (46, 77), (74, 118)], z - 5, z + 5, "charcoal"))
    for s, flip in ((1, -1), (-1, 1)):                          # the word, on a plate that lies on the skin
        paint = dict(regions=lettering("WATER", -104, mid, 27, "sign_white", flip))
        t.add(m.prism(m.rect(-170, mid - 23, -38, mid + 23), *sorted((s * 104, s * (a + 2.2))), "blue", axis="x", bevel=1, **{"paint_hi" if s > 0 else "paint_lo": paint}))
    # on top: a walkway with a low rail, two hatches
    top = mid + b
    t.add(m.box(-34, 34, top - 5, top + 3, -312, 104, "galv_dark"))
    for z in (-228, 28):
        t.add(m.lathe([(0, 0), (23, 0), (23, 11), (26, 11), (26, 15), (20, 19), (0, 21)], 16, "galv", at=(0, top + 2, z), exact=True), m.box(-4, 4, top + 20, top + 26, z - 12, z + 12, "charcoal", bevel=1), m.box(-5, 5, top + 8, top + 18, z - 31, z - 20, "charcoal", bevel=1))
    for s in (1, -1):
        t.add(m.path_tube([(s * 33, top, -306), (s * 33, top + 30, -300), (s * 33, top + 30, 92), (s * 33, top, 98)], 1.8, "yellow", sides=6, up=(1, 0, 0)))
        for z in (-172, -38):
            t.add(m.tube((s * 33, top, z), (s * 33, top + 30, z), 1.6, "yellow", segments=6))
    # behind: a ladder, the pipe with four taps, the big outlet with its red valve wheel
    t.add(ladder(56, 88, 84, top + 34, -341, 8), m.path_tube([(56, top + 34, -341), (50, top + 36, -326), (33, top + 28, -306)], 1.9, "steel", sides=6), m.path_tube([(88, top + 34, -341), (64, top + 36, -322), (33, top + 29, -296)], 1.9, "steel", sides=6))
    for x in (56, 88):
        for y, z in ((130, -331), (218, -331)):
            t.add(m.tube((x, y, -341), (x * .92, y, z + 6), 1.5, "steel", segments=5))
    t.add(m.tube((-100, 98, -340), (42, 98, -340), 4, "galv", segments=10), m.tube((-28, 98, -340), (-28, 126, -330), 4, "galv", segments=10), m.lathe([(0, 0), (12, 0), (12, 5), (7, 5), (7, 12), (0, 12)], 14, "galv", at=(-28, 132, -340), axis="z", exact=True))
    for x in (-88, -58, 2, 32):
        t.add(_tap(x, 98, -341))
    for x in (-96, 38):
        t.add(m.box(x - 3, x + 3, 74, 98, -338, -326, "charcoal"))
    t.add(_ring(-28, 152, -345, 11, 1.6, "red", "z", 16, 6), m.tube((-39, 152, -345), (-17, 152, -345), 1.3, "red", segments=5), m.tube((-28, 141, -345), (-28, 163, -345), 1.3, "red", segments=5), m.tube((-28, 152, -346), (-28, 152, -326), 2.2, "steel", segments=8))
    # the hose, coiled on a hook on the driver's side
    for i, r in enumerate((24, 20.5, 17)):
        t.add(_ring(-a - 5.5 - .8 * i, mid - 6, 34 + i, r, 2.7, "rubber", "x", 22, 6))
    t.add(m.box(-a - 10, -a + 14, mid + 8, mid + 13, 28, 42, "steel", bevel=1), m.box(-a - 12, -a - 7, mid + 8, mid + 20, 28, 42, "steel", bevel=1), m.path_tube([(-a - 5, mid - 30, 34), (-a - 3, mid - 52, 44), (-a + 4, mid - 74, 52), (-a + 26, 92, 56), (-80, 84, 56)], 2.7, "rubber", sides=8))
    tail_bar(t, 56, -342)
    t.add(pair(m.box(28, 42, 46, 70, -338, -326, "charcoal")))
    tanks(t, -8, 96)
    return metres(t)


def tow_truck():
    """A recovery truck: a low deck with lockers, a crane that reaches over the tail with a cable and a hook, a fork that lifts a car by its
    wheels, amber lamps everywhere."""
    t = cm("veh_truck_tow_a", 45, .7)
    under(t, -300, 190, {"front": 212, "rear": -170})
    cab(t, "ochre", 142, 300)
    body = rounded([(-306, 62)] + arch(-170, 48, 60, 62, 11) + [(128, 62), (128, 116), (-306, 116)], 114, 1.6, "ochre",
                   paint=dict(regions=[("reflect", [m.rect(a, 108.6, b, 111)]) for a, b in ((-298, -236), (-104, 120))] + [r for z0, z1 in ((-96, -28), (-20, 48), (56, 120)) for r in (("galv_dark", [m.rect(z0, 68, z1, 104)]), ("galv", [m.rect(z0 + 2, 70, z1 - 2, 102)]))]))
    dark_arch(body, -170, 48, 60, "black")
    t.add(body, m.box(-104, 104, 114, 119, -300, 122, "charcoal"), lip(-170, 48, 59, 5, 109, 117, "charcoal", 14, 166, bevel=.6))
    for z in (-62, 14, 88):
        t.add(pair(m.box(112, 117.4, 96, 99.6, z - 9, z + 9, "charcoal", bevel=.8)))
    # a frame behind the cab with a mesh, and the bar of amber lamps on the roof
    for x in (-98, -33, 33, 98):
        t.add(m.box(x - 3, x + 3, 116, 262, 118, 125, "charcoal"))
    for y in (150, 206, 258):
        t.add(m.box(-101, 101, y - 3, y + 3, 119, 124, "charcoal"))
    t.add(m.box(-88, 88, 249, 257, 196, 222, "charcoal", bevel=2), pair(m.box(28, 86, 255, 271, 198, 220, "lamp_amber", bevel=4)), m.box(-25, 25, 255, 267, 200, 218, "sign_white", bevel=2))
    t.add(pair(m.box(80, 96, 259, 273, 113, 129, "lamp_amber", bevel=3)), pair(m.box(46, 66, 243, 257, 106, 120, "lamp_white", bevel=1.6)))
    # the crane: a turntable post, two arms that slide in each other, a ram below, a winch with its cable
    t.add(disc(0, 118, -20, 40, 10, "charcoal", "y", 18), m.prism([(-52, 126), (12, 126), (-4, 186), (-34, 192)], -20, 20, "ochre", axis="x", bevel=2), pair(m.box(16, 26, 126, 194, -46, 2, "charcoal", bevel=1.5)))
    a, b, c = (0, 176, -14), (0, 270, -230), (0, 311, -324)
    t.add(_beam(a, b, 32, 28, "ochre"), _beam(m.add(a, m.mul(m.sub(b, a), .7)), c, 22, 19, "steel"), ram((0, 136, -52), (0, 232, -176), 7.5, .4))
    t.add(m.tube((-28, 180, -18), (28, 180, -18), 6, "steel", segments=10), pair(m.box(9, 13.5, 294, 320, -338, -306, "charcoal", bevel=1)), disc(-4, 309, -328, 12, 8, "steel", "x", 16))
    t.add(m.lathe([(0, -17), (15, -17), (15, -14), (9, -14), (9, 14), (15, 14), (15, 17), (0, 17)], 16, "steel", at=(0, 214, -4), axis="x", exact=True), pair(m.box(17, 21, 176, 222, -16, 8, "charcoal")))
    t.add(m.path_tube([(0, 224, -8), (0, 294, -196), (0, 322, -326)], 1.3, "black", sides=6), m.tube((0, 311, -340), (0, 178, -340), 1.3, "black", segments=6))
    t.add(m.box(-6, 6, 160, 182, -347, -333, "yellow", bevel=2), m.tube((0, 150, -340), (0, 162, -340), 2.6, "steel", segments=8), m.path_tube([(0, 152, -340), (0, 144, -338), (0, 137, -331), (0, 128, -331), (0, 121, -338), (0, 121, -347), (0, 128, -354), (0, 135, -353)], 3.0, "steel", sides=8, up=(1, 0, 0)))
    # the wheel lift behind, folded out just above the road
    t.add(_beam((0, 56, -286), (0, 24, -366), 16, 16, "charcoal"), m.box(-92, 92, 16, 28, -378, -364, "charcoal", bevel=2))
    for s in (1, -1):
        t.add(m.box(*sorted((s * 60, s * 90)), 14, 20, -424, -376, "steel", bevel=1), m.box(*sorted((s * 60, s * 90)), 14, 31, -430, -423, "ochre", bevel=1), m.box(*sorted((s * 86, s * 91)), 14, 24, -424, -376, "charcoal"))
        t.add(ram((s * 14, 60, -292), (s * 14, 30, -352), 4, .35))
    # the tail board with warning stripes, lamps below it, chains and two cones on the deck
    stripes = [("charcoal", [[(x, 82), (x + 16, 82), (x + 32, 108), (x + 16, 108)]]) for x in range(-104, 78, 34)]
    t.add(m.prism(m.rect(-110, 78, 110, 112), -311, -303, "reflect", axis="z", paint_lo=dict(regions=stripes)))
    tail_bar(t, 62, -310)
    t.add(pair(m.box(82, 96, 118, 131, -304, -290, "lamp_amber", bevel=3)), pair(m.box(50, 64, 118, 130, -304, -294, "lamp_red", bevel=1.5)))
    for z in (-120, -86):
        for i in range(1):
            t.add(m.box(58, 86, 118.5, 121.5, z - 14, z + 14, "charcoal", bevel=.6), m.lathe([(0, 120), (10.5, 120), (7.6, 137), (6.2, 146), (3, 164), (0, 164)], 16, "orange", at=(72, 0, z), exact=True, colours=["orange", "orange", "sign_white", "orange", "orange"]))
    for i in range(3):
        t.add(_ring(-72, 120.6 + 2.2 * i, -96 + 3 * (i % 2), 19 - 2 * i, 2, "steel", "y", 18, 6))
    t.add(m.box(-96, -52, 118, 146, -52, 30, "red", bevel=2), m.box(-76, -72, 128, 138, 28, 33, "steel"), m.box(-98, -50, 137, 139.4, -54, 32, "charcoal"))
    tanks(t, 20, 110)
    return metres(t)


def _long_cab(t, sw):
    """The cab of a long-haul truck: the pack's cab made a head taller and wider, with a place to sleep, a wind sheet and steps."""
    q = cm("x")
    cab(q, sw, 74, 300, high=250, panes=[(156, None)])
    for f in q.nodes["x"]:
        f.pts = [(x * 1.13, y if y < 118 else 118 + (y - 118) * 1.52, z) for x, y, z in f.pts]
    t.add(q.nodes["x"])
    top = 118 + 132 * 1.52                                      # 319
    t.add(rounded([(74, top - 5), (262, top - 5), (266, top + 6), (214, top + 42), (160, top + 58), (74, top + 62)], 116, 7, sw, steps=3))
    t.add(m.box(-58, 58, top + 6, top + 26, 236, 249, "charcoal", bevel=2))
    for x in (-42, -14, 14, 42):                                # four lamps on the roof
        t.add(m.box(x - 8, x + 8, top + 2, top + 12, 256, 268, "lamp_white"))
    t.add(pair(m.box(100, 124.4, 60, 66, 262, 284, "steel", bevel=1)), pair(m.box(118, 123.6, 74, 82, 266, 290, "black")), pair(m.box(118, 123.6, 90, 98, 266, 290, "black")))
    t.add(pair(m.box(117, 124, 120, 172, 90, 128, sw, bevel=2)))                                 # the locker under the bed
    for s in (1, -1):
        t.add(m.tube((s * 100, 88, 62), (s * 100, 338, 62), 7, "steel", segments=12), m.tube((s * 100, 336, 62), (s * 100, 352, 54), 7, "steel", segments=12), m.box(*sorted((s * 94, s * 106)), 84, 98, 54, 76, "charcoal"), m.box(*sorted((s * 96, s * 104)), 240, 246, 64, 78, "charcoal"), m.box(*sorted((s * 96, s * 104)), 90, 96, 60, 80, "charcoal"))


def horse_trailer():
    """A tractor unit with a curtain-sided trailer. The trailer, with its own wheels, is one loose part that turns on the coupling."""
    t = cm("veh_truck_horse_trailer_a", 45, .8)
    under(t, -330, 190, {"front": 212, "drive": -134, "drive2": -262}, r=50, track=106, segs=14)
    _long_cab(t, "maroon")
    t.add(m.box(-50, 50, 76, 82, -330, 62, "charcoal"), m.lathe([(0, 82), (48, 82), (48, 90), (0, 95)], 20, "steel", at=(0, 0, -196), exact=True), m.prism([(-20, -262), (20, -262), (6, -200), (-6, -200)], 88, 96.4, "charcoal", axis="y"))
    for z in (-134, -262):
        t.add(lip(z, 50, 53, 2.6, 78, 124, "charcoal", 30, 150, 9), pair(m.box(34, 84, 101.6, 105, z - 3, z + 3, "charcoal")), pair(m.box(33, 38, 74, 104, z - 3, z + 3, "charcoal")))
    t.add(pair(m.lathe([(0, 0), (28, 0), (28, 100), (0, 100)], 16, "steel", at=(90, 68, -62), axis="z", exact=True)), pair(m.box(40, 92, 72, 90, -40, -34, "charcoal")), pair(m.box(40, 92, 72, 90, 12, 18, "charcoal")))
    for z in (-37, 15):
        t.add(pair(m.lathe([(0, -2.4), (30.4, -2.4), (30.4, 2.4), (0, 2.4)], 16, "charcoal", at=(90, 68, z), axis="z", exact=True)))
    for i, sw in enumerate(("red", "blue", "black")):           # air and electric lines to the trailer
        x = -12 + 12 * i
        t.add(m.path_tube([(x, 190, 76), (x, 170, 58), (x, 140, 46), (x, 156, 34), (x, 178, 22)], 1.7, sw, sides=4))
    tail_bar(t, 66, -336, half=96)
    t.add(pair(m.box(28, 42, 58, 76, -332, -322, "charcoal")))

    g, z0, z1, y0, y1, half, sw = [], -1452, 26, 112, 402, 126, "cream"
    g += m.box(-half, half, y0, y0 + 14, z0, z1, "charcoal") + pair(m.box(40, 54, 92, y0 + 2, z0 + 4, -300, "charcoal")) + m.box(-58, 58, 97, y0 + 2, -300, z1 - 4, "charcoal")
    g += m.box(-half + 1, half - 1, y0 + 12, y1 - 2, z1 - 8, z1, sw, bevel=2) + m.box(-half, half, y1 - 6, y1, z0, z1, sw, bevel=1.6)
    for x in (-84, -42, 0, 42, 84):
        g += m.box(x - 4, x + 4, y0 + 20, y1 - 14, z1 - 2, z1 + 2.4, sw, tone=-.08)
    for s in (1, -1):                                           # the curtain between its straps: it sags a little in and out
        line, straps, n = [], 10, 4
        step = (z1 - 10 - (z0 + 12)) / straps
        for i in range(straps):
            for k in range(n):
                q = k / n
                line.append((z0 + 12 + step * (i + q), 119.4 + 3.2 * math.sin(math.pi * q) * (1 if (i + (s > 0)) % 2 else .55)))
        line.append((z1 - 10, 119.4))
        ring = [(s * x, z) for z, x in line] + [(s * 114, z1 - 10), (s * 114, z0 + 12)]
        g += m.prism(ring, y0 + 16, y1 - 10, sw, axis="y", smooth=False)
        for i in range(straps + 1):
            z = min(max(z0 + 12 + step * i, z0 + 16), z1 - 14)
            g += m.box(*sorted((s * 118, s * 122.2)), y0 + 4, y1 - 10, z - 2.6, z + 2.6, "charcoal") + m.box(*sorted((s * 120, s * 127.4)), y0 + 4, y0 + 17, z - 3.4, z + 3.4, "steel")
        g += m.box(*sorted((s * 112, s * 126)), y1 - 16, y1 - 4, z0 + 2, z1 - 2, "galv") + m.box(*sorted((s * 124.6, s * 128)), y0 + 3, y0 + 8, z0 + 4, z1 - 4, "reflect")
        # rails low on the side that keep a bicycle out, tool box
        for y in (58, 84):
            g += m.box(*sorted((s * 116, s * 120)), y - 5, y + 5, -980, -400, "galv")
        for z in (-960, -690, -420):
            g += m.box(*sorted((s * 111, s * 117)), 50, y0 + 2, z - 3, z + 3, "charcoal")
        # landing legs
        g += m.box(*sorted((s * 58, s * 72)), 30, y0 + 2, -366, -352, "charcoal") + m.box(*sorted((s * 60, s * 70)), 6, 34, -364, -354, "steel") + m.box(*sorted((s * 52, s * 78)), 0, 6, -374, -344, "charcoal")
        for i, z in enumerate((-1080, -1212, -1344)):
            g += wheel(s * 100, z, 50, 42, "galv", segs=14) + lip(z, 50, 53, 2.4, 80, 122, "charcoal", 34, 146, 7)[(0 if s > 0 else 9999):] if s > 0 else wheel(s * 100, z, 50, 42, "galv", segs=14)
    g += m.box(-60, 60, 70, 76, -362, -356, "charcoal") + m.box(-64, 64, 56, 62, -363, -355, "steel")
    for z in (-1080, -1212, -1344):
        g += m.tube((-100, 50, z), (100, 50, z), 7, "black", segments=8) + pair(m.box(42, 52, 48, 96, z - 12, z + 12, "black")) + pair(m.box(50, 84, 103, y0 + 2, z - 3, z + 3, "charcoal"))
    # the spare wheel in its cage
    spare = m.rotate(wheel(0.01, 0, 48, 26, "galv", segs=14), "z", 90)
    g += m.move(spare, 48, 82, -760) + m.box(-6, 6, 88, 100, -780, -740, "charcoal") + pair(m.box(38, 44, 64, 96, -770, -750, "charcoal")) + m.box(-44, 44, 62, 67, -770, -750, "charcoal")
    # doors behind
    g += m.box(-half + 2, half - 2, y0 + 12, y1 - 5, z0 - 4, z0 + 6, sw) + m.box(-1.4, 1.4, y0 + 14, y1 - 8, z0 - 6, z0 - 2, "charcoal")
    for x in (24, 74):
        g += pair(m.tube((x, y0 + 6, z0 - 7), (x, y1 - 3, z0 - 7), 1.9, "steel", segments=5)) + pair(m.box(x - 3, x + 18, 196, 201, z0 - 11, z0 - 5, "charcoal"))
        for y in (y0 + 9, 190, 300, y1 - 7):
            g += pair(m.box(x - 5, x + 5, y - 4, y + 4, z0 - 9, z0 - 2, "charcoal"))
    for y in (150, 232, 314, 384):
        g += pair(m.box(100, 126, y - 4, y + 4, z0 - 7, z0, "charcoal"))
    bar = cm("y")
    tail_bar(bar, 60, z0 - 6, half=122)
    g += bar.nodes["y"] + pair(m.box(38, 50, 60, 116, z0 + 2, z0 + 10, "charcoal")) + pair(m.box(104, 118, 388, 395, z0 - 8, z0, "lamp_red"))
    for x in (-88, 88):
        g += m.box(x - 26, x + 26, 22, 98, z0 + 38, z0 + 40.4, "rubber") + m.box(x - 30, x + 30, 92, y0 + 2, z0 + 36, z0 + 42, "charcoal")
    t.part("trailer", (0, 97, -196), g)
    return metres(t)


# ---------------------------------------------------------------- the coach
def coach():
    """A long-distance coach with one door at the front left, big dark-framed windows high above the luggage holds, and a luggage trailer
    behind that is a loose part and swings on the ball. In metres."""
    t = m.Thing("veh_bus_coach_a", smooth_angle=45, ao_reach=.6, ao_strength=.30)
    sw, L, half, wr, ar, front, rear, sill, belt, top = "teal", 6.0, 1.25, .50, .605, 3.10, -3.05, .36, 1.74, 2.94
    door = (4.62, 5.58)
    nose = [(L - .14, sill), (L - .02, sill + .12), (L, .95), (L - .03, belt - .10), (L - .08, belt)]
    seams = [_seam(z, .47, z, 1.42, sw="charcoal") for z in (-2.02, -.76, .50, 1.76)]
    holds = [_seam(-2.34 + .06, 1.42, 2.36, 1.42, sw="charcoal")]
    back = [_seam(z, .47, z, 1.42, sw="charcoal") for z in (-5.2, -4.2)] + [_seam(-5.19, 1.42, -4.21, 1.42, sw="charcoal"), ("charcoal", [m.rect(-5.05, .70, -4.35, 1.20)])]
    line = lambda b: [("cream", [m.rect(-L + .10, 1.52, b, 1.60)])]
    stops = [-5.88, -4.72, -3.40, -2.08, -.76, .56, 1.88, 3.20, 4.62, 5.58]
    _bus_box(t, sw, L, half, wr, ar, front, rear, sill, belt, top, [door], stops, line(L - .12) + seams + holds + back, line(door[0] - .06) + seams + holds + back, nose=nose, posts="black")
    for z in (-1.40, -.14, 1.12, 2.06):                         # the handles of the holds
        t.add(m.both_sides(m.box(half - .01, half + .022, .60, .64, z - .09, z + .09, "charcoal")))
    lean = lambda y: L - .085 - .20 * (y - belt) / (top - belt)
    t.add(rounded([(-L + .02, top - .01), (lean(top) + .01, top - .01), (lean(top) - .04, top + .26), (lean(top) - .22, 3.38), (4.9, 3.46), (-L + .34, 3.46), (-L + .02, 3.30)], half - .004, .15, sw, steps=3))
    for s in (1, -1):                                           # front posts, the big screen in two halves, a pane before the door
        t.add(m.prism([(lean(belt), belt - .01), (lean(top), top + .01), (lean(top) - .10, top + .01), (lean(belt) - .10, belt - .01)], *sorted((s * (half - .02), s * (half - .11))), "black", axis="x"))
        t.add(m.prism([(lean(belt) - .03, belt - .01), (lean(top) - .03, top + .01), (lean(top) - .05, top + .01), (lean(belt) - .05, belt - .01)], *sorted((s * .02, s * (half - .10))), "glass", axis="x", mat="glass"))
        pane = m.prism([(5.62, belt), (lean(belt) - .08, belt), (lean(top) - .08, top), (5.62, top)], half - .10, half - .055, "glass", axis="x", mat="glass")
        t.add(pane if s > 0 else m.mirror_x(pane), m.box(half - .125, half - .02, belt - .02, top + .02, -L + .02, stops[0] + .02, sw) if s > 0 else m.mirror_x(m.box(half - .125, half - .02, belt - .02, top + .02, -L + .02, stops[0] + .02, sw)))
    t.add(m.prism([(lean(belt), belt - .01), (lean(top), top + .01), (lean(top) - .06, top + .01), (lean(belt) - .06, belt - .01)], -.03, .03, "black", axis="x"), m.box(-half + .10, half - .10, belt - .03, belt + .04, L - .18, L - .06, "black"))
    for x in (-.95, .10):
        t.add(m.tube((x, belt + .03, lean(belt) - .015), (x + .75, belt + .42, lean(belt + .42) - .015), .015, "black", segments=5))
    # the face: a dark board over the screen, two round lamps each side in a dark plate, a low mouth, the bumper
    t.add(m.box(-.62, .62, top + .06, top + .22, L - .36, L - .23, "black", bevel=.02))
    lamps = m.box(.60, 1.14, .74, 1.00, L - .10, L + .02, "charcoal", bevel=.04)
    for x, r in ((.755, .098), (.985, .098)):
        lamps += m.lathe([(0, 0), (r, 0), (r * .9, .035), (0, .05)], 14, "lamp_white", at=(x, .87, L + .012), axis="z", exact=True)
    lamps += m.box(.62, 1.12, 1.035, 1.095, L - .10, L + .022, "lamp_amber", bevel=.012)
    t.add(m.both_sides(lamps), m.box(-.46, .46, .72, .98, L - .10, L + .015, "black", bevel=.02))
    for y in (.765, .84, .915):
        t.add(m.box(-.42, .42, y, y + .03, L, L + .042, "steel"))
    t.add(m.box(-half - .01, half + .01, .32, .62, L - .16, L + .07, "charcoal", bevel=.05), m.box(-.26, .26, .42, .53, L, L + .094, "sign_white"), m.both_sides(m.box(.74, .96, .42, .52, L, L + .10, "lamp_white", bevel=.02)))
    # behind: a small high window, the engine's louvres, lamps in columns, the ball for the trailer
    t.add(m.box(-half + .11, half - .11, belt - .02, 2.30, -L + .02, -L + .12, sw), m.box(-half + .11, half - .11, 2.29, top + .02, -L + .05, -L + .075, "glass", mat="glass"), m.box(-half + .11, half - .11, 2.27, 2.33, -L + .01, -L + .10, "black"))
    t.add(m.box(-.72, .72, .66, 1.34, -L - .022, -L + .03, "charcoal", bevel=.01))
    for i in range(6):
        t.add(m.box(-.66, .66, .72 + .10 * i, .765 + .10 * i, -L - .046, -L, "black"))
    tail = []
    for a, b, lamp in ((.66, .84, "lamp_white"), (.86, 1.06, "lamp_amber"), (1.08, 1.36, "lamp_red")):
        tail += m.box(.96, 1.14, a, b, -L - .034, -L + .03, lamp, bevel=.014)
    t.add(m.both_sides(tail), m.both_sides(m.box(1.0, 1.10, top + .10, top + .16, -L - .02, -L + .10, "lamp_red", bevel=.012)), m.box(-half - .01, half + .01, .32, .56, -L - .07, -L + .12, "charcoal", bevel=.05), m.box(-.26, .26, 1.44, 1.56, -L - .022, -L + .03, "sign_white"))
    t.add(m.box(-.08, .08, .30, .36, -L - .24, -L + .30, "charcoal"), m.box(-.10, .10, .28, .42, -L - .02, -L + .06, "charcoal"), m.lathe([(0, .35), (.03, .355), (.045, .395), (.03, .435), (0, .44)], 10, "galv", at=(0, 0, -L - .19), exact=True))
    # on the roof the cooling unit and two hatches
    t.add(m.prism([(-1.2, 3.44), (1.6, 3.44), (1.3, 3.60), (-1.0, 3.60)], -.82, .82, "sign_white", axis="x", bevel=.04), m.box(-.40, .40, 3.44, 3.51, 2.7, 3.4, "charcoal", bevel=.02), m.box(-.40, .40, 3.44, 3.51, -4.2, -3.5, "charcoal", bevel=.02))
    # inside
    t.add(m.box(-1.08, .20, belt - .01, 1.90, 5.30, 5.72, "charcoal", bevel=.02), steering(-.66, 2.06, 5.12, .22, .40), low_seat(-.66, belt - .01, 4.62, w=.23, high=.60))
    for i in range(9):
        for x in (-.70, .70):
            t.add(low_seat(x, belt - .01, -5.32 + 1.02 * i, w=.42, high=.62, sw="navy"))
    t.add(m.box(-1.12, -.24, belt - .01, 2.44, 4.12, 4.16, "charcoal"), m.tube((.42, belt - .01, 4.10), (.42, top + .01, 4.10), .024, "yellow", segments=6))
    veh.four_wheels(t, 1.08, front, rear, wr, half=.15, hub="steel", n=14)
    arm = m.path_tube([(half - .10, 3.06, L - .36), (half + .06, 3.10, L - .02), (half + .10, 2.98, L + .10), (half + .10, 2.76, L + .10)], .024, "black", sides=6)
    arm += m.box(half + .01, half + .21, 2.36, 2.80, L + .05, L + .16, "black", bevel=.035) + m.box(half + .03, half + .19, 2.39, 2.77, L + .028, L + .08, "galv")
    t.part("mirror_right", (-half + .10, 3.06, L - .36), m.mirror_x(arm))
    t.part("mirror_left", (half - .10, 3.06, L - .36), arm)

    # the trailer
    ball, a, b, w = -L - .19, -10.95, -7.22, 1.05
    g = rounded([(a, .56), (b - .34, .56), (b, .80), (b, 1.96), (b - .10, 2.16), (b - .34, 2.28), (a + .16, 2.28), (a, 2.16)], w, .06, sw, paint=dict(regions=[("cream", [m.rect(a + .10, 1.52, b - .10, 1.60)])]), steps=2)
    g += m.both_sides(m.box(w - .02, w + .03, .54, .62, a + .06, b - .36, "charcoal"))
    for x in (-.55, 0, .55):
        g += m.box(x - .05, x + .05, 2.27, 2.31, a + .30, b - .50, sw, tone=-.08)
    zs, r = (-9.52, -8.74), .36
    for z in zs:
        g += lip(z, r, r + .05, .03, w - .02, w + .26, "charcoal", 6, 174, 11) + m.tube((-1.15, r, z), (1.15, r, z), .045, "black", segments=6) + m.both_sides(m.box(.60, .70, .33, .60, z - .05, z + .05, "black"))
        for s in (1, -1):
            g += veh.road_wheel(s * 1.17, z, r, half=.10, hub="steel", n=12)
    for s in (1, -1):
        g += m.tube((s * .72, .52, b - .62), (s * .06, .50, ball - .22), .045, "charcoal", segments=6)
    g += m.box(-.78, .78, .46, .58, b - .70, b - .56, "charcoal") + m.box(-.07, .07, .44, .56, ball - .28, ball - .04, "charcoal", bevel=.015) + m.box(-.055, .055, .405, .49, ball - .07, ball + .07, "black", bevel=.02)
    g += m.tube((0, .07, b + .36), (0, .72, b + .36), .03, "steel", segments=8) + m.box(-.20, .20, .47, .54, b + .30, b + .42, "charcoal") + m.lathe([(0, -.03), (.09, -.03), (.09, .03), (0, .03)], 12, "rubber", at=(0, .09, b + .36), axis="x", exact=True)
    g += m.box(-.98, .98, .66, 2.12, a - .03, a + .04, sw) + m.box(-.012, .012, .68, 2.10, a - .056, a - .02, "charcoal")
    for y in (.90, 1.40, 1.90):
        g += m.both_sides(m.box(.90, 1.03, y - .045, y + .045, a - .055, a + .02, "charcoal"))
    g += m.box(.05, .10, 1.18, 1.46, a - .075, a - .02, "steel", bevel=.01) + m.box(-w, w, .42, .60, a - .05, a + .08, "charcoal", bevel=.03) + m.box(-.26, .26, .45, .56, a - .072, a, "sign_white")
    for x, k, lamp in ((.90, .10, "lamp_red"), (.72, .06, "lamp_amber")):
        g += m.both_sides(m.box(x - k, x + k, .45, .56, a - .072, a, lamp, bevel=.012))
    t.part("trailer", (0, .42, ball), g)
    return t.settle()


# ---------------------------------------------------------------- cars and bakkies
def _chair_over(x, y, z, sw):
    """A wooden chair upside down: the seat lies at height y, four legs point up, the back hangs down behind z. In metres."""
    out = m.box(x - .20, x + .20, y, y + .035, z, z + .40, sw, bevel=.008)
    for a in (-.17, .17):
        for b, tall in ((.03, .43), (.37, .42)):
            out += m.prism(m.rect(x + a - .018, z + b - .018, x + a + .018, z + b + .018), y + .03, y + tall, sw, axis="y")
        out += m.box(x + a - .018, x + a + .018, y - .42, y + .01, z - .035, z + .001, sw)
        out += m.box(x + a - .011, x + a + .011, y + .20, y + .225, z + .03, z + .37, sw)
    for q in (.10, .22, .34):
        out += m.box(x - .17, x + .17, y - q - .045, y - q, z - .028, z - .010, sw)
    return out + m.box(x - .17, x + .17, y + .20, y + .225, z + .02, z + .04, sw)


def loaded_bakkie():
    """The pack's own bakkie on moving day: wardrobe and fridge behind the cab, a sofa and a chest of drawers under the mattress, two chairs on
    top, all of it under rope."""
    t = rename(bakkie.single_cab(), "veh_bakkie_loaded_a")
    k = bakkie.SIZE
    pts = [p for f in t.nodes[t.name] for p in f.pts]
    rail = max(p[2] for f in t.nodes[t.name] if f.sw == "black" for p in f.pts if p[1] > 1.70 and p[2] < 0)      # the rail behind the cab
    g, floor = [], .81 * k - .004
    front = rail - .10
    # the wardrobe, its doors to the back, and the fridge
    z0 = front - .50
    g += m.box(-.74, .16, floor + .06, 2.50, z0, front, "wood", bevel=.012) + m.box(-.76, .18, 2.49, 2.54, z0 - .025, front + .01, "wood_dark", bevel=.01) + m.box(-.72, .14, floor, floor + .08, z0 + .02, front - .01, "wood_dark")
    for a, b in ((-.72, -.30), (-.28, .14)):
        g += m.box(a, b, floor + .10, 2.46, z0 - .022, z0 + .01, "wood", bevel=.006, tone=.05) + m.box(a + .06, b - .06, 1.80, 2.38, z0 - .032, z0 - .01, "wood_dark", bevel=.004) + m.box(a + .06, b - .06, 1.0, 1.70, z0 - .032, z0 - .01, "wood_dark", bevel=.004)
    g += m.box(-.335, -.315, 1.66, 1.80, z0 - .050, z0 - .015, "steel") + m.box(-.265, -.245, 1.66, 1.80, z0 - .050, z0 - .015, "steel")
    g += m.box(.21, .75, floor, 2.18, z0 + .02, front, "sign_white", bevel=.03) + m.box(.215, .745, floor + .05, 1.70, z0 - .03, z0 + .03, "sign_white", bevel=.018) + m.box(.215, .745, 1.72, 2.17, z0 - .03, z0 + .03, "sign_white", bevel=.018)
    g += m.box(.25, .275, 1.36, 1.64, z0 - .060, z0 - .02, "steel", bevel=.005) + m.box(.25, .275, 1.78, 1.98, z0 - .060, z0 - .02, "steel", bevel=.005)
    # a suitcase and a basin up there
    g += m.box(.23, .72, 2.175, 2.36, z0 + .06, front - .06, "maroon", bevel=.03) + m.box(.40, .55, 2.30, 2.33, z0 + .03, z0 + .07, "charcoal") + m.box(.30, .33, 2.17, 2.366, z0 + .054, front - .054, "charcoal") + m.box(.62, .65, 2.17, 2.366, z0 + .054, front - .054, "charcoal")
    # the sofa across, its back to the wardrobe, and the chest of drawers at the tail
    b = z0 - .06
    g += m.box(-.76, .76, floor, floor + .30, b - .72, b, "teal", bevel=.03) + m.prism([(b - .22, floor + .26), (b, floor + .26), (b, floor + .72), (b - .12, floor + .72)], -.76, .76, "teal", axis="x", bevel=.03) + m.both_sides(m.box(.58, .77, floor + .25, floor + .56, b - .74, b - .04, "teal", bevel=.04)) + m.both_sides(m.box(.01, .575, floor + .27, floor + .42, b - .73, b - .17, "teal", bevel=.03, tone=.06))
    tail = -2.60 * k + .10
    c = min(b - .80, tail + .42)
    g += m.box(-.62, .62, floor, floor + .71, tail, c, "wood_dark", bevel=.01)
    for i in range(3):
        for x0, x1 in ((-.59, -.015), (.015, .59)):
            g += m.box(x0, x1, floor + .05 + .215 * i, floor + .245 + .215 * i, tail - .018, tail + .01, "wood", bevel=.006) + m.box((x0 + x1) / 2 - .04, (x0 + x1) / 2 + .04, floor + .135 + .215 * i, floor + .16 + .215 * i, tail - .036, tail - .01, "steel")
    # the mattress lies over both and droops past the tail
    y = floor + .70
    top = [(b + .01, y + .22), (b - .7, y + .215), (tail + .10, y + .22), (tail - .10, y + .19), (tail - .24, y + .11)]
    low = [(tail - .21, y - .07), (tail - .08, y - .01), (tail + .08, y)]
    g += m.prism([(b + .01, y)] + top + low, -.70, .70, "sign_white", axis="x", bevel=.035, smooth=False)
    for i in range(7):
        x = -.54 + .18 * i
        g += m.path_tube([(x, h + .001, z) for z, h in top], .012, "sky", sides=4, up=(1, 0, 0))
    for x in (-.36, .33):
        g += _chair_over(x, y + .215, tail + .10, "wood")
    # rope from hook to hook, over the mattress, over the wardrobe and crossed behind
    side_x, hook = .925 * k, 1.09 * k
    for z, h, w in ((b - .25, y + .232, .715), (tail + .28, y + .265, .715)):
        g += m.path_tube([(-side_x, hook, z), (-w, h - .05, z), (-w + .06, h + .004, z), (0, h + .006, z), (w - .06, h + .004, z), (w, h - .05, z), (side_x, hook, z)], .013, "sand", sides=6)
    z = z0 + .20
    g += m.path_tube([(-side_x, hook, z), (-.775, 2.46, z), (-.70, 2.553, z), (.16, 2.553, z), (.24, 2.40, z), (.70, 2.375, z), (.765, 2.10, z), (side_x, hook, z)], .013, "sand", sides=6)
    for z in (b - .25, tail + .28, z0 + .20):
        g += m.both_sides(m.box(side_x - .05, side_x + .02, hook - .035, hook + .035, z - .035, z + .035, "galv", bevel=.008))
    t.add(g)
    return t.settle()


def stripped_car():
    """An old family car up on bricks: no wheels, the bonnet open on its stay, a window gone, a door from another car. In metres."""
    t = m.Thing("veh_car_stripped_a", smooth_angle=45, ao_reach=.4, ao_strength=.32)
    sw, half, wy, ar, front, rear, sill, belt, top = "cream", .80, .47, .36, 1.27, -1.20, .385, 1.02, 1.42
    nose = [(1.96, sill), (2.02, sill + .06), (2.03, .80), (1.99, .87), (1.60, .93), (1.02, .99), (.92, belt)]
    tail = [(-1.42, belt), (-1.50, 1.0), (-1.98, .97), (-2.03, .92), (-2.05, .60), (-2.02, sill + .03), (-1.96, sill)]
    arches = arch(rear, wy, ar, sill + .0, 9), arch(front, wy, ar, sill + .0, 9)
    skin = tail[-1:] + arches[0] + arches[1] + nose + tail[:-1]
    lines = [_seam(.86, sill + .06, .86, .93), _seam(-.08, sill + .06, -.08, .95), _seam(-.07, sill + .06, .85, sill + .06), _seam(-.86, .82, -.86, .95), _seam(-.74, sill + .06, -.09, sill + .06)]
    rust = [("brick", [[(-1.90, .43), (-1.62, .43), (-1.66, .52), (-1.76, .50), (-1.80, .60), (-1.92, .56)]]), ("brick", [[(1.70, .43), (1.92, .43), (1.94, .58), (1.84, .55), (1.80, .49), (1.72, .50)]]), ("brick", [[(-.60, .47), (-.30, .47), (-.34, .54), (-.46, .52), (-.58, .55)]])]
    odd = [("galv_dark", [[(-.065, sill + .075), (.845, sill + .075), (.845, .935), (-.065, .955)]])]                # the door from another car
    left = m.prism(skin, .60, half, sw, axis="x", bevel=.03, paint_hi=dict(regions=lines + rust + odd))
    right = m.prism(skin, -half, -.60, sw, axis="x", bevel=.03, paint_lo=dict(regions=lines + rust))
    # the middle, with a real hole for the engine
    core = m.prism(tail[-1:] + arches[0] + [(.89, sill), (.95, sill + .06), (.95, .975), (.92, belt)] + tail[:-1], -.61, .61, sw, axis="x")
    m.recolour(core, "charcoal", lambda f, n, c: n[2] > .9 and c[2] > .9)
    t.add(m.box(-.44, .44, sill, .475, .93, 1.93, "charcoal"), m.both_sides(m.box(.40, .44, .44, .90, .93, 1.93, "charcoal")), m.both_sides(m.box(.42, .62, .855, .895, .93, 1.93, "charcoal")))
    for body in (left, right, core):
        for z in (rear, front):
            dark_arch(body, z, wy, ar)
        m.recolour(body, "interior", lambda f, n, c: n[1] > .95 and abs(c[1] - belt) < .012 and c[2] < .95)
    m.recolour(left, "charcoal", lambda f, n, c: n[0] < -.9)
    m.recolour(right, "charcoal", lambda f, n, c: n[0] > .9)
    t.add(left, right, core)
    # the front panel with one lamp left, and the grille gone
    t.add(m.box(-.62, .62, sill + .02, .66, 1.86, 2.0, sw, bevel=.01), m.box(-.62, .62, .82, .90, 1.86, 1.985, sw, bevel=.01), m.box(-.03, .03, .65, .83, 1.90, 1.96, "charcoal"))
    for s in (1, -1):
        t.add(m.box(*sorted((s * .34, s * .64)), .64, .85, 1.90, 2.005, "charcoal", bevel=.008), m.lathe([(0, 0), (.085, 0), (.085, .03), (.062, .03), (.062, .012), (0, .012)], 14, "steel", at=(s * .49, .745, 2.0), axis="z", exact=True))
    t.add(m.lathe([(0, 0), (.066, 0), (.056, .035), (0, .05)], 14, "lamp_white", at=(.49, .745, 2.008), axis="z", exact=True), m.tube((-.49, .745, 2.0), (-.46, .60, 2.05), .008, "red", segments=5))
    t.add(m.both_sides(m.box(.66, .82, .70, .80, 1.90, 2.045, "lamp_amber", bevel=.01)))
    # the engine, with what is left on it
    t.add(m.box(-.27, .22, .465, .78, 1.14, 1.62, "galv_dark", bevel=.02), m.box(-.20, .15, .77, .86, 1.17, 1.59, "charcoal", bevel=.025), m.lathe([(0, 0), (.15, 0), (.15, .06), (.13, .08), (0, .08)], 16, "steel", at=(-.02, .85, 1.36), exact=True))
    for i in range(4):
        t.add(m.tube((.14, .82, 1.22 + .10 * i), (.23, .70, 1.23 + .09 * i), .012, "black", segments=5))
    t.add(m.box(.24, .39, .465, .72, 1.12, 1.38, "black", bevel=.01), m.tube((.32, .715, 1.18), (.32, .75, 1.18), .014, "steel", segments=6), m.tube((.32, .715, 1.32), (.32, .75, 1.32), .014, "steel", segments=6), m.path_tube([(.32, .74, 1.32), (.30, .82, 1.44), (.20, .70, 1.52)], .010, "red", sides=5))
    t.add(m.lathe([(0, 0), (.10, 0), (.10, .03), (0, .03)], 12, "steel", at=(-.02, .62, 1.615), axis="z", exact=True), m.box(-.34, .30, .465, .80, 1.74, 1.79, "charcoal", bevel=.006), m.box(-.31, .27, .55, .77, 1.725, 1.745, "galv_dark"))
    # the bonnet on its stay, dark ribs below
    a = math.radians(52)
    hinge, long = (.955, 1.0), 1.02
    at = lambda s, q: (hinge[0] + s * math.cos(a) - q * math.sin(a), hinge[1] + s * math.sin(a) + q * math.cos(a))
    t.add(m.prism([at(0, -.012), at(long - .03, -.012), at(long, -.05), at(long + .012, -.04), at(long - .02, .014), at(0, .014)], -.60, .60, sw, axis="x"))
    for x in (-.40, 0, .40):
        t.add(m.prism([at(.05, -.035), at(long - .08, -.035), at(long - .08, -.010), at(.05, -.010)], x - .035, x + .035, "charcoal", axis="x"))
    t.add(m.prism([at(long - .12, -.035), at(long - .06, -.035), at(long - .06, -.010), at(long - .12, -.010)], -.56, .56, "charcoal", axis="x"), m.both_sides(m.box(.46, .54, .97, 1.03, .92, .985, "charcoal")))
    z, y = at(.62, -.02)
    t.add(m.tube((.56, .84, 1.72), (.50, y, z), .010, "steel", segments=6), m.box(.52, .60, .82, .86, 1.70, 1.76, "charcoal"))
    # the house: roof, posts, glass only where it still is
    t.add(rounded([(-1.10, top - .04), (.40, top - .04), (.34, top + .02), (.10, top + .055), (-.30, top + .065), (-.85, top + .05), (-1.12, top + .01)], .70, .016, sw, steps=2))
    side_ = m.prism([(1.0, belt - .01), (.89, belt - .01), (.27, top), (.38, top)], .60, .70, sw, axis="x") + m.prism([(-1.46, belt - .01), (-1.10, belt - .01), (-.93, top), (-1.10, top)], .60, .70, sw, axis="x")
    side_ += m.box(.615, .715, belt - .01, top - .02, -.13, -.04, sw) + m.box(.60, .722, belt - .02, belt + .025, -1.10, .90, "black")
    t.add(m.both_sides(side_))
    pane = m.prism([(-.045, belt + .02), (.86, belt + .02), (.29, top), (-.045, top)], .648, .664, "glass", axis="x", mat="glass")
    t.add(m.mirror_x(pane), m.prism([(-.045, belt + .02), (.86, belt + .02), (.80, belt + .07), (.62, belt + .05), (.40, belt + .13), (.22, belt + .06), (-.045, belt + .10)], .648, .664, "glass", axis="x", mat="glass"))     # one is broken
    t.add(m.prism([(.965, belt), (.355, top + .005), (.325, top - .015), (.935, belt - .02)], -.605, .605, "glass", axis="x", mat="glass"))
    t.add(m.box(-.62, .62, belt - .01, belt + .08, .66, .86, "charcoal"), steering(-.36, 1.17, .52, .17, .25), low_seat(-.36, belt - .01, -.02, high=.24), low_seat(0, belt - .01, -.80, w=.52, high=.22, head=False))
    # behind: one lamp gone, the bumper hangs at one end
    t.add(m.box(.48, .74, .72, .88, -2.075, -1.98, "lamp_red", bevel=.01), m.box(-.74, -.48, .72, .88, -2.058, -1.98, "charcoal", bevel=.008), m.box(-.22, .22, .70, .82, -2.062, -1.98, "charcoal"), m.box(-.10, .10, .86, .90, -2.07, -1.98, "steel"))
    bar = m.box(-.80, .80, -.055, .055, -.05, .05, "charcoal", bevel=.025)
    t.add(m.move(m.rotate(bar, "z", 8), 0, .50, -2.06))
    # brake drums on the bare hubs, and four stacks of bricks under the sill
    t.add(m.box(-.44, .44, wy - .03, wy + ar - .03, rear - .33, rear + .33, "black"))
    t.add(m.tube((-.60, wy, front), (.60, wy, front), .035, "black", segments=6), m.tube((-.60, wy, rear), (.60, wy, rear), .045, "black", segments=6))
    for s in (1, -1):
        for z in (front, rear):
            drum = m.lathe([(0, -.05), (.125, -.05), (.125, .035), (.10, .05), (.05, .05), (.05, .09), (0, .09)], 13, "brick_dark", axis="x", exact=True)
            t.add(m.move(drum if s > 0 else m.rotate(drum, "y", 180), s * .645, wy, z))
        for j, z in enumerate((.72, -.66)):
            for i in range(5):
                y0, y1, turn = i * .0775 - (.001 if i else 0), (i + 1) * .0775 + .001, (i + j) % 2
                tone = (0, .06, -.05, .03, -.03)[(i + j + (s > 0)) % 5]
                slip = (.008, -.010, .004, -.006, .010)[(i * 2 + j) % 5]
                for q in (-.055, .055):
                    x = s * .66 + slip
                    b = m.box(x - .108, x + .108, y0, y1, z + q - .051, z + q + .051, "brick", bevel=.006, tone=tone) if turn else m.box(x + q - .051, x + q + .051, y0, y1, z - .108, z + .108, "brick", bevel=.006, tone=tone)
                    t.add(b)
    return t.settle()


# ---------------------------------------------------------------- the clinic
def _cross(cx, cy, r, w):
    """A plain upright cross, as one outline."""
    a, b = r, w
    return [(cx - b, cy - a), (cx + b, cy - a), (cx + b, cy - b), (cx + a, cy - b), (cx + a, cy + b), (cx + b, cy + b), (cx + b, cy + a), (cx - b, cy + a), (cx - b, cy + b), (cx - a, cy + b), (cx - a, cy - b), (cx - b, cy - b)]


def clinic():
    """A clinic on wheels, open for the day: the side door stands open, steps down, an awning out, a couch and a cabinet inside. The cross is
    green, never red, and there is no authority's badge on it."""
    t = cm("veh_van_clinic_a", 45, .7)
    under(t, -334, 190, {"front": 212, "rear": -190}, w=28)
    cab(t, "sign_white", 142, 300)
    z0, z1, y0, y1, half, sw, green = -336, 134, 84, 296, 112, "sign_white", "tank_green"
    t.add(m.box(-half, half, y0 - 8, y0 + 4, z0, z1, "charcoal", bevel=1.5), m.box(-half + 5, half - 5, y0 + 2, y0 + 7, z0 + 5, z1 - 5, "sand"))
    d0, d1, dy = -44, 40, 272                                   # the doorway on the left
    band = lambda a, b: (green, [m.rect(a, 112, b, 126)])
    pane = lambda a, b: [("charcoal", [m.rect(a, 186, b, 244)]), ("navy", [m.rect(a + 4, 190, b - 4, 240)])]
    t.add(m.prism(m.rect(z0, y0 + 2, z1, y1 - 3), -half, -half + 6, sw, axis="x", paint_lo=dict(regions=[band(z0 + 3, z1 - 3), (green, [_cross(-100, 206, 38, 13)])] + pane(20, 96) + pane(-296, -220))))
    t.add(m.prism(m.rect(z0, y0 + 2, d0, y1 - 3), half - 6, half, sw, axis="x", paint_hi=dict(regions=[band(z0 + 3, d0 - 4), (green, [_cross(-112, 184, 30, 10.2)])] + pane(-296, -196))))
    t.add(m.prism(m.rect(d1, y0 + 2, z1, y1 - 3), half - 6, half, sw, axis="x", paint_hi=dict(regions=[band(d1 + 4, z1 - 3)])), m.box(half - 6, half, dy, y1 - 3, d0 - .5, d1 + .5, sw))
    t.add(m.box(-half + 5, half - 5, y0 + 2, y1 - 3, z1 - 6, z1, sw), m.prism(m.rect(-half + 5, y0 + 2, half - 5, y1 - 3), z0, z0 + 6, sw, axis="z", paint_lo=dict(regions=[(green, [m.rect(-half + 8, 112, half - 8, 126)]), (green, [_cross(-46, 214, 30, 10)])])))
    t.add(m.prism([(-half, y1 - 6), (half, y1 - 6), (half, y1), (half - 7, y1 + 5), (-half + 7, y1 + 5), (-half, y1)], z0, z1, sw, bevel=2))
    # frame of the doorway, corner strips
    t.add(m.box(half - 7, half + 1.6, y0, dy + 4, d0 - 4, d0, "galv"), m.box(half - 7, half + 1.6, y0, dy + 4, d1, d1 + 4, "galv"), m.box(half - 7, half + 1.6, dy, dy + 4, d0, d1, "galv"), m.box(half - 8, half + 2, y0 + 1, y0 + 8.6, d0, d1, "reflect"))
    for x in (half - 2, -half + 2):
        for z in (z0 + 2, z1 - 2):
            t.add(m.box(x - 3.4, x + 3.4, y0 + 1, y1 - 2, z - 3.4, z + 3.4, "galv", bevel=1))
    # a door behind that stays shut
    t.add(m.box(14, 88, y0 + 12, 268, z0 - 2, z0 + 2, "sign_white", bevel=.8), m.box(26, 76, 190, 246, z0 - 3.8, z0, "charcoal"), m.box(30, 72, 194, 242, z0 - 5.4, z0, "navy"), m.box(18, 22, 160, 176, z0 - 6, z0, "charcoal"))
    for y in (110, 180, 250):
        t.add(m.box(84, 92, y - 5, y + 5, z0 - 4, z0 + 1, "charcoal"))
    # inside: a couch with a sheet and a pillow, a cabinet with a basin, a curtain, a height chart, a lamp
    f = y0 + 6.6
    t.add(m.box(-104, -40, f + 52, f + 62, -200, -20, "sky", bevel=3), m.box(-104, -40, f + 58, f + 68, -196, -158, "sign_white", bevel=4), m.box(-103, -41, f + 46, f + 53, -196, -24, "galv"))
    for x in (-98, -46):
        for z in (-190, -30):
            t.add(m.box(x - 2.4, x + 2.4, f - .5, f + 48, z - 2.4, z + 2.4, "galv"))
    t.add(m.box(-105, -58, f - .5, f + 84, 12, 126, "sand", bevel=1), m.box(-106, -56, f + 83, f + 88, 10, 127, "sign_white", bevel=1), m.path_tube([(-96, f + 86, 66), (-96, f + 112, 66), (-84, f + 114, 66), (-80, f + 106, 66)], 1.8, "steel", sides=6))
    for z in (14, 52, 90):
        t.add(m.box(-60, -55.6, f + 8, f + 78, z, z + 34, "cream", bevel=.8), m.box(-57, -53, f + 60, f + 64, z + 12, z + 22, "steel"))
    t.add(m.box(-107, -84, f + 108, f + 158, 20, 58, "sign_white", bevel=1), m.prism(_cross(39, f + 133, 11, 3.8), -84.4, -82.4, green, axis="x"))
    t.add(m.tube((-107, 260.4, -208.5), (107, 260.4, -208.5), 1.8, "steel", segments=6), m.prism([(x * 1.0, -210 + 3.4 * (1 if i % 2 else -1)) for i, x in enumerate(range(-100, 21, 12))] + [(x * 1.0, -207 + 3.4 * (1 if i % 2 else -1)) for i, x in reversed(list(enumerate(range(-100, 21, 12))))], f + 14, 261.5, "teal", axis="y"))
    t.add(m.box(-30, 30, y1 - 12, y1 - 5, -60, 40, "lamp_white", bevel=1.5), m.lathe([(0, 0), (17, 0), (17, 5), (0, 5)], 16, "charcoal", at=(-16, f + 40, 60), exact=True), m.tube((-16, f, 60), (-16, f + 41, 60), 2.4, "steel", segments=8), m.lathe([(0, 0), (18, 0), (16, 3), (0, 4)], 14, "steel", at=(-16, f - .5, 60), exact=True))
    # the door, swung right round against the side, a loose part on its hinge
    leaf = m.prism(m.rect(d1 + 6, y0 + 9, d1 + 90, dy - 2), half + 3, half + 7, sw, axis="x", bevel=.8, paint_hi=dict(regions=[("charcoal", [m.rect(d1 + 24, 190, d1 + 72, 246)]), ("navy", [m.rect(d1 + 28, 194, d1 + 68, 242)]), (green, [m.rect(d1 + 9, 112, d1 + 87, 126)])]))
    leaf += m.box(half + 5, half + 14, 150, 166, d1 + 77, d1 + 82, "charcoal")
    for y in (112, 180, 252):
        leaf += m.box(half - 1, half + 5, y - 5, y + 5, d1 + 2, d1 + 14, "charcoal")
    t.part("door_side", (half + 2, y0 + 9, d1 + 5), leaf)
    # three steps of grating with a hand rail
    for i, (y, x) in enumerate(((64, 122), (42, 138), (20, 154))):
        t.add(m.box(x - 10, x + 10, y - 3.4, y, d0 + 6, d1 - 6, "galv", bevel=.6), m.box(x + 6, x + 10.6, y - 4, y + .8, d0 + 6, d1 - 6, "reflect"))
    for z in (d0 + 6, d1 - 6):
        t.add(_beam((half - 6, 74, z), (168, 4, z), 3, 9, "charcoal"), m.box(158, 176, 0, 3, z - 5, z + 5, "rubber"))
        t.add(m.path_tube([(116, 66, z), (116, 160, z), (122, 166, z), (162, 108, z), (165, 102, z), (165, 6, z)], 1.7, "yellow", sides=6, up=(0, 0, 1)))
    # the awning in green and white stripes, on two arms
    a0, a1, n = -250, 126, 8
    w = (a1 - a0) / n
    for i in range(n):
        q0, q1 = a0 + w * i, a0 + w * (i + 1)
        t.add(m.prism([(half - 1, 291), (half + 4, 294), (half + 84, 266), (half + 85, 250), (half + 82, 250), (half + 81.4, 262.6), (half - 1, 288)], q0, q1, (green, "sign_white")[i % 2], axis="z"))
    t.add(m.box(half - 2, half + 9, 286, 297, a0 - 4, a1 + 4, "galv", bevel=2), m.tube((half + 79.6, 255, a0 + 2), (half + 79.6, 255, a1 - 2), 2.6, "steel", segments=8))
    for z in (a0 + 8, a1 - 8):
        t.add(m.tube((half - 1, 214, z), (half + 79.6, 255, z), 1.8, "steel", segments=6), m.box(half - 2, half + 4, 206, 222, z - 4, z + 4, "charcoal", bevel=1))
    # the cooling unit on the roof and the vent
    t.add(m.box(-48, 48, y1 + 3, y1 + 25, -40, 56, "galv", bevel=4), m.box(-40, 40, y1 + 7, y1 + 20, 54, 58, "charcoal"), m.lathe([(0, 0), (13, 0), (13, 8), (17, 10), (15, 16), (0, 18)], 14, "galv", at=(0, y1 + 3, -210), exact=True))
    # above the cab: the cross again
    t.add(m.prism(_cross(0, 273, 16, 5.6), z1 - 1, z1 + 2.2, green, axis="z"))
    tail_bar(t, 66, z0 + 2)
    tanks(t, -110, -40)
    return metres(t)


# ---------------------------------------------------------------- carts
def spoked(x, z, r, spokes=12, w=3.4):
    """A thin wheel with wire spokes, in centimetres."""
    at = (x, r, z)
    out = m.lathe([(r * .86, -w * .5), (r * .95, -w * .5), (r, 0), (r * .95, w * .5), (r * .86, w * .5)], 22, "rubber", axis="x", at=at, exact=True)
    out += m.lathe([(r * .79, -w * .42), (r * .88, -w * .42), (r * .88, w * .42), (r * .79, w * .42)], 22, "galv", axis="x", at=at, exact=True)
    out += m.lathe([(0, -3.6), (1.8, -3.6), (2.4, -2.6), (2.4, 2.6), (1.8, 3.6), (0, 3.6)], 10, "steel", axis="x", at=at, exact=True)
    for i in range(spokes):
        a, s = math.tau * i / spokes, 1 if i % 2 else -1
        out += m.tube((x + s * 2.2, r + 1.6 * math.sin(a + .4), z + 1.6 * math.cos(a + .4)), (x + s * .5, r + r * .81 * math.sin(a), z + r * .81 * math.cos(a)), .34, "steel", segments=4, smooth=False)
    return out


def _cone(x, y, z, face):
    """An ice cream cone standing off a panel: face says how to turn a flat (across, up) into the panel."""
    out = face([(-5.4, 4), (5.4, 4), (0, -15)], "ochre", 1.2)
    for cx, cy, r, sw in ((-3.4, 7.6, 4.9, "pink"), (3.4, 7.6, 4.9, "sign_white"), (0, 13.2, 4.9, "peach")):
        out += face(m.ngon(cx, cy, r, 14), sw, 1.8 + .5 * (cy > 10))
    return m.move(out, x, y, z)


def icecream():
    """A tricycle with a cool box between the front wheels, a striped parasol and a bell. No company's name or colours on it."""
    t = cm("veh_cart_icecream_a", 45, .35)
    r = 30
    for s, hand in ((1, "left"), (-1, "right")):
        t.part("wheel_front_%s" % hand, (s * 42, r, 46), spoked(s * 42, 46, r))
        t.add(m.path_tube([(s * 38, r - 1, 46), (s * 37, r + 6, 46), (s * 31, 41, 46)], 1.6, "teal", sides=6))
    t.part("wheel_rear", (0, r, -66), spoked(0, -66, r, 14))
    t.add(m.tube((-44.5, r, 46), (44.5, r, 46), 1.5, "steel", segments=8), m.tube((-6.5, r, -66), (6.5, r, -66), 1.2, "steel", segments=8))
    # the box: white, a pink band, a rounded edge, two hatches
    box = lambda a, b, c, d, e, f, sw, q: m.box(a, b, c, d, e, f, sw, bevel=q)
    t.add(box(-33, 33, 40, 86, 6, 86, "sign_white", 3), box(-34.6, 34.6, 84, 89, 4.4, 87.6, "pink", 1.6), box(-33.9, 33.9, 44, 51, 5.1, 86.9, "pink", 1))
    for z in (27, 66):
        t.add(m.lathe([(0, 0), (12.5, 0), (13.4, 1), (13.4, 2.6), (12, 4), (0, 4.6)], 18, "galv", at=(0, 88.6, z), exact=True), m.path_tube([(-4, 92.4, z), (-4, 96, z), (4, 96, z), (4, 92.4, z)], .8, "charcoal", sides=6))
    t.add(m.box(-24, 24, 34, 41, 14, 78, "teal", bevel=1))
    left = lambda p, sw, q: m.prism([(-a, b) for a, b in p], 0, q, sw, axis="x")
    right = lambda p, sw, q: m.prism(p, -q, 0, sw, axis="x")
    ahead = lambda p, sw, q: m.prism(p, 0, q, sw, axis="z")
    t.add(_cone(32.6, 66, 46, left), _cone(-32.6, 66, 46, right), _cone(0, 66, 85.6, ahead))
    # frame, saddle, handle bar on the box, pedals and chain
    f = "teal"
    t.add(m.tube((0, 38, 16), (0, 32, -22), 2, f, segments=8), m.tube((0, 32, -22), (0, 78, -38), 1.8, f, segments=8), m.path_tube([(0, 74, 6), (0, 62, -10), (0, 60, -31)], 1.7, f, sides=8), m.tube((0, 76, -38), (0, 84, -41), 1.3, "steel", segments=8))
    for s in (1, -1):
        t.add(m.tube((s * 1.6, 32, -22), (s * 5, r, -66), 1.1, f, segments=6), m.tube((s * 1.4, 66, -34), (s * 5, r, -66), 1, f, segments=6), m.box(*sorted((s * 3.8, s * 6)), r - 2.4, r + 2.4, -69, -63, f))
    t.add(m.prism([(-9, -55), (9, -55), (8, -46), (3, -36), (2, -27), (-2, -27), (-3, -36), (-8, -46)], 84, 89, "black", axis="y", bevel=1.4))
    t.add(m.path_tube([(-24, 86, 7), (-24, 97, 2), (-26, 100, -6), (-26, 100, -16)], 1.3, "steel", sides=8), m.path_tube([(24, 86, 7), (24, 97, 2), (26, 100, -6), (26, 100, -16)], 1.3, "steel", sides=8), m.tube((-25, 98.4, 0), (25, 98.4, 0), 1.2, "steel", segments=8))
    t.add(pair(m.tube((26, 100, -8), (26, 100, -20), 1.9, "black", segments=8)))
    # the bell on the bar: a brass dome with a lever
    t.add(m.lathe([(0, 0), (4.6, 0), (4.8, .8), (4.2, 2.8), (2.6, 4.2), (0, 4.8)], 14, "ochre", at=(12, 100, 0), exact=True), m.tube((12, 98, 0), (12, 100.6, 0), 1, "steel", segments=6), m.tube((12, 104.4, 0), (12, 105.8, 0), .8, "steel", segments=6), m.tube((14, 100, -3), (18, 100.4, -8), .6, "steel", segments=5))
    t.add(m.tube((-9, 32, -22), (9, 32, -22), 1.5, "steel", segments=8), m.lathe([(0, -.7), (8.6, -.7), (8.6, .7), (0, .7)], 16, "charcoal", at=(-4.4, 32, -22), axis="x", exact=True), m.lathe([(0, -.7), (4, -.7), (4, .7), (0, .7)], 12, "charcoal", at=(-4.4, r, -66), axis="x", exact=True))
    for s, dy, dz in ((1, 11, 11), (-1, -11, -11)):
        t.add(m.tube((s * 9, 32, -22), (s * 9, 32 + dy, -22 + dz), 1, "steel", segments=6), m.tube((s * 8.4, 32 + dy, -22 + dz), (s * 18, 32 + dy, -22 + dz), .8, "steel", segments=6), m.box(*sorted((s * 10.5, s * 18.5)), 31 + dy, 33 + dy, -26 + dz, -18 + dz, "black", bevel=.5))
    for y0, y1 in ((40.6, 31.8), (23.4, 28.2)):
        t.add(m.tube((-4.4, y0 - .8 if y0 > 32 else y0 + .4, -23), (-4.4, y1 + 2.0 if y0 > 32 else y1 - 2, -66), .5, "charcoal", segments=4))
    t.add(m.path_tube([(0, r + 32.6 * math.sin(math.radians(a)), -66 + 32.6 * math.cos(math.radians(a))) for a in range(20, 171, 15)], 1.7, f, sides=6, up=(1, 0, 0)), pair(m.tube((1.2, r + 31, -76), (5, r, -66), .5, "steel", segments=4)))
    # the parasol: eight panels, slack between the ribs, a scalloped flap, on a pole through the box
    hub, n = (0, 46), 8
    t.add(m.tube((0, 86, hub[1]), (0, 178, hub[1]), 1.5, "sign_white", segments=10), m.lathe([(0, 0), (4, 0), (3.4, 5), (0, 5)], 12, "pink", at=(0, 88, hub[1]), exact=True), m.lathe([(0, 0), (2.2, 0), (1.6, 3), (0, 5)], 10, "pink", at=(0, 176, hub[1]), exact=True))
    rows = ((1.0, 177.4, 0), (18, 174, .6), (36, 167.4, 1.4), (50, 159.6, 2.0), (50.4, 152.6, 3.4))
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        grid = []
        for rr, y, slack in rows:
            p, q = [(rr * math.sin(a), y, hub[1] + rr * math.cos(a)) for a in (a0, a1)]
            grid.append([p, ((p[0] + q[0]) / 2, y - slack, (p[2] + q[2]) / 2), q])
        t.add(_panel(grid, .7, ("pink", "sign_white")[i % 2]))
        t.add(m.tube((1.2 * math.sin(a0), 152, hub[1] + 1.2 * math.cos(a0)), (30 * math.sin(a0), 168.6, hub[1] + 30 * math.cos(a0)), .4, "steel", segments=4))
    t.add(m.lathe([(0, 0), (2.8, 0), (2.8, 4), (0, 4)], 10, "steel", at=(0, 150, hub[1]), exact=True))
    return metres(t)


def _panel(grid, thick, sw):
    """A closed skin over a small grid of points, `thick` below them."""
    part, fs = m.new_part(), []
    low = [[(x, y - thick, z) for x, y, z in row] for row in grid]
    h, w = len(grid), len(grid[0])
    for g, up in ((grid, True), (low, False)):
        for i in range(h - 1):
            for j in range(w - 1):
                q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]
                for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                    fs.append(m.Face(list(tri) if up else list(tri)[::-1], sw, 0.0, "main", False, part))
    rim = [(0, j) for j in range(w)] + [(i, w - 1) for i in range(1, h)] + [(h - 1, j) for j in range(w - 2, -1, -1)] + [(i, 0) for i in range(h - 2, 0, -1)]
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        fs.append(m.Face([grid[a][b], grid[c][d], low[c][d], low[a][b]], sw, 0.0, "main", False, part))
    return m.outward(fs)


def hand_cart():
    """The flat cart of the market porter and the recycler: planks on a welded frame, one axle with two car tyres, two shafts to pull. It stands
    on its front leg."""
    t = cm("veh_cart_hand_a", 45, .35)
    r, z, deck = 28, -14, 61
    for s, hand in ((1, "left"), (-1, "right")):
        t.part("wheel_%s" % hand, (s * 44, r, z), wheel(s * 44, z, r, 15, "steel", segs=20))
        t.add(m.box(*sorted((s * 28, s * 33)), r - 4, deck - 5, z - 4, z + 4, "charcoal"), _beam((s * 30.5, r + 2, z), (s * 30.5, deck - 7, z + 26), 3, 3, "charcoal"), _beam((s * 30.5, r + 2, z), (s * 30.5, deck - 7, z - 26), 3, 3, "charcoal"))
        # the long shafts, bent up to the hand, with a cross bar
        t.add(m.path_tube([(s * 31, deck - 5, -86), (s * 31, deck - 5, 62), (s * 28, deck + 4, 84), (s * 24, deck + 24, 108), (s * 24, deck + 27, 118)], 2, "charcoal", sides=8))
        t.add(m.tube((s * 24, deck + 24.6, 110), (s * 24, deck + 28.6, 123), 2.7, "rubber", segments=8))
        t.add(m.tube((s * 30, deck - 6, 52), (s * 30, 2, 58), 1.8, "charcoal", segments=8), m.lathe([(0, 0), (3.6, 0), (3.2, 2.6), (0, 2.6)], 10, "rubber", at=(s * 30, 0, 58), exact=True))
    t.add(m.tube((-44, r, z), (44, r, z), 2.4, "steel", segments=8), m.tube((-24, deck + 22, 106), (24, deck + 22, 106), 1.7, "charcoal", segments=8), m.tube((-30, 20, 56.4), (30, 20, 56.4), 1.4, "charcoal", segments=6))
    for q in (-82, -48, 20, 54):
        t.add(m.box(-34, 34, deck - 7, deck - 3, q - 2, q + 2, "charcoal"))
    for i, (sw, tone, a, b) in enumerate((("wood", 0, -90, 62), ("wood", -.10, -88, 61), ("wood_dark", .10, -91, 62.6), ("wood", .05, -89, 61.4), ("wood", -.05, -90.5, 63))):
        x = -37.6 + 15.1 * i
        t.add(m.box(x, x + 14.4, deck - 3.6, deck, a, b, sw, bevel=.6, tone=tone))
        for q in (-82, 54):
            t.add(m.lathe([(0, 0), (1.1, 0), (.8, .7), (0, .7)], 8, "steel", at=(x + 7.2, deck - .1, q), exact=True))
    # a low rail behind the shafts keeps the load off the puller, a reflector and a coil of rope
    t.add(pair(m.tube((30, deck - 6, 56), (30, deck + 26, 56), 1.6, "charcoal", segments=8)), m.path_tube([(-30, deck + 25, 56), (-30, deck + 30, 56), (30, deck + 30, 56), (30, deck + 25, 56)], 1.6, "charcoal", sides=8), m.tube((-30, deck + 13, 56), (30, deck + 13, 56), 1.3, "charcoal", segments=6))
    t.add(pair(m.box(21, 31, deck - 11, deck - 4, -89, -85.4, "lamp_red", bevel=.6)))
    for i, q in enumerate((11, 9.6, 10.6)):
        t.add(_ring(17 + .6 * i, deck + 1.2 + 2 * i, 34 - .5 * i, q, 1.2, "sand", "y", 18, 6))
    t.add(m.path_tube([(17 + 10.8, deck + 4.6, 34), (28.6, deck + 8, 44), (29, deck + 14, 53), (30, deck + 15, 58.2), (32, deck + 9, 56)], 1.1, "sand", sides=6))
    return metres(t)


THINGS = {"veh_taxi_minibus_open_a": open_taxi, "veh_truck_tanker_water_a": water_tanker, "veh_truck_tow_a": tow_truck, "veh_truck_horse_trailer_a": horse_trailer,
          "veh_bus_coach_a": coach, "veh_bakkie_loaded_a": loaded_bakkie, "veh_car_stripped_a": stripped_car, "veh_van_clinic_a": clinic, "veh_cart_icecream_a": icecream,
          "veh_cart_hand_a": hand_cart}
