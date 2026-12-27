"""Celebrations and street play, in centimetres. Plain colours only: no faith, no team, no character."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.sport import _hoop, cells, grounded, loft, ribbon, sheet

GAY = ("red", "yellow", "blue", "orange", "sign_white", "pink", "lamp_green")


def round_(c, r, sw, sides=8):
    """A small ball with few faces."""
    return m.lathe([(0, -r), (r * .68, -r * .73), (r, 0), (r * .68, r * .73), (0, r)], sides, sw, at=c, exact=True)


def ring_flat(c, r, wide, thick, sw, way, n=10):
    """A paper ring: a flat band closed on itself. way: the direction of the hole."""
    way = m.norm(way)
    u = m.norm(m.cross((0, 1, .01), way))
    v = m.cross(way, u)
    rows = []
    for i in range(n):
        a = math.tau * i / n
        d = m.add(m.mul(u, math.cos(a)), m.mul(v, math.sin(a)))
        rows.append([m.add(c, m.add(m.mul(d, r + p * thick / 2), m.mul(way, q * wide / 2))) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return loft(rows, sw, ring=True)


# ---------------------------------------------------------------- summer in December
def summer_tree():
    t = cm("party_tree_summer_a", 50, .3)
    t.add(m.lathe([(0, 0), (15.5, 0), (21, 27), (22.5, 28), (22.5, 30.5), (19.5, 30.5), (19, 26), (0, 26)], 20, "teal", colours=["teal"] * 6 + ["bark"], exact=True))
    t.add(m.tube((0, 20, 0), (0, 150, 0), 3.4, "bark", segments=8, r1=1.6))
    tiers = ((42, 50, 86, 17), (70, 41, 112, 13), (96, 32, 136, 9), (120, 22, 160, 0))
    n = 20
    for k, (y, r, top, r1) in enumerate(tiers):               # four skirts of leaves with a deep, uneven edge
        def row(q, h, deep, turn=k * .13):
            return [((q * (1 + (deep if i % 2 else -deep))) * math.cos(math.tau * i / n + turn), h - (2.6 if i % 2 else 0) * (deep > .05), (q * (1 + (deep if i % 2 else -deep))) * math.sin(math.tau * i / n + turn)) for i in range(n)]
        t.add(loft([row(3, y + 11, 0), row(r * .72, y + 3.5, .05), row(r * .95, y, .09), row(r * .80, y + 9, .05), row((r + r1) * .52, y + (top - y) * .52, .02), row(max(r1, 2.2), top, 0)], "leaf" if k % 2 else "leaf_dark", smooth=False))
    at = lambda y: next((r * .95 + ((r + r1) * .52 - r * .95) * min(1, (y - y0) / ((top - y0) * .52)) for y0, r, top, r1 in reversed(tiers) if y >= y0), 45)
    for i in range(13):                                       # baubles hang at the edges
        k = (0, 0, 1, 0, 1, 2, 0, 1, 2, 3)[i % 10]
        y, r = tiers[k][0], tiers[k][1]
        a = 2.399 * i + .3
        c = (r * .94 * math.cos(a), y - 3.0, r * .94 * math.sin(a))
        t.add(round_(c, 3.9, ("red", "yellow", "blue", "orange", "pink")[i % 5]), m.tube((c[0], c[1] + 3, c[2]), (c[0], c[1] + 7.5, c[2]), .6, "steel", segments=4, exact=True))
    turns = 2.05                                              # one paper chain winds round it
    spot = lambda q: ((lambda y, a: ((at(y) + 1.2) * math.cos(a), y - 2.2 * abs(math.sin(3.5 * a)), (at(y) + 1.2) * math.sin(a)))(54 + 84 * q, math.tau * turns * (1 - (1 - q) ** 1.0)))
    pts, q = [spot(0)], 0.0
    while q < 1 and len(pts) < 200:
        q += .0005
        if math.dist(spot(q), pts[-1]) >= 11.6:
            pts.append(spot(q))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = m.norm(m.sub(b, a))
        side = m.norm(m.cross(d, (0, 1, 0)))
        t.add(ring_flat(m.mul(m.add(a, b), .5), 6.5, 3.2, .8, ("sign_white", "red", "yellow")[i % 3], side if i % 2 else m.cross(side, d), 6))
    t.add(round_((0, 166, 0), 6.4, "yellow", 12))                 # a sun on top: it is summer
    for i in range(10):
        a = math.tau * i / 10
        d = (math.cos(a), math.sin(a), 0)
        t.add(m.tube(m.add((0, 166, 0), m.mul(d, 5)), m.add((0, 166, 0), m.mul(d, 13.5)), 1.9, "lamp_amber", segments=4, r1=.5, exact=True))
    return metres(t)


def cracker(x, y, z, turn, sw, band):
    """A paper cracker: a roll with two pinched ends."""
    g = m.lathe([(0, -13), (2.7, -13), (.9, -7.6), (2.4, -6.4), (2.4, -2), (2.4, 2), (2.4, 6.4), (.9, 7.6), (2.7, 13), (0, 13)], 8, sw, axis="x", colours=[sw] * 4 + [band] + [sw] * 4, exact=True)
    return m.move(m.rotate(g, "y", turn), x, y + 2.2, z)


def fan(x, y, z, turn):
    """A desk fan."""
    g = m.lathe([(0, 0), (9, 0), (9.5, 1.2), (6, 3), (0, 3)], 16, "teal", exact=True) + m.tube((0, 2, 0), (0, 20, 0), 1.3, "steel", segments=7)
    g += m.lathe([(0, -10), (3.4, -9.4), (4.4, -6), (4.4, -1), (0, -1)], 9, "teal", at=(0, 21, 0), axis="z", exact=True)
    for zz, r in ((0, 14.5), (5.6, 14.5)):
        g += _hoop([(r * math.cos(math.tau * i / 16), 21 + r * math.sin(math.tau * i / 16), zz) for i in range(16)], .6, "steel", 4)
    for i in range(6):
        a = math.tau * i / 6
        c, s = math.cos(a), math.sin(a)
        g += m.path_tube([(2.4 * c, 21 + 2.4 * s, 7.2), (14.5 * c, 21 + 14.5 * s, 5.6), (14.7 * c, 21 + 14.7 * s, 0), (3.4 * c, 21 + 3.4 * s, -2)], .28, "steel", sides=3, smooth=False)
    g += m.lathe([(0, 5.8), (2.8, 5.8), (2.8, 7.8), (0, 8.4)], 10, "teal", at=(0, 21, 0), axis="z", exact=True)
    for i in range(3):
        a = math.tau * i / 3
        b = m.prism([(1, -2), (7, -4.6), (12, -3.4), (12.4, 1.6), (6, 2.6), (1, 1.4)], 2.4, 3.2, "sky", bevel=0)
        g += m.move(m.rotate(m.rotate(b, "x", 14, (0, 0, 2.8)), "z", math.degrees(a)), 0, 21, 0)
    g += m.tube((0, 21, -2), (0, 21, 6), 1.1, "steel", segments=6)
    return m.move(m.rotate(g, "y", turn), x, y, z)


def december_table():
    t = cm("party_table_december_a", 45, .4)
    for x in (-98, 98):                                       # a long wooden table on two trestles
        for z in (-1, 1):
            t.add(m.tube((x, 73, z * 12), (x, 0, z * 42), 3.2, "wood_dark", segments=6))
        t.add(m.box(x - 3, x + 3, 27, 34, -34, 34, "wood_dark"))
    t.add(m.box(-95, 95, 27.5, 32.5, -3, 3, "wood_dark"))
    for i in range(5):
        t.add(m.box(-120, 120, 71, 76, -48 + 19.4 * i, -48 + 19.4 * i + 18.6, "wood"))
    t.add(m.box(-112, 112, 69, 73, -44, 44, "wood_dark"))
                                                              # a bright runner over it, hanging down at both ends
    line = [(-122.2, 46), (-122.6, 60), (-122.2, 75), (-118, 78)] + [(-60 + 60 * i, 78) for i in range(3)] + [(118, 78), (122.2, 75), (122.6, 60), (122.2, 46)]
    t.add(sheet([[(x, y, z) for z in (-24, -20, 20, 24)] for x, y in line], 1.6, "yellow", lambda i, j: "red" if j in (0, 2) else "yellow"))
    Y = 78.7
    # trifle in a glass bowl: jelly, sponge, custard and cream
    t.add(m.lathe([(0, 0), (8, 0), (3, 2.6), (3, 5), (9, 6.5), (12, 10), (13.4, 14), (14.2, 18), (14.6, 22), (13, 22.5), (6, 25.5), (0, 26.5)], 14, "sign_white", at=(4, Y - .4, 0), colours=["sky", "sky", "sky", "sky", "red", "sand", "yellow", "red", "sign_white", "sign_white", "sign_white"], exact=True))
    for i in range(4):
        a = math.tau * i / 4
        t.add(round_((4 + 8 * math.cos(a), Y + 24.6, 8 * math.sin(a)), 1.9, "red", 6))
    t.add(round_((4, Y + 26.8, 0), 2.0, "red"))
    # cold meat on a dish, with a carving knife
    dish = lambda x, z, a, b, sw: loft([[(x + q * a * math.cos(math.tau * i / 16), h, z + q * b * math.sin(math.tau * i / 16)) for i in range(16)] for q, h in ((.62, Y - .4), (1.0, Y + 3.2), (.92, Y + 3.2), (.62, Y + 1.2))], sw)
    t.add(dish(-44, 2, 25, 17, "sign_white"))
    for i in range(5):
        g = m.lathe([(0, -.9), (8.4, -.9), (8.4, .9), (0, .9)], 10, "peach", axis="x", colours=["pink", "peach", "pink"], exact=True)
        t.add(m.move(m.rotate(g, "z", 52), -59 + 6.0 * i, Y + 6.6, 1 + .8 * math.sin(i)))
    t.add(m.blob((-27, Y + 6.4, 1), (7.6, 6.6, 8.6), "peach", subdiv=1, smooth=True))
    for i in range(5):
        t.add(m.blob((-52 + 7 * i, Y + 3.2, 13.4 - .4 * (i - 2) ** 2), (3.4, 1.6, 2.6), "leaf", subdiv=0, jitter=.08, seed=i, smooth=True))
    # watermelon in wedges
    t.add(dish(50, -3, 23, 17, "teal"))
    for i in range(2):
        rows = []
        for j in range(9):
            c, d = math.cos(math.pi * (1 + j / 8)), math.sin(math.pi * (1 + j / 8))
            rows.append([(r * c, 12 + r * d, z) for r, z in ((.8, 2), (9.6, 2), (10.8, 2), (12, 1.7), (12, -1.7), (10.8, -2), (9.6, -2), (.8, -2))])
        g = loft(rows, "red", lambda q, k: ("red", "lime", "leaf_dark", "leaf_dark", "leaf_dark", "lime", "red", "red")[k], ends=("red", "red"))
        for x, y in ((-5, 8.4), (0, 6.6), (5, 8.4)):
            g += m.lathe([(0, 1), (.75, 1), (.75, 2.7), (0, 2.8)], 4, "black", at=(x, y, 0), axis="z", exact=True)
        t.add(m.move(m.rotate(m.rotate(g, "x", -26), "y", 10 * (i - .5)), 50 + 2 * (i - .5), Y + 1.3, -7 + 9.5 * i))
    t.add(fan(-92, Y - .5, -26, 24))
    t.add(m.lathe([(0, 0), (6.4, 0), (7.4, 3), (7.4, 15), (6.0, 20), (6.6, 24), (5.4, 23), (0, 21)], 14, "orange", at=(88, Y - .4, -24), colours=["sky", "orange", "orange", "orange", "sky", "sky", "orange"], exact=True), m.path_tube([(94.4, Y + 17, -24), (101, Y + 16, -24), (101, Y + 7, -24), (95, Y + 5, -24)], .9, "sky", sides=6))
    for i, (x, z) in enumerate(((-66, 35), (2, 35), (66, 35), (24, -35))):
        y = Y - .3 if abs(z) < 26 else 75.7
        t.add(m.lathe([(0, 0), (7, 0), (11.8, 1.9), (7, 1.5), (0, 1.5)], 14, "sign_white" if i % 2 else "sky", at=(x, y, z), exact=True))
        t.add(cracker(x, y + 1.3, z, (12, -14, 20, -8, 10, -16, 80)[i], ("red", "lamp_green", "blue", "orange", "pink", "yellow", "red")[i], ("yellow", "sign_white", "yellow", "sign_white", "sign_white", "red", "sign_white")[i]))
        gx = x + (17 if x < 60 else -17)
        t.add(m.lathe([(0, 0), (2.7, 0), (3.4, 9.5), (2.8, 9.5), (2.5, 7), (0, 7)], 8, "sky", at=(gx, (75.7 if abs(z) + 0 > 26 else Y - .3), z - 1), colours=["sky", "sky", "sky", "sky", "orange"], exact=True))
    return metres(t)


# ---------------------------------------------------------------- blown up with air
def cushion(x0, x1, y0, y1, z0, z1, r, sw):
    """An air cushion: a box with fat, round edges."""
    rows = []
    for q, h in ((.62, 0), (.95, .10), (1, .30), (1, .70), (.93, .92), (.55, 1.0)):
        g = r * (1 - q) * 1.6
        ring = []
        for cx, cz, a0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
            for j in range(4):
                a = math.radians(a0 + 30 * j)
                ring.append((cx + (r - g) * math.cos(a), y0 + (y1 - y0) * h, cz + (r - g) * math.sin(a)))
        rows.append(ring)
    return loft(rows, sw)


def jumping_castle():
    t = m.Thing("party_jumping_castle_a", smooth_angle=50, ao_reach=.9, ao_strength=.34)
    X, Z = 1.62, 1.48
    for i in range(8):                                        # the floor: long air beds side by side
        x = -1.68 + .48 * i
        t.add(m.path_tube([(x, .27, -1.33), (x, .27, 1.66 - .06 * (i % 2))], .27, ("yellow", "orange")[i % 2], sides=10))
    t.add(cushion(-1.62, 1.62, 0, .36, -1.62, 1.50, .25, "orange"))
    for i, x in enumerate((-.72, -.24, .24, .72)):            # a soft step in front of the opening
        t.add(m.path_tube([(x, .17, 1.50), (x, .17, 1.95)], .245, ("red", "sky")[i % 2], sides=10))
    for z, x0, x1 in ((-Z, -X + .2, X - .2),):                # the back wall and the side walls: tubes on top of each other
        for j in range(5):
            t.add(m.tube((x0, .66 + .29 * j, z), (x1, .66 + .29 * j, z), .185, ("red", "yellow", "blue", "yellow", "red")[j], segments=10))
    for s in (1, -1):
        for j in range(4):
            t.add(m.tube((s * X, .66 + .29 * j, -Z + .2), (s * X, .66 + .29 * j, Z - .2), .185, ("blue", "yellow", "red", "yellow")[j], segments=10))
    for sx in (1, -1):
        for sz in (1, -1):                                    # four fat towers with a pointed roof
            rows, y = [(0, 0), (.27, 0)], .02
            for j in range(4):
                rows += [(.29, y), (.365, y + .13), (.365, y + .37)]
                y += .50
            colours = ["blue"] * 2 + sum(([("blue", "red")[j % 2]] * 3 for j in range(4)), [])
            t.add(m.lathe(rows + [(.29, y), (0, y)], 12, "blue", at=(sx * X, 0, sz * Z), colours=colours[:len(rows)], exact=True))
            t.add(m.lathe([(0, 0), (.36, 0), (.435, .07), (.30, .36), (.17, .66), (.05, .91), (0, .91)], 12, "yellow", at=(sx * X, y - .06, sz * Z), exact=True), round_((sx * X, y + .87, sz * Z), .085, "red"))
    arch = [(X * math.cos(math.radians(a)), 1.72 + .62 * math.sin(math.radians(a)), Z) for a in range(8, 173, 12)]
    t.add(m.path_tube(arch, .17, "yellow", sides=10, up=(0, 0, 1)))                                             # an air arch over the opening
    t.add(m.path_tube([(1.0, .18, -1.50), (1.0, .20, -1.98), (.96, .20, -2.18)], .13, "charcoal", sides=8))    # the blower that keeps it up
    t.add(m.box(.72, 1.16, .02, .44, -2.42, -2.10, "steel", bevel=.03), m.lathe([(0, 0), (.15, 0), (.15, .035), (.11, .035), (.10, .018), (0, .018)], 14, "charcoal", at=(.94, .23, -2.43), axis="z", colours=["charcoal", "charcoal", "charcoal", "charcoal", "black"], exact=True))
    for s in (1, -1):
        t.add(m.box(*sorted((.94 + s * .17, .94 + s * .21)), 0, .05, -2.40, -2.12, "black"))
    return t.settle()


# ---------------------------------------------------------------- stage and lights
def lamp(x, y, z, tilt, sw):
    """A small stage lamp under a pipe."""
    g = m.lathe([(0, -.13), (.055, -.12), (.075, -.04), (.075, .10), (.095, .13), (.095, .15), (.065, .12), (0, .12)], 12, "charcoal", axis="z", colours=["charcoal"] * 6 + [sw], exact=True)
    g = m.rotate(g, "x", tilt)
    g += m.path_tube([(-.088, 0, 0), (-.092, .10, 0), (0, .17, 0), (.092, .10, 0), (.088, 0, 0)], .012, "black", sides=4, up=(0, 0, 1)) + m.tube((-.098, 0, 0), (.098, 0, 0), .014, "black", segments=5, exact=True)
    return m.move(g, x, y - .17, z)


def stage():
    t = m.Thing("party_stage_a", smooth_angle=35, ao_reach=1.0, ao_strength=.34)
    H, W, D = .80, 2.55, 1.75
    for i in range(5):                                        # five sections of deck on steel legs
        x = -W + 1.02 * i
        t.add(m.box(x + .006, x + 1.014, H - .06, H, -D, D, "wood", bevel=.008))
    t.add(*[m.box(-W + .04, W - .04, H - .16, H - .05, z - .04, z + .04, "steel") for z in (-D + .10, 0, D - .10)])
    for x in (-W + .12, -.85, .85, W - .12):
        for z in (-D + .10, 0, D - .10):
            t.add(m.tube((x, 0, z), (x, H - .10, z), .032, "steel", segments=7), m.box(x - .08, x + .08, 0, .02, z - .08, z + .08, "steel"))
        t.add(m.tube((x, .10, -D + .10), (x, H - .16, 0), .018, "steel", segments=5, exact=True), m.tube((x, .10, D - .10), (x, H - .16, 0), .018, "steel", segments=5, exact=True))
    grid = [[(-W + .06 + (2 * W - .12) * i / 34, y, D - .05 + (.022 if i % 2 else -.018) * (1.2 - y)) for y in (H - .055, .42, .03)] for i in range(35)]
    t.add(sheet(grid, .014, "navy"))                          # a skirt of cloth along the front
    for i in range(4):                                        # steps at the side, with a rail
        y, x = H * (i + 1) / 5, W + 1.02 - .27 * i
        t.add(m.box(x - .29, x + .01, y - .045, y, .30, 1.30, "wood", bevel=.006))
    for z in (.34, 1.26):
        t.add(m.prism([(W + 1.03, 0), (W + 1.03, .10), (W + .02, H - .05), (W + .02, H - .28), (W + .82, 0)], z - .02, z + .02, "steel", axis="z"))
        t.add(m.path_tube([(W + .92, .10, z), (W + .92, .98, z), (W - .05, H + .86, z), (W - .05, H - .02, z)], .021, "steel", sides=6, up=(0, 0, 1)), m.tube((W + .92, .56, z), (W - .05, H + .44, z), .015, "steel", segments=6))
    top = 3.30                                                # a plain cloth behind, on a frame of pipe
    for s in (1, -1):
        for z in (-D + .12, -D + .42):
            t.add(m.tube((s * (W - .10), H - .03, z), (s * (W - .10), top, z), .026, "steel", segments=7))
        for j in range(6):
            y = H + .10 + .39 * j
            t.add(m.tube((s * (W - .10), y, -D + (.12 if j % 2 else .42)), (s * (W - .10), y + .39, -D + (.42 if j % 2 else .12)), .014, "steel", segments=4, exact=True))
    for z in (-D + .12, -D + .42):
        t.add(m.tube((-W - .02, top - .02, z), (W + .02, top - .02, z), .030, "steel", segments=7))
    folds = [[(-W + .17 + (2 * W - .34) * i / 32, y, -D + .12 + .035 * math.sin(i * math.pi / 2) * (1.0 if y < 3 else .3)) for y in (H + .005, 2.5, top - .03)] for i in range(33)]
    t.add(sheet(folds, .018, "teal"))
    for x, sw in ((-1.8, "lamp_amber"), (-.6, "lamp_white"), (.6, "lamp_white"), (1.8, "lamp_amber")):
        t.add(lamp(x, top - .02, -D + .42, 32, sw))
    for s in (1, -1):                                         # two floor speakers, turned to the players
        t.add(m.move(m.rotate(m.prism([(-.17, 0), (.20, 0), (.20, .10), (-.05, .36), (-.17, .36)], -.27, .27, "charcoal", axis="x", bevel=.012), "y", 180), s * 1.25, H - .003, D - .38))
    return t.settle()


def lights():
    t = cm("party_lights_string_a", 50, .3)
    P = 190
    for s in (1, -1):                                         # each pole stands in a paint tin of concrete
        t.add(m.lathe([(0, 0), (11, 0), (11.6, 1), (11, 2), (11, 20), (11.6, 21), (11.6, 23), (10.6, 23), (10.4, 21), (0, 21.5)], 18, "ash", at=(s * P, 0, 0), colours=["steel"] * 3 + [("teal" if s > 0 else "orange")] + ["steel"] * 4 + ["concrete"], exact=True))
        t.add(m.tube((s * P, 12, 0), (s * P, 258, 0), 2.7, "wood", segments=9, r1=2.2), m.blob((s * P, 258.5, 0), (2.9, 2.2, 2.9), "sign_white", subdiv=1, smooth=True))
    for k, (z, y0, sag, off) in enumerate(((1.6, 250, 50, 0), (-1.6, 236, 18, .5))):
        line = lambda x: y0 - sag * (1 - (x / P) ** 2)
        xs = [-P + 2 * P * i / 24 for i in range(25)]
        t.add(m.path_tube([(x, line(x), z * (1 if abs(x) > P - 1 else 2.2)) for x in xs], .55, "black", sides=5))
        for s in (1, -1):
            t.add(_hoop([(s * P + 3.0 * math.cos(a), y0 + .4 * math.sin(2 * a), 3.0 * math.sin(a)) for a in (math.tau * i / 10 for i in range(10))], .6, "black", 5))
        n = 11
        for i in range(n):
            x = -P + 2 * P * (i + .5 + off * .5) / (n + .3)
            y, zz = line(x), z * 2.2
            sw = ("lamp_amber", "lamp_red", "lamp_green", "lamp_white", "sky")[(i + 2 * k) % 5]
            t.add(m.lathe([(0, 1.0), (1.6, 1.0), (1.8, -3), (3.5, -7), (3.2, -10), (0, -12)], 8, sw, at=(x, y, zz), colours=["black", "black"] + [sw] * 3, exact=True))
    return metres(t)


def flower(c, way, r, sw, heart="yellow"):
    """An open flower that looks along `way`: five round petals and a heart."""
    way = m.norm(way)
    u = m.norm(m.cross((.1, 1, .2), way))
    v = m.cross(way, u)
    p = lambda q, a, h: m.add(c, m.add(m.mul(way, h * r), m.add(m.mul(u, q * r * math.cos(a)), m.mul(v, q * r * math.sin(a)))))
    rows = [[p(q * (.66 if i % 3 == 2 and q > .5 else 1), math.tau * (i // 3 + (.12, .55, .835)[i % 3]) / 5, h) for i in range(15)] for q, h in ((1.0, -.04), (.36, .20))]
    return loft(rows, sw) + round_(m.add(c, m.mul(way, r * .20)), r * .32, heart, 4)


def flower_arch():
    t = cm("party_arch_flowers_a", 50, .3)
    rnd = random.Random(11)
    R, top = 92, 142
    for s in (1, -1):
        t.add(m.box(s * R - 13, s * R + 13, 0, 3.4, -24, 24, "sign_white", bevel=1))
        for z in (-7, 7):                                     # the hoop itself is hidden by the leaves
            t.add(m.tube((s * R, 2, z), (s * R, 60, z), 1.5, "sign_white", segments=6))
    def spot(q):
        """A point of the arch and its outward direction, q from 0 (left foot) to 1."""
        long = 2 * top + math.pi * R
        d = q * long
        if d < top:
            return (R, d), (1, 0)
        if d > long - top:
            return (-R, long - d), (-1, 0)
        a = (d - top) / R
        return (R * math.cos(a), top + R * math.sin(a)), (math.cos(a), math.sin(a))
    rows, steps = [], 30                                      # a garland of leaves all along it
    for i in range(steps + 1):
        (x, y), (ox, oy) = spot(.035 + .93 * i / steps)
        thin = .5 if i in (0, steps) else 1
        row = []
        for k in range(8):
            a = math.tau * k / 8
            q = (1.34 if (i + k) % 2 else .80) * thin * rnd.uniform(.9, 1.1)
            row.append((x + ox * 6.2 * q * math.cos(a), y + oy * 6.2 * q * math.cos(a), 11.5 * q * math.sin(a)))
        rows.append(row)
    t.add(loft(rows, "leaf", lambda i, k: "leaf_dark" if (i * 3 + k * 5) % 7 < 3 else "leaf", smooth=False))
    for i in range(18):                                       # flowers, to the front and to the back
        q = .055 + .89 * i / 17
        (x, y), (ox, oy) = spot(q)
        for s in ((1, -1) if i in (4, 13) else (1,) if i % 3 else (-1,)) if q < .52 else (1, -1) if i % 2 else (1,):
            r = rnd.uniform(8.2, 10.6)
            t.add(flower((x - ox * 3.4, y - oy * 3.4, s * 11.6), (-ox * .5, -oy * .5, s), r, *(("red", "yellow"), ("sign_white", "lamp_amber"), ("pink", "yellow"), ("orange", "bark"))[(i + (s > 0)) % 4]))
    tones = ("sign_white", "peach", "orange", "yellow", "pink")
    for i in range(16):                                       # balloons in one big bunch over the shoulder
        q = .09 + .43 * i / 15
        (x, y), (ox, oy) = spot(q)
        big = (12 + 7.5 * math.sin(math.pi * min(1, .15 + i / 15)) ** 1.2) * rnd.uniform(.80, 1.06)
        side = (-1, 1, 0)[i % 3]
        off = big * (.45 if side else .85)
        t.add(m.blob((x + ox * off, y + oy * off, side * (5 + big * .52)), (big, big * 1.05, big), tones[(i * 3 + i // 5) % 5], subdiv=1, smooth=True))
    return metres(t)


# ---------------------------------------------------------------- street play
def wire_car():
    t = cm("sport_wirecar_a", 50, .12)
    r, sw = .32, "steel"
    # the side of a small bakkie, bent from one wire; the front is at +z
    side = [(17.5, 6.0), (17.8, 10.4), (9.0, 11.6), (5.0, 17.4), (-4.4, 17.6), (-5.6, 11.6), (-17.4, 11.6), (-17.6, 6.0)]
    wire = lambda pts, q=r, c=sw: m.path_tube(pts, q, c, sides=5)
    for s in (1, -1):
        x = s * 7.4
        t.add(_hoop([(x, y, z) for z, y in _dense(side)], r, sw, 6))
        t.add(wire([(x, 11.6, 9.0), (x, 11.6, -5.6)]), wire([(x, 6.0, 1.6), (x, 11.6, 1.6), (x, 17.4, 1.2)]), wire([(x, 6.0, -5.6), (x, 11.6, -5.6)]))
        for z in (10.8, -11.4):                               # wheel arches
            t.add(wire([(x, 6.0 + 4.6 * math.sin(math.pi * i / 8), z + 5.0 * math.cos(math.pi * i / 8)) for i in range(9)]))
    for z, y in [q for q in side if q[1] < 17] + [(3.4, 17.44), (-2.8, 17.57), (1.6, 6.0), (-5.6, 6.0), (13.5, 11.0), (-11.6, 11.6), (1.0, 17.5)]:
        t.add(wire([(-7.6, y, z), (7.6, y, z)]))
    for x in (-3.6, 0, 3.6):                                  # grille, bonnet and load floor
        t.add(wire([(x, 6.0, 17.5), (x, 10.4, 17.8), (x, 11.6, 9.0)]), wire([(x, 6.0, -5.6), (x, 6.0, -17.6), (x, 11.6, -17.4)]))
    for x in (-5.5, 5.5):                                     # lights: two bottle tops
        t.add(m.lathe([(0, 0), (1.5, 0), (1.7, .5), (1.4, 1.0), (0, 1.0)], 9, "yellow", at=(x, 8.4, 17.4), axis="z"))
    for z in (10.8, -11.4):
        t.add(m.tube((-10.8, 4.3, z), (10.8, 4.3, z), .42, "galv", segments=6))
        for x in (-5.0, 5.0):
            t.add(wire([(x, 4.3, z), (x, 6.2, z)], .38))
        for s in (1, -1):                                     # wheels: the ends of tins, with a ridge and a red rubber band
            rows = [(0, -.9), (3.4, -.9), (4.2, -1.1), (4.3, 1.1), (3.6, 1.2), (3.3, .5), (2.2, .5), (2.0, .9), (0, .9)]
            t.add(m.lathe([(a, b * s) for a, b in rows], 18, "galv", at=(s * 9.7, 4.3, z), axis="x", colours=["galv", "galv", "red", "galv", "galv", "steel", "steel", "steel"], exact=True))
    # the long rod to steer with, and its wheel
    top, foot = (0, 95, -31), (0, 6.0, 10.8)
    d = m.norm(m.sub(top, foot))
    t.add(m.path_tube([(0, 4.3, 10.8), (0, 7.0, 9.6), m.add(foot, m.mul(d, 20)), top], .48, sw, sides=6, up=(1, 0, 0)))
    t.add(wire([(-3.0, 17.5, 1.0), (0, 18.6, 4.8), (3.0, 17.5, 1.0)]))
    u, v = (1, 0, 0), m.cross(d, (1, 0, 0))
    rim = [m.add(top, m.add(m.mul(u, 9.6 * math.cos(a)), m.mul(v, 9.6 * math.sin(a)))) for a in (math.tau * i / 22 for i in range(22))]
    t.add(_hoop(rim, .75, "blue", 7))
    for i in (0, 7, 15):
        t.add(m.tube(top, rim[i], .36, sw, segments=6))
    t.add(m.blob(top, (1.2, 1.2, 1.2), "red", subdiv=1, smooth=True))
    return metres(t)


def _dense(pts, cut=1.3):
    """A closed outline with its corners bent instead of folded."""
    out = []
    for i, p in enumerate(pts):
        for q, first in ((pts[i - 1], True), (pts[(i + 1) % len(pts)], False)):
            long = math.dist(p, q)
            out.append(tuple(a + (b - a) * min(cut / long, .4) for a, b in zip(p, q)))
    return out


def tin(x, y, z, sw, turn=0, band="sign_white"):
    """An empty food tin with a plain paper label, open at the top."""
    rows = [(0, .4), (4.5, .4), (4.7, 0), (5.1, 0), (5.1, .8), (4.8, 1.2), (4.95, 1.4), (4.95, 9.8), (4.8, 10.0), (5.1, 10.4), (5.1, 11.2), (4.65, 11.2), (4.5, 10.4), (4.5, 1.2), (0, 1.2)]
    return m.move(m.lathe(rows, 20, "steel", colours=["steel"] * 6 + [sw] + ["steel"] * 5 + ["galv_dark", "galv_dark"], exact=True), x, y, z)


def three_tins():
    t = cm("sport_threetins_a", 50, .15)
    rnd = random.Random(4)
    for i, (y, sw) in enumerate(((0, "red"), (11.1, "yellow"), (22.2, "blue"))):
        t.add(tin(.5 * (i % 2), y, .4 * (i == 2), sw))
    n = 40                                                    # the ring drawn round them in chalk
    ring = [(48 + rnd.uniform(-.6, .6)) for _ in range(n)]
    rows = []
    for i in range(n):
        a = math.tau * i / n
        c, s = math.cos(a), math.sin(a)
        w = 1.5 + rnd.uniform(-.2, .25)
        rows.append([(c * q, h, s * q) for q, h in ((ring[i] - w, 0), (ring[i] + w, 0), (ring[i] + w * .8, .6), (ring[i] - w * .8, .6))])
    t.add(loft(rows, "sign_white", ring=True))
    ball = m.blob((0, 0, 0), (4.9, 4.6, 4.9), "orange", subdiv=2, jitter=.03, seed=5, smooth=True)     # a ball of rags, tied with strips
    for axis, turn, sw in (("x", 0, "sky"), ("z", 65, "sign_white"), ("y", 30, "sky")):
        band = m.lathe([(4.2, -1.0), (5.75, -.9), (5.9, 0), (5.75, .9), (4.2, 1.0)], 18, sw, axis=axis, exact=True)
        ball += m.rotate(m.rotate(band, "y", turn), "x", 12)
    ball += m.tube((0, 5, 0), (2.2, 8.0, 1), .55, "sky", segments=5, r1=1.1) + m.tube((0, 5, 0), (-1.8, 7.6, 1.4), .55, "sky", segments=5, r1=1.1)
    t.add(m.move(grounded(ball), 25, 0, 24))
    return metres(t)


DIGITS = {                                                    # chalk strokes in a square of 1 x 1, u to the right and v up
    1: [[(.30, .72), (.52, .92), (.52, .08)], [(.32, .08), (.72, .08)]],
    2: [[(.24, .72), (.34, .88), (.54, .92), (.72, .80), (.70, .60), (.50, .36), (.24, .10), (.78, .10)]],
    3: [[(.26, .84), (.48, .92), (.70, .82), (.68, .62), (.46, .53), (.70, .44), (.74, .24), (.54, .09), (.26, .15)]],
    4: [[(.60, .08), (.60, .92), (.22, .34), (.80, .34)]],
    5: [[(.72, .90), (.32, .90), (.28, .54), (.52, .60), (.74, .46), (.72, .20), (.50, .08), (.26, .14)]],
    6: [[(.66, .90), (.42, .74), (.28, .46), (.30, .20), (.50, .08), (.70, .20), (.70, .40), (.52, .52), (.34, .42)]],
    7: [[(.24, .90), (.76, .90), (.56, .52), (.44, .08)]],
    8: [[(.50, .52), (.30, .64), (.32, .84), (.50, .92), (.68, .84), (.70, .64), (.50, .52), (.27, .36), (.30, .15), (.50, .08), (.70, .15), (.73, .36), (.50, .52)]],
}


def chalk(points, wide, high=.8, sw="sign_white"):
    """A line of chalk on the ground through (x, z) points."""
    rows = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        d1 = m.norm((p[0] - a[0], 0, p[1] - a[1])) if p != a else None
        d2 = m.norm((b[0] - p[0], 0, b[1] - p[1])) if p != b else None
        d1, d2 = d1 or d2, d2 or d1
        n1 = (-d1[2], d1[0])
        x, z = -(d1[2] + d2[2]), d1[0] + d2[0]
        long = max(x * n1[0] + z * n1[1], .7)
        x, z = x / long * wide / 2, z / long * wide / 2
        rows.append([(p[0] + q * x, h, p[1] + q * z) for q, h in ((-1, 0), (1, 0), (.86, high), (-.86, high))])
    return loft(rows, sw, smooth=False)


def hopscotch():
    t = cm("sport_hopscotch_a", 40, .05)
    S, rnd = 50, random.Random(8)
    z0 = 175
    cells_, z = [], z0
    for names in ((1,), (2,), (3,), (4, 5), (6,), (7, 8)):
        for i, n in enumerate(names):
            x = 0 if len(names) == 1 else (-S / 2 if i == 0 else S / 2)
            cells_.append((n, x, z - S / 2))
        z -= S
    lines, w = set(), 3.6
    for n, x, c in cells_:
        for a, b in (((x - S / 2, c - S / 2), (x + S / 2, c - S / 2)), ((x - S / 2, c + S / 2), (x + S / 2, c + S / 2)), ((x - S / 2, c - S / 2), (x - S / 2, c + S / 2)), ((x + S / 2, c - S / 2), (x + S / 2, c + S / 2))):
            lines.add((a, b))
    keep = [(a, b) for a, b in lines if not any((a, b) != (c, d) and a[1] == b[1] == c[1] and min(c[0], d[0]) <= min(a[0], b[0]) and max(a[0], b[0]) <= max(c[0], d[0]) and abs(d[0] - c[0]) > abs(b[0] - a[0]) for c, d in lines)]
    for i, (a, b) in enumerate(sorted(keep)):                 # lines that go a little past each other, as a child draws them
        d = m.norm((b[0] - a[0], 0, b[1] - a[1]))
        o = (rnd.uniform(1.2, 3.2), rnd.uniform(1.2, 3.2))
        mid = ((a[0] + b[0]) / 2 + d[2] * rnd.uniform(-.7, .7), (a[1] + b[1]) / 2 + d[0] * rnd.uniform(-.7, .7))
        t.add(chalk([(a[0] - d[0] * o[0], a[1] - d[2] * o[0]), mid, (b[0] + d[0] * o[1], b[1] + d[2] * o[1])], w + rnd.uniform(-.4, .4), .8 + .02 * (i % 3)))
    t.add(chalk([(-S + 100 * i / 14, z - 47 * math.sin(math.pi * i / 14)) for i in range(15)], w))         # home: a half circle
    for n, x, c in cells_:
        k, turn = 27, rnd.uniform(-5, 5)
        g = []
        for path in DIGITS[n]:
            g += chalk([((u - .5) * k, -(v - .5) * k) for u, v in path], 3.3, .8, ("yellow", "sky", "pink")[n % 3])
        t.add(m.move(m.rotate(g, "y", turn), x, 0, c))
    t.add(m.move(grounded(m.blob((0, 0, 0), (4.4, 1.6, 3.6), "concrete", subdiv=1, jitter=.10, seed=3, smooth=True)), 13, 0, 87))      # the stone to throw, in number 2
    return metres(t)


def tyre_roll():
    t = cm("sport_tyre_roll_a", 50, .2)
    R = 29
    rows = [(18.2, -5.6), (18.0, -6.6), (20.5, -8.2), (24.5, -8.8), (27.6, -7.6), (28.7, -6.0), (28.9, -2.2), (28.0, -1.9), (28.0, -1.1), (R, -.9), (R, .9), (28.0, 1.1), (28.0, 1.9), (28.9, 2.2), (28.7, 6.0), (27.6, 7.6), (24.5, 8.8), (20.5, 8.2), (18.0, 6.6), (18.2, 5.6), (19.6, 5.0), (25.6, 4.6), (26.0, 0), (25.6, -4.6), (19.6, -5.0)]
    tyre = m.lathe(rows + [rows[0]], 28, "rubber", axis="x", colours=["rubber"] * 19 + ["black"] * 6)
    n = 24                                                    # blocks of tread on both shoulders
    for i in range(n):
        for s in (1, -1):
            g = m.box(*sorted((s * 5.2, s * 8.3)), 26.6, 28.75, -1.9, 1.9, "rubber", bevel=.3)
            tyre += m.rotate(m.rotate(g, "z", -s * 22, (s * 6, 28, 0)), "x", 360 * (i + (.5 if s > 0 else 0)) / n)
    t.add(m.move(tyre, 0, R, 0))
    a, b = (0, 58.2, -4), (0, 0, 0)
    stick = [(4.2, .8, -34), (3.0, 20, -31.4), (1.6, 40, -26.6), (-1.6, 61.5, -20.0)]                         # the stick to drive it with leans on it from behind
    t.add(m.path_tube(stick, 1.15, "wood", sides=7, up=(1, 0, 0)))
    for i, s in ((1, 1), (2, -1)):
        p = stick[i]
        t.add(m.tube(p, m.add(p, (s * 2.3, 1.4, -.8)), .75, "wood_dark", segments=6, r1=.5))
    return metres(t)


def bleachers():
    t = m.Thing("sport_bleachers_a", smooth_angle=35, ao_reach=.8, ao_strength=.34)
    W, rise, run = 1.98, .32, .66
    row = lambda i: (.42 + rise * i, 1.18 - run * i)          # height of the seat and where it is
    frames = (-1.80, -.60, .60, 1.80)
    for x in frames:
        q = .028
        t.add(m.tube((x, .035, 1.40), (x, .035, -1.42), q, "blue", segments=6))
        t.add(m.tube((x, .035, 1.30), (x, row(3)[0] - .09, -1.12), .024, "blue", segments=6))
        for i in range(4):
            y, z = row(i)
            t.add(m.tube((x, .03, z - .10), (x, y - .05, z - .10), .024, "blue", segments=6), m.tube((x, y - .065, z - .20), (x, y - .065, z + .17), .026, "blue", segments=6))
            if i:
                t.add(m.tube((x, y - .405, z + .18), (x, y - .405, z + .60), .024, "blue", segments=6), m.tube((x, y - .42, z + .25), (x, .03, z + .25), .020, "blue", segments=6))
        t.add(m.box(x - .07, x + .07, 0, .02, 1.27, 1.41, "steel"), m.box(x - .07, x + .07, 0, .02, -1.43, -1.29, "steel"))
    for i in range(4):
        y, z = row(i)
        for j in (0, 1):                                      # two planks to sit on, two for the feet of the row behind
            t.add(m.box(-W, W, y - .045, y, z - .155 + .165 * j, z - .155 + .165 * j + .150, "wood", bevel=.008))
            if i:
                t.add(m.box(-W, W, y - .39, y - .35, z + .245 + .165 * j, z + .245 + .165 * j + .150, "ash", bevel=.008))
    top = row(3)[0] + .72
    for x in frames:                                          # rails behind and at both ends
        t.add(m.tube((x, .03, -1.36), (x, top, -1.36), .026, "yellow", segments=7), m.tube((x, row(3)[0] - .065, -1.36), (x, row(3)[0] - .065, -.95), .024, "blue", segments=6))
    for y in (top - .02, top - .36):
        t.add(m.tube((-1.80, y, -1.36), (1.80, y, -1.36), .024, "yellow", segments=7))
    for s in (1, -1):
        x = s * 1.92
        path = [(x, row(1)[0] - .06, row(1)[1] + .02), (x, row(1)[0] + .60, row(1)[1] + .02), (x, top - .02, -1.10), (s * 1.80, top - .02, -1.36)]
        t.add(m.path_tube(path, .024, "yellow", sides=7), m.path_tube([(x, row(1)[0] + .27, row(1)[1] + .02), (x, top - .36, -1.10), (s * 1.80, top - .36, -1.36)], .020, "yellow", sides=7))
        for i in (2, 3):
            y, z = row(i)
            t.add(m.tube((x, y - .03, z + .02), (x, row(1)[0] + .60 + (top - .62 - row(1)[0]) * (row(1)[1] + .02 - z - .02) / (row(1)[1] + 1.12), z + .02), .020, "yellow", segments=7))
    return t.settle()


THINGS = {
    "party_tree_summer_a": summer_tree, "party_table_december_a": december_table, "party_jumping_castle_a": jumping_castle, "party_stage_a": stage,
    "party_lights_string_a": lights, "party_arch_flowers_a": flower_arch, "sport_wirecar_a": wire_car, "sport_threetins_a": three_tins,
    "sport_hopscotch_a": hopscotch, "sport_tyre_roll_a": tyre_roll, "sport_bleachers_a": bleachers,
}
