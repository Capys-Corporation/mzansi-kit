"""One-ton bakkies, single and double cab. Our own square-shouldered face: plain rectangular lamps, a
black mouth with one bar, no badge and no maker's lines. Driver on the right (-x)."""
import math

from kit import mesh as m
from things.veh import arch, four_wheels, rounded, steering

HALF, WR, FRONT, REAR = 0.90, 0.37, 1.70, -1.36
SIZE = 0.985                                             # drawn a little too big: the finished one is this much of it
TAIL, NOSE = -2.60, 2.60


def _seam(z0, y0, z1, y1, t=0.016, sw="black"):
    if abs(z1 - z0) < 1e-6:
        return (sw, [m.rect(z0 - t / 2, y0, z0 + t / 2, y1)])
    return (sw, [m.rect(z0, y0 - t / 2, z1, y0 + t / 2)])


def _front(t, sw, cab_back, doors):
    """Everything from the back of the cab to the nose."""
    profile = [(cab_back, 0.52)] + arch(FRONT, WR, 0.46, 0.52) + [
        (2.55, 0.52), (NOSE, 0.62), (NOSE, 1.04), (2.52, 1.11), (1.30, 1.19), (1.16, 1.22), (cab_back, 1.22)]
    paint = []
    for z0, z1 in doors:
        paint += [_seam(z0, 0.62, z0, 1.135), _seam(z1, 0.62, z1, 1.135), _seam(z0, 0.62, z1, 0.62)]
    body = rounded(profile, HALF, 0.07, sw, paint=dict(regions=paint))
    m.recolour(body, "charcoal", lambda f, n, c: abs(math.hypot(c[2] - FRONT, c[1] - WR) - 0.46) < 0.06
               and c[1] > 0.525 and abs(n[0]) < 0.3)
    m.recolour(body, "interior", lambda f, n, c: n[1] > 0.95 and abs(c[1] - 1.22) < 0.01)
    t.add(body)

    # the face
    t.add(m.box(-0.44, 0.44, 0.76, 1.00, 2.55, 2.622, "black", bevel=0.02))
    t.add(m.box(-0.42, 0.42, 0.855, 0.905, 2.60, 2.646, "galv"))
    lamps = m.box(0.46, 0.80, 0.83, 1.01, 2.54, 2.626, "black", bevel=0.015)
    lamps += m.box(0.485, 0.745, 0.855, 0.985, 2.60, 2.647, "lamp_white", bevel=0.012)
    lamps += m.box(0.752, 0.865, 0.855, 0.985, 2.50, 2.652, "lamp_amber", bevel=0.012)
    t.add(m.both_sides(lamps))
    t.add(m.box(-0.93, 0.93, 0.46, 0.73, 2.44, 2.67, "charcoal", bevel=0.07))
    t.add(m.box(-0.23, 0.23, 0.58, 0.69, 2.62, 2.695, "sign_white"))              # blank plate
    t.add(m.both_sides(m.box(0.66, 0.80, 0.55, 0.64, 2.60, 2.69, "lamp_white", bevel=0.02)))
    for x in (-0.55, 0.12):
        t.add(m.tube((x, 1.245, 1.16), (x + 0.40, 1.40, 1.04), 0.012, "black", segments=4))


def _cab(t, sw, back, roof_to, panes):
    """Pillars, glass, roof and what can be seen inside. panes: (from, to) of each side window."""
    top = 1.73
    t.add(rounded([(back, top - 0.02), (roof_to + 0.08, top - 0.02), (roof_to - 0.10, 1.80), (back + 0.03, 1.80)],
                  0.83, 0.032, sw, steps=2))
    side = m.prism([(1.20, 1.21), (1.07, 1.21), (roof_to - 0.07, top), (roof_to + 0.07, top)], 0.74, 0.845, sw,
                   axis="x")
    side += m.box(0.76, 0.845, 1.21, top, back, back + 0.13, sw)
    for (_, a1), (b0, _) in zip(panes, panes[1:]):
        side += m.box(0.765, 0.866, 1.21, top, a1, b0, "black")
    side += m.box(0.725, 0.875, 1.19, 1.255, back + 0.02, 1.16, "black")
    for i, (z0, z1) in enumerate(panes):
        if i < len(panes) - 1:
            side += m.box(0.787, 0.807, 1.255, top, z0, z1, "glass", mat="glass")
        else:       # the front one follows the windscreen pillar
            side += m.prism([(z0, 1.255), (1.03, 1.255), (roof_to - 0.075, top), (z0, top)], 0.787, 0.807,
                            "glass", axis="x", mat="glass")
    t.add(m.both_sides(side))
    t.add(m.prism([(1.17, 1.225), (roof_to + 0.035, top + 0.005), (roof_to, top - 0.02), (1.135, 1.205)],
                  -0.712, 0.712, "glass", axis="x", mat="glass"))
    # the back wall of the cab and its window
    t.add(m.box(-0.76, 0.76, 1.20, 1.36, back, back + 0.06, sw))
    t.add(m.box(-0.74, 0.74, 1.36, 1.66, back + 0.02, back + 0.035, "glass", mat="glass"))
    t.add(m.box(-0.76, 0.76, 1.66, 1.75, back, back + 0.06, sw))
    t.add(m.both_sides(m.box(0.70, 0.76, 1.355, 1.665, back, back + 0.06, sw)))

    t.add(m.box(-0.78, 0.78, 1.21, 1.33, 0.86, 1.08, "charcoal"))
    t.add(steering(-0.42, 1.40, 0.72, 0.17, 0.26))


def _seats(t, z, xs):
    for x in xs:
        back = [(z - 0.09, 1.20), (z + 0.11, 1.20), (z + 0.05, 1.56), (z - 0.08, 1.58)]
        t.add(m.prism(back, x - 0.21, x + 0.21, "seat", axis="x"))
        t.add(m.prism([(z - 0.12, 1.58), (z + 0.01, 1.58), (z - 0.01, 1.68), (z - 0.11, 1.68)], x - 0.11,
                      x + 0.11, "seat", axis="x"))


def _bed(t, sw, front):
    """The load bed from the tail to `front`, open on top."""
    side = [(TAIL + 0.02, 0.56)] + arch(REAR, WR, 0.46, 0.56) + [(front, 0.56), (front, 1.20), (TAIL + 0.02, 1.20)]
    panel = m.prism(side, 0.825, HALF, sw, axis="x", bevel=0.025)
    t.add(m.both_sides(panel))
    t.add(m.box(-0.84, 0.84, 0.76, 0.81, TAIL + 0.05, front - 0.025, "charcoal"))        # floor
    t.add(m.box(-0.825, 0.825, 0.74, 1.20, front - 0.05, front, sw))             # front wall
    t.add(m.box(-0.825, 0.825, 0.62, 1.20, TAIL, TAIL + 0.07, sw, bevel=0.02))   # tailgate
    t.add(m.box(-0.14, 0.14, 1.04, 1.10, TAIL - 0.025, TAIL + 0.03, "black"))
    t.add(m.box(-0.23, 0.23, 0.76, 0.88, TAIL - 0.022, TAIL + 0.02, "sign_white"))
    tail = m.box(0.765, 0.93, 0.90, 1.17, TAIL - 0.028, TAIL + 0.102, "lamp_red", bevel=0.015)
    tail += m.box(0.765, 0.93, 0.80, 0.89, TAIL - 0.024, TAIL + 0.102, "lamp_amber")
    t.add(m.both_sides(tail))
    t.add(m.box(-0.88, 0.88, 0.45, 0.58, TAIL - 0.05, TAIL + 0.14, "charcoal", bevel=0.03))  # step bumper
    # dark wells, so you cannot see through under the arches
    for zc in (REAR, FRONT):
        t.add(m.box(-0.66, 0.66, 0.42, 0.755, zc - 0.43, zc + 0.43, "black"))
    t.add(m.box(-0.45, 0.45, 0.40, 0.58, TAIL + 0.2, 2.40, "black"))              # chassis


def _mirrors(t, sw):
    mirror = m.box(0.80, 1.00, 1.225, 1.265, 0.985, 1.015, "charcoal")
    mirror += m.box(0.95, 1.075, 1.20, 1.43, 0.95, 1.05, sw, bevel=0.035)
    mirror += m.box(0.965, 1.06, 1.22, 1.41, 0.928, 0.958, "galv")
    t.part("mirror_right", (-0.88, 1.29, 1.02), m.mirror_x(mirror))
    t.part("mirror_left", (0.88, 1.29, 1.02), mirror)


def _handles(t, at):
    for z in at:
        t.add(m.box(0.885, 0.925, 1.07, 1.11, z, z + 0.17, "charcoal"))
        t.add(m.box(-0.925, -0.885, 1.07, 1.11, z, z + 0.17, "charcoal"))


def single_cab():
    t = m.Thing("veh_bakkie_singlecab_a", smooth_angle=55, ao_reach=0.45, ao_strength=0.30)
    back = -0.20
    _front(t, "blue", back, [(-0.08, 1.05)])
    _cab(t, "blue", back, 0.66, [(back + 0.13, 1.03)])
    _seats(t, 0.05, (-0.42, 0.40))
    _bed(t, "blue", back - 0.04)
    # the rail behind the cab that keeps the load off the window
    guard = m.tube((0.78, 1.18, -0.31), (0.78, 1.80, -0.31), 0.028, "black", segments=5)
    t.add(m.both_sides(guard))
    for y in (1.80, 1.58):
        t.add(m.tube((-0.79, y, -0.31), (0.79, y, -0.31), 0.026, "black", segments=5))
    for x in (-0.26, 0.26):
        t.add(m.bar((x, 1.19, -0.31), (x, 1.80, -0.31), 0.018, "black"))
    # a strip of black rubbing moulding and tie hooks along the drop sides
    rub = m.box(0.89, 0.928, 0.93, 0.98, TAIL + 0.14, -0.33, "black")
    for z in (-2.15, -1.36, -0.60):
        rub += m.box(0.89, 0.93, 1.08, 1.14, z - 0.05, z + 0.05, "galv")
    t.add(m.both_sides(rub))
    _handles(t, (0.05,))
    four_wheels(t, 0.775, FRONT, REAR, WR, half=0.13, hub="steel", n=12)
    _mirrors(t, "blue")
    return t.settle().scale(SIZE)


def double_cab():
    t = m.Thing("veh_bakkie_doublecab_a", smooth_angle=55, ao_reach=0.45, ao_strength=0.30)
    back, sw = -0.80, "galv"
    _front(t, sw, back, [(-0.68, 0.22), (0.24, 1.05)])
    _cab(t, sw, back, 0.64, [(back + 0.13, 0.17), (0.29, 1.03)])
    _seats(t, 0.25, (-0.42, 0.40))
    _seats(t, -0.58, (-0.50, 0.0, 0.50))
    _bed(t, sw, back - 0.04)

    # the canopy: a moulded shell over the bed with dark windows
    shell = [(TAIL + 0.01, 1.19), (back - 0.06, 1.19), (back - 0.06, 1.80), (back - 0.22, 1.93),
             (-2.385, 1.91), (-2.535, 1.76), (TAIL + 0.01, 1.30)]
    pane = [(-2.375, 1.36), (-1.00, 1.36), (-1.00, 1.70), (-1.10, 1.78), (-2.285, 1.76), (-2.415, 1.62)]
    t.add(rounded(shell, 0.885, 0.09, sw, paint=dict(regions=[("navy", [pane]),
                                                               ("galv_dark", [m.rect(-1.74, 1.362, -1.70, 1.77)])])))
    t.add(m.box(-0.92, 0.92, 1.16, 1.23, TAIL - 0.025, back + 0.0, "black"))
    t.add(m.prism([(-2.613, 1.33), (-2.590, 1.33), (-2.540, 1.70), (-2.563, 1.70)], -0.64, 0.64, "navy", axis="x"))
    t.add(m.box(-0.12, 0.12, 1.25, 1.30, -2.635, -2.585, "black"))
    # a step under the doors
    step = m.box(0.86, 0.99, 0.41, 0.475, -0.86, 1.20, "charcoal", bevel=0.015)
    for z in (-0.60, 0.90):
        step += m.box(0.40, 0.90, 0.435, 0.455, z, z + 0.08, "black") + m.box(0.74, 0.80, 0.44, 0.56, z + 0.01, z + 0.07, "black")
    t.add(m.both_sides(step))
    _handles(t, (-0.60, 0.33))
    four_wheels(t, 0.775, FRONT, REAR, WR, half=0.13, hub="galv", n=12)
    _mirrors(t, sw)
    return t.settle().scale(SIZE)


THINGS = {"veh_bakkie_singlecab_a": single_cab, "veh_bakkie_doublecab_a": double_cab}
