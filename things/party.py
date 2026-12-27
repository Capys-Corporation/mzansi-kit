"""Celebrations: weddings, funerals, birthdays and heritage day, in centimetres. Plain colours only, no patterns of any people or faith."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.gear import _flame
from things.sport import _hoop, cells, loft, ribbon, sheet


def tent():
    t = m.Thing("party_tent_frame_a", smooth_angle=30, ao_reach=1.2, ao_strength=.30)
    W, D, H, R = 4.9, 2.86, 2.4, 3.86
    for x in (-W, 0, W):
        for z in (-D, D):
            t.add(m.tube((x, 0, z), (x, H, z), .045, "steel", segments=6), m.box(x - .11, x + .11, 0, .03, z - .11, z + .11, "steel"))
        t.add(m.path_tube([(x, H - .10, -D), (x, R - .13, 0), (x, H - .10, D)], .04, "steel", sides=5, up=(1, 0, 0)))
    t.add(m.tube((-W, R - .13, 0), (W, R - .13, 0), .035, "steel", segments=5), *[m.tube((-W, H - .10, z), (W, H - .10, z), .035, "steel", segments=5) for z in (-D, D)])
    xs = [-W - .1, -W + .08]                                  # the roof cloth: tight over the frames, slack between, with sewn seams
    for i in range(4):
        a = -W + W * i / 2
        xs += [a + W / 4, a + W / 2 - (.08 if i == 3 else .05)] + ([] if i == 3 else [a + W / 2 + .05])
    xs.append(W + .1)
    slack = lambda x: .06 * math.sin(math.pi * min(abs(x), W) / W) ** 2
    grid = []
    for x in xs:
        row = []
        for k in range(-3, 4):
            q = k / 3
            row.append((x, R - .02 - abs(q) * (R - H) - slack(x) * math.sin(math.pi * abs(q)) * 1.3, q * (D + .14)))
        grid.append(row)
    t.add(sheet(grid, .035, "sign_white", lambda i, j: "ash" if xs[i + 1] - xs[i] < .19 else "sign_white"))
    for s in (-1, 1):                                         # a scalloped edge
        z = s * (D + .09)
        for i in range(10):
            x, w = -W + .98 * i, .98
            t.add(m.prism([(x + .01, H + .02), (x + w - .01, H + .02), (x + w - .01, H - .2), (x + w * .82, H - .3), (x + w / 2, H - .34), (x + w * .18, H - .3), (x + .01, H - .2)], z - .025, z + .025, "teal" if i % 2 else "sign_white"))
    for x in (-W - .04, W + .04):                             # end gables
        t.add(m.prism([(-D, H - .12), (D, H - .12), (D, H - .02), (0, R - .06), (-D, H - .02)], x - .02, x + .02, "sign_white", axis="x"))
    hole = lambda x: [(x - .7, .7), (x + .7, .7), (x + .7, 1.55), (x + .5, 1.82), (x, 1.98), (x - .5, 1.82), (x - .7, 1.55)]
    seams = [("ash", [m.rect(x - .03, .02, x + .03, H - .12)]) for x in (-W / 2, 0, W / 2)] + [("ash", [m.rect(-W + .02, .02, W - .02, .09)])]
    panes = [("ash", [[(c + (x - c) * 1.09, 1.34 + (y - 1.34) * 1.09) for x, y in hole(c)]]) for c in (-3.675, -1.225, 1.225, 3.675)] + [("sky", [hole(c)]) for c in (-3.675, -1.225, 1.225, 3.675)]
    t.add(m.prism(m.rect(-W, 0, W, H - .1), -D - .02, -D + .02, "sign_white", paint_lo=dict(regions=seams + panes), paint_hi=dict(regions=seams + panes)))      # the back wall, its windows seen from both sides
    for x in (-W, 0, W):                                      # ropes to pegs in the ground
        for s in (-1, 1):
            p = (x * 1.105, .1, s * 3.36)
            t.add(m.tube((x, H - .06, s * (D + .05)), p, .014, "wood", segments=4), m.tube((p[0], 0, p[2] - s * .03), (p[0], .24, p[2] + s * .03), .025, "orange", segments=5))
    return t.settle()


def trestle():
    t = cm("party_table_trestle_a", 45, .4)
    t.add(m.box(-84, 84, 71, 75, -32, 32, "wood"))
    for x in (-66, 66):
        for s in (-1, 1):
            t.add(m.tube((x, 73, s * 4), (x, 0, s * 32), 2.0, "charcoal", segments=5))
        t.add(m.tube((x, 24, -23), (x, 24, 23), 1.6, "charcoal", segments=5))
    # one white cloth with a green runner woven in: flat on the top, over all four edges, hanging in folds
    X, Z, B = 90, 38, 9
    line = [(X, z) for z in (-B, 0, B, 20, 30)] + [(X - 3, Z)] + [(x, Z) for x in range(72, -73, -18)] + [(-X + 3, Z)] + [(-X, z) for z in (30, 20, B, 0, -B, -20, -30)] + [(-X + 3, -Z)] + [(x, -Z) for x in range(-72, 73, 18)] + [(X - 3, -Z)] + [(X, -30), (X, -20)]
    runner = lambda k: abs(line[k][0]) == X and abs(line[(k + 1) % len(line)][0]) == X and max(abs(line[k][1]), abs(line[(k + 1) % len(line)][1])) <= B
    def ring(y, out, fold):
        row = []
        for i, (x, z) in enumerate(line):
            f = out + (fold if i % 2 else -fold)
            row.append((x + (f * math.copysign(1, x) if abs(x) >= X - 3 else 0), y, z + (f * math.copysign(1, z) if abs(z) >= 30 else 0)))
        return row
    rows = [ring(77.4, 0, 0), ring(76, .8, 0), ring(58, 1.4, .7), ring(41, 1.9, 1.3), ring(41, .4, 1.3), ring(58, -.5, .7), ring(74.6, -1.2, 0)]
    cloth = loft(rows, "sign_white", lambda i, k: "teal" if runner(k) else "sign_white")
    top = cloth.pop(-2)                                       # the flat top in three strips, so the runner lies in the cloth itself
    part = top.part
    pt = lambda q: (q[0], 77.4, q[1])
    side = [q for q in line if q[1] >= B]
    back = [q for q in line if q[1] <= -B]
    mid = [q for q in line if abs(q[1]) <= B]
    order = lambda qs: sorted(qs, key=lambda q: -math.atan2(q[1] - sum(p[1] for p in qs) / len(qs), q[0]))
    for qs, sw in ((side, "sign_white"), (back, "sign_white"), (mid, "teal")):
        f = m.Face([pt(q) for q in order(qs)], sw, 0.0, "main", True, part)
        if m.newell(f.pts)[1] < 0:
            f.pts.reverse()
        cloth.append(f)
    t.add(cloth)
    for x, r, sw, food in ((-60, 13, "steel", "sand"), (-28, 11, "red", "lime"), (24, 13, "steel", "orange"), (58, 11, "blue", "sign_white")):
        z = 22 if x in (-28, 58) else -21
        t.add(m.lathe([(0, 77.3), (r * .55, 77.3), (r * .85, 81), (r, 86), (r * .93, 86), (0, 84)], 12, sw, at=(x, 0, z)), m.blob((x, 85, z), (r * .85, 5, r * .85), food, subdiv=1, jitter=.06, seed=int(r + x)))
    t.add(m.lathe([(0, 77.3), (8, 77.3)] + [(q, 78.2 + 1.7 * i + d) for i in range(3) for q, d in ((12, 0), (12, .8), (10.4, .8))] + [(8, 81.8), (0, 81.8)], 9, "sky", at=(-60, 0, 22), colours=["blue", "blue", "sky", "sky", "blue", "sky", "sky", "blue", "sky", "sky", "sky", "sky"]))      # plates, one on the other
    for i, sw in enumerate(("orange", "lamp_green", "red")):
        t.add(m.lathe([(0, 77.3), (4.4, 77.3), (4.4, 94), (3.6, 98), (1.8, 102), (1.8, 106), (2, 106), (2, 108), (0, 108)], 9, sw, at=(-10 + 11 * i, 0, 0), colours=[sw, sw, sw, sw, sw, "sign_white", "sign_white", "sign_white"]))
    return metres(t)


def pots():
    t = cm("party_pots_fire_a", 55, .4)
    rnd = random.Random(2)
    for i, (x, r) in enumerate(((-55, 27), (12, 23), (68, 20))):
        pot = m.lathe([(0, 20), (r * .55, 21), (r * .95, 30), (r * 1.06, 42), (r * .92, 55), (r * 1.0, 58), (r * 1.0, 60), (r * .86, 60), (r * .86, 54), (0, 54)], 16, "black", at=(x, 0, 0), colours=["black"] * 8 + [("cream", "tile", "lime")[i]])
        for k in range(3):                                    # three-legged iron pots
            a = math.tau * k / 3 + .5
            pot += m.tube((x + r * .62 * math.cos(a), 26, r * .62 * math.sin(a)), (x + r * .84 * math.cos(a), .9, r * .84 * math.sin(a)), 2.4, "black", segments=6)
        pot += m.path_tube([(x - r * 1.0, 50, 0), (x - r * .9, 68, 0), (x, 79, 0), (x + r * .9, 68, 0), (x + r * 1.0, 50, 0)], 1.0, "charcoal", sides=5, up=(0, 0, 1))
        t.add(pot)
        for k in range(6):
            a = math.tau * k / 6 + i
            t.add(m.tube((x + 4 * math.cos(a), 4, 4 * math.sin(a)), (x + (r + 6) * math.cos(a), 3, (r + 6) * math.sin(a)), 2.7, ("bark", "wood_dark")[k % 2], segments=5))
            t.add(_flame(x + 9 * math.cos(a), 5, 9 * math.sin(a), 4.2, rnd.uniform(12, 17), ("lamp_amber", "ember")[k % 2]))
    t.add(m.tube((11, 52, 3.4), (32, 96, 16), 1.6, "wood", segments=6))                                       # the long stirring spoon
    return metres(t)


def speakers():
    t = cm("party_speaker_stack_a", 45, .4)
    for x in (-62, 62):
        o = 1 if x > 0 else -1
        for w, y0, y1, d, r in ((32, 0, 66, 25, 24), (26, 65.7, 134, 22, 17)):
            t.add(m.box(x - w, x + w, y0, y1, -d, d - 3, "maroon", bevel=1.5), m.box(x - w + 2.4, x + w - 2.4, y0 + 2.4, y1 - 2.4, d - 6, d, "black"))      # a painted cabinet with a black front
            for s in (-1, 1):                                 # steel corners and a grip in each side
                for y in (y0 + .4, y1 - 6.4):
                    t.add(m.box(*sorted((x + s * (w + .9), x + s * (w - 5))), y, y + 6, d - 8, d + 2.2, "steel"))
                c = (y0 + y1) / 2 + 6
                t.add(m.box(*sorted((x + s * (w - 1), x + s * (w + 2))), c - 5, c + 5, -9, 9, "black"), m.box(*sorted((x + s * (w + 1), x + s * (w + 4))), c - 1, c + 1, -6, 6, "steel"))
            y = y0 + 12                                       # behind: a plate with two sockets
            t.add(m.box(x - 9, x + 9, y - 5, y + 7, -d - 2, -d + 1, "steel"), *[m.lathe([(0, 0), (2.6, 0), (2.6, 2.4), (0, 2.4)], 8, "black", at=(x + q, y + 1, -d - 4.1), axis="z", exact=True) for q in (-4, 4)])
            y = 33 if y0 == 0 else 90
            t.add(m.lathe([(0, d - 1), (r, d - 1), (r, d + 2.6), (r * .9, d + 2.6), (r * .84, d + 1.4), (r * .77, d + 2.4), (r * .30, d + .3), (0, d + 2.4)], 21, "black", at=(x, y, 0), axis="z", colours=["black", "steel", "steel", "black", "black", "ash", "yellow"]))
        t.add(m.frame(x - 15, x + 15, 114.6, 125.4, 20, 24.2, 2.2, "steel"))                                  # the horn for the high notes
        t.add(loft([[(x + a * p, 120 + b * q, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, q, z in ((15.4, 5.8, 21.4), (15.4, 5.8, 24.1), (5, 2, 22.4))], "ash", ends=("ash", "black"), smooth=False))
        t.add(m.path_tube([(x - o * 4, 13, -28), (x - o * 9, 5, -31), (x - o * 24, 1, -31), (x - o * 40, 1, -30), (x - o * 48, 9, -27), (x - o * 50, 24, -21.6)], .9, "black", sides=6, up=(0, 0, 1)),
              m.path_tube([(x - o * 4, 78.6, -25), (x - o * 8, 70, -28), (x - o * 26, 54, -29), (x - o * 44, 50, -27), (x - o * 48, 49, -19)], .9, "black", sides=6))
    t.add(m.box(-28, 28, 0, 40, -22, 16, "charcoal", bevel=1), m.box(-26, 26, 39.7, 58, -20, 14, "steel", bevel=1), m.box(-23, 23, 42.5, 55, 11, 16, "black", bevel=.4))
    for i in range(5):
        t.add(m.lathe([(0, 14.6), (2.2, 14.6), (1.9, 18.2), (0, 18.2)], 9, ("sign_white", "lamp_red", "sign_white", "lamp_green", "sign_white")[i], at=(-17 + 8.5 * i, 48.6, 0), axis="z", exact=True))
    t.add(*[m.box(-24, 24, y, y + 7, 14.6, 18, "steel", bevel=.6) for y in (6, 18)])                          # drawers of the rack
    t.add(*[m.box(-20, 20, y, y + 2, -24, -21, "black") for y in (8, 14, 20, 26)], *[m.box(-18 + 12 * i, -12 + 12 * i, 45, 51, -22, -19, "black") for i in range(4)])
    t.add(m.path_tube([(4, 57, 4), (4, 66, 6), (12, 78, 10)], .8, "steel", sides=5), m.tube((12, 78, 10), (18, 86, 13), 2.0, "black", segments=7), m.blob((19.6, 88, 13.8), (3.6, 3.6, 3.6), "steel", subdiv=1, smooth=True))
    return metres(t)


def cake():
    t = cm("party_cake_balloons_a", 60, .35)
    t.add(m.lathe([(0, 0), (18, 0), (19, 1.4), (4, 3), (4, 10), (20, 12), (20, 13.4), (0, 13.4)], 18, "sky"))
    t.add(m.lathe([(0, 13.4), (16, 13.4), (16, 23), (15, 24), (0, 24)], 18, "pink"), m.lathe([(0, 24), (11, 24), (11, 32), (10, 33), (0, 33)], 16, "sign_white"))
    for r, y, n, sw in ((16, 24, 14, "sign_white"), (11, 33, 10, "pink")):
        for i in range(n):
            a = math.tau * i / n
            t.add(m.blob(((r - .9) * math.cos(a), y, (r - .9) * math.sin(a)), (1.9, 1.7, 1.9), sw, subdiv=0, smooth=True))
    for i in range(5):
        a = math.tau * i / 5
        x, z = 5.6 * math.cos(a), 5.6 * math.sin(a)
        t.add(m.tube((x, 33, z), (x, 41, z), .8, ("yellow", "blue", "red", "lamp_green", "orange")[i], segments=6), _flame(x, 41, z, 1.1, 3.4))
    for x, y, z, sw in ((-30, 98, -4, "red"), (-42, 122, -8, "yellow"), (-24, 132, 2, "blue"), (31, 102, -4, "lamp_green"), (42, 126, -6, "orange"), (25, 138, 2, "purple")):
        s = -1 if x < 0 else 1
        t.add(m.lathe([(0, -17), (4, -14.4), (11, -3), (12.4, 5), (9, 13), (0, 17)], 12, sw, at=(x, y, z)), m.lathe([(0, -19), (2, -19), (.8, -16.4), (0, -16.4)], 6, sw, at=(x, y, z)))
        t.add(m.path_tube([(x, y - 18.6, z), (x * .82, y - 50, z), (s * 27, 6, -2)], .3, "charcoal", sides=3))
    for s in (-1, 1):
        t.add(m.box(s * 27 - 7, s * 27 + 7, 0, 11, -9, 5, ("teal", "maroon")[s > 0], bevel=.5), m.box(s * 27 - 1.6, s * 27 + 1.6, 0, 13.2, -11, 7, "yellow"))
    return metres(t)


def bunting():
    t = cm("party_bunting_a", 45, .3)
    for x in (-250, 250):
        t.add(m.tube((x, 0, 0), (x, 262, 0), 3.4, "wood", segments=6), m.lathe([(0, 0), (20, 0), (18, 14), (0, 14)], 8, "concrete", at=(x, 0, 0), smooth=False))
    sag = lambda x: 256 - 46 * (1 - (x / 250) ** 2)
    pts = [(x, sag(x), 0) for x in range(-250, 251, 25)]
    t.add(m.path_tube(pts, .8, "charcoal", sides=4))
    colours = ("red", "yellow", "teal", "orange", "blue", "lime", "purple", "pink")
    for i in range(16):
        x = -228 + 456 * i / 15
        y = sag(x)
        t.add(m.move(m.rotate(m.prism([(-12, 0), (12, 0), (0, -27)], -.5, .5, colours[i % 8]), "x", (i % 3 - 1) * 9), x, y + .5, 0))
    return metres(t)


def _bow(size, sw):
    """Two loops, two tails and a knot, of the same flat ribbon; stands on y = 0."""
    g, w = [], size * .62
    for s in (-1, 1):
        g += ribbon([(0, size * .12, 0), (s * size * .5, size * .62, 0), (s * size * 1.1, size * .72, 0), (s * size * 1.16, size * .30, 0), (s * size * .6, size * .10, 0), (0, size * .10, 0)], w, size * .07, sw, (0, 0, 1), steps=2)
        g += ribbon([(s * size * .05, size * .2, s * size * .1), (s * size * .4, size * .12, size * .5), (s * size * .8, size * .05, size * 1.05)], w * .8, size * .07, sw, (1, 0, -s * .7), steps=2)
    return g + m.blob((0, size * .24, 0), (size * .24, size * .24, size * .34), sw, subdiv=1, smooth=True)


def gifts():
    t = cm("party_gifts_a", 45, .3)
    for x, y, z, w, h, d, turn, sw, rib, lid in ((-20, 0, 0, 21, 26, 18, 8, "red", "sign_white", 1), (23, 0, -4, 18, 19, 18, -14, "teal", "yellow", 0), (4, 0, 25.4, 14, 13, 12.5, 24, "yellow", "red", 1), (-19, 26, -1, 13.5, 13, 12, -10, "blue", "orange", 0), (24, 19, -5, 11, 11, 11, 20, "pink", "sign_white", 0)):
        q = 2.0 + .03 * w                                     # half as wide as the ribbon, which lies in the paper itself
        paint = lambda side, a, b, c, q=q: rib if abs(a) < q and side not in ("left", "right") or abs(c) < q and side not in ("front", "back") else sw
        body = (w - 1, d - 1, h - 6.5) if lid else (w, d, h)
        g = cells([-body[0], -q, q, body[0]], [0, body[2]], [-body[1], -q, q, body[1]], paint)
        if lid:
            g += cells([-w, -q, q, w], [h - 7, h], [-d, -q, q, d], paint)
        if rib != "yellow" and sw != "red":                   # not where another one stands on top
            g += m.move(m.rotate(_bow(4.0 + .26 * w, rib), "y", 20), 0, h - .15, 0)
        t.add(m.move(m.rotate(g, "y", turn), x, y, z))
    return metres(t)


def cap():
    t = cm("party_graduation_cap_a", 50, .3)
    t.add(m.lathe([(0, 0), (9.6, 0), (9.6, 1), (9.2, 7.9), (0, 8)], 14, "black"))
    t.add(m.rotate(m.box(-13, 13, 7.8, 9.0, -13, 13, "black", bevel=.3), "y", 45))
    t.add(m.lathe([(0, 8.8), (1.2, 8.8), (1.0, 10.2), (0, 10.4)], 8, "yellow"))
    t.add(m.path_tube([(0, 9.8, 0), (7, 9.5, 5), (12.6, 9.4, 7.6), (13.9, 8.6, 8.3), (14.3, 6, 8.6), (14.3, 3, 8.6)], .4, "yellow", sides=5))
    t.add(m.lathe([(0, 0), (1.3, 0), (1.05, 2.6), (.6, 3.4), (.75, 3.7), (.75, 4.2), (0, 4.5)], 8, "yellow", at=(14.3, 0, 8.6)))
    s = m.lathe([(0, -9.4), (.7, -9.8), (.7, -10), (1.3, -10), (1.3, -9.6), (1.9, -9.6), (1.9, -10), (2.6, -10), (2.6, -.95), (2.6, .95), (2.6, 10), (1.9, 10), (1.9, 9.6), (1.3, 9.6), (1.3, 10), (.7, 10), (.7, 9.8), (0, 9.4)], 12, "sign_white", axis="x",
                colours=["ash", "ash", "sign_white", "ash", "ash", "ash", "sign_white", "sign_white", "red", "sign_white", "sign_white", "ash", "ash", "ash", "sign_white", "ash", "ash"])       # rolled up, its ribbon tied round it
    s += m.move(_bow(2.3, "red"), 0, 2.35, 0)
    t.add(m.move(m.rotate(s, "y", -24), 2, 2.6, 21))
    return metres(t)


def drum():
    t = cm("party_drum_a", 60, .35)
    wood = [(0, 0), (10.6, 0), (11.6, 1), (11.8, 3), (10.4, 7), (8.8, 12), (8.1, 17), (8.4, 22), (10.4, 28), (13.4, 34), (16.0, 41), (17.4, 48), (17.8, 54)]
    t.add(m.lathe(wood + [(18.1, 54.4), (18.1, 58.4), (17.5, 60), (16.4, 60.6), (0, 60.6)], 22, "wood_dark", colours=["wood_dark", "wood_dark", "ochre", "wood_dark"] + ["wood_dark"] * 8 + ["cream"] * 6))
    def at(y):                                                # how thick the wood is at a height
        for (r0, y0), (r1, y1) in zip(wood, wood[1:]):
            if y0 <= y <= y1 and y1 > y0:
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    n = 13
    for i in range(2 * n):                                    # one rope, up and down round the whole drum, lying on the wood
        line = []
        for k in range(6):
            q = k / 5 if i % 2 == 0 else 1 - k / 5
            y, a = 24.5 + 30 * q, math.tau * (i + k / 5) / (2 * n)
            line.append(((at(min(y, 54)) + .35) * math.cos(a), y, (at(min(y, 54)) + .35) * math.sin(a)))
        t.add(m.path_tube(line, .5, "cream", sides=3))
    for y, r, w in ((24.2, 10.0, .9), (54.6, 18.7, 1.0), (50.6, 18.5, .7)):
        t.add(_hoop([(r * math.cos(math.tau * i / 22), y, r * math.sin(math.tau * i / 22)) for i in range(22)], w, "red", 4))
    return metres(t)


def marimba():
    t = cm("party_marimba_a", 45, .4)
    n = 12
    for i in range(n):
        x = -66 + 132 * i / (n - 1)
        L = 27 - 10 * i / (n - 1)
        t.add(m.box(x - 5.2, x + 5.2, 82, 85, -L, L, "brick", bevel=.7))
        t.add(m.tube((x, 79, 0), (x, 79 - 1.6 * L, 0), 4.2, "sky" if i % 2 else "teal", segments=8), m.tube((x, 78, 0), (x, 82.4, 0), 1.2, "wood_dark", segments=5))
    for s in (-1, 1):
        t.add(m.tube((-74, 80.5, s * 18), (74, 80.5, s * 9.4), 1.8, "wood_dark", segments=5))
        for x in (-72, 72):
            t.add(m.tube((x, 80, s * (18 if x < 0 else 9.4)), (x * 1.04, 0, s * 26), 2.4, "wood_dark", segments=6))
    for x in (-72, 72):
        z = 23.6 if x < 0 else 20.8
        t.add(m.tube((x * 1.027, 26, -z), (x * 1.027, 26, z), 1.7, "wood_dark", segments=5))
    for x, a in ((-18, 24), (14, -30)):                       # two mallets
        s = m.tube((0, 0, -17), (0, 0, 17), .8, "wood", segments=5) + m.blob((0, 0, 18), (2.8, 2.8, 2.8), "red", subdiv=1, smooth=True)
        t.add(m.move(m.rotate(s, "y", a), x, 87.6, 4))
    return metres(t)


THINGS = {
    "party_tent_frame_a": tent, "party_table_trestle_a": trestle, "party_pots_fire_a": pots, "party_speaker_stack_a": speakers,
    "party_cake_balloons_a": cake, "party_bunting_a": bunting, "party_gifts_a": gifts, "party_graduation_cap_a": cap, "party_drum_a": drum,
    "party_marimba_a": marimba,
}
