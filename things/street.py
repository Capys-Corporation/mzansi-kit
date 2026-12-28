"""Street furniture: lights, the power pole, the bin, the shelters, the queue rails,
and the robot (traffic light) and stop sign that set the style."""
import math

from kit import mesh as m
from kit import letters
from things.common import corrugations
from things.veh import lettering


def robot():
    t = m.Thing("street_robot_a", smooth_angle=50, ao_reach=0.3, ao_strength=0.30)
    t.add(m.tube((0, 0.0, 0), (0, 0.32, 0), 0.105, "charcoal", segments=5, smooth=False))
    t.add(m.tube((0, 0.30, 0), (0, 3.50, 0), 0.062, "yellow", segments=5))

    # yellow pole, white border on the front only: SADC road traffic signs manual, volume 1 chapter 6 and volume 4 chapter 10
    # backing board with its border, then the lamp box
    board = dict(regions=[("sign_white", [m.rect(-0.285, 2.405, 0.285, 3.665)]),
                          ("black", [m.rect(-0.232, 2.458, 0.232, 3.612)])])
    t.add(m.prism(m.rect(-0.30, 2.39, 0.30, 3.68), 0.055, 0.080, "charcoal", axis="z", paint_hi=board))
    t.add(m.box(-0.165, 0.165, 2.53, 3.54, 0.078, 0.24, "black"))
    for y, sw in ((3.33, "lamp_red"), (3.035, "lamp_amber"), (2.74, "lamp_green")):
        t.add(m.prism(m.ngon(0.0, y, 0.122, 8, 22.5), 0.235, 0.262, sw, axis="z"))
        t.add(_hood(y))

    # the button for people on foot
    t.add(m.box(-0.085, 0.085, 1.04, 1.30, 0.04, 0.135, "reflect", bevel=0.02))
    t.add(m.box(-0.036, 0.036, 1.10, 1.175, 0.13, 0.159, "black"))
    return t.settle()


def _hood(y):
    """The little roof over one lamp."""
    part = m.new_part()
    angles = [math.radians(a) for a in (165, 115, 65, 15)]
    faces = []

    def pt(a, r, z):
        return (r * math.cos(a), y + r * math.sin(a), z)

    def quad(a, b, c, d):
        faces.append(m.Face([a, b, c, d], "black", 0.0, "main", False, part))

    r0, r1, z0, z1 = 0.134, 0.152, 0.235, 0.385
    for a, b in zip(angles, angles[1:]):
        quad(pt(a, r1, z0), pt(b, r1, z0), pt(b, r1, z1), pt(a, r1, z1))
        quad(pt(a, r0, z0), pt(a, r0, z1), pt(b, r0, z1), pt(b, r0, z0))
        quad(pt(a, r1, z0), pt(a, r0, z0), pt(b, r0, z0), pt(b, r1, z0))
        quad(pt(a, r1, z1), pt(b, r1, z1), pt(b, r0, z1), pt(a, r0, z1))
    a, b = angles[0], angles[-1]
    quad(pt(a, r1, z0), pt(a, r1, z1), pt(a, r0, z1), pt(a, r0, z0))
    quad(pt(b, r1, z0), pt(b, r0, z0), pt(b, r0, z1), pt(b, r1, z1))
    return m.outward(faces)


def stop_sign():
    t = m.Thing("street_sign_stop_a", smooth_angle=50, ao_reach=0.2, ao_strength=0.25)
    t.add(m.tube((0, 0.0, 0), (0, 2.78, 0), 0.042, "galv", segments=6))
    cy = 2.46
    flat = lambda half: m.ngon(0.0, cy, half / math.cos(math.radians(22.5)), 8, 22.5)
    paint = [("sign_white", [flat(0.444)]), ("sign_red", [flat(0.405)])]
    paint += [("sign_white", rings) for rings in
              letters.word("STOP", 0.0, cy, 0.335, stroke=0.205, gap=0.16, squeeze=0.66)]
    t.add(m.prism(flat(0.45), 0.040, 0.066, "galv", axis="z", paint_hi=dict(regions=paint)))
    for y in (2.22, 2.70):
        t.add(m.box(-0.07, 0.07, y - 0.025, y + 0.025, -0.061, 0.045, "galv_dark"))
    t.add(m.tube((0, 0.0, 0), (0, 0.06, 0), 0.09, "concrete", segments=8, smooth=False))
    return t.settle()


def road_light():
    """A steel pole with a curved arm that reaches over the road (+z)."""
    t = m.Thing("street_light_road_a", smooth_angle=50, ao_reach=0.3, ao_strength=0.28)
    t.add(m.tube((0, 0.0, 0), (0, 0.38, 0), 0.19, "concrete", segments=8, smooth=False))
    t.add(m.tube((0, 0.36, 0), (0, 8.30, 0), 0.125, "galv", segments=8, r1=0.075))
    t.add(m.box(-0.06, 0.06, 0.66, 1.06, -0.145, -0.08, "galv_dark", bevel=0.01))       # service hatch
    t.add(m.tube((0, 8.14, 0), (0, 8.34, 0), 0.112, "galv_dark", segments=8, smooth=False))
    t.add(m.path_tube([(0, 8.24, 0), (0, 8.66, 0.12), (0, 8.94, 0.46), (0, 9.04, 0.92), (0, 9.02, 1.34)],
                      0.062, "galv", sides=6))
    head = [(1.24, 8.94), (1.44, 8.89), (1.92, 8.87), (2.08, 8.95), (1.98, 9.07), (1.58, 9.15), (1.30, 9.10)]
    t.add(m.prism(head, -0.19, 0.19, "galv_dark", axis="x", bevel=0.035))
    t.add(m.box(-0.135, 0.135, 8.815, 8.89, 1.50, 1.94, "lamp_white", bevel=0.02))
    return t.settle()


def high_mast():
    """The very tall mast that lights a whole neighbourhood or an interchange."""
    t = m.Thing("street_mast_high_a", smooth_angle=40, ao_reach=0.4, ao_strength=0.28)
    t.add(m.tube((0, 0.0, 0), (0, 0.45, 0), 0.85, "concrete", segments=8, smooth=False, phase=22.5))
    t.add(m.tube((0, 0.43, 0), (0, 23.9, 0), 0.40, "galv", segments=8, r1=0.19, smooth=False, phase=22.5))
    for y in (8.2, 16.0):                                  # where the lengths of the mast slide together
        r = 0.40 - 0.21 * (y - 0.43) / 23.47
        t.add(m.tube((0, y - 0.12, 0), (0, y + 0.12, 0), r + 0.035, "galv_dark", segments=8, smooth=False,
                     phase=22.5))
    t.add(m.box(-0.17, 0.17, 0.75, 1.85, 0.26, 0.405, "galv_dark", bevel=0.02))         # winch door
    t.add(m.prism([(-0.11, 1.35), (0.11, 1.35), (0.0, 1.56)], 0.39, 0.432, "reflect", axis="z"))

    ring = [(1.50, 23.84), (1.68, 23.84), (1.68, 24.04), (1.50, 24.04), (1.50, 23.84)]
    t.add(m.lathe(ring, 16, "galv_dark", smooth=False))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        t.add(m.tube((0, 23.94, 0), (1.56 * math.sin(a), 23.94, 1.56 * math.cos(a)), 0.065, "galv_dark", segments=5))
        t.add(m.tube((0, 24.60, 0), (1.56 * math.sin(a), 24.02, 1.56 * math.cos(a)), 0.035, "galv_dark", segments=4))
    for k in range(10):                                    # floodlights all round, tipped down
        lamp = m.box(-0.34, 0.34, -0.27, 0.27, 1.62, 2.02, "charcoal")
        lamp += m.box(-0.28, 0.28, -0.21, 0.21, 2.015, 2.06, "lamp_white")
        m.rotate(lamp, "x", 34, about=(0, 0, 1.82))
        m.move(lamp, 0, 23.70, 0)
        t.add(m.rotate(lamp, "y", 36 * k))
    t.add(m.tube((0, 23.85, 0), (0, 24.75, 0), 0.13, "galv", segments=6))
    t.add(m.lathe([(0.0, 24.70), (0.34, 24.72), (0.12, 24.98), (0.0, 25.0)], 8, "galv_dark", smooth=False))
    t.add(m.tube((0, 24.95, 0), (0, 25.55, 0), 0.028, "galv_dark", segments=4))
    return t.settle()


SPAN = 12.0          # power poles stand this far apart along x, and their lines join up


def _line(y0, sag, z0, zm, radius=0.018):
    """One wire from the middle of the span before the pole to the middle of the span after it.
    It is fastened at (0, y0, z0) and hangs lowest, flat, at y0 - sag, zm, half a span away."""
    half = SPAN / 2
    points = []
    # the short flat piece at each end keeps the cut end square to x, so two poles' wires meet exactly
    for x in (-half, -half + 0.12, -3.9, -1.7, 0.0, 1.7, 3.9, half - 0.12, half):
        u = min(1.0, abs(x) / (half - 0.12))
        s = 1.0 - (1.0 - u) ** 2
        points.append((x, y0 - sag * s, z0 + (zm - z0) * s))
    return m.path_tube(points, radius, "black", sides=3)


def power_pole():
    """A creosoted wooden pole: six bare wires on two arms, and below them one thick bundled cable to the houses and a
    telephone line. Poles stand SPAN apart along x."""
    t = m.Thing("street_pole_wood_a", smooth_angle=45, ao_reach=0.3, ao_strength=0.26)
    t.add(m.tube((0, 0.0, 0), (0, 9.0, 0), 0.165, "wood_dark", segments=8, r1=0.11, smooth=False, phase=22.5))
    t.add(m.lathe([(0, 8.98), (0.125, 8.98), (0.11, 9.0), (0, 9.03)], 8, "galv_dark"))
    t.add(m.box(-0.065, 0.065, 8.52, 8.66, -0.80, 0.80, "wood", bevel=0.012))
    t.add(m.box(-0.06, 0.06, 7.68, 7.80, -0.62, 0.62, "wood", bevel=0.012))
    for side in (-1, 1):
        t.add(m.bar((0, 8.10, side * 0.10), (0, 8.54, side * 0.52), 0.028, "galv_dark"))
    for z, y in ((-0.72, 8.66), (-0.34, 8.66), (0.34, 8.66), (0.72, 8.66), (-0.52, 7.80), (0.52, 7.80)):
        t.add(m.lathe([(0.0, y - 0.01), (0.04, y), (0.055, y + 0.08), (0.028, y + 0.14), (0.0, y + 0.15)], 6,
                      "lamp_white", at=(0, 0, z), smooth=False))
        t.add(_line(y + 0.10, 0.34, z, z))
    # the low lines run straight on to the next pole, each from its own clamp
    for y, z, thick in ((6.78, 0.20, 0.032), (6.36, -0.20, 0.015)):
        t.add(m.box(-0.155, 0.155, y - 0.04, y + 0.04, -0.155, 0.155, "galv_dark", bevel=0.01))
        t.add(m.box(-0.03, 0.03, y - 0.05, y + 0.05, min(z * 0.7, z * 1.12), max(z * 0.7, z * 1.12), "black", bevel=0.008))
        t.add(_line(y, 0.42, z, z, radius=thick))
    coil = [(0.24, -0.03), (0.31, -0.03), (0.31, 0.03), (0.24, 0.03), (0.24, -0.03)]      # spare cable, hung on a hook
    t.add(m.lathe(coil, 12, "black", at=(0, 5.82, 0.185), axis="z", smooth=False))
    t.add(m.box(-0.03, 0.03, 6.03, 6.12, 0.10, 0.235, "galv_dark"))
    t.add(m.path_tube([(0.10, 6.34, -0.10), (0.155, 6.2, -0.02), (0.158, 5.9, 0.0), (0.175, 4.2, 0.0), (0.18, 2.6, 0.0)], 0.022, "galv_dark", sides=4))
    t.add(m.box(-0.08, 0.08, 1.78, 2.02, 0.11, 0.19, "reflect", bevel=0.008))           # the pole's number tag
    return t.settle(joins=True)


def _taper(faces, y0, y1, sx, sz, zc):
    """Narrow a shape towards the bottom: scaled by sx and sz at y0, full size at y1."""
    for f in faces:
        moved = []
        for x, y, z in f.pts:
            k = min(1.0, max(0.0, (y - y0) / (y1 - y0)))
            moved.append((x * (sx + (1 - sx) * k), y, zc + (z - zc) * (sz + (1 - sz) * k)))
        f.pts = moved
    return faces


def wheelie_bin():
    """A plain 240 litre wheelie bin: the lid turns on a rod behind, which is also the handle; two wheels on one axle."""
    t = m.Thing("street_bin_wheelie_a", smooth_angle=50, ao_reach=0.2, ao_strength=0.30)
    slope = lambda faces: _taper(faces, 0.07, 0.96, 0.84, 0.82, 0.01)
    t.add(slope(m.box(-0.262, 0.262, 0.07, 0.95, -0.27, 0.31, "tank_green", bevel=0.048)))
    for x in (-0.135, 0.135):
        t.add(slope(m.box(x - 0.032, x + 0.032, 0.20, 0.82, 0.30, 0.345, "tank_rib")))
    t.add(m.box(-0.277, 0.277, 0.90, 0.985, -0.285, 0.33, "tank_green", bevel=0.014))
    t.add(m.box(-0.288, 0.288, 0.975, 1.045, -.277, .352, "tank_rib", bevel=0.028))   # lid
    # Raised channels shed water and leave the centre of the rear grip clear.
    for x in (-.16, 0, .16):
        t.add(m.prism([(-.21, 1.04), (-.15, 1.07), (.19, 1.07), (.26, 1.04)], x - .035, x + .035, "tank_rib", axis="x"))
    t.add(m.box(-.12, .12, .966, 1.008, .339, .38, "tank_green", bevel=.009))
    for side in (-1, 1):
        for z in (-.135, .155):
            rail = m.prism([(z - .035, .25), (z + .035, .31), (z + .035, .86), (z - .035, .86)],
                           *sorted((side * .25, side * .286)), "tank_rib", axis="x")
            t.add(slope(rail))
        t.add(slope(m.prism([(-.26, .14), (-.31, .16), (-.31, .32), (-.26, .51)],
                            side * .18 - .022, side * .18 + .022, "tank_rib", axis="x")))
        # the arms of the rim that carry the handle, the ears of the lid round it
        for x in (.228, .116):
            t.add(m.prism([(-0.27, 0.915), (-0.27, 0.985), (-0.35, 1.022), (-0.382, 1.008), (-0.382, 0.978), (-0.33, 0.95)], side * x - 0.016, side * x + 0.016, "tank_green", axis="x"))
        t.add(m.prism([(-0.27, 1.0), (-0.27, 1.043), (-0.35, 1.034), (-0.392, 1.012), (-0.385, 0.968), (-0.352, 0.968), (-0.33, 1.0)], side * .17 - .026, side * .17 + .026, "tank_rib", axis="x"))
        wheel = m.lathe([(0, -0.028), (0.086, -0.028), (0.104, -0.018), (0.104, 0.018), (0.086, 0.028), (0.062, 0.028), (0.056, 0.016), (0.022, 0.018), (0.018, 0.034), (0, 0.034)], 18, "rubber", axis="x", exact=True,
                        colours=["rubber", "rubber", "rubber", "rubber", "rubber", "galv_dark", "galv_dark", "galv_dark", "galv_dark"])
        if side < 0:
            m.rotate(wheel, "y", 180)
        t.add(m.move(wheel, side * 0.256, 0.104, -0.262))
        t.add(m.prism([(-0.21, 0.09), (-0.21, 0.24), (-0.262, 0.15), (-0.284, 0.12), (-0.284, 0.09)], side * 0.19 - 0.02, side * 0.19 + 0.02, "tank_green", axis="x"))
    t.add(m.tube((-0.25, 0.104, -0.262), (0.25, 0.104, -0.262), 0.013, "steel", segments=6))
    t.add(m.tube((-0.262, 0.995, -0.364), (0.262, 0.995, -0.364), 0.017, "black", segments=8))
    t.add(m.box(-0.17, 0.17, 0.0, 0.10, 0.13, 0.22, "tank_green", bevel=0.012))           # the front foot
    return t.settle()


def _bus_icon(cx, cy, size):
    """A bus seen from the front, as rings for painting: body with a windscreen, then the wheels."""
    def pt(u, v):
        return (cx + u * size, cy + v * size)

    body = [pt(*p) for p in ((-0.34, -0.20), (0.34, -0.20), (0.34, 0.27), (0.26, 0.37), (-0.26, 0.37), (-0.34, 0.27))]
    glass = [pt(*p) for p in ((-0.26, 0.04), (0.26, 0.04), (0.26, 0.25), (-0.26, 0.25))]
    lamps = [[pt(x - 0.06, -0.12), pt(x + 0.06, -0.12), pt(x + 0.06, -0.05), pt(x - 0.06, -0.05)] for x in (-0.2, 0.2)]
    wheels = [[pt(x - 0.08, -0.36), pt(x + 0.08, -0.36), pt(x + 0.08, -0.23), pt(x - 0.08, -0.23)]
              for x in (-0.22, 0.22)]
    return [("sign_white", [body, glass] + lamps)] + [("sign_white", [w]) for w in wheels]


def bus_shelter():
    """Open to the road (+z): tin roof, back panel, a bench and a plate with a bus on it."""
    t = m.Thing("street_shelter_bus_a", smooth_angle=45, ao_reach=0.45, ao_strength=0.30)
    t.add(m.box(-1.80, 1.80, 0.0, 0.07, -0.96, 0.74, "concrete", bevel=0.012))
    for x in (-1.65, 1.65):
        t.add(m.box(x - 0.045, x + 0.045, 0.05, 2.40, -0.80, -0.71, "charcoal"))
        t.add(m.box(x - 0.045, x + 0.045, 0.05, 2.53, 0.50, 0.59, "charcoal"))
        t.add(m.bar((x, 2.40, -0.75), (x, 2.53, 0.55), 0.035, "charcoal"))
    for y, z in ((2.36, -0.75), (2.49, 0.55)):
        t.add(m.box(-1.70, 1.70, y - 0.04, y + 0.03, z - 0.03, z + 0.03, "charcoal"))
    roof = m.strip(corrugations(-1.84, 1.84, 0.30, 0.04), 0.022, -1.04, 0.84, "galv", lambda s, h, z: (s, h, z))
    for f in roof:
        f.pts = [(x, y + 2.475 + 0.11 * z, z) for x, y, z in f.pts]
    t.add(roof)
    t.add(m.box(-1.86, 1.86, 2.50, 2.645, 0.80, 0.875, "reflect", bevel=0.012))           # front edge
    t.add(m.box(-1.62, 1.62, 0.34, 1.14, -0.775, -0.735, "teal", bevel=0.010))            # back panel
    for y in (1.17, 1.92):
        t.add(m.box(-1.62, 1.62, y - 0.025, y + 0.025, -0.80, -0.71, "charcoal"))
    t.add(m.box(-1.61, 1.61, 1.19, 1.90, -0.765, -0.755, "glass", mat="glass"))
    t.add(m.box(-0.03, 0.03, 1.19, 1.90, -0.80, -0.71, "charcoal"))
    slope = lambda z: 2.475 + 0.11 * z
    for s in (-1, 1):                                     # both ends closed from post to post, and a cap along the roof's edge
        lo, hi = sorted((s * 1.625, s * 1.675))
        for y in (0.36, 1.17, 1.92):
            t.add(m.box(lo - 0.012, hi + 0.012, y - 0.025, y + 0.025, -0.72, 0.51, "charcoal"))
        t.add(m.box(lo + 0.008, hi - 0.008, 0.38, 1.15, -0.72, 0.51, "teal"), m.box(s * 1.65 - 0.005, s * 1.65 + 0.005, 1.19, 1.90, -0.72, 0.51, "glass", mat="glass"))
        t.add(m.prism([(-1.05, slope(-1.05) - 0.055), (0.81, slope(0.81) - 0.055), (0.81, slope(0.81) + 0.052), (-1.05, slope(-1.05) + 0.052)], min(s * 1.815, s * 1.862), max(s * 1.815, s * 1.862), "charcoal", axis="x"))
    t.add(m.box(-1.83, 1.83, slope(-1.04) - 0.055, slope(-1.04) + 0.05, -1.06, -1.015, "charcoal"))
    for z0, z1 in ((-0.63, -0.46), (-0.43, -0.26)):
        t.add(m.box(-1.28, 1.40, 0.44, 0.495, z0, z1, "wood"))
    t.add(m.box(-1.28, 1.40, 0.74, 0.90, -0.715, -0.67, "wood"))
    for x in (-1.10, 0.06, 1.22):
        t.add(m.box(x - 0.035, x + 0.035, 0.05, 0.45, -0.60, -0.30, "charcoal"))
        t.add(m.bar((x, 0.45, -0.62), (x, 0.82, -0.70), 0.025, "charcoal"))
    plate = dict(regions=[("sign_white", [m.rect(1.44, 1.83, 1.86, 2.29)]),
                          ("blue", [m.rect(1.465, 1.855, 1.835, 2.265)])] + _bus_icon(1.65, 2.06, 0.46))
    t.add(m.prism(m.rect(1.42, 1.81, 1.88, 2.31), 0.585, 0.615, "charcoal", axis="z", paint_hi=plate))
    return t.settle()


BAY = 6.0            # one length of the rank shelter; put the next one this far along x


def taxi_shelter():
    """The long roof of a taxi rank with queue rails under it. Repeats end to end along x."""
    t = m.Thing("street_shelter_taxi_a", smooth_angle=45, ao_reach=0.45, ao_strength=0.28)
    h = BAY / 2
    t.add(m.box(-h, h, 0.0, 0.07, -1.62, 1.62, "concrete"))
    for x in (-BAY / 4, BAY / 4):
        for z in (-1.35, 1.35):
            t.add(m.box(x - 0.065, x + 0.065, 0.05, 2.66, z - 0.065, z + 0.065, "blue", bevel=0.014))
        t.add(m.box(x - 0.045, x + 0.045, 2.55, 2.64, -1.36, 1.36, "blue"))                # truss
        t.add(m.box(x - 0.04, x + 0.04, 2.62, 3.04, -0.04, 0.04, "blue"))
        for side in (-1, 1):
            t.add(m.bar((x, 2.66, side * 1.36), (x, 3.04, 0.0), 0.042, "blue"))
    for z in (-1.35, 1.35):
        t.add(m.box(-h, h, 2.63, 2.73, z - 0.05, z + 0.05, "blue"))
    zigzag = corrugations(-h, h, 0.30, 0.045)
    for side in (-1, 1):
        sheet = m.strip(zigzag, 0.024, 0.0, 1.70, "galv", lambda s, y, z, k=side: (s, y, k * z))
        for f in sheet:
            f.pts = [(x, y + 3.10 - 0.215 * abs(z), z) for x, y, z in f.pts]
        t.add(m.outward(sheet))
        # the sheets drain into a gutter that hangs square under their edge
        t.add(m.prism([(side * z, y) for z, y in ((1.62, 2.725), (1.62, 2.63), (1.655, 2.605), (1.725, 2.605), (1.76, 2.63), (1.76, 2.755), (1.735, 2.755), (1.735, 2.655), (1.645, 2.655), (1.645, 2.719))], -h, h, "blue", axis="x"))
    t.add(m.box(-h, h, 3.03, 3.20, -0.10, 0.10, "galv", tone=-0.16))                     # ridge
    for z in (-0.40, 0.50):                                                               # two queue rails
        for y in (0.62, 1.06):
            t.add(m.tube((-h, y, z), (h, y, z), 0.032, "yellow", segments=6))
        for i in range(4):
            x = -h + 0.75 + 1.5 * i
            t.add(m.tube((x, 0.05, z), (x, 1.07, z), 0.038, "yellow", segments=6))
    t.add(m.box(-2.70, 2.70, 0.44, 0.51, -1.24, -0.92, "wood", bevel=0.015))               # bench at the back
    for x in (-2.45, -0.82, 0.82, 2.45):
        t.add(m.box(x - 0.04, x + 0.04, 0.05, 0.45, -1.20, -0.96, "charcoal"))
    return t.settle(joins=True)


def rank_queue():
    """Rails that make people queue in a line, and the board that shows where to wait: four rows, the names left open."""
    t = m.Thing("street_rank_queue_a", smooth_angle=45, ao_reach=0.3, ao_strength=0.28)
    for z, x0, x1 in ((-0.50, -2.20, 2.20), (0.15, -1.25, 2.20), (0.80, -2.20, 1.25)):
        t.add(m.tube((x0, 0.60, z), (x1, 0.60, z), 0.030, "yellow", segments=6))
        t.add(m.tube((x0, 1.05, z), (x1, 1.05, z), 0.042, "yellow", segments=6))
        n = int(math.ceil((x1 - x0) / 1.2))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            t.add(m.tube((x, 0.0, z), (x, 1.085, z), 0.038, "yellow", segments=6))
            t.add(m.box(x - 0.075, x + 0.075, 0.0, 0.022, z - 0.075, z + 0.075, "steel", bevel=0.006))
            t.add(m.lathe([(0, 1.08), (0.040, 1.08), (0.030, 1.105), (0, 1.115)], 6, "charcoal", at=(x, 0, z), exact=True))
    for x in (-1.92, -0.58):
        t.add(m.box(x - 0.045, x + 0.045, 0.0, 2.44, -0.80, -0.71, "galv_dark"), m.box(x - 0.11, x + 0.11, 0.0, 0.025, -0.865, -0.645, "galv_dark", bevel=0.006))
    for y in (1.72, 2.28):
        t.add(m.box(-2.10, -0.40, y - 0.03, y + 0.03, -0.745, -0.70, "galv_dark"))
    paint = [("sign_white", [m.rect(-2.11, 1.56, -0.39, 2.45)]), ("blue", [m.rect(-2.07, 2.17, -0.43, 2.41)]), ("yellow", [m.rect(-2.07, 2.115, -0.43, 2.15)])]
    paint += lettering("TAXI", -1.25, 2.29, 0.15, "sign_white", gap=0.18, stroke=0.21)
    for i, sw in enumerate(("red", "leaf", "orange", "navy")):          # a coloured lane mark, a line where the name goes, an arrow
        y = 2.045 - 0.128 * i
        paint += [(sw, [m.rect(-2.05, y - 0.042, -1.95, y + 0.042)]), ("ash", [m.rect(-1.88, y - 0.020, (-0.92, -1.06, -0.84, -1.00)[i], y + 0.020)]),
                  ("charcoal", [[(-0.60, y - 0.012), (-0.52, y - 0.012), (-0.52, y - 0.040), (-0.455, y), (-0.52, y + 0.040), (-0.52, y + 0.012), (-0.60, y + 0.012)]])]
    t.add(m.prism(m.rect(-2.15, 1.52, -0.35, 2.49), -0.715, -0.665, "galv_dark", axis="z", paint_hi=dict(regions=paint), paint_lo=dict(regions=[("galv", [m.rect(-2.09, 1.58, -0.41, 2.43)])])))
    return t.settle()


THINGS = {"street_robot_a": robot, "street_sign_stop_a": stop_sign, "street_light_road_a": road_light,
          "street_mast_high_a": high_mast, "street_pole_wood_a": power_pole, "street_bin_wheelie_a": wheelie_bin,
          "street_shelter_bus_a": bus_shelter, "street_shelter_taxi_a": taxi_shelter,
          "street_rank_queue_a": rank_queue}
