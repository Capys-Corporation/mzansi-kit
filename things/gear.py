"""Household things and tools, in centimetres. No brand's shape or name on any of them."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh
from things.common import cm, four_legs, metres
from things.food import chunk, loft, on_ground, paint, rope, wors
from things.plants import limb


def _flame(x, y, z, r=2.0, h=5.5, sw="lamp_amber"):
    return m.lathe([(0, 0), (r, h * .28), (r * .7, h * .6), (0, h)], 6, sw, at=(x, y, z))


def paraffin_stove():
    """The brass pressure stove: a round tank on three legs, a burner on its pipe, a ring for the pot."""
    t = cm("gear_stove_paraffin_a", 55)
    t.add(m.lathe([(0, 2.6), (6.5, 2.6), (9.4, 3.6), (10.8, 5.4), (10.8, 6.8), (9.6, 8.4), (6, 9.7), (2.2, 10.3), (1.5, 11.0), (1.3, 14.0), (0, 14.0)], 28, "ochre", tone=.04))
    for i in range(3):
        a = math.tau * i / 3 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        t.add(m.path_tube([(12.9 * c, .5, 12.9 * s), (11.3 * c, 2.6, 11.3 * s), (11.1 * c, 6.4, 11.1 * s), (10.9 * c, 19, 10.9 * s), (10.2 * c, 22.4, 10.2 * s), (8.4 * c, 23.7, 8.4 * s), (3.6 * c, 23.7, 3.6 * s)], .5, "steel", sides=6, up=(-s, 0, c)))
        t.add(m.lathe([(0, 0), (1.1, 0), (.8, .9), (0, .9)], 8, "steel", at=(12.4 * c, 0, 12.4 * s)))
    t.add(m.lathe([(9.9, 20.0), (10.9, 20.0), (10.9, 21.2), (9.9, 21.2), (9.9, 20.0)], 24, "steel"))
    t.add(m.lathe([(0, 12.0), (2.6, 12.0), (3.6, 13.0), (3.6, 13.7), (3.1, 13.7), (2.4, 12.8), (0, 12.8)], 16, "ochre", tone=-.05))      # the little cup for spirits
    for s in (-1, 1):                                         # the burner's two pipes
        t.add(m.path_tube([(0, 13.6, 0), (s * 2.0, 14.4, 0), (s * 2.5, 16.0, 0), (s * 1.8, 17.4, 0)], .62, "ochre", sides=7, up=(0, 0, 1)))
    t.add(m.lathe([(0, 16.4), (1.6, 16.4), (3.0, 17.8), (3.2, 18.4), (2.6, 18.8), (0, 19.0)], 14, "steel"))
    for i in range(8):
        a = math.tau * i / 8
        t.add(_flame(2.6 * math.cos(a), 18.2, 2.6 * math.sin(a), .85, 3.6, "sky"))
    t.add(m.tube((0, 6.2, 9.8), (0, 6.6, 15.4), 1.15, "ochre", segments=10), m.tube((0, 6.55, 15.2), (0, 6.6, 16.1), 1.45, "ochre", segments=10))      # the pump
    t.add(m.tube((0, 6.6, 16), (0, 6.7, 18.9), .35, "steel", segments=6), m.tube((0, 6.7, 18.7), (0, 6.75, 20.0), 1.1, "wood_dark", segments=10))
    t.add(m.lathe([(0, 8.0), (1.5, 8.0), (1.5, 9.9), (1.9, 9.9), (1.9, 11.0), (0, 11.2)], 10, "ochre", at=(-6.4, 0, 2.6), tone=-.05))      # the filler cap
    return metres(t)


def paraffin_lamp():
    t = cm("gear_lamp_paraffin_a", 60)
    t.add(m.lathe([(0, 0), (7.4, 0), (8, 1), (8, 5), (6, 7), (0, 7)], 14, "red"))
    t.add(m.lathe([(0, 7), (3.6, 7), (3.6, 9.6), (0, 9.6)], 10, "lamp_amber"))
    glass = m.lathe([(0, 9.6), (3.2, 9.6), (5.4, 13.5), (5.2, 17), (3.2, 21.5), (0, 21.5)], 12, "glass")
    for f in glass:
        f.mat = "glass"
    t.add(glass, _flame(0, 10.5, 0, 1.4, 5.5))
    t.add(m.lathe([(0, 21.5), (4.6, 21.5), (4.8, 23), (2.8, 26), (2.8, 27.5), (0, 27.5)], 10, "red"))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 6.4, 5.5, 0), (s * 8.4, 10, 0), (s * 8.0, 20, 0), (s * 4.0, 24, 0)], .7, "steel", sides=5, up=(0, 0, 1)))
    t.add(m.path_tube([(-7.8, 21, 0), (-6.6, 31, 0), (0, 35, 0), (6.6, 31, 0), (7.8, 21, 0)], .4, "steel", sides=4, up=(0, 0, 1)))
    t.add(m.tube((0, 8, 3), (0, 8, 6), 1.2, "charcoal", segments=6))
    return metres(t)


def _pot(x, y, z, r, h, sw="steel", lid="galv", segs=14):
    out = m.lathe([(0, 0), (r * .94, 0), (r, h * .08), (r, h), (0, h)], segs, sw, at=(x, y, z))
    out += m.lathe([(0, 0), (r * 1.08, 0), (r * 1.08, h * .08), (r * .5, h * .22), (0, h * .24)], segs, lid, at=(x, y + h, z))
    out += m.lathe([(0, 0), (r * .16, 0), (r * .2, h * .12), (0, h * .14)], 6, "black", at=(x, y + h * 1.22, z))
    for s in (-1, 1):
        out += m.tube((x + s * r * .9, y + h * .74, z), (x + s * r * 1.24, y + h * .78, z), r * .11, "black", segments=5)
    return out


def two_plate():
    t = cm("gear_stove_twoplate_a", 50)
    t.add(m.box(-25, 25, 2, 10, -14, 14, "sign_white", bevel=1.2))
    for x in (-12, 12):
        t.add(m.lathe([(0, 10), (9, 10), (9, 12.2), (0, 12.2)], 14, "charcoal", at=(x, 0, -1)))
        t.add(m.tube((x, 6, 13), (x, 6, 16.4), 1.9, "black", segments=8))
    for x in (-21, 21):
        for z in (-10, 10):
            t.add(m.tube((x, 0, z), (x, 3, z), 1.6, "rubber", segments=6))
    t.add(m.box(-1.2, 1.2, 5, 7, 13.5, 15.2, "lamp_red"))
    t.add(_pot(12, 12.2, -1, 8.2, 9))
    p = m.move(on_ground(m.rotate(m.rotate(plug(), "z", -84), "y", 180)), -4, 0, -24)
    x = max(v[0] for q in p for v in q.pts)
    end = [v for q in p for v in q.pts if v[0] > x - .1]
    end = tuple(sum(v[j] for v in end) / len(end) for j in range(3))
    t.add(p, cord([(20, 6, -13.2), (20.6, 5.6, -15.5), (21, 1.4, -18.4), (17, .5, -21.5), (9, .5, -23), (end[0] + 1.2, end[1] - .1, end[2]), (end[0] - .6, end[1], end[2])], .5, "black", 4, 6))
    return metres(t)


def coal_stove():
    t = cm("gear_stove_coal_a", 45)
    t.add(m.box(-48, 48, 16, 78, -30, 30, "cream", bevel=1.5), m.box(-52, 52, 78, 83, -34, 34, "charcoal", bevel=1.0))
    for x in (-42, 42):
        for z in (-24, 24):
            t.add(m.tube((x, 0, z), (x, 17, z), 3.4, "charcoal", segments=6, r1=4.6))
    t.add(m.box(-6, 40, 28, 66, 29, 33, "charcoal", bevel=1), m.box(-1, 35, 34, 59, 32.6, 35.4, "tank_green", bevel=1))
    t.add(m.tube((6, 63, 36), (28, 63, 36), 1.3, "steel", segments=6), m.tube((8, 63, 32.6), (8, 63, 36), 1.0, "steel", segments=6), m.tube((26, 63, 32.6), (26, 63, 36), 1.0, "steel", segments=6))
    t.add(m.box(-42, -14, 50, 66, 29, 33, "charcoal", bevel=1), m.box(-42, -14, 26, 44, 29, 33, "charcoal", bevel=1))
    for i in range(4):
        t.add(m.box(-39 + 6 * i, -36 + 6 * i, 53, 63, 32.6, 35.4, "ember"))
    for x, z in ((-26, 8), (4, 8), (32, 8)):
        t.add(m.lathe([(0, 83), (10, 83), (10, 85.2), (0, 85.2)], 12, "steel", at=(x, 0, z)))
    t.add(m.tube((-30, 82, -22), (-30, 170, -22), 6, "charcoal", segments=9), m.box(-48, 48, 83, 104, -34, -31, "cream"))
    k = m.lathe([(0, 85.2), (9, 85.2), (10, 88), (7, 97), (3, 99), (0, 100)], 12, "blue", at=(32, 0, 8))      # an enamel kettle
    k += m.tube((40, 91, 8), (49, 98, 8), 1.8, "blue", segments=6, r1=1.2) + m.path_tube([(26.4, 94.6, 8), (24.6, 101, 8), (27.4, 107, 8), (36.6, 107, 8), (39.4, 101, 8), (37.6, 94.6, 8)], .8, "black", sides=5, up=(0, 0, 1))
    t.add(k, m.lathe([(0, 99), (1.0, 99), (1.4, 101), (0, 101.8)], 8, "black", at=(32, 0, 8)))
    return metres(t)


def gas_cooker():
    t = cm("gear_cooker_gas_a", 60)
    t.add(m.lathe([(0, 0), (11, 0), (11, 2.6), (14, 5), (15, 9), (15, 24), (12, 30), (5, 33), (0, 33)], 16, "blue"))
    t.add(m.lathe([(0, 33), (3.2, 33), (3.2, 39), (5.5, 41), (8.6, 42), (8.6, 44), (0, 44)], 12, "steel"))
    for i in range(3):
        a = math.tau * i / 3
        c, s = math.cos(a), math.sin(a)
        t.add(m.path_tube([(5 * c, 42, 5 * s), (12.4 * c, 45, 12.4 * s), (12.4 * c, 50, 12.4 * s), (5 * c, 50, 5 * s)], .7, "charcoal", sides=5, up=(-s, 0, c)))
    for i in range(6):
        a = math.tau * (i + .5) / 6
        t.add(_flame(6.2 * math.cos(a), 44, 6.2 * math.sin(a), 1.2, 4.0, "sky"))
    t.add(m.tube((0, 36, 3), (0, 36, 9), .9, "steel", segments=6), m.tube((0, 36, 8), (0, 36, 10.4), 2.4, "red", segments=8))
    t.add(m.path_tube([(-11, 27, 0), (-13, 35, 0), (-9, 37.6, 0)], .9, "charcoal", sides=5, up=(0, 0, 1)), m.path_tube([(11, 27, 0), (13, 35, 0), (9, 37.6, 0)], .9, "charcoal", sides=5, up=(0, 0, 1)))
    return metres(t)


def pan_braai():
    """A home-made braai: a flat round pan on four straight legs."""
    t = cm("gear_braai_round_a", 50)
    up = 2.6
    t.add(m.move(m.lathe([(0, 54), (26, 54), (28, 56), (28, 69), (27.7, 69.5), (26.6, 69.5), (26.3, 69), (25.6, 63.4), (0, 63.4)], 28, "black", colours=["black"] * 7 + ["ash"]), 0, up, 0))
    rnd = random.Random(4)
    for i in range(30):                                       # a bed of coals, most of them glowing
        a, r = i * 2.4, 22.4 * math.sqrt((i + .4) / 30)
        t.add(chunk((r * math.cos(a), 64.0 + up + rnd.uniform(0, .5), r * math.sin(a)), (rnd.uniform(2.6, 3.6), 1.9, rnd.uniform(2.3, 3.2)), ("ember", "charcoal", "ash", "ember", "charcoal")[i % 5], seed=i, sub=0, rough=.12, turn=(0, i * 50, 0)))
    top = 69.5 + up                                           # the grid lies on the edge of the pan
    ring = [(26.9 * math.cos(math.tau * i / 32), top + .45, 26.9 * math.sin(math.tau * i / 32)) for i in range(32)]
    t.add(loft(rope(ring + [ring[0]], [.6] * 33, 6)[:-1], "steel", loop=True))
    for i in range(-7, 8):
        w = math.sqrt(26.8 ** 2 - (i * 3.4) ** 2)
        t.add(m.tube((i * 3.4, top + .45, -w), (i * 3.4, top + .45, w), .34, "steel", segments=5))
    for z in (-9, 9):
        w = math.sqrt(26.8 ** 2 - z * z)
        t.add(m.tube((-w, top - .1, z), (w, top - .1, z), .42, "steel", segments=5))
    on = top + .70
    coil = [((1.6 + .92 * a) * math.cos(a) + 9.6, on + 1.25, (1.6 + .92 * a) * math.sin(a) - 9.2) for a in (i * math.tau / 12 for i in range(26))]
    t.add(wors(coil, 1.35, "sausage", 7, 3))
    t.add(_flat_meat((-11.5, on, -9.0), 6.6, 20, 2), _flat_meat((-13.0, on, 7.0), 6.4, -35, 5), _flat_meat((1.6, on, 14.6), 6.4, 80, 7))
    for i in range(3):
        t.add(wors([(10.5 + 3.6 * i + .8 * q * q / 9, on + 1.1, 8.6 - i * .6 + q) for q in (-4.5, -1.5, 1.5, 4.5)], 1.3, "tile", 7, i))
    for x in (-17, 17):
        for z in (-17, 17):
            t.add(m.tube((x, 0, z), (x, 57 + up, z), 1.5, "steel", segments=8))
    for a, c in (((-17, 20, -17), (17, 20, -17)), ((-17, 20, 17), (17, 20, 17)), ((-17, 20, -17), (-17, 20, 17)), ((17, 20, -17), (17, 20, 17))):
        t.add(m.tube(a, c, 1.0, "steel", segments=6))
    lid = m.lathe([(0, 0), (27.6, 0), (28.4, .4), (28.4, 3.4), (26, 5), (14, 6.4), (0, 6.8)], 28, "maroon")
    lid += m.tube((0, 6, 0), (0, 9.4, 0), 1.0, "steel", segments=6) + m.tube((-5, 9.8, 0), (5, 9.8, 0), 1.5, "wood", segments=8)
    t.add(m.move(m.rotate(lid, "x", 78), 0, 29.2, 26.6))      # the lid leans on the legs
    return metres(t)


def disc_braai():
    """A plough disc on three legs over a gas ring, full of food."""
    t = cm("gear_braai_disc_a", 50)
    t.add(m.lathe([(0, 78), (12, 79), (24, 83), (30, 88), (30.2, 88.8), (29.2, 89.4), (23, 85.4), (11, 81.4), (0, 80.6)], 24, "charcoal", colours=["black"] * 5 + ["charcoal"] * 3, exact=True))
    leg = lambda y: 15 + (80 - y) * 15 / 80
    for i in range(3):
        a = math.tau * i / 3 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        t.add(m.tube((c * 15, 80, s * 15), (c * 30, 0, s * 30), 1.3, "steel", segments=6), m.lathe([(0, 0), (2.4, 0), (0, 1.0)], 8, "steel", exact=True, at=(c * 29.8, 0, s * 29.8)))
        t.add(m.tube((c * 5, 69.4, s * 5), (c * leg(69.4), 69.4, s * leg(69.4)), .8, "steel", segments=6))      # arms that carry the burner
    for y, r in ((38, .9), (69.4, .8)):
        ring = [(leg(y) * math.cos(math.tau * i / 18), y, leg(y) * math.sin(math.tau * i / 18)) for i in range(18)]
        t.add(loft(rope(ring + [ring[0]], [r] * 19, 5)[:-1], "steel", loop=True))
    t.add(m.lathe([(0, 68), (4, 68), (7.6, 69.2), (8.4, 70.6), (8.0, 72.2), (6.2, 72.6), (5.4, 71.6), (0, 71.2)], 16, "galv_dark", exact=True))      # the gas ring
    for i in range(8):
        a = math.tau * i / 8
        t.add(_flame(7.1 * math.cos(a), 72.0, 7.1 * math.sin(a), 1.2, 5.2, "sky"))
    bx, bz = 33, -34
    t.add(m.lathe([(0, 0), (8.4, 0), (8.4, 1.6), (10, 3), (10.4, 5), (10.4, 16), (9.4, 19.4), (6.4, 21.8), (3.0, 22.6), (0, 22.6)], 18, "blue", exact=True, at=(bx, 0, bz)))
    t.add(m.lathe([(5.2, 20.6), (6.0, 20.6), (6.2, 27.6), (5.4, 27.6), (5.2, 20.6)], 14, "blue", exact=True, at=(bx, 0, bz)))          # a collar round the valve
    t.add(m.lathe([(0, 22), (1.6, 22), (1.6, 25), (1.1, 25.4), (1.1, 27.4), (0, 27.4)], 8, "ochre", exact=True, at=(bx, 0, bz)), m.lathe([(0, 27.2), (2.6, 27.2), (2.8, 27.8), (2.6, 29.0), (0, 29.2)], 8, "black", exact=True, at=(bx, 0, bz)))
    t.add(m.tube((bx, 24.6, bz), (bx - 3.4, 29.4, bz + 3.4), .8, "ochre", segments=8))
    t.add(cord([(bx - 3.2, 29.2, bz + 3.2), (bx - 6.6, 33, bz + 6.6), (22, 34, -24), (17, 46, -17), (13.4, 60, -11), (8, 68.0, -6), (4, 69.0, -3)], .75, "orange", 3, 6))
    for s in (-1, 1):                                         # two handles
        t.add(m.path_tube([(s * 28.4, 87.2, -5), (s * 32.6, 88.4, -4.4), (s * 33.4, 88.6, 0), (s * 32.6, 88.4, 4.4), (s * 28.4, 87.2, 5)], .7, "steel", sides=5, up=(0, 1, 0)))
    fl = lambda r: 80.6 + (r / 11) * .8 if r < 11 else (81.4 + (r - 11) / 3 if r < 23 else 85.4 + (r - 23) * .66)
    at = lambda a, r, lift=0.0: (r * math.cos(a), fl(r) + lift, r * math.sin(a))
    coil = [((1.5 + 1.0 * a) * math.cos(a) - 11.6, 0, (1.5 + 1.0 * a) * math.sin(a) + 8.2) for a in (i * math.tau / 12 for i in range(26))]
    t.add(wors([(x, max(fl(math.hypot(x, z)), 82.4) + 1.3, z) for x, _, z in coil], 1.55, "sausage", 6, 4))
    for i, (a, r) in enumerate(((.2, 13), (.62, 17.4), (1.02, 12.4), (.25, 20.0), (5.95, 17.6), (.65, 9.0), (1.25, 18.2))):       # chicken and potato
        t.add(chunk(at(a, r, 1.3), (3.4, 1.9, 2.6), ("ochre", "yellow", "ochre", "tile")[i % 4], seed=i, sub=1, square=2.8, rough=.06, turn=(0, 47 * i, 0)))
    for i, (a, r) in enumerate(((5.2, 12.4), (4.35, 15.6))):  # two fried eggs
        x, y, z = at(a, r)
        f = Flesh()
        for k in range(5):
            b = k * 1.257 + i
            f.ball((3.0 * math.cos(b), 0, 3.0 * math.sin(b)), (2.7, .75, 2.7), 1.0)
        egg = f.skin("sign_white", [], cell=.75, faces=170) + m.lathe([(0, 0), (1.95, 0), (1.6, 1.1), (0, 1.65)], 10, "yellow", exact=True)
        t.add(m.move(m.rotate(m.rotate(egg, "z", 16 * math.cos(a)), "x", -16 * math.sin(a)), x, y + 1.0, z))
    for i in range(8):                                        # strips of pepper and onion between
        a, r = i * 2.4 + .3, 6 + 15 * ((i * .618) % 1)
        x, y, z = at(a, r, .55)
        b = i * 1.1
        d = (2.2 * math.cos(b), .1, 2.2 * math.sin(b))
        t.add(m.path_tube([m.sub((x, y, z), d), (x + .5 * math.sin(b), y + .5, z - .5 * math.cos(b)), m.add((x, y, z), d)], .5, ("red", "leaf", "cream", "lamp_amber")[i % 4], sides=4))
    return metres(t)


def zinc_bath():
    t = cm("gear_bath_zinc_a", 60)
    ring = lambda rx, rz, y: [(rx * math.cos(math.tau * i / 18), y, rz * math.sin(math.tau * i / 18)) for i in range(18)]
    rows = [ring(38, 22, 0), ring(47, 29, 26), ring(50, 32, 28), ring(50, 32, 30), ring(45.6, 27.6, 29), ring(42, 25, 21)]
    part = m.new_part()
    fs = [m.Face([a[i], a[(i + 1) % 18], b[(i + 1) % 18], b[i]], "galv", 0.0, "main", True, part) for a, b in zip(rows, rows[1:]) for i in range(18)]
    fs += [m.Face(rows[0][::-1], "galv", 0.0, "main", False, part), m.Face(rows[-1], "sky", 0.0, "main", False, part)]
    t.add(m.outward(fs))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 45, 24, -7), (s * 52, 25, -6), (s * 52, 25, 6), (s * 45, 24, 7)], 1.0, "galv_dark", sides=5))
    for i, (x, z, r) in enumerate(((-14, 4, 6), (-6, -6, 5), (4, 5, 6.4), (15, -3, 5), (-22, -5, 4))):
        t.add(m.blob((x, 21.4, z), (r, r * .55, r), "sign_white", subdiv=1, jitter=.05, seed=i, smooth=True))
    return metres(t)


def basin_bucket():
    t = cm("gear_basin_bucket_a", 60)
    b = m.lathe([(0, 0), (11, 0), (15, 28), (16.2, 28.4), (16.2, 30), (13.8, 30), (13.2, 23), (0, 23)], 16, "blue", at=(-18, 0, 0), colours=["blue"] * 6 + ["sky"])
    b += m.path_tube([(-33.6, 27, 0), (-31, 38, 0), (-18, 44, 0), (-5, 38, 0), (-2.4, 27, 0)], .5, "steel", sides=5, up=(0, 0, 1))
    b += m.tube((-21, 43.6, 0), (-15, 43.6, 0), 1.3, "sign_white", segments=6)
    t.add(b)
    t.add(m.lathe([(0, 0), (15, 0), (21, 11), (23.4, 12), (23.4, 13.4), (19.4, 13.4), (17.6, 9), (0, 9)], 18, "red", at=(25, 0, 6), colours=["red"] * 6 + ["sky"]))
    t.add(m.move(m.rotate(m.box(-4, 4, 0, 2.6, -2.6, 2.6, "lamp_green", bevel=.8), "y", 30), 2, 0, 24))      # a bar of soap
    return metres(t)


def water_drum():
    t = cm("gear_drum_water_a", 45)
    rows = [_outline(0, 12.4, 12.4), _outline(.7, 13.6, 13.6)]
    for y in (3, 11, 19, 27):                                 # moulded ribs all the way round
        rows += [_outline(y, 14, 14), _outline(y + 5.4, 14, 14), _outline(y + 6.1, 13.1, 13.1), _outline(y + 7.3, 13.1, 13.1)]
    rows += [_outline(35, 14, 14), _outline(38.2, 13.8, 13.8), _outline(40.2, 12.6, 12.6), _outline(40.9, 11.0, 11.0)]
    t.add(loft(rows, "blue", tone=lambda i, k: -.04 if i % 4 == 0 and 2 < i < 19 else .03))
    t.add(m.lathe([(0, 40), (4.2, 40), (4.2, 42.4), (3.6, 42.8), (3.6, 44.6), (0, 44.6)], 18, "blue", at=(-7, 0, 0)))
    cap = m.lathe([(0, 44.0), (4.5, 44.0), (4.6, 44.4), (4.6, 47.6), (4.2, 48.2), (0, 48.4)], 18, "sign_white", at=(-7, 0, 0))
    for f in cap:                                             # a grip on the cap
        x, y, z = m.centroid(f.pts)
        if 44.5 < y < 47.5:
            f.tone = -.10 if int(math.degrees(math.atan2(z, x + 7)) + 360) // 10 % 2 else .03
    t.add(cap)
    grip = [(-.4, 40.2, 0), (-.2, 43.4, 0), (1.2, 45.7, 0), (4.6, 46.4, 0), (8.2, 45.7, 0), (10.0, 43.2, 0), (10.4, 40.2, 0)]
    t.add(loft(rope(grip, [(2.3, 1.2), (1.9, 1.2), (1.6, 1.15), (1.6, 1.1), (1.6, 1.15), (1.9, 1.2), (2.3, 1.2)], 10, up=(0, 0, 1)), "blue", tone=lambda i, k: .03))
    t.add(m.tube((0, 6, 13.6), (0, 6, 15.2), 2.1, "sign_white", segments=10), m.tube((0, 6, 15), (0, 6, 18.6), 1.05, "sign_white", segments=8), m.tube((0, 6.4, 18.0), (0, 2.8, 18.6), .95, "sign_white", segments=8))
    t.add(m.tube((0, 6.6, 17.2), (0, 8.6, 17.2), .5, "red", segments=6), m.box(-2.0, 2.0, 8.3, 9.3, 16.7, 17.7, "red", bevel=.3))
    return metres(t)


def wheelbarrow():
    t = cm("gear_wheelbarrow_a", 50)
    lo = [(-20, 30, -24), (20, 30, -24), (15, 26, 22), (-15, 26, 22)]
    hi = [(-33, 56, -40), (33, 56, -40), (27, 52, 44), (-27, 52, 44)]
    part, fs = m.new_part(), []
    inn = [(x * .93, y - 1.0, z * .94) for x, y, z in hi]
    low = [(x * .93, y + 2.6, z * .94) for x, y, z in lo]
    for i in range(4):
        j = (i + 1) % 4
        fs += [m.Face([lo[i], lo[j], hi[j], hi[i]], "tank_green", 0, "main", False, part), m.Face([hi[i], hi[j], inn[j], inn[i]], "tank_green", 0, "main", False, part),
               m.Face([inn[i], inn[j], low[j], low[i]], "tank_green", 0, "main", False, part)]
    fs += [m.Face(lo[::-1], "tank_green", 0, "main", False, part), m.Face(low, "tank_green", 0, "main", False, part)]
    t.add(m.outward(fs))
    for s in (-1, 1):                                         # the two bars carry the tray
        t.add(m.path_tube([(s * 5, 19, 58), (s * 11.4, 24.6, 23), (s * 16.6, 28.9, -25), (s * 26, 52, -70), (s * 26, 53, -80)], 1.7, "charcoal", sides=8, up=(1, 0, 0)))
        t.add(m.tube((s * 26, 53, -79), (s * 26, 53.2, -96), 2.4, "red", segments=9))
        t.add(m.path_tube([(s * 17, 29, -14), (s * 23, 1.6, -24), (s * 23, 1.6, -38), (s * 19.6, 36, -37)], 1.5, "charcoal", sides=7, up=(1, 0, 0)))
    t.add(m.lathe([(8, -3.4), (15.6, -3.8), (18.2, -2.8), (19, -1), (19, 1), (18.2, 2.8), (15.6, 3.8), (8, 3.4), (8, -3.4)], 24, "rubber", at=(0, 19, 58), axis="x"))
    t.add(m.tube((-4.6, 19, 58), (4.6, 19, 58), 9.6, "sign_white", segments=16), m.tube((-9, 19, 58), (9, 19, 58), 1.6, "steel", segments=8))
    high = lambda q: 50 + 11.5 * math.cos(q * math.pi / 2) ** 1.3 if q < 1 else 50.0                   # a smooth heap of building sand
    rnd = random.Random(3)
    rows = []
    for q in (1.0, .88, .70, .50, .30, .12):
        row = []
        for i in range(28):
            a = math.tau * i / 28
            c, s = math.cos(a), math.sin(a)
            e = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5)
            row.append((26 * q * c * e * (1 - .08 * s * e), high(q) + (rnd.uniform(-.35, .35) if q < 1 else 0) - 1.6 * s * e * q, 33.4 * q * s * e + 1.5))
        rows.append(row)
    t.add(loft([[(x * .40, 30.4, z * .40) for x, y, z in rows[0]]] + rows + [[(0, 61.4, 0)]], "sand"))
    return metres(t)


def tools():
    t = cm("gear_tools_garden_a", 50)
    for x in (-54, 54):                                       # a rail to lean on
        t.add(m.tube((x, 0, -11), (x, 84, -11), 2.4, "wood_dark", segments=8), m.box(x - 4, x + 4, 0, 4, -21, 3, "wood_dark", bevel=.5))
    t.add(m.box(-58, 58, 82, 87, -13.5, -8.5, "wood_dark", bevel=.5))
    lean = lambda faces, x, z=13, a=13: m.move(on_ground(m.rotate(faces, "x", -a)), x, 0, z)
    blade = lambda x, y: .5 - 1.6 * (1 - (x / 9.6) ** 2) * min(1, y / 26)                               # a spade blade is a little hollow
    rows = [(0, 1.2), (1.6, 5.6), (4.4, 8.6), (8.4, 9.6), (18, 9.6), (26.6, 9.4), (27.8, 8.4)]
    line = lambda y, w, d: [(w * (k / 4 - 1), y, blade(w * (k / 4 - 1), y) + d) for k in range(9)]
    spade = loft([line(y, w, .35) + line(y, w, -.35)[::-1] for y, w in rows], "steel")
    spade += loft(rope([(0, 14, -.4), (0, 22, -.4), (0, 30, 0), (0, 44, 0)], [(.7, .5), (1.9, 1.2), (2.1, 2.1), (2.0, 2.0)], 10, up=(1, 0, 0)), "steel")
    spade += m.tube((0, 42, 0), (0, 100, 0), 1.6, "wood", segments=10) + m.path_tube([(-6, 110, 0), (-5.2, 104.6, 0), (0, 99, 0), (5.2, 104.6, 0), (6, 110, 0)], 1.15, "red", sides=7, up=(0, 0, 1)) + m.tube((-7, 110, 0), (7, 110, 0), 1.5, "red", segments=9)
    head = loft(rope([(-21, .5, 0), (-15, 4.4, 0), (-7, 7.4, 0), (0, 8.2, 0), (7, 7.6, 0), (15, 5.0, 0), (20, 2.0, 0)], [(.35, .35), (1.4, 1.4), (2.1, 2.1), (3.2, 2.8), (2.2, 2.0), (2.7, 1.2), (3.4, .4)], 10, up=(0, 0, 1)), "charcoal")
    pick = head + loft(rope([(0, 4.6, 0), (0, 11, 0), (0, 40, 0), (0, 94, 0)], [(2.3, 2.7), (2.0, 2.4), (1.6, 1.9), (1.7, 1.9)], 10, up=(1, 0, 0)), "wood")
    rake = m.tube((0, 6, 0), (0, 142, 0), 1.45, "wood", segments=10) + m.tube((0, 4, 0), (0, 14, 0), 1.9, "tank_green", segments=10)
    rake += m.path_tube([(-15.6, 3.6, 0), (15.6, 3.6, 0)], 1.1, "tank_green", sides=6)
    for i in range(10):                                       # teeth, bent forward and down
        x = -14.8 + 29.6 * i / 9
        rake += m.path_tube([(x, 3.6, .2), (x, 3.0, 3.4), (x, 1.2, 5.8), (x, -1.4, 6.9)], .55, "tank_green", sides=5, up=(1, 0, 0))
    hoe = m.tube((0, 8, 0), (0, 132, 0), 1.5, "wood", segments=10) + m.tube((0, 6, 0), (0, 15, 0), 2.1, "steel", segments=10)
    hoe += m.path_tube([(0, 8, 0), (0, 5.6, 1.6), (0, 5.4, 4.6)], 1.2, "steel", sides=8, up=(1, 0, 0))
    hoe += m.move(m.rotate(m.prism([(-5.0, 7.0), (5.0, 7.0), (7.4, -4.0), (-7.4, -4.0)], -.35, .35, "steel"), "x", -16), 0, 2.6, 4.6)
    t.add(lean(spade, -44), lean(pick, -13), lean(rake, 24, 10.6), lean(hoe, 49, 11.0))
    return metres(t)


def grass_broom():
    """A grass hand broom: one thick, soft bundle, sewn flat at the waist, its handle bound tight."""
    t = cm("gear_broom_grass_a", 40)
    rnd, n = random.Random(5), 32
    wob = [rnd.uniform(-1, 1) for _ in range(n)]
    ends = [rnd.uniform(0, 3.6) for _ in range(n)]

    def ring(y, r, rough, up=0.0):
        return [((r * (1 + rough * ((-1) ** k * .6 + wob[k] * .5))) * math.sin(math.tau * k / n), y + up * ends[k], (r * (1 + rough * ((-1) ** k * .6 + wob[k] * .5))) * math.cos(math.tau * k / n)) for k in range(n)]
    rows = [ring(4.4, 4.0, .10), ring(0, 7.6, .13, 1), ring(6, 7.7, .13, .5), ring(16, 6.6, .12), ring(27, 4.9, .10), ring(36, 3.3, .07), ring(41, 2.5, .03), ring(43, 2.4, .02)]
    t.add(loft(rows, "thatch", colour=lambda i, k: "bark" if i == 0 and k % 5 == 0 else ("sand" if (k * 7) % 11 in (0, 4) and i else None), tone=lambda i, k: -.22 if i == 0 else (.06 if k % 2 else -.08) + .03 * wob[k], caps=("bark", "thatch")))
    for i in range(16):                                       # loose strands over it
        a = i * 2.4
        c, s, k = math.sin(a), math.cos(a), rnd.uniform(.96, 1.10)
        t.add(m.path_tube([(3.2 * c, 36.4, 3.2 * s), (5.0 * c * k, 26, 5.0 * s * k), (7.4 * c * k, 10, 7.4 * s * k), (8.2 * c * k, rnd.uniform(.3, 4), 8.2 * s * k)], .24, ("thatch", "sand", "thatch", "wood")[i % 4], sides=3))
    bound = [(0, 39.5)]
    for i in range(19):                                       # the binding, turn over turn
        y = 39.6 + 1.5 * i
        r = 2.72 - .28 * (i / 18) + (.35 if i < 2 else 0)
        bound += [(r - .16, y), (r + .16, y + .75)]
    bound += [(2.2, 68.2), (1.4, 69.0), (0, 69.2)]
    band = {1: "red", 2: "blue", 3: "red", 9: "yellow", 15: "blue", 16: "red"}
    t.add(m.lathe(bound, 9, "wood", exact=True, colours=["wood"] + [band.get(i // 2, "wood" if (i // 2) % 2 else "bark") for i in range(len(bound) - 2)]))
    for y, r, sw in ((30.4, 4.55, "red"), (32.4, 4.25, "blue")):                                        # two rows of stitching
        t.add(m.lathe([(r - .6, y - .5), (r + .16, y - .5), (r + .26, y), (r + .16, y + .5), (r - .6, y + .5), (r - .6, y - .5)], 12, sw, exact=True))
    return metres(t)


def washing_line():
    t = cm("gear_washing_line_a", 45, .5)
    for x in (-170, 170):
        t.add(m.tube((x, 0, 0), (x, 192, 0), 3.4, "galv", segments=7), m.box(x - 2.5, x + 2.5, 186, 191, -44, 44, "galv"))
    for z in (-38, 0, 38):
        t.add(m.path_tube([(-170, 190, z), (0, 184, z), (170, 190, z)], .5, "charcoal", sides=4))
    cloth = lambda x, z, pts, sw, lean=6, **kw: t.add(m.move(m.rotate(m.prism(pts, -1.2, 1.2, sw, **kw), "x", lean), x, 185, z))
    cloth(-118, 38, [(-22, 0), (-32, -8), (-27, -22), (-20, -18), (-20, -62), (20, -62), (20, -18), (27, -22), (32, -8), (22, 0)], "red")
    cloth(-52, 38, [(-16, 0), (-18, -84), (-4, -84), (0, -30), (4, -84), (18, -84), (16, 0)], "navy", 3)
    cloth(32, 38, [(-46, 0), (-46, -96), (46, -96), (46, 0)], "sky", 9)
    cloth(124, 38, [(-18, 0), (-28, -64), (28, -64), (18, 0)], "yellow", 5)
    cloth(-96, -38, [(-40, 0), (-40, -70), (40, -70), (40, 0)], "sign_white", 5)
    cloth(4, -38, [(-12, 0), (-10, -30), (10, -30), (12, 0)], "lime", 8)
    cloth(38, -38, [(-12, 0), (-10, -30), (10, -30), (12, 0)], "pink", 4)
    cloth(108, -38, [(-22, 0), (-32, -8), (-27, -22), (-20, -18), (-20, -58), (20, -58), (20, -18), (27, -22), (32, -8), (22, 0)], "teal", 7)
    for x, z in ((-138, 38), (-98, 38), (-64, 38), (-40, 38), (-10, 38), (74, 38), (110, 38), (138, 38), (-132, -38), (-60, -38), (-5, -38), (13, -38), (29, -38), (47, -38), (90, -38), (126, -38)):
        t.add(m.box(x - 1, x + 1, 181, 190, z - 2.4, z + 2.4, "wood"))
    return metres(t)


def socket():
    t = cm("gear_socket_wall_a", 40)
    face = [(x + 2.0, y + 6.35, r * 1.35) for x, y, r in ((0, 1.62, .46), (-1.4, -1.05, .37), (1.4, -1.05, .37))]
    t.add(drilled(_soft(-7.5, 0, 7.5, 12, .8), [(x, y, r + .10) for x, y, r in face], -1.2, 0, .85, "sign_white", tone=-.05))
    t.add(drilled(_soft(-2.6, 2.0, 6.6, 10.6, 1.0), face, -.4, .75, .95, "sign_white"))                 # three round holes, the big one on top
    t.add(drilled(_soft(-6.4, 3.2, -3.4, 9.2, .5), [], -.4, .55, 0, "sign_white"))                      # the switch, on
    t.add(m.move(m.rotate(m.prism(_soft(-1.05, -2.1, 1.05, 2.1, .3), -.5, .55, "sign_white", bevel=.12, paint_hi=dict(regions=[("red", [m.rect(-.55, .75, .55, 1.45)])])), "x", 9), -4.9, 6.2, .75))
    p = on_ground(m.rotate(m.rotate(plug(), "z", -84), "y", 24))
    t.add(m.move(p, 12.7, 0, 3.6))
    y, a = 2.3, math.radians(24)
    end = m.add((12.7, y + .0, 3.6), (-4.3 * math.cos(a) - 1.6 * math.sin(a), 0, 4.3 * math.sin(a) - 1.6 * math.cos(a)))
    t.add(cord([(end[0] + .8, end[1] + .15, end[2] - .3), (end[0] - .6, end[1] - .35, end[2] + .3), (5.6, .55, 6.0), (1.0, .4, 8.2), (-4.4, .4, 7.4), (-7.0, .4, 4.6), (-10.2, .4, 5.6)], .40, "black", 4, 7))
    return metres(t)


def enamel():
    t = cm("gear_enamel_mug_plate_a", 60)
    t.add(m.lathe([(0, 0), (8.6, 0), (12.6, 2.6), (13.4, 2.8), (13.4, 3.6), (12.2, 3.6), (8.4, 1.6), (0, 1.6)], 20, "sign_white", colours=["sign_white", "sign_white", "blue", "blue", "blue", "sign_white", "sign_white"]))
    t.add(m.lathe([(0, 1.6), (4.2, 1.6), (4.4, 9.6), (4.4, 10.8), (3.5, 10.8), (3.4, 8.2), (0, 8.2)], 14, "sign_white", at=(-2, 0, -1), colours=["sign_white", "sign_white", "blue", "blue", "wood_dark", "wood_dark"]))
    t.add(m.path_tube([(1.9, 7.0, -1), (3.6, 8.6, -1), (5.4, 8.8, -1), (5.8, 5.6, -1), (4.8, 3.8, -1), (2.0, 3.8, -1)], .55, "blue", sides=5, up=(0, 0, 1)))
    t.add(m.path_tube([(5.2, 2.6, 5.5), (10.6, 4.4, 5.6), (17, 4.9, 5.8)], .42, "steel", sides=5), m.blob((3.8, 2.4, 5.4), (2.4, .7, 1.6), "steel", subdiv=1, smooth=True))
    return metres(t)


def mortar():
    t = cm("gear_mortar_grain_a", 48, .18)
    # A turned hardwood mortar with a worn rim and two incised bands.
    profile = [(0, 0), (13, 0), (14.5, 1), (14.5, 3), (11, 8), (8.6, 14), (9, 18),
               (12, 24), (15, 30), (15.5, 33), (15, 34), (16, 35), (16.5, 41),
               (15.9, 42), (16.6, 43), (17, 48), (16, 50), (13.3, 50), (12.6, 49),
               (11, 34), (8, 29), (0, 28)]
    t.add(m.lathe(profile, 24, "wood", colours=["wood_dark" if i in (0, 1, 2, 9, 10, 12, 13, 18, 19, 20)
                                               else "wood" for i in range(len(profile)-1)]))
    t.add(m.lathe([(0, 30), (10, 30), (12.5, 43.5), (0, 44.5)], 20, "sand", exact=True))
    for i, (x, z) in enumerate(m.ngon(0, 0, 8.9, 16, 8) + m.ngon(0, 0, 6, 9)):
        t.add(m.blob((x, 44, z), (1.35, 1.35, 1.9), "cream" if i%3 else "bread",
                     subdiv=0, jitter=.08, seed=i))
    pestle = m.lathe([(0, 0), (4, 0), (5, 4), (4.4, 10), (3, 23), (2.5, 45),
                      (3.5, 63), (4.1, 72), (3.8, 75), (2.7, 76), (0, 76.4)],
                     16, "wood", exact=True, colours=["wood_dark"]*3 + ["wood"]*4 + ["wood_dark"])
    t.add(m.move(m.rotate(pestle, "z", -10), -1, 38.6, 0))
    return metres(t)


def grass_mat():
    """A sleeping mat of grass stalks sewn side by side, half unrolled."""
    t = cm("gear_mat_grass_a", 40)
    zs = (-45, -43.6, -42.6, -25.4, -23.8, -.8, .8, 23.8, 25.4, 42.6, 43.6, 45)                       # the rows of stitching lie between
    sewn = {1: "maroon", 3: "red", 5: "tank_green", 7: "red", 9: "maroon"}
    half, R, cx = .55, 11.5, 62
    path = [(-92 + (cx + 92) * i / 34, half, 0, 1) for i in range(34)]
    turns, steps = 3.0, 38
    for i in range(steps + 1):
        a = math.tau * turns * i / steps
        r = R - 1.95 * turns * i / steps
        path.append((cx + r * math.sin(a), half + R - r * math.cos(a), -math.sin(a), math.cos(a)))
    k = len(zs)
    rows = [[(x + nx * half, y + ny * half, z) for z in zs] + [(x - nx * half, y - ny * half, z) for z in zs[::-1]] for x, y, nx, ny in path]
    side = lambda j: sewn.get(j) if j < k - 1 else (sewn.get(2 * k - 2 - j) if k <= j < 2 * k - 1 else None)
    rnd = random.Random(3)
    straw = [(-1) ** i * .05 + rnd.uniform(-.03, .03) for i in range(len(path))]
    t.add(loft(rows, "thatch", colour=lambda i, j: side(j), tone=lambda i, j: straw[i] if not side(j) else (.05 if i % 2 else -.05), smooth=False))
    return metres(t)


def bed():
    t = cm("gear_bed_raised_a", 50, .5)
    for x in (-62, 62):
        for z in (-86, 86):
            for i in range(3):
                w, d = (7, 11) if i == 1 else (11, 7)
                t.add(m.box(x-w, x+w, i*7.5, i*7.5+7.5, z-d, z+d, "brick", .56, tone=.06*(i-1)))
            t.add(m.box(x-3.8, x+3.8, 22.4, 49, z-3.8, z+3.8, "wood_dark", .65))
        t.add(m.box(x-4, x+4, 46, 137, -101, -93, "wood_dark", 1))
    for x in range(-50, 51, 10):
        t.add(m.box(x-3, x+3, 79, 132, -99, -94, "wood", .7))
    t.add(m.box(-69, 69, 128, 138, -101, -93, "wood_dark", 1.5),
          m.box(-66, 66, 72, 84, -100, -93, "wood_dark", 1),
          m.box(-69, 69, 46, 66, -95, 95, "wood", 1.5),
          m.box(-68, 68, 65, 88, -94, 94, "sign_white", 4))
    # Stripes continue over the sides of the blanket, including its rolled hem.
    for a, b, sw in [(-57, -33, "cream"), (-33, 44, "teal"), (44, 48, "cream"),
                     (48, 54, "teal"), (54, 64, "yellow"), (64, 70, "teal"),
                     (70, 74, "cream"), (74, 97, "teal")]:
        w, h = (74.4, 95) if a == -57 else (72, 92)
        profile = [(-w, 61), (-w, h-7), (7-w, h), (w-7, h), (w, h-7), (w, 61)]
        t.add(m.prism(profile, a, b, sw, bevel=1.5 if sw == "cream" and a < 0 else .64))
    for x in (-33, 33):
        pillow = m.box(-30, 30, -10, 10, -16, 16, "cream", 7)
        t.add(m.move(m.rotate(pillow, "x", 16), x, 96, -75))
    return metres(t)


def wardrobe():
    t = cm("gear_wardrobe_a", 45, .4)
    t.add(m.box(-60, 60, 8, 186, -28, 27, "wood"), m.box(-63, 63, 186, 192, -30, 32, "wood_dark", bevel=1), m.box(-58, 58, 0, 8, -26, 25, "wood_dark"))
    for x0, x1 in ((-57, -1.2), (1.2, 57)):
        t.add(m.box(x0, x1, 46, 182, 26, 30, "wood", bevel=1.2), m.box(x0 + 9, x1 - 9, 56, 172, 29, 32.4, "wood_dark", bevel=1))
        t.add(m.box(x0, x1, 12, 43, 26, 30, "wood", bevel=1.2))
        t.add(m.tube(((x0 + x1) / 2, 27.5, 29), ((x0 + x1) / 2, 27.5, 33.6), 2.3, "lamp_amber", segments=7))
    for x in (-5, 5):
        t.add(m.path_tube([(x, 106, 29), (x, 107, 35), (x, 123, 35), (x, 124, 29)],
                          1.28, "lamp_amber", 8))
    for s in (-1, 1):
        x = s*29
        t.add(m.frame(x-16, x+16, 60, 168, 31, 34, 3, "wood"),
              m.frame(x-23, x+23, 22, 172, -29, -27, 3, "wood_dark"))
        for y in (60, 153):
            t.add(m.box(s*57-1.5, s*57+1.5, y, y+12, 26, 31, "ochre"))
    for i, (sw, w, h) in enumerate((("blue", 34, 17), ("maroon", 28, 13))):
        y = 192 + i*17
        case = m.box(-w, w, 0, h, -22, 22, sw, bevel=2)
        case += m.box(-w-.4, w+.4, h*.55, h*.55+1.6, -22.5, 22.5, "wood_dark", .62)
        case += m.path_tube([(-6, 6, 21), (-5, 6, 26), (5, 6, 26), (6, 6, 21)], 1.1, "charcoal", 8)
        for x in (-w*.65, w*.65):
            case += m.box(x-2.2, x+2.2, h*.4, h*.8, 22, 24, "ochre", .44)
        t.add(m.move(m.rotate(case, "y", -8 if i else 0), -10+9*i, y, 0))
    return metres(t)


def sofa():
    t = cm("gear_sofa_a", 55, .4)
    t.add(m.box(-96, 96, 10, 34, -40, 40, "maroon", bevel=3), m.box(-96, 96, 28, 84, -46, -24, "maroon", bevel=5))
    for s in (-1, 1):
        t.add(m.box(min(s * 78, s * 101), max(s * 78, s * 101), 10, 60, -44, 43, "maroon", bevel=5))
        for z in (-36, 34):
            t.add(m.tube((s * 90, 0, z), (s * 90, 12, z), 2.6, "wood_dark", segments=6, r1=3.6))
    for x in (-51, 0, 51):
        t.add(m.box(x - 25, x + 25, 32, 47, -26, 42, "seat", bevel=4), m.box(x - 25, x + 25, 45, 80, -28, -13, "seat", bevel=4))
    for x, a, sw in ((-60, 14, "yellow"), (58, -12, "teal")):
        t.add(m.move(m.rotate(m.rotate(m.box(-18, 18, -18, 18, -5, 5, sw, bevel=4), "x", -20), "y", a), x, 64, -3))
    for x in (-51, 0, 51):                                    # crochet covers over the back
        t.add(m.move(m.prism([(-14, 21), (14, 21), (14, 8), (0, -3), (-14, 8)], 0, 2.4, "cream"), x, 62, -13))
    return metres(t)


def tv_unit():
    t = cm("gear_tv_unit_a", 45, .4)
    t.add(m.box(-90, 90, 5, 48, -22, 22, "wood_dark"), m.box(-93, 93, 48, 52, -24, 25, "wood"), m.box(-86, 86, 0, 5, -20, 18, "black"))
    for x0, x1 in ((-88, -46), (46, 88)):
        t.add(m.box(x0, x1, 8, 45, 21, 25, "wood", bevel=1), m.tube(((x0 + x1) / 2, 34, 24), ((x0 + x1) / 2, 34, 28), 1.8, "steel", segments=6))
    t.add(m.box(-44, 44, 24, 27, 20, 24.6, "wood"), m.box(-22, 22, 27, 34, 8, 25.4, "charcoal"), m.box(-10, -6, 29, 32, 25, 27.8, "lamp_green"))
    t.add(m.box(-56, 56, 58, 122, -6, 0, "black", bevel=1.2), m.box(-26, 26, 52, 54.6, -11, 9, "black"), m.box(-6, 6, 53, 66, -8, -4, "black"))
    scene = [("tank_green", [m.rect(4, 4, 104, 22)]), ("lamp_amber", [m.ngon(82, 44, 8, 10)]), ("leaf_dark", [[(4, 22), (30, 40), (58, 22)]])]
    t.add(m.move(m.prism(m.rect(0, 0, 108, 60), 0, 2.6, "sky", paint_hi=dict(regions=scene)), -54, 60, 0))
    for x, sw in ((-76, "red"), (76, "yellow")):              # a vase with flowers, a photo frame without a face
        if x < 0:
            t.add(m.lathe([(0, 52), (5, 52), (7, 58), (3.4, 66), (4.4, 70), (0, 70)], 10, "teal", at=(x, 0, 2)))
            for i in range(5):
                a = i * 1.26
                t.add(m.tube((x, 68, 2), (x + 7 * math.cos(a), 84 + i, 2 + 6 * math.sin(a)), .5, "leaf", segments=3), m.blob((x + 7 * math.cos(a), 85 + i, 2 + 6 * math.sin(a)), (3.2, 2.8, 3.2), ("red", "pink", "yellow")[i % 3], subdiv=0))
        else:
            t.add(m.move(m.rotate(m.box(-9, 9, 0, 24, -1, 1.6, "lamp_amber") + m.prism(m.rect(-6.4, 3, 6.4, 21), 1.4, 4.0, "sky"), "x", -8), x, 52, 0))
    return metres(t)


def fridge():
    t = cm("gear_fridge_a", 45, .4)
    t.add(m.box(-30, 30, 4, 158, -30, 24, "sign_white", bevel=1.6), m.box(-28, 28, 0, 5, -28, 20, "charcoal"))
    dot = lambda x, y, sw, r=2.6: (sw, [m.ngon(x, y, r, 10)])
    note = [("cream", [m.rect(-6, 68, 16, 97)]), ("sky", [m.rect(-4, 84, 14, 95)]), ("red", [[(-1, 82), (11, 82), (5, 89)]]), ("ochre", [m.rect(0, 74, 10, 82)]), ("leaf", [m.rect(-4, 70.5, 14, 74)]), dot(5, 95.4, "blue", 1.5)]      # a child's drawing
    t.add(m.prism(m.rect(-29.4, 6, 29.4, 106), 24.6, 30, "sign_white", bevel=1.6, paint_hi=dict(regions=note)))
    t.add(m.prism(m.rect(-29.4, 109, 29.4, 157), 24.6, 30, "sign_white", bevel=1.6, paint_hi=dict(regions=[dot(4, 137, "red"), dot(13, 129, "yellow"), dot(4, 122, "blue"), dot(18, 143, "lamp_green"), ("yellow", [m.rect(9, 112.6, 20, 121)]), dot(14.5, 119.4, "red", 1.0)])))
    t.add(m.box(-27.5, 27.5, 105, 110, 20, 27, "charcoal"))
    for y0, y1 in ((66, 98), (116, 140)):
        t.add(m.path_tube([(-24, y0, 29), (-24, y0 + 2, 33.4), (-24, y1 - 2, 33.4), (-24, y1, 29)], 1.2, "steel", sides=7, up=(1, 0, 0)))
    pipe, x = [], 23                                          # behind: the cooling pipe up and down its grid
    for i in range(12):
        y = 148 - i * 9
        pipe += [(x * (-1) ** i, y, -31.6), (x * (-1) ** (i + 1), y, -31.6)]
    t.add(m.path_tube([(x, 151, -29.6)] + pipe + [(x, 36, -31.6), (12, 24, -29)], .75, "black", sides=6, up=(0, 0, 1)))
    for i in range(11):
        q = -21 + 42 * i / 10
        t.add(m.tube((q, 45, -31.0), (q, 152, -31.0), .32, "charcoal", segments=4))
    for s in (-1, 1):
        for y in (46, 98, 151):
            t.add(m.box(s * 21 - 1.4, s * 21 + 1.4, y - 1.4, y + 1.4, -31.4, -29.4, "charcoal"))
    t.add(m.box(-25, 25, 6, 30, -30.9, -29.4, "charcoal", bevel=.4))                                     # the open bay with the motor in it
    motor = m.lathe([(0, -9), (3.4, -9), (6.4, -6.4), (7.2, -2), (7.2, 2), (6.4, 6.4), (3.4, 9), (0, 9)], 14, "black", axis="y")
    for f in motor:
        f.pts = [(p[0], p[1], p[2] * .42) for p in f.pts]
    t.add(m.move(motor, 9, 17, -31.2), m.box(-19, -9, 10, 20, -33, -30.4, "galv", bevel=.6))
    p = m.move(m.rotate(m.rotate(plug(), "x", 0), "y", 90), -15, 66, -31.9)                             # the plug hangs from its cord, tied to the grid
    t.add(p, cord([(-14, 15, -32.8), (-17, 26, -33.4), (-24, 40, -32.9), (-23, 54, -32.8), (-18.6, 57.6, -32.6), (-16.8, 59.6, -32), (-16.6, 61.6, -31.9)], .5, "black", 4, 6))
    t.add(m.lathe([(0, 158), (5, 158), (11, 161), (14, 166), (12.9, 166), (10, 162.4), (0, 160)], 18, "wood", at=(6, 0, 0)))              # a bowl of fruit on top
    for i, (x, z, sw) in enumerate(((2, 3, "orange"), (9, 4, "red"), (6, -4, "lime"), (12, -3, "yellow"))):
        t.add(m.blob((x, 164.4, z), (4, 4, 4), sw, subdiv=1, smooth=True))
    return metres(t)


def table_set():
    t = cm("gear_table_kitchen_a", 50, .4)
    t.add(m.box(-60, 60, 72, 76, -40, 40, "cream", bevel=1), m.box(-55, 55, 62, 72.4, -35, 35, "steel"))
    t.add(four_legs(52, 32, 64, 2.2, "steel", 3))
    for x, z, turn, sw in ((0, 58, 180, "red"), (0, -58, 0, "red"), (-80, 0, 90, "red"), (80, 0, -90, "red")):
        c = m.box(-20, 20, 43, 48, -19, 19, sw, bevel=1.4) + m.move(m.rotate(m.box(-19, 19, 0, 24, -2, 2, sw, bevel=1.2), "x", -9), 0, 64, -21)
        for s in (-1, 1):
            c += m.tube((s * 17, 0, 17), (s * 16, 44, 15), 1.3, "steel", segments=5) + m.path_tube([(s * 17, 0, -23), (s * 16, 44, -18), (s * 16, 65.5, -21.2)], 1.3, "steel", sides=5, up=(1, 0, 0))
        t.add(m.move(m.rotate(c, "y", turn), x, 0, z))
    t.add(m.lathe([(0, 76), (8, 76), (11, 83), (9.8, 83), (0, 79)], 12, "blue", at=(0, 0, 0)))
    for i in range(3):
        t.add(m.blob((3.6 * math.cos(i * 2.1), 83, 3.6 * math.sin(i * 2.1)), (3.6, 3.4, 3.6), ("orange", "lime", "red")[i], subdiv=1, smooth=True))
    return metres(t)


def phone():
    """A phone leaning on its charger, the cable plugged in."""
    t = cm("gear_phone_charger_a", 45)
    tiles = [("sign_white", [m.rect(-2.7, 5.0, 2.7, 5.9)])]
    for i in range(12):                                       # plain coloured squares, no signs
        x, y = -2.55 + (i % 4) * 1.4, 1.9 - (i // 4) * 1.6
        tiles.append((("orange", "lamp_green", "red", "yellow", "purple", "sign_white", "teal", "orange", "lamp_green", "pink", "yellow", "navy")[i], [m.rect(x, y, x + .9, y + .9)]))
    tiles.append(("sign_white", [m.rect(-1.1, -6.5, 1.1, -6.25)]))
    tiles = [("sky", [_soft(-3.35, -7.1, 3.35, 7.1, .5)])] + tiles
    body = m.prism(_soft(-3.8, -7.9, 3.8, 7.9, .9), 0, .95, "black", bevel=.22, paint_hi=dict(regions=tiles))
    body += m.prism(_soft(1.0, 4.4, 3.0, 7.0, .4), -.28, .2, "charcoal", bevel=.08) + m.tube((-.9, -7.75, .47), (-.9 + .9, -7.75, .47), .22, "charcoal", segments=6)
    body += m.box(-.55, .55, -9.3, -7.7, .18, .76, "sign_white", bevel=.12)                             # the cable's plug
    body = m.rotate(body, "x", -61)                           # standing at a slant, the screen to the front
    base = min(p[1] for f in body for p in f.pts)
    ends = m.rotate([m.Face([(0, -9.2, .47), (1, -9.2, .47), (0, -8.2, .47)], "black", 0, "main", False, 0)], "x", -61)[0].pts[0]
    t.add(m.move(body, 0, -base, 0))
    z0 = -.6                                                  # the brick: its three pins point to the side
    brick = m.prism(_soft(-2.6, -2.4, 2.6, 2.6, .8), -5.4, 0, "sign_white", bevel=.35) + pins(1.8)
    t.add(m.move(on_ground(m.rotate(brick, "y", 90)), 6.6, 0, -3.6))
    y1 = ends[1] - base
    t.add(cord([(0, y1 + .02, ends[2]), (-.3, .35, ends[2] + 1.0), (-2.6, .3, 11.4), (-7.0, .3, 9.4), (-9.0, .3, 2.0), (-7.0, .3, -6.4), (-2.6, .5, -7.6), (.2, 1.6, -4.4), (1.6, 1.9, -3.8)], .26, "sign_white", 4, 6))
    return metres(t)


def drilled(outline, holes, z0, z1, deep, sw, inner="black", tone=0.0):
    """A plate facing +z with real round holes in it: holes = (x, y, r). One closed solid."""
    part, faces, rings = m.new_part(), [], [m.ngon(x, y, r, 12) for x, y, r in holes]
    rings = [r if m._area2(r) > 0 else r[::-1] for r in rings]
    line = outline if m._area2(outline) > 0 else outline[::-1]
    put = lambda pts, c, smooth=False: faces.append(m.Face([tuple(p) for p in pts], c, tone if c == sw else 0.0, "main", smooth, part))
    for tri, c in m.paint_triangles(line, sw, [(inner, [r]) for r in rings]):
        if c != inner:
            put([(x, y, z1) for x, y in tri], sw)
    put([(x, y, z0) for x, y in line[::-1]], sw)
    for a, b in zip(line, line[1:] + line[:1]):
        put([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], sw)
    for r in rings:
        put([(x, y, z1 - deep) for x, y in r], inner)
        for a, b in zip(r, r[1:] + r[:1]):
            put([(*a, z1), (*b, z1), (*b, z1 - deep), (*a, z1 - deep)], inner, True)
    return faces


def cord(points, r=.34, sw="black", steps=4, sides=6):
    """A bendy cable through the points."""
    out, P = [], [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(steps):
            q = k / steps
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * q + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * q * q + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * q ** 3) for j in range(3)))
    return m.path_tube(out + [points[-1]], r, sw, sides=sides)


PINS = ((0, 1.55, .46), (-1.27, -.95, .37), (1.27, -.95, .37))     # the big earth pin on top


def pins(long=1.9):
    out = []
    for x, y, r in PINS:
        n = long * (1.12 if r > .4 else 1)
        out += m.lathe([(0, -.3), (r, -.3), (r, n - .22), (r * .6, n), (0, n)], 8, "steel", at=(x, y, 0), axis="z")
    return out


def plug(sw="black"):
    """The South African plug: three round pins towards +z, the cord out at the bottom, at (0, -4.6, -1.6)."""
    def ring(z, k, n=18):
        out = []
        for i in range(n):
            a = math.tau * i / n
            r = 2.75 * k * (1 + .13 * math.cos(3 * (a - math.pi / 2)))
            out.append((r * math.cos(a), .1 + r * math.sin(a), z))
        return out
    body = loft([ring(-3.3, .66), ring(-3.0, .80), ring(-2.1, .84), ring(-1.3, .90), ring(-.9, 1.0), ring(-.25, 1.0), ring(0, .94)], sw)
    neck = m.lathe([(0, 0), (.95, 0), (.85, .9), (.72, 1.0), (.72, 1.3), (.6, 1.4), (.6, 1.7), (.5, 1.8), (.45, 2.5), (0, 2.5)], 8, sw)
    return body + m.move(m.rotate(neck, "x", 180), 0, -2.1, -1.6) + pins()


def _outline(y, w, d, p=5.0, n=32):
    out = []
    for i in range(n):
        a = math.tau * (i + .5) / n
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        out.append((w * q * c, y, d * q * s))
    return out


def _flat_meat(c, w, turn, seed):
    """A chop lying on the grid."""
    out = chunk((0, 0, 0), (w, 1.35, w * .68), "meat", seed=seed, sub=1, square=2.8, rough=.04)
    out = paint(out, [("cream", lambda x, y, z: z - w * .50 + .3 * np.sin(x)), ("wood_dark", lambda x, y, z: np.minimum(.30 - abs(((x * .8 + z * .6) % 3.4) - 1.7), y - .3))])
    return m.move(m.rotate(out, "y", turn), c[0], c[1] + 1.15, c[2])


def _soft(x0, y0, x1, y1, r, n=4):
    """A rectangle with round corners."""
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


THINGS = {
    "gear_stove_paraffin_a": paraffin_stove, "gear_lamp_paraffin_a": paraffin_lamp, "gear_stove_twoplate_a": two_plate, "gear_stove_coal_a": coal_stove,
    "gear_cooker_gas_a": gas_cooker, "gear_braai_round_a": pan_braai, "gear_braai_disc_a": disc_braai, "gear_bath_zinc_a": zinc_bath,
    "gear_basin_bucket_a": basin_bucket, "gear_drum_water_a": water_drum, "gear_wheelbarrow_a": wheelbarrow, "gear_tools_garden_a": tools,
    "gear_broom_grass_a": grass_broom, "gear_washing_line_a": washing_line, "gear_socket_wall_a": socket, "gear_enamel_mug_plate_a": enamel,
    "gear_mortar_grain_a": mortar, "gear_mat_grass_a": grass_mat, "gear_bed_raised_a": bed, "gear_wardrobe_a": wardrobe, "gear_sofa_a": sofa,
    "gear_tv_unit_a": tv_unit, "gear_fridge_a": fridge, "gear_table_kitchen_a": table_set, "gear_phone_charger_a": phone,
}
