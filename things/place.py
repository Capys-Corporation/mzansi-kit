"""More for the street, the yard and the market, in metres."""
import math
import random

from kit import mesh as m
from things.build import brick_box, courses
from things.common import corrugations
from things.plants import leaf


def toilet():
    t = m.Thing("home_toilet_outside_a", smooth_angle=40, ao_reach=.5, ao_strength=.3)
    t.add(m.box(-.75, .75, 0, .10, -.75, .85, "concrete"), m.walls(-.6, .6, .10, 2.2, -.65, .6, "teal", levels=(.4,)))
    t.add(m.box(-.38, .38, .10, 1.92, .58, .655, "wood"), m.frame(-.38, .38, .12, 1.92, .58, .69, .06, "sign_white"))
    for y in (.45, 1.0, 1.55):
        t.add(m.box(-.36, .36, y, y + .10, .64, .685, "wood_dark"))
    t.add(m.box(.24, .30, .76, .88, .65, .72, "steel"))
    wave = corrugations(-.78, .78, .22, .035)
    t.add(m.strip(wave, .018, 0, 1, "galv", lambda x, h, k: (x, 2.42 - .22 * k + h, .85 - 1.70 * k)))
    for x in (-.6, .56):
        t.add(m.prism([(-.65, 2.2), (.6, 2.2), (.6, 2.37), (-.65, 2.22)], x, x + .04, "teal", axis="x"))
    t.add(m.box(-.6, .6, 2.2, 2.37, .55, .6, "teal"), m.tube((.42, .10, -.74), (.42, 2.75, -.74), .055, "charcoal", segments=8), m.lathe([(0, 2.75), (.10, 2.75), (.03, 2.84), (0, 2.84)], 8, "charcoal", at=(.42, 0, -.74)))
    return t.settle()


def carport():
    """Steel posts, bent beams, purlins and a rounded roof of sheet iron."""
    t = m.Thing("home_carport_a", smooth_angle=40, ao_reach=.8, ao_strength=.28)
    arc = lambda x: 2.27 + .32 * (1 - (x / 1.45) ** 2)
    for x in (-1.45, 1.45):
        for z in (-2.3, 0, 2.3):
            t.add(m.box(x - .045, x + .045, 0, 2.24, z - .045, z + .045, "charcoal"), m.box(x - .13, x + .13, 0, .05, z - .13, z + .13, "concrete"))
            t.add(m.tube((x, 1.80, z), (x * .72, arc(x * .72) - .02, z), .04, "charcoal", segments=4, smooth=False))
        t.add(m.box(x - .05, x + .05, 2.18, 2.30, -2.62, 2.62, "charcoal"))
    xs = [-1.45 + 2.9 * i / 8 for i in range(9)]
    for z in (-2.3, 0, 2.3):                                  # the bent beams
        t.add(m.path_tube([(x, arc(x), z) for x in xs], .042, "charcoal", sides=6, up=(0, 0, 1)))
    for x in (-1.40, -.72, 0, .72, 1.40):                     # purlins from end to end
        t.add(m.box(x - .035, x + .035, arc(x) + .02, arc(x) + .085, -2.62, 2.62, "galv_dark"))
    xs = [-1.55 + 3.1 * i / 10 for i in range(11)]
    line = [(x, arc(x) + .115) for x in xs]
    t.add(m.strip(line, .045, -2.7, 2.7, "tank_green", lambda x, h, k: (x, h, k)))
    for i in range(13):                                       # the ribs of the sheets
        z = -2.68 + 5.32 * i / 12
        t.add(m.strip([(x, h + .022) for x, h in line], .04, z, z + .05, "tank_green", lambda x, h, k: (x, h, k)))
    return t.settle()


def _thatch(outer, inner, x0, x1, n, sw, rough, seed, tone=.085):
    """A thick coat of grass over a ridge: a closed shell, its eaves and its ends a little ragged."""
    rnd, part, rows = random.Random(seed), m.new_part(), []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        end = i in (0, n)
        row = []
        for k, (z, y) in enumerate(outer + inner[::-1]):
            eave = k in (0, 1, len(outer) - 1, len(outer) - 2)
            j = rough if eave else rough * .35 if k < len(outer) else 0
            row.append((x + (rnd.uniform(-rough, rough) if end else rnd.uniform(-.03, .03)), y + rnd.uniform(-j, j), z + rnd.uniform(-j, j) * .7))
        rows.append(row)
    N, h = len(rows[0]), len(outer)
    fs = []
    for a, b in zip(rows, rows[1:]):
        for k in range(N):
            c, d = (k + 1) % N, rnd.uniform(-tone, tone) - (.10 if k in (0, h - 2, h - 1, N - 1) else 0)
            fs += [m.Face([a[k], a[c], b[c]], sw, d, "main", True, part), m.Face([a[k], b[c], b[k]], sw, d + .02, "main", True, part)]
    for row, turn in ((rows[0], 1), (rows[-1], -1)):
        for k in range(h - 1):
            q = [row[k], row[N - 1 - k], row[N - 2 - k], row[k + 1]][::turn]
            fs += [m.Face([q[0], q[1], q[2]], sw, -.08, "main", False, part), m.Face([q[0], q[2], q[3]], sw, -.08, "main", False, part)]
    return m.outward(fs)


def lapa():
    """Thatch on poles, with the braai built in at one end and a table with two benches."""
    t = m.Thing("home_lapa_thatch_a", smooth_angle=45, ao_reach=1.0, ao_strength=.30)
    for x in (-2.3, 2.3):
        for z in (-1.6, 1.6):
            t.add(m.tube((x, 0, z), (x, 2.25, z), .10, "wood_dark", segments=9, r1=.085))
            t.add(m.tube((x, 1.65, z), (x * .74, 2.24, z), .05, "wood_dark", segments=6), m.tube((x, 1.65, z), (x, 2.30, z * .62), .05, "wood_dark", segments=6))
    for z in (-1.6, 1.6):
        t.add(m.tube((-2.6, 2.28, z), (2.6, 2.28, z), .075, "wood", segments=7))
    for x in (-2.3, 0, 2.3):
        t.add(m.tube((x, 2.34, -1.6), (x, 2.34, 1.6), .06, "wood", segments=6), m.tube((x, 2.34, 0), (x, 3.75, 0), .05, "wood", segments=6))
    for x in (-2.35, -1.4, -.47, .47, 1.4, 2.35):             # the rafters under the grass
        for s in (-1, 1):
            t.add(m.tube((x, 2.24, s * 1.72), (x, 3.74, s * .04), .045, "wood_dark", segments=5))
    outer = [(-2.04, 1.97), (-2.13, 2.20), (-1.50, 2.86), (-.76, 3.53), (0, 4.00), (.76, 3.53), (1.50, 2.86), (2.13, 2.20), (2.04, 1.97)]
    inner = [(-1.80, 2.09), (-1.62, 2.25), (-1.10, 2.72), (-.55, 3.21), (0, 3.70), (.55, 3.21), (1.10, 2.72), (1.62, 2.25), (1.80, 2.09)]
    t.add(_thatch(outer, inner, -2.70, 2.70, 22, "thatch", .055, 4))
    outer = [(-.52, 3.60), (-.54, 3.74), (-.28, 3.97), (0, 4.14), (.28, 3.97), (.54, 3.74), (.52, 3.60)]
    inner = [(-.44, 3.64), (-.34, 3.72), (-.18, 3.84), (0, 3.92), (.18, 3.84), (.34, 3.72), (.44, 3.64)]
    t.add(_thatch(outer, inner, -2.76, 2.76, 18, "bark", .035, 9))
    for s in (-1, 1):                                         # poles that hold the ridge down
        t.add(m.tube((-2.72, 3.90, s * .40), (2.72, 3.90, s * .40), .028, "wood_dark", segments=5))
    floor = [(sw, [[(x - 2.7, z - 1.9) for x, z in ring] for ring in rings]) for sw, rings in courses(5.4, 3.8, course=.38, long=.76, joint=.03, inset=.01, share=.16, seed=5)]
    t.add(m.prism(m.rect(-2.7, -1.9, 2.7, 1.9), 0, .08, "brick", axis="y", paint_hi=dict(regions=floor)))
    # the braai: a brick box with a fire in it and a grid on top
    t.add(brick_box(-2.08, -1.34, .07, .78, -.72, .72, seed=12, course=.12, long=.36), m.box(-2.12, -1.30, .77, .84, -.76, .76, "concrete"), m.box(-2.02, -1.40, .82, .86, -.56, .36, "charcoal"))
    rnd = random.Random(3)
    for i in range(9):
        t.add(m.blob((-1.88 + .17 * (i % 3), .875, -.42 + .28 * (i // 3) + rnd.uniform(-.04, .04)), (.075, .05, .08), ("ember", "charcoal", "ash")[(i + i // 3) % 3], subdiv=0, jitter=.15, seed=i))
    grid = m.frame(-2.00, -1.42, -.54, .34, 0, .02, .025, "steel")
    for f in grid:                                            # laid flat
        f.pts = [(x, .95 + z, y) for x, y, z in f.pts][::-1]
    t.add(grid, *[m.box(-1.96 + .083 * i, -1.945 + .083 * i, .945, .965, -.54, .34, "steel") for i in range(7)])
    t.add(*[m.box(x - .015, x + .015, .85, .96, z - .015, z + .015, "steel") for x in (-1.985, -1.435) for z in (-.525, .325)])
    # the table and two benches
    for i in range(4):
        t.add(m.box(-.30 + .0, 1.80, .76, .80, -.42 + .215 * i, -.225 + .215 * i, "wood"))
    for x in (0, 1.50):
        t.add(m.box(x - .05, x + .05, .70, .77, -.38, .40, "wood_dark"), m.tube((x, .07, -.40), (x, .72, .16), .05, "wood_dark", segments=4, smooth=False, phase=45), m.tube((x + .055, .07, .40), (x + .055, .72, -.16), .05, "wood_dark", segments=4, smooth=False, phase=45))
    for s in (-1, 1):
        t.add(m.box(-.30, 1.80, .46, .51, s * .92 - .15, s * .92 + .15, "wood"), *[m.box(x - .04, x + .04, .07, .47, s * .92 - .12, s * .92 + .12, "wood_dark") for x in (0, 1.50)])
    t.add(m.lathe([(0, .80), (.10, .80), (.17, .90), (.15, .90), (.09, .83), (0, .83)], 12, "teal", at=(.75, 0, 0)))
    return t.settle()


def pen():
    t = m.Thing("yard_pen_livestock_a", smooth_angle=45, ao_reach=.4, ao_strength=.30)
    rnd = random.Random(8)
    n = 20
    pts = [(2.6 * math.sin(math.tau * (i + .5) / n), 2.6 * math.cos(math.tau * (i + .5) / n)) for i in range(n)]
    for i, (x, z) in enumerate(pts):
        h = rnd.uniform(1.25, 1.5)
        t.add(m.tube((x, 0, z), (x + rnd.uniform(-.05, .05), h, z + rnd.uniform(-.05, .05)), .065, ("bark", "wood_dark")[i % 2], segments=6, r1=.05))
        j = (i + 1) % n
        if i != n - 1:                                        # the gap in front is the gate
            for y in (.42, .82, 1.14):
                q = pts[j]
                t.add(m.tube((x, y + rnd.uniform(-.05, .05), z), (q[0], y + rnd.uniform(-.05, .05), q[1]), .045, "bark", segments=5))
    a, b = pts[-1], pts[0]
    for y in (.45, .95):
        t.add(m.tube((a[0] - .15, y, a[1] + .055), (b[0] + .15, y, b[1] + .055), .05, "wood", segments=6))
    t.add(m.lathe([(0, 0), (.34, 0), (.42, .28), (.36, .28), (.33, .2), (0, .2)], 12, "concrete", at=(-1.2, 0, -1.0), smooth=False, colours=["concrete"] * 4 + ["sky"]))
    for i in range(12):
        c, r = i * 2.4, rnd.uniform(1.0, 2.2)
        t.add(leaf((r * math.cos(c), 0, r * math.sin(c)), (r * math.cos(c) + .03, .10, r * math.sin(c)), (r * math.cos(c) + .10, .17, r * math.sin(c) + .04), .02, "thatch", .4))
    return t.settle()


def skip_bin():
    """A skip full of builder's rubble: broken bricks and concrete on a heap of sand, planks and an old pipe."""
    t = m.Thing("street_skip_a", smooth_angle=35, ao_reach=.5, ao_strength=.32)
    line = [(-1.75, 1.30), (-1.05, .10), (1.05, .10), (1.75, 1.30)]
    inner = [(1.62, 1.30), (1.0, .22), (-1.0, .22), (-1.62, 1.30)]
    t.add(m.prism(line + inner, -.85, .85, "yellow"))
    for z0, z1 in ((-.90, -.80), (.80, .90)):
        t.add(m.prism(line, z0, z1, "yellow"))
    for s in (-1, 1):
        t.add(m.box(-1.78, 1.78, 1.25, 1.36, min(s * .78, s * .97), max(s * .78, s * .97), "charcoal"), m.box(min(s * 1.60, s * 1.80), max(s * 1.60, s * 1.80), 1.25, 1.36, -.78, .78, "charcoal"))
        for x in (-.62, 0, .62):
            t.add(m.box(x - .06, x + .06, .12, 1.26, min(s * .88, s * .96), max(s * .88, s * .96), "yellow"))
        for z in (-.52, .52):                                 # ribs down the sloping ends, and a rail across them
            t.add(m.tube((s * 1.07, .12, z), (s * 1.73, 1.28, z), .08, "yellow", segments=4, smooth=False, phase=45))
        t.add(m.box(*sorted((s * 1.36, s * 1.50)), .72, .80, -.84, .84, "yellow"))
        t.add(m.tube((s * 1.15, .72, -1.02), (s * 1.15, .72, 1.02), .05, "steel", segments=8), m.box(s * .9 - .08, s * .9 + .08, 0, .12, -.8, .8, "charcoal"))
        for z in (-1, 1):
            t.add(m.tube((s * 1.15, .72, z * .88), (s * 1.15, .72, z * .93), .12, "yellow", segments=10))
        for i in range(3):                                    # slanting marks that show in headlights
            q = s * (1.02 - .0 * i) - .10
            t.add(m.prism([(q + .02, .86 + .11 * i), (q + .18, .92 + .11 * i), (q + .18, .97 + .11 * i), (q + .02, .91 + .11 * i)], .89, .922, "red"))
            t.add(m.prism([(q + .02, .86 + .11 * i), (q + .18, .92 + .11 * i), (q + .18, .97 + .11 * i), (q + .02, .91 + .11 * i)], -.922, -.89, "red"))
    t.add(m.blob((-.15, 1.02, 0), (1.50, .40, .84), "sand", subdiv=2, jitter=.05, seed=3))
    rnd = random.Random(6)
    top = lambda x, z: 1.02 + .40 * math.sqrt(max(0, 1 - ((x + .15) / 1.5) ** 2 - (z / .84) ** 2))
    for i in range(26):                                       # bricks, whole and broken
        x, z = rnd.uniform(-1.30, 1.0), rnd.uniform(-.62, .62)
        L = rnd.choice((.115, .115, .07, .05))
        b = m.box(-L, L, -.037, .037, -.055, .055, ("brick", "brick_light", "brick_dark")[i % 3])
        m.rotate(m.rotate(m.rotate(b, "x", rnd.uniform(-35, 35)), "z", rnd.uniform(-35, 35)), "y", rnd.uniform(0, 180))
        t.add(m.move(b, x, top(x, z) + .015, z))
    for i in range(7):                                        # slabs of broken concrete
        x, z, a = rnd.uniform(-1.1, 1.1), rnd.uniform(-.5, .5), rnd.uniform(0, 6)
        ring = [(r * math.cos(a + c), r * math.sin(a + c)) for c, r in ((0, .20), (1.1, .15), (2.3, .22), (3.6, .14), (5.0, .19))]
        b = m.prism(ring if m._area2(ring) > 0 else ring[::-1], -.04, .04, ("concrete", "concrete_dark")[i % 2], axis="y")
        m.rotate(m.rotate(b, "x", rnd.uniform(-38, 38)), "z", rnd.uniform(-38, 38))
        t.add(m.move(b, x, top(x, z) + .04, z))
    t.add(_plank((-1.25, 1.22, -.42), (.75, 1.72, .30)), _plank((-.1, 1.22, .52), (1.45, 1.66, -.30)), m.tube((.35, 1.20, -.5), (1.50, 1.60, .35), .05, "sign_white", segments=9))
    return t.settle()


def _plank(a, b):
    return m.tube(a, b, .085, "wood", segments=4, smooth=False, phase=45)


def bollard():
    """A cast concrete post: eight-sided, a foot, a flat cap and two bands that show in headlights."""
    t = m.Thing("street_bollard_a", smooth_angle=30, ao_reach=.25, ao_strength=.26)
    t.add(m.lathe([(0, 0), (.150, 0), (.150, .07), (.122, .11), (.110, .80), (.090, .82), (.090, .845), (.132, .865), (.138, .915), (.105, .96), (0, .96)], 8, "concrete", exact=True, phase=22.5))
    for y in (.52, .66):
        r = .122 - .012 * (y - .11) / .69
        t.add(m.lathe([(.08, y), (r + .013, y), (r + .012, y + .08), (.08, y + .08)], 8, "yellow", exact=True, phase=22.5))
    return t.settle()


def portable_toilet():
    t = m.Thing("street_toilet_portable_a", smooth_angle=40, ao_reach=.5, ao_strength=.3)
    t.add(m.box(-.56, .56, .055, .14, -.56, .60, "charcoal", bevel=.02),
          m.box(-.53, .53, .13, 2.08, -.53, .53, "blue", bevel=.045),
          m.box(-.42, .42, .16, 1.98, .52, .575, "sky", bevel=.02))
    for x in (-.43, 0, .43):
        t.add(m.box(x - .11, x + .11, 0, .07, -.54, .55, "charcoal", bevel=.015))
    # Moulded stiffeners and high ventilation slots wrap around three sides.
    for angle in (90, 180, 270):
        wall = []
        for x in (-.36, -.12, .12, .36):
            wall += m.box(x - .072, x + .072, .24, 1.52, .51, .568, "blue", bevel=.025, tone=.045)
        for i in range(4):
            y = 1.62 + i * .09
            wall += m.box(-.34, .34, y, y + .038, .52, .556, "navy")
        t.add(m.rotate(wall, "y", angle))
    for y in (.31, 1.19):
        t.add(m.frame(-.275, .275, y, y + .54, .56, .606, .041, "sky", tone=.09))
    for y in (.43, 1.06, 1.72):
        t.add(m.tube((-.42, y - .078, .558), (-.42, y + .078, .558), .028, "navy", segments=8))
    t.add(m.box(.23, .38, .93, 1.16, .565, .602, "navy", bevel=.012),
          m.path_tube([(.31, .96, .59), (.31, .96, .659), (.31, 1.085, .659), (.31, 1.085, .59)],
                      .018, "charcoal", sides=8, up=(1, 0, 0)),
          m.box(.265, .35, 1.112, 1.14, .59, .625, "sign_white"),
          m.box(-.13, .13, 1.83, 1.91, .57, .598, "sign_white"))
    t.add(m.prism([(-.58, 2.06), (.58, 2.06), (.50, 2.20), (0, 2.28), (-.50, 2.20)],
                  -.58, .58, "sign_white", bevel=.02),
          m.lathe([(0, 2), (.056, 2), (.056, 2.36), (.082, 2.37), (.082, 2.40), (0, 2.42)],
                  12, "charcoal", at=(-.38, 0, -.40)))
    return t.settle()


def drain():
    """A kerb inlet as it lies in the street: tar, the gutter that falls to it, the open slot under its concrete lid, and
    the round manhole lid let into the slab behind."""
    t = m.Thing("street_drain_storm_a", smooth_angle=40, ao_reach=.3, ao_strength=.30)
    X, W, Z = 1.0, .62, -.34                                  # the slot runs from -W to W, back to Z
    lid = (0.0, -.64)
    ring = [("concrete", [m.ngon(*lid, .29, 28)])]
    seams = [("ash", [m.rect(x - .008, -.936, x + .008, Z - .004)]) for x in (-.5, .5)]
    t.add(m.prism(m.rect(-X, -.94, X, Z), 0, .15, "concrete_dark", axis="y", paint_hi=dict(regions=ring + seams)))
    studs = [("steel", [m.rect(lid[0] + .078 * i - .025, lid[1] + .078 * k - .025, lid[0] + .078 * i + .025, lid[1] + .078 * k + .025)])
             for i in range(-3, 4) for k in range(-3, 4) if i * i + k * k < 8 and (abs(i), k) != (2, 0)]
    keys = [("black", [m.rect(lid[0] + s * .156 - .034, lid[1] - .016, lid[0] + s * .156 + .034, lid[1] + .016)]) for s in (-1, 1)]
    t.add(m.prism(m.ngon(*lid, .25, 28), .14, .172, "charcoal", axis="y", paint_hi=dict(regions=studs + keys)))
    for s in (-1, 1):                                         # the kerb on either side of the slot
        t.add(m.box(*sorted((s * W, s * X)), 0, .15, Z, 0, "concrete", bevel=.02))
        t.add(m.box(s * .21 - .03, s * .21 + .03, 0, .14, -.12, -.04, "concrete"))
    t.add(m.box(-W, W, 0, .015, Z, 0, "black"), m.box(-W, W, .012, .14, Z, Z + .035, "black"))
    t.add(m.box(-W - .05, W + .05, .125, .18, Z - .02, .02, "concrete", bevel=.014))
    fall = [(-X, .052), (-W, .052), (-W + .16, .022), (W - .16, .022), (W, .052), (X, .052)]                       # the gutter dips in front of the slot
    part, rows = m.new_part(), []
    for x, y in fall:
        rows.append([(x, 0, 0), (x, 0, .30), (x, .055, .30), (x, y, 0)])
    fs = [rows[0], rows[-1][::-1]] + [[a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]] for a, b in zip(rows, rows[1:]) for k in range(4)]
    t.add(m.outward([m.Face(f, "concrete", -.03, "main", False, part) for f in fs]))
    t.add(m.prism(m.rect(-X, .30, X, .94), 0, .058, "charcoal", axis="y", paint_hi=dict(regions=[("yellow", [m.rect(-X + .004, .40, X - .004, .50)])])))
    return t.settle()


def market_stall():
    t = m.Thing("shop_stall_market_a", smooth_angle=40, ao_reach=.6, ao_strength=.30)
    for x in (-1.45, 1.45):
        for z in (-1.45, 1.45):
            t.add(m.tube((x, 0, z), (x, 2.15, z), .03, "steel", segments=6), m.box(x - .09, x + .09, 0, .03, z - .09, z + .09, "steel"))
    part, fs = m.new_part(), []
    c = [(-1.55, 2.12, -1.55), (1.55, 2.12, -1.55), (1.55, 2.12, 1.55), (-1.55, 2.12, 1.55)]
    low = [(x, 1.92, z) for x, y, z in c]
    tip = (0, 2.95, 0)
    for i in range(4):
        j = (i + 1) % 4
        fs += [m.Face([c[i], c[j], tip], ("blue", "sign_white")[i % 2], 0, "main", False, part), m.Face([low[i], low[j], c[j], c[i]], ("sign_white", "blue")[i % 2], 0, "main", False, part),
               m.Face([low[j], low[i], (0, 2.72, 0)], "sign_white", 0, "main", False, part)]
    t.add(m.outward(fs))
    t.add(m.box(-1.3, 1.3, .72, .76, .35, 1.15, "wood"), m.box(-1.33, 1.33, .30, .74, 1.15, 1.18, "maroon"))
    for x in (-1.2, 1.2):
        t.add(m.box(x - .03, x + .03, 0, .72, .45, .50, "charcoal"), m.box(x - .03, x + .03, 0, .72, 1.02, 1.07, "charcoal"))
    rnd = random.Random(5)
    for i, sw in enumerate(("teal", "orange", "sky", "ochre", "pink", "tank_green")):                       # hand-made pots and bowls
        x, z = -1.08 + .43 * i, .55 + .16 * (i % 2)
        h = (.30, .16, .24, .14, .28, .18)[i]
        t.add(m.lathe([(0, .76), (.07, .76), (.13, .76 + h * .45), (.08, .76 + h * .85), (.10, .76 + h), (0, .76 + h * .95)], 12, sw, at=(x, 0, z)))
    for i in range(5):
        t.add(m.box(-1.1 + .46 * i, -.82 + .46 * i, .76, .79 + .02 * (i % 2), .86, 1.08, ("red", "yellow", "lime", "purple", "sky")[i]))
    t.add(m.tube((-1.45, 1.75, -1.40), (1.45, 1.75, -1.40), .02, "charcoal", segments=5))
    for i, sw in enumerate(("red", "teal", "yellow", "navy", "orange", "lime", "maroon")):                   # clothes on a rail
        x = -1.2 + .4 * i
        t.add(m.prism([(x - .05, 1.742), (x - .15, 1.69), (x - .195, 1.50), (x - .125, 1.47), (x - .125, 1.04), (x + .125, 1.04), (x + .125, 1.47), (x + .195, 1.50), (x + .15, 1.69), (x + .05, 1.742)], -1.415, -1.385, sw))
    return t.settle()


def _bloom(at, out, r, n, sw, cup=.35, waist=.55, heart=None):
    """One flower: n pointed petals in a cup, a round heart. out: the way it looks."""
    up = m.norm(out)
    u = m.norm(m.cross(up, (0, 0, 1) if abs(up[2]) < .9 else (1, 0, 0)))
    v = m.cross(up, u)
    put = lambda a, q, h: m.add(at, m.add(m.mul(up, h), m.add(m.mul(u, q * math.cos(a)), m.mul(v, q * math.sin(a)))))
    ring = [put(math.pi * i / n, r if i % 2 == 0 else r * waist, r * cup if i % 2 == 0 else r * cup * .25) for i in range(2 * n)]
    low, mid, part = put(0, 0, -.092), put(0, 0, r * .02), m.new_part()
    fs = []
    for i in range(2 * n):
        a, b = ring[i], ring[(i + 1) % (2 * n)]
        fs += [m.Face([a, b, mid], sw, .04 if i % 2 else -.06, "main", False, part), m.Face([b, a, low], sw, -.14, "main", False, part)]
    fs = m.outward(fs)
    if heart:
        c, h = heart
        eye, part = [put(math.tau * i / 6, r * .33, r * (h - .16)) for i in range(6)], m.new_part()
        fs += m.outward([m.Face(eye[::-1], c, 0, "main", False, part)] + [m.Face([eye[i], eye[(i + 1) % 6], put(0, 0, r * (h + .22))], c, 0, "main", False, part) for i in range(6)])
    return fs


def flowers():
    """Bunches in paper, in buckets on a stepped stand: proteas, daisies, roses, sunflowers, pincushions."""
    t = m.Thing("shop_buckets_flowers_a", smooth_angle=40, ao_reach=.3, ao_strength=.30)
    rnd = random.Random(3)
    for z, y in ((-.45, .34), (0, .17)):                      # the stand: planks on a dark frame
        t.add(m.box(-.96, .96, 0, y - .025, z - .20, z + .20, "wood_dark"))
        for k in range(2):
            t.add(m.box(-1.0, 1.0, y - .03, y, z - .22 + .222 * k, z - .004 + .222 * k, "wood"))
        for x in (-.94, -.32, .32, .94):
            t.add(m.box(x - .04, x + .04, 0, y - .025, z + .19, z + .222, "wood"))
        t.add(m.box(-.96, .96, .045, .085, z + .19, z + .212, "wood") if y > .2 else [])
    kinds = {                                                 # petals, colour, cup, waist, heart, size
        "protea": (8, "pink", .85, .72, ("cream", .42), .088), "daisy": (8, "sign_white", .12, .34, ("yellow", .06), .080),
        "rose": (5, "red", .55, .80, ("maroon", .30), .066), "sunflower": (8, "yellow", .15, .62, ("wood_dark", .04), .095),
        "pincushion": (8, "orange", .60, .35, ("red", .25), .078), "iris": (4, "jac", .45, .42, ("yellow", .10), .078),
        "peach": (5, "peach", .55, .80, ("orange", .30), .066), "gerbera": (8, "lamp_red", .14, .58, ("black", .06), .078), "purple": (7, "purple", .40, .5, ("lime", .2), .070)}
    order = ("daisy", "protea", "sunflower", "rose", "iris", "pincushion", "peach", "gerbera", "purple")
    papers = ("sky", "mortar", "sign_white", "mortar", "sign_white", "teal", "sign_white", "mortar", "yellow")
    for k, name in enumerate(order):
        x, z, y = -.64 + .64 * (k % 3), (-.45, 0, .45)[k // 3], (.34, .17, 0)[k // 3]
        t.add(m.lathe([(0, y), (.115, y), (.160, y + .28), (.138, y + .28), (0, y + .24)], 11, ("charcoal", "tank_green", "blue")[(k + k // 3) % 3], at=(x, 0, z), exact=True))
        part, n = m.new_part(), 6                             # the paper round the stems, its edge in points
        ring = lambda r, h, jag=0: [(x + (r + jag * (i % 2)) * math.cos(math.tau * i / (2 * n)), h + jag * 1.6 * (i % 2), z + (r + jag * (i % 2)) * math.sin(math.tau * i / (2 * n))) for i in range(2 * n)]
        a, b, c = ring(.07, y + .20), ring(.165, y + .46, .018), ring(.10, y + .43)
        fs = [m.Face(a[::-1], papers[k], 0, "main", False, part), m.Face(c, "leaf_dark", 0, "main", False, part)]
        for i in range(2 * n):
            j = (i + 1) % (2 * n)
            fs += [m.Face([a[i], a[j], b[j]], papers[k], -.05 * (i % 2), "main", False, part), m.Face([a[i], b[j], b[i]], papers[k], -.05 * (i % 2), "main", False, part), m.Face([b[i], b[j], c[j]], papers[k], -.1, "main", False, part), m.Face([b[i], c[j], c[i]], papers[k], -.1, "main", False, part)]
        t.add(m.outward(fs))
        t.add(m.blob((x, y + .47, z), (.135, .085, .135), "leaf_dark", subdiv=0, jitter=.04, seed=k, smooth=True))
        count, sw, cup, waist, heart, r = kinds[name]
        for i in range(6):
            c, lean = math.tau * i / 5 + k, 0 if i == 5 else .72
            d = (lean * math.cos(c), 1, lean * math.sin(c))
            q = .125 if lean else 0
            t.add(_bloom((x + q * math.cos(c), y + (.535 if lean else .595) + rnd.uniform(-.012, .016), z + q * math.sin(c)), d, r, count, sw, cup, waist, heart))
        for i in range(3):
            c = math.tau * (i + .5) / 3 + k * 1.3
            u, w = math.cos(c), math.sin(c)
            t.add(leaf((x + .08 * u, y + .44, z + .08 * w), (x + .17 * u, y + .55, z + .17 * w), (x + .215 * u, y + .60, z + .215 * w), .03, "leaf", .3))
    return t.settle()


THINGS = {
    "home_toilet_outside_a": toilet, "home_carport_a": carport, "home_lapa_thatch_a": lapa, "yard_pen_livestock_a": pen, "street_skip_a": skip_bin,
    "street_bollard_a": bollard, "street_toilet_portable_a": portable_toilet, "street_drain_storm_a": drain, "shop_stall_market_a": market_stall,
    "shop_buckets_flowers_a": flowers,
}
