"""In the yard: water tank on a stand, half-drum braai, white plastic chair."""
import math
import random

from kit import mesh as m


def tank():
    t = m.Thing("yard_tank_green_a", smooth_angle=42, ao_reach=0.45, ao_strength=0.32)
    leg = []
    for x in (-0.62, 0.62):
        for z in (-0.62, 0.62):
            leg += m.box(x - 0.045, x + 0.045, 0.0, 1.46, z - 0.045, z + 0.045, "galv_dark")
    t.add(leg)
    brace = m.tube((-0.60, 0.18, 0.62), (0.60, 1.30, 0.62), 0.022, "galv_dark", segments=4)
    brace += m.tube((0.60, 0.18, 0.645), (-0.60, 1.30, 0.645), 0.022, "galv_dark", segments=4)
    for angle in (0, 90, 270):
        t.add(m.rotate(m.copy(brace), "y", angle))
    t.add(m.box(-0.76, 0.76, 1.45, 1.56, -0.76, 0.76, "galv_dark"))

    base = 1.56
    profile = [(0.0, 0.0), (0.69, 0.0), (0.72, 0.05), (0.72, 0.42), (0.758, 0.48), (0.72, 0.54),
               (0.72, 0.90), (0.758, 0.96), (0.72, 1.02), (0.72, 1.32), (0.60, 1.48), (0.24, 1.61),
               (0.24, 1.70), (0.0, 1.71)]
    colours = ["tank_green"] * len(profile)
    for i in (3, 4, 6, 7, 11, 12):
        colours[i] = "tank_rib"
    t.add(m.lathe([(r, h + base) for r, h in profile], 12, "tank_green", colours=colours, phase=15))

    # outlet, brass tap and the bucket waiting under it
    t.add(m.tube((0, 1.68, 0.70), (0, 1.68, 0.90), 0.032, "charcoal", segments=6))
    t.add(m.box(-0.052, 0.052, 1.63, 1.73, 0.88, 0.97, "ochre"))
    t.add(m.tube((0, 1.64, 0.925), (0, 1.54, 0.925), 0.022, "ochre", segments=6))
    t.add(m.box(-0.07, 0.07, 1.726, 1.76, 0.905, 0.945, "lamp_red"))
    t.add(m.lathe([(0.0, 0.0), (0.15, 0.0), (0.19, 0.34), (0.165, 0.34), (0.14, 0.05), (0.0, 0.05)], 8, "blue",
                  at=(0, 0, 0.93), smooth=False))
    return t.settle()


def _half_drum(R, TOP, L):
    """Half of a 200 litre drum, cut long ways, with its raised ribs."""
    part = m.new_part()
    along = [(-L, R + 0.016), (-L + 0.04, R), (-0.17, R), (-0.152, R + 0.02), (-0.134, R), (0.134, R),
             (0.152, R + 0.02), (0.17, R), (L - 0.04, R), (L, R + 0.016)]
    steps = 5
    angles = [math.pi + math.pi * i / steps for i in range(steps + 1)]
    inner = R - 0.024
    faces = []

    def at(x, r, a):
        return (x, TOP + r * math.sin(a), r * math.cos(a))

    def put(pts, towards, sw):
        if m.dot(m.newell(pts), towards) < 0:
            pts = pts[::-1]
        faces.append(m.Face(pts, sw, 0.0, "main", True, part))

    for k, (a, b) in enumerate(zip(angles, angles[1:])):
        band = ("brick", "brick_dark", "maroon")[min(k, steps - 1 - k)]       # lighter near the rim: it is round
        out = (0.0, math.sin((a + b) / 2), math.cos((a + b) / 2))
        for (x0, r0), (x1, r1) in zip(along, along[1:]):
            put([at(x0, r0, a), at(x1, r1, a), at(x1, r1, b), at(x0, r0, b)], out,
                "steel" if r0 != r1 else band)
        put([at(-L, inner, a), at(L, inner, a), at(L, inner, b), at(-L, inner, b)], m.mul(out, -1), "black")
        for x, r in (along[0], along[-1]):
            put([at(x, inner, a), at(x, r, a), at(x, r, b), at(x, inner, b)], (1 if x > 0 else -1, 0, 0), "steel")
    for a in (angles[0], angles[-1]):
        lip = [at(x, r, a) for x, r in along] + [at(L, inner, a), at(-L, inner, a)]
        put(lip, (0, 1, 0), "steel")
    return faces


def _lid(R, TOP, L):
    """The other half of the drum, on its hinge and standing open at the back."""
    arc = [(math.pi * i / 5, R) for i in range(6)]
    faces = m.strip(arc, 0.022, -L, L, "charcoal", lambda a, r, x: (x, TOP + r * math.sin(a), r * math.cos(a)))
    half = [((R - 0.022) * math.cos(a), TOP + (R - 0.022) * math.sin(a)) for a, _ in arc]
    for x in (-L, L - 0.022):       # its two round ends
        faces += m.prism(half, x, x + 0.022, "charcoal", axis="x")
    faces += m.bar((-L + 0.02, TOP, R - 0.012), (L - 0.02, TOP, R - 0.012), 0.020, "galv")    # its front edge
    return m.rotate(faces, "x", -102, about=(0, TOP, -R))


def braai():
    t = m.Thing("yard_braai_halfdrum_a", smooth_angle=45, ao_reach=0.25, ao_strength=0.34)
    R, TOP, L = 0.29, 0.82, 0.45
    arc = lambda r, n=5: [(r * math.cos(math.pi + math.pi * i / n), TOP + r * math.sin(math.pi + math.pi * i / n))
                          for i in range(n + 1)]
    t.add(_half_drum(R, TOP, L))
    t.add(_lid(R, TOP, L))
    for x in (-L + 0.001, L - 0.026):
        t.add(m.prism(arc(R - 0.024), x, x + 0.025, "charcoal", axis="x"))

    for x in (-0.36, 0.36):
        for z in (-1, 1):
            t.add(m.tube((x, 0.0, z * 0.30), (x, 0.66, z * 0.13), 0.028, "black", segments=3, phase=30))
    t.add(m.box(-0.40, 0.40, 0.20, 0.23, -0.24, 0.24, "black"))
    for i, (z, y) in enumerate(((-0.07, 0.284), (0.09, 0.284))):
        t.add(m.tube((-0.28 + 0.03 * i, y, z), (0.27 - 0.02 * i, y, z + 0.02), 0.062, "wood_dark", segments=5,
                     smooth=False))

    # glowing coals: a bed of small embers on the ash tray, some still black
    t.add(m.box(-0.42, 0.42, 0.64, 0.70, -0.20, 0.20, "black"))
    rnd = random.Random(8)
    for i in range(24):
        x = -0.36 + 0.72 * (i % 8) / 7 + rnd.uniform(-0.025, 0.025)
        z = -0.12 + 0.12 * (i // 8) + rnd.uniform(-0.03, 0.03)
        size = rnd.uniform(0.038, 0.052)
        turn = rnd.uniform(0, math.tau)
        low = [(x + size * math.cos(turn + k * math.tau / 3), 0.697, z + size * math.sin(turn + k * math.tau / 3))
               for k in range(3)]
        high = (x + rnd.uniform(-0.01, 0.01), 0.697 + rnd.uniform(0.030, 0.060), z)
        sw = ("ember", "ember", "lamp_amber", "ember", "charcoal")[i % 5]
        part = m.new_part()
        t.add(m.outward([m.Face(list(f), sw, 0.0, "main", False, part)
                         for f in (low, (low[0], high, low[1]), (low[1], high, low[2]), (low[2], high, low[0]))]))

    # the grid: many thin bars, so the meat plainly lies on a grid
    grid = TOP + 0.022
    for i in range(12):
        x = -0.418 + i * 0.076
        t.add(m.tube((x, grid - 0.006, -0.30), (x, grid - 0.006, 0.30), 0.0065, "galv", segments=3, phase=90,
                     smooth=False))
    for z in (-0.31, 0.29):         # the frame the grid sits in
        t.add(m.box(-0.49, 0.49, grid - 0.022, grid + 0.012, z, z + 0.02, "galv"))

    # boerewors in a round coil
    coil = []
    for i in range(21):
        a = i * math.tau / 9
        r = 0.032 + 0.148 * i / 20
        coil.append((-0.20 + r * math.cos(a), grid + 0.022, r * math.sin(a)))
    t.add(m.path_tube(coil, 0.025, "sausage", sides=8))

    # a chop: meat, the pale strip of fat round its back, and the bone
    lean = [(0.100, -0.150), (0.160, -0.215), (0.270, -0.205), (0.345, -0.130), (0.350, -0.030),
            (0.280, 0.015), (0.205, -0.005), (0.185, -0.085), (0.110, -0.095)]
    fat = [(0.160, -0.215), (0.162, -0.250), (0.287, -0.238), (0.381, -0.140), (0.384, -0.025),
           (0.350, -0.030), (0.345, -0.130), (0.270, -0.205)]
    t.add(m.prism(lean, grid - 0.002, grid + 0.038, "meat", axis="y"))
    t.add(m.prism(fat, grid - 0.004, grid + 0.028, "cream", axis="y"))
    for p, q in (((0.150, -0.135), (0.250, -0.120)), ((0.250, -0.165), (0.250, -0.050))):
        t.add(m.bar((p[0], grid + 0.044, p[1]), (q[0], grid + 0.044, q[1]), 0.022, "sign_white"))
    # and one straight wors next to it
    t.add(m.path_tube([(0.09, grid + 0.021, 0.19), (0.16, grid + 0.021, 0.13), (0.30, grid + 0.021, 0.11),
                       (0.40, grid + 0.021, 0.16)], 0.024, "sausage", sides=8))

    # a wooden handle along the front
    t.add(m.tube((-0.30, TOP - 0.05, R + 0.075), (0.30, TOP - 0.05, R + 0.075), 0.022, "wood", segments=5))
    for x in (-0.27, 0.27):
        t.add(m.bar((x, TOP - 0.05, R - 0.02), (x, TOP - 0.05, R + 0.07), 0.016, "black"))
    # the tongs, hung on the handle where they are always to be found
    for x in (0.17, 0.25):
        t.add(m.bar((0.21, TOP - 0.05, R + 0.11), (x, 0.43, R + 0.11), 0.014, "galv"))
    return t.settle()


def _ribbon(points, sections, flip=False):
    """A moulded strip: one six-cornered cross section per point of a path that
    lies in a plane running front to back. Sections are (across, out) pairs."""
    part = m.new_part()
    rings = []
    for i, (p, section) in enumerate(zip(points, sections)):
        t = m.norm(m.sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        out = m.norm(m.cross(t, (1.0, 0.0, 0.0)))
        if flip:
            out = m.mul(out, -1)
        side = 1.0 if points[-1][0] > 0 else -1.0
        rings.append([m.add(p, m.add((a * side, 0.0, 0.0), m.mul(out, b))) for a, b in section])
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(len(r0)):
            j = (k + 1) % len(r0)
            faces.append(m.Face([r0[k], r0[j], r1[j], r1[k]], "white", 0.0, "main", True, part))
    faces.append(m.Face(rings[0][::-1], "white", 0.0, "main", True, part))
    faces.append(m.Face(rings[-1], "white", 0.0, "main", True, part))
    return m.outward(faces)


def _flat(w, t, c=0.008):
    """Wide and rounded off: the top of an arm."""
    return [(-w / 2, -t / 2), (w / 2 - c, -t / 2), (w / 2, -t / 2 + c), (w / 2, t / 2 - c), (w / 2 - c, t / 2),
            (-w / 2, t / 2)]


def _angle(w, d, th=0.014):
    """An L, which is how a plastic leg gets its strength."""
    return [(-w / 2, 0.0), (w / 2 - th, 0.0), (w / 2 - th, -d), (w / 2, -d), (w / 2, th), (-w / 2, th)]


def _moulded_back():
    """The fan back, bent round the sitter, with narrow upright slots."""
    def at(u, v, deep=0.0):
        half = 0.168 + (v - 0.45) / 0.39 * 0.090
        return (u * half, v, -0.180 - (v - 0.45) * 0.24 + 0.060 * u * u - deep)

    def slab(u0, u1, low, high, steps):
        part = m.new_part()
        faces = []
        us = [u0 + (u1 - u0) * i / steps for i in range(steps + 1)]

        def quad(a, b, c, d):
            faces.append(m.Face([a, b, c, d], "white", 0.0, "main", True, part))

        for a, b in zip(us, us[1:]):
            la, lb, ha, hb = low(a), low(b), high(a), high(b)
            quad(at(a, la), at(b, lb), at(b, hb), at(a, ha))
            quad(at(a, la, 0.024), at(a, ha, 0.024), at(b, hb, 0.024), at(b, lb, 0.024))
            quad(at(a, ha), at(b, hb), at(b, hb, 0.024), at(a, ha, 0.024))
            quad(at(a, la), at(a, la, 0.024), at(b, lb, 0.024), at(b, lb))
        for u, turn in ((u0, False), (u1, True)):
            ring = [at(u, low(u)), at(u, high(u)), at(u, high(u), 0.024), at(u, low(u), 0.024)]
            faces.append(m.Face(ring[::-1] if turn else ring, "white", 0.0, "main", True, part))
        return m.outward(faces)

    out = slab(-1.0, 1.0, lambda u: 0.425, lambda u: 0.505, 4)
    out += slab(-1.0, 1.0, lambda u: 0.762 - 0.042 * u * u, lambda u: 0.842 - 0.075 * u * u, 8)
    for u0, u1 in ((-1.0, -0.70), (-0.575, -0.275), (-0.15, 0.15), (0.275, 0.575), (0.70, 1.0)):
        out += slab(u0, u1, lambda u: 0.490, lambda u: 0.775 - 0.042 * u * u, 1)
    return out


def _dished_seat():
    """Thin, hollowed where you sit, rolled down at the front."""
    part = m.new_part()
    rows = ((-0.190, 0.195, 0.440), (-0.080, 0.222, 0.418), (0.070, 0.240, 0.416), (0.195, 0.248, 0.436),
            (0.262, 0.226, 0.414))
    cols = (-1.0, -0.66, 0.0, 0.66, 1.0)

    def at(i, j, deep=0.0):
        z, half, y = rows[j]
        rim = 0.018 * abs(cols[i]) ** 3
        return (cols[i] * half, y + rim - deep, z - (0.014 * cols[i] ** 4 if j == len(rows) - 1 else 0.0))

    faces = []

    def quad(a, b, c, d):
        faces.append(m.Face([a, b, c, d], "white", 0.0, "main", True, part))

    last_i, last_j = len(cols) - 1, len(rows) - 1
    for i in range(last_i):
        for j in range(last_j):
            quad(at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j))
            quad(at(i, j, 0.030), at(i + 1, j, 0.030), at(i + 1, j + 1, 0.030), at(i, j + 1, 0.030))
        quad(at(i, 0), at(i + 1, 0), at(i + 1, 0, 0.030), at(i, 0, 0.030))
        quad(at(i, last_j), at(i, last_j, 0.030), at(i + 1, last_j, 0.030), at(i + 1, last_j))
    for j in range(last_j):
        quad(at(0, j), at(0, j, 0.030), at(0, j + 1, 0.030), at(0, j + 1))
        quad(at(last_i, j), at(last_i, j + 1), at(last_i, j + 1, 0.030), at(last_i, j, 0.030))
    return m.outward(faces)


def chair():
    """The white plastic garden chair, moulded in one piece."""
    t = m.Thing("yard_chair_white_a", smooth_angle=48, ao_reach=0.14, ao_strength=0.24)
    t.add(_dished_seat(), _moulded_back())
    # one strip: out of the back, along as a wide arm, over the bend and down as the front leg
    path = [(0.222, 0.650, -0.190), (0.258, 0.664, -0.060), (0.262, 0.662, 0.150),
            (0.263, 0.632, 0.222), (0.264, 0.560, 0.243), (0.268, 0.420, 0.252),
            (0.283, 0.000, 0.292)]
    sections = [_flat(0.052, 0.030), _flat(0.080, 0.024), _flat(0.082, 0.024), _angle(0.074, 0.010),
                _angle(0.062, 0.030), _angle(0.056, 0.038), _angle(0.036, 0.024)]
    side = _ribbon(path, sections)
    back_leg = [(0.190, 0.440, -0.160), (0.215, 0.300, -0.215), (0.262, 0.000, -0.300)]
    side += _ribbon(back_leg, [_angle(0.066, 0.040), _angle(0.052, 0.034), _angle(0.036, 0.022)], flip=True)
    side = [m.Face([f.pts[0], f.pts[k], f.pts[k + 1]], f.sw, f.tone, f.mat, f.smooth, f.part)    # a bent face in triangles: one split, both sides
            for f in side for k in range(1, len(f.pts) - 1)]
    t.add(side, m.mirror_x(side))
    return t.settle()


THINGS = {"yard_tank_green_a": tank, "yard_braai_halfdrum_a": braai, "yard_chair_white_a": chair}
