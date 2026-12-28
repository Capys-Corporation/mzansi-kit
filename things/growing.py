"""More trees, garden plants, flowers and things the sea leaves. Trees in metres, the rest in centimetres."""
import math
import random

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.animals import tube
from things.common import cm
from things.plants import _leaf_part, _on_ground, blade, bough, flake, foliage, grown, leaf, limb, metres, stone

GOLD = 2.39996


def _tree(name):
    return m.Thing(name, smooth_angle=130, ao_reach=1.2, ao_strength=.30)


def _petals(x, y, z, n, long, wide, sw, lift=.25, turn=0.0, lean=(0, 1, 0), thick=.18):
    """A ring of petals round a point, facing `lean`."""
    out = []
    w = m.norm(lean)
    u = m.norm(m.cross((0, 0, 1) if abs(w[2]) < .9 else (1, 0, 0), w))
    v = m.cross(w, u)
    at = lambda a, r, h: m.add((x, y, z), m.add(m.mul(u, r * math.cos(a)), m.add(m.mul(v, r * math.sin(a)), m.mul(w, h))))
    for i in range(n):
        a = math.tau * i / n + turn
        out += leaf(at(a, long * .12, 0), at(a, long * .6, long * lift * .7), at(a, long, long * lift), wide, sw, thick, up=w)
    return out


def fever_tree():
    """Yellow-green, powdery bark on trunk and branches; small airy clouds of dark, feathery leaves above it."""
    t = _tree("nature_fever_tree_a")
    t.smooth_angle = 60
    t.add(limb([(0, 0, 0), (0, .25, 0), (.09, 1.0, .02), (0, 1.75, 0)], [.31, .22, .18, .18], "lime", 10, tone=.08))
    balls = []
    rnd = random.Random(8)
    for i, (a, low, out, high) in enumerate(((.2, 1.6, .85, 3.0), (2.2, 1.7, .95, 3.3), (4.1, 1.55, .80, 2.8), (5.3, 1.7, .35, 3.7))):
        c, s = math.cos(a), math.sin(a)
        fork = (c * out, high, s * out)
        t.add(bough((0, low, 0), fork, .14, .10, "lime", bend=(.12 * c, -.12, .12 * s), sides=8, steps=3, tone=.08))
        for k, (d, r, y) in enumerate(((-.55, 2.2, 5.0 + .3 * (i % 2)), (.45, 1.75, 5.9 - .2 * (i % 2)), (.05, .75, 6.75 - .25 * i))):
            b = a + d
            end = (math.cos(b) * r, y, math.sin(b) * r * .84)
            sag = (.10 * c, -.16, .10 * s)
            t.add(bough(fork, end, .075, .028, "lime", bend=sag, tone=.08))
            q = rnd.uniform(.9, 1.05)
            balls.append(((end[0], y + .10, end[2]), (q, .34, q)))
            t.add(bough(m.add(m.add(m.mul(fork, .5), m.mul(end, .5)), sag), (end[0] * .75 + .45 * s, y - .55, end[2] * .75 - .45 * c), .05, .02, "lime", sides=5, tone=.08))
            balls.append(((end[0] * .75 + .45 * s, y - .50, end[2] * .75 - .45 * c), (.55, .24, .55)))
    t.add(foliage(balls, (("leaf", .22), ("leaf", .12), ("leaf", .04), ("leaf_dark", .10)), 760, .34, .085, (.55, .5, .2), .5, 8, core=("leaf", -.08), deep=.72))
    return grown(t)


def palm():
    """A tall, ringed trunk and arching fronds, each cut into leaflets that hang from its rib."""
    t = _tree("nature_palm_a")
    t.smooth_angle = 60
    t.add(limb([(0, 0, 0), (0, .3, 0), (.10, 1.6, 0), (.30, 3.4, 0), (.62, 5.4, 0)], [.27, .20, .15, .135, .13], "bark", 10, tone=.06))
    for i in range(15):
        q = (i + .9) / 15.6
        y = 5.4 * q
        x = .62 * q ** 1.7
        t.add(m.lathe([(0, y - .04), (.175 - .03 * q, y - .04), (.160 - .03 * q, y + .05), (0, y + .05)], 9, "wood_dark", at=(x, 0, 0), exact=True, smooth=True))
    t.add(m.lathe([(0, 5.15), (.16, 5.2), (.19, 5.4), (.10, 5.75), (0, 5.8)], 9, "ochre", at=(.62, 0, 0), exact=True))
    for i in range(16):
        a, low = i * GOLD, i % 3
        c, s = math.cos(a), math.sin(a)
        r = (1.95, 2.25, 2.05)[low]
        rise, end = ((1.05, .55), (.62, -.55), (.12, -1.45))[low]
        p, _ = curve([(.62 + c * r * q, 5.5 + h, s * r * q) for q, h in ((0, 0), (.30, rise * .75), (.64, rise), (1, end))], [1] * 4, 4)
        rib = [p[k] for k in (0, 2, 4, 6, 8, 10, 12)]
        t.add(limb(rib, [.045, .038, .032, .026, .02, .014, .006], "lime", 4))
        sw = (("leaf", .10), ("leaf", 0), ("leaf_dark", .04))[low]
        for k in range(17):
            q = .10 + .90 * k / 16
            j = min(5, int(q * 6))
            at, way = m.add(rib[j], m.mul(m.sub(rib[j + 1], rib[j]), q * 6 - j)), m.norm(m.sub(rib[j + 1], rib[j]))
            size = .74 * math.sin(math.pi * (.14 + .72 * q)) + .06
            for turn in (-1, 1):
                d = m.norm((-s * turn * .95 + way[0] * .62, way[1] * .62 - .30, c * turn * .95 + way[2] * .62))
                t.add(flake(at, m.add(at, m.mul(d, size)), .078, sw[0], at=.38, fold=-.4, tone=sw[1] + (.05 if k % 2 else -.04)))
        t.add(flake(rib[5], m.add(rib[6], m.mul(m.norm(m.sub(rib[6], rib[5])), .30)), .05, sw[0], tone=sw[1]))
    for i in range(8):
        a = math.tau * i / 8
        t.add(m.blob((.62 + .21 * math.cos(a), 5.18 - .12 * (i % 2), .21 * math.sin(a)), (.13, .15, .13), ("ochre", "lime")[i % 3 == 0], subdiv=1, smooth=True))
    return grown(t)


def quiver_tree():
    """Forks again and again into a dense dome of small aloe heads."""
    t = _tree("nature_quiver_tree_a")
    t.smooth_angle = 60
    stem = ((0, .46), (.12, .39), (.45, .30), (.85, .255), (1.35, .215), (1.75, .20))
    t.add(limb([(0, y, 0) for y, _ in stem], [q for _, q in stem], "sand", 14))
    for i in range(40):                                       # the bark peels in sharp golden scales
        y, a = .10 + 1.50 * i / 40, i * GOLD
        f = next(q0 + (q1 - q0) * (y - y0) / (y1 - y0) for (y0, q0), (y1, q1) in zip(stem, stem[1:]) if y0 <= y <= y1)
        c, s = math.cos(a), math.sin(a)
        t.add(flake((c * (f - .06), y + .20, s * (f - .06)), (c * (f + .030), y - .06, s * (f + .030)), .075, ("bread", "cream", "sand", "bread")[i % 4], up=(c, 0, s), at=.6, fold=-.45, tone=.05))

    def grow(p, d, r, long, n):
        mid = m.add(p, m.mul(d, long * .5))
        end = m.add(p, m.mul(d, long))
        end = m.add(end, (0, .05 * long, 0))
        t.add(limb([m.sub(p, m.mul(d, r * .5)), mid, end], [r, r * .88, r * .80], "cream" if n < 3 else "sand", 7 if n > 1 else 6))
        if n:
            u = m.norm(m.cross(d, (.31, .17, .92) if n % 2 else (.93, .1, -.33)))
            for k in (-1, 1):
                grow(end, m.norm(m.add(d, m.mul(u, (.52 if n == 3 else .46) * k))), r * .70, long * .74, n - 1)
        else:
            u = m.norm(m.cross(d, (.3, .2, .9)))
            v = m.cross(d, u)
            for i in range(13):
                b, h = i * GOLD, (.10, .24, .33)[min(2, i // 5)]
                w = (.25, .20, .08)[min(2, i // 5)]
                side = m.add(m.mul(u, math.cos(b)), m.mul(v, math.sin(b)))
                t.add(flake(m.sub(end, m.mul(d, .02)), m.add(end, m.add(m.mul(side, w), m.mul(d, h))), .040, ("teal", "tank_rib", "leaf")[i % 3], up=d, fold=-.5, at=.35, tone=.06))
            if int(abs(end[0] * 100)) % 3 == 0:
                t.add(m.tube(end, m.add(end, (0, .30, 0)), .014, "bark", segments=4, exact=True), m.lathe([(0, .26), (.040, .29), (.018, .47), (0, .48)], 6, "yellow", at=end, exact=True))
    for k in range(4):
        a = math.tau * k / 4 + .5
        grow((0, 1.55 + .08 * (k % 2), 0), m.norm((math.cos(a) * .50, 1, math.sin(a) * .50)), .135, .62, 3)
    return grown(t, (2.62, 4.11, 2.40))


def _citrus(name, seed, sws, balls, leaves, long, wide):
    t = _tree(name)
    t.smooth_angle = 60
    t.add(limb([(0, 0, 0), (0, .12, 0), (.05, .55, 0), (0, 1.0, .02)], [.17, .125, .105, .11], "bark", 9))
    for i in range(5):
        a = math.tau * i / 5 + .4
        t.add(bough((0, .85, 0), (math.cos(a) * .85, 1.75 + .2 * (i % 2), math.sin(a) * .85), .075, .03, bend=(0, -.08, 0)))
    t.add(foliage(balls, sws, leaves, long, wide, (.75, .35, .10), .45, seed, core=sws[-1], deep=.86))
    return t


def lemon_tree():
    """Looser and more upright than an orange tree, with big pale lemons that hang in twos and threes."""
    balls = [((0, 2.45, 0), (.92, .80, .90))] + [((math.cos(a) * r, y, math.sin(a) * r), (.66, .56, .66)) for a, r, y in ((.3, .86, 1.75), (1.6, .80, 1.95), (2.8, .88, 1.65), (4.1, .84, 1.9), (5.3, .84, 1.7))]
    t = _citrus("nature_lemon_tree_a", 12, (("leaf", .16), ("lime", -.04), "leaf", "leaf_dark"), balls, 400, .27, .093)
    rnd = random.Random(4)
    for i in range(14):
        a, u = i * GOLD, .72 - 1.35 * i / 14
        d = (math.sqrt(1 - u * u) * math.cos(a), u, math.sqrt(1 - u * u) * math.sin(a))
        p = _skin(balls, (0, 2.05, 0), d)
        t.add(m.bar(m.add((0, 2.05, 0), m.mul(m.sub(p, (0, 2.05, 0)), .5)), (p[0] - .05 * d[0], p[1] + .02, p[2] - .05 * d[2]), .010, "bark"))
        for k in range(2 + i % 2):
            q = (p[0] + .12 * (k - .5) * -math.sin(a) - .05 * d[0], p[1] - .04 - .10 * (k % 2), p[2] + .12 * (k - .5) * math.cos(a) - .05 * d[2])
            g = m.lathe([(0, -.150), (.022, -.135), (.040, -.112), (.084, -.055), (.092, 0), (.076, .058), (.030, .098), (0, .106)], 8, "reflect", exact=True, tone=.13)
            m.rotate(g, "z", rnd.uniform(-22, 22))
            t.add(m.move(m.rotate(g, "x", rnd.uniform(-22, 22)), *q))
    return grown(t)


def _skin(balls, start, d):
    """Where a line from `start` in the direction d leaves the last ball."""
    far = 0
    for c, r in balls:
        o, w = tuple((s - x) / v for s, x, v in zip(start, c, r)), tuple(x / v for x, v in zip(d, r))
        b, g, e = m.dot(o, w), m.dot(o, o) - 1, m.dot(w, w)
        if b * b - e * g > 0:
            far = max(far, (-b + math.sqrt(b * b - e * g)) / e)
    return m.add(start, m.mul(d, far))


def orange_tree():
    """A dense, round, dark green ball on a short trunk, hung all over with oranges."""
    balls = [((0, 2.02, 0), (1.18, 1.10, 1.18))] + [((math.cos(i * GOLD) * r, y, math.sin(i * GOLD) * r), (.60, .55, .60)) for i, (r, y) in enumerate(((.68, 2.55), (.70, 2.50), (.72, 2.45), (.82, 1.90), (.80, 1.95), (.82, 1.85), (.80, 1.9), (.70, 1.5), (.70, 1.5)))]
    t = _citrus("nature_orange_tree_a", 21, ("leaf", ("leaf_dark", .10), "leaf_dark", "leaf_dark"), balls, 640, .23, .085)
    for i in range(30):
        u = .90 - 1.62 * (i + .5) / 30
        a, q = i * GOLD + .4, math.sqrt(1 - u * u)
        d = (q * math.cos(a), u, q * math.sin(a))
        p = m.add(_skin(balls, (0, 2.0, 0), d), m.mul(d, -.035))
        t.add(m.bar(m.add((0, 2.0, 0), m.mul(m.sub(p, (0, 2.0, 0)), .55)), p, .010, "bark"), m.blob(p, (.112, .108, .112), "orange", subdiv=1, smooth=True))
    return grown(t)


def pine():
    """A pine of the plantations and the Cape slopes: a long bare trunk with a rough, flat-topped crown high up."""
    t = _tree("nature_pine_a")
    t.smooth_angle = 60
    t.add(limb([(0, 0, 0), (0, .3, 0), (.05, 1.6, 0), (-.05, 3.4, .04), (.05, 5.4, 0), (0, 7.2, 0), (.04, 8.6, 0)], [.33, .25, .22, .20, .165, .11, .05], "brick_dark", 9,
               colour=lambda i, k: "bark" if (i * 4 + k * 3) % 7 < 3 else "wood_dark", smooth=False, tone=.05))
    for y, a, long in ((3.3, .5, .55), (4.0, 2.6, .75), (4.5, 4.6, .60), (3.8, 5.8, .35)):     # dead stubs of old branches
        t.add(m.tube((0, y, 0), (long * math.cos(a), y + .10, long * math.sin(a)), .045, "wood_dark", segments=5, r1=.02))
    balls = []
    for i, (a, r, y, k) in enumerate(((.5, 1.15, 5.7, .58), (3.4, 1.00, 5.95, .52), (2.2, 1.12, 6.7, .74), (5.0, 1.10, 6.55, .78), (.9, 1.08, 7.25, .80), (3.5, 1.10, 7.45, .82),
                                      (5.9, .95, 7.75, .80), (1.9, .90, 8.1, .80), (4.5, .80, 8.45, .82), (.4, .35, 8.75, .84))):
        end = (r * math.cos(a), y, r * math.sin(a))
        t.add(bough((0, y - .35, 0), end, .075, .03, "wood_dark", bend=(0, -.10, 0)))
        balls.append(((end[0], y + .08, end[2]), (k * .94, .46 * k, k * .94)))
    t.add(foliage(balls, (("leaf_dark", .18), ("leaf_dark", .08), "leaf_dark", "leaf_dark"), 620, .46, .062, (.55, .45, .75), .5, 14, core="leaf_dark"))
    return grown(t)


def poplar():
    """A slim flame: every branch, and every leaf, points up."""
    t = _tree("nature_poplar_a")
    t.smooth_angle = 60
    t.add(limb([(0, 0, 0), (0, .25, 0), (0, 2, 0), (0, 5, 0)], [.28, .21, .17, .10], "ash", 9))
    balls = [((0, 5.4, 0), (.74, 3.6, .74))]
    for i in range(7):
        a = i * GOLD
        y = 2.7 + .62 * i
        r = .42 - .025 * i
        end = (r * math.cos(a), y, r * math.sin(a))
        t.add(bough((0, .95 + .15 * i, 0), end, .07, .03, "ash", bend=(.10 * math.cos(a), 0, .10 * math.sin(a)), sides=5))
        balls.append(((end[0], y + .5, end[2]), (.56 - .02 * i, 1.45, .56 - .02 * i)))
    t.add(foliage(balls, (("leaf", .16), ("leaf", .06), "leaf", ("leaf_dark", .06)), 600, .60, .14, (.40, .05, 1.0), .25, 5, core=("leaf", -.10), low=-.9))
    return grown(t)


def coral_tree():
    """Bare grey branches with red flowers, as at the end of winter."""
    t = _tree("nature_coral_tree_a")
    rnd = random.Random(17)
    t.add(limb([(0, 0, 0), (.1, 1, 0), (0, 1.9, 0)], [.30, .22, .20], "ash", 9))
    def grow(p, a, out, r, long, n):
        end = (p[0] + long * math.cos(a) * out, p[1] + long * .78, p[2] + long * math.sin(a) * out)
        t.add(limb([p, tuple((u + w) / 2 + rnd.uniform(-.07, .07) for u, w in zip(p, end)), end], [r, r * .8, r * .62], "ash", 7))
        if n:
            for d in (-.75, .65):
                grow(end, a + d + rnd.uniform(-.2, .2), min(.95, out * 1.12), r * .62, long * .74, n - 1)
        else:
            for i in range(9):
                b = i * GOLD
                h = .05 * i
                t.add(leaf((end[0], end[1] + h * .8, end[2]), (end[0] + .13 * math.cos(b), end[1] + h * .8 + .05, end[2] + .13 * math.sin(b)), (end[0] + .24 * math.cos(b), end[1] + h * .8 + .14, end[2] + .24 * math.sin(b)), .055, "red" if i % 3 else "sign_red", .5))
    for k in range(4):
        grow((0, 1.8, 0), math.tau * k / 4 + .3, .74, .13, 1.15, 2)
    return grown(t)


def banana():
    t = cm("nature_banana_plant_a", 50, .6)
    for x, z, s, seed in ((0, 0, 1, 1), (58, 24, .62, 5)):
        t.add(limb([(x, 0, z), (x + 3 * s, 90 * s, z), (x, 172 * s, z)], [14 * s, 11 * s, 7 * s], "lime", 10, helper=(0, 0, 1)))
        for i in range(8):
            a = i * GOLD + seed
            c, q = math.cos(a), math.sin(a)
            hi, r = (300 - 13 * i) * s, (96 + 8 * i) * s
            p = [(x, 160 * s, z), (x + c * r * .28, hi * .86, z + q * r * .28), (x + c * r * .70, hi, z + q * r * .70), (x + c * r * 1.1, hi - (46 + 5 * i) * s, z + q * r * 1.1), (x + c * r * 1.24, hi - (92 + 7 * i) * s, z + q * r * 1.24)]
            t.add(tube(p, [(3 * s, 2.4 * s), (15 * s, 2 * s), (25 * s, 1.8 * s), (19 * s, 1.6 * s), (4 * s, .8 * s)], ("leaf", "lime")[i % 2], 6, 2))
    t.add(tube([(0, 168, 0), (16, 196, 26), (24, 178, 48), (25, 116, 54), (25, 84, 55)], [4, 4, 3.6, 3, 2.4], "lime", 9, 3), tube([(25, 88, 55), (25, 76, 55), (25, 60, 55)], [4, 7, 1], "maroon", 10, 3))
    for k in range(4):
        for i in range(9):
            a = math.tau * i / 9 + k * .3
            c, q = math.cos(a), math.sin(a)
            y = 160 - 15 * k
            t.add(tube([(25 + 3 * c, y, 53 + 3 * q), (25 + 10 * c, y + 1, 53 + 10 * q), (25 + 12.6 * c, y + 12, 53 + 12.6 * q)], [1.7, 2.6, 1.1], "yellow" if k < 3 else "lime", 6, 1))
    return metres(t)


def pawpaw():
    """One bare stem with leaf scars, a cluster of fruit under the crown, and big leaves cut deep into seven lobes."""
    t = cm("nature_pawpaw_a", 50, .6)
    t.add(limb([(0, 0, 0), (0, 12, 0), (3, 120, 0), (0, 225, 0), (0, 268, 0), (0, 286, 0)], [13, 11.5, 9, 6.6, 5.6, 2.4], "ash", 10, helper=(0, 0, 1), tone=.05))
    for i in range(26):                                       # where old leaves sat
        a, y = i * GOLD, 30 + 6.6 * i
        rr, mx = 11.4 - .022 * y, 3 * math.sin(math.pi * min(1, y / 225))
        c, s = math.cos(a), math.sin(a)
        t.add(flake((mx + c * (rr - 1.4), y - 3, s * (rr - 1.4)), (mx + c * (rr - 1.4), y + 3, s * (rr - 1.4)), 3.2, "bark", up=(c, 0, s), at=.5, fold=.55))
    for i in range(18):
        a = i * GOLD
        c, s = math.cos(a), math.sin(a)
        q = i / 17                                            # from the youngest, upright, to the oldest, hanging
        r, h = 24 + 58 * q ** .6, 326 - 74 * q ** 1.5
        y0 = 283 - 34 * q
        hub = (c * r, h, s * r)
        t.add(limb([(c * 2, y0, s * 2), (c * r * .5, (y0 + h) / 2 + 9, s * r * .5), hub], [1.7, 1.4, 1.1], "lime", 4))
        n = m.norm((c * (.35 + .35 * q), 1 - .3 * q, s * (.35 + .35 * q)))
        u = m.norm(m.sub((c, 0, s), m.mul(n, c * n[0] + s * n[2])))
        v = m.cross(n, u)
        big = 25 + 17 * q ** .5
        sw = ("leaf", "leaf_dark", "leaf")[i % 3] if q > .2 else "lime"
        for k in range(7):
            b = (k - 3) * .74
            way = lambda e: m.add(m.mul(u, math.cos(e)), m.mul(v, math.sin(e)))
            w = big * (1 - .10 * abs(k - 3))
            tip = m.add(m.add(hub, m.mul(way(b), w)), m.mul(n, -.24 * w))
            t.add(flake(m.add(hub, m.mul(way(b), -1.5)), tip, w * .20, sw, up=n, at=.55, fold=-.30))
            for e in (-.42, .42):                             # the side points of a lobe
                root = m.add(hub, m.add(m.mul(way(b), w * .30), m.mul(n, -.04 * w)))
                t.add(flake(root, m.add(m.add(hub, m.mul(way(b + e * .62), w * .80)), m.mul(n, -.16 * w)), w * .105, sw, up=n, at=.5, fold=-.3, tone=-.03))
    for i in range(12):
        a, y = i * GOLD, 246 - 4.8 * i
        t.add(m.lathe([(0, -17), (5, -13), (7.4, -5), (6, 5), (2.4, 11), (0, 12)], 10, ("leaf", "yellow", "orange")[min(2, i // 4)], at=(12.4 * math.cos(a), y, 12.4 * math.sin(a))))
    return metres(t, (2.23, 3.08, 2.28))


def sunflowers():
    t = cm("nature_sunflowers_a", 50, .4)
    for x, z, h, a in ((0, 0, 178, .1), (-34, 14, 142, -.2), (32, 18, 120, .25)):
        c, s = math.sin(a), math.cos(a)
        t.add(tube([(x, 0, z), (x + 2, h * .5, z), (x, h - 6, z), (x + c * 5, h, z + s * 5)], [2, 1.8, 1.5, 1.6], "leaf", 8, 3))
        for i in range(5):
            b, y = i * GOLD, h * (.18 + .15 * i)
            t.add(tube([(x, y, z), (x + 14 * math.cos(b), y + 9, z + 14 * math.sin(b)), (x + 30 * math.cos(b), y + 1, z + 30 * math.sin(b))], [(1.4, .8), (9.4, 1), (1, .4)], ("leaf", "leaf_dark")[i % 2], 8, 3))
        n = (c, .18, s)
        o = m.add((x, h, z), m.mul(n, 6.4))
        head = m.lathe([(0, -3), (12, -2), (12.6, 1), (8, 3), (0, 3.4)], 16, "bark", colours=["leaf_dark", "leaf_dark", "bark", "wood_dark"])
        m.rotate(head, "x", 80)
        m.rotate(head, "y", math.degrees(a))
        t.add(m.move(head, *o), _petals(*o, 16, 25, 4.6, "yellow", .06, lean=n), _petals(*m.add(o, m.mul(n, -1.2)), 16, 24, 4.4, "lamp_amber", -.02, math.tau / 32, lean=n))
    return metres(t)


def agapanthus():
    t = cm("nature_agapanthus_a", 50, .4)
    for i in range(30):
        a, r = i * GOLD, 18 + 20 * math.sqrt(i / 30)
        c, s = math.cos(a), math.sin(a)
        t.add(tube([(c * 5, 0, s * 5), (c * r * .6, 26 - .3 * i, s * r * .6), (c * r * 1.1, 14, s * r * 1.1), (c * r * 1.3, 3, s * r * 1.3)], [(1.6, .7), (2.4, .6), (2, .5), (.6, .3)], ("leaf", "leaf_dark")[i % 2], 6, 3))
    for k, (x, z, h) in enumerate(((0, 0, 92), (-15, 7, 78), (14, 9, 83), (4, -14, 74))):
        sw = ("blue", "purple", "blue", "sign_white")[k]
        t.add(m.tube((x * .4, 0, z * .4), (x, h, z), .9, "leaf", segments=8))
        for i in range(14):
            u = 1 - 1.7 * (i + .5) / 14
            q = math.sqrt(1 - u * u)
            d = (q * math.cos(i * GOLD), u, q * math.sin(i * GOLD))
            e = m.add((x, h, z), m.mul(d, 9.4))
            t.add(m.tube((x, h, z), e, .3, "leaf", segments=4), _petals(*e, 5, 4.6, 1.7, sw, .8, i, lean=d, thick=.4))
    return metres(t)


def arum():
    t = cm("nature_arum_lily_a", 50, .4)
    for i in range(9):
        a = i * GOLD
        c, s = math.cos(a), math.sin(a)
        r, h = 17 + 1.6 * i, 46 - 2 * i
        t.add(tube([(c * 3, 0, s * 3), (c * r * .5, h * .7, s * r * .5), (c * r * .8, h, s * r * .8)], [1.1, .9, .8], "leaf", 7, 3), tube([(c * r * .72, h - 3, s * r * .72), (c * r * 1.05, h + 3, s * r * 1.05), (c * r * 1.7, h - 7, s * r * 1.7)], [(4.4, .8), (8.4, .8), (.8, .3)], ("leaf", "leaf_dark")[i % 2], 8, 4))
    for x, z, h, a in ((0, 4, 74, 0), (-13, 0, 62, -50), (12, -4, 66, 60)):
        g = m.lathe([(0, 0), (1.5, 1), (2.8, 6), (4.4, 11), (7.6, 15), (7.2, 15.4), (3.9, 11.6), (2.2, 6), (0, 3)], 18, "sign_white", colours=["lime", "lime", "cream", "sign_white", "sign_white", "sign_white", "cream", "cream"])
        for f in g:                                           # the spathe: one lip long and turned back
            f.pts = [(px * (1 - .05 * max(0, pz)), py + (.62 * pz if py > 8 else .08 * pz) * (-.9), pz * (1.32 if pz > 0 and py > 8 else 1)) for px, py, pz in f.pts]
        g += tube([(0, 4, -.4), (0, 10, 0), (0, 14.6, .6)], [1, 1.2, .6], "yellow", 8, 3)
        t.add(tube([(x * .3, 0, z * .3), (x * .8, h * .6, z * .8), (x, h + 1, z)], [1.2, 1.1, 1.3], "leaf", 8, 3), m.move(m.rotate(g, "y", a), x, h, z))
    return metres(t)


def daisies():
    """A patch of Namaqualand daisies."""
    t = cm("nature_daisies_a", 50, .4)
    rnd = random.Random(31)
    for i in range(26):
        a, r = i * GOLD, 8.4 * math.sqrt(i + .3)
        x, z, h = r * math.cos(a), r * math.sin(a) * .8, rnd.uniform(11, 21)
        d = (rnd.uniform(-.3, .3), 1, rnd.uniform(0, .6))
        t.add(m.tube((x, 0, z), (x, h, z), .4, "leaf", segments=5), _petals(x, h, z, 10, 5.4, 1.15, ("orange", "yellow", "sign_white", "orange")[i % 4], .12, a, lean=d), m.move(m.lathe([(0, -.3), (1.7, -.3), (1.5, .9), (0, 1.3)], 9, "bark" if i % 4 != 2 else "lamp_amber", exact=True, smooth=True), x, h, z))
        for k in range(3):
            b = a + k * 2.1
            t.add(leaf((x, .2, z), (x + 3 * math.cos(b), 4, z + 3 * math.sin(b)), (x + 7 * math.cos(b), 3, z + 7 * math.sin(b)), 1.1, ("leaf", "lime")[k % 2], .3))
    return metres(t)


def _rose(r, sw, deep, seed):
    """A cupped rose: three rings of petals, one inside the other, on a green cup. Its base is at the origin."""
    n = 10
    rows = [(0, -.10, deep), (.42, -.06, sw), (.86, .30, sw), (1.0, .72, sw), (.93, .86, sw), (.70, .46, deep), (.70, .92, sw), (.60, 1.0, sw), (.42, .60, deep), (.40, 1.04, sw), (.27, 1.08, deep), (0, .86, deep)]
    part, rings = m.new_part(), []
    for k, (q, y, _) in enumerate(rows):
        layer = 0 if k < 5 else (1 if k < 8 else 2)
        ring = []
        for i in range(n):
            a = math.tau * i / n + layer * .5 + seed
            wave = 1 + (.10 if k in (3, 4, 6, 7, 9) else .03) * math.cos(5 * a - layer * 2.5 - 5 * seed)
            ring.append((r * q * wave * math.cos(a), r * (y + (.07 * math.cos(5 * a - layer * 2.5 - 5 * seed) if k in (3, 4, 6, 7, 9) else 0)), r * q * wave * math.sin(a)))
        rings.append(ring)
    fs = []
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            q = [a[i], b[i], b[j], a[j]] if 0 < k < len(rows) - 2 else ([a[0], b[i], b[j]] if k == 0 else [a[i], b[i], a[j]])
            if len(q) == 4:
                fs += [m.Face(q[:3], rows[k + 1][2], 0.0, "main", True, part), m.Face([q[0], q[2], q[3]], rows[k + 1][2], 0.0, "main", True, part)]
            else:
                fs.append(m.Face(q, rows[k + 1][2], 0.0, "main", True, part))
    out = m.outward(fs)
    for i in range(5):
        a = math.tau * i / 5 + seed
        out += flake((0, -.05 * r, 0), (r * .95 * math.cos(a), r * .10, r * .95 * math.sin(a)), r * .20, "leaf", fold=-.3)
    return out


def roses():
    """A garden rose: thorny green canes from the ground, leaves in fives, and full red roses at the ends."""
    t = cm("nature_rose_bush_a", 60, .4)
    rnd = random.Random(60)
    n = 15
    for i in range(n):
        a = i * GOLD
        q = (i + .5) / n
        c, s = math.cos(a), math.sin(a)
        r, h = 35 * math.sqrt(q), 66 - 32 * q * q + rnd.uniform(-3, 3)
        path, _ = curve([(c * (1 + 5 * q), 0, s * (1 + 5 * q)), (c * r * .62, h * .45, s * r * .62), (c * r, h, s * r)], [1] * 3, 3)
        t.add(limb(path, [.95 - .05 * k for k in range(len(path))], "leaf_dark" if i % 3 else "wood", 5))
        for k in range(1, len(path)):
            for d in (0, 2.1, 4.2) if k > 1 else (0, 3.1):    # a leaf: a stalk with five leaflets
                b = a + k * 1.1 + d
                p = path[k] if d < 3 else m.mul(m.add(path[k], path[k - 1]), .5)
                u = m.norm((math.cos(b), rnd.uniform(-.15, .55), math.sin(b)))
                face = (math.cos(b) * .8 + c * .5, .55, math.sin(b) * .8 + s * .5)
                w = (-math.sin(b), 0, math.cos(b))
                long = rnd.uniform(9.5, 12.5)
                sw = ("leaf", "leaf_dark", "leaf_dark", "leaf")[(k + i) % 4]
                t.add(flake(p, m.add(p, m.mul(u, long)), 3.1, sw, at=.66, fold=-.35, up=face))
                for q2, e in ((.40, 1), (.40, -1)):
                    o = m.add(p, m.mul(u, long * q2))
                    t.add(flake(o, m.add(o, m.add(m.mul(w, 5.4 * e), m.mul(u, 3.4))), 2.3, sw, at=.55, fold=-.3, up=face, tone=.04))
        if i < 11:
            g = _rose(rnd.uniform(5.6, 6.8), ("red", "sign_red")[i % 2], "maroon", i * .7)
            m.rotate(g, "x", 34 * q * 1.0 + 8)
            m.rotate(g, "y", 90 - math.degrees(a))
            t.add(m.move(g, *path[-1]))
        else:                                                 # a bud
            t.add(m.move(m.lathe([(0, -1), (1.7, .4), (1.9, 2.2), (.9, 5), (0, 5.6)], 6, "red", colours=["leaf", "leaf", "red", "red"], exact=True), *path[-1]))
    return metres(t)


def bougainvillea():
    """A sprawling climber: long canes that arch over and come down again, covered in small magenta bracts."""
    t = cm("nature_bougainvillea_a", 60, .5)
    balls, canes = [], []
    for i in range(11):
        a = i * GOLD
        c, s = math.cos(a), math.sin(a) * .66
        r, h = 58 + 5.6 * i, 205 - 7.5 * i
        path, _ = curve([(5 * c, 0, 5 * s), (20 * c, h * .5, 20 * s), (r * .55 * c, h * .93, r * .55 * s), (r * .95 * c, h * .72, r * .95 * s), (r * 1.12 * c, h * .72 - 38 - 3 * i, r * 1.12 * s)], [1] * 5, 3)
        canes.append(path)
        t.add(limb(path, [2.6 - .15 * k for k in range(13)], "bark", 4, helper=m.norm((-s, 0, c))))
        for k, size in ((2, 15), (4, 23), (6, 25), (8, 24), (10, 19), (12, 12)):
            if k == 2 and i % 2:
                continue
            x, y, z = path[k]
            balls.append(((x, y + 2, z), (size * 1.05, size * .82, size)))
    t.add(foliage(balls, ("leaf", "leaf", "leaf_dark"), 190, 15, 4.8, (.9, .3, 0), .5, 7, core="leaf_dark", deep=.62))
    t.add(foliage(balls, (("pink", .10), ("pink", 0), ("pink", -.10), ("pink", -.18)), 960, 13, 6.4, (.9, .2, .05), .75, 13, core=("pink", -.26), deep=.78))
    return metres(t)


def coin(p, n, r, sw, thick=.34, sides=6, tone=0.0):
    """A small round, fat leaf, lying across n: two shallow cones, closed."""
    part = _leaf_part()
    n = m.norm(n)
    u = m.norm(m.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)))
    v = m.cross(n, u)
    ring = [m.add(p, m.add(m.mul(u, r * math.cos(math.tau * i / sides)), m.mul(v, r * math.sin(math.tau * i / sides)))) for i in range(sides)]
    a, b = m.add(p, m.mul(n, r * thick)), m.add(p, m.mul(n, -r * thick))
    return m.outward([m.Face(q, sw, tone, "main", True, part) for i in range(sides) for q in ((ring[i], ring[(i + 1) % sides], a), (ring[(i + 1) % sides], ring[i], b))])


def spekboom():
    """A dense succulent bush: red stems, set all over with small, fat, round leaves in pairs."""
    t = cm("nature_spekboom_a", 80, .4)
    rnd = random.Random(5)
    for k in range(7):                                        # the main stems
        a = k * GOLD
        c, s = math.cos(a), math.sin(a)
        r = 5 + 2.4 * k
        t.add(limb([(c * 2.5, 0, s * 2.5), (c * r * .6, 24, s * r * .6), (c * r, 50 - 1.2 * k, s * r)], [2.4, 1.9, 1.2], "maroon", 6))
    t.add(limb([(0, 0, 0), (0, 16, 0), (0, 40, 0)], [3.4, 2.8, 1.4], "maroon", 6))
    heart = m.blob((0, 43, 0), (17, 25, 17), "leaf_dark", subdiv=1, jitter=.10, seed=4)
    for f in heart:
        f.mat = "core"
    t.add(heart)
    n = 50
    for i in range(n):                                        # twigs to all sides, down to near the ground
        u = 1 - 1.50 * (i + .3) / n
        a, q = i * GOLD, math.sqrt(1 - u * u)
        d = (q * math.cos(a), u, q * math.sin(a))
        far = rnd.uniform(.90, 1.06)
        end = (40 * d[0] * far, 40 + 55 * d[1] * far if u > 0 else 40 + 52 * u, 40 * d[2] * far)
        root = (d[0] * 9, 20 + 26 * max(0, u) + 14 * min(0, u), d[2] * 9)
        mid = (root[0] + (end[0] - root[0]) * .5, root[1] + (end[1] - root[1]) * .5 - 3, root[2] + (end[2] - root[2]) * .5)
        t.add(limb([(d[0] * 1.5, 14 + 22 * max(0, u) + 14 * min(0, u), d[2] * 1.5), mid, end], [1.1, .85, .5], "maroon", 4))
        way = m.norm(m.sub(end, mid))
        side = m.norm(m.cross(way, (.2, 1, .1) if abs(way[1]) < .9 else (1, 0, 0)))
        over = m.cross(way, side)
        for k in range(5):                                    # pairs of leaves, each pair a quarter turn on from the last
            at = m.add(mid, m.mul(m.sub(end, mid), .10 + .90 * k / 4))
            x = side if k % 2 else over
            size = 3.9 * (1.05 - .07 * k)
            for e in (-1, 1):
                p = m.add(at, m.add(m.mul(x, e * size * .86), m.mul(way, 1.0)))
                t.add(coin(p, m.norm(m.add(m.mul(d, .9), m.add(m.add(m.mul(way, .25), m.mul(x, -.45 * e)), (0, .30, 0)))), size, ("lime", "leaf", "leaf")[(i + k) % 3], tone=(-.06, .12, .02)[(i + k) % 3], sides=6))
        t.add(coin(m.add(end, m.mul(way, .6)), m.norm(m.add(way, (0, .4, 0))), 2.3, "lime"))
    return metres(t)


def hedge():
    """A clipped hedge: straight sides and top, the surface all small leaves, a little uneven where it has grown out."""
    t = cm("nature_hedge_a", 60, .4)
    t.add(m.box(-95, 95, 4, 95, -25, 25, "leaf_dark", bevel=4, mat="core"))
    t.add(*[limb([(x, 0, 0), (x + 1.5, 6, 1), (x, 13, 0)], [3.2, 2.2, 2.4], "bark", 6) for x in range(-84, 85, 24)])
    rnd = random.Random(2)
    swell = lambda a, b: 1.1 * math.sin(a * .075 + 1) * math.sin(b * .11) + rnd.uniform(-.9, 1.1)
    def patch(at, w, h, n, up, step):
        """Leaves in rows over one side, each row over the foot of the next, like scales but untidy."""
        rows, cols = round(h / step), round(w / step)
        for i in range(rows):
            for k in range(cols):
                a, b = (k + .5 * (i % 2) + .25) / cols * w - w / 2 + rnd.uniform(-1.6, 1.6), (i + .5) / rows * h - h / 2 + rnd.uniform(-1.6, 1.6)
                a, b = max(3 - w / 2, min(w / 2 - 3, a)), max(3 - h / 2, min(h / 2 - 3, b))
                p = at(a, b)
                out = swell(a + p[0], b + p[2])
                along = m.cross(up, n)
                way = m.add(m.add(m.mul(up, rnd.uniform(.5, 1.1)), m.mul(along, rnd.uniform(-.8, .8))), m.mul(n, .75))
                way = m.norm(way)
                size = rnd.uniform(8.0, 11.0)
                tone = rnd.uniform(-.07, .10)
                sw, tone = (("leaf", tone), ("leaf", tone + .08), ("leaf_dark", tone + .05), ("leaf", tone), ("lime", tone - .22))[rnd.randrange(5)]
                t.add(flake(m.add(p, m.mul(n, -2.2)), m.add(p, m.add(m.mul(n, 1.2 + out), m.mul(way, size))), 4.3, sw, up=n, at=.55, fold=-.2, tone=tone))
    step = 7.0
    patch(lambda a, b: (a, 49 + b, 25), 188, 88, (0, 0, 1), (0, 1, 0), step)
    patch(lambda a, b: (a, 49 + b, -25), 188, 88, (0, 0, -1), (0, 1, 0), step)
    patch(lambda a, b: (95, 49 + b, a), 48, 88, (1, 0, 0), (0, 1, 0), step)
    patch(lambda a, b: (-95, 49 + b, a), 48, 88, (-1, 0, 0), (0, 1, 0), step)
    patch(lambda a, b: (a, 95, b), 190, 50, (0, 1, 0), (0, 0, 1), step)
    return metres(t, (2.04, 1.02, .648))


def lawn():
    """Two metres of thick kikuyu on a slab of soil."""
    t = cm("nature_lawn_square_a", 50, .3)
    t.add(m.box(-99, 99, 0, 7, -99, 99, "wood_dark", bevel=1.2), m.box(-100, 100, 5.5, 10.5, -100, 100, "leaf", bevel=1.6, tone=-.10))
    rnd = random.Random(6)
    n = 34
    for i in range(n):
        for k in range(n):
            x, z = (i + .5 + rnd.uniform(-.42, .42)) / n * 196 - 98, (k + .5 + rnd.uniform(-.42, .42)) / n * 196 - 98
            a = rnd.uniform(0, 6.3)
            h, o = rnd.uniform(4.4, 7.8), rnd.uniform(1.5, 5.5)
            edge = min(1, (100 - max(abs(x), abs(z))) / 6)
            if edge < 1:                                      # at the side it hangs over the edge
                a, o = math.atan2(z if abs(z) > abs(x) else 0, x if abs(x) >= abs(z) else 0) + rnd.uniform(-.7, .7), 3.4
            sw = ("leaf", "leaf", "lime", "leaf_dark", "leaf")[rnd.randrange(5)]
            t.add(flake((x, 9.3, z), (x + o * math.cos(a), 10.3 + h, z + o * math.sin(a)), 2.0, sw, up=(math.cos(a), .2, math.sin(a)), at=.35, tone=rnd.uniform(-.06, .10)))
    return metres(t)


def _rod(rings, colour, smooth=True, tone=None):
    """One closed skin over rings of points, colour(band, side); its two ends are left to `_sawn` or closed flat."""
    part, fs = m.new_part(), []
    n = len(rings[0])
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n):
            j = (k + 1) % n
            q = colour(i, k)
            d = tone(i, k) if tone else 0.0
            fs += [m.Face([a[k], a[j], b[j]], q, d, "main", smooth, part), m.Face([a[k], b[j], b[k]], q, d, "main", smooth, part)]
    return part, fs


def _sawn(ring, part, sws, shares, flip, bulge=0.0):
    """The sawn end of a log: year rings painted in one plane."""
    c = m.centroid(ring)
    fs, n = [], len(ring)
    levels = [[m.add(c, m.mul(m.sub(p, c), q)) for p in ring] for q in shares]
    for sw, a, b in zip(sws, levels, levels[1:]):
        for k in range(n):
            j = (k + 1) % n
            fs += [[sw, a[k], a[j], b[j]], [sw, a[k], b[j], b[k]]]
    fs += [[sws[-1], levels[-1][k], levels[-1][(k + 1) % n], c] for k in range(n)]
    return [m.Face(q[1:] if not flip else q[:0:-1], q[0], 0.0, "main", False, part) for q in fs]


YEARS = ("wood_dark", "sand", "bread", "sand", "bread", "sand", "wood"), (1, .90, .74, .66, .47, .39, .18)


def log():
    """A fallen trunk: ridged bark, moss along the top, sawn ends with year rings, bracket fungus on its side."""
    t = cm("nature_log_a", 60, .4)
    rnd = random.Random(4)
    n, rows = 18, 14
    ridge = [rnd.uniform(-.05, .05) + (.09 if k % 2 else -.06) for k in range(n)]
    rings = []
    for i in range(rows):
        q = i / (rows - 1)
        x, r = -75 + 150 * q, 20 - 5 * q + 1.5 * math.sin(q * 10)
        z = 3.6 * math.sin(q * 5)
        rings.append([(x, r + 3 * math.sin(math.pi * q) + r * (1 + ridge[k] + rnd.uniform(-.02, .02)) * math.cos(math.tau * k / n), z + r * (1 + ridge[k]) * math.sin(math.tau * k / n)) for k in range(n)])
    part, fs = _rod(rings, lambda i, k: "wood_dark" if k % 3 == 1 and (i // 3 + k) % 4 else "bark", smooth=False, tone=lambda i, k: .08 * math.sin(k * 2.3 + i // 2))
    for f in fs:                                              # moss creeps over the top with a ragged edge
        x, y, z = m.centroid(f.pts)
        q = (x + 75) / 150
        lie = math.degrees(math.atan2(z - 3.6 * math.sin(q * 5), y - 19 + 3.2 * q))
        if abs(lie - 12 * math.sin(x * .05)) < 34 + 24 * math.sin(x * .11 + 1) + rnd.uniform(-9, 9) and abs(x) < 62:
            f.sw, f.tone = "leaf" if rnd.random() < .75 else "leaf_dark", rnd.uniform(-.04, .06)
    t.add(m.outward(fs + _sawn(rings[0], part, *YEARS, True) + _sawn(rings[-1], part, *YEARS, False)))
    stub = [[m.add(p, (r * math.cos(math.tau * k / 10), 0, r * math.sin(math.tau * k / 10))) for k in range(10)] for p, r in (((13, 24, 4), 7.4), ((18, 38, 6), 5.4), ((21, 48, 8), 4.6), ((24, 58.5, 10), 4.2))]
    part, fs = _rod([g[::-1] for g in stub], lambda i, k: ("bark", "wood_dark")[k % 2])
    t.add(m.outward(fs + _sawn(stub[0][::-1], part, ("bark",), (1,), True) + _sawn(stub[-1][::-1], part, ("wood_dark", "sand", "bread", "sand"), (1, .84, .55, .3), False)))
    # A shorter branch on the far side, broken across the grain.
    fork = []
    for x, y, z, r in ((-19, 28, -5, 9), (-24, 38, -12, 6), (-33, 45, -15, 4.8)):
        fork.append([(x + r * math.cos(a), y + (2 * (k % 2) if y == 45 else 0), z - r * math.sin(a))
                     for k in range(10) for a in [math.tau * k / 10]])
    part, fs = _rod(fork, lambda i, k: "wood_dark" if k % 3 else "bark")
    t.add(m.outward(fs + _sawn(fork[0], part, ("bark",), (1,), True)
                    + _sawn(fork[-1], part, ("wood_dark", "sand"), (1, .76), False)))
    # Cream-edged shelves overlap like roof tiles.
    for x, y, z, r in ((-45, 26, 21, 10), (-34, 20, 20, 8), (-49, 15, 20, 7), (37, 18, 11, 6)):
        t.add(m.lathe([(0, -2), (.8 * r, -1), (r, 0), (.95 * r, 1), (.68 * r, 2.2), (0, 3)],
                      10, "orange", at=(x, y, z), exact=True, colours=["cream", "cream", "sand", "orange", "bread"]))
    # Low cushions follow the crown of the trunk.
    for i, x in enumerate((-52, -44, -37, -30, -21, -14, -7, 1, 8, 28, 37, 44, 52)):
        q = (x + 75) / 150
        r = 20 - 5 * q + 1.5 * math.sin(q * 10)
        y = 2 * r + 3 * math.sin(math.pi * q) - 2
        z = 3.6 * math.sin(q * 5) + 5 * math.sin(i * 1.5)
        t.add(m.blob((x, y, z), (9, 4.6, 8), "leaf" if i % 3 else "leaf_dark",
                     subdiv=0, jitter=.16, seed=i, smooth=True))
    return metres(t, (1.59, .59, .395))


def mushrooms():
    t = cm("nature_mushrooms_a", 50, .2)
    for x, z, h, r, a in ((0, 0, 15, 9, 0), (-12, 5, 10, 6.4, 10), (10, 7, 8, 5.2, -12), (3, 13, 5, 3.4, 6)):
        g = m.lathe([(0, 0), (r * .27, 0), (r * .19, h * .5), (r * .22, h), (0, h)], 10, "cream") + m.lathe([(0, h - .6), (r * .9, h - 1.2), (r, h - .4), (r * .86, h + r * .36), (r * .45, h + r * .62), (0, h + r * .7)], 14, "bread", colours=["cream", "bread", "bread", "bread", "bread"])
        t.add(_on_ground(m.move(m.rotate(g, "z", a), x, 0, z)))
    for i in range(13):
        a, q = i * GOLD, 6 + 1.1 * i
        t.add(_on_ground(leaf((q * math.cos(a), 0, q * math.sin(a)), (q * math.cos(a) * 1.08, 4, q * math.sin(a) * 1.08), (q * math.cos(a) * 1.3, 8, q * math.sin(a) * 1.3), .8, ("leaf", "lime")[i % 2], .4)))
    return metres(t)


def _rest(faces):
    """Set down so that the lowest point lies on the ground."""
    return m.move(faces, dy=-min(p[1] for f in faces for p in f.pts))


def _fan_shell(r, ribs, sws, high=.34):
    """A scallop lying on its open side: ribs that run out from the hinge, growth bands across them."""
    n, rows = 2 * ribs + 1, 7
    top, low = [], []
    for j in range(rows):
        q = j / (rows - 1)
        a_row, b_row = [], []
        for i in range(n):
            e = 2 * i / (n - 1) - 1
            a = 1.12 * e
            rib = 1 if i % 2 else 0
            far = r * (.06 + .94 * q) * (1 - .10 * e * e + (.035 * rib if j == rows - 1 else 0))
            y = high * r * (4 * (q * .86 + .10) * (1 - (q * .86 + .10))) ** .8 * (1 - .80 * e * e) * (1 if j < rows - 1 else .30) + r * (.030 + .040 * rib * q)
            a_row.append((far * math.sin(a), y, far * math.cos(a)))
            b_row.append((far * .985 * math.sin(a), max(0.0, y - r * .06 - r * .040 * rib * q), far * .985 * math.cos(a)))
        top.append(a_row)
        low.append(b_row)
    part, fs = m.new_part(), []
    def quad(a, b, c, d, sw, tone=0.0):
        fs.extend([m.Face([a, b, c], sw, tone, "main", True, part), m.Face([a, c, d], sw, tone, "main", True, part)])
    for j in range(rows - 1):
        for i in range(n - 1):
            quad(top[j][i], top[j + 1][i], top[j + 1][i + 1], top[j][i + 1], sws[0] if j in (2, 4) else sws[1], .06 - .02 * j)
            quad(low[j][i], low[j][i + 1], low[j + 1][i + 1], low[j + 1][i], sws[2])
        quad(top[j][0], low[j][0], low[j + 1][0], top[j + 1][0], sws[1])
        quad(top[j][-1], top[j + 1][-1], low[j + 1][-1], low[j][-1], sws[1])
    for i in range(n - 1):
        quad(top[0][i], top[0][i + 1], low[0][i + 1], low[0][i], sws[1])
        quad(top[-1][i], low[-1][i], low[-1][i + 1], top[-1][i + 1], sws[0])
    out = m.outward(fs)
    for e in (-1, 1):                                         # the two ears beside the hinge
        out += m.prism([(0, -.06 * r), (e * .34 * r, -.05 * r), (e * .30 * r, .13 * r), (0, .24 * r)], 0, .10 * r, sws[1], axis="y", bevel=.02 * r)
    return out


def _sea_snail(sws, inside):
    """A whelk: one tube wound to a point, wide open at the mouth, with a turned-out lip."""
    pts, rad = [], []
    for i in range(30):
        q = i / 29
        a, r = q * math.tau * 3.1, 3.9 * (1 - q) ** 1.05
        pts.append((r * math.cos(a), 9.6 * q ** .85, r * math.sin(a)))
        rad.append((3.35 * (1 - q) ** 1.02 + .14, 3.9 * (1 - q) ** 1.02 + .16))
    n = 12
    def ring(i, grow, ahead=0.0):
        d = m.norm(m.sub(pts[min(i + 1, 29)], pts[max(i - 1, 0)]))
        u = m.norm(m.cross((0, 1, 0), d))
        v = m.cross(d, u)
        c = m.add(pts[i], m.mul(d, -ahead))
        return [m.add(c, m.add(m.mul(u, rad[i][0] * grow * math.cos(math.tau * k / n)), m.mul(v, rad[i][1] * grow * math.sin(math.tau * k / n)))) for k in range(n)]
    rings = [ring(4, .45), ring(3, .74), ring(1, .82), ring(0, .92, .5), ring(0, 1.16, .8), ring(0, 1.10, .1)] + [ring(i, 1.0) for i in range(1, 30)]
    part, fs = _rod(rings, lambda i, k: inside[min(i, 2)] if i < 4 else sws[(k // 2) % len(sws)] if i < 33 else sws[0])
    fs += [m.Face(rings[0][::-1], inside[0], 0.0, "main", True, part), m.Face(rings[-1], sws[0], 0.0, "main", True, part)]
    return m.outward(fs)


def shells():
    t = cm("nature_shells_a", 50, .2)
    t.add(m.move(m.rotate(_fan_shell(11.4, 9, ("orange", "peach", "cream")), "y", 24), -13.6, 0, -11), m.move(m.rotate(_fan_shell(7.6, 7, ("pink", "sign_white", "cream")), "y", -70), 13.4, 0, 9))
    snail = m.rotate(m.rotate(_sea_snail(("sand", "bread", "cream", "bread", "sand", "wood"), ("brick_dark", "brick_light", "peach")), "y", 200), "z", -68)
    t.add(m.move(_rest(m.rotate(snail, "y", -28)), 5.0, 0, -9))
    star = Flesh()
    for i in range(5):
        a = math.tau * i / 5
        star.tube([(0, 1.4, 0), (5 * math.sin(a), 1.2, 5 * math.cos(a)), (9.6 * math.sin(a), .8, 9.6 * math.cos(a))], [(2.6, 1.8), (2, 1.4), (.9, .8)], .8, helper=(0, 1, 0))
    t.add(_rest(m.move(star.skin("orange", [], cell=.75, faces=700), -8, .2, 13)))
    return metres(t)


def _bleached(points, radii, seed, sides=12, turn=2.2):
    """Wood the sea has worn: a twisted, ridged branch with pale stripes that follow the grain."""
    pts, rad = curve(points, radii, 4)
    rnd = random.Random(seed)
    grain = [rnd.choice(("concrete", "concrete_dark", "ash", "mortar", "concrete", "ash")) for _ in range(sides)]
    rings, u = [], None
    for i, p in enumerate(pts):
        d = m.norm(m.sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)]))
        u = m.norm(m.cross((0, 1, 0) if abs(d[1]) < .85 else (0, 0, 1), d)) if u is None else m.norm(m.sub(u, m.mul(d, m.dot(u, d))))
        v = m.cross(d, u)
        tw = turn * i / len(pts) + seed
        ring = []
        for k in range(sides):
            a = math.tau * k / sides
            r = rad[i][0] * (1 + .17 * math.cos(3 * a) + .09 * math.cos(5 * a + 1) + .05 * math.sin(i * 1.3 + 2 * a))
            ring.append(m.add(p, m.add(m.mul(u, r * math.cos(a + tw)), m.mul(v, r * .86 * math.sin(a + tw)))))
        rings.append(ring)
    part, fs = _rod(rings, lambda i, k: "mortar" if (i // 2 + 3 * k + seed) % 13 == 0 else grain[(k + (i + seed) // 9) % sides])
    fs += [m.Face(rings[0][::-1], "mortar", 0.0, "main", False, part), m.Face(rings[-1], "mortar", 0.0, "main", False, part)]
    return m.outward(fs)


def driftwood():
    """A dry, silver-grey branch, twisted and worn smooth, with stubs where its arms broke off."""
    t = cm("nature_driftwood_a", 60, .4)
    t.add(_bleached([(-82, 7, 10), (-60, 12, -2), (-28, 9, -8), (4, 13, 2), (34, 12, 9), (60, 21, 0), (86, 33, -10)], [3.2, 7.4, 8.6, 8.8, 6.6, 4.2, .9], 3, 14, 3.4),
          _bleached([(4, 13, 2), (18, 27, 10), (26, 42, 9), (30, 54, 16), (42, 64, 22)], [6, 4.6, 3.4, 2.4, .6], 5, 10),
          _bleached([(-30, 9, -8), (-38, 24, -20), (-52, 30, -28), (-60, 41, -34)], [5.4, 3.7, 2.4, .5], 8, 9),
          _bleached([(40, 13, 8), (55, 10, 19), (68, 5, 31)], [4.8, 3, .7], 2, 9),
          _bleached([(-58, 11, -2), (-62, 20, 6), (-63, 25, 10)], [4.4, 3.2, 2.2], 6, 8))
    return metres(t, (1.68, .644, .654))


def cliff_boulder():
    """Balancing granite: flat-faced boulders split by weather, one leaning on the other, with dry grass at the foot."""
    t = cm("nature_boulders_stacked_a", 20, .7)
    warm, pale, deep = ("mortar", "sand", "mortar", "concrete", "bark"), ("mortar", "concrete", "sand", "mortar", "concrete_dark"), ("skin_warm", "sand", "mortar", "bark")
    for c, r, sws, n, seed, crack, turn in (((-26, 50, -4), (88, 66, 74), warm, 30, 3, ((.92, .28, .2), .28, .020), 8), ((92, 33, 12), (66, 46, 60), pale, 26, 9, None, -24), ((-128, 18, 26), (32, 24, 30), deep, 20, 6, None, 10),
                                            ((14, 122, -2), (84, 32, 58), pale, 28, 15, ((-.35, .15, 1), -.12, .022), 16), ((-22, 172, 2), (44, 33, 42), warm, 24, 22, None, 50), ((40, 158, -8), (26, 18, 24), deep, 18, 27, None, 20), ((36, 12, 72), (24, 17, 18), pale, 16, 30, None, 0)):
        t.add(m.rotate(stone(c, r, sws, n, seed, .13, crack, turn), "z", -5 if c[1] > 100 else 0, about=(14, 100, 0)))
    for x, z in ((66, 72), (-62, 76), (-96, 52)):
        for i in range(9):
            a = i * GOLD
            t.add(_on_ground(blade([(x, 0, z), (x + 7 * math.cos(a), 19, z + 7 * math.sin(a)), (x + 19 * math.cos(a), 31 - i, z + 19 * math.sin(a))], [1.5, 1.4], ("ochre", "sand", "thatch")[i % 3], .4)))
    return metres(t, (3.25, 2.37, 1.65))


def pot_plants():
    t = cm("nature_pot_plants_a", 50, .4)
    def pot(x, z, r, h, sw):
        t.add(m.lathe([(0, 0), (r * .7, 0), (r * .94, h * .84), (r, h * .84), (r, h), (r * .86, h), (r * .82, h * .86), (0, h * .86)], 14, sw, at=(x, 0, z), colours=[sw] * 6 + ["bark"]))
    pot(-34, 0, 17, 30, "brick")
    for i in range(12):                                       # mother-in-law's tongue
        a, r = i * GOLD, 2.4 * math.sqrt(i)
        x, z = -34 + r * math.cos(a), r * math.sin(a)
        t.add(tube([(x, 24, z), (x + 2 * math.cos(a), 46, z + 2 * math.sin(a)), (x + 5 * math.cos(a), 84 - 2.6 * i, z + 5 * math.sin(a))], [(2.6, .9), (3.4, .9), (.5, .4)], ("leaf_dark", "leaf")[i % 2], 7, 3))
    pot(6, 14, 13, 20, "teal")
    for i in range(46):                                       # a geranium: round leaves on stalks, red heads of flower above them
        a, u = i * GOLD, 1 - 1.25 * (i + .5) / 46
        q = math.sqrt(1 - u * u)
        e = (6 + 12.6 * q * math.cos(a), 27 + 9.5 * u, 14 + 12.6 * q * math.sin(a))
        t.add(m.bar((6 + 3 * q * math.cos(a), 16, 14 + 3 * q * math.sin(a)), e, .34, "lime"), coin(e, (q * math.cos(a) * .8, .7 + u * .5, q * math.sin(a) * .8), 3.5, ("leaf", "leaf_dark", "leaf")[i % 3], .22, 7, tone=(.05, .0, -.05)[i % 3]))
    for x, z, h in ((6, 15, 48), (-1.5, 10, 43), (13, 9, 44), (0, 22, 41), (14, 20, 42)):
        t.add(m.tube((6 + (x - 6) * .3, 17, 14 + (z - 14) * .3), (x, h, z), .42, "leaf", segments=5, exact=True), m.blob((x, h, z), (1.9, 1.9, 1.9), "maroon", subdiv=0, jitter=.02))
        for i in range(12):
            u = 1 - 1.5 * (i + .5) / 12
            q, a = math.sqrt(1 - u * u), i * GOLD
            d = (q * math.cos(a), u, q * math.sin(a))
            t.add(coin(m.add((x, h, z), m.mul(d, 2.3)), d, 1.75, ("red", "lamp_red")[i % 2], .55, 5))
    pot(40, -2, 15, 24, "sign_white")
    t.add(m.lathe([(0, 19), (7, 21), (9.4, 32), (8.6, 48), (4, 56), (0, 57)], 14, "leaf", at=(40, 0, -2)))
    for i in range(12):
        a = math.tau * i / 12
        for k in range(5):
            y, r = 27 + 6 * k, (8.9, 9.6, 9.6, 9.1, 7.4)[k]
            t.add(m.tube((40 + r * math.cos(a) * .82, y, -2 + r * math.sin(a) * .82), (40 + (r + 3) * math.cos(a), y + 1, -2 + (r + 3) * math.sin(a)), .32, "cream", segments=3))
    t.add(_petals(40, 57, -2, 8, 6, 1.8, "pink", .6, thick=.4))
    return metres(t)


THINGS = {
    "nature_fever_tree_a": fever_tree, "nature_palm_a": palm, "nature_quiver_tree_a": quiver_tree, "nature_lemon_tree_a": lemon_tree, "nature_orange_tree_a": orange_tree,
    "nature_pine_a": pine, "nature_poplar_a": poplar, "nature_coral_tree_a": coral_tree, "nature_banana_plant_a": banana, "nature_pawpaw_a": pawpaw,
    "nature_sunflowers_a": sunflowers, "nature_agapanthus_a": agapanthus, "nature_arum_lily_a": arum, "nature_daisies_a": daisies, "nature_rose_bush_a": roses,
    "nature_bougainvillea_a": bougainvillea, "nature_spekboom_a": spekboom, "nature_hedge_a": hedge, "nature_lawn_square_a": lawn, "nature_log_a": log,
    "nature_mushrooms_a": mushrooms, "nature_shells_a": shells, "nature_driftwood_a": driftwood, "nature_boulders_stacked_a": cliff_boulder, "nature_pot_plants_a": pot_plants,
}
