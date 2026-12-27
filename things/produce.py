"""Fruit, vegetables and more to eat and drink, in centimetres. No brand on anything."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh
from things.animals import tube
from things.common import cm, metres
from things.food import chunk, loft, on_ground, paint, paper, rope, sheet, slap, spots, stew

_new = lambda name, smooth=70: cm(name, smooth, .2)


def crate(t, w=22, d=15, h=14, sw="wood", posts="wood_dark"):
    """An open slatted crate; returns the height of its floor."""
    t.add(m.box(-w, w, 0, 1.2, -d, d, posts))
    for s in (1, -1):
        for y in (1.8, 6.0, 10.2):
            t.add(m.box(-w, w, y, y + 3.2, s * d - .7, s * d + .7, sw, bevel=.2), m.box(s * w - .7, s * w + .7, y, y + 3.2, -d + .8, d - .8, sw, bevel=.2))
        for c in (1, -1):
            t.add(m.box(s * (w - 1.1) - 1.2, s * (w - 1.1) + 1.2, .4, h + .6, c * (d - 1.9) - 1, c * (d - 1.9) + 1, posts))
    return 1.2


def heap(make, w, d, y, r, layers=2, seed=1, squeeze=.92, step=1.45):
    """Round things piled in a box, in offset layers."""
    rnd, out = random.Random(seed), []
    for l in range(layers):
        nx, nz = max(1, int((2 * w) / (2 * r))) - l, max(1, int((2 * d) / (2 * r))) - l
        for i in range(max(1, nx)):
            for k in range(max(1, nz)):
                x = (i - (nx - 1) / 2) * 2 * r * squeeze + rnd.uniform(-.1, .1) * r
                z = (k - (nz - 1) / 2) * 2 * r * squeeze + rnd.uniform(-.1, .1) * r
                out += make(x, y + r + l * r * step + rnd.uniform(0, .08) * r, z, rnd)
    return out


def ball(sw, ry=.9, r=1.0, top=None):
    def make(R):
        def one(x, y, z, rnd):
            out = m.blob((x, y, z), (R, R * ry, R), sw, subdiv=1, smooth=True)
            if top:
                a = rnd.uniform(0, 6)
                out += m.lathe([(0, 0), (R * .42, 0), (0, R * .22)], 5, top, at=(x, y + R * ry * .93, z), phase=a * 57)
            return out
        return one
    return make(r)


def tomatoes():
    t = _new("food_tomatoes_crate_a")
    y, r, rnd = crate(t), 3.8, random.Random(2)
    make = ball("red", .88, r, "leaf")
    for l, (nx, nz, step) in enumerate(((5, 3, 0), (4, 2, 3.8), (5, 3, 7.6), (4, 2, 11.4))):          # full to the brim
        for i in range(nx):
            for k in range(nz):
                if l == 0 and 0 < i < 4 and k == 1:           # nobody sees these
                    continue
                t.add(make((i - (nx - 1) / 2) * 7.6 + rnd.uniform(-.2, .2), y + r * .88 + step, (k - (nz - 1) / 2) * 8.6 + rnd.uniform(-.2, .2), rnd))
    return metres(t)


def oranges():
    t = _new("food_oranges_bag_a")                            # a net full of oranges, tied at the neck, and two loose ones
    cx, r = -4.6, 3.75
    fruit = [(-4.0, 3.75, 2.9), (3.9, 3.7, 3.0), (.1, 3.7, -3.5), (-6.6, 3.8, -3.0), (6.5, 3.75, -3.2), (-3.3, 9.6, .2), (3.4, 9.7, -.2), (0, 9.3, -4.2), (.2, 9.9, 4.0), (0, 14.8, -.2)]
    for x, y, z in fruit:
        t.add(_round((cx + x, y, z), r))

    def out(a, y):                                            # how far the net stands off the middle in a direction, at a height
        s, c = math.sin(a), math.cos(a)
        if y > 19.2:
            q = min(1, (y - 19.2) / 1.4)
            return 1.0 if y < 21.4 else 1.0 + (y - 21.4) * .50 if q >= 1 else 1.6 - .6 * q
        far = [x * s + z * c + math.sqrt(max(0, (r + .1) ** 2 - (y + d - h) ** 2)) - abs(d) * .45 for x, h, z in fruit for d in (-2.4, -1.2, 0, 1.2, 2.4) if abs(y + d - h) < r + .1]
        q = max(0.0, (y - 15.6) / 3.6)
        return max(far + [1.4]) * (1 - q) + 1.6 * q

    n, high = 12, [.22, 1.2, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 16.8, 18.2, 19.4, 20.6, 21.6, 24.2, 26.8]
    for way in (1, -1):
        for i in range(n):
            pts = []
            for y in high:
                a = math.tau * i / n + way * .105 * min(y, 21) + (.0 if way > 0 else .2)
                q = sum(out(a + e, y) for e in (-.25, 0, .25)) / 3
                pts.append((cx + q * math.sin(a), y, q * math.cos(a)))
            t.add(loft(rope(pts, [.20] * len(pts), 3), "lamp_red"))
    t.add(m.lathe([(0, 20.3), (1.35, 20.3), (1.5, 20.7), (1.5, 21.3), (1.35, 21.7), (0, 21.7)], 8, "sign_white", at=(cx, 0, 0)))
    t.add(_orange((11.4, 3.65, 3.6), 3.8), _orange((9.7, 3.65, -4.2), 3.8))
    return metres(t)


def bananas():
    t = _new("food_bananas_a")
    low = 12 * math.cos(math.radians(66)) - .5
    for i in range(7):
        q = i - 3
        t.add(_banana(q * 1.2, q * 4.35, -low, i, 12.0, 1.10))
    for i in range(5):
        q = i - 2
        t.add(_banana(q * 1.3, q * 4.2, -low + 2.7, i + 3, 12.2, 1.06))
    back, y = -12 * math.sin(math.radians(64)), 12 * math.cos(math.radians(64)) - low
    t.add(chunk((0, y + 1.1, back - .5), (5.0, 2.1, 1.1), "lime", seed=2, square=3, rough=.03), chunk((0, y + 1.5, back - 1.5), (2.2, 1.3, .8), "bark", seed=5, square=3, rough=.05))      # the crown, cut off dry
    return metres(t)


def cabbage():
    t = _new("food_cabbages_a")
    for i, (x, z, s, a) in enumerate(((-10.6, 7.0, .93, 10), (10.8, 8.0, .88, 80), (.6, -11.4, .91, 200))):
        t.add(m.move(_cabbage(s, a, i + 1), x, 0, z))
    return metres(t)


def spinach():
    t = _new("food_spinach_a")
    rnd = random.Random(5)
    for i in range(13):
        a, r = i * 2.4, .7 * math.sqrt(i)
        x, z = r * math.cos(a), r * math.sin(a)
        c, s = math.cos(a), math.sin(a)
        l = rnd.uniform(.9, 1.08)
        t.add(tube([(x, 0, z), (x + .4 * c, 10, z + .4 * s), (x + 1.8 * c, 17 * l, z + 1.8 * s)], [.75, .6, .4], "sign_white", 6))
        t.add(tube([(x + .7 * c, 12, z + .7 * s), (x + 2.4 * c, 18 * l, z + 2.4 * s), (x + 4.6 * c, 25 * l, z + 4.6 * s), (x + 7.6 * c, 28 * l, z + 7.6 * s)], [(.9, .4), (3.4, .5), (3.7, .45), (1.0, .2)], ("leaf_dark", "leaf")[i % 3 == 0], 7, 3, helper=(c, .2, s)))
    t.add(m.lathe([(0, 6), (3.6, 6), (3.8, 7), (3.6, 8), (0, 8)], 12, "red"))
    return metres(t)


def butternut():
    t = _new("food_butternuts_a")
    LINE = ((0, .35), (.12, 1.1)) + NUT[1:]

    def whole(k):
        pts = [(.35 * math.sin(s * .22), 5.6 - 2.15 * min(1, max(0, (s - 4) / 9)), s) for s, _ in LINE] + [(.6, 3.7, 18.2), (.9, 4.1, 19.3), (1.1, 4.4, 20.0)]
        n = 20
        out = loft(rope(pts, [r for _, r in LINE] + [.85, .8, 1.1], n, up=(1, 0, 0)), "sand", colour=lambda i, j: "wood" if i == 0 else ("bark" if i > 11 else None),
                   tone=lambda i, j: (.07 if j % 5 == 0 else -.03 if j % 5 == 2 else 0) + .03 * (i > 7) if i <= 11 else 0, caps=("wood", "wood_dark"))
        for f in out:
            f.pts = [m.mul(p, k) for p in f.pts]
        return on_ground(out)

    def half():
        """Cut along its length: orange flesh, a hollow with pips."""
        rows, hollow = [], []
        for s, r in LINE:
            q = max(0, 1 - ((s - 4.6) / 3.6) ** 2) ** .5
            hollow.append(q)
            wide, dip = .14 + .52 * q, 2.4 * q
            rows.append([(r * math.cos(math.pi * i / 10), -r * math.sin(math.pi * i / 10), s) for i in range(11)] + [(-.91 * r, 0, s), (-wide * r, -dip * .25, s), (0, -dip, s), (wide * r, -dip * .25, s), (.91 * r, 0, s)])
        out = loft(rows, "sand", colour=lambda i, k: None if k < 11 or k == 15 or i in (0, 11) else ("ochre" if k in (12, 13) and hollow[i] + hollow[i + 1] > 0 else "orange"),
                   tone=lambda i, k: (.16 if k in (11, 14) else .12) if 10 < k < 15 else (.05 if k % 3 == 0 else 0), caps=("sand", "sand"))
        out += m.tube((0, -.9, 17.2), (.3, -.8, 19.0), .8, "bark", segments=7)
        rnd = random.Random(3)
        for i in range(15):                                   # pips
            x, z = rnd.uniform(-2.0, 2.0), rnd.uniform(2.6, 7.0)
            pip = m.lathe([(0, -.95), (.44, -.25), (.38, .45), (0, .85)], 6, "cream", axis="z", exact=True, tone=.1)
            out += m.move(m.rotate(m.rotate(pip, "x", rnd.uniform(-20, 20)), "y", rnd.uniform(0, 180)), x, -2.05 * (1 - ((z - 4.6) / 3.6) ** 2) ** .5 + abs(x) * .50, z)
        return on_ground(m.rotate(out, "x", 12.5))
    t.add(m.move(m.rotate(whole(1.0), "y", 13), -8.2, 0, -12.4), m.move(m.rotate(half(), "y", 20), 3.4, 0, -8.6))
    return metres(t)


def pumpkin():
    t = _new("food_pumpkin_a", 75)
    f = Flesh()
    for i in range(10):
        a = math.tau * i / 10
        f.ball((8.4 * math.sin(a), 9, 8.4 * math.cos(a)), (6.4, 8.8, 6.4), 1.4)
    f.ball((0, 9, 0), (9, 7.6, 9), 2)
    t.add(f.skin("steel", [("galv_dark", lambda x, y, z: np.cos(np.arctan2(x, z) * 10) * -1.0 - .55)], cell=1.0, faces=2200))
    t.add(tube([(0, 15, 0), (.6, 19, .4), (2.4, 21.4, 1)], [2.4, 1.4, 1.5], "leaf", 7))
    return metres(t)


def carrots():
    t = _new("food_carrots_a")
    rnd = random.Random(2)
    for i in range(7):
        y = 1.75 if i < 5 else 4.3
        x = (i - 2) * 3.35 if i < 5 else (i - 5.5) * 3.5
        a = (i - 2) * -.9 if i < 5 else rnd.uniform(-3, 3)
        lines = (0, .95, 1.72, 1.70, 1.62, 1.5, 1.34, 1.1, .75, .25, .06)
        deep = (-6.6, -6.4, -5.4, -3.8, -1.4, 1.2, 4.0, 7.0, 10.0, 12.2, 13.8)
        g = loft([[(0, 0, deep[0])]] + rope([(0, 0, z) for z in deep[1:]], lines[1:], 10), "orange", tone=lambda i, k: -.07 if i in (3, 5, 7) else .03)
        for k in range(4):
            turn = (k - 1.5) * 11 + rnd.uniform(-4, 4) - (i - 2) * 2.0 * (i < 5)
            leaf = _frond(rnd.uniform(9.5, 12.0), 1.9, "leaf", rnd.uniform(.4, 1.8), (-.10, .08, -.02, .14)[(k + i) % 4])
            g += m.move(m.rotate(m.rotate(leaf, "z", rnd.uniform(-35, 35)), "y", -turn), 0, .1 + .2 * k, -8.2)
            g += m.tube((0, 0, -6.2), (-.12 * (k - 1.5) * 3, .1 + .2 * k, -8.8), .30, "lime", segments=5)
        t.add(m.move(m.rotate(g, "y", a), x, y, 0))
    return metres(t)


def potatoes():
    t = _new("food_potatoes_sack_a")
    n, rnd = 30, random.Random(4)
    push = [(rnd.uniform(0, math.tau), rnd.uniform(5, 30), rnd.uniform(.5, 1.3)) for _ in range(26)]   # potatoes that show through the sacking

    def ring(y, w, d, soft=1.0):
        out = []
        for k in range(n):
            a = math.tau * k / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 2.7 + abs(s) ** 2.7) ** (-1 / 2.7)
            q *= 1 + soft * .075 * max(h * math.exp(-((math.remainder(a - b, math.tau) / .30) ** 2 + ((y - z) / 3.4) ** 2)) for b, z, h in push)
            out.append((w * q * c, y, d * q * s))
        return out
    body = ((0, 11.2, 8.0, 0), (.7, 12.8, 9.4, .3), (3.4, 13.9, 10.4, 1), (6.8, 14.2, 10.8, 1), (10.2, 14.2, 10.7, 1), (13.6, 13.9, 10.4, 1), (15.0, 13.8, 10.3, 1), (17.0, 13.6, 10.1, 1), (20.4, 13.1, 9.8, 1), (23.8, 12.6, 9.5, 1), (27.2, 12.2, 9.3, 1), (30.6, 12.0, 9.2, .6), (33.2, 12.3, 9.4, .2))
    rows = [ring(*b) for b in body] + [ring(y, w, d, 0) for y, w, d in ((33.4, 13.4, 10.5), (34.6, 14.3, 11.3), (36.6, 14.5, 11.5), (38.2, 13.9, 10.9), (38.6, 13.1, 10.1), (37.6, 12.3, 9.4), (35.4, 12.0, 9.1))]
    for k in range(n):                                        # the rolled edge is not even
        for j in (14, 15, 16, 17):
            x, y, z = rows[j][k]
            rows[j][k] = (x, y + .7 * math.sin(3 * math.tau * k / n + 1), z)
    t.add(loft(rows, "thatch", colour=lambda i, k: "brick" if i in (5,) else ("cream" if i == 6 else None), tone=lambda i, k: (.018 if (i + k) % 2 else -.018) + (-.06 if i in (12, 13) else 0), caps=("thatch", "wood_dark")))
    spots_ = [(-8.4, 36.0, -4.6), (-2.8, 36.2, -5.2), (3.2, 36.0, -5.0), (8.6, 36.1, -4.2), (-8.8, 36.2, 1.8), (-3.0, 36.6, .6), (3.2, 36.4, 1.0), (8.8, 36.2, 2.0), (-5.4, 36.3, 5.8), (.4, 36.3, 6.0), (6.0, 36.2, 5.8),
              (-5.4, 40.4, -1.8), (.2, 41.0, -2.4), (5.6, 40.4, -1.4), (-2.6, 40.6, 3.0), (3.2, 40.6, 3.0), (.4, 44.4, .2)]
    for i, c in enumerate(spots_):
        t.add(_potato(c, (rnd.uniform(3.7, 4.4), rnd.uniform(2.9, 3.2), rnd.uniform(3.1, 3.5)), ("sand", "bread", "sand")[i % 3], i))
    for x, z, k in ((17.6, 5.4, 2), (23.0, -1.2, 5)):
        t.add(m.move(on_ground(_potato((0, 0, 0), (4.4, 3.0, 3.3), ("sand", "bread")[k == 5], k, 2)), x, 0, z))
    return metres(t)


def onions():
    t = _new("food_onions_a")
    lying = lambda o, a, b: on_ground(m.rotate(m.rotate(o, "z", a), "y", b))
    t.add(m.move(on_ground(_onion()), -4.3, 0, -2.6))
    t.add(m.move(lying(_onion("maroon", 4.2), 74, 182), 1.0, 0, -3.2))
    t.add(m.move(m.rotate(m.rotate(_onion("ochre", 4.0), "x", 16), "y", 35), .3, 6.3, -1.6))
    n, k = 18, .95                                            # half a red one, its rings to the top
    line = [(.5, 0), (1.5, .25), (2.9, .9), (3.95, 2.1), (4.3, 3.7)] + [(4.3 * q, 3.7) for q in (.93, .78, .72, .56, .50, .34, .28, .12)]
    cut = loft([[(q * k * math.sin(math.tau * i / n), y * k, q * k * math.cos(math.tau * i / n)) for i in range(n)] for q, y in line], "maroon",
               colour=lambda i, j: None if i < 4 else ("purple" if i in (4, 6, 8, 10) else "sign_white"), tone=lambda i, j: (-.07 if j % 3 == 0 else .04) if i < 4 else .06, caps=("maroon", "sign_white"))
    t.add(m.move(on_ground(m.rotate(m.rotate(cut, "x", 32), "y", 14)), 1.4, 0, 4.4))
    return metres(t)


def avocado():
    t = _new("food_avocados_a")
    f = Flesh()
    f.ball((0, 3.6, -1), (3.6, 3.5, 4), 2).tube([(0, 3.5, 2), (0, 3.4, 5)], [2.6, 1.5], 3)
    t.add(m.move(f.skin("tank_green", [], cell=.7, faces=520), -4.8, 0, 0), m.tube((-4.8, 3.45, 5.9), (-4.8, 3.5, 7.0), .45, "bark", segments=6))
    n = 26
    line = [(3.6 * math.sin(math.tau * i / n) * (1 - .30 * max(0, math.cos(math.tau * i / n))), 5.0 * math.cos(math.tau * i / n) + 1.2 * max(0, math.cos(math.tau * i / n))) for i in range(n)]
    ring = lambda k, y: [(x * k, y, -(z + 1.0) * k + 1.0) for x, z in line]
    pit = lambda r, y: [(r * math.sin(math.tau * i / n), y, 1.0 - r * math.cos(math.tau * i / n)) for i in range(n)]
    rows = [ring(.35, 0), ring(.72, .5), ring(.93, 1.5), ring(1, 2.9), ring(.985, 3.3), ring(.93, 3.3), ring(.84, 3.3), pit(1.85, 3.3), pit(1.6, 2.6)]
    half = loft(rows, "tank_green", colour=lambda i, k: ("tank_green",) * 5 * 0 or (None if i < 5 else ("lime", "lamp_white", "cream")[min(i - 5, 2)]), tone=lambda i, k: 0 if i < 5 else .12, caps=("tank_green", "cream"))
    half += m.blob((0, 2.95, 1.0), (1.72, 1.6, 1.72), "wood", subdiv=2, smooth=True)
    t.add(m.move(half, 4.9, 0, .2))
    return metres(t)


def fruit_bowl():
    t = _new("food_fruit_bowl_a")
    t.add(m.lathe([(0, 0), (5, 0), (5.2, 1.0), (8.0, 2.0), (11.2, 4.2), (13.6, 7.0), (14.4, 8.8), (13.8, 9.0), (12.8, 7.2), (10.6, 5.0), (7.6, 3.2), (0, 2.6)], 14, "teal", colours=["teal"] * 6 + ["cream"] + ["teal"] * 4))
    t.add(_apple((-1.4, 7.8, 6.8), 3.9, "red", "lamp_red", 14), _apple((7.2, 7.8, 3.2), 3.8, "lime", None, -12), _apple((-7.2, 8.0, 2.2), 3.8, "red", "lamp_red", -20))
    t.add(_orange((-4.8, 8.0, -5.6), 3.9), _orange((.2, 13.4, 1.2), 3.9), _orange((1.4, 7.0, -1.2), 3.7))
    for i in range(3):                                        # three bananas against the back
        g = _banana((i - 1) * .7, (i - 1) * 3.3, -5.4, i, 10.6, .92)
        t.add(m.move(m.rotate(g, "y", 118), 4.0, 9.0, -6.2))
    for i in range(24):                                       # a bunch of grapes in the front of the bowl
        l = i // 5
        a, w = i * 2.4, 2.1 * (1 - .12 * l)
        t.add(_round((3.4 + 1.05 * l + w * math.cos(a) * .9, 10.6 - .22 * l + .9 * math.sin(i * 1.7), 8.0 - .55 * l + w * math.sin(a) * .7), 1.26, "purple", 7, 4, 1.06))
    t.add(m.path_tube([(2.8, 11.2, 7.4), (2.0, 12.8, 7.2), (1.2, 13.6, 7.5)], .28, "leaf", sides=5))
    return metres(t)


def mangoes():
    t = _new("food_mangoes_a")
    for i, (x, z, a) in enumerate(((-5.5, 3.4, 14), (5.5, 4.4, -26), (.6, -7.4, 100))):
        f = Flesh()                                           # a kidney shape with a little beak
        f.tube([(-.9, 3.8, -3.6), (.2, 3.95, -.8), (.1, 3.9, 1.8), (-.9, 3.7, 3.7)], [(2.4, 2.4), (3.5, 3.4), (3.4, 3.3), (2.2, 2.2)], 2.4).ball((-1.5, 3.4, -4.4), (1.2, 1.2, 1.2), 2)
        blush = lambda q: lambda x, y, z: x * .55 + y * .42 + z * .30 - q + .22 * np.sin(z * 1.3 + i) + .16 * np.sin(x * 1.9 + y)
        green = lambda x, y, z: -x * .45 - y * .05 - z * .62 - 2.2 + .2 * np.sin(y * 1.7)
        g = f.skin("lamp_amber", [("yellow", lambda x, y, z: green(x, y, z) + .8), ("lime", green), ("orange", blush(1.75)), ("ember", blush(2.35)), ("lamp_red", blush(3.0))], cell=.62, faces=760)
        g += m.path_tube([(-.8, 3.8, 5.2), (-.7, 4.0, 6.0), (-.4, 4.4, 6.6)], .24, "bark", sides=5)
        t.add(m.move(on_ground(m.rotate(g, "y", a)), x, 0, z))
    return metres(t)


def eggs():
    t = _new("food_eggs_tray_a")
    n, step, W = 6, 4.8, 14.6                                 # grey pulp: a wavy tray with a post between every four eggs
    t.add(m.box(-W, W, 0, 1.3, -W, W, "ash", bevel=.4))
    for i in range(n + 1):
        for k in range(n + 1):
            x, z = max(-W + 1.1, min(W - 1.1, (i - n / 2) * step)), max(-W + 1.1, min(W - 1.1, (k - n / 2) * step))
            t.add(m.lathe([(0, 1.0), (1.9, 1.0), (.85, 3.3), (0, 3.5)], 4, "ash", at=(x, 0, z), exact=True, smooth=False, phase=0, tone=.05))
    out = ((4, 5), (5, 5), (5, 4))
    for i in range(n):
        for k in range(n):
            x, z = (i - 2.5) * step, (k - 2.5) * step
            if (i, k) in out:                                 # three are used: the empty cups show
                t.add(m.lathe([(0, 1.1), (1.9, 1.1), (2.35, 1.95), (1.95, 1.95), (1.5, 1.45), (0, 1.4)], 10, "ash", at=(x, 0, z), exact=True))
                continue
            t.add(m.lathe([(0, 1.1), (1.9, 1.1), (2.35, 1.95), (0, 2.1)], 6, "ash", at=(x, 0, z), exact=True))
            t.add(m.lathe([(0, 1.2), (1.6, 1.8), (2.15, 3.2), (1.9, 4.8), (1.05, 6.2), (0, 6.75)], 8, ("skin_warm", "sand", "peach", "sand", "cream")[(i * 3 + k * 2) % 5], at=(x, 0, z), exact=True, tone=.04))
    return metres(t)


def milk():
    t = _new("food_milk_a")
    n = 32

    def ring(y, w, d, p=4.0):
        out = []
        for k in range(n):
            a = math.tau * (k + .5) / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
            out.append((w * q * c, y, d * q * s))
        return out
    rows = [ring(0, 4.0, 3.2), ring(.5, 4.5, 3.7)] + [ring(y, 4.6, 3.8) for y in (2.4, 4.0, 5.6, 7.2, 8.8, 10.4, 12.0, 13.4)] + [ring(15.0, 4.3, 3.6, 3.4), ring(16.6, 3.3, 3.0, 2.8), ring(18.2, 2.2, 2.1, 2.2), ring(19.2, 1.85, 1.85, 2), ring(20.2, 1.85, 1.85, 2)]
    wave = lambda x, y, z: y - 8.6 - .9 * np.sin(x * .75 + np.sign(z) * z * .35)                      # printed round: blue over green, no words
    bottle = paint(loft(rows, "sign_white", tone=lambda i, k: .04), [("blue", lambda x, y, z: np.minimum(12.2 - y, y - 3.4)), ("sky", lambda x, y, z: np.minimum(np.minimum(12.2 - y, y - 3.4), -wave(x, y, z) + 1.0)), ("sign_white", lambda x, y, z: np.minimum(np.minimum(12.2 - y, y - 3.4), -wave(x, y, z)))], near=.05)
    t.add(bottle)
    t.add(m.lathe([(0, 19.9), (2.15, 19.9), (2.25, 20.2), (2.2, 21.6), (1.9, 21.9), (0, 21.9)], 12, "blue"))
    t.add(m.path_tube([(4.0, 14.2, 0), (6.2, 14.0, 0), (7.1, 12.8, 0), (7.0, 8.4, 0), (6.2, 7.2, 0), (4.2, 7.0, 0)], .85, "sign_white", sides=8, up=(0, 0, 1)))
    glass = m.lathe([(0, 0), (2.7, 0), (3.3, 10.6), (3.05, 10.6), (2.98, 9.6), (2.45, .7), (0, .7)], 14, "glass", at=(-9.8, 0, 1.4))
    for f in glass:
        f.mat = "glass"
    t.add(glass, m.lathe([(0, .55), (2.36, .55), (2.82, 8.4), (0, 8.4)], 14, "sign_white", at=(-9.8, 0, 1.4)))
    return metres(t)


def fish_chips():
    t = _new("food_fish_chips_a")
    t.add(paper(29.6, 20.6, 4, 3.6, n=8, thick=.7, flat=.84))
    f = Flesh()                                               # a flat fillet in batter, thinner to the tail, the tail fin bare
    f.tube([(-10.4, 1.7, -3.6), (-7.5, 2.1, -4.3), (-2.5, 2.4, -4.6), (3.0, 2.2, -4.3), (6.8, 1.8, -4.0), (8.8, 1.6, -3.8)], [(1.8, 1.1), (3.5, 1.8), (4.0, 2.2), (3.0, 1.8), (1.6, 1.1), (1.1, .8)], 1.2)
    f.tube([(8.6, 1.6, -3.8), (10.4, 1.5, -5.2), (11.9, 1.4, -6.4)], [(1.0, .6), (1.4, .5), (.7, .4)], .8).tube([(8.6, 1.6, -3.8), (10.4, 1.5, -2.6), (12.1, 1.4, -1.6)], [(1.0, .6), (1.4, .5), (.7, .4)], .8)
    rnd = random.Random(8)
    for i in range(24):                                       # bubbles and crisp edges in the batter
        x = rnd.uniform(-9.5, 6)
        w = 3.6 * math.sqrt(max(.05, 1 - ((x + 2) / 9.6) ** 2))
        z = -4.4 + rnd.uniform(-1, 1) * w
        f.ball((x, 2.2 + 1.8 * math.sqrt(max(0, 1 - ((z + 4.4) / (w + .5)) ** 2)), z), (rnd.uniform(.7, 1.3), .5, rnd.uniform(.6, 1.0)), .7)
    t.add(on_ground(f.skin("ochre", [("bread", lambda x, y, z: np.minimum(8.4 - x, np.sin(x * 1.1 + z * .7) + np.sin(z * 1.9 - x * .6) - .35)), ("ash", lambda x, y, z: x - 8.7)], cell=.55, faces=1300), .36))
    for i in range(38):                                       # a heap of soft chips
        l = i // 10
        x, z, a = rnd.uniform(-9.5 + 1.4 * l, 3.4 - 1.2 * l), rnd.uniform(2.8 + .3 * l, 6.6 - .4 * l), rnd.uniform(-1.2, 1.2)
        y = 1.45 + l * 1.15 + rnd.uniform(0, .25)
        d = (3.3 * math.cos(a), rnd.uniform(-.25, .25) * min(1, l), 3.3 * math.sin(a))
        z = min(z, 8.0 - abs(d[2]))
        t.add(slap(m.sub((x, y, z), d), m.add((x, y, z), d), .68, rnd.uniform(.1, .8), ("yellow", "yellow", "lamp_amber", "yellow", "ochre")[i % 5], .10))
    lemon = m.lathe([(0, -3.3), (.5, -3.2), (.9, -2.8), (2.1, -2.0), (2.9, -.9), (3.1, 0), (2.7, 0), (2.7, -.5), (0, -.5)], 24, "yellow", colours=["yellow"] * 6 + ["sign_white"] * 2, tone=.06)
    wedges = []                                               # half a lemon, its segments up
    for i in range(8):
        a = math.tau * i / 8
        wedges.append(("yellow", [[(r * math.cos(a + q), r * math.sin(a + q)) for r, q in ((.42, .39), (2.05, .09), (2.35, .22), (2.42, .39), (2.35, .56), (2.05, .70))]]))
    lemon += m.prism(m.ngon(0, 0, 2.8, 24), -.8, -.02, "sign_white", axis="y", paint_hi=dict(regions=wedges))
    t.add(m.move(m.rotate(on_ground(m.rotate(lemon, "x", 34), .36), "y", 20), 9.6, 0, 4.2))
    return metres(t)


def braai_chicken():
    t = _new("food_flat_chicken_a")                           # a flattened chicken, braaied, with its marks
    line = [(-17, -12.2), (-16.2, -13), (16.2, -13), (17, -12.2), (17, -3.4), (18.0, -2.2), (22.2, -2.0), (23, -1.2), (23, 1.2), (22.2, 2.0), (18.0, 2.2), (17, 3.4), (17, 12.2), (16.2, 13), (-16.2, 13), (-17, 12.2)]
    t.add(m.prism(line, 0, 1.6, "wood", axis="y", bevel=.35), m.lathe([(0, 1.45), (.62, 1.45), (.62, 1.66), (0, 1.66)], 8, "wood_dark", at=(21.2, 0, 0)))
    f = Flesh()                                               # one round body, two breasts, legs turned in, wings folded
    f.ball((0, 3.9, -1.4), (8.2, 2.5, 7.2), 2.4)
    for s in (1, -1):
        f.ball((s * 3.1, 4.9, -2), (3.9, 2.5, 5), 2)
        f.ball((s * 6.2, 4, 4.4), (3.8, 2.6, 4), 2)
        f.tube([(s * 7, 4.2, 5), (s * 6.4, 3.9, 8.6), (s * 3.6, 3.4, 10.6)], [(2.9, 2.3), (2, 1.8), .95], .9)
        f.tube([(s * 6.4, 4, -6), (s * 10.6, 3.5, -4.6), (s * 8.6, 3.2, -.6)], [(2.1, 1.7), (1.5, 1.3), .9], .8)
    f.ball((0, 3.4, 6.6), (2.2, 1.7, 2.4), 2)
    t.add(f.skin("ochre", [("wood", lambda x, y, z: np.sin(x * .62 + 1.3) * np.sin(z * .55 + .4) - .72),
                           ("skin_deep", lambda x, y, z: np.minimum(.56 - abs(((x + z * .7) % 4.6) - 2.3), y - 4.6))], cell=.6, faces=2500))
    for s in (1, -1):                                         # the two bare bone ends
        t.add(m.tube((s * 3.7, 3.4, 10.5), (s * 2.5, 3.3, 11.5), .62, "cream", segments=7),
              m.blob((s * 2.3, 3.3, 11.7), (1.0, .85, .9), "cream", subdiv=1, smooth=True))
    for i, (x, z, a) in enumerate(((-13.4, -9, 0), (-11.2, -10.0, 9))):                                # two slices of lemon
        c = m.lathe([(0, 0), (2.3, 0), (2.35, .3), (2.3, .6), (2.0, .6), (0, .6)], 10, "yellow", colours=["yellow", "yellow", "yellow", "sign_white", "yellow"])
        t.add(m.move(m.rotate(c, "z", -a), x, 1.5 + .35 * i, z))
    return metres(t)


def coffee():
    t = _new("food_coffee_togo_a")
    t.add(m.lathe([(0, 0), (2.9, 0), (3.9, 9.8), (0, 9.8)], 14, "cream"), m.lathe([(3.05, 3), (3.56, 3), (3.98, 7.4), (3.4, 7.4)], 14, "wood"))
    t.add(m.lathe([(0, 9.4), (4.2, 9.4), (4.2, 10.3), (3.8, 10.5), (3.7, 11.4), (0, 11.4)], 14, "black"), m.box(-.7, .7, 11.2, 11.7, 2.0, 2.9, "charcoal"))
    f = Flesh()                                               # a muffin beside it
    f.ball((9.4, 6, 0), (3.8, 2.7, 3.8), 1.4)
    for i in range(6):
        f.ball((9.4 + 2.2 * math.cos(i * 1.05), 6.6, 2.2 * math.sin(i * 1.05)), (1.7, 1.6, 1.7), 1)
    t.add(m.lathe([(0, 0), (2.5, 0), (3.3, 5.4), (0, 5.4)], 14, "red", at=(9.4, 0, 0)), f.skin("bread", [], cell=.65, faces=560))
    for i in range(7):
        a = i * 2.4
        t.add(m.blob((9.4 + .95 * math.sqrt(i) * math.cos(a), 8.3 - .07 * i * i * .35, .95 * math.sqrt(i) * math.sin(a)), (.5, .5, .5), "navy", subdiv=1, smooth=True))
    return metres(t)


def ice_cream():
    t = _new("food_soft_serve_a")
    cone = m.lathe([(0, 0), (1.5, 0), (1.7, .5), (2.3, 8.4), (2.5, 9.0), (3.1, 9.6), (3.2, 12), (2.9, 12.1), (2.7, 11.4), (0, 11.2)], 12, "bread")
    for f in cone:                                            # a wafer pattern in the cup
        c = m.centroid(f.pts)
        if .6 < c[1] < 11.9:
            f.tone = -.07 if int((math.degrees(math.atan2(c[0], c[2])) + 360) / 15 + .01) % 2 else .05
    t.add(cone)
    pts, fat, n = [], [], 42                                  # one swirl from inside the cup to the tip
    for i in range(n + 1):
        q = i / n
        a, r = q * math.tau * 3.2, 1.6 * (1 - q) ** .85
        pts.append((r * math.sin(a), 12.4 + 5.4 * q ** .92, r * math.cos(a)))
        fat.append(1.42 * (1 - q) ** .62 * min(1, .35 + q * 9) + .16)
    t.add(loft(rope(pts, fat, 10), "sign_white", tone=lambda i, k: .05), m.lathe([(0, 11.0), (2.8, 11.0), (2.5, 12.8), (1.5, 14.6), (.7, 16.2), (0, 16.8)], 10, "sign_white"))
    t.add(m.rotate(m.box(-.62, .62, 12, 19.2, -.62, .62, "skin_deep", bevel=.15), "z", -24, about=(1, 13, 0)))
    t.add(m.lathe([(0, 0), (3.6, 0), (3.8, .4), (3.75, .8), (0, .8)], 14, "teal"))
    return metres(t)


def popcorn():
    t = _new("food_popcorn_a")
    n = 32
    ring = lambda y, r, up=0.0: [(r * math.sin(math.tau * i / n), y + up * math.cos(8 * math.tau * i / n), r * math.cos(math.tau * i / n)) for i in range(n)]
    t.add(loft([ring(0, 4.4), ring(7.5, 5.5), ring(14.6, 6.55, .35), ring(14.6, 6.3, .35), ring(12.8, 6.0)], "sign_white", colour=lambda i, k: ("red" if (k + 2) % 4 < 2 else None) if i < 2 else None, caps=("sign_white", "cream")))
    rnd, f, gold = random.Random(3), Flesh().ball((0, 13.2, 0), (5.5, 2.9, 5.5), .5), []
    for i in range(34):                                       # every flake is a few round lobes about a yellow heart
        q = math.sqrt((i + .4) / 34)
        a, r = i * 2.4, 5.4 * q
        c = (r * math.cos(a), 13.5 + 3.7 * math.sqrt(max(.02, 1 - (r / 6.2) ** 2)) + .5 * (i % 3 == 0), r * math.sin(a))
        for k in range(4):
            b = k * 1.57 + i
            f.ball((c[0] + .82 * math.cos(b), c[1] + (.35 if k % 2 else -.1), c[2] + .82 * math.sin(b)), (rnd.uniform(.66, .84),) * 3, .10)
        gold.append((c[0], c[1] + .35, c[2], rnd.uniform(.6, .9)))
    t.add(f.skin("lamp_white", [("lamp_amber", spots(gold, .62))], cell=.36, faces=3700, tone=.05))
    g = Flesh()                                               # one that got away
    for k in range(4):
        g.ball((.6 * math.cos(k * 1.6), .15 * k, .6 * math.sin(k * 1.6)), (.7, .7, .7), .12)
    t.add(m.move(on_ground(g.skin("lamp_white", [], cell=.3, faces=170)), 6.0, 0, 5.2))
    return metres(t)


def atchar():
    t = _new("food_atchar_jars_a")                            # mango pickle in oil: the pieces show through the glass
    for x, seed, cloth in ((-5.8, 3, True), (5.8, 8, False)):
        rnd = random.Random(seed)
        t.add(m.lathe([(0, .5), (3.8, .5), (4.25, 1.1), (4.25, 8.8), (3.8, 9.6), (0, 9.6)], 14, "orange", at=(x, 0, 0), tone=-.03))
        for i in range(46):                                   # green mango with its skin on, chilli, oil between
            a, y = i * 2.4 + rnd.uniform(-.3, .3), 1.5 + 7.4 * i / 45
            what, size = (("lime", (.95, .62, .5)), ("yellow", (.9, .7, .5)), ("lime", (.7, .95, .5)), ("red", (.9, .24, .4)), ("lamp_amber", (.85, .8, .5)))[rnd.randrange(5)]
            t.add(m.move(m.rotate(chunk((0, 0, 0), size, what, seed=i, sub=0, square=3.4, rough=.10, turn=(0, 0, rnd.uniform(-60, 60))), "y", math.degrees(a)), x + 4.05 * math.sin(a), y, 4.05 * math.cos(a)))
        glass = m.lathe([(0, 0), (4.5, 0), (4.9, .6), (4.9, 9.2), (4.2, 10.6), (4.2, 11.4), (0, 11.4)], 14, "glass", at=(x, 0, 0))
        for f in glass:
            f.mat = "glass"
        t.add(glass)
        if cloth:                                             # one with a checked cloth tied over it
            n = 32
            ring = lambda y, r, w=0.0: [(x + r * (1 + w * math.cos(8 * math.tau * i / n)) * math.sin(math.tau * i / n), y - 4 * w * math.cos(8 * math.tau * i / n), r * (1 + w * math.cos(8 * math.tau * i / n)) * math.cos(math.tau * i / n)) for i in range(n)]
            rows = [ring(8.9, 5.45, .06), ring(9.8, 5.2, .05), ring(10.8, 4.55), ring(11.6, 4.42), ring(12.4, 4.3), ring(12.8, 3.5), ring(12.9, 2.3), ring(12.95, 1.1), [(x, 12.95, 0)]]
            t.add(loft(rows, "red", colour=lambda i, k: "sign_white" if (i + k // 2) % 2 else None, caps=("maroon", None)))
            t.add(m.lathe([(4.2, 10.7), (4.62, 10.7), (4.62, 11.3), (4.2, 11.3), (4.2, 10.7)], 12, "sand", at=(x, 0, 0)))
        else:
            t.add(m.lathe([(0, 10.6), (4.6, 10.6), (4.7, 10.9), (4.7, 12.5), (4.4, 12.9), (0, 12.9)], 14, "tank_green", at=(x, 0, 0)))
    return metres(t)


def dumplings():
    t = _new("food_dumpling_stew_a")                          # steamed bread, a piece torn off, with bean stew
    t.add(m.lathe([(0, 0), (6.6, 0), (12.5, 1.6), (12.2, 2.2), (6.4, .9), (0, .9)], 18, "sign_white", colours=["sign_white", "sign_white", "blue", "sign_white", "sign_white"]))
    rnd, n = random.Random(6), 27                             # a quarter is out, to the front right
    line = [(0, 0), (4.4, 0), (5.7, .9), (6.1, 2.4), (5.7, 4.3), (4.4, 5.9), (2.3, 6.9), (0, 7.2)]
    rows = []
    for i in range(n + 1):
        a = math.radians(90 + 270 * i / n)
        rows.append([(r * (1 + .03 * math.cos(6 * a)) * math.sin(a), y, r * (1 + .03 * math.cos(6 * a)) * math.cos(a)) for r, y in line])
    t.add(m.move(loft(rows, "cream", tone=lambda i, k: .06, caps=("sign_white", "sign_white")), -4.8, .85, -2.6))
    f = Flesh().ball((2.8, 2.9, 0), (2.6, 2.5, .55), .5).ball((0, 2.9, 2.8), (.55, 2.5, 2.6), .5).ball((.2, 3.0, .2), (.7, 3.2, .7), .5)                               # fluffy crumb on both torn sides
    for i in range(30):
        r, s = rnd.uniform(.6, 5.0), rnd.uniform(.38, .62)
        y = rnd.uniform(.6, 6.2 * math.sqrt(max(.05, 1 - (r / 6.1) ** 2)))
        f.ball((r, y, .30) if i % 2 else (.30, y, r), (s, s, s), .22)
    t.add(m.move(f.skin("sign_white", [], cell=.34, faces=900, tone=.08), -4.8, .85, -2.6))
    torn = chunk((0, 0, 0), (2.6, 1.7, 2.0), "sign_white", seed=4, sub=2, square=2.6, rough=.035)      # the piece that came off
    t.add(m.move(on_ground(m.rotate(paint(torn, [("cream", lambda x, y, z: y * .8 + x * .3 - .75 + .15 * np.sin(z * 2))]), "x", -20), .85), -4.6, 0, 6.3))
    t.add(m.lathe([(0, .85), (3.0, .85), (4.6, 2.2), (5.5, 4.2), (5.6, 5.0), (5.2, 5.1), (4.9, 4.3), (0, 3.8)], 14, "ochre", at=(5.6, 0, 1.6), colours=["ochre"] * 5 + ["cream", "cream"]))
    f = Flesh().ball((5.6, 4.0, 1.6), (4.9, 1.15, 4.9), .8)
    bits = []
    for i in range(21):
        a, r = i * 2.4, 4.3 * math.sqrt((i + .4) / 21)
        what = ("maroon", "sand", "maroon", "orange", "sand", "maroon", "leaf")[i % 7]                # beans, carrot, a bit of green
        size = (.92, .55, .58) if i % 2 else (.58, .55, .92)
        bits.append(((5.6 + r * math.cos(a), 5.0 - .035 * r * r, 1.6 + r * math.sin(a)), size, what))
    t.add(stew(f, bits, "brick", .36, 900, k=.3))
    return metres(t)


def _round(c, r, sw="orange", sides=12, rows=6, ry=.96):
    """A round fruit with few faces."""
    line = [(r * math.sin(math.pi * i / rows), -r * ry * math.cos(math.pi * i / rows)) for i in range(rows + 1)]
    return m.lathe([(0, line[0][1])] + line[1:-1] + [(0, line[-1][1])], sides, sw, at=c, exact=True)


def _orange(c, r):
    out = paint(m.blob((0, 0, 0), (r, r * .96, r), "orange", subdiv=2, smooth=True), [("leaf_dark", lambda x, y, z: .42 - np.sqrt(x * x + z * z) - 9 * (y < 0))])
    return m.move(out, *c)


def _banana(x0, x1, y, seed=0, r=12.0, fat=1.0):
    """One banana along z in one even curve, from the crown at the back to its tip."""
    row = ((0, .72), (.05, .74), (.13, 1.0), (.22, 1.6), (.36, 1.95), (.52, 2.02), (.68, 1.95), (.82, 1.6), (.91, 1.0), (.95, .58), (1, .50))
    pts = []
    for q, _ in row:
        a = math.radians(-64 + 130 * q)
        s = min(1, q * 2.2)
        pts.append((x0 + (x1 - x0) * s * s * (3 - 2 * s), y + r * math.cos(a), r * math.sin(a)))
    tone = [0, .02, -.03, .04, .0, -.02, .03][seed % 7]
    return loft(rope(pts, [w * fat for _, w in row], 7, up=(-1, 0, 0)), "yellow", colour=lambda i, k: ("lime", "lime", "yellow")[min(i, 2)] if i < 9 else "skin_deep", tone=lambda i, k: tone + (.05 if k in (1, 2) else 0), caps=("leaf", "skin_deep"))


def _cabbage(s, turn, seed):
    out = _round((0, 0, 0), 7.1, "lime", 12, 6, .95)
    across = (-1, -.52, -.075, .075, .52, 1)

    def leaf(tilt, a, size, R, flare, sw, tone):
        tl, az = math.radians(tilt), math.radians(a)
        c = (math.sin(tl) * math.sin(az), math.cos(tl), math.sin(tl) * math.cos(az))                  # where its middle points
        up = (-math.cos(tl) * math.sin(az), math.sin(tl), -math.cos(tl) * math.cos(az))               # from its foot to its tip
        side = m.cross(up, c)

        def at(u, v):
            i = min(4, int(u * 5))
            x = across[i] + (across[i + 1] - across[i]) * (u * 5 - i)
            y = 2 * v - 1
            wide = math.sqrt(max(.08, 1 - max(0, y) ** 2 * .60 - max(0, -y) ** 2 * .45))
            edge = max(abs(x), abs(y)) ** 6
            far = math.radians(size) * (1 + .03 * math.sin(x * 7 + y * 9 + a) * edge)
            dx, dy = x * wide * far, y * far
            rho = math.hypot(dx, dy) or 1e-6
            q = math.hypot(x * wide, max(0.0, y))
            lift = R + flare * max(0, q - .35) ** 2 + .28 * max(0, 1 - abs(x) / .12) + .5 * flare * .12 * math.sin(x * 8 + a) * edge
            k = math.sin(rho) / rho
            return m.mul(m.add(m.mul(c, math.cos(rho)), m.add(m.mul(side, dx * k), m.mul(up, dy * k))), lift)
        return sheet(at, 5, 5, .30, sw, colour=lambda i, j: "lime" if i == 2 and j < 4 else None, tone=lambda i, j: tone + (.05 if i in (1, 3) else -.03) if i != 2 else (.06 if sw != "lime" else .22))
    for tilt, a, size, R, flare, tone in ((26, 0, 70, 7.35, .9, .10), (40, 125, 66, 7.75, 1.2, .02), (46, 245, 64, 8.15, 1.6, -.07)):                                # wrapped over the head
        out += leaf(tilt, a, size, R, flare, "lime", tone)
    # and the loose ones: they hug the head up to its middle, then fold open
    line = ((1.2, -7.6, 1.3), (5.0, -7.0, 4.0), (7.9, -4.4, 6.0), (8.9, -1.0, 6.7), (9.7, 1.9, 6.2), (11.4, 3.7, 4.4), (12.7, 3.7, 2.4))

    def loose(a, up, out_by, tone):
        def at(u, v):
            k = min(5, int(v * 6))
            r, y, w = (p + (q - p) * (v * 6 - k) for p, q in zip(line[k], line[k + 1]))
            r, x = r + out_by, (2 * u - 1)
            turn = math.radians(a) + x * w / max(r, 3.2)
            r += .4 * v * math.sin(x * 5 + a)
            y += up + 1.1 * v * v * x * x + .3 * v * math.sin(x * 5 + 2 * a)
            return (r * math.sin(turn), y, r * math.cos(turn))
        return sheet(at, 5, 6, .30, "leaf", tone=lambda i, j: tone + (.14 if i == 2 else .0) + (.05 if j > 3 else 0))
    for i in range(6):
        out += loose(60 * i + 15, .7 * (i % 2), .55 * (i % 2), (.10, .02, .06)[i % 3])
    out += m.tube((0, -7.9, 0), (0, -6.0, 0), 1.5, "cream", segments=7)
    for f in out:
        f.pts = [m.mul(p, s) for p in f.pts]
    return on_ground(m.rotate(out, "y", turn))


NUT = ((0, .4), (.35, 2.0), (1.3, 4.0), (3.1, 5.35), (5.2, 5.6), (7.4, 4.85), (9.3, 3.9), (11.6, 3.45), (14.2, 3.35), (16.2, 3.1), (17.2, 2.2), (17.5, 1.15))


def _frond(long, wide, sw, bend, tone=0.0):
    """A feathery carrot leaf along -z, bending down."""
    n = 5
    side = []
    for i in range(n):
        z = .12 + .78 * i / n
        w = wide * math.sin(math.pi * (.16 + .72 * i / n))
        side += [(.10 * wide, z), (w, z + .13)]
    line = [(-.05 * wide, 0), (.05 * wide, 0)] + side + [(0, 1.04)] + [(-x, z) for x, z in side[::-1]]
    out = m.prism([(x, -z * long) for x, z in line], -.09, .09, sw, axis="y", tone=tone)
    for f in out:
        f.pts = [(x, y + bend * math.sin(min(1, -z / long) * math.pi) - .9 * bend * (z / long) ** 2, z) for x, y, z in f.pts]
    return out


def _potato(c, r, sw, seed, sub=1):
    out = chunk((0, 0, 0), r, sw, seed=seed, sub=sub, square=2.35, rough=.045 if sub == 1 else .02, turn=(seed * 40 % 60 - 30, seed * 77, seed * 23 % 40 - 20))
    if sub > 1:                                               # its eyes
        rnd = random.Random(seed)
        out = paint(out, [("wood", spots([(*rnd.choice(rnd.choice(out).pts), rnd.uniform(.6, 1)) for _ in range(9)], .55, .4))])
    return m.move(out, *c)


def _onion(sw="ochre", r=4.3):
    n, rnd = 18, random.Random(len(sw))
    line = ((.0, .5), (.25, 1.5), (.9, 2.9), (2.1, 3.95), (3.6, 4.3), (5.0, 3.95), (6.1, 2.9), (6.8, 1.6), (7.4, .85), (8.4, .62), (9.3, .80))
    k = r / 4.3
    out = loft([[(q * k * math.sin(math.tau * i / n), y * k, q * k * math.cos(math.tau * i / n)) for i in range(n)] for y, q in line], sw, colour=lambda i, j: "sand" if i > 8 else None,
               tone=lambda i, j: (-.09 if j % 3 == 0 else .04) if i < 9 else 0, caps=(sw, "sand"))
    for i in range(6):                                        # roots
        a = i * 1.05
        out += m.tube((.4 * k * math.cos(a), .25, .4 * k * math.sin(a)), (1.1 * k * math.cos(a), -.55, 1.1 * k * math.sin(a)), .13, "cream", segments=4, r1=.05)
    return out


def _apple(c, r, sw, blush=None, turn=0):
    line = [(0, -.72), (.30, -.86), (.62, -.80), (.90, -.42), (1.0, .08), (.93, .50), (.66, .84), (.34, .90), (.12, .74), (0, .66)]
    out = m.lathe([(x * r, y * r) for x, y in line], 7, sw, smooth=True)
    if blush:
        out = paint(out, [(blush, lambda x, y, z: (x * .8 + y * .5 + .12 * r * np.sin(5 * np.arctan2(z, x))) / r - .25)])
    out += m.path_tube([(0, .6 * r, 0), (.04 * r, .95 * r, 0), (.16 * r, 1.2 * r, 0)], .07 * r, "wood_dark", sides=4)
    return m.move(m.rotate(m.rotate(out, "z", turn), "y", turn * 7), *c)


THINGS = {
    "food_tomatoes_crate_a": tomatoes, "food_oranges_bag_a": oranges, "food_bananas_a": bananas, "food_cabbages_a": cabbage, "food_spinach_a": spinach,
    "food_butternuts_a": butternut, "food_pumpkin_a": pumpkin, "food_carrots_a": carrots, "food_potatoes_sack_a": potatoes, "food_onions_a": onions,
    "food_avocados_a": avocado, "food_fruit_bowl_a": fruit_bowl, "food_mangoes_a": mangoes, "food_eggs_tray_a": eggs, "food_milk_a": milk,
    "food_fish_chips_a": fish_chips, "food_flat_chicken_a": braai_chicken, "food_coffee_togo_a": coffee, "food_soft_serve_a": ice_cream,
    "food_popcorn_a": popcorn, "food_atchar_jars_a": atchar, "food_dumpling_stew_a": dumplings,
}
