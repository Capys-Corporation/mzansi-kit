"""Stalls and a kiosk: fruit in pyramids, meat on the half drum, airtime and phone repairs."""
import math

from kit import mesh as m
from kit import shopletters
from things.container import _board
from things.home import hang, sash
from things.yard import braai


def _fruit(x, y, z, r, sw, tall=1.0):
    """One round fruit."""
    h = r * tall
    return m.lathe([(0.0, -h), (r * 0.74, -h * 0.70), (r, 0.0), (r * 0.74, h * 0.70), (0.0, h)], 8, sw, at=(x, y, z), phase=(x * 997) % 45, exact=True)


def _pyramid(x, base, z, r, sw, n=3, tall=1.0):
    """A stacked square pyramid; the hidden middle one is left out."""
    out = []
    step, rise = 1.96 * r, 1.36 * r * tall
    for layer in range(n):
        side = n - layer
        for i in range(side):
            for j in range(side):
                if side >= 3 and 0 < i < side - 1 and 0 < j < side - 1:
                    continue
                out += _fruit(x + (i - (side - 1) / 2) * step, base - 0.003 + r * tall + layer * rise,
                              z + (j - (side - 1) / 2) * step, r, sw, tall)
    return out


def _bananas(x, y, z, turn, n=5):
    """A hand of bananas lying on its bend: each one a curved fruit, all of them joined at the crown."""
    out, crown = [], (0.150, 0.110)
    for k in range(n):
        side = k - (n - 1) / 2
        lift = 0.012 * (k % 2)
        part, rows = m.new_part(), []
        for q, r in ((-0.165, 0.007), (-0.130, 0.019), (-0.050, 0.026), (0.040, 0.026), (0.105, 0.017), (0.150, 0.011)):
            high = 0.024 + lift * (1 - max(0.0, q) / 0.15) + (3.6 if q < 0 else 3.85) * q * q
            lean = math.atan((7.2 if q < 0 else 7.7) * q)
            wide = side * 0.046 * (1 - 0.72 * max(0.0, q) / 0.15) * (1 + 0.5 * max(0.0, -q))
            rows.append([(x + q - r * math.sin(a) * math.sin(lean), y + high + r * math.sin(a) * math.cos(lean), z + wide + r * math.cos(a)) for a in (0.3, 1.557, 2.813, 4.07, 5.327)])
        faces = [m.Face([a[i], a[(i + 1) % 5], b[(i + 1) % 5], b[i]], "bark" if j == 0 else "yellow", 0.05 * (k % 2), "main", True, part) for j, (a, b) in enumerate(zip(rows, rows[1:])) for i in range(5)]
        faces += [m.Face(rows[0][::-1], "bark", 0.0, "main", True, part), m.Face(rows[-1], "bark", 0.0, "main", True, part)]
        out += m.outward(faces)
    out += m.box(x + crown[0] - 0.016, x + crown[0] + 0.020, y + crown[1] - 0.014, y + crown[1] + 0.024, z - 0.042, z + 0.042, "bark", bevel=0.008)
    m.move(out, 0, y - 0.004 - min(p[1] for f in out for p in f.pts), 0)
    return m.rotate(out, "y", turn, about=(x, y, z))


def _pumpkin(x, z, r, sw):
    """A flat ribbed pumpkin with its stalk."""
    n = 16
    shell = m.lathe([(0.0, r * 0.10), (r * 0.55, 0.0), (r, r * 0.42), (r * 0.90, r * 0.85), (r * 0.45, r * 1.08), (0.0, r * 0.96)], n, sw, exact=True)
    for f in shell:                                  # every second line down it lies deeper
        f.pts = [(a * k, b, c * k) for a, b, c in f.pts for k in (0.86 if round(math.degrees(math.atan2(c, a)) / (360 / n)) % 2 else 1.0,)]
    return m.move(shell, x, 0, z) + m.tube((x, r * 0.92, z), (x + 0.015, r * 1.34, z + 0.01), 0.018, "wood_dark", segments=5)


def _trestle(x0, x1, z0, z1, top, legs="wood_dark"):
    out = m.box(x0, x1, top - 0.045, top, z0, z1, "wood")
    for x in (x0 + 0.12, x1 - 0.18):
        for z in (z0 + 0.06, z1 - 0.12):
            out += m.box(x, x + 0.06, 0.0, top - 0.045, z, z + 0.06, legs)
    return out


def fruit_stall():
    """A trestle table and a shelf of fruit and vegetables under a round market umbrella; the seller's crate behind."""
    t = m.Thing("shop_stall_fruit_a", smooth_angle=50, ao_reach=0.35, ao_strength=0.30)
    pole_z = -0.27
    t.add(_trestle(-1.12, 1.12, -0.235, 0.42, 0.78))
    # the higher shelf behind stands on a plank at each end
    t.add(m.box(-1.05, 1.05, 0.975, 1.02, -0.62, -0.305, "wood"))
    for x in (-0.98, 0.94):
        t.add(m.box(x, x + 0.04, 0.0, 0.98, -0.59, -0.34, "wood_dark"))
    t.add(m.box(-0.95, 0.95, 0.40, 0.46, -0.58, -0.555, "wood_dark"))
    # a cloth down the front
    t.add(m.box(-1.135, 1.135, 0.50, 0.75, 0.405, 0.445, "teal"))
    t.add(m.box(-1.155, 1.155, 0.47, 0.545, 0.38, 0.475, "sign_white"))

    top = 0.78
    for x, sw, r, tall in ((-0.82, "orange", 0.080, 1.0), (-0.28, "red", 0.077, 0.95), (0.26, "lime", 0.077, 0.95), (0.80, "yellow", 0.074, 1.0)):
        t.add(_pyramid(x, top, 0.10, r, sw, tall=tall))
    t.add(_pyramid(-0.70, 1.02, -0.46, 0.052, "red", tall=0.86))       # tomatoes
    for x, turn in ((-0.22, 10), (0.22, -14)):
        t.add(_bananas(x, 1.02, -0.46, turn))
    for x, z, rr in ((0.62, -0.46, 0.13), (0.88, -0.47, 0.11)):  # cabbages
        ball = m.blob((x, 0, z), (rr, rr * 0.9, rr), "lime", subdiv=1, jitter=0.06, smooth=True, seed=int(x * 100), low_sw="leaf")
        t.add(m.move(ball, 0, 1.017 - min(p[1] for f in ball for p in f.pts), 0))

    # on the ground: pumpkins, a sack of potatoes and a crate of oranges
    t.add(_pumpkin(-0.62, 0.59, 0.18, "ochre"))
    t.add(_pumpkin(-0.25, 0.62, 0.14, "orange"))
    sack = [(0.0, 0.0), (0.15, 0.0), (0.19, 0.05), (0.185, 0.30), (0.165, 0.36), (0.195, 0.40), (0.150, 0.42), (0.13, 0.37), (0.0, 0.37)]
    t.add(m.lathe(sack, 10, "sand", at=(0.30, 0, 0.61), exact=True))
    for x, z in ((0.25, 0.57), (0.36, 0.62), (0.27, 0.67)):          # potatoes showing at the rolled top
        t.add(_fruit(x, 0.385, z, 0.055, "bark", 0.8))
    t.add(m.prism(m.rect(0.70, 0.49, 1.12, 0.79), 0.0, 0.26, "wood", axis="y", paint_hi=dict(regions=[("interior", [m.rect(0.725, 0.515, 1.095, 0.765)])])))
    for y in (0.075, 0.165):
        t.add(m.box(0.69, 1.13, y, y + 0.018, 0.48, 0.80, "wood_dark"))
    for x, z in ((0.80, 0.58), (0.96, 0.57), (0.87, 0.70), (1.03, 0.70)):
        t.add(_fruit(x, 0.285, z, 0.072, "orange"))

    # behind: the crate the seller sits on, a cooler box
    t.add(m.box(-0.20, 0.22, 0.0, 0.36, -1.12, -0.80, "red"))
    for y in (0.10, 0.22):
        t.add(m.box(-0.205, 0.225, y, y + 0.045, -1.125, -0.795, "maroon"))
    t.add(m.box(0.45, 0.88, 0.0, 0.30, -1.08, -0.78, "blue", bevel=0.025), m.box(0.44, 0.89, 0.297, 0.36, -1.09, -0.77, "sign_white", bevel=0.02))

    # the market umbrella, round, red and yellow, its pole up between the table and the shelf through the middle
    t.add(m.box(-0.20, 0.20, 0.0, 0.10, pole_z - 0.20, pole_z + 0.20, "concrete", bevel=0.02))
    t.add(m.tube((0, 0.09, pole_z), (0, 2.44, pole_z), 0.024, "galv", segments=8), m.tube((0, 2.40, pole_z), (0, 2.50, pole_z), 0.034, "sign_white", segments=8))
    n, part, out = 8, m.new_part(), []
    ring = lambda r, y: [(r * math.cos(math.tau * (i + 0.5) / n), y, pole_z + r * math.sin(math.tau * (i + 0.5) / n)) for i in range(n)]
    apex, low, rings = (0.0, 2.465, pole_z), (0.0, 2.43, pole_z), [ring(0.58, 2.33), ring(1.075, 2.09), ring(1.085, 1.95), ring(1.065, 1.95), ring(1.055, 2.075)]
    for i in range(n):
        j, sw = (i + 1) % n, ("red", "yellow")[i % 2]
        strips = [[apex, rings[0][j], rings[0][i]]] + [[a[i], a[j], b[j], b[i]] for a, b in zip(rings, rings[1:])] + [[rings[-1][i], rings[-1][j], low]]
        out += [m.Face(p, sw, 0.0, "main", False, part) for p in strips]
    t.add(m.outward(out))
    for i in range(n):                               # the ribs, from the pole to every corner
        a = math.tau * (i + 0.5) / n
        t.add(m.bar((0.0, 2.10, pole_z), (0.66 * math.cos(a), 2.245, pole_z + 0.66 * math.sin(a)), 0.012, "galv"))
    return t.settle()


def braai_stall():
    t = m.Thing("shop_stall_braai_a", smooth_angle=45, ao_reach=0.35, ao_strength=0.30)
    fire = [f for faces in braai().nodes.values() for f in faces]        # the yard's own half drum
    for f in fire:                                   # the meat lies on the bars, not just over them
        if f.sw in ("meat", "sausage", "cream", "sign_white"):
            f.pts = [(x, y - (0.012 if f.sw == "sausage" else 0.006), z) for x, y, z in f.pts]
    t.add(m.move(fire, -0.78, -min(p[1] for f in fire for p in f.pts), 0.40))

    # a lean-to of iron sheet on four poles behind the fire, with the sign along its front
    front_z, back_z = 0.02, -1.08
    for x in (-1.36, 1.36):
        t.add(m.tube((x, 0.0, front_z), (x, 2.385, front_z), 0.055, "wood_dark", segments=6))
        t.add(m.tube((x, 0.0, back_z), (x, 2.225, back_z), 0.055, "wood_dark", segments=6))

    def roof(s, h, k):
        z = front_z + 0.16 - k * (front_z - back_z + 0.34)
        return (s, 2.411 - (front_z - z) * 0.145 + h, z)

    n = 12
    wave = [(-1.52 + 3.04 * i / n, 0.045 if i % 2 else 0.0) for i in range(n + 1)]
    t.add(m.strip(wave, 0.016, 0.0, 1.0, "galv", roof))
    for z in (front_z, back_z):                      # round poles carry the sheet
        y = 2.411 - (front_z - z) * 0.145 - 0.052
        t.add(m.tube((-1.44, y, z), (1.44, y, z), 0.042, "wood_dark", segments=6))
    letters = [("sign_white", rings) for rings in shopletters.word("BRAAI", 0.0, 2.21, 0.32, stroke=0.235)]
    for sx in (-1, 1):
        letters.append(("yellow", [m.ngon(sx * 0.84, 2.21, 0.08, 8, 22.5)]))
    t.add(_board(-1.06, 1.96, 1.06, 2.46, front_z + 0.18, "sign_red", letters, frame="sign_white", deep=0.05))
    for x in (-0.80, 0.80):
        t.add(m.bar((x, 2.40, front_z + 0.19), (x, 2.40, front_z + 0.02), 0.022, "charcoal"))

    # the serving table: a cloth, a board with chops and wors, plates, sauce and the three-legged pot
    t.add(_trestle(0.12, 1.34, -0.38, 0.26, 0.82))
    checks = [("sign_red", [m.rect(x, 0.585, x + 0.155, 0.685)]) for x in (0.125, 0.435, 0.745, 1.055)]
    checks += [("sign_red", [m.rect(x, 0.685, x + 0.155, 0.765)]) for x in (0.28, 0.59, 0.90)]
    t.add(m.prism(m.rect(0.10, 0.56, 1.36, 0.79), 0.245, 0.285, "sign_white", axis="z",
                  paint_hi=dict(regions=checks)))
    t.add(m.box(0.22, 0.66, 0.82, 0.85, -0.14, 0.18, "cream"))
    for i, (x, z) in enumerate(((0.31, -0.05), (0.45, 0.08), (0.56, -0.05))):
        t.add(m.prism(m.ngon(x, z, 0.075, 6, i * 20), 0.848, 0.87, "meat", axis="y"))
    t.add(m.path_tube([(0.28, 0.874, 0.10), (0.36, 0.874, 0.13), (0.55, 0.874, 0.12), (0.62, 0.874, 0.07)], 0.026,
                      "sausage", sides=4))
    for k in range(2):
        t.add(m.lathe([(0.0, 0.0), (0.085, 0.0), (0.115, 0.022), (0.0, 0.018)], 8, "sign_white",
                      at=(0.82, 0.82 + k * 0.024, 0.08), smooth=False))
    for x, sw in ((1.04, "red"), (1.16, "ochre")):
        t.add(m.tube((x, 0.82, 0.12), (x, 0.98, 0.12), 0.040, sw, segments=6, smooth=False))
        t.add(m.tube((x, 0.98, 0.12), (x, 1.04, 0.12), 0.016, "charcoal", segments=4, smooth=False))
    pot = [(0.0, 0.0), (0.13, 0.015), (0.19, 0.11), (0.17, 0.22), (0.185, 0.24), (0.17, 0.26), (0.05, 0.31),
           (0.0, 0.31)]
    t.add(m.lathe(pot, 8, "black", at=(1.00, 0.87, -0.17)))
    for a in (90, 210, 330):
        x, z = 1.00 + 0.10 * math.cos(math.radians(a)), -0.17 + 0.10 * math.sin(math.radians(a))
        t.add(m.tube((x, 0.82, z), (x, 0.90, z), 0.018, "black", segments=4))
    t.add(m.box(0.975, 1.025, 1.17, 1.21, -0.195, -0.145, "black"))

    # a cooler box, a stack of wood and a bench for those waiting
    t.add(m.box(0.30, 0.82, 0.0, 0.30, -0.30, 0.10, "blue", bevel=0.03))
    t.add(m.box(0.28, 0.84, 0.30, 0.38, -0.32, 0.12, "sign_white", bevel=0.025))
    for i, (x, y) in enumerate(((-1.225, 0.085), (-1.08, 0.085), (-0.935, 0.085), (-1.152, 0.211))):
        t.add(m.tube((x, y, -0.88), (x, y, -0.36 - 0.03 * (i % 2)), 0.085, ("wood_dark", "bark")[i % 2], segments=6,
                     smooth=False))
    t.add(m.box(-0.05, 1.30, 0.42, 0.47, -0.92, -0.62, "wood"))
    for x in (0.02, 1.16):
        t.add(m.box(x, x + 0.07, 0.0, 0.42, -0.89, -0.65, "wood_dark"))
    return t.settle()


def _phone(x, y, z, s, case, screen):
    out = m.box(x - 0.048 * s, x + 0.048 * s, y, y + 0.16 * s, z, z + 0.018, case)
    out += m.box(x - 0.027 * s, x + 0.027 * s, y + 0.022 * s, y + 0.138 * s, z + 0.012, z + 0.040, screen)
    return out


def airtime_kiosk():
    t = m.Thing("shop_kiosk_airtime_a", smooth_angle=42, ao_reach=0.45, ao_strength=0.32)
    half, d, high, wall = 0.98, 0.72, 2.20, "lime"
    wx0, wx1, wy0, wy1 = -0.80, 0.34, 1.05, 1.86
    paint = {"front": ([("interior", [m.rect(wx0 + half, wy0 - 0.08, wx1 + half, wy1 - 0.08)])], ())}
    t.add(m.walls(-half, half, 0.08, high, -d, d, wall, paint=paint))
    t.add(m.box(-half - 0.03, half + 0.03, 0.0, 0.12, -d - 0.03, d + 0.03, "concrete_dark"))
    for x in (-half, half):
        for z in (-d, d):
            t.add(m.box(x - 0.045, x + 0.045, 0.12, high, z - 0.045, z + 0.045, "leaf"))
    # flat iron roof reaching out over the counter
    t.add(m.box(-half - 0.12, half + 0.12, high - 0.005, high + 0.075, -d - 0.12, d + 0.36, "galv", bevel=0.02))
    for x in (-half - 0.04, half + 0.04):
        t.add(m.bar((x, high - 0.42, d), (x, high, d + 0.30), 0.022, "charcoal"))

    # the counter window: a frame, phones on show, a grille above the pass-through
    t.add(m.frame(wx0, wx1, wy0, wy1, d - 0.01, d + 0.09, 0.06, "sign_white"))
    for row, y in enumerate((1.13, 1.45)):
        t.add(m.box(wx0, wx1, y - 0.03, y, d - 0.005, d + 0.055, "wood"))
        for i in range(5):
            t.add(_phone(wx0 + 0.13 + i * 0.22, y - 0.002, d + 0.012, 1.15,
                         ("black", "sign_white", "charcoal")[(i + row) % 3], ("sky", "cream", "sky")[(i + 2 * row) % 3]))
    for i in range(6):
        x = wx0 + (wx1 - wx0) * (i + 0.5) / 6
        t.add(m.bar((x, 1.30, d + 0.085), (x, wy1 + 0.02, d + 0.085), 0.013, "charcoal"))
    t.add(m.bar((wx0 - 0.02, 1.30, d + 0.085), (wx1 + 0.02, 1.30, d + 0.085), 0.013, "charcoal"))
    t.add(m.box(wx0 - 0.12, wx1 + 0.12, wy0 - 0.14, wy0 - 0.06, d - 0.01, d + 0.30, "wood"))

    # painted beside the window: a big telephone and the rising bars of signal
    t.add(_board(0.46, 0.92, 0.90, 1.88, d - 0.004, "sign_white",
                 [("charcoal", [m.rect(0.56, 1.06, 0.80, 1.52)]), ("sky", [m.rect(0.585, 1.11, 0.775, 1.46)])]
                 + [("teal", [m.rect(0.545 + i * 0.095, 1.60, 0.605 + i * 0.095, 1.66 + i * 0.07)])
                    for i in range(3)], frame="teal", deep=0.044))

    # under the counter: repairs, shown with a spanner and a screwdriver
    spanner = [(-0.55, 0.47), (-0.19, 0.47), (-0.13, 0.41), (-0.03, 0.41), (-0.07, 0.47), (-0.11, 0.47),
               (-0.11, 0.55), (-0.07, 0.55), (-0.03, 0.61), (-0.13, 0.61), (-0.19, 0.55), (-0.55, 0.55)]
    driver = [(-0.66, 0.66), (-0.42, 0.66), (-0.42, 0.685), (-0.10, 0.685), (-0.04, 0.70), (-0.04, 0.73),
              (-0.10, 0.745), (-0.42, 0.745), (-0.42, 0.77), (-0.66, 0.77)]
    t.add(_board(-0.82, 0.30, 0.34, 0.86, d - 0.004, "sign_white",
                 [("charcoal", [[(x, y) for x, y in spanner]]), ("teal", [[(x + 0.02, y) for x, y in driver]]),
                  ("orange", [m.ngon(0.13, 0.58, 0.13, 8, 22.5), m.ngon(0.13, 0.58, 0.06, 8, 22.5)])],
                 frame="teal", deep=0.044))

    # a phone painted large on one side wall, a small barred window in the other
    t.add(hang(_board(-0.40, 0.55, 0.40, 1.85, -0.004, "sign_white",
                      [("charcoal", [m.rect(-0.24, 0.68, 0.24, 1.60)]), ("sky", [m.rect(-0.19, 0.80, 0.19, 1.50)]),
                       ("sign_white", [m.rect(-0.06, 0.725, 0.06, 0.755)])], frame="teal", deep=0.044), "left", half))
    t.add(hang(sash(-0.32, 1.25, 0.32, 1.75, bars=4, sill="leaf"), "right", -half))

    # behind: the steel door the owner locks up with, its hasp and padlock, two vents, the electric supply
    a, b, lo, hi = -0.72, 0.04, 0.12, 1.98
    back = m.box(a - 0.06, b + 0.06, hi, hi + 0.06, -0.01, 0.055, "leaf") + m.box(a - 0.06, a, lo - 0.01, hi + 0.01, -0.01, 0.055, "leaf") + m.box(b, b + 0.06, lo - 0.01, hi + 0.01, -0.01, 0.055, "leaf")
    back += m.box(a - 0.01, b + 0.01, lo, hi + 0.01, -0.01, 0.028, "tank_green")
    for y0, y1 in ((0.24, 0.98), (1.10, 1.86)):
        back += m.box(a + 0.09, b - 0.09, y0, y1, 0.02, 0.046, "leaf_dark")
    back += m.box(b - 0.10, b + 0.05, 1.02, 1.07, 0.02, 0.072, "galv") + m.box(b - 0.02, b + 0.05, 0.94, 1.03, 0.05, 0.088, "ochre")
    back += m.box(0.36, 0.74, 1.62, 1.82, -0.01, 0.03, "galv_dark")
    for y in (1.66, 1.71, 1.76):
        back += m.box(0.38, 0.72, y, y + 0.025, 0.02, 0.05, "galv")
    back += m.box(0.42, 0.68, 1.02, 1.36, -0.01, 0.075, "galv") + m.box(0.535, 0.565, 0.10, 1.03, -0.01, 0.03, "galv_dark")
    t.add(hang(back, "back", -d))

    # the board on the roof, on two feet with a stay behind each
    top = high + 0.075
    letters = [("teal", rings) for rings in shopletters.word("AIRTIME", 0.0, top + 0.27, 0.32, stroke=0.23, gap=0.13)]
    t.add(_board(-1.04, top - 0.005, 1.04, top + 0.54, d + 0.18, "sign_white", letters, frame="teal", deep=0.07))
    for x in (-0.70, 0.70):
        t.add(m.box(x - 0.03, x + 0.03, top - 0.01, top + 0.50, d + 0.135, d + 0.185, "charcoal"), m.bar((x, top + 0.42, d + 0.15), (x, top - 0.005, d - 0.32), 0.020, "charcoal"))

    # a stool for the one waiting on a repair
    t.add(m.box(0.50, 0.88, 0.417, 0.47, d + 0.30, d + 0.66, "orange"))
    for x in (0.53, 0.80):
        for z in (d + 0.33, d + 0.58):
            t.add(m.box(x, x + 0.05, 0.0, 0.42, z, z + 0.05, "charcoal"))
    return t.settle()


THINGS = {"shop_stall_fruit_a": fruit_stall, "shop_stall_braai_a": braai_stall,
          "shop_kiosk_airtime_a": airtime_kiosk}
