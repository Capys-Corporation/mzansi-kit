"""Food, in centimetres while it is built (`_done` makes metres of it)."""
import math
import random

import numpy as np

from kit import flesh, mesh as m
from kit.flesh import Flesh


def _new(name, smooth=50, reach=0.22):
    return m.Thing(name, smooth_angle=smooth, ao_reach=reach, ao_strength=0.32)


def _done(t):
    return t.scale(0.01).settle()


def _plate(r=11.0, sw="sign_white", rim=None, y=0.0, at=(0, 0), sides=16):
    """A plate; food lies at y + 0.9."""
    out = m.lathe([(0, 0), (r * .62, 0), (r, 1.5), (r * .97, 1.9), (r * .64, .9), (0, .9)], sides, sw, at=(at[0], y, at[1]),
                  colours=[sw, sw, rim or sw, sw, sw])
    return out


def _board(w, d, sw="wood", high=1.6):
    return m.box(-w / 2, w / 2, 0, high, -d / 2, d / 2, sw, bevel=.35)


def _bowl(r, h, sw, y=0.0, inside=None, foot=.55, sides=14):
    return m.lathe([(0, 0), (r * foot, 0), (r * .86, h * .45), (r, h), (r * .94, h), (r * .80, h * .5), (0, h * .42)], sides, sw,
                   at=(0, y, 0), colours=[sw, sw, sw, sw, inside or sw, inside or sw])


def _pot(r, h, sw, wall=.6, y=0.0, fill=None, level=.86, sides=16):
    """A round pot with something in it."""
    out = m.lathe([(0, 0), (r * .94, 0), (r, h * .10), (r, h), (r - wall, h), (r - wall, h * level), (0, h * level)], sides, sw,
                  at=(0, y, 0), colours=[sw, sw, sw, sw, sw, fill or sw])
    return out


def _stick(p, q, w, sw, tone=0.0):
    """A square chip from p to q."""
    return m.tube(p, q, w, sw, segments=4, smooth=False, phase=45, tone=tone)


def _chips(n, x0, x1, z0, z1, y, long, seed, lift=(60, 88), sw="yellow"):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, z = rnd.uniform(x0, x1), rnd.uniform(z0, z1)
        up, a = math.radians(rnd.uniform(*lift)), rnd.uniform(0, math.tau)
        s = long * rnd.uniform(.8, 1.1)
        d = (math.cos(up) * math.cos(a) * s, math.sin(up) * s, math.cos(up) * math.sin(a) * s)
        out += _stick((x - d[0] / 2, y, z - d[2] / 2), (x + d[0] / 2, y + d[1], z + d[2] / 2), .62, sw, rnd.uniform(-.06, .10))
    return out


def _lumps(n, r, y, size, colours, seed, flat=.7, squash=1.0):
    """Bits of food scattered on a round surface."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a, q = math.tau * i / n * 2.4, r * math.sqrt((i + .4) / n)
        s = size * rnd.uniform(.8, 1.2)
        out += m.blob((q * math.cos(a), y + rnd.uniform(0, s * .3), q * math.sin(a) * squash), (s, s * flat, s * rnd.uniform(.8, 1.1)),
                      colours[i % len(colours)], subdiv=1, jitter=.07, seed=seed + i, smooth=True)
    return out


def _loaf(x0, x1, h, d, sw="bread", cut="cream", soft=1.3):
    """A piece of bread standing on its crust, cut side up."""
    out = m.box(x0, x1, 0, h, -d / 2, d / 2, sw, bevel=soft)
    return m.recolour(out, cut, lambda f, n, c: n[1] > .9)


def bunnychow():
    t = _new("food_bunnychow_a")
    t.add(_plate(12.5, "sign_white", "blue"))
    t.add(m.move(quarter(11.0, 10.8, 10.0, 2.6), -.6, .85))
    f = Flesh()
    f.ball((-.8, 9.9, 0), (4.2, 1.9, 4.1), 1)
    f.tube([(.2, 10.9, 2.6), (.6, 11.0, 4.9), (.8, 9.2, 5.95), (.9, 6.6, 5.9), (1.0, 4.4, 5.7)], [(1.5, 1.0), (1.5, .8), (1.35, .75), (1.0, .7), (.75, .6)], 1.2)
    f.tube([(-2.4, 10.8, 2.6), (-2.6, 10.9, 4.9), (-2.7, 9.6, 5.85), (-2.7, 8.2, 5.7)], [(1.0, .9), (1.0, .7), (.9, .65), (.6, .5)], 1.0)
    bits = [((-2.7, 11.4, 1.0), (1.2, 1.0, 1.1), "yellow"), ((.6, 11.9, -.7), (1.35, 1.1, 1.2), "yellow"), ((-1.1, 11.6, 2.4), (1.3, .95, 1.1), "meat"), ((-2.4, 11.6, -1.5), (1.35, 1.0, 1.2), "meat"),
            ((1.5, 11.4, 1.5), (1.2, .95, 1.2), "meat"), ((-.5, 11.8, .8), (.8, .7, .8), "yellow"), ((.9, 7.6, 6.4), (.8, .9, .55), "meat")]
    bits += [(p, (.6, .3, .45), "leaf") for p in ((-1.5, 11.9, .1), (.3, 11.9, 1.8), (2.0, 11.3, -.4), (-.8, 12.0, -1.9), (-3.4, 11.1, -.4))]
    t.add(stew(f, bits, "tile", .42, 1450))
    crumb = chunk((0, 0, 0), (3.0, 1.9, 2.5), "cream", seed=5, sub=2, square=3.6, rough=.016)           # the crumb that was taken out, dipped once
    crumb = paint(crumb, [("tile", lambda x, y, z: x * .8 + y * .5 + .35 * np.sin(z * 1.7) - 1.75)])
    for q in crumb:
        q.tone = .20 if q.sw == "cream" else 0.0
    t.add(m.move(m.rotate(m.rotate(crumb, "z", 62), "y", -28), 7.9, 3.6, 3.4))
    pile = lambda q: (q.gauss(-8.4, .9), 1.7 + q.uniform(0, .7), q.gauss(3.4, 1.0))                   # carrot sambal
    t.add(m.move(mound(2.3, lambda x, z: 1.2 * (1 - (x * x + z * z) / 6.0), "orange", y=.95, rings=3, sides=12), -8.4, 0, 3.4))
    t.add(shreds(26, pile, 2.6, .17, ("orange", "lamp_amber", "orange", "sign_white", "orange", "leaf"), 5))
    return _done(t)


def kota():
    t = _new("food_kota_a")
    t.add(m.move(paper(18.4, 18.8, 3, 1.5, thick=.5), 0, -.3))
    t.add(m.move(quarter(9.8, 9.4, 7.8, 2.0, wall=.76, seed=4), -2.4, .12))
    x0 = -2.6
    rnd = random.Random(11)
    for i in range(15):                                       # chips at the back
        x, z = x0 - 2.7 + 5.4 * (i % 5) / 4 + rnd.uniform(-.3, .3), -2.6 + .8 * (i // 5) + rnd.uniform(-.2, .2)
        lean = (rnd.uniform(-1.0, 1.0) + (x - x0) * .55, rnd.uniform(5.0, 7.2) - .25 * abs(x - x0), -1.6 + .8 * (i // 5) + rnd.uniform(-.8, .8))
        t.add(slap((x, 6.2, z), m.add((x, 6.2, z), lean), .60, rnd.uniform(-1.2, 1.2), ("yellow", "lamp_amber", "yellow", "ochre")[i % 4], .10))
    f = Flesh().ball((x0, 7.2, .6), (3.4, 1.3, 2.9), 1)       # atchar: mango in oil and chilli
    bits = [((x0 + a, 8.1 + .2 * (i % 2), b), (.85, .55, .7), ("lime", "red", "yellow")[i % 3]) for i, (a, b) in enumerate(((-2.4, .4), (-.9, 1.0), (1.0, .2), (2.4, .9), (-1.6, 2.2), (.4, 2.3), (1.9, 2.3)))]
    t.add(stew(f, bits, "orange", .42, 500))
    for i, (x, turn) in enumerate(((x0 - 1.6, 14), (x0 + 1.9, -12))):                                  # two slices of polony
        p = m.lathe([(0, 0), (2.65, 0), (2.85, .22), (2.65, .44), (0, .44)], 14, "pink", colours=["pink", "maroon", "maroon", "pink"])
        t.add(m.move(m.rotate(m.rotate(p, "x", 78 - 7 * i), "y", turn), x, 8.4 + .3 * i, -.6 + .5 * i))
    cheese = lambda u, v: (x0 + (u - .5) * 6.2 + (v - .5) * .8, *_over(v * 6.0, 8.05, 4.72))
    t.add(sheet(cheese, 4, 10, .32, "yellow"))
    t.add(wors([(x0 - 4.4 + 1.1 * i, 9.35 + .30 * math.sin(i * .5), 1.7 + .5 * math.cos(i * .8)) for i in range(9)], 1.12, "brick_light", 10, 3))      # a russian
    lid = loft([[(x * k, y, z * k) for z, x in ((a, b - 4.4) for a, b in slice_line(9.2, 8.8))] for k, y in ((.93, 0), (1, .25), (1, 1.7), (.93, 1.95))], "bread",
               caps=("cream", "cream"))
    for q in lid:
        q.tone = .22 if q.sw == "cream" else .02
    m.rotate(lid, "x", 90)
    t.add(m.move(m.rotate(m.rotate(lid, "y", 90), "z", 15), 4.75, 4.98, .2))
    return _done(t)


def gatsby():
    t = _new("food_gatsby_a")
    t.add(paper(34.4, 15.6, 5, 3.0, n=10, thick=.8, flat=.86))
    for s in (-1, 1):
        rnd = random.Random(5 + s)
        half = m.move(_half_roll(15.6, .3, False), 0, .42)
        f = Flesh().tube([(1.6, 3.0, .3), (6, 3.05, .4), (11, 3.0, .3), (13.6, 2.95, .1)], [(3.7, 1.1), (4.0, 1.2), (3.9, 1.15), (2.6, .9)], 1)      # masala steak
        for i in range(12):
            f.ball((1.5 + 1.05 * i, 3.4 + .3 * (i % 2), 3.6 * math.sin(i * 2.2)), (1.3, .8, 1.2), .7)
        half += f.skin("meat", [("tile", lambda x, y, z: np.sin(x * 1.9 + s) + np.sin(z * 2.3 + x) - .9)], cell=.6, faces=400)
        leaf = lambda u, v: (.6 + 13.6 * u, 4.95 + .32 * math.sin(u * 38 + v * 3) * (.4 + abs(2 * v - 1)) - .6 * abs(2 * v - 1) ** 3, (v - .5) * 9.6 + .4 * math.sin(u * 27))
        half += sheet(leaf, 18, 4, .22, "lime", tone=lambda i, j: .05 * (i % 2))
        for i in range(20):                                   # slap chips, out at the sides and at the cut
            x, way = .9 + .70 * i, 1 if i % 4 else -1
            out = way * rnd.uniform(4.3, 7.2)
            half += slap((x, 5.6 + .35 * (i % 2), -way * 1.4), (x + rnd.uniform(-2.4, 2.4), 5.2 - .30 * (abs(out) - 4.3) + rnd.uniform(-.5, .5), out), .60, rnd.uniform(.3, 1.0), ("yellow", "yellow", "lamp_amber")[i % 3], .10)
        for z in (-2.6, -.9, .8, 2.5):
            half += slap((3.6, 5.7, z), (-.8 + .25 * abs(z), 5.2 + .15 * z, z * 1.1), .60, .5, "yellow", .12)
        half += m.move(m.rotate(_half_roll(15.6, .3, True), "x", 5), 0, 5.65, -.3)
        t.add(m.move(m.rotate(half if s > 0 else m.mirror_x(half), "y", s * 15), s * .7, 0, 1.7))
    for i, (x, z, a) in enumerate(((-2.0, 6.2, 20), (.6, 5.2, -35), (2.8, 6.4, 5))):                    # a few that fell out
        t.add(m.move(m.rotate(slap((-2.4, 1.0, 0), (2.4, 1.0, 0), .58, .3, "yellow", .1), "y", a), x, 0, z))
    return _done(t)


def _dough(at, r, sw="bread", seed=1, flat=.72):
    return m.blob(at, (r, r * flat, r * .94), sw, subdiv=2, jitter=.012, seed=seed, smooth=True)


def vetkoek():
    t = _new("food_vetkoek_a")
    t.add(_plate(12.5, "sky", "sign_white"))
    t.add(_vet((-5.1, 4.35, -3.4), 4.7, 2), _vet((5.0, 4.4, -3.5), 4.6, 5, -.03))
    rnd = random.Random(4)
    ring = lambda q, y, rough=.0: [(q * 5.0 * math.sin(math.tau * k / 20) * (1 + .03 * math.sin(3 * math.tau * k / 20)), y + rnd.uniform(-rough, rough), q * 4.7 * math.cos(math.tau * k / 20)) for k in range(20)]
    low = [ring(.55, 0), ring(.86, .8), ring(1.0, 2.0), ring(.98, 2.9), ring(.90, 3.1, .08), ring(.5, 3.0)]
    t.add(m.move(loft(low, "ochre", colour=lambda i, k: ("ochre", "ochre", "sand", "bread", "cream")[i], caps=("ochre", "cream")), 0, .9, 5.0))
    f = Flesh().ball((0, 4.6, 5.5), (4.5, 1.1, 4.4), 1)       # the mince
    bits = []
    for i in range(34):
        a, q = i * 2.4, math.sqrt((i + .5) / 34)
        x, z = 4.5 * q * math.cos(a), 5.8 + 4.5 * q * math.sin(a)
        if z > 3.4:
            bits.append(((x, 5.0 + .8 * (1 - q * q) + rnd.uniform(-.1, .25), z), (.75, .62, .72), ("meat", "brick", "meat", "orange", "brick", "meat", "leaf")[i % 7]))
    t.add(stew(f, bits, "meat", .42, 1150, k=.35))
    top = [ring(.5, .1), ring(.93, 0), ring(1.0, .35), ring(1.0, 1.2), ring(.86, 2.6), ring(.5, 3.5), [(0, 3.7, 0)]]
    lid = loft(top, "ochre", colour=lambda i, k: ("cream", "bread", "sand", "ochre", "ochre", "ochre")[i], tone=lambda i, k: .22 if i == 0 else 0.0, caps=("cream", None))
    t.add(m.move(m.rotate(lid, "x", -30), 0, 6.1, 3.4))
    return _done(t)


def _twist(x, z, y, long, seed=0):
    """Two strands of dough round each other, shiny with syrup."""
    f = Flesh()
    for phase in (0, math.pi):
        pts, fat = [], []
        for i in range(19):
            q = i / 18
            w = 1.35 * math.sin(math.pi * min(1, max(0, .07 + q * .86))) ** .5
            a = phase + q * math.tau * 1.6
            pts.append((x - long / 2 + long * q, y + w * math.cos(a) * .85, z + w * math.sin(a)))
            fat.append(1.0 + .32 * w)
        f.tube(pts, fat, .22)
    shine = lambda px, py, pz: np.sin((px + long) * 2.1) * .5 + (py - y) - 1.7
    return f.skin("ochre", [("lamp_amber", shine)], cell=.43, faces=960)


def koeksister():
    t = _new("food_koeksister_a", 60)
    t.add(_plate(11.5, "sign_white", "lamp_amber"))
    t.add(m.rotate(_twist(0, -3.9, 3.0, 13.5), "y", 8))
    t.add(m.rotate(_twist(0, 3.6, 3.0, 13.5), "y", -6))
    t.add(m.rotate(_twist(0, 0, 6.6, 13.0), "y", 22))
    return _done(t)


def koesister():
    t = _new("food_koesister_a", 60)
    t.add(_plate(11.5, "teal", "sign_white"))
    rnd = random.Random(3)
    for i, (x, z, y, turn) in enumerate(((-4.0, -3.4, 3.2, 20), (4.2, -3.0, 3.2, -30), (-3.6, 4.0, 3.2, -12), (4.0, 3.9, 3.2, 35), (0, .4, 6.45, 5))):
        R = (3.9, 2.5, 2.7)
        out = chunk((0, 0, 0), R, "wood", seed=i + 2, sub=2, square=2.2, rough=.012)
        for k in range(70):                                   # coconut, fine and all over: each flake a sliver with four faces
            up = 1 - 1.3 * (k + .5) / 70
            a, s = k * 2.4 + rnd.uniform(-.4, .4), math.sqrt(1 - up * up)
            n = (s * math.cos(a), up, s * math.sin(a))
            p = (n[0] * R[0], n[1] * R[1], n[2] * R[2])
            side = m.norm(m.cross(n, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))))
            over, l = m.cross(n, side), rnd.uniform(.34, .60)
            q = [m.add(p, m.add(m.mul(side, u * l), m.add(m.mul(over, v), m.mul(n, w)))) for u, v, w in ((-1, .02, -.03), (.2, .16, -.04), (.2, -.14, -.04), (1, 0, .10), )]
            tip, part = m.add(p, m.add(m.mul(side, .1 * l), m.mul(n, .13))), m.new_part()
            fs = [[q[0], q[1], tip], [q[1], q[3], tip], [q[3], q[2], tip], [q[2], q[0], tip], [q[0], q[2], q[3], q[1]]]
            out += m.outward([m.Face(c, "sign_white", .08, "main", False, part) for c in fs])
        t.add(m.move(m.rotate(out, "y", turn), x, y, z))
    return _done(t)


def _coil(r0, r1, turns, y, thick, sw="sausage", sides=10, n=52):
    pts = []
    for i in range(n):
        s = i / (n - 1)
        a, r = s * turns * math.tau, r0 + (r1 - r0) * s
        pts.append((r * math.cos(a), y, r * math.sin(a)))
    return m.path_tube(pts, thick, sw, sides=sides)


def boerewors():
    t = _new("food_boerewors_coil_a", 65)
    t.add(_board(30, 25))
    n, pts = 54, []
    for i in range(n):                                        # the outer end runs on in the same line and tapers off
        s = i / (n - 1)
        a, r = (.25 + s * 3.05) * math.tau, 1.5 + 8.0 * s + 1.6 * max(0, s - .93) / .07
        pts.append((r * math.cos(a) + 1.4, 2.82, r * math.sin(a)))
    t.add(wors(pts, 1.28, sides=10, seed=6))
    t.add(m.move(m.rotate(knife(20.0), "y", 90), -12.2, 1.55, 10.2))
    return _done(t)


def boerieroll():
    t = _new("food_boerewors_roll_a", 60)
    t.add(paper(20.0, 13.4, 9, 1.0))
    line = [(-3.9, 2.4), (-3.7, 1.1), (-2.4, .15), (0, 0), (2.4, .15), (3.7, 1.1), (3.9, 2.4), (3.6, 3.9), (2.7, 4.55), (1.9, 4.1), (1.4, 2.7), (0, 2.2), (-1.4, 2.7), (-1.9, 4.1), (-2.7, 4.55), (-3.6, 3.9)]
    rows = [[(x, 2.0 + (y - 2.0) * k, z * k) for z, y in line] for x, k in ((-8.3, .60), (-7.9, .84), (-6.8, .97), (-3, 1.0), (1, 1.02), (4, 1.0), (6.8, .97), (7.9, .84), (8.3, .60))]
    t.add(m.move(loft(rows, "bread", colour=lambda i, k: "cream" if 8 <= k <= 13 else None, tone=lambda i, k: .2 if 8 <= k <= 13 else (.04 if k in (1, 2, 3, 4) else -.03), caps=("bread", "bread")), 0, .12))
    curve = lambda x: (x, 4.15 + .010 * x * x, .75 * math.sin(x * .30))
    t.add(wors([curve(-9.0 + 18.0 * i / 15) for i in range(16)], 1.42, sides=10, seed=3))
    f = Flesh()                                               # tomato and onion relish on top
    f.tube([m.add(curve(x), (0, 1.35, 0)) for x in (-6.2, -3, 0, 3, 6.0)], [(1.0, .5), (1.35, .6), (1.4, .6), (1.3, .6), (.9, .45)], .8)
    bits = [(m.add(curve(-5.6 + .95 * i), (0, 1.75, 1.0 * math.sin(i * 2.1))), (.72, .42, .62), ("lamp_red", "orange", "red")[i % 3]) for i in range(13)]
    t.add(stew(f, bits, "tile", .36, 620, k=.4))
    t.add(shreds(24, lambda q: m.add(curve(q.uniform(-5.4, 5.4)), (0, 1.86 + q.uniform(-.05, .1), q.uniform(-.7, .7))), 2.5, .17, ("cream", "sand", "cream", "ochre"), 8, curl=.75, lie=.08))
    return _done(t)


def _chop(x, y, z, turn, k=1.0):
    lean = [(-4.6, -1.0), (-3.0, -3.2), (.2, -3.8), (3.2, -2.4), (4.2, .3), (3.0, 2.6), (.4, 3.2), (-1.6, 1.8), (-3.4, 1.2)]
    out = m.prism([(a * k, b * k) for a, b in lean], 0, 1.7, "meat", axis="y", bevel=.35)
    out += m.prism([(a * k * 1.10, b * k * 1.10) for a, b in ((-3.0, -3.2), (.2, -3.8), (3.2, -2.4), (4.2, .3), (3.82, .27), (2.91, -2.18), (.18, -3.45), (-2.73, -2.91))], .1, .5, "cream", axis="y")
    out += m.tube((-6.0 * k, .9, -.2 * k), (-2.0 * k, 1.5, .2 * k), .75, "sign_white", segments=8)
    return m.move(m.rotate(out, "y", turn), x, y, z)


def braaigrid():
    t = _new("food_braai_grid_a")
    W, D, y = 17.0, 12.0, .55
    t.add(m.path_tube([(-W, y, 0), (-W, y, -D), (W, y, -D), (W, y, D), (-W, y, D), (-W, y, -.1)], .42, "steel", sides=6))
    for i in range(1, 12):
        x = -W + 2 * W * i / 12
        t.add(m.bar((x, y, -D), (x, y, D), .26, "steel"))
    t.add(m.bar((-W, y - .25, 0), (W, y - .25, 0), .26, "steel"))
    for x in (-2.0, 2.0):
        t.add(m.tube((x, y, D), (x * .7, 1.35, D + 12), .40, "steel", segments=5))
    t.add(m.box(-2.3, 2.3, .15, 2.35, D + 11, D + 22, "wood", bevel=.6))
    t.add(_chop(-10.0, .7, -5.0, 15), _chop(-9.8, .7, 5.2, -160))
    spiral = [((1.3 + 4.4 * i / 27) * math.cos(i / 27 * 2.1 * math.tau) + 1.6, 1.75, (1.3 + 4.4 * i / 27) * math.sin(i / 27 * 2.1 * math.tau) - 4.4) for i in range(28)]
    t.add(wors(spiral, 1.08, sides=8, seed=4))
    for z in (4.4, 7.4):
        t.add(wors([(-3.4 + 2.1 * i, 1.75, z + .8 * math.sin(i * .8)) for i in range(5)], 1.08, sides=8, seed=int(z)))
    for x, z, a in ((12.2, -7.4, 74), (12.0, -1.4, 82), (12.3, 4.6, 76)):
        t.add(_drumstick((x, 2.45, z), a))
    return _done(t)


def sosaties():
    t = _new("food_sosaties_a")
    t.add(m.lathe([(0, 0), (9, 0), (13.5, 1.4), (13.1, 1.9), (9, .8), (0, .8)], 20, "sign_white", colours=["sign_white", "sign_white", "blue", "sign_white", "sign_white"]))
    rnd = random.Random(2)
    row = ("meat", "onion", "apricot", "meat", "pepper", "meat", "onion", "apricot", "meat", "pepper", "meat")
    for k, z in enumerate((-5.0, 0.0, 5.0)):
        y = 2.95
        t.add(m.tube((-13.0, y, z), (13.0, y, z), .24, "sand", segments=5), m.lathe([(0, 0), (.24, 0), (0, 1.2)], 6, "sand", at=(13.0, y, z), axis="x", exact=True))
        x = -10.2
        for i, what in enumerate(row[k:] + row[:k]):
            a = rnd.uniform(0, 360)
            if what == "meat":
                w = rnd.uniform(2.5, 2.9)
                piece = chunk((0, 0, 0), (w / 2 + .1, rnd.uniform(1.85, 2.15), rnd.uniform(1.85, 2.2)), "meat", seed=i + 20 * k, square=3.2, rough=.035)
                for q in piece:                               # browned edges
                    q.tone = rnd.uniform(-.05, .05)
            elif what == "onion":                             # two layers, one in the other
                w = 1.1
                piece = m.lathe([(0, -.45), (1.6, -.45), (1.95, .0), (1.6, .25), (0, .1)], 7, "purple", axis="x", colours=["sign_white", "purple", "purple", "sign_white"])
                m.rotate(piece, "z", rnd.uniform(-9, 9))
            elif what == "apricot":
                w = 1.35
                piece = m.lathe([(0, -.55), (1.3, -.6), (1.85, 0), (1.3, .6), (0, .35)], 7, "orange", axis="x", colours=["lamp_amber", "orange", "orange", "lamp_amber"])
                m.rotate(piece, "z", rnd.uniform(-8, 8))
            else:
                w, sw = .95, ("lamp_green", "lamp_red")[(i + k) % 2]
                piece = m.box(-.42, .42, -1.9, 1.9, -1.6, 1.6, "leaf" if sw == "lamp_green" else "lamp_red", bevel=.35)
                for q in piece:                               # a bent bit of pepper
                    q.pts = [(p[0] + .10 * p[2] ** 2 - .15, p[1], p[2]) for p in q.pts]
            t.add(m.move(m.rotate(piece, "x", a if what != "meat" else a % 24 - 12), x + w / 2, y, z))
            x += w
    return _done(t)


def _spoon(p, q, sw="wood"):
    d = m.norm(m.sub(q, p))
    out = m.tube(p, m.sub(q, m.mul(d, 1.0)), .55, sw, segments=8)
    return out + m.blob(q, (2.0, 1.0, 1.6), sw, subdiv=0, smooth=True)


def pap():
    t = _new("food_pap_pot_a")
    pot = [(0, 0), (9.6, 0), (10.4, .9), (10.5, 12.0), (10.8, 12.2), (10.8, 12.6), (9.9, 12.6), (9.85, 9.0), (0, 9.0)]
    t.add(m.lathe(pot, 18, "steel", colours=["galv_dark", "galv_dark", "steel", "galv", "galv", "galv", "galv_dark", "sign_white"]))
    rnd = random.Random(5)
    lumps = [(rnd.uniform(-7.4, 7.4), rnd.uniform(-7.4, 7.4), rnd.uniform(.5, 1.3), rnd.uniform(1.2, 2.2)) for _ in range(34)]

    def high(x, z):                                           # stiff pap: lumps, cracks, and the hole the spoon made
        r = math.hypot(x, z)
        h = .9 + 2.5 * (1 - (r / 9.9) ** 3)
        h += max(b * max(0, 1 - ((x - a) ** 2 + (z - c) ** 2) / d ** 2) ** .6 for a, c, b, d in lumps)
        return h - 2.6 * math.exp(-((x - 2.9) ** 2 + (z - 1.4) ** 2) / 4.5)
    t.add(mound(9.9, high, "sign_white", y=8.6, rings=11, sides=36, seed=3, rough=.10, tone=lambda i, k: rnd.uniform(-.03, .03)))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 10.2, 9.6, -2.6), (s * 13.0, 10.2, -2.0), (s * 13.0, 10.2, 2.0), (s * 10.2, 9.6, 2.6)], .55, "charcoal", sides=6))
        for z in (-2.6, 2.6):
            t.add(m.tube((s * 10.2, 9.6, z), (s * 10.75, 9.6, z), .95, "charcoal", segments=7))
    big = spoon(19.5, 2.3, .8, 6.0, "wood", .72, .95, .3, .6)                                           # the wooden spoon, standing in it
    t.add(m.move(m.rotate(m.rotate(m.move(big, 0, 0, 0), "z", 64), "y", 24), 1.2, 7.6, 2.0))
    return _done(t)


def chakalaka():
    t = _new("food_chakalaka_bowl_a")
    bowl = [(0, 0), (4.6, 0), (4.8, .7), (6.4, 1.5), (7.8, 2.8), (8.8, 4.5), (9.3, 6.2), (9.5, 7.2), (9.2, 7.4), (8.8, 6.9), (8.2, 4.8), (0, 4.4)]
    t.add(m.lathe(bowl, 32, "blue", colours=["blue"] * 7 + ["sign_white"] * 4))
    rnd = random.Random(6)
    f = Flesh().ball((0, 5.4, 0), (8.35, 3.0, 8.35), 1)
    top = lambda x, z: 5.4 + 3.0 * math.sqrt(max(.02, 1 - (x * x + z * z) / 8.35 ** 2))
    bits = []
    for i in range(44):
        a, r = i * 2.4 + .5, 7.7 * math.sqrt((i + .5) / 44)
        x, z = r * math.cos(a), r * math.sin(a)
        what = ("sand", "red", "sand", "leaf", "sand", "lamp_amber")[i % 6]                         # beans, tomato, green pepper
        size = (1.15, .72, .76) if what == "sand" else (.95, .5, .8)
        bits.append(((x, top(x, z) + .12, z), size if i % 2 else (size[2], size[1], size[0]), what))
    t.add(stew(f, bits, "tile", .42, 1750, k=.35))
    heap = lambda q: (lambda a, r: (r * math.cos(a), top(r * math.cos(a), r * math.sin(a)) + .42, r * math.sin(a)))(q.uniform(0, math.tau), 7.0 * math.sqrt(q.random()))
    t.add(shreds(76, heap, 2.6, .20, ("orange", "lamp_amber", "orange", "ember", "leaf"), 12, curl=.4, lie=.18))      # grated carrot
    s = spoon(15.0, 1.75, .8, 5.0, "galv", .36, .8, 1.0, .28)
    t.add(m.move(m.rotate(m.rotate(s, "z", 27), "y", 20), .4, 8.2, 1.6))
    return _done(t)


def potjie():
    t = _new("food_potjie_a")
    pot = [(0, 6.0), (7, 6.4), (12.6, 10.5), (14.2, 16), (13.0, 22), (12.4, 24.5), (13.6, 26), (11.6, 26), (11.0, 25), (0, 25)]
    t.add(m.lathe(pot, 14, "charcoal"))
    for a in (90, 210, 330):
        x, z = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.add(m.tube((x * 9.0, 9.5, z * 9.0), (x * 12.0, 0, z * 12.0), 1.7, "charcoal", segments=6, r1=1.1))
    t.add(m.lathe([(0, 26.0), (12.8, 26.0), (13.0, 27.2), (8, 29.4), (1.6, 30.2), (1.3, 31.4), (2.3, 32.4), (0, 33.2)], 14, "black"))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 12.4, 22.2, -1.6), (s * 16.0, 22.8, -1.2), (s * 16.0, 22.8, 1.2), (s * 12.4, 22.2, 1.6)], .7, "charcoal", sides=8))
    handle = [(16.0 * math.cos(math.pi * i / 10), 22.8 + 0.0 + 15.5 * math.sin(math.pi * i / 10) * .30, 0) for i in range(11)]
    t.add(m.path_tube([(x, y - .2, 14.0 * math.sin(math.pi * i / 10)) for i, (x, y, z) in enumerate(handle)], .5, "steel", sides=5))
    return _done(t)


def _samoosa(x, y, z, turn, tip=0.0, k=1.0):
    p = [(-4.6 * k, -2.7 * k), (4.6 * k, -2.7 * k), (0, 5.3 * k)]
    out = m.prism(p, 0, 2.4 * k, "bread", axis="y", bevel=.8 * k)
    return m.move(m.rotate(m.rotate(out, "z", tip), "y", turn), x, y, z)


def samoosas():
    t = _new("food_samoosas_a")
    t.add(_plate(12, "maroon", "sign_white", sides=18))
    t.add(_samoosa(-4.9, .9, -4.6, 25), _samoosa(4.7, .9, -4.8, 170), _samoosa(-5.2, .9, 3.2, 80), _samoosa(5.4, .9, 2.8, -20))
    t.add(_samoosa(-.2, 3.2, -1.2, 205, 4))
    t.add(m.lathe([(0, .85), (1.5, .85), (2.4, 1.9), (2.7, 3.3), (2.35, 3.3), (2.05, 2.5), (0, 2.5)], 12, "sign_white", at=(.3, 0, 7.4), colours=["sign_white"] * 5 + ["red"]))
    return _done(t)


def roti():
    t = _new("food_roti_a", 60)
    t.add(_plate(13.0, "sign_white", "ochre", sides=18))
    t.add(m.move(m.rotate(_roti_half(3), "y", 24), -4.1, 0, -1.4))
    t.add(m.move(m.rotate(_roti_half(8), "y", 48), 5.0, 0, -2.4))
    t.add(m.lathe([(0, .85), (1.5, .85), (2.4, 2.0), (2.6, 3.2), (2.25, 3.2), (1.95, 2.5), (0, 2.5)], 12, "teal", at=(-.6, 0, 7.9), colours=["teal"] * 5 + ["lamp_amber"]))
    return _done(t)


def biryani():
    t = _new("food_biryani_pot_a")
    pot = [(0, 0), (14.6, 0), (15.9, 1.4), (16, 14.4), (16.4, 14.6), (16.4, 15.0), (15.3, 15.0), (15.25, 11.4), (0, 11.4)]
    t.add(m.lathe(pot, 18, "galv", colours=["galv_dark", "galv_dark", "galv", "galv", "galv", "galv", "galv_dark", "yellow"]))
    rnd = random.Random(5)
    high = lambda x, z: .8 + 4.0 * max(0, 1 - (x * x + z * z) / 15.3 ** 2) ** .75
    grain = [[rnd.choice(("yellow", "yellow", "yellow", "cream", "cream")) for _ in range(34)] for _ in range(14)]
    t.add(mound(15.25, high, "yellow", y=11.3, rings=10, sides=34, seed=4, rough=.20, smooth=False, colour=lambda i, k: grain[i][k], tone=lambda i, k: .14 + .04 * ((i * 7 + k * 3) % 3 - 1)))
    on = lambda a, r, up=0.0: (r * math.cos(a), 11.3 + high(r * math.cos(a), r * math.sin(a)) + up, r * math.sin(a))
    t.add(grains(150, lambda q: on(q.uniform(0, math.tau), 14.2 * math.sqrt(q.random()), .02), 1.7, ("sign_white", "yellow", "cream", "sign_white", "lamp_amber"), 8, .26))
    for i, (a, r) in enumerate(((.4, .6), (.2, 6.4), (1.5, 9.6), (2.3, 5.9), (3.5, 9.8), (4.2, 5.4), (5.4, 9.4), (.75, 11.6))):      # meat and potato
        sw = ("lamp_amber", "meat", "wood")[i % 3]
        t.add(chunk(on(a, r, .35), (2.3, 1.35, 1.8), sw, seed=i, square=2.7, rough=.06, turn=(0, 50 * i, 0)))
    for a, r, turn in ((2.9, 9.0, 10), (4.75, 9.2, 80), (.05, 10.4, 200)):                             # half an egg, cut side up
        egg = m.lathe([(0, -1.5), (1.4, -1.1), (2.05, .0), (2.0, .55), (1.08, .62), (0, .78)], 14, "sign_white", colours=["sign_white"] * 4 + ["lamp_amber"])
        for q in egg:
            q.pts = [(p[0] * 1.25, p[1], p[2]) for p in q.pts]
        t.add(m.move(m.rotate(m.rotate(egg, "y", turn), "z", -12 * math.cos(a)), *on(a, r, .35)))
    t.add(shreds(22, lambda q: on(q.uniform(0, math.tau), 11.5 * math.sqrt(q.random()), .22), 3.0, .20, ("wood", "wood_dark", "ochre"), 4, curl=.7, lie=.1))         # fried onion
    for i in range(9):                                        # coriander leaves
        a, r = i * 2.4 + 1, 3.6 * math.sqrt(i + .6)
        leaf = m.prism([(-1.0, 0), (-.5, .55), (.1, .35), (.5, .7), (1.1, 0), (.5, -.7), (.1, -.35), (-.5, -.55)], 0, .22, "leaf", axis="y")
        t.add(m.move(m.rotate(m.rotate(leaf, "x", rnd.uniform(-14, 14)), "y", i * 77), *on(a, r, .12)))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 15.6, 11.0, -3.2), (s * 18.6, 11.8, -2.4), (s * 18.6, 11.8, 2.4), (s * 15.6, 11.0, 3.2)], .7, "charcoal", sides=6))
    return _done(t)


def melktert():
    t = _new("food_melktert_a", 40)
    t.add(m.lathe([(0, 0), (12.9, 0), (13.4, .5), (13.4, 1.0), (12.7, 1.0), (12.5, .7), (0, .7)], 20, "steel"))
    a0, a1, n = 62, 362, 50                                   # a slice is out, to the front
    base, r, top = .65, 11.0, 4.0
    crust = [(0, base), (r + .1, base), (r + .85, top + .25), (r + .65, top + .62), (r + .15, top + .62), (r - .15, top + .1), (r - .15, base + .5), (0, base + .5)]
    t.add(turned(crust, a0, a1, 100, "bread", wave=lambda k, a: .20 * math.cos(36 * a) if k in (2, 3, 4) else 0, tone=lambda i, k: .05 if k in (2, 3, 4) else -.02))
    arc = [((r - .15) * math.sin(math.radians(a0 + (a1 - a0) * i / n)), (r - .15) * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    rnd, dust, lies = random.Random(1), [], []
    while len(dust) < 120:                                    # cinnamon, dusted flat on the custard
        a, q = math.radians(rnd.uniform(a0 + 3, a1 - 3)), 10.2 * rnd.random() ** .72
        if q < 1.4:
            continue
        s = rnd.uniform(.16, .40) * (1.3 - q / 16)
        if min(abs(q * math.sin(a - math.radians(b))) if math.cos(a - math.radians(b)) > 0 else 9 for b in (a0, a1)) < s + .1:
            continue
        x, y = q * math.sin(a), q * math.cos(a)
        if any(math.hypot(x - u, y - v) < s + w + .04 for u, v, w in lies):
            continue
        lies.append((x, y, s))
        dust.append(("wood" if rnd.random() < .6 else "ochre", [m.ngon(x, y, s, 5, rnd.uniform(0, 72), s * rnd.uniform(.6, 1))]))
    t.add(m.prism(arc + [(0, 0)], base + .5, top, "cream", axis="y", tone=.16, paint_hi=dict(regions=dust), smooth=False))
    return _done(t)


def malva():
    t = _new("food_malva_pudding_a")
    bowl = [(0, 0), (4.4, 0), (4.7, .6), (7.4, 1.6), (9.2, 4.2), (9.0, 4.6), (8.6, 4.2), (6.9, 2.2), (4.0, 1.5), (0, 1.4)]
    t.add(m.lathe(bowl, 32, "sign_white", colours=["sign_white"] * 4 + ["teal"] + ["sign_white"] * 4))
    cake = chunk((0, 0, 0), (4.3, 2.75, 3.7), "ochre", seed=3, sub=3, square=5.0, rough=.012)
    rnd = random.Random(4)
    pores = [(rnd.uniform(-4.0, 4.0), rnd.uniform(-2.3, 1.2), rnd.choice((-1, 1)) * 3.6, rnd.uniform(.7, 1.1)) for _ in range(22)] + [(rnd.choice((-1, 1)) * 4.2, rnd.uniform(-2.3, 1.2), rnd.uniform(-3.2, 3.2), rnd.uniform(.7, 1.1)) for _ in range(16)]
    cake = paint(cake, [("wood", lambda x, y, z: y - 1.55 + .16 * np.sin(x * 1.6) + .16 * np.sin(z * 2.1 + 1)), ("wood", spots(pores, .46, .34))])
    t.add(m.move(m.rotate(cake, "y", 24), -.6, 4.15, -.3))
    f = Flesh().ball((0, 2.25, 0), (6.9, .5, 6.9), 1)          # custard: over the cake, down its side and all round it
    f.ball((-.5, 7.0, -.2), (3.2, .75, 2.7), .8).ball((1.0, 7.0, 1.0), (2.2, .7, 2.0), .8)
    f.tube([(.4, 7.1, 1.6), (1.0, 6.8, 3.3), (1.45, 5.3, 4.05), (1.7, 3.6, 4.5), (1.9, 2.4, 5.0)], [(1.7, .6), (1.7, .6), (1.4, .6), (1.4, .6), (1.8, .4)], 1.0)
    f.tube([(-2.6, 7.1, .4), (-3.6, 6.8, 1.6), (-4.0, 5.7, 2.2), (-4.1, 4.6, 2.4)], [(1.1, .6), (1.1, .6), (.9, .6), (.6, .5)], .9)
    f.tube([(1.8, 7.1, -.8), (3.4, 6.8, -1.4), (3.95, 5.5, -1.7), (4.0, 4.4, -1.75)], [(1.1, .6), (1.1, .6), (.8, .6), (.5, .5)], .9)
    t.add(f.skin("yellow", [], cell=.45, faces=1000, tone=.20))
    s = spoon(12.6, 1.7, .7, 4.6, "galv", .36, .8, .9, .28)
    t.add(m.move(m.rotate(m.rotate(s, "z", 17), "y", -30), 3.7, 3.4, 2.1))
    return _done(t)


def biltong():
    t = _new("food_biltong_rail_a", 45)
    for x in (-24, 24):
        t.add(m.box(x - 1.3, x + 1.3, 2, 43.4, -1.3, 1.3, "wood"), m.box(x - 1.6, x + 1.6, 0, 2.4, -9, 9, "wood_dark", bevel=.4))
    t.add(m.tube((-25.5, 44, 0), (25.5, 44, 0), 1.0, "wood_dark", segments=9))
    rnd = random.Random(8)
    for i in range(8):
        x = -19 + 38 * i / 7
        long, w = rnd.uniform(19, 27), rnd.uniform(1.9, 2.6)
        t.add(m.path_tube([(x, 45.4, 0), (x, 42.0, 1.3), (x, 39.2, .4)], .28, "steel", sides=4))
        shape = [(x - w * .5, 40), (x + w * .6, 40), (x + w, 34), (x + w * .8, 40 - long * .7), (x + w * .2, 40 - long), (x - w * .5, 40 - long * .93),
                 (x - w * .9, 40 - long * .5)]
        strip = m.prism(shape, -.9, .9, ("meat", "maroon")[i % 2], bevel=.35)
        t.add(m.rotate(strip, "y", rnd.uniform(-35, 35), about=(x, 0, 0)))
    return _done(t)


def mealies():
    t = _new("food_mealies_roasted_a", 60)
    t.add(_plate(13, "sign_white", "leaf"))
    rnd = random.Random(12)
    for z, turn in ((-3.4, 6), (3.2, -9)):
        cob = m.lathe([(0, -9), (1.5, -8.2), (2.2, -6), (2.3, 0), (1.9, 5), (.9, 8.4), (0, 8.8)], 12, "ochre", axis="x")
        for j in range(20):                                                       # every kernel
            x = -8.0 + .84 * j
            r = 2.42 * min(1, (1 - ((x + 1.2) / 10.6) ** 2) ** .5 * 1.04)
            for i in range(12):
                a = math.tau * (i + .5 * (j % 2)) / 12
                burnt = math.sin(j * .9 + z) + math.sin(i * 1.3 + j * .4) + rnd.uniform(-.6, .6) > 1.25
                k = m.box(-.40, .40, -.3, .34, -.52 * r / 2.42, .52 * r / 2.42, "wood" if burnt else ("yellow", "lamp_amber")[rnd.random() < .3])
                k = [f for f in k]
                for f in k:                                                       # rounder towards the outside
                    f.pts = [(px * (.72 if py > 0 else 1), py, pz * (.72 if py > 0 else 1)) for px, py, pz in f.pts]
                cob += m.move(m.rotate(m.move(k, 0, r, 0), "x", math.degrees(a)), x, 0, 0)
        cob += m.tube((-8.6, 0, 0), (-12.4, .2, 0), .9, "cream", segments=9)
        for a in (-1, 1):
            cob += _leaf((-8.6, 0, a * 1.2), (-11.5, .9, a * 3.2), (-16.0, -1.0, a * 5.0), 1.9, "lime")
        cob += _leaf((-8.6, 1.2, 0), (-12, 2.0, .4), (-16.6, .4, 1.0), 1.9, "leaf")
        t.add(m.move(m.rotate(cob, "y", turn), 1.5, 3.6, z))
    return _done(t)


def tea_cup():
    t = _new("food_tea_cup_a")
    t.add(m.lathe([(0, 0), (4.5, 0), (7.8, 1.0), (7.5, 1.4), (4.4, .7), (0, .7)], 14, "sign_white", colours=["sign_white", "sign_white", "teal", "sign_white", "sign_white"]))
    t.add(m.lathe([(0, .5), (2.6, .5), (3.9, 2.8), (4.3, 7.2), (3.95, 7.2), (3.7, 6.2), (0, 6.2)], 14, "sign_white",
                  colours=["sign_white", "sign_white", "teal", "sign_white", "sign_white", "brick"]))
    t.add(m.path_tube([(3.9, 6.0, 0), (5.6, 6.3, 0), (6.7, 5.7, 0), (6.8, 4.5, 0), (6.0, 3.5, 0), (4.9, 3.0, 0), (3.6, 2.8, 0)], .5, "sign_white", sides=10, up=(0, 0, 1)))
    for a, b in (((-1.2, 6.0, 2.6), (-1.4, 7.6, 3.9)), ((-1.4, 7.6, 3.8), (-1.65, 6.6, 4.8)), ((-1.65, 6.7, 4.8), (-1.7, 4.8, 4.8))):
        t.add(m.tube(a, b, .14, "cream", segments=4))
    t.add(m.box(-2.9, -.7, 2.6, 5.0, 4.6, 4.95, "red"))
    t.add(m.lathe([(0, .9), (1.7, .9), (1.8, 1.4), (1.6, 1.9), (0, 2.0)], 12, "bread", at=(5.4, 0.2, 3.4)))   # a biscuit and a rusk
    t.add(m.box(-6.8, -5.0, .9, 2.4, -2.4, 3.2, "bread", bevel=.35))
    return _done(t)


def crate():
    """A plastic crate with open sides, two rows of four bottles."""
    t = _new("food_cooldrink_crate_a", 50)
    W, D, H = 20.4, 14.4, 17.4
    edge = m.ngon(0, 0, 1, 4, 45)
    line = lambda w, d, c=1.9: [(w, -d + c), (w, d - c), (w - c * .3, d - c * .3), (w - c, d), (-w + c, d), (-w + c * .3, d - c * .3), (-w, d - c), (-w, -d + c), (-w + c * .3, -d + c * .3), (-w + c, -d), (w - c, -d), (w - c * .3, -d + c * .3)]
    at = lambda w, d, y: [(x, y, z) for x, z in line(w, d)]
    for y0, y1 in ((0, 4.8), (7.2, 9.6), (13.0, H)):          # three bands all round
        t.add(loft([at(W, D, y0), at(W, D, y1), at(W - 1.3, D - 1.3, y1), at(W - 1.3, D - 1.3, y0)], "red", loop=True, smooth=False, tone=lambda i, k: -.05 if i == 2 else 0.0))
    for s in (-1, 1):
        for x in (-W + .65, -W * .34, W * .34, W - .65):
            if abs(x) < W * .5:
                t.add(m.box(x - 1.1, x + 1.1, .3, H - .4, s * (D - .65) - .5, s * (D - .65) + .5, "red"))
        for z in (-3.4, 3.4):
            t.add(m.box(s * (W - .65) - .5, s * (W - .65) + .5, .3, H - .4, z - 1.1, z + 1.1, "red"))
        for c in (-1, 1):                                     # corner posts
            t.add(m.box(s * (W - 1.6) - 1.0, s * (W - 1.6) + 1.0, .3, H - .4, c * (D - 1.6) - 1.0, c * (D - 1.6) + 1.0, "red"))
    t.add(m.box(-W + .8, W - .8, .8, 2.4, -D + .8, D - .8, "maroon"))
    t.add(m.box(-W + 1, W - 1, 9.8, 11.6, -.35, .35, "red"))
    for x in (-8.8, 0, 8.8):
        t.add(m.box(x - .35, x + .35, 9.8, 11.6, -D + 1, D - 1, "red"))
    drink = ("orange", "lamp_green", "red", "lamp_amber", "purple", "orange", "brick", "lamp_green")
    for i in range(8):
        x, z = -13.2 + 8.8 * (i % 4), -6.4 + 12.8 * (i // 4)
        sw = drink[i]
        t.add(m.lathe([(0, 2.3), (2.9, 2.3), (3.2, 2.9), (3.2, 13.2), (2.7, 15.2), (1.5, 18.6), (1.3, 19.4), (1.3, 21.8), (0, 21.8)], 8, sw, at=(x, 0, z), colours=[sw] * 5 + ["glass", "glass", "glass"]))
        t.add(m.lathe([(0, 21.6), (1.75, 21.6), (1.7, 22.1), (1.45, 22.9), (0, 23.0)], 8, "steel", at=(x, 0, z)))
    return _done(t)


def maizemeal():
    """A paper bag of mealie meal, soft and full, its top folded over and stitched; the same print on both sides."""
    t = _new("food_maizemeal_bag_a", 60)
    n = 40

    def ring(y, w, d, round_=4.5, puff=0.0):
        out = []
        for k in range(n):
            a = math.tau * (k + .5) / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** round_ + abs(s) ** round_) ** (-1 / round_)
            x, z = w * q * c, d * q * s
            out.append((x, y, z + math.copysign(puff * max(0, 1 - (x / w) ** 2), z)))
        return out
    rows = [ring(0, 8.0, 4.7), ring(.6, 8.7, 5.3), ring(3, 8.9, 5.5, 4.5, .3), ring(6.5, 8.95, 5.55, 4.5, .5), ring(9.5, 9.0, 5.5, 4.5, .6)] + [ring(y, 9.0, 5.45 - .03 * (y - 11), 4.5, .7) for y in (11.5, 13.5, 15.5, 17.5, 19.5, 21.5, 23.5)]
    rows += [ring(26, 9.0, 4.2, 4.2, .55), ring(28, 9.05, 3.4, 3.8, .45), ring(30, 9.1, 2.2, 3.4, .3), ring(31.4, 9.15, 1.2, 3), ring(32.4, 9.15, .62, 4), ring(36.0, 9.15, .62, 4)]
    bag = loft(rows, "sign_white", tone=lambda i, k: .015 * math.sin(k * 1.7 + i * 2.3))
    off = lambda z: (abs(z) < 1.2) * 9
    cob = lambda x, y, z: 1 - np.sqrt((x / 2.4) ** 2 + ((y - 17.8) / 5.2) ** 2) - off(z)
    husk = lambda x, y, z: 1 - np.sqrt(((abs(x) - 2.5 + .12 * (y - 13.5)) / 1.7) ** 2 + ((y - 13.2) / 4.4) ** 2) - off(z)
    sun = lambda x, y, z: 1 - np.sqrt(x ** 2 + (y - 17.2) ** 2) / 7.4 - off(z)
    t.add(paint(bag, [("red", lambda x, y, z: 6.6 + .9 * np.sin(x * .42) - y), ("red", lambda x, y, z: y - 26.4 - .5 * np.sin(x * .42 + 1)), ("sky", sun), ("yellow", cob), ("leaf", husk)], near=.06))
    t.add(m.box(-9.3, 9.3, 32.7, 33.9, -.85, .85, "cream"))   # the stitching through the folded top
    return _done(t)


def _flat(f):
    """Squeeze a bag from front to back."""
    f.pts = [(x * 1.1, y, z * .62) for x, y, z in f.pts]
    return f


def bread():
    t = _new("food_bread_loaf_a", 50)
    t.add(_board(37, 17, "wood_dark"))
    cut = slice_line(10.8, 12.0)
    inner = [(x * .90, 6.0 + (y - 6.0) * .91) for x, y in cut]
    paint_ = dict(regions=[("lamp_white", [inner])])

    def piece(x0, x1, bevel=0.0):
        out = m.prism(cut, x0, x1, "bread", axis="x", bevel=bevel, paint_hi=paint_, paint_lo=paint_ if not bevel else None, smooth=True)
        for f in out:
            n = m.norm(m.newell(f.pts))
            if f.sw == "lamp_white":
                f.tone = .16
            elif abs(n[0]) < .5 and m.centroid(f.pts)[1] > 7.7:
                f.sw = "ochre"
        return out
    t.add(m.move(piece(-17.2, -2.8, .35), 0, 1.5))
    for x, tilt in ((-1.4, 3), (.8, 9), (3.3, 15)):          # each slice leans on the one before
        t.add(m.move(on_ground(m.rotate(piece(-.65, .65), "z", tilt), 1.5), x, 0, 0))
    t.add(m.move(on_ground(m.rotate(m.rotate(piece(-.65, .65), "z", -90), "y", 8), 1.5), 5.7, 0, 0))
    return _done(t)


def chips():
    """Slap chips in a white paper packet."""
    t = _new("food_slapchips_a", 45)
    n, rnd = 24, random.Random(9)
    wob = [[rnd.uniform(-.035, .035) for _ in range(n)] for _ in range(9)]

    def ring(y, w, d, j, k=1.0, up=0.0):
        out = []
        for i in range(n):
            a = math.tau * i / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 3.4 + abs(s) ** 3.4) ** (-1 / 3.4) * k * (1 + wob[j][i])
            out.append((w * q * c, y + up * (1 if i % 2 else -.4), d * q * s))
        return out
    rows = [ring(0, 5.0, 3.1, 0), ring(.5, 5.4, 3.5, 1), ring(4, 5.7, 4.2, 2), ring(8, 6.0, 4.8, 3), ring(11.5, 6.4, 5.2, 4), ring(12.6, 6.6, 5.4, 5, 1, .45), ring(12.45, 6.25, 5.05, 5, 1, .45), ring(10.5, 6.0, 4.8, 4), ring(9.0, 5.7, 4.5, 4)]
    bag = loft(rows, "sign_white", tone=lambda i, k: -.08 if i > 6 else .02, caps=("sign_white", "yellow"))
    fat = [(5.2, 5.0, 2.4, 1.0), (-3.0, 7.6, 4.4, 1.2), (1.5, 3.0, 4.0, .9), (-5.4, 4.0, -1.6, 1.1), (2.0, 7.4, -4.4, 1.1), (4.4, 9.6, 3.6, .8)]
    t.add(paint(bag, [("cream", spots(fat, 1.7, 1.5))]))       # where the oil comes through
    for i in range(36):
        a, r = i * 2.4, 1.0 * math.sqrt(i / 36)
        x, z = 4.7 * r * math.cos(a), 3.6 * r * math.sin(a)
        up = rnd.uniform(6.9, 9.6) - 2.6 * r
        t.add(slap((x * .75, 8.4, z * .75), (x * (1.25 + .5 * r) + rnd.uniform(-1.8, 1.8), 9.6 + up, z * (1.15 + .35 * r) + rnd.uniform(-1.2, 1.2)), .72, rnd.uniform(-1.0, 1.0), ("yellow", "yellow", "lamp_amber", "yellow", "ochre")[i % 5], .12))
    for x, z, a in ((4.3, 6.2, 35), (-3.4, 6.3, -20)):        # and two that fell out
        flat = on_ground(m.rotate(slap((-2.6, 0, 0), (2.6, 0, 0), .70, .8, "yellow", .12), "x", 90))
        t.add(m.move(m.rotate(flat, "y", a), x, 0, z))
    return _done(t)


def watermelon():
    t = _new("food_watermelon_a", 60)
    stripe = lambda x, y, z: np.sin(8 * np.arctan2(z, y) + 1.0 * np.sin(x * 1.0) + .5 * np.sin(x * 2.3 + 1)) - .25
    line = [(0, -13.6), (2.6, -13.4), (5.4, -12.4), (8.0, -10.2), (9.9, -7.0), (10.9, -3.4), (11.1, 0), (10.6, 0), (9.7, 0), (9.6, -1.2), (0, -1.2)]
    half = paint(m.lathe(line, 40, "leaf_dark", axis="x"), [("leaf", stripe)], near=.03)
    for f in half:                                            # the cut: green skin, white rind
        x, r = m.centroid(f.pts)[0], max(math.hypot(p[1], p[2]) for p in f.pts)
        if x > -.01 or (r < 9.75 and x > -1.3):
            f.sw = "leaf" if r > 10.7 else "sign_white"
    seeds = []
    for i in range(30):
        a, r = i * 2.4, 3.2 + 4.6 * math.sqrt(i / 30)
        c, s, l, w = math.cos(a), math.sin(a), .55, .28
        seeds.append(("black", [[(r * c + u * l * c - v * w * s, r * s + u * l * s + v * w * c) for u, v in ((-1, 0), (0, -.8), (.8, -.7), (1.1, 0), (.8, .7), (0, .8))]]))
    half += m.prism(m.ngon(0, 0, 9.7, 40), -1.3, 0, "red", axis="x", paint_hi=dict(regions=seeds))
    t.add(m.move(on_ground(m.rotate(m.rotate(half, "z", 48), "y", -62)), -6.4, 0, -2.2))
    arc = lambda r, n=22: [(r * math.cos(a), r * math.sin(a)) for a in (math.pi + math.pi * i / n for i in range(n + 1))]
    R = (10.6, 10.1, 9.3)                                     # a thick slice: rind, white, red, all in one plane
    slab = m.prism(arc(R[0]) + arc(R[1])[::-1], -1.6, 1.6, "leaf_dark") + m.prism(arc(R[1]) + arc(R[2])[::-1], -1.6, 1.6, "sign_white")
    dots = [("black", [m.ngon(x, y, .30, 6, 0, .52)]) for x, y in ((-6.6, -2.2), (-4.6, -4.6), (-1.7, -6.0), (1.7, -5.9), (4.7, -4.4), (6.5, -2.1), (-3.2, -2.2), (0, -3.4), (3.3, -2.0))]
    slab += m.prism(arc(R[2]), -1.6, 1.6, "red", paint_lo=dict(regions=dots), paint_hi=dict(regions=dots))
    t.add(m.move(on_ground(m.rotate(m.rotate(slab, "x", -58), "y", 14)), 7.6, 0, 6.6))
    return _done(t)


def pineapple():
    t = _new("food_pineapple_a", 60)
    body = lambda q: 6.1 * math.sin(math.pi * (.13 + .76 * q)) ** .55                # half width at a height q 0-1
    t.add(m.lathe([(0, 0)] + [(body(i / 10), 19 * i / 10) for i in range(11)] + [(0, 19.4)], 12, "ochre"))
    for j in range(11):                                                            # its eyes, each a small pyramid
        q = (j + .6) / 11.4
        r, y, wide = body(q), 19 * q, math.tau / 14
        for i in range(14):
            a = (i + .5 * (j % 2)) * wide
            at = lambda b, h, out: ((r + out) * math.sin(a + b * wide * .47), y + h, (r + out) * math.cos(a + b * wide * .47))
            tip, ring, back = at(0, .15, .62), [at(-1, 0, .02), at(0, -.92, .02), at(1, 0, .02), at(0, .92, .02)], at(0, 0, -.7)
            part = m.new_part()
            fs = [m.Face([ring[k], ring[(k + 1) % 4], tip], "lamp_amber" if (i + j) % 2 else "ochre", 0.0, "main", False, part) for k in range(4)] + [m.Face([ring[(k + 1) % 4], ring[k], back], "ochre", 0.0, "main", False, part) for k in range(4)]
            t.add(m.outward(fs))
    for ring, (count, out, up) in enumerate(((9, 8.2, 5.0), (8, 6.4, 8.6), (7, 4.2, 11.6), (4, 1.8, 14.0))):
        for i in range(count):
            a = math.tau * i / count + ring * .45
            c, s = math.cos(a), math.sin(a)
            t.add(_leaf((c * 1.2, 18.6, s * 1.2), (c * out * .55, 18.6 + up * .72, s * out * .55), (c * out, 18.6 + up, s * out), 1.4, ("leaf", "leaf_dark")[i % 2]))
    return _done(t)


def _leaf(a, b, c, wide, sw):
    """A stiff leaf in two bends, a thin closed wedge."""
    part = m.new_part()
    d = m.norm(m.sub(c, a))
    side = m.norm(m.cross(d, (0, 1, 0)))
    up = m.norm(m.cross(side, d))
    ring = lambda p, w: [m.add(p, m.mul(side, -w)), m.add(p, m.mul(up, -w * .35)), m.add(p, m.mul(side, w)), m.add(p, m.mul(up, w * .15))]
    r0, r1 = ring(a, wide * .8), ring(b, wide)
    faces = [r0[::-1]]
    for i in range(4):
        h = (i + 1) % 4
        faces += [[r0[i], r0[h], r1[h], r1[i]], [r1[i], r1[h], c]]
    return m.outward([m.Face(f, sw, 0.0, "main", False, part) for f in faces])


def _split(pts):
    """A folded four-sided face as two triangles (`triangulate` would turn one half inside out); any other face as it is."""
    if len(pts) == 4:
        n = m.newell(pts)
        if any(m.dot(m.cross(m.sub(b, a), m.sub(c, a)), n) <= 0 for a, b, c in (pts[:3], (pts[0], pts[2], pts[3]), pts[1:], (pts[0], pts[1], pts[3]))):
            return [pts[:3], [pts[0], pts[2], pts[3]]]
    return [pts]


def loft(rings, sw, colour=None, tone=None, smooth=True, caps=(None, None), loop=False):
    """One closed skin over a row of outlines with the same number of points; an outline of one point is a tip.
    colour(i, k), tone(i, k): of the face between outline i and i + 1 at side k. caps: the colours of the two ends."""
    part, faces, n = m.new_part(), [], max(len(r) for r in rings)
    rings = [[tuple(float(c) for c in p) for p in r] for r in rings]

    def face(pts, c, t):
        pts = [p for i, p in enumerate(pts) if m.length(m.sub(p, pts[i - 1])) > 1e-6]
        if len(pts) > 2:
            faces.extend(m.Face(q, c, t, "main", smooth, part) for q in _split(pts))

    for i, (a, b) in enumerate(zip(rings, rings[1:] + (rings[:1] if loop else []))):
        for k in range(n):
            h = (k + 1) % n
            pts = [a[k % len(a)]] + ([a[h]] if len(a) > 1 else []) + ([b[h]] if len(b) > 1 else []) + [b[k % len(b)]]
            face(pts, (colour(i, k) if colour else None) or sw, tone(i, k) if tone else 0.0)
    if not loop:
        if len(rings[0]) > 1:
            face(rings[0][::-1], caps[0] or sw, 0.0)
        if len(rings[-1]) > 1:
            face(rings[-1], caps[1] or sw, 0.0)
    return m.outward(faces)


def paint(faces, coats, split=0, near=.10):
    """Colour a closed skin along clean lines, flush: coats = (swatch, g(x, y, z) above 0 = painted[, tone]), the last one wins."""
    names, spots, verts, tris, kind = [], {}, [], [], []
    for f in faces:
        c = (f.sw, f.tone)
        if c not in names:
            names.append(c)
        for t in m.triangulate(f):
            ids = []
            for p in t:
                key = tuple(round(v, 5) for v in p)
                if key not in spots:
                    spots[key] = len(verts)
                    verts.append(p)
                ids.append(spots[key])
            if len(set(ids)) == 3:
                tris.append(ids)
                kind.append(names.index(c))
    for _ in range(split):                                    # every triangle in four, where a pattern is finer than the skin
        half, more, coat = {}, [], []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in half:
                half[key] = len(verts)
                verts.append(m.mul(m.add(verts[a], verts[b]), .5))
            return half[key]

        for (a, b, c), q in zip(tris, kind):
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            more += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
            coat += [q] * 4
        tris, kind = more, coat
    verts, tris, kind, old = np.array(verts, float), np.array(tris), np.array(kind), flesh.NEAR
    flesh.NEAR = near
    try:
        for coat in coats:
            names.append((coat[0], coat[2] if len(coat) > 2 else 0.0))
            verts, tris, kind = flesh._cut(verts, tris, kind, coat[1], len(names) - 1)
    finally:
        flesh.NEAR = old
    part = m.new_part()
    return [m.Face([verts[i] for i in t], names[c][0], names[c][1], faces[0].mat, faces[0].smooth, part) for t, c in zip(tris, kind)]


def spots(points, long=1.0, wide=None, flat=(1, 1, 1)):
    """A coat for `paint`: small patches around the points (x, y, z[, size[, turn in x-z]])."""
    P = [tuple(p) + (1.0, 0.0)[len(p) - 3:] for p in points]
    wide = wide or long

    def g(x, y, z):
        best = np.full(np.shape(x), -1e9)
        for a, b, c, s, turn in P:
            u, w = (x - a) * math.cos(turn) + (z - c) * math.sin(turn), -(x - a) * math.sin(turn) + (z - c) * math.cos(turn)
            best = np.maximum(best, s - np.sqrt((u / long * flat[0]) ** 2 + ((y - b) / wide * flat[1]) ** 2 + (w / wide * flat[2]) ** 2))
        return best * wide
    return g


def sheet(at, nu, nv, thick, sw, colour=None, tone=None, smooth=True, under=None):
    """A thin bent sheet (paper, a leaf, a slice of cheese): at(u, v), both 0 to 1, is its middle."""
    def spot(i, j, way):
        u, v = i / nu, j / nv
        a, b = m.sub(at(min(1, u + .01), v), at(max(0, u - .01), v)), m.sub(at(u, min(1, v + .01)), at(u, max(0, v - .01)))
        return m.add(at(u, v), m.mul(m.norm(m.cross(b, a)), way * thick / 2))

    part, faces = m.new_part(), []
    top, low = ([[spot(i, j, way) for j in range(nv + 1)] for i in range(nu + 1)] for way in (1, -1))

    def face(pts, c, t=0.0):
        pts = [p for i, p in enumerate(pts) if m.length(m.sub(p, pts[i - 1])) > 1e-6]
        if len(pts) > 2:
            faces.extend(m.Face(q, c, t, "main", smooth, part) for q in _split(pts))

    for i in range(nu):
        for j in range(nv):
            c, t = (colour(i, j) if colour else None) or sw, tone(i, j) if tone else 0.0
            A, B, C, D = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
            for a, b, d in ((A, B, C), (A, C, D)) if (i + j) % 2 else ((A, B, D), (B, C, D)):          # both sides fold along the same line
                face([top[p][q] for p, q in (a, b, d)], c, t)
                face([low[p][q] for p, q in (d, b, a)], under or c, t)
    edge = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:] + edge[:1]):
        face([top[i][j], top[k][l], low[k][l], low[i][j]], (colour(min(i, k, nu - 1), min(j, l, nv - 1)) if colour else None) or sw)
    return m.outward(faces)


def rope(points, radii, sides=8, up=None):
    """The outlines of a round bar along the points, for `loft`; radii: r or (across, up)."""
    out, u = [], None
    for i, p in enumerate(points):
        d = m.norm(m.sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        if u is None or up:
            u = m.norm(m.cross(up or ((0, 1, 0) if abs(d[1]) < .85 else (0, 0, 1)), d))
        else:
            u = m.norm(m.sub(u, m.mul(d, m.dot(u, d))))
        v, r = m.cross(d, u), radii[i]
        a, b = r if isinstance(r, tuple) else (r, r)
        out.append([m.add(p, m.add(m.mul(u, a * math.cos(math.tau * k / sides)), m.mul(v, b * math.sin(math.tau * k / sides)))) for k in range(sides)])
    return out


def wors(points, r, sw="sausage", sides=8, seed=1, rough=.05):
    """A sausage along the points: never quite even, with closed round ends."""
    rnd = random.Random(seed)
    a, b = m.norm(m.sub(points[0], points[1])), m.norm(m.sub(points[-1], points[-2]))
    path = [m.add(points[0], m.mul(a, r * .95)), m.add(points[0], m.mul(a, r * .62))] + list(points) + [m.add(points[-1], m.mul(b, r * .62)), m.add(points[-1], m.mul(b, r * .95))]
    fat = [r * .30, r * .76] + [r * rnd.uniform(1 - rough, 1 + rough) for _ in points] + [r * .76, r * .30]
    shade = [[rnd.uniform(-.05, .06) for _ in range(sides)] for _ in path]
    return loft(rope(path, fat, sides), sw, tone=lambda i, k: shade[i][k])


def slap(p, q, w=.62, sag=.5, sw="yellow", tone=0.0):
    """A soft fried chip from p to q, bent a little."""
    a = [m.add(p, m.mul(m.sub(q, p), s)) for s in (0, .33, .67, 1)]
    d = m.norm(m.sub(q, p))
    side = m.norm(m.cross(d, (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0)))
    bend = m.cross(side, d)
    a = [m.add(x, m.mul(bend, s * sag)) for x, s in zip(a, (0, .9, .9, 0))]
    return loft(rope(a, [w] * 4, 4), sw, tone=lambda i, k: tone)


def shreds(n, spot, long, r, colours, seed, curl=.35, lie=.5):
    """Grated carrot, fried onion: thin bent threads. spot(rnd) = where."""
    rnd, out = random.Random(seed), []
    for i in range(n):
        p, a, up = spot(rnd), rnd.uniform(0, math.tau), rnd.uniform(-lie, lie)
        s, w = long * rnd.uniform(.7, 1.15) / 2, curl * rnd.choice((-1, 1))
        at = lambda u: m.add(p, (s * (u * math.cos(a) - w * (1 - u * u) * math.sin(a)), s * (u * up + .3 * curl * (1 - u * u)), s * (u * math.sin(a) + w * (1 - u * u) * math.cos(a))))
        out += m.path_tube([at(u) for u in ((-1, 0, 1) if curl < .5 else (-1, -.4, .4, 1))], r, colours[i % len(colours)], sides=3, tone=rnd.uniform(-.05, .09))
    return out


def chunk(c, r, sw, seed=1, sub=1, square=3.0, rough=.06, turn=(0, 0, 0), top_sw=None):
    """A rounded, uneven piece: meat, potato, crumb. square: 2 is an egg, 5 nearly a block."""
    out = m.blob((0, 0, 0), (1, 1, 1), sw, subdiv=sub, jitter=rough, seed=seed, smooth=True, top_sw=top_sw)
    for f in out:
        f.pts = [m.mul(p, m.length(p) / sum(abs(v / m.length(p)) ** square for v in p) ** (1 / square)) for p in f.pts]
        f.pts = [(p[0] * r[0], p[1] * r[1], p[2] * r[2]) for p in f.pts]
    for axis, a in zip("xyz", turn):
        if a:
            m.rotate(out, axis, a)
    return m.move(out, *c)


def mound(r, high, sw, y=0.0, rings=6, sides=24, colour=None, tone=None, seed=1, rough=0.0, smooth=True, squash=1.0, cap=None):
    """A heap on a round floor: high(x, z) above y."""
    rnd = random.Random(seed)
    out = [[(r * math.sin(math.tau * k / sides), y, squash * r * math.cos(math.tau * k / sides)) for k in range(sides)]]
    for i in range(rings):
        q, row = r * (1 - i / rings), []
        for k in range(sides):
            a = math.tau * (k + rnd.uniform(-.3, .3) * (i > 0)) / sides
            x, z = q * math.sin(a), squash * q * math.cos(a)
            row.append((x, y + max(.12, high(x, z)) + rnd.uniform(-rough, rough) * (i > 0) * min(1, 2.5 * q / r), z))
        out.append(row)
    out.append([(0, y + high(0, 0), 0)])
    return loft(out, sw, colour=colour, tone=tone, smooth=smooth, caps=(cap, None))


def stew(f, bits, sw, cell, faces, k=.5, tone=0.0, sink=.04, more=()):
    """A thick stew: what is already in f, with the bits (centre, radii, colour) half sunk in it and coloured flush."""
    for c, r, _ in bits:
        f.ball(c, r, k)
    coats = []
    for name in dict.fromkeys(b[2] for b in bits):
        mine = [(c, r) for c, r, n in bits if n == name]

        def g(x, y, z, mine=mine):
            return np.max([(1 + sink - np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)) * min(r) for c, r in mine], axis=0)
        coats.append((name, g))
    return f.skin(sw, coats + list(more), cell=cell, faces=faces, tone=tone)


def spoon(long=15.0, wide=1.9, deep=.8, bowl=5.4, sw="steel", neck=.38, end=.8, rise=1.2, thick=.28):
    """A spoon lying along x: the tip of its bowl at 0, the hollow up, the end of the handle at `long`."""
    row = []
    for s in (0, .06, .2, .4, .6, .8, .93):
        q = 1 - (2 * s - 1) ** 2
        row.append((bowl * s, max(wide * q ** .5, wide * .22 if s == 0 else 0), deep * q ** .7, 0.0))
    for s, w in ((.0, neck), (.3, neck), (.7, end * .8), (.93, end), (1.0, end * .55)):
        row.append((bowl + (long - bowl) * s, w, 0.0, rise * math.sin(math.pi * .62 * s)))
    u = (-1, -.55, 0, .55, 1)
    return loft([[(x, y - d * (1 - q * q), q * w) for q in u] + [(x, y - d * (1 - q * q) - thick, q * w * .92) for q in u[::-1]] for x, w, d, y in row], sw)


def knife(long=19.0, blade="galv", grip="wood_dark"):
    """A kitchen knife lying flat along x, its point at 0, the edge to the front."""
    cut = [(0, .9), (3.0, -.5), (6.5, -1.1), (long * .62, -1.15), (long * .62, 1.05), (4.5, 1.05), (1.4, 1.0)]
    out = m.prism(cut, 0, .34, blade, axis="y")
    hold = [(long * .60, -.95), (long * .66, -1.1), (long * .9, -.95), (long * .97, -.9), (long, -.3), (long, .5), (long * .96, 1.0), (long * .60, 1.0)]
    out += m.prism(hold, -.05, 1.2, grip, axis="y", bevel=.3)
    for s in (.70, .82):
        out += m.lathe([(0, 0), (.28, 0), (.24, .3), (0, .3)], 6, blade, at=(long * s, 1.1, 0), exact=True)
    return out


def slice_line(w, h):
    """The outline of a slice of bread, its foot at 0: straight sides, a wider top."""
    half = [(.42, 0), (.485, .03), (.5, .11), (.495, .36), (.492, .62), (.535, .69), (.565, .78), (.54, .88), (.45, .96), (.26, .998)]
    return [(x * w, y * h) for x, y in half] + [(0, h)] + [(-x * w, y * h) for x, y in half[::-1]]


def quarter(w, l, h, deep, sw="bread", wall=.72, seed=2):
    """A quarter loaf standing on its end, hollowed out from the cut side; the top of the loaf looks to +x."""
    line = [(y - l / 2, x) for x, y in slice_line(w, l)]
    n, rnd = len(line), random.Random(seed)
    ring = lambda k, y, rough=0.0: [(x * k + rnd.uniform(-rough, rough), y + rnd.uniform(-rough, rough), z * k + rnd.uniform(-rough, rough)) for x, z in line]
    rows = [ring(.93, 0), ring(.985, .35), ring(1, 1.0), ring(1.01, h * .55), ring(1, h - .25), ring(.965, h), ring(.94, h + .06, .04), ring(wall, h - .15, .16), ring(wall - .05, h - deep)]
    return loft(rows, sw, colour=lambda i, k: sw if i < 5 else "cream", tone=lambda i, k: (-.07 if 5 <= k <= n - 7 else .04) if i < 5 else (.22 if i < 7 else .06), caps=(sw, "cream"))


def paper(w, d, seed=1, lift=1.6, sw="sign_white", thick=.22, n=8, turn=0.0, flat=.70):
    """A sheet of white wrapping paper lying open, its edges and corners curling up."""
    rnd = random.Random(seed)
    bump = [[rnd.uniform(0, 1) for _ in range(n + 1)] for _ in range(n + 1)]

    def at(u, v):
        x, z = 2 * u - 1, 2 * v - 1
        i, j = min(n - 1, int(u * n)), min(n - 1, int(v * n))
        a, b = u * n - i, v * n - j
        q = (bump[i][j] * (1 - a) + bump[i + 1][j] * a) * (1 - b) + (bump[i][j + 1] * (1 - a) + bump[i + 1][j + 1] * a) * b
        return (x * w / 2, thick / 2 + max(0, max(abs(x), abs(z)) - flat) ** 1.4 * lift * 5.0 * (.3 + q), z * d / 2)
    out = sheet(at, n, n, thick, sw)
    return m.rotate(out, "y", turn) if turn else out


def turned(section, a0, a1, n, sw, colour=None, caps=(None, None), wave=None, tone=None):
    """A (radius, height) outline turned part of the way round (degrees): a tart with a slice out. wave(k, a): how much further out point k is there."""
    rows = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rows.append([((r + (wave(k, a) if wave else 0)) * math.sin(a), y, (r + (wave(k, a) if wave else 0)) * math.cos(a)) for k, (r, y) in enumerate(section)])
    return loft(rows, sw, colour=colour, caps=caps, tone=tone)


def _over(s, y, z, inside=2.6, r=.5):
    """(y, z) along a slice that comes out of the hollow, bends over the rim and hangs down in front."""
    if s < inside:
        return y + .25 + (inside - s) * .22, z - .3 - (inside - s) * .95
    s -= inside
    turn = 1.9
    if s < turn:
        a = s / turn * math.pi / 2
        return y + .25 - (1 - math.cos(a)) * .9, z - .3 + math.sin(a) * .95
    return y - .65 - (s - turn), z + .65 + .05 * (s - turn)


def _half_roll(x0, x1, upper, sw="bread"):
    """Half of a long roll, rounded at x0 and cut at x1; the lower or the upper part of it."""
    if upper:
        line = [(-1, 0), (-1.05, .8), (-.93, 1.9), (-.62, 2.75), (0, 3.1), (.62, 2.75), (.93, 1.9), (1.05, .8), (1, 0), (.5, .12), (-.5, .12)]
    else:
        line = [(1, 2.3), (1.05, 1.5), (.9, .5), (.55, 0), (-.55, 0), (-.9, .5), (-1.05, 1.5), (-1, 2.3), (-.5, 2.2), (.5, 2.2)]
    crumb, mid, way = len(line) - (3 if upper else 3), 1.2, x1 - x0
    row = lambda x, k, w=4.35: [(x, mid + (y - mid) * k, z * w * k) for z, y in line]
    long = abs(way)
    steps = [(0, .42), (.35, .70), (1.1, .90), (2.4, 1.0), (long * .4, 1.02), (long * .7, 1.0), (long, 1.0), (long, .90)]
    rows = [row(x0 + math.copysign(s, way), k) for s, k in steps]
    return loft(rows, sw, colour=lambda i, k: "cream" if k >= crumb and 0 < i < 6 else None, tone=lambda i, k: .12 if k >= crumb else (.05 if i % 2 else -.02), caps=(sw, "cream"))


def _vet(c, r, seed, tone=0.0):
    """Fried dough: never quite round, with the pale ring where it floated."""
    rnd = random.Random(seed)
    f = Flesh().ball((0, 0, 0), (r, r * .78, r * .95), 1)
    for i in range(6):
        a = i * 1.1 + rnd.uniform(-.3, .3)
        f.ball((r * .42 * math.cos(a), r * .16 * rnd.uniform(-1, 1), r * .42 * math.sin(a)), (r * .62, r * rnd.uniform(.5, .62), r * .62), 1.4)
    ring = lambda x, y, z: .52 + .12 * np.sin(x * 1.3 + seed) - abs(y + .25 * np.sin(z * .9 + x * .7 + seed))
    return m.move(f.skin("ochre", [("sand", ring)], cell=.72, faces=440, tone=tone), *c)


def _drumstick(at, turn):
    """A braaied drumstick lying down, its bone to the front."""
    out = m.lathe([(0, -3.5), (1.1, -3.3), (1.8, -2.4), (2.0, -1.2), (1.65, .4), (1.05, 1.9), (.8, 2.7), (0, 2.8)], 9, "ochre", axis="z")
    out = paint(out, [("wood", lambda x, y, z: .30 - abs((z + x * .5 + 1.0) % 1.5 - .75) + np.minimum(0, y - .6) * 2)])
    out += m.tube((0, 0, 2.6), (0, 0, 4.0), .48, "cream", segments=6) + m.blob((.3, 0, 4.1), (.52, .5, .5), "cream", subdiv=1, smooth=True) + m.blob((-.3, 0, 4.1), (.52, .5, .5), "cream", subdiv=1, smooth=True)
    return m.move(m.rotate(out, "y", turn), *at)


def _roti_half(seed, long=9.6):
    """Half of a filled, rolled roti along z, its cut end at +z: a soft roll with the flap over it, curry inside."""
    rnd = random.Random(seed)
    n = 26
    line = []
    for k in range(n):                                        # one turn of the bread that ends on top of where it began
        a = math.radians(50) + math.tau * k / n
        q = 1.10 - .13 * k / n
        line.append((4.2 * q * math.cos(a), 3.0 + 2.8 * q * math.sin(a) * (1 if math.sin(a) > 0 else .92)))
    mid = 3.0
    ring = lambda z, k, dy=0.0: [(x * k, mid + (y - mid) * k + dy, z) for x, y in line]
    rows = [ring(-long / 2, .45), ring(-long / 2 + .25, .74), ring(-long / 2 + 1.0, .93), ring(-long / 2 + 2.4, 1.0)] + [ring(-long / 2 + 2.4 + (long - 2.7) * i / 7, 1 + rnd.uniform(-.015, .02)) for i in range(1, 8)]
    rows += [ring(long / 2, .985), ring(long / 2, .87), ring(long / 2 - .7, .84)]
    skin = loft(rows, "cream", tone=lambda i, k: .10 if i < 11 else .20, caps=("cream", "tile"))
    marks = []
    for i in range(28):                                       # flat scorch marks from the pan
        a, z = rnd.uniform(0, math.tau), rnd.uniform(-long / 2 + .6, long / 2 - .7)
        marks.append((4.3 * math.cos(a), mid + 2.9 * math.sin(a), z, rnd.uniform(.45, 1.0)))
    skin = paint(skin, [("sand", spots(marks, 1.15)), ("ochre", spots(marks[::2], .62)), ("wood", spots(marks[::4], .30))], split=0)
    f = Flesh().ball((0, mid, long / 2 - .7), (3.2, 2.0, .9), .6)
    bits = [((x, mid + y, long / 2 + .05), (.95, .75, .62), sw) for x, y, sw in ((-2.2, .2, "yellow"), (-.8, .9, "meat"), (.9, .7, "yellow"), (2.2, -.1, "meat"), (-1.2, -.8, "meat"), (.4, -.6, "leaf"), (1.5, -1.0, "yellow"))]
    return on_ground(skin + stew(f, bits, "tile", .42, 380, k=.4), .82)


def grains(n, on, long, colours, seed, thick=.3):
    """Grains of rice or flakes lying on a surface: on(rnd) gives the spot. Six faces each."""
    rnd, out = random.Random(seed), []
    for i in range(n):
        p, a, s = on(rnd), rnd.uniform(0, math.tau), long * rnd.uniform(.8, 1.2) / 2
        d, e = (s * math.cos(a), s * rnd.uniform(-.25, .25), s * math.sin(a)), (-thick * s * math.sin(a), 0, thick * s * math.cos(a))
        ring = [m.sub(p, e), m.add(p, (0, thick * s * 1.3, 0)), m.add(p, e)]
        out += loft([[m.sub(p, d)], ring, [m.add(p, d)]], colours[i % len(colours)], smooth=False, tone=lambda i, k, q=rnd.uniform(.02, .16): q)
    return out


def on_ground(faces, y=0.0):
    """Lower or lift a piece until it stands at y."""
    return m.move(faces, 0, y - min(p[1] for f in faces for p in f.pts), 0)


THINGS = {
    "food_bunnychow_a": bunnychow, "food_kota_a": kota, "food_gatsby_a": gatsby, "food_vetkoek_a": vetkoek,
    "food_koeksister_a": koeksister, "food_koesister_a": koesister, "food_boerewors_coil_a": boerewors,
    "food_boerewors_roll_a": boerieroll, "food_braai_grid_a": braaigrid, "food_sosaties_a": sosaties, "food_pap_pot_a": pap,
    "food_chakalaka_bowl_a": chakalaka, "food_potjie_a": potjie, "food_samoosas_a": samoosas, "food_roti_a": roti,
    "food_biryani_pot_a": biryani, "food_melktert_a": melktert, "food_malva_pudding_a": malva, "food_biltong_rail_a": biltong,
    "food_mealies_roasted_a": mealies, "food_tea_cup_a": tea_cup, "food_cooldrink_crate_a": crate,
    "food_maizemeal_bag_a": maizemeal, "food_bread_loaf_a": bread, "food_slapchips_a": chips, "food_watermelon_a": watermelon,
    "food_pineapple_a": pineapple,
}
