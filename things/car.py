"""A small hatchback, a sedan, a family SUV, the city bus and the school bus. Our own plain faces: no maker's grille,
no badge, blank plates. The driver sits on the right (-x); the buses let people in on the left (+x)."""
import math

from kit import mesh as m
from kit import shopletters
from things.veh import arch, axle, dark_arch, four_wheels, lip, road_wheel, rounded, steering


def _seam(z0, y0, z1, y1, t=0.016, sw="black"):
    if abs(z1 - z0) < 1e-6:
        return (sw, [m.rect(z0 - t / 2, y0, z0 + t / 2, y1)])
    return (sw, [m.rect(z0, y0 - t / 2, z1, y0 + t / 2)])


def _seat(x, y, z, w=0.20, high=0.36, head=True, sw="seat"):
    out = m.prism([(z - 0.09, y), (z + 0.10, y), (z + 0.04, y + high), (z - 0.09, y + high + 0.02)], x - w, x + w, sw, axis="x")
    if head:
        a = y + high + 0.02
        out += m.prism([(z - 0.12, a), (z, a), (z - 0.02, a + 0.10), (z - 0.11, a + 0.10)], x - w / 2, x + w / 2, sw, axis="x")
    return out


def _mirrors(t, x, y, z, sw, s=1.0):
    arm = m.box(x - 0.03, x + 0.07 * s, y - 0.02, y + 0.02, z - 0.02, z + 0.02, "charcoal")
    arm += m.box(x + 0.04 * s, x + 0.17 * s, y - 0.06 * s, y + 0.09 * s, z - 0.05 * s, z + 0.05 * s, sw, bevel=0.03)
    arm += m.box(x + 0.055 * s, x + 0.155 * s, y - 0.04 * s, y + 0.07 * s, z - 0.05 * s - 0.022, z - 0.04 * s, "galv")
    t.part("mirror_right", (-x, y, z), m.mirror_x(arm))
    t.part("mirror_left", (x, y, z), arm)


def _shell(t, sw, profile, half, belt, front, rear, wr, ar, paint, roll=0.07):
    """The body up to the belt, its dark arches, the dark deck under the glass, and the wells."""
    body = rounded(profile, half, roll, sw, paint=dict(regions=paint))
    for zc in (rear, front):
        dark_arch(body, zc, wr, ar)
    m.recolour(body, "interior", lambda f, n, c: n[1] > 0.95 and abs(c[1] - belt) < 0.004)
    t.add(body)
    for zc in (rear, front):
        t.add(m.box(-half + 0.26, half - 0.26, wr, wr + ar - 0.03, zc - ar + 0.03, zc + ar - 0.03, "black"))


# ---------------------------------------------------------------- the small hatchback
def hatch():
    t = m.Thing("veh_car_hatch_a", smooth_angle=50, ao_reach=0.4, ao_strength=0.30)
    sw, half, wr, ar, front, rear, belt, top = "sky", 0.82, 0.305, 0.375, 1.19, -1.31, 0.94, 1.375
    profile = [(-1.83, 0.31)] + arch(rear, wr, ar, 0.31) + arch(front, wr, ar, 0.31) + [
        (1.76, 0.31), (1.87, 0.41), (1.88, 0.60), (1.79, 0.735), (1.55, 0.81), (1.06, 0.915), (0.94, belt),
        (-1.74, belt), (-1.87, 0.87), (-1.90, 0.76), (-1.90, 0.42)]
    doors = [_seam(0.76, 0.43, 0.76, 0.85), _seam(-0.30, 0.40, -0.30, 0.85), _seam(-0.29, 0.40, 0.74, 0.40),
             _seam(-0.90, 0.68, -0.90, 0.85), _seam(-0.82, 0.40, -0.31, 0.40)]
    _shell(t, sw, profile, half, belt, front, rear, wr, ar, doors)
    # a short round roof that ends well before the tail
    t.add(rounded([(-1.27, 1.335), (0.36, 1.335), (0.30, 1.40), (0.10, 1.462), (-0.30, 1.48), (-0.85, 1.465), (-1.20, 1.425), (-1.30, 1.39)],
                  0.745, 0.028, sw, steps=2))

    side = m.prism([(1.03, belt - 0.01), (0.89, belt - 0.01), (0.19, top), (0.33, top)], 0.64, 0.745, sw, axis="x")
    side += m.prism([(-1.80, belt - 0.01), (-1.05, belt - 0.01), (-0.94, top), (-1.30, top)], 0.64, 0.745, sw, axis="x")
    side += m.box(0.655, 0.768, belt - 0.01, top - 0.025, -0.36, -0.25, "black")
    side += m.box(0.61, 0.775, belt - 0.035, belt + 0.035, -1.08, 0.91, "black")
    side += m.prism([(-0.25, belt + 0.03), (0.85, belt + 0.03), (0.22, top), (-0.25, top)], 0.690, 0.710, "glass", axis="x", mat="glass")
    side += m.prism([(-1.05, belt + 0.03), (-0.36, belt + 0.03), (-0.36, top), (-0.95, top)], 0.690, 0.710, "glass", axis="x", mat="glass")
    t.add(m.both_sides(side))
    t.add(m.prism([(0.995, belt), (0.31, top + 0.005), (0.275, top - 0.015), (0.96, belt - 0.02)], -0.645, 0.645, "glass", axis="x", mat="glass"))
    for x in (-0.50, 0.08):
        t.add(m.tube((x, 0.955, 0.990), (x + 0.38, 1.07, 0.835), 0.011, "black", segments=4))
    # the sloping hatch: a big window, its rubber below, a small lip above, a wiper
    t.add(m.prism([(-1.755, belt), (-1.29, top + 0.005), (-1.265, top - 0.015), (-1.73, belt - 0.02)], -0.645, 0.645, "glass", axis="x", mat="glass"))
    t.add(m.prism([(-1.79, belt - 0.02), (-1.74, belt + 0.035), (-1.71, belt + 0.02), (-1.72, belt - 0.02)], -0.65, 0.65, "black", axis="x"))
    t.add(m.prism([(-1.44, 1.395), (-1.42, 1.375), (-1.20, 1.385), (-1.18, 1.43), (-1.30, 1.425)], -0.66, 0.66, sw, axis="x"))
    t.add(m.tube((0.0, 0.965, -1.745), (0.30, 1.13, -1.565), 0.011, "black", segments=4))

    # the face: almond lamps, a low black mouth, a plate
    lamp = [(0.38, 0.585), (0.70, 0.56), (0.765, 0.655), (0.70, 0.725), (0.42, 0.685)]
    nose = m.prism(lamp, 1.80, 1.902, "black", axis="z")
    nose += m.prism(m._inset(lamp, 0.022), 1.85, 1.926, "lamp_white", axis="z", bevel=0.010)
    nose += m.box(0.60, 0.74, 0.39, 0.46, 1.80, 1.915, "lamp_amber", bevel=0.015)
    t.add(m.both_sides(nose))
    t.add(m.prism([(-0.46, 0.36), (0.46, 0.36), (0.54, 0.47), (0.48, 0.54), (-0.48, 0.54), (-0.54, 0.47)], 1.80, 1.905, "black", axis="z"))
    t.add(m.box(-0.44, 0.44, 0.40, 0.425, 1.88, 1.928, "charcoal"))
    t.add(m.box(-0.22, 0.22, 0.455, 0.565, 1.86, 1.930, "sign_white"))
    t.add(m.box(-0.30, 0.30, 0.625, 0.655, 1.80, 1.902, "charcoal"))
    # behind: lamps on the corners, plate, bumper
    tail = m.prism([(0.54, 0.66), (0.79, 0.64), (0.79, 0.85), (0.60, 0.84)], -1.935, -1.80, "lamp_red", axis="z")
    tail += m.box(0.62, 0.775, 0.565, 0.635, -1.93, -1.80, "lamp_amber")
    t.add(m.both_sides(tail))
    t.add(m.box(-0.79, 0.79, 0.33, 0.53, -1.945, -1.75, "charcoal", bevel=0.045))
    t.add(m.box(-0.23, 0.23, 0.63, 0.74, -1.925, -1.88, "sign_white"))
    t.add(m.box(-0.10, 0.10, 0.79, 0.83, -1.92, -1.86, "charcoal"))

    handles = m.box(0.80, 0.848, 0.77, 0.805, -0.20, -0.06, "charcoal") + m.box(0.80, 0.848, 0.77, 0.805, -0.84, -0.70, "charcoal")
    t.add(m.both_sides(handles))
    t.add(m.box(-0.66, 0.66, belt - 0.01, belt + 0.09, 0.62, 0.82, "charcoal"))
    t.add(steering(-0.36, 1.09, 0.48, 0.16, 0.25))
    for x in (-0.36, 0.36):
        t.add(_seat(x, belt - 0.01, -0.10, high=0.24))
    t.add(_seat(0.0, belt - 0.01, -0.88, w=0.55, high=0.22, head=False))
    four_wheels(t, 0.725, front, rear, wr, half=0.088, hub="galv")
    _mirrors(t, 0.765, 0.985, 0.70, sw)
    return t.settle()


# ---------------------------------------------------------------- the sedan
def sedan():
    """Three boxes: a long bonnet, a cabin with four doors, a boot. In the table it stands with the fleet."""
    t = m.Thing("veh_car_sedan_a", smooth_angle=50, ao_reach=0.45, ao_strength=0.30)
    sw, half, wr, ar, front, rear, belt, top = "purple", 0.86, 0.315, 0.390, 1.40, -1.34, 0.94, 1.36
    profile = [(-2.20, 0.32)] + arch(rear, wr, ar, 0.32) + arch(front, wr, ar, 0.32) + [
        (2.20, 0.32), (2.30, 0.42), (2.31, 0.64), (2.23, 0.755), (2.00, 0.81), (1.18, 0.915), (1.06, belt),
        (-1.42, belt), (-1.56, 0.955), (-2.20, 0.935), (-2.30, 0.86), (-2.32, 0.70), (-2.31, 0.42)]
    doors = [_seam(0.90, 0.43, 0.90, 0.86), _seam(-0.12, 0.41, -0.12, 0.86), _seam(-0.11, 0.41, 0.89, 0.41),
             _seam(-0.94, 0.70, -0.94, 0.86), _seam(-0.84, 0.41, -0.13, 0.41)]
    _shell(t, sw, profile, half, belt, front, rear, wr, ar, doors)
    t.add(rounded([(-0.96, 1.315), (0.44, 1.315), (0.38, 1.38), (0.15, 1.44), (-0.25, 1.46), (-0.70, 1.445), (-0.98, 1.385)],
                  0.745, 0.028, sw, steps=2))
    side = m.prism([(1.15, belt - 0.01), (1.01, belt - 0.01), (0.275, top), (0.415, top)], 0.64, 0.745, sw, axis="x")
    side += m.prism([(-1.52, belt - 0.01), (-1.12, belt - 0.01), (-0.80, top), (-0.99, top)], 0.64, 0.745, sw, axis="x")
    side += m.box(0.655, 0.768, belt - 0.01, top - 0.025, -0.18, -0.07, "black")
    side += m.box(0.61, 0.775, belt - 0.035, belt + 0.03, -1.14, 1.03, "black")
    side += m.prism([(-0.07, belt + 0.02), (0.98, belt + 0.02), (0.30, top), (-0.07, top)], 0.690, 0.710, "glass", axis="x", mat="glass")
    side += m.prism([(-1.11, belt + 0.02), (-0.18, belt + 0.02), (-0.18, top), (-0.81, top)], 0.690, 0.710, "glass", axis="x", mat="glass")
    t.add(m.both_sides(side))
    t.add(m.prism([(1.115, belt), (0.39, top + 0.005), (0.355, top - 0.015), (1.08, belt - 0.02)], -0.645, 0.645, "glass", axis="x", mat="glass"))
    t.add(m.prism([(-1.485, belt), (-0.975, top + 0.005), (-0.945, top - 0.015), (-1.455, belt - 0.02)], -0.645, 0.645, "glass", axis="x", mat="glass"))
    for x in (-0.52, 0.08):
        t.add(m.tube((x, 0.955, 1.110), (x + 0.38, 1.07, 0.920), 0.011, "black", segments=4))
    # the face: oblong lamps with the indicator beside them, a wide mouth with two bars
    nose = m.box(0.42, 0.80, 0.555, 0.725, 2.22, 2.325, "black", bevel=0.012)
    nose += m.box(0.44, 0.665, 0.572, 0.708, 2.28, 2.352, "lamp_white", bevel=0.012)
    nose += m.box(0.675, 0.835, 0.572, 0.708, 2.18, 2.350, "lamp_amber", bevel=0.012)
    nose += m.box(0.52, 0.66, 0.375, 0.445, 2.28, 2.385, "lamp_white", bevel=0.012)
    t.add(m.both_sides(nose))
    t.add(m.box(-0.40, 0.40, 0.565, 0.715, 2.22, 2.325, "black", bevel=0.012))
    for y in (0.598, 0.655):
        t.add(m.box(-0.38, 0.38, y, y + 0.024, 2.30, 2.350, "galv"))
    t.add(m.box(-0.87, 0.87, 0.31, 0.51, 2.10, 2.365, "charcoal", bevel=0.045))
    t.add(m.box(-0.23, 0.23, 0.365, 0.470, 2.30, 2.390, "sign_white"))
    # behind: broad lamps, the lid of the boot, plate and bumper
    tail = m.box(0.44, 0.70, 0.66, 0.83, -2.345, -2.24, "lamp_red", bevel=0.012)
    tail += m.box(0.70, 0.835, 0.66, 0.83, -2.345, -2.20, "lamp_amber", bevel=0.012)
    t.add(m.both_sides(tail))
    t.add(m.box(-0.87, 0.87, 0.31, 0.53, -2.375, -2.10, "charcoal", bevel=0.045))
    t.add(m.box(-0.24, 0.24, 0.665, 0.780, -2.342, -2.28, "sign_white"), m.box(-0.12, 0.12, 0.815, 0.850, -2.342, -2.27, "galv"))
    t.add(m.both_sides(m.box(0.665, 0.679, 0.945, 0.957, -2.18, -1.60, "charcoal")), m.box(-0.67, 0.67, 0.945, 0.957, -1.612, -1.598, "charcoal"))
    t.add(m.tube((-0.55, 0.36, -2.30), (-0.55, 0.36, -2.42), 0.028, "steel", segments=7))
    handles = m.box(0.84, 0.888, 0.77, 0.805, -0.02, 0.12, "charcoal") + m.box(0.84, 0.888, 0.77, 0.805, -0.88, -0.74, "charcoal")
    t.add(m.both_sides(handles))
    t.add(m.box(-0.66, 0.66, belt - 0.01, belt + 0.09, 0.74, 0.94, "charcoal"))
    t.add(steering(-0.38, 1.09, 0.60, 0.16, 0.25))
    for x in (-0.38, 0.38):
        t.add(_seat(x, belt - 0.01, 0.04, high=0.23))
    t.add(_seat(0.0, belt - 0.01, -0.80, w=0.56, high=0.22, head=False))
    t.add(axle(0.76, wr, front), axle(0.76, wr, rear))
    for s in (1, -1):
        for z in (front, rear):
            t.add(road_wheel(s * 0.76, z, wr, half=0.092, hub="galv"))
    arm = m.box(0.735, 0.90, 0.965, 1.005, 0.78, 0.82, "charcoal") + m.box(0.86, 1.02, 0.945, 1.085, 0.75, 0.85, sw, bevel=0.03)
    t.add(m.both_sides(arm + m.box(0.88, 1.00, 0.965, 1.065, 0.728, 0.76, "galv")))
    return t.settle()


# ---------------------------------------------------------------- the family SUV
def suv():
    t = m.Thing("veh_car_suv_a", smooth_angle=50, ao_reach=0.45, ao_strength=0.30)
    sw, half, wr, ar, front, rear, belt, top = "maroon", 0.92, 0.40, 0.485, 1.42, -1.36, 1.18, 1.635
    profile = [(-2.14, 0.50)] + arch(rear, wr, ar, 0.50) + arch(front, wr, ar, 0.50) + [
        (2.14, 0.50), (2.27, 0.60), (2.28, 0.94), (2.21, 1.065), (1.95, 1.115), (1.32, 1.155), (1.20, belt),
        (-2.14, belt), (-2.26, 1.08), (-2.26, 0.60)]
    doors = [_seam(0.90, 0.72, 0.90, 1.10), _seam(-0.20, 0.70, -0.20, 1.10), _seam(-0.19, 0.70, 0.86, 0.70),
             _seam(-0.90, 0.93, -0.90, 1.10), _seam(-0.76, 0.70, -0.21, 0.70)]
    _shell(t, sw, profile, half, belt, front, rear, wr, ar, doors)
    # dark cladding along the sill and round the arches, as on every one of them
    t.add(m.both_sides(m.box(half - 0.06, half + 0.03, 0.48, 0.64, rear + ar + 0.01, front - ar - 0.01, "charcoal", bevel=0.02)))
    for zc in (front, rear):
        t.add(lip(zc, wr, ar - 0.005, 0.075, half - 0.06, half + 0.034, a0=11, a1=169, bevel=0.012))
    t.add(rounded([(-2.08, 1.60), (0.665, 1.60), (0.595, 1.66), (0.36, 1.71), (-0.10, 1.73), (-1.85, 1.715), (-2.10, 1.67)],
                  0.845, 0.028, sw, steps=2))
    side = m.prism([(1.30, belt - 0.01), (1.15, belt - 0.01), (0.48, top), (0.62, top)], 0.74, 0.845, sw, axis="x")
    side += m.prism([(-2.16, belt - 0.01), (-1.94, belt - 0.01), (-1.86, top), (-2.04, top)], 0.74, 0.845, sw, axis="x")
    side += m.prism([(-1.42, belt - 0.01), (-1.29, belt - 0.01), (-1.29, top), (-1.38, top)], 0.74, 0.845, sw, axis="x")
    side += m.box(0.755, 0.868, belt - 0.01, top - 0.025, -0.26, -0.14, "black")
    side += m.box(0.71, 0.875, belt - 0.035, belt + 0.035, -1.95, 1.16, "black")
    for pane in ([(-0.14, belt + 0.03), (1.10, belt + 0.03), (0.51, top), (-0.14, top)], m.rect(-1.29, belt + 0.03, -0.26, top),
                 [(-1.93, belt + 0.03), (-1.41, belt + 0.03), (-1.38, top), (-1.86, top)]):
        side += m.prism(pane, 0.790, 0.810, "glass", axis="x", mat="glass")
    t.add(m.both_sides(side))
    t.add(m.prism([(1.265, belt), (0.60, top + 0.005), (0.565, top - 0.015), (1.23, belt - 0.02)], -0.745, 0.745, "glass", axis="x", mat="glass"))
    for x in (-0.55, 0.10):
        t.add(m.tube((x, belt + 0.02, 1.248), (x + 0.42, belt + 0.14, 1.075), 0.012, "black", segments=4))
    t.add(m.prism([(-2.12, belt), (-2.03, top + 0.005), (-2.005, top + 0.005), (-2.095, belt)], -0.745, 0.745, "glass", axis="x", mat="glass"))
    # rails along the roof
    rail = m.path_tube([(0.68, 1.69, 0.02), (0.68, 1.775, -0.12), (0.68, 1.775, -1.62), (0.68, 1.69, -1.76)], 0.022, "galv", sides=4)
    t.add(m.both_sides(rail))

    # the face: slim lamps over an upright black grille with two bars
    lamp = [(0.44, 0.88), (0.82, 0.88), (0.86, 0.98), (0.80, 1.025), (0.44, 1.01)]
    nose = m.prism(lamp, 2.12, 2.304, "black", axis="z")
    nose += m.prism(m._inset(lamp, 0.020), 2.25, 2.328, "lamp_white", axis="z", bevel=0.010)
    nose += m.box(0.66, 0.80, 0.65, 0.72, 2.20, 2.315, "lamp_white", bevel=0.015)
    nose += m.box(0.66, 0.80, 0.75, 0.79, 2.20, 2.306, "lamp_amber")
    t.add(m.both_sides(nose))
    t.add(m.prism([(-0.36, 0.75), (0.36, 0.75), (0.41, 1.01), (-0.41, 1.01)], 2.20, 2.302, "black", axis="z"))
    for y in (0.825, 0.915):
        t.add(m.box(-0.36, 0.36, y, y + 0.028, 2.27, 2.325, "galv"))
    t.add(m.box(-0.90, 0.90, 0.46, 0.63, 2.06, 2.33, "charcoal", bevel=0.045), m.box(-0.40, 0.40, 0.43, 0.50, 2.10, 2.325, "galv", bevel=0.02))
    t.add(m.box(-0.23, 0.23, 0.635, 0.735, 2.24, 2.318, "sign_white"))
    tail = m.prism([(0.62, 0.88), (0.89, 0.88), (0.89, 1.14), (0.80, 1.14), (0.80, 0.98), (0.62, 0.98)], -2.295, -2.14, "lamp_red", axis="z")
    tail += m.box(0.64, 0.86, 0.79, 0.87, -2.29, -2.14, "lamp_amber")
    t.add(m.both_sides(tail))
    t.add(m.box(-0.90, 0.90, 0.46, 0.66, -2.32, -2.08, "charcoal", bevel=0.045))
    t.add(m.box(-0.24, 0.24, 0.78, 0.89, -2.285, -2.24, "sign_white"))
    t.add(m.box(-0.12, 0.12, 1.01, 1.05, -2.29, -2.24, "charcoal"))

    handles = m.box(0.90, 0.948, 1.01, 1.045, -0.10, 0.05, "charcoal") + m.box(0.90, 0.948, 1.01, 1.045, -0.84, -0.69, "charcoal")
    t.add(m.both_sides(handles))
    t.add(m.box(-0.76, 0.76, belt - 0.01, belt + 0.10, 0.90, 1.10, "charcoal"))
    t.add(steering(-0.41, 1.34, 0.76, 0.17, 0.26))
    for x in (-0.41, 0.41):
        t.add(_seat(x, belt - 0.01, 0.08, w=0.21, high=0.27))
    for x in (-0.45, 0.0, 0.45):
        t.add(_seat(x, belt - 0.01, -0.95, w=0.20, high=0.25))
    four_wheels(t, 0.80, front, rear, wr, half=0.115, hub="galv")
    _mirrors(t, 0.865, 1.215, 0.96, "black", s=1.12)
    return t.settle()


# ---------------------------------------------------------------- buses
def _bus_box(t, sw, L, half, wr, ar, front, rear, sill, belt, top, doors, stops, right, left, nose=(), posts="black"):
    """A bus up to its roof: the body with real doorways on the left, the dark deck, posts, panes and folding doors.
    doors: (from, to) along z. stops: where the posts stand. right, left: paint. nose: more corners at the front."""
    def outline(z0, z1):
        out = [(z0 + 0.04, sill)] if z0 <= -L else [(z0, sill)]
        for zc in (rear, front):
            if z0 < zc < z1:
                out += arch(zc, wr, ar, sill)
        out += list(nose) or [(L - 0.10, sill), (L, sill + 0.10), (L, belt - 0.10), (L - 0.04, belt)] if z1 >= L else [(z1, sill), (z1, belt)]
        return out + ([(-L + 0.03, belt), (-L, belt - 0.04), (-L, sill + 0.06)] if z0 <= -L else [(z0, belt)])

    deep = half - 0.22                                          # behind the doors the body starts this far in
    hole = [("charcoal", [m.rect(a - 0.02, sill + 0.06, b + 0.02, belt - 0.06)]) for a, b in doors]
    core = m.prism(outline(-L, L), -half, deep, sw, axis="x", bevel=0.05, paint_lo=dict(regions=right), paint_hi=dict(regions=hole))
    edges = [-L] + [z for d in sorted(doors) for z in d] + [L]
    skins = []
    for a, b in zip(edges[::2], edges[1::2]):
        mine = [(c, rings) for c, rings in left if a < rings[0][0][0] < b]
        skins += m.prism(outline(a, b), deep - 0.07, half, sw, axis="x", bevel=0.05, paint_hi=dict(regions=mine))
    for zc in (rear, front):
        dark_arch(core, zc, wr, ar)
        dark_arch(skins, zc, wr, ar)
        t.add(m.box(-half + 0.38, half - 0.38, wr - 0.02, wr + ar - 0.05, zc - ar + 0.05, zc + ar - 0.05, "black"))
    for body in (core, skins):
        m.recolour(body, "interior", lambda f, n, c: n[1] > 0.95 and abs(c[1] - belt) < 0.01)
    t.add(core, skins)
    for s in (1, -1):
        side = []
        for z in stops:
            w = 0.055
            side += m.box(half - 0.12, half - 0.018, belt - 0.02, top + 0.02, z - w, z + w, posts)
        for a, b in zip(stops, stops[1:]):
            if s > 0 and any(d[0] - 0.01 <= a and b <= d[1] + 0.01 for d in doors):
                continue
            side += m.box(half - 0.10, half - 0.055, belt - 0.01, top + 0.01, a + 0.05, b - 0.05, "glass", mat="glass")
            side += m.box(half - 0.14, half + 0.004, belt - 0.02, belt + 0.03, a + 0.05, b - 0.05, posts)
        t.add(side if s > 0 else m.mirror_x(side))
    for a, b in doors:                                          # two leaves from the step to the top, glass almost all the way
        mid = (a + b) / 2
        t.add(m.box(deep - 0.05, half - 0.015, sill, sill + 0.05, a - 0.02, b + 0.02, "charcoal"), m.box(half - 0.035, half + 0.008, sill - 0.005, sill + 0.055, a + 0.01, b - 0.01, "reflect"))
        t.add(m.box(deep - 0.01, deep + 0.10, sill + 0.04, sill + 0.36, a - 0.01, b + 0.01, "galv_dark"))
        for z0, z1, hand in ((a, mid, mid - 0.12), (mid, b, mid + 0.12)):
            leaf = []
            for q in (z0 + 0.055, z1 - 0.045 if z1 == mid else z1 - 0.055):
                leaf += m.box(half - 0.10, half - 0.045, sill + 0.045, top + 0.015, q - 0.035, q + 0.035, "black")
            for y0, y1 in ((sill + 0.045, sill + 0.15), (belt - 0.03, belt + 0.03), (top - 0.07, top + 0.015)):
                leaf += m.box(half - 0.098, half - 0.047, y0, y1, z0 + 0.03, z1 - 0.03, "black")
            leaf += m.box(half - 0.08, half - 0.065, sill + 0.12, top - 0.04, z0 + 0.05, z1 - 0.05, "glass", mat="glass")
            leaf += m.tube((half - 0.045, belt - 0.02, hand), (half - 0.045, belt + 0.02, hand), 0.02, "black", segments=4)
            t.add(leaf, m.tube((half - 0.028, belt - 0.30, hand), (half - 0.028, belt + 0.30, hand), 0.018, "yellow", segments=6))


def _bus_wheels(t, x, front, rear, wr, half, loose=True):
    if loose:
        four_wheels(t, x, front, rear, wr, half=half, hub="steel", n=12)
    else:
        t.add(axle(x, wr, front, .05), axle(x, wr, rear, .05))
        for s in (1, -1):
            t.add(road_wheel(s * x, front, wr, half=half, hub="steel", n=12), road_wheel(s * x, rear, wr, half=half, hub="steel", n=12))


def bus():
    """Twelve metres, two doors on the left, a sign over the windscreen. White over plain sand, no stripe: no bus company's colours."""
    t = m.Thing("veh_bus_city_a", smooth_angle=45, ao_reach=0.6, ao_strength=0.30)
    half, wr, ar, front, rear, belt, top, sill = 1.25, 0.48, 0.60, 3.45, -2.55, 1.28, 2.62, 0.34
    L = 6.10
    doors = [(4.42, 5.62), (-0.55, 0.85)]                               # on the left: at the front and in the middle
    # the band stops short of the wheel arches: paint must never reach past the panel's own edge
    gap = ar + 0.07
    band = lambda spans: [("sand", [m.rect(a, 0.42, b, 1.10)]) for a, b in spans]
    seams = lambda at: [_seam(z, 0.45, z, 1.07, sw="charcoal") for z in at]
    right = band(((-L + 0.10, rear - gap), (rear + gap, front - gap), (front + gap, L - 0.12)))
    right += seams((-5.2, -4.1, -1.3, 1.6)) + [("charcoal", [m.rect(-5.85, 0.52, -5.35, 0.92)])]
    left = band(((-L + 0.10, rear - gap), (rear + gap, -0.62), (0.92, front - gap), (front + gap, 4.35), (5.69, L - 0.12)))
    left += seams((-5.2, -4.1, -1.3, 1.6))
    stops = [-5.55, -4.15, -2.75, -1.35, -0.55, 0.85, 2.05, 3.25, 4.42, 5.62]
    _bus_box(t, "white", L, half, wr, ar, front, rear, sill, belt, top, doors, stops, right, left)

    # the roof with two hatches and the cooling unit
    t.add(m.prism([(-L + 0.02, top), (L - 0.10, top), (L - 0.12, 2.86), (L - 0.35, 2.97), (-L + 0.20, 2.97), (-L + 0.02, 2.88)],
                  -half + 0.01, half - 0.01, "white", axis="x", bevel=0.09))
    t.add(m.box(-0.75, 0.75, 2.95, 3.12, -3.6, -1.6, "white", bevel=0.05, tone=-0.06))
    for z in (0.6, 3.4):
        t.add(m.box(-0.36, 0.36, 2.95, 3.015, z - 0.36, z + 0.36, "galv", bevel=0.02))
    side = m.box(half - 0.10, half - 0.055, belt - 0.01, top + 0.01, 5.665, L - 0.12, "glass", mat="glass")
    side += m.box(half - 0.12, half - 0.018, belt - 0.01, top + 0.02, -L + 0.02, -5.60, "white")
    t.add(m.both_sides(side))

    # the front: one deep windscreen, the sign above it, lamps low down
    for x in (-1, 1):
        t.add(m.box(*sorted((x * (half - 0.02), x * (half - 0.13))), belt - 0.01, top + 0.02, L - 0.13, L - 0.02, "black"))
    t.add(m.box(-half + 0.12, half - 0.12, belt - 0.01, 2.41, L - 0.09, L - 0.05, "glass", mat="glass"))
    name = [("lamp_amber", r) for r in shopletters.word("TOWN", 0.0, 2.565, 0.23, stroke=0.21, gap=0.16)]
    t.add(m.prism(m.rect(-half + 0.12, 2.40, half - 0.12, 2.75), L - 0.40, L - 0.03, "black", axis="z", paint_hi=dict(regions=name)))
    for x in (-0.75, 0.15):
        t.add(m.tube((x, 1.27, L - 0.042), (x + 0.62, 1.72, L - 0.042), 0.016, "black", segments=4))
    lamps = m.box(0.70, 1.14, 0.66, 0.90, L - 0.05, L + 0.035, "black", bevel=0.03)
    for x in (0.82, 1.02):
        lamps += m.lathe([(0.0, 0.0), (0.085, 0.0), (0.075, 0.035), (0.0, 0.04)], 8, "lamp_white", at=(x, 0.78, L + 0.025), axis="z")
    lamps += m.box(0.90, 1.12, 0.94, 1.01, L - 0.05, L + 0.03, "lamp_amber", bevel=0.015)
    t.add(m.both_sides(lamps))
    t.add(m.box(-half - 0.025, half + 0.025, 0.31, 0.56, L - 0.12, L + 0.05, "charcoal", bevel=0.03))
    t.add(m.box(-0.26, 0.26, 0.60, 0.72, L - 0.02, L + 0.022, "sign_white"))
    t.add(m.box(-0.52, 0.52, 0.80, 0.98, L - 0.02, L + 0.022, "sand"))

    # the back: a high window, the engine's grille, lamps in a column
    t.add(m.box(-half + 0.11, half - 0.11, belt - 0.01, 1.62, -L + 0.02, -L + 0.12, "white"))
    t.add(m.box(-half + 0.11, half - 0.11, 1.61, top + 0.02, -L + 0.05, -L + 0.09, "glass", mat="glass"))
    t.add(m.box(-0.80, 0.80, 0.56, 1.06, -L - 0.024, -L + 0.02, "charcoal"))
    for y in (0.66, 0.80, 0.94):
        t.add(m.box(-0.74, 0.74, y, y + 0.045, -L - 0.050, -L, "black"))
    tail = []
    for y0, y1, lamp in ((0.60, 0.82, "lamp_red"), (0.84, 0.98, "lamp_amber"), (1.00, 1.14, "lamp_red")):
        tail += m.box(0.98, 1.16, y0, y1, -L - 0.035, -L + 0.02, lamp)
    t.add(m.both_sides(tail))
    t.add(m.box(-half - 0.025, half + 0.025, 0.31, 0.50, -L - 0.05, -L + 0.10, "charcoal", bevel=0.03))
    t.add(m.box(-0.26, 0.26, 1.13, 1.25, -L - 0.022, -L + 0.02, "sign_white"))

    # inside: the driver's corner on the right, rows of seats with an aisle, yellow poles
    t.add(m.box(-1.10, 0.20, belt - 0.01, 1.42, 5.35, 5.72, "charcoal", bevel=0.02))
    t.add(steering(-0.68, 1.60, 5.16, 0.24, 0.42))
    t.add(_seat(-0.68, belt - 0.01, 4.62, w=0.24, high=0.62))
    t.add(m.box(-1.10, -0.30, belt - 0.01, 2.10, 4.25, 4.30, "charcoal"))
    for z in (-5.3, -4.4, -3.5, -2.6, -1.7, 1.35, 2.25, 3.15):
        for x in (-0.72, 0.72):
            t.add(_seat(x, belt - 0.01, z, w=0.40, high=0.46, head=False, sw="blue"))
    for z in (-0.55, 0.40):
        t.add(_seat(-0.72, belt - 0.01, z, w=0.40, high=0.46, head=False, sw="blue"))
    for z in (-0.68, 0.98, 4.30):
        t.add(m.tube((0.42, belt - 0.01, z), (0.42, top + 0.01, z), 0.025, "yellow", segments=5))
    _bus_wheels(t, 1.09, front, rear, wr, 0.145)
    arm = m.path_tube([(1.14, 2.50, L - 0.10), (1.32, 2.52, L + 0.02), (1.36, 2.34, L + 0.02)], 0.022, "black", sides=4)
    arm += m.box(1.26, 1.48, 1.98, 2.38, L - 0.08, L + 0.05, "black", bevel=0.035)
    arm += m.box(1.285, 1.455, 2.01, 2.35, L - 0.102, L - 0.06, "galv")
    t.part("mirror_right", (-1.18, 2.50, L - 0.10), m.mirror_x(arm))
    t.part("mirror_left", (1.18, 2.50, L - 0.10), arm)
    return t.settle()


def school_bus():
    """The flat-fronted bus that brings children to school here, often an older one: cream with a blue band, one door at the front
    left, sliding windows, bags on the roof, a ladder and the emergency door behind."""
    t = m.Thing("veh_bus_school_a", smooth_angle=45, ao_reach=0.5, ao_strength=0.30)
    L, half, wr, ar, front, rear, sill, belt, top = 4.08, 1.20, 0.46, 0.56, 2.30, -2.15, 0.40, 1.36, 2.32
    door, sw = (3.00, 3.80), "cream"
    gap = ar + 0.09
    nose = [(L - 0.10, sill), (L - 0.02, sill + 0.10), (L, 0.90), (L - 0.02, belt - 0.06), (L - 0.06, belt)]
    band = lambda spans: [("blue", [m.rect(a, 1.09, b, 1.25)]) for a, b in spans]
    seams = [_seam(z, 0.47, z, 1.04, sw="galv_dark") for z in (-3.0, -0.95, 1.25)]
    hatchway = [_seam(-0.45, 0.50, 0.75, 0.50, sw="galv_dark"), _seam(-0.45, 0.88, 0.75, 0.88, sw="galv_dark")]
    right = band(((-L + 0.10, L - 0.12),)) + seams
    left = band(((-L + 0.10, 2.93), (3.87, L - 0.12))) + seams + hatchway
    stops = [-3.94, -3.06, -2.18, -1.30, -0.42, 0.46, 1.34, 2.22, 3.00, 3.80]
    _bus_box(t, sw, L, half, wr, ar, front, rear, sill, belt, top, [door], stops, right, left, nose=nose, posts=sw)
    # every window slides: a dark bar down the middle, a black frame above
    for s in (1, -1):
        side = []
        for a, b in zip(stops, stops[1:]):
            if s < 0 or a < door[0] - 0.01:
                q = (a + b) / 2
                side += m.box(half - 0.115, half - 0.035, belt + 0.01, top + 0.01, q - 0.018, q + 0.018, "charcoal")
        side += m.box(half - 0.125, half - 0.02, belt - 0.02, top + 0.02, -L + 0.02, stops[0] + 0.02, sw)
        t.add(side if s > 0 else m.mirror_x(side))
    t.add(rounded([(-L + 0.02, top - 0.01), (L - 0.13, top - 0.01), (L - 0.13, top + 0.30), (L - 0.22, 2.74), (L - 0.50, 2.80), (-L + 0.30, 2.80), (-L + 0.02, 2.70)],
                  half - 0.005, 0.13, sw, steps=3))

    # the flat front: two big panes leaning a little, the board above, round lamps in dark plates, a wide low grille
    lean = lambda y: L - 0.065 - 0.09 * (y - belt) / (top - belt)
    for s in (1, -1):
        t.add(m.prism([(lean(belt), belt - 0.01), (lean(top), top + 0.01), (lean(top) - 0.10, top + 0.01), (lean(belt) - 0.10, belt - 0.01)],
                      *sorted((s * (half - 0.02), s * (half - 0.14))), sw, axis="x"))
        t.add(m.prism([(lean(belt) - 0.03, belt - 0.01), (lean(top) - 0.03, top + 0.01), (lean(top) - 0.05, top + 0.01), (lean(belt) - 0.05, belt - 0.01)],
                      *sorted((s * 0.025, s * (half - 0.13))), "glass", axis="x", mat="glass"))
        t.add(m.box(half - 0.10, half - 0.055, belt - 0.01, top + 0.01, 3.84, L - 0.17, "glass", mat="glass") if s > 0 else
              m.mirror_x(m.box(half - 0.10, half - 0.055, belt - 0.01, top + 0.01, 3.84, L - 0.17, "glass", mat="glass")))
    t.add(m.prism([(lean(belt), belt - 0.01), (lean(top), top + 0.01), (lean(top) - 0.07, top + 0.01), (lean(belt) - 0.07, belt - 0.01)], -0.035, 0.035, "black", axis="x"))
    t.add(m.box(-half + 0.13, half - 0.13, belt - 0.02, belt + 0.035, L - 0.15, L - 0.045, "black"))
    for x in (-0.80, 0.18):
        t.add(m.tube((x, belt + 0.02, lean(belt) - 0.02), (x + 0.55, belt + 0.34, lean(belt + 0.34) - 0.02), 0.014, "black", segments=4))
    board = [("sign_white", r) for r in shopletters.word("SCHOOL", 0.0, 2.505, 0.17, stroke=0.21, gap=0.18)]
    t.add(m.prism(m.rect(-0.72, 2.385, 0.72, 2.625), L - 0.40, L - 0.105, "navy", axis="z", paint_hi=dict(regions=board)))
    lamps = m.box(0.66, 1.10, 0.68, 0.96, L - 0.10, L + 0.02, "charcoal", bevel=0.03)
    lamps += m.lathe([(0.0, 0.0), (0.105, 0.0), (0.095, 0.035), (0.0, 0.05)], 10, "lamp_white", at=(0.80, 0.82, L + 0.012), axis="z")
    lamps += m.lathe([(0.0, 0.0), (0.060, 0.0), (0.055, 0.030), (0.0, 0.04)], 8, "lamp_amber", at=(1.00, 0.82, L + 0.012), axis="z")
    t.add(m.both_sides(lamps))
    t.add(m.box(-0.54, 0.54, 0.70, 0.94, L - 0.10, L + 0.02, "charcoal", bevel=0.02), m.box(-0.90, 0.90, 1.09, 1.25, L - 0.10, L + 0.008, "blue"))
    for y in (0.735, 0.80, 0.865):
        t.add(m.box(-0.50, 0.50, y, y + 0.034, L, L + 0.044, "galv"))
    t.add(m.box(-half - 0.01, half + 0.01, 0.34, 0.60, L - 0.14, L + 0.09, "galv_dark", bevel=0.04), m.box(-0.26, 0.26, 0.42, 0.53, L, L + 0.112, "sign_white"))

    # behind: the emergency door in the middle, a window each side, lamps, a ladder to the roof
    t.add(m.both_sides(m.box(0.44, half - 0.11, belt - 0.02, 1.52, -L + 0.02, -L + 0.10, sw)), m.both_sides(m.box(0.43, half - 0.11, 1.51, top + 0.02, -L + 0.045, -L + 0.065, "glass", mat="glass")))
    t.add(m.both_sides(m.box(0.36, 0.44, belt - 0.02, top + 0.02, -L + 0.015, -L + 0.11, "red")), m.box(-0.38, 0.38, belt - 0.02, 1.54, -L + 0.018, -L + 0.10, "red"), m.box(-0.38, 0.38, 2.24, top + 0.02, -L + 0.018, -L + 0.10, "red"))
    t.add(m.box(-0.37, 0.37, 1.53, 2.25, -L + 0.045, -L + 0.065, "glass", mat="glass"), m.box(-0.44, 0.44, 0.56, belt - 0.015, -L - 0.022, -L + 0.05, "red", bevel=0.012), m.box(-0.36, -0.12, 1.14, 1.18, -L - 0.055, -L, "steel"))
    tail = []
    for y0, y1, lamp in ((0.64, 0.82, "lamp_red"), (0.84, 0.96, "lamp_amber"), (0.98, 1.06, "lamp_white")):
        tail += m.box(0.92, 1.08, y0, y1, -L - 0.03, -L + 0.02, lamp, bevel=0.012)
    t.add(m.both_sides(tail), m.box(-half - 0.01, half + 0.01, 0.34, 0.54, -L - 0.09, -L + 0.12, "galv_dark", bevel=0.04), m.box(0.52, 0.86, 0.64, 0.76, -L - 0.022, -L + 0.02, "sign_white"))
    for x in (-0.86, -0.58):
        t.add(m.path_tube([(x, 0.60, -L + 0.01), (x, 0.62, -L - 0.07), (x, 2.80, -L - 0.07), (x, 2.90, -L + 0.12), (x, 2.90, -3.4)], 0.018, "steel", sides=6, up=(1, 0, 0)))
    for i in range(7):
        t.add(m.tube((-0.86, 0.80 + 0.31 * i, -L - 0.07), (-0.58, 0.80 + 0.31 * i, -L - 0.07), 0.014, "steel", segments=5))
    # the rack and what is tied on it
    for s in (1, -1):
        t.add(m.tube((s * 0.86, 2.90, -3.75), (s * 0.86, 2.90, 0.95), 0.020, "steel", segments=6))
    for i in range(6):
        z = -3.75 + 0.94 * i
        t.add(m.tube((-0.86, 2.90, z), (0.86, 2.90, z), 0.018, "steel", segments=5), m.both_sides(m.tube((0.86, 2.76, z), (0.86, 2.90, z), 0.018, "steel", segments=5)))

    # inside
    t.add(m.box(-1.06, 0.15, belt - 0.01, 1.50, 3.42, 3.78, "charcoal", bevel=0.02), steering(-0.62, 1.66, 3.24, 0.22, 0.40), _seat(-0.62, belt - 0.01, 2.76, w=0.23, high=0.56))
    for i in range(7):
        for x in (-0.68, 0.68):
            if x < 0 or i < 7:
                t.add(_seat(x, belt - 0.01, -3.62 + 0.88 * i, w=0.40, high=0.44, head=False, sw="navy"))
    t.add(m.tube((0.40, belt - 0.01, 2.92), (0.40, top + 0.01, 2.92), 0.024, "yellow", segments=6))
    _bus_wheels(t, 1.02, front, rear, wr, 0.14, loose=False)
    arm = m.path_tube([(half - 0.08, 2.26, L - 0.16), (half + 0.08, 2.28, L + 0.03), (half + 0.09, 2.10, L + 0.03)], 0.020, "black", sides=4)
    arm += m.box(half, half + 0.18, 1.78, 2.14, L - 0.05, L + 0.06, "black", bevel=0.03) + m.box(half + 0.02, half + 0.16, 1.81, 2.11, L - 0.072, L - 0.03, "galv")
    t.add(m.both_sides(arm))
    return t.settle()


THINGS = {"veh_car_hatch_a": hatch, "veh_car_sedan_a": sedan, "veh_car_suv_a": suv, "veh_bus_city_a": bus,
          "veh_bus_school_a": school_bus}
