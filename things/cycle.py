"""A delivery motorbike and a recycler's trolley. No maker's lines, no company colours."""
import math

from kit import mesh as m
from things.veh import road_wheel

WR = 0.31


def _mudguard(zc, r, a0, a1, half, sw, thick=0.02, n=12):
    """A mudguard that follows the wheel and is a little hollow across, as pressed steel is."""
    ang = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    ring = [(zc + q * math.cos(a), WR + q * math.sin(a)) for q, way in ((r + thick, 1), (r, -1)) for a in ang[::way]]
    return m.prism(ring, -half, half, sw, axis="x", bevel=thick * .42)


def _spoked(z):
    """Tyre, bright rim, crossed spokes and a drum hub, the same from both sides."""
    at = (0, WR, z)
    out = m.lathe([(0.243, -0.034), (0.274, -0.050), (0.298, -0.036), (WR, 0.0), (0.298, 0.036), (0.274, 0.050), (0.243, 0.034)], 24, "rubber", axis="x", at=at, exact=True)
    out += m.lathe([(0.226, -0.030), (0.248, -0.030), (0.248, 0.030), (0.226, 0.030)], 24, "galv", axis="x", at=at, exact=True)
    out += m.lathe([(0, -0.056), (0.030, -0.056), (0.034, -0.046), (0.074, -0.044), (0.080, -0.034), (0.080, 0.034), (0.074, 0.044), (0.034, 0.046), (0.030, 0.056), (0, 0.056)], 12, "galv_dark", axis="x", at=at, exact=True)
    for i in range(16):
        a, lean, s = math.tau * i / 16, 0.34 * (1 if i % 4 < 2 else -1), 1 if i % 2 else -1
        out += m.tube((s * 0.036, WR + 0.070 * math.sin(a + lean), z + 0.070 * math.cos(a + lean)), (s * 0.010, WR + 0.234 * math.sin(a), z + 0.234 * math.cos(a)), 0.0042, "steel", segments=3, smooth=False)
    return out


def motorbike():
    """A small work motorbike with a big box behind the rider."""
    t = m.Thing("veh_motorbike_delivery_a", smooth_angle=48, ao_reach=0.22, ao_strength=0.30)
    rear, front = -0.65, 0.66
    for node, z in (("wheel_front", front), ("wheel_rear", rear)):
        t.part(node, (0, WR, z), _spoked(z))
        t.add(m.tube((-0.105, WR, z), (0.105, WR, z), 0.013, "steel", segments=6))

    # front forks, raked, and the round headlamp between them
    for x in (-0.085, 0.085):
        t.add(m.tube((x, WR - 0.02, front + 0.006), (x, 0.62, 0.55), 0.021, "galv", segments=6))
        t.add(m.tube((x, 0.60, 0.557), (x, 1.062, 0.389), 0.029, "black", segments=6))
    for y, z in ((0.70, 0.52), (1.02, 0.404)):
        t.add(m.box(-0.112, 0.112, y - 0.018, y + 0.018, z - 0.035, z + 0.035, "charcoal", bevel=0.008))
    t.add(m.lathe([(0, 0.40), (0.055, 0.41), (0.092, 0.47), (0.100, 0.54), (0.100, 0.555), (0.086, 0.555), (0.080, 0.548), (0, 0.562)], 18, "red", at=(0, 0.90, 0), exact=True, axis="z",
                  colours=["red", "red", "red", "galv", "galv", "galv", "lamp_white"]))
    t.add(_mudguard(front, WR + 0.018, 28, 158, 0.062, "red"))
    t.add(m.both_sides(m.box(0.055, 0.108, 0.625, 0.65, 0.53, 0.56, "red")))
    # handlebar, grips, levers and mirrors
    t.add(m.path_tube([(-0.35, 1.095, 0.30), (-0.20, 1.115, 0.36), (-0.07, 1.055, 0.395), (0.07, 1.055, 0.395), (0.20, 1.115, 0.36), (0.35, 1.095, 0.30)], 0.0135, "black", sides=6))
    for s in (-1, 1):
        t.add(m.tube((s * 0.235, 1.111, 0.347), (s * 0.371, 1.092, 0.291), 0.021, "rubber", segments=6))
        t.add(m.path_tube([(s * 0.19, 1.112, 0.375), (s * 0.23, 1.105, 0.405), (s * 0.345, 1.09, 0.360)], 0.006, "galv", sides=4))
        t.add(m.tube((s * 0.19, 1.112, 0.36), (s * 0.275, 1.225, 0.375), 0.007, "black", segments=5))
        t.add(m.lathe([(0, -0.016), (0.040, -0.014), (0.052, 0.0), (0.048, 0.012), (0, 0.020)], 12, "black", at=(s * 0.290, 1.255, 0.378), exact=True, axis="z", colours=["galv", "black", "black", "black"]))
        t.add(m.tube((s * 0.09, 0.83, 0.475), (s * 0.17, 0.83, 0.475), 0.008, "black", segments=5), m.lathe([(0, 0), (0.026, 0.004), (0.028, 0.03), (0, 0.045)], 10, "lamp_amber", at=(s * 0.165, 0.83, 0.462), exact=True, axis="z"))
    t.add(m.lathe([(0, 0), (0.05, 0), (0.05, 0.04), (0, 0.045)], 12, "charcoal", at=(0, 1.055, 0.395), exact=True))     # dial

    # tank, seat, side covers and tail
    tank = [(-0.06, 0.68), (0.32, 0.70), (0.40, 0.78), (0.41, 0.85), (0.35, 0.935), (0.22, 0.965), (0.08, 0.95), (-0.04, 0.885), (-0.08, 0.80)]
    t.add(m.prism(tank, -0.135, 0.135, "red", axis="x", bevel=0.05), m.lathe([(0, 0), (0.030, 0), (0.028, 0.016), (0, 0.020)], 12, "steel", at=(0, 0.955, 0.21), exact=True))
    seat = [(-0.62, 0.79), (-0.06, 0.77), (0.0, 0.85), (-0.05, 0.885), (-0.24, 0.868), (-0.46, 0.885), (-0.62, 0.905)]
    t.add(m.prism(seat, -0.118, 0.118, "black", axis="x", bevel=0.03))
    side = [(-0.86, 0.72), (-0.50, 0.59), (-0.12, 0.54), (0.02, 0.68), (-0.06, 0.79), (-0.82, 0.80)]
    panel = dict(regions=[("sign_white", [[(-0.46, 0.67), (-0.18, 0.64), (-0.10, 0.70), (-0.44, 0.735)]])])
    t.add(m.prism(side, -0.12, 0.12, "red", axis="x", bevel=0.03, paint_lo=panel, paint_hi=panel))
    t.add(_mudguard(rear, WR + 0.022, 40, 188, 0.066, "black"))
    t.add(m.box(-0.07, 0.07, 0.68, 0.755, -0.925, -0.82, "lamp_red", bevel=0.02))
    t.add(m.box(-0.085, 0.085, 0.50, 0.615, -0.988, -0.972, "sign_white"), m.box(-0.074, 0.074, 0.508, 0.67, -0.976, -0.945, "black"), m.box(-0.03, 0.03, 0.55, 0.70, -0.976, -0.90, "black"))       # blank plate
    for s in (-1, 1):
        t.add(m.tube((s * 0.05, 0.70, -0.85), (s * 0.13, 0.70, -0.85), 0.008, "black", segments=5), m.lathe([(0, 0), (0.026, -0.004), (0.028, -0.03), (0, -0.045)], 10, "lamp_amber", at=(s * 0.128, 0.70, -0.835), exact=True, axis="z"))

    # engine, frame and exhaust
    t.add(m.box(-0.12, 0.12, 0.25, 0.45, -0.12, 0.24, "charcoal", bevel=0.05))
    t.add(m.both_sides(m.lathe([(0, 0.10), (0.085, 0.10), (0.080, 0.138), (0.045, 0.148), (0, 0.148)], 18, "galv_dark", at=(0, 0.345, 0.10), exact=True, axis="x")))
    t.add(m.prism([(0.05, 0.43), (0.25, 0.43), (0.31, 0.62), (0.12, 0.67)], -0.085, 0.085, "galv_dark", axis="x", bevel=0.015))
    for y in (0.475, 0.515, 0.555, 0.595):
        t.add(m.box(-0.112, 0.112, y, y + 0.014, 0.065 + (y - 0.45) * 0.3, 0.275 + (y - 0.45) * 0.25, "black"))
    t.add(m.tube((0, 0.99, 0.41), (0, 0.42, 0.29), 0.028, "black", segments=6), m.tube((0, 0.40, -0.02), (0, 0.72, -0.30), 0.030, "black", segments=6))
    for s in (-1, 1):
        t.add(m.tube((s * 0.085, 0.38, -0.10), (s * 0.092, WR, rear - 0.02), 0.022, "black", segments=6))
        t.add(m.tube((s * 0.112, WR + 0.02, rear + 0.02), (s * 0.128, 0.52, -0.585), 0.016, "steel", segments=6), m.tube((s * 0.121, 0.43, -0.615), (s * 0.135, 0.70, -0.525), 0.025, "galv", segments=6))
        t.add(m.tube((s * 0.10, 0.29, 0.04), (s * 0.24, 0.29, 0.04), 0.017, "rubber", segments=6))
    t.add(m.box(0.088, 0.104, 0.335, 0.40, -0.62, -0.06, "charcoal", bevel=0.005))                                                          # chain case
    t.add(m.path_tube([(-0.05, 0.54, 0.27), (-0.10, 0.50, 0.34), (-0.13, 0.26, 0.27), (-0.14, 0.23, -0.16)], 0.021, "galv", sides=6))
    t.add(m.tube((-0.142, 0.23, -0.14), (-0.168, 0.34, -0.88), 0.036, "galv", segments=12, r1=0.048), m.tube((-0.165, 0.335, -0.86), (-0.170, 0.345, -0.91), 0.022, "black", segments=6), m.box(-0.150, -0.10, 0.30, 0.40, -0.55, -0.51, "charcoal"))
    t.add(m.tube((0.10, 0.30, -0.08), (0.27, 0.015, -0.20), 0.015, "black", segments=6))    # side stand
    t.add(m.box(0.23, 0.31, 0.0, 0.022, -0.25, -0.15, "black"))

    # the carrier and the box on it: the bright band and the dark joint of the lid lie in grooves
    for x in (-0.115, 0.115):
        t.add(m.tube((x, 0.77, -0.50), (x, 0.93, -0.70), 0.014, "galv_dark", segments=6), m.tube((x, 0.75, -0.78), (x, 0.93, -0.92), 0.014, "galv_dark", segments=6))
    t.add(m.box(-0.17, 0.17, 0.915, 0.95, -0.99, -0.62, "galv_dark"))
    t.add(m.box(-0.235, 0.235, 0.945, 1.055, -1.07, -0.60, "white", bevel=0.03), m.box(-0.222, 0.222, 1.00, 1.36, -1.057, -0.613, "reflect"))
    t.add(m.box(-0.235, 0.235, 1.105, 1.295, -1.07, -0.60, "white", bevel=0.012), m.box(-0.224, 0.224, 1.28, 1.33, -1.059, -0.611, "charcoal"))
    t.add(m.box(-0.243, 0.243, 1.315, 1.42, -1.078, -0.592, "white", bevel=0.035), m.box(-0.045, 0.045, 1.255, 1.35, -1.092, -1.05, "charcoal", bevel=0.008))
    return t.settle()


# ---------------------------------------------------------------- bags
def bag_at(levels, h, a, power=4.0):
    """A point on a stuffed bag: height h, angle a in degrees. levels: (height, half width, half depth), softly joined."""
    h = min(max(h, levels[0][0]), levels[-1][0])
    for p, q in zip(levels, levels[1:]):
        if h <= q[0]:
            k = (h - p[0]) / (q[0] - p[0])
            rx, rz = (p[i] + (q[i] - p[i]) * k for i in (1, 2))
            break
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return rx * math.copysign(abs(c) ** (2 / power), c), h, rz * math.copysign(abs(s) ** (2 / power), s)


def bag(levels, at, sw, n=20, power=4.0, folds=0.0, waves=5, tone=0.0):
    """A stuffed bag of woven stuff: soft corners, a flat foot, creases that fade towards the middle."""
    part, rings = m.new_part(), []
    low, high = levels[0][0], levels[-1][0]
    for h, _, _ in levels:
        near = abs((h - low) / (high - low) * 2 - 1) ** 2
        ring = []
        for i in range(n):
            x, y, z = bag_at(levels, h, 360 * i / n, power)
            k = 1 + folds * near * math.cos(math.tau * waves * i / n * 1.0 + h * 9)
            ring.append((x * k + at[0], y + at[1], z * k + at[2]))
        rings.append(ring)
    faces = [m.Face([a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]], sw, tone, "main", True, part) for a, b in zip(rings, rings[1:]) for i in range(n)]
    faces += [m.Face(rings[0], sw, tone, "main", True, part), m.Face(rings[-1][::-1], sw, tone, "main", True, part)]
    return m.outward(faces)


def _strap(points, across, half_w, half_t, sw):
    """A flat webbing strap along a path, keeping its width along `across` all the way, so it never twists."""
    part = m.new_part()
    across = m.norm(across)
    rings = []
    for i, p in enumerate(points):
        ahead = m.norm(m.sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        out = m.norm(m.cross(ahead, across))
        rings.append([m.add(p, m.add(m.mul(across, a * half_w), m.mul(out, b * half_t)))
                      for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    faces = []
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            faces.append(m.Face([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], sw, 0.0, "main", True, part))
    faces.append(m.Face(rings[0][::-1], sw, 0.0, "main", True, part))
    faces.append(m.Face(rings[-1], sw, 0.0, "main", True, part))
    return m.outward(faces)


def trolley():
    """A flat cart on small wheels with one very large white bulk bag, strapped down, ready to be pulled."""
    t = m.Thing("veh_trolley_recycler_a", smooth_angle=60, ao_reach=0.30, ao_strength=0.32)
    deck, zc = 0.34, -0.22
    for i in range(5):
        x = -0.46 + i * 0.188
        t.add(m.box(x, x + 0.168, 0.29, deck, -0.84, 0.52, "wood", tone=(-0.04, 0.03, -0.01, 0.04, -0.03)[i]))
    for z in (-0.74, 0.40):
        t.add(m.box(-0.49, 0.49, 0.235, 0.292, z - 0.04, z + 0.04, "wood_dark"))
        t.add(m.tube((-0.55, 0.19, z), (0.55, 0.19, z), 0.018, "charcoal", segments=6))      # axle
        for x in (-0.36, 0.36):
            t.add(m.box(x - 0.03, x + 0.03, 0.17, 0.25, z - 0.028, z + 0.028, "charcoal"))
    base = deck - 0.004
    levels = [(0.0, 0.40, 0.43), (0.03, 0.455, 0.49), (0.12, 0.495, 0.535), (0.34, 0.530, 0.572), (0.62, 0.540, 0.585), (0.88, 0.525, 0.565), (1.06, 0.485, 0.522), (1.16, 0.420, 0.450), (1.23, 0.30, 0.32), (1.265, 0.15, 0.16), (1.275, 0.085, 0.085)]
    t.add(bag(levels, (0, base, zc), "sign_white", 32, 4.2, 0.012, 8))
    # its mouth, tied shut
    t.add(m.lathe([(0, 1.24), (0.085, 1.24), (0.055, 1.31), (0.062, 1.335), (0.115, 1.41), (0.10, 1.425), (0.035, 1.37), (0, 1.36)], 14, "sign_white", at=(0, base, zc)), m.lathe([(0.040, 1.312), (0.066, 1.308), (0.066, 1.330), (0.040, 1.330)], 12, "blue", at=(0, base, zc)))
    # webbing sewn on at the corners; the four lifting loops at the top have fallen over to the outside
    for corner in (45, 135, 225, 315):
        c, s = (1 if corner in (45, 315) else -1), (1 if corner < 180 else -1)
        web = [m.add(bag_at(levels, h, corner, 4.2), (0, base, zc)) for h in (0.04, 0.12, 0.34, 0.62, 0.88, 1.06, 1.16)]
        t.add(_strap(web, (-s, 0.0, c), 0.036, 0.011, "blue"))
        x, y, z = m.add(bag_at(levels, 1.14, corner, 4.2), (0, base, zc))
        out = lambda r, h, w: (x + c * r * .707 - s * w * .707, y + h, z + s * r * .707 + c * w * .707)
        loop = [out(-0.03, 0.0, -0.075), out(0.035, 0.075, -0.080), out(0.105, 0.055, -0.070), out(0.150, -0.035, -0.035), out(0.158, -0.055, 0.0), out(0.150, -0.035, 0.035), out(0.105, 0.055, 0.070), out(0.035, 0.075, 0.080), out(-0.03, 0.0, 0.075)]
        t.add(m.path_tube(loop, 0.012, "blue", sides=5))
    # one rope round its middle, pulled tight
    ring = [m.add(m.mul(bag_at(levels, 0.60, 360 * i / 32, 4.2), 1.0), (0, base, zc)) for i in range(33)]
    t.add(m.path_tube(ring, 0.014, "charcoal", sides=4))

    # the pull handle: two poles to a cross bar, with bright grips
    for x in (-1, 1):
        t.add(m.path_tube([(x * 0.34, 0.265, 0.45), (x * 0.30, 0.34, 0.66), (x * 0.24, 0.80, 1.20)], 0.021, "galv_dark", sides=6))
    t.add(m.tube((-0.36, 0.81, 1.21), (0.36, 0.81, 1.21), 0.021, "galv_dark", segments=6))
    for x in (-1, 1):
        t.add(m.tube((x * 0.262, 0.81, 1.21), (x * 0.385, 0.81, 1.21), 0.030, "orange", segments=10))

    for node, x, z in (("wheel_front_left", 0.53, 0.40), ("wheel_front_right", -0.53, 0.40),
                       ("wheel_rear_left", 0.53, -0.74), ("wheel_rear_right", -0.53, -0.74)):
        t.part(node, (x, 0.19, z), road_wheel(x, z, 0.19, half=0.042, hub="steel", n=10))
    return t.settle()


THINGS = {"veh_motorbike_delivery_a": motorbike, "veh_trolley_recycler_a": trolley}
