"""Vehicles. Left-hand traffic: the driver sits on the right (-x) and the
sliding door is on the left (+x). No maker's face, no badges, blank plates."""
import math

from kit import letters, shopletters
from kit import mesh as m

WIDTH = 1.88
WHEEL_R = 0.335
FRONT_AXLE, REAR_AXLE = 1.69, -1.37
SIZE = 0.978                             # drawn a little too big: the finished taxi is this much of it


def _arch(zc, r=0.42, sill=0.40):
    first = math.degrees(math.asin((sill - WHEEL_R) / r))
    angles = [180 - first, 148, 116, 90, 64, 32, first]
    return [(zc + r * math.cos(math.radians(a)), WHEEL_R + r * math.sin(math.radians(a))) for a in angles]


def _seam(z0, y0, z1, y1, t=0.016, sw="galv_dark"):
    """A thin painted line on a side panel, in (z, y)."""
    if abs(z1 - z0) < 1e-6:
        return (sw, [m.rect(z0 - t / 2, y0, z0 + t / 2, y1)])
    return (sw, [m.rect(z0, y0 - t / 2, z1, y0 + t / 2)])


def _lower_body():
    profile = [(-2.63, 0.40)] + _arch(REAR_AXLE) + _arch(FRONT_AXLE) + [
        (2.50, 0.40), (2.62, 0.48), (2.66, 0.62), (2.65, 0.97), (2.59, 1.06), (2.32, 1.20), (2.25, 1.25),
        (-2.62, 1.25), (-2.66, 1.17), (-2.66, 0.46)]
    skirt = [("charcoal", [m.rect(-0.90, 0.485, 1.19, 0.575)]),
             ("charcoal", [m.rect(-2.57, 0.485, -1.93, 0.575)])]
    stripe = [("reflect", [m.rect(-2.57, 0.865, 1.0, 0.915)])]
    front_door = [_seam(1.10, 0.62, 1.10, 1.17), _seam(2.13, 0.86, 2.13, 1.14),
                  _seam(1.11, 0.62, 1.22, 0.62)]
    slide = [_seam(-0.12, 0.62, -0.12, 1.17), _seam(1.02, 0.62, 1.02, 1.17), _seam(-0.11, 0.62, 1.01, 0.62),
             ("charcoal", [m.rect(-1.15, 1.085, -0.14, 1.12)])]
    flap = [("galv_dark", [m.rect(-0.62, 0.88, -0.40, 1.06), m.rect(-0.605, 0.895, -0.415, 1.045)])]
    body = m.prism(profile, -WIDTH / 2, WIDTH / 2, "white", axis="x", bevel=0.07,
                   paint_lo=dict(regions=skirt + stripe + front_door + flap, cuts=[((-2.55, 0.68), (-1.95, 0.68))]),
                   paint_hi=dict(regions=skirt + stripe + front_door + slide,
                                 cuts=[((-2.55, 0.68), (-1.95, 0.68))]))
    # dark wheel arches and the dark deck you look down on through the glass
    for zc in (REAR_AXLE, FRONT_AXLE):
        m.recolour(body, "charcoal",
                   lambda f, n, c: abs(math.hypot(c[2] - zc, c[1] - WHEEL_R) - 0.42) < 0.035 and c[1] > 0.41
                   and abs(n[0]) < 0.3)
    m.recolour(body, "interior", lambda f, n, c: n[1] > 0.95 and abs(c[1] - 1.25) < 0.01)
    return body


def _wheel(x, z):
    profile = [(0.0, -0.07), (0.27, -0.11), (0.335, -0.065), (0.335, 0.065), (0.285, 0.108),
               (0.205, 0.092), (0.075, 0.085), (0.0, 0.115)]
    colours = ["black", "rubber", "rubber", "rubber", "rubber", "galv", "charcoal"]
    wheel = m.lathe(profile, 10, "rubber", axis="x", colours=colours, phase=18)
    if x < 0:
        m.rotate(wheel, "y", 180)          # turned round, never mirrored
    return m.move(wheel, x, WHEEL_R, z)


def _seat(x, z, head=True):
    """A seat back with its head rest, tall enough to be seen over the window sill."""
    back = [(z - 0.10, 1.22), (z + 0.12, 1.22), (z + 0.05, 1.68), (z - 0.09, 1.71)]
    out = m.prism(back, x - 0.19, x + 0.19, "seat", axis="x")
    if head:
        rest = [(z - 0.14, 1.735), (z + 0.01, 1.735), (z - 0.01, 1.83), (z - 0.13, 1.83)]
        out += m.prism(rest, x - 0.11, x + 0.11, "seat", axis="x") + m.box(x - 0.05, x + 0.05, 1.67, 1.745, z - 0.075, z - 0.045, "charcoal")
    return out


def _full_taxi():
    t = m.Thing("veh_taxi_minibus_a", smooth_angle=58, ao_reach=0.45, ao_strength=0.30)
    t.add(_lower_body())

    # high roof, rounded
    t.add(m.prism([(-2.66, 1.84), (1.80, 1.84), (1.56, 2.17), (1.14, 2.285), (-2.45, 2.285), (-2.66, 2.12)],
                  -0.935, 0.935, "white", axis="x", bevel=0.09))

    # pillars, frames and glass down the sides
    side = []
    a_pillar = [(2.31, 1.23), (2.19, 1.23), (1.70, 1.86), (1.82, 1.86)]
    side += m.prism(a_pillar, 0.835, 0.925, "white", axis="x")
    for z0, z1 in ((1.02, 1.14), (-0.03, 0.06), (-1.13, -1.05)):
        side += m.box(0.855, 0.915, 1.23, 1.85, z0, z1, "black")
    side += m.box(0.80, 0.925, 1.23, 1.85, -2.66, -2.44, "white")
    side += m.box(0.84, 0.964, 1.215, 1.27, -2.45, 2.22, "black")            # belt rail
    side += m.box(0.84, 0.961, 1.815, 1.865, -2.45, 1.64, "black")           # drip rail
    side += m.prism([(1.14, 1.27), (2.17, 1.27), (1.74, 1.82), (1.14, 1.82)], 0.862, 0.886, "glass",
                    axis="x", mat="glass")
    for z0, z1 in ((0.06, 1.02), (-1.05, -0.03), (-2.45, -1.13)):
        side += m.box(0.862, 0.886, 1.27, 1.82, z0, z1, "glass", mat="glass")
    t.add(m.both_sides(side))

    # windscreen and wipers
    t.add(m.prism([(2.27, 1.245), (1.806, 1.843), (1.771, 1.823), (2.235, 1.225)], -0.836, 0.836, "glass",
                  axis="x", mat="glass"))

    def on_screen(x, y):
        return (x, y, 2.29 - (y - 1.245) * 0.775)

    for x in (-0.55, 0.12):
        t.add(m.tube(on_screen(x, 1.28), on_screen(x + 0.45, 1.45), 0.012, "black", segments=4))

    # rear window and hatch
    t.add(m.box(-0.80, 0.80, 1.27, 1.84, -2.655, -2.63, "glass", mat="glass"))
    t.add(m.box(-0.80, 0.80, 1.215, 1.27, -2.665, -2.60, "black"))
    hatch = []
    for x in (-0.70, 0.70):
        hatch += m.box(x - 0.008, x + 0.008, 0.62, 1.20, -2.684, -2.655, "galv_dark")
    hatch += m.box(-0.70, 0.70, 0.612, 0.628, -2.684, -2.655, "galv_dark")
    hatch += m.box(-0.11, 0.11, 1.06, 1.11, -2.688, -2.65, "charcoal")
    hatch += m.box(-0.24, 0.24, 0.80, 0.94, -2.688, -2.655, "sign_white")     # blank plate
    t.add(hatch)
    tail = []
    for y0, y1, sw in ((0.98, 1.20, "lamp_red"), (0.86, 0.975, "lamp_amber"), (0.76, 0.855, "lamp_white")):
        tail += m.box(0.745, 0.885, y0, y1, -2.69, -2.64, sw)
    t.add(m.both_sides(tail))
    t.add(m.box(-0.93, 0.93, 0.375, 0.62, -2.71, -2.56, "galv_dark", bevel=0.05))

    # our own plain nose: big shaped lamps in dark surrounds, an upper slot grille, a plate, then a deep
    # bumper with a rubbing strip along the top and a wide opening low down
    surround = [(0.470, 0.775), (0.875, 0.775), (0.905, 1.015), (0.570, 1.015)]
    lens = [(0.515, 0.797), (0.780, 0.797), (0.788, 0.992), (0.597, 0.992)]
    blink = [(0.790, 0.797), (0.852, 0.797), (0.880, 0.992), (0.798, 0.992)]
    nose = m.prism(surround, 2.615, 2.683, "black", axis="z")
    nose += m.prism(lens, 2.66, 2.708, "lamp_white", axis="z", bevel=0.014)
    nose += m.prism(blink, 2.66, 2.706, "lamp_amber", axis="z")
    t.add(m.both_sides(nose))
    t.add(m.box(-0.43, 0.43, 0.815, 0.975, 2.62, 2.683, "black"))
    for y in (0.850, 0.915):
        t.add(m.box(-0.40, 0.40, y, y + 0.026, 2.66, 2.706, "galv"))
    t.add(m.box(-0.23, 0.23, 0.708, 0.795, 2.62, 2.684, "sign_white"))     # blank plate
    t.add(m.box(-0.935, 0.935, 0.375, 0.668, 2.50, 2.71, "white", bevel=0.06))
    t.add(m.box(-0.964, 0.964, 0.625, 0.690, 2.48, 2.735, "charcoal", bevel=0.012))
    low = [(-0.62, 0.555), (-0.54, 0.425), (0.54, 0.425), (0.62, 0.555)]
    t.add(m.prism(low, 2.67, 2.734, "black", axis="z"))
    for y in (0.455, 0.505):
        t.add(m.box(-0.50, 0.50, y, y + 0.020, 2.70, 2.757, "charcoal"))
    t.add(m.both_sides(m.box(0.70, 0.83, 0.465, 0.545, 2.66, 2.734, "lamp_white", bevel=0.02)))

    # the lamps wrap round to the side
    wrap = m.box(0.925, 0.964, 0.83, 0.95, 2.47, 2.63, "lamp_white")
    wrap += m.box(0.925, 0.964, 0.93, 1.19, -2.655, -2.55, "lamp_red")
    t.add(m.both_sides(wrap))

    # door handles
    for x0, x1 in ((0.935, 0.964), (-0.964, -0.935)):
        t.add(m.box(x0, x1, 1.01, 1.05, 1.18, 1.36, "charcoal"))
    t.add(m.box(0.935, 0.964, 1.01, 1.05, 0.78, 0.96, "charcoal"))

    # inside: dashboard, wheel on the right, sixteen seats
    t.add(m.box(-0.84, 0.84, 1.24, 1.37, 1.95, 2.17, "charcoal"))
    t.add(steering(-0.47, 1.46, 1.80, 0.17, 0.28))
    for x in (-0.47, 0.10, 0.52):
        t.add(_seat(x, 1.33))
    for z in (0.50, -0.28, -1.06):
        for x in (-0.60, -0.16, 0.28):
            t.add(_seat(x, z))
    for x in (-0.62, -0.21, 0.21, 0.62):
        t.add(_seat(x, -1.95))

    # the roof rail
    rail = m.tube((0.70, 2.37, -2.25), (0.70, 2.37, 0.95), 0.024, "charcoal", segments=4, phase=45)
    for z in (-2.15, -1.15, -0.15, 0.85):
        rail += m.tube((0.70, 2.26, z), (0.70, 2.37, z), 0.022, "charcoal", segments=4, phase=45)
    t.add(m.both_sides(rail))
    for z in (-2.0, -1.5, -1.0, -0.5, 0.0, 0.75):
        t.add(m.tube((-0.70, 2.37, z), (0.70, 2.37, z), 0.018, "charcoal", segments=4, phase=45))

    # dark wheel wells, so you cannot see through under the arches
    for zc in (REAR_AXLE, FRONT_AXLE):
        t.add(m.box(-0.66, 0.66, 0.36, 0.76, zc - 0.40, zc + 0.40, "black"))

    t.add(axle(0.815, WHEEL_R, FRONT_AXLE), axle(0.815, WHEEL_R, REAR_AXLE))
    for node, x, z in (("wheel_front_left", 0.815, FRONT_AXLE), ("wheel_front_right", -0.815, FRONT_AXLE),
                       ("wheel_rear_left", 0.815, REAR_AXLE), ("wheel_rear_right", -0.815, REAR_AXLE)):
        t.part(node, (x, WHEEL_R, z), _wheel(x, z))

    mirror = m.box(0.91, 1.04, 1.235, 1.275, 2.05, 2.09, "charcoal")
    mirror += m.box(1.00, 1.10, 1.205, 1.515, 1.99, 2.09, "charcoal", bevel=0.03)
    mirror += m.box(1.015, 1.085, 1.23, 1.49, 1.966, 1.995, "galv")
    t.part("mirror_right", (-0.93, 1.32, 2.07), m.mirror_x(mirror))
    t.part("mirror_left", (0.93, 1.32, 2.07), mirror)
    return t.settle()


def taxi():
    return _full_taxi().scale(SIZE)



# ---------------------------------------------------------------- shared by the other vehicles
def rounded(poly, half, r, sw, paint=None, steps=2, left=None):
    """A side outline (z, y) given thickness along x, with its two long edges rolled over.
    paint: dict(regions=[...], cuts=[...]) for both flat sides; it must stay r inside the outline.
    left: other paint for the left side (+x)."""
    part = m.new_part()
    if m._area2(poly) < 0:
        poly = poly[::-1]
    turns = [math.pi / 2 * k / steps for k in range(steps + 1)]
    rolled = [(r * (1 - math.cos(a)), half - r + r * math.sin(a)) for a in turns]
    rings = [(m._inset(poly, i) if i > 1e-9 else list(poly), x)
             for i, x in [(i, -x) for i, x in reversed(rolled)] + rolled]
    n = len(poly)
    for ring, _ in (rings[0], rings[-1]):
        if _tangled(ring):
            raise ValueError("an edge roll of %.3f m folds this outline over itself" % r)
    faces = []
    for (p0, t0), (p1, t1) in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(m.Face([(t0, p0[i][1], p0[i][0]), (t0, p0[j][1], p0[j][0]),
                                 (t1, p1[j][1], p1[j][0]), (t1, p1[i][1], p1[i][0])], sw, 0.0, "main", True, part))
    for (ring, x), reverse in ((rings[0], True), (rings[-1], False)):
        paint = (paint if reverse or left is None else left) or {}
        for tri, name in m.paint_triangles(ring, sw, paint.get("regions", ()), paint.get("cuts", ())):
            pts = [(x, v, u) for u, v in tri]
            faces.append(m.Face(pts[::-1] if reverse else pts, name, 0.0, "main", True, part))
    return m.outward(faces)


def _tangled(ring):
    """Does a 2D outline cross itself?"""
    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    n = len(ring)
    for i in range(n):
        for j in range(i + 2, n - (0 if i else 1)):
            a, b, c, d = ring[i], ring[(i + 1) % n], ring[j], ring[(j + 1) % n]
            if side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0:
                return True
    return False


def arch(zc, wheel_r, r, sill, n=9):
    """The points of a wheel arch cut into a side outline that is being walked towards +z."""
    first = math.degrees(math.asin((sill - wheel_r) / r))
    angles = [180 - first - (180 - 2 * first) * i / (n - 1) for i in range(n)]
    return [(zc + r * math.cos(math.radians(a)), wheel_r + r * math.sin(math.radians(a))) for a in angles]


def dark_arch(body, zc, wheel_r, r, sw="charcoal"):
    """The inside of a wheel arch is dark."""
    return m.recolour(body, sw, lambda f, n, c: abs(math.hypot(c[2] - zc, c[1] - wheel_r) - r) < 0.13 * r and abs(n[0]) < 0.3
                      and c[1] > wheel_r + 0.02 * r)


def lip(zc, wheel_r, r, wide, x0, x1, sw="charcoal", a0=8, a1=172, n=11, bevel=0.0):
    """An arched strip over a wheel, on both sides: a mudguard, or the dark trim round an arch."""
    ang = [math.radians(a0 + (a1 - a0) * i / (n - 1)) for i in range(n)]
    ring = [(zc + q * math.cos(a), wheel_r + q * math.sin(a)) for q, way in ((r + wide, 1), (r, -1)) for a in ang[::way]]
    return m.both_sides(m.prism(ring, x0, x1, sw, axis="x", bevel=bevel))


def steering(x, y, z, r, reach, sw="steering"):
    """A steering wheel leaning away from the driver, its spokes and the column that carries it, `reach` long."""
    ring = [(x + r * math.cos(a), y + 0.88 * r * math.sin(a), z + 0.47 * r * math.sin(a))
            for a in (math.tau * i / 14 for i in range(15))]
    out = m.path_tube(ring, 0.10 * r, sw, sides=4)
    out += m.tube((x - r, y, z), (x + r, y, z), 0.075 * r, sw, segments=4)
    out += m.tube((x, y, z), (x, y - 0.88 * r, z - 0.47 * r), 0.075 * r, sw, segments=4)
    return out + m.tube((x, y + 0.047 * r, z - 0.088 * r), (x, y - 0.47 * reach, z + 0.88 * reach), 0.12 * r, sw, segments=6)


def axle(x, y, z, r=0.04, sw="black"):
    """What holds two loose wheels to the body."""
    return m.tube((-x, y, z), (x, y, z), r, sw, segments=6)


def road_wheel(x, z, r, half=0.11, hub="galv", n=10):
    """A loose wheel with its hub, `x` its middle. Turned round for the other side, never mirrored."""
    profile = [(0.0, -0.6 * half), (0.80 * r, -half), (r, -0.6 * half), (r, 0.6 * half), (0.85 * r, half),
               (0.61 * r, 0.85 * half), (0.22 * r, 0.80 * half), (0.0, 1.05 * half)]
    colours = ["black", "rubber", "rubber", "rubber", "rubber", hub, "charcoal"]
    out = m.lathe(profile, n, "rubber", axis="x", colours=colours, phase=18)
    if x < 0:
        m.rotate(out, "y", 180)
    return m.move(out, x, r, z)


def four_wheels(t, x, front, rear, r, **kw):
    t.add(axle(x, r, front), axle(x, r, rear))
    for node, sx, z in (("wheel_front_left", x, front), ("wheel_front_right", -x, front),
                        ("wheel_rear_left", x, rear), ("wheel_rear_right", -x, rear)):
        t.part(node, (sx, r, z), road_wheel(sx, z, r, **kw))


def _u(w, s):
    c = .20
    return [[(c, 0), (w - c, 0), (w, c), (w, 1), (w - s, 1), (w - s, s + .04), (w - s - .04, s), (s + .04, s), (s, s + .04), (s, 1), (0, 1), (0, c)]]


def _x(w, s):
    c, k = w / 2, s * 1.12
    return [[(0, 0), (k, 0), (c, .5 - k * .62), (w - k, 0), (w, 0), (c + k * .56, .5), (w, 1), (w - k, 1), (c, .5 + k * .62), (k, 1), (0, 1), (c - k * .56, .5)]]


def lettering(text, cx, cy, high, sw, flip=1, gap=.16, stroke=.22):
    """Paint for a word; flip=-1 for the left side of a car, where z runs the other way."""
    glyphs = {**letters._GLYPHS, **shopletters.MORE, "U": (_u, .70), "X": (_x, .76)}
    x = cx - flip * high * (sum(glyphs[c][1] for c in text) + gap * (len(text) - 1)) / 2
    out = []
    for c in text:
        out.append((sw, [[(x + flip * px * high, cy - high / 2 + py * high) for px, py in ring] for ring in glyphs[c][0](glyphs[c][1], stroke)]))
        x += flip * (glyphs[c][1] + gap) * high
    return out


# ---------------------------------------------------------------- the older minibus
def older_minibus():
    """A rounder, lower one-box bus of thirty years ago: windows with round corners, pillars in the body
    colour, a chrome-like bumper. Our own face: no maker's lamps or grille."""
    t = m.Thing("veh_minibus_older_a", smooth_angle=50, ao_reach=0.45, ao_strength=0.30)
    wr, front, rear, half = 0.315, 1.55, -1.34, 0.845
    profile = [(-2.42, 0.40)] + arch(rear, wr, 0.40, 0.40) + arch(front, wr, 0.40, 0.40) + [
        (2.33, 0.40), (2.45, 0.52), (2.50, 0.74), (2.485, 0.96), (2.42, 1.13), (2.30, 1.22),
        (-2.44, 1.22), (-2.50, 1.12), (-2.50, 0.50)]
    seams = [_seam(1.06, 0.62, 1.06, 1.13), _seam(1.97, 0.84, 1.97, 1.13), _seam(1.07, 0.62, 1.10, 0.62)]
    slide = [_seam(-0.10, 0.62, -0.10, 1.13), _seam(0.98, 0.62, 0.98, 1.13), _seam(-0.09, 0.62, 0.97, 0.62)]
    two_tone = [("maroon", [m.rect(-2.40, 0.805, 2.36, 0.945)]), ("orange", [m.rect(-2.40, 0.975, 2.36, 1.02)])]
    body = rounded(profile, half, 0.075, "cream", paint=dict(regions=two_tone + seams))
    # only the left side has the sliding door
    for f in [f for f in body if m.norm(m.newell(f.pts))[0] > 0.99]:
        body.remove(f)
    ring = m._inset(profile, 0.0)
    ring = m._inset(ring if m._area2(ring) > 0 else ring[::-1], 0.075)
    for tri, name in m.paint_triangles(ring, "cream", two_tone + seams + slide, ()):
        pts = [(half, v, u) for u, v in tri]
        body.append(m.Face(pts[::-1], name, 0.0, "main", True, body[0].part))
    m.outward(body)
    for zc in (rear, front):
        m.recolour(body, "charcoal", lambda f, n, c: abs(math.hypot(c[2] - zc, c[1] - wr) - 0.40) < 0.05
                   and c[1] > 0.405 and abs(n[0]) < 0.3)
    m.recolour(body, "interior", lambda f, n, c: n[1] > 0.95 and abs(c[1] - 1.22) < 0.01)
    t.add(body)

    # one round-shouldered roof
    t.add(rounded([(-2.46, 1.73), (1.88, 1.73), (1.55, 2.06), (0.95, 2.15), (-2.02, 2.15), (-2.46, 1.98)],
                  0.835, 0.13, "cream", steps=2))
    for x in (-0.42, 0.0, 0.42):                       # the pressed ribs along the roof
        t.add(m.box(x - 0.06, x + 0.06, 2.145, 2.175, -1.90, 0.82, "cream", tone=-0.08))

    side = []
    side += m.prism([(2.30, 1.21), (2.16, 1.21), (1.746, 1.73), (1.906, 1.73)], 0.75, 0.83, "cream", axis="x")
    for z0, z1 in ((0.99, 1.17), (-0.17, -0.03), (-1.31, -1.17)):
        side += m.box(0.755, 0.825, 1.215, 1.73, z0, z1, "cream")
    side += m.box(0.70, 0.83, 1.215, 1.74, -2.47, -2.27, "cream", bevel=0.05)
    side += m.box(0.72, 0.866, 1.185, 1.255, -2.30, 2.17, "black")
    side += m.box(0.72, 0.866, 1.70, 1.745, -2.30, 1.80, "cream", tone=-0.10)
    for z0, z1 in ((-2.27, -1.31), (-1.17, -0.17), (-0.03, 0.99)):
        side += m.box(0.775, 0.795, 1.255, 1.70, z0, z1, "glass", mat="glass")
        mid = z0 + (z1 - z0) * 0.60                      # one half slides open
        side += m.box(0.745, 0.815, 1.255, 1.70, mid - 0.016, mid + 0.016, "charcoal")
    side += m.prism([(1.17, 1.255), (2.14, 1.255), (1.80, 1.70), (1.17, 1.70)], 0.772, 0.797, "glass",
                    axis="x", mat="glass")
    t.add(m.both_sides(side))

    # windscreen in two halves, and wipers
    screen = m.prism([(2.27, 1.225), (1.865, 1.745), (1.832, 1.722), (2.237, 1.202)], -0.718, 0.718, "glass",
                     axis="x", mat="glass")
    t.add(screen)
    t.add(m.tube((0.0, 1.235, 2.274), (0.0, 1.740, 1.880), 0.022, "black", segments=4, phase=45))
    for x in (-0.55, 0.10):
        t.add(m.tube((x, 1.27, 2.243), (x + 0.42, 1.42, 2.126), 0.012, "black", segments=4))

    # rear window, hatch, lamps, plate and bumper
    t.add(m.box(-0.68, 0.68, 1.29, 1.70, -2.465, -2.44, "glass", mat="glass"))
    t.add(m.box(-0.72, 0.72, 1.215, 1.29, -2.498, -2.42, "black"))
    t.add(m.box(-0.72, 0.72, 1.70, 1.76, -2.498, -2.42, "black"))
    t.add(m.box(-0.60, 0.60, 0.660, 0.676, -2.524, -2.49, "galv_dark"))
    t.add(m.box(-0.23, 0.23, 0.79, 0.92, -2.527, -2.49, "sign_white"))
    tail = m.box(0.62, 0.77, 0.80, 1.12, -2.535, -2.47, "lamp_red", bevel=0.03)
    tail += m.box(0.63, 0.76, 0.71, 0.79, -2.53, -2.47, "lamp_amber")
    t.add(m.both_sides(tail))
    t.add(m.box(-0.87, 0.87, 0.42, 0.57, -2.58, -2.42, "galv", bevel=0.055))

    # the face: two soft-cornered square lamps set wide, a narrow mouth between them with two bright
    # bars, amber lights on the corners below, and the bright bumper right across
    lamps = []
    ring = [(0.43, 0.84), (0.47, 0.80), (0.70, 0.80), (0.74, 0.84), (0.74, 1.01), (0.70, 1.05), (0.47, 1.05),
            (0.43, 1.01)]
    lamps += m.prism(ring, 2.40, 2.512, "galv", axis="z")
    lamps += m.prism(m._inset(ring, 0.028), 2.48, 2.532, "lamp_white", axis="z", bevel=0.012)
    lamps += m.box(0.55, 0.73, 0.68, 0.755, 2.42, 2.525, "lamp_amber", bevel=0.02)
    t.add(m.both_sides(lamps))
    t.add(m.prism([(-0.37, 0.87), (-0.33, 0.83), (0.33, 0.83), (0.37, 0.87), (0.37, 0.97), (0.33, 1.01),
                   (-0.33, 1.01), (-0.37, 0.97)], 2.42, 2.512, "black", axis="z"))
    for y in (0.872, 0.945):
        t.add(m.box(-0.33, 0.33, y, y + 0.022, 2.49, 2.536, "galv"))
    t.add(m.box(-0.88, 0.88, 0.43, 0.59, 2.34, 2.52, "galv", bevel=0.06))
    t.add(m.box(-0.22, 0.22, 0.60, 0.70, 2.43, 2.525, "sign_white"))

    # handles and the sliding door's rail
    for x0, x1 in ((0.82, 0.868), (-0.868, -0.82)):
        t.add(m.box(x0, x1, 1.05, 1.085, 1.12, 1.28, "charcoal"))
    t.add(m.box(0.82, 0.868, 1.05, 1.085, 0.74, 0.90, "charcoal"))
    t.add(m.box(0.82, 0.872, 1.08, 1.11, -1.35, -0.12, "charcoal"))

    t.add(m.box(-0.76, 0.76, 1.21, 1.33, 1.90, 2.12, "charcoal"))
    t.add(steering(-0.43, 1.42, 1.76, 0.17, 0.28))
    for x in (-0.43, 0.08, 0.45):
        t.add(_seat(x, 1.25, head=False))
    for z in (0.40, -0.48, -1.55):
        for x in (-0.52, -0.08, 0.36):
            t.add(_seat(x, z, head=False))

    for zc in (rear, front):
        t.add(m.box(-0.58, 0.58, 0.33, 0.72, zc - 0.37, zc + 0.37, "black"))
    four_wheels(t, 0.73, front, rear, wr, half=0.10, hub="steel")

    mirror = m.tube((0.80, 1.20, 2.14), (0.95, 1.30, 2.22), 0.016, "charcoal", segments=4)
    mirror += m.box(0.90, 1.01, 1.27, 1.50, 2.17, 2.26, "charcoal", bevel=0.035)
    mirror += m.box(0.915, 0.995, 1.29, 1.48, 2.150, 2.180, "galv")
    t.part("mirror_right", (-0.82, 1.21, 2.15), m.mirror_x(mirror))
    t.part("mirror_left", (0.82, 1.21, 2.15), mirror)
    return t.settle()


# ---------------------------------------------------------------- the taxi with a load on the roof
def _checked_bag(x0, x1, y0, y1, z0, z1, sw, line, side):
    """The big woven carry-all with its checked pattern, on the faces that show: the top, the back and the
    outer side. Squares, never one upright and one flat band: that draws a cross on the bag."""
    def plaid(w, h):
        cw, ch, g = w / 3.0, h / 2.0, 0.006
        cells = [m.rect(i * cw + g, j * ch + g, (i + 1) * cw - g, (j + 1) * ch - g)
                 for i in range(3) for j in range(2) if (i + j) % 2 == 0]
        return [(line, [cell]) for cell in cells], ()

    paint = {side: plaid(z1 - z0, y1 - y0), "back": plaid(x1 - x0, y1 - y0), "top": plaid(x1 - x0, z1 - z0)}
    return m.walls(x0, x1, y0, y1, z0, z1, sw, paint=paint)


def _case(x0, x1, y0, y1, z0, z1, sw):
    out = m.box(x0, x1, y0, y1, z0, z1, sw, bevel=0.05)
    mid = (z0 + z1) / 2
    out += m.box((x0 + x1) / 2 - 0.09, (x0 + x1) / 2 + 0.09, y1 - 0.01, y1 + 0.035, mid - 0.025, mid + 0.025,
                 "charcoal")
    return out


def loaded_taxi():
    t = _full_taxi()
    name = "veh_taxi_minibus_b"
    t.nodes = {(name if k == t.name else k): v for k, v in t.nodes.items()}
    t.origins = {(name if k == t.name else k): v for k, v in t.origins.items()}
    t.name = name
    # the taxi has been stood on its own middle: find where its roof bars are now
    pts = [p for f in t.nodes[name] for p in f.pts]
    top = max(p[1] for p in pts)
    back = min(p[2] for p in pts)
    shift = back + 2.71                          # how far the body moved along z when it was settled
    base = top - 0.012                           # resting on the crossbars
    load = []
    load += _checked_bag(-0.62, 0.02, base, base + 0.40, -2.12 + shift, -1.52 + shift, "blue", "sign_white", "right")
    load += _checked_bag(0.07, 0.64, base, base + 0.33, -2.05 + shift, -1.48 + shift, "red", "sign_white", "left")
    load += _case(-0.58, 0.06, base, base + 0.27, -1.43 + shift, -0.58 + shift, "maroon")
    load += _case(-0.52, 0.00, base + 0.262, base + 0.46, -1.36 + shift, -0.68 + shift, "ochre")
    load += m.box(0.12, 0.62, base, base + 0.44, -1.38 + shift, -0.82 + shift, "navy", bevel=0.07)
    load += _case(0.10, 0.62, base, base + 0.24, -0.74 + shift, -0.12 + shift, "teal")
    # a rolled sponge mattress along the kerb side, tied twice: seen lengthwise from the pavement
    ry = base + 0.18
    roll = m.tube((0.40, ry, -0.04 + shift), (0.40, ry, 0.94 + shift), 0.18, "cream", segments=8, smooth=True)
    for z in (0.18, 0.70):
        roll += m.tube((0.40, ry, z - 0.025 + shift), (0.40, ry, z + 0.025 + shift), 0.206, "maroon", segments=8,
                       smooth=False)
    load += roll
    load += m.box(-0.50, -0.02, base, base + 0.30, -0.52 + shift, 0.02 + shift, "sand", bevel=0.04)
    load += m.box(-0.28, -0.24, base + 0.30, base + 0.328, -0.52 + shift, 0.02 + shift, "wood_dark")
    # two ropes pulled tight over the pile and hooked to the rails
    for z, high in ((-1.78, 0.43), (-1.22, 0.49)):
        load += m.path_tube([(-0.70, base + 0.04, z + shift), (-0.45, base + high, z + shift),
                             (0.45, base + high, z + shift), (0.70, base + 0.04, z + shift)], 0.012, "black",
                            sides=3, smooth=False)
    t.add(load)
    # a tow ball under the back bumper, for the trailer
    hitch = m.box(-0.06, 0.06, 0.325, 0.375, back - 0.13, back + 0.25, "charcoal")
    hitch += m.lathe([(0.0, 0.37), (0.028, 0.375), (0.045, 0.415), (0.028, 0.45), (0.0, 0.455)], 6, "galv",
                     at=(0, 0, back - 0.085))
    t.add(hitch)
    return t.settle().scale(SIZE)


# ---------------------------------------------------------------- the luggage trailer
def trailer():
    """The box trailer a long-distance taxi pulls: a tub, a curved lid with a sloped nose, an A-frame."""
    t = m.Thing("veh_trailer_luggage_a", smooth_angle=45, ao_reach=0.4, ao_strength=0.30)
    wr, half = 0.29, 0.60
    tub = [(-1.15, 0.45), (0.62, 0.45), (0.90, 0.68), (0.90, 0.96), (-1.15, 0.96)]
    tub_paint = dict(regions=[("reflect", [m.rect(-1.08, 0.80, 0.82, 0.86)])])
    t.add(rounded(tub, half, 0.045, "galv", paint=tub_paint, steps=1))
    lid = [(-1.17, 0.95), (0.93, 0.95), (0.88, 1.12), (0.45, 1.38), (-0.93, 1.38), (-1.17, 1.20)]
    t.add(rounded(lid, half + 0.02, 0.085, "white", steps=2))
    for x in (-0.30, 0.0, 0.30):                       # pressed ribs, so the lid is not one blank slab
        t.add(m.box(x - 0.045, x + 0.045, 1.375, 1.405, -0.84, 0.34, "white", tone=-0.07))
    t.add(m.box(-0.625, 0.625, 0.935, 0.975, -1.19, 0.945, "charcoal"))

    guard = []
    arc = [(math.radians(a), wr + 0.065) for a in (18, 54, 90, 126, 162)]
    profile = [(-0.62 + r * math.cos(a), wr + r * math.sin(a)) for a, r in reversed(arc)]
    guard += m.strip(profile, 0.035, 0.585, 0.81, "charcoal", lambda s, h, k: (k, h, s))
    t.add(m.both_sides(guard))

    lamps = m.box(0.40, 0.56, 0.60, 0.76, -1.19, -1.13, "lamp_red", bevel=0.02)
    lamps += m.box(0.26, 0.385, 0.62, 0.74, -1.18, -1.13, "lamp_amber")
    t.add(m.both_sides(lamps))
    t.add(m.box(-0.17, 0.17, 0.63, 0.75, -1.175, -1.13, "sign_white"))
    t.add(m.box(-0.30, 0.30, 1.16, 1.20, -1.215, -1.14, "charcoal"))          # the lid's handle
    catches = m.box(0.28, 0.36, 0.90, 1.05, 0.90, 0.985, "black")
    t.add(m.both_sides(catches))

    # the A-frame, its coupler 0.35 m up and a jockey wheel to stand on
    for x in (-0.42, 0.42):
        t.add(m.tube((x, 0.43, 0.45), (x * 0.08, 0.43, 1.52), 0.032, "black", segments=4, phase=45))
    t.add(m.box(-0.50, 0.50, 0.40, 0.46, 0.40, 0.48, "black"))
    t.add(m.box(-0.055, 0.055, 0.40, 0.49, 1.45, 1.68, "black", bevel=0.02))
    t.add(m.tube((0, 0.11, 1.22), (0, 0.55, 1.22), 0.025, "galv_dark", segments=5))
    t.add(m.lathe([(0.0, -0.055), (0.085, -0.055), (0.095, 0.0), (0.085, 0.055), (0.0, 0.055)], 8, "rubber",
                  axis="x", at=(0, 0.109, 1.22)))      # level with the flat of the road wheels
    t.add(m.box(-0.17, 0.17, 0.435, 0.485, 1.17, 1.27, "black"))
    t.add(m.box(-0.62, 0.62, 0.27, 0.33, -0.65, -0.59, "black"))              # axle
    for x in (-0.45, 0.45):
        t.add(m.box(x - 0.03, x + 0.03, 0.30, 0.47, -0.66, -0.58, "black"))
    t.add(axle(0.70, wr, -0.62, 0.03))
    for node, x in (("wheel_rear_left", 0.70), ("wheel_rear_right", -0.70)):
        t.part(node, (x, wr, -0.62), road_wheel(x, -0.62, wr, half=0.085, hub="steel"))
    return t.settle()


THINGS = {"veh_taxi_minibus_a": taxi, "veh_minibus_older_a": older_minibus, "veh_taxi_minibus_b": loaded_taxi,
          "veh_trailer_luggage_a": trailer}
