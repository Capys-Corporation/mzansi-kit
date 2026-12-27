"""Young animals, more of the bush and the town, in centimetres, facing +z. A young one is not a small grown one: its head
is bigger, its legs are longer and its joints are thicker."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.animals import coat, ears, eyes, feather, feathers, feet, hooves, legs, locks, near, nostrils, paw, seam, tube, twin
from things.common import cm, metres
from things.plants import limb
from things.veld import slim, spike
from things.wild import _buck, _spots, four, nails


def impala():
    """A ram: three coats in layers, a lyre of ringed horns, black lines down the rump and black tufts above the hind hooves."""
    k = 1.08

    def paint(k):
        flank = lambda x, y, z: np.minimum((69.5 + .0040 * (z / k) ** 2) * k - y, y - 40 * k)
        belly = lambda x, y, z: np.minimum(np.minimum((57.4 + .0030 * (z / k) ** 2) * k - y, y - 45 * k - np.maximum(0, np.abs(z) - 15 * k)), 27 * k - np.abs(z))
        inner = lambda x, y, z: np.minimum(4.6 * k - np.abs(x), 54 * k - y)
        rump = lambda x, y, z: np.minimum(np.minimum(2.9 * k - np.abs(x), -31 * k - z), y - 56 * k)
        lines = lambda x, y, z: np.minimum(np.minimum(.95 * k - np.abs(np.abs(x) - (4.6 * k + (78 * k - y) * .03)), -26 * k - z), np.minimum(y - 57 * k, 79 * k - y))
        throat = lambda x, y, z: np.minimum(np.minimum(3.0 * k - np.abs(x), 91 * k - y), np.minimum(y - 83 * k, z - 36 * k))
        lips = lambda x, y, z: np.minimum(np.minimum((z - 53.4 * k) * .8 - (y - 86 * k) * .9, 89.6 * k - y), y - 80 * k)
        brow = near([(2.9 * k, 101.4 * k, 45.6 * k, 1.9 * k, 1)])
        tuft = lambda x, y, z: np.minimum(np.minimum(17.6 * k - y, y - 9.4 * k), -31.4 * k - z)
        crown = near([(0, 104 * k, 40.6 * k, 3.2 * k)])
        return [("skin_warm", flank), ("sign_white", belly), ("sign_white", inner), ("sign_white", rump), ("black", lines), ("sign_white", throat), ("cream", lips),
                ("sign_white", brow), ("black", tuft), ("skin_deep", crown)]
    t, f = _buck("animal_impala_a", k, "skin_mid", paint, 4600, 1.02, thick=.92, neck=.92, leg=.92, shade=(.02, .02, .06))
    ring = lambda q, i: "charcoal" if q < .72 and int(q * 26) % 2 else "black"
    t.add(twin(tube([(2.0 * k, 99.6 * k, 38 * k), (3.8 * k, 107 * k, 34.5 * k), (9.2 * k, 116 * k, 28 * k), (13.2 * k, 126 * k, 24.4 * k), (12.0 * k, 137 * k, 25.4 * k), (9.4 * k, 145 * k, 29 * k)],
                    [2.0 * k, 1.8 * k, 1.5 * k, 1.15 * k, .8 * k, .2 * k], "black", 9, 6, colour=ring)))
    ears(t, [(3.8 * k, 99.4 * k, 35.6 * k), (8.8 * k, 104 * k, 33.8 * k), (12.6 * k, 109.8 * k, 34 * k)], 3.0 * k, "skin_mid", "cream", .32)
    t.add(tube([(0, 75 * k, -33 * k), (0, 73 * k, -40 * k), (0, 64 * k, -42.6 * k), (0, 53 * k, -41.6 * k), (0, 45 * k, -40.4 * k)], [1.9 * k, 1.6 * k, 1.5 * k, 1.8 * k, .4 * k], "sign_white", 8, colour=lambda q, i: "black" if i in (3, 4) and q < .8 else "sign_white"))
    return metres(t)


def elephant_calf():
    """A few months old: a domed head too big for it, wide ears, a round belly on short thick legs, and a trunk that only reaches its knees."""
    t = cm("animal_elephant_calf_a", 75, .5)
    f = Flesh()
    f.tube([(0, 60, -47), (0, 64, -38), (0, 63, -16), (0, 63, 6), (0, 69, 24), (0, 76, 34)], [(13, 15), (22, 24), (27, 30), (27, 30), (21, 25), (16, 21)], 8)
    f.ball((0, 90, 48), (22, 23, 20), 9)
    f.ball((8, 105, 49), (13, 12, 14.5), 8, both=True)                                # the high round forehead
    f.tube([(0, 88, 58), (0, 76, 69), (0, 63, 74), (0, 51, 75.4), (0, 42, 78), (0, 36.6, 84)], [(14.4, 15), (11, 11.6), (8.6, 9), (7.0, 7.2), (6.0, 6.1), (5.0, 5.0)], 5)
    f.ball((10, 78, 56), (8.4, 8, 9), 5, both=True)                                   # full cheeks
    f.ball((0, 69, 60), (6.4, 5.4, 9), 4)                                             # the lower lip
    for s, rows in ((1, [(27, 58, 13, 16), (29, 42, 12, 12.6), (30, 28, 10.8, 11), (30.6, 14, 10, 10.2), (31, 4, 11.4, 11.8)]),
                    (-1, [(24, 58, 13, 16), (21, 42, 12, 12.6), (18, 28, 10.8, 11), (15, 14, 10, 10.2), (14.6, 4, 11.4, 11.8)]),
                    (1, [(-31, 57, 14, 18), (-32, 42, 12.6, 14), (-34, 28, 10.8, 11.4), (-38, 14, 9.8, 10.2), (-37.6, 4, 11.2, 11.6)]),
                    (-1, [(-29, 57, 14, 18), (-27, 42, 12.6, 14), (-25, 28, 10.8, 11.4), (-27, 14, 9.8, 10.2), (-26, 4, 11.2, 11.6)])):
        f.tube([(s * 15.4, b, a) for a, b, _, _ in rows], [(c, d) for _, _, c, d in rows], 5.4)
    f.floor = 0

    def folds(x, y, z):                                       # wrinkles on the trunk, at the knees and behind the shoulder
        line = lambda d, w: np.exp(-(d / w) ** 2)
        trunk = np.clip((z - 62) / 6, 0, 1) * np.clip((80 - y) / 8, 0, 1)
        knees = line(np.minimum(np.abs(y - 28), np.abs(y - 23)), 1.3)
        body = (line(z - 13 - (y - 60) * .16, 2.4) + line(z + 21 + (y - 56) * .16, 2.4)) * (y > 42) * np.clip(np.abs(x) / 15, 0, 1)
        return -.10 * trunk * np.maximum(0, np.sin(y * .9 - z * .5)) - .08 * knees - .07 * body - .07 * np.clip((18 - y) / 18, 0, 1) + .02 * np.sin(x * .3 + z * .2) * np.sin(y * .33 - z * .12) + .06 * np.clip((y - 88) / 20, 0, 1)
    t.add(f.skin("ash", [], cell=1.9, faces=3450, shade=folds))
    g = Flesh()
    for c, r in (((35, 93, 38), (16, 16.4, 2.1)), ((33, 76, 39), (14, 16, 2.1)), ((28, 61, 41), (7.8, 12, 2.1)), ((23, 88, 44), (9, 15, 3.0))):
        g.ball(c, r, 4.8)
    g.tube([(21, 104, 43), (33, 109, 39), (46, 104, 36), (51.4, 93, 36)], [(2.1, 2.9), (2.1, 2.9), (1.8, 2.5), (1.4, 1.8)], 1.8)
    inner = lambda x, y, z: np.minimum(z - (38.4 + (34 - x) * .14), 13.6 - np.sqrt(((x - 33) * .95) ** 2 + ((y - 82) * .62) ** 2))
    side = g.skin("ash", [], cell=1.6, faces=640, shade=lambda x, y, z: -.14 * np.clip(inner(x, y, z) / 4, 0, 1) - .07 * np.maximum(0, np.sin(np.arctan2(y - 94, x - 19) * 8)) * np.clip((np.hypot(x - 19, y - 94) - 11) / 9, 0, 1))
    t.add(twin(m.rotate(side, "y", 24, about=(20, 90, 44))))
    eyes(t, f, 20, 91, 60, 2.6, lid="ash")
    seam(t, f, [(0, 66, 67), (5, 67, 66), (11, 71.4, 63), (15, 77, 58)], .55, "charcoal", both=True)
    (_, y, z), n = f.on(0, 38, 92)
    t.add(twin(m.blob((1.5, y, z - .1), (.95, 1.05, .7), "charcoal", subdiv=1, smooth=True)))
    for x, z in ((15.4, 31), (-15.4, 14.6), (15.4, -37.6), (-15.4, -26)):
        for a in (-52, -18, 18, 52):
            q = math.radians(a)
            (b, c, d), n = f.on(x + 14 * math.sin(q), 2.8, z + 14 * math.cos(q), .3)
            t.add(m.blob((b - n[0] * .4, 2.8, d - n[2] * .4), (2.5, 2.8, 1.4), "cream", subdiv=1, smooth=True))
    rnd, roots = random.Random(5), []
    for i in range(30):                                       # thin baby hair on the crown and down the neck
        u, q = math.sqrt((i + .5) / 30), i * 2.4
        roots.append((17 * u * math.cos(q) + rnd.uniform(-1.5, 1.5), 122, 45 + 20 * u * math.sin(q) + rnd.uniform(-1.5, 1.5)))
    for p, n in zip(*f.onto(roots)):
        long = rnd.uniform(2.6, 5.0)
        root = tuple(p[j] - n[j] * .8 for j in range(3))
        t.add(spike(root, tuple(p[j] + n[j] * long + (rnd.uniform(-1.6, 1.6), -.6, -2.6)[j] for j in range(3)), .36, "charcoal"))
    t.add(tube([(0, 73, -55), (0, 70, -63), (1, 52, -65), (3, 42, -66), (5, 33, -67)], [3, 2.1, 1.3, 2.2, .5], "ash", 8, colour=lambda q, k: "charcoal" if q > .6 else "ash"))
    return metres(t)


def hyena():
    """Shoulders high, rump low, a thick neck, round ears and a broad dark muzzle; spots over a sandy coat, a black brush."""
    t = cm("animal_hyena_a", 75, .45)
    f = Flesh()
    f.tube([(0, 50, -47), (0, 53, -37), (0, 54.6, -14), (0, 59, 8), (0, 65.4, 24), (0, 68, 34)], [(6, 8), (10.4, 12), (11.6, 13), (13, 16.4), (12, 16.6), (9.4, 13.4)], 4)
    f.tube([(0, 69, 28), (0, 76, 42), (0, 80, 52)], [(9.4, 14), (8.4, 11), (7.8, 8.8)], 6)
    f.ball((0, 82.6, 58), (8.6, 7.8, 9.4), 4)
    f.tube([(0, 81.6, 64), (0, 79, 74), (0, 77.6, 82.6)], [(5.8, 5.4), (4.7, 4.3), (4.0, 3.6)], 3)
    f.tube([(0, 75.6, 62), (0, 74.4, 78)], [(4.6, 2.9), (3.3, 2.1)], 1.8)
    f.ball((5.6, 78.6, 60), (3.8, 5.2, 6.6), 3, both=True).ball((3.6, 86, 64.6), (2.6, 1.5, 3.2), 2, both=True)
    f.ball((6.8, 63, 23), (5.4, 13.6, 9), 5, turn=-12, both=True)
    f.ball((6.6, 51.6, -35), (5.8, 11.6, 11), 5, both=True)
    four(f, (7.4, [(56, 25.4, 5.4, 7), (44, 24.6, 4.4, 5.2), (34, 27, 3.5, 3.8), (28, 27.6, 3.5, 3.7), (10, 26, 2.8, 3.0), (5, 26, 3.2, 3.4)]),
         (7.6, [(48, -35, 5.8, 9.6), (38, -29, 4.7, 7), (28, -34, 3.2, 4.4), (19.6, -42, 2.7, 3.6), (10, -40.6, 2.7, 3.0), (5, -39.4, 3.1, 3.3)]), 3.4)
    paw(f, 7.4, 26.6, 3.6, 6.2)
    paw(f, 7.6, -39, 3.4, 6.0)
    f.floor = 0
    muzzle = lambda x, y, z: z - 71.4 + (y - 78) * .30 + .5 * np.sin(np.abs(x) * 1.7)
    feet_ = lambda x, y, z: 6.4 + .8 * np.sin(z * .9 + x) - y
    t.add(f.skin("sand", [("skin_deep", _spots(1.0, f, 72, 2.35, seed=5, gap=6.8, low=33, legs=3)), ("skin_deep", feet_), ("skin_deep", muzzle)], cell=1.2, faces=5300, shade=coat(42, 84, .12, .0, .10, .03)))
    t.add(m.blob((0, 79.6, 85.4), (2.5, 1.9, 1.7), "black", subdiv=1, smooth=True))
    eyes(t, f, 5.4, 84.4, 65.6, 1.5, "skin_deep", lid="sand")
    seam(t, f, [(0, 75.4, 88), (2.6, 75.6, 82), (4.6, 76.6, 73), (6.8, 79, 66)], .36, "black", both=True)
    ear = tube([(5.2, 87.4, 55), (7.2, 91.0, 54.6), (8.5, 94.0, 54.8), (9.2, 95.8, 55.1)], [(2.8, 1.7), (4.0, 1.3), (3.7, 1.0), (2.1, .5)], "skin_mid", 10, 3, colour=lambda q, k: "skin_deep" if k in (4, 5) and .12 < q < .85 else "skin_mid", helper=(0, 0, -1))
    t.add(twin(ear))
    locks(t, f, [(0, 91, 51), (0, 90, 40), (0, 86, 26), (0, 80, 10), (0, 74, -4)], 14, 5.6, 2.6, "skin_mid", (0, -.6, -5.0), .55)
    t.add(tube([(0, 57, -46), (0, 55.6, -53), (0, 46, -57.6), (0, 36, -56.6), (0, 22, -54)], [2.8, 2.3, 2.6, 3.6, .5], "sand", 8, colour=lambda q, k: "black" if q > .42 else "sand"))
    return metres(t)


def calf():
    """A few weeks old: knobbly knees, a short face under a round forehead, big ears, no horns yet. Patched like the cows."""
    t = cm("animal_calf_nguni_a", 75, .4)
    f = Flesh()
    f.tube([(0, 65, -37), (0, 66, -30), (0, 63, -13), (0, 62, 4), (0, 64.6, 18), (0, 66, 27)], [(5.6, 6.6), (9.2, 9.8), (10.8, 11.8), (11.2, 12.8), (9.8, 12.6), (6.4, 9.4)], 3.2)
    f.tube([(0, 68, 22), (0, 78, 32.6), (0, 86, 39.6)], [(5.6, 10), (4.6, 7), (4.7, 5.9)], 5)
    f.tube([(0, 90.4, 39.6), (0, 89, 46.6), (0, 83, 54.4), (0, 79.4, 59.4)], [(5.7, 6.0), (6.1, 6.9), (4.6, 5.5), (4.5, 4.4)], 3.2)
    f.ball((0, 94, 44), (4.8, 3, 5), 3).ball((0, 78.4, 61), (4.9, 4.0, 3.7), 2.6).ball((3.9, 91, 47.4), (2.5, 1.8, 3.4), 2, both=True)
    f.ball((5.6, 61.4, 20), (4.6, 11, 7), 4.4, turn=-14, both=True)
    f.ball((6, 63.6, -27.4), (5.4, 11, 9.4), 4.4, both=True)
    a, b = legs(f, 6.1, 21.6, 51, 2.45), legs(f, 6.7, -26.4, 53, 2.5, True)
    f.ball((6.1, 27.4, 23), (3.3, 3.5, 3.3), 2, both=True)                            # the knees of a young one
    patch = near([(11, 70, 0, 12.6), (-11, 66, -4, 11.4), (10, 62, -22, 7.6), (-10, 73, 12, 8.6), (0, 76, -31, 7.4), (9, 72, 22, 7), (0, 79, 27, 7.6)], .8, 5)
    specks = near([(11, 55, 10, 1.7), (10.6, 54, -4, 1.5), (-11, 54, 7, 1.7), (-10, 55, -14, 1.6), (10, 70, -21, 1.5), (-9, 72, -20, 1.9), (-9.6, 63, -26, 1.6), (9, 66, -34, 1.5)])
    head = lambda x, y, z: np.minimum((z - 37.6) * .75 + (y - 80) * .42, y - 70)
    blaze = lambda x, y, z: np.minimum(np.minimum(1.9 - np.abs(x) - np.maximum(0, 90 - y) * .06, (z - 44) * .7 + (y - 88) * .7 + 2.4), y - 82)
    nose = lambda x, y, z: np.minimum((z - 55.6) * .74 - (y - 80.6) * .68, y - 70)
    t.add(f.skin("sign_white", [("maroon", patch), ("maroon", specks), ("maroon", head), ("sign_white", blaze), ("skin_deep", nose)], cell=1.35, faces=4000, shade=coat(50, 76, .05, .0, .07)))
    eyes(t, f, 6.0, 89.6, 48.4, 1.75, lid="maroon")
    ears(t, [(4.6, 90.6, 40), (11, 90.4, 38.6), (18.4, 86.4, 39.6)], 4.2, "maroon", "peach", .34)
    nostrils(t, f, 2.4, 79.8, 65, .9)
    seam(t, f, [(0, 75.4, 66), (3.2, 75.8, 62.6), (5, 78.4, 56)], .32, "black", both=True)
    hooves(t, 6.1, a, 2.9, 5.2)
    hooves(t, 6.7, b, 2.9, 5.2)
    t.add(tube([(0, 70, -40), (0, 67, -45.4), (0, 54, -47), (0, 43, -46), (0, 38, -46), (0, 29, -45.4)], [2.0, 1.4, 1.1, .95, 1.9, .3], "sign_white", 7, colour=lambda q, k: "maroon" if q > .62 else "sign_white"))
    return metres(t)


def lamb():
    """Two weeks old, of the same black-headed kind as the sheep: tight curls, long black legs, a tail that hangs."""
    t = cm("animal_lamb_a", 80, .3)
    f = Flesh()
    f.tube([(0, 31, -13), (0, 31.6, -7), (0, 31, 0), (0, 31.8, 7.4), (0, 33, 12)], [(5.2, 5.4), (6.6, 6.8), (6.6, 7.0), (6.3, 6.8), (4.6, 5.6)], 2)
    f.ball((3.6, 30.2, -9), (3.6, 5.6, 5.2), 2, both=True).ball((3.2, 30, 8.4), (3.4, 5.4, 4.4), 2, both=True)      # wool down to the elbows and over the thighs
    f.tube([(0, 35, 10), (0, 40.4, 15.4), (0, 43.4, 18)], [(4, 5), (3.3, 3.8), (2.9, 3)], 2.4)
    f.tube([(0, 34, -14), (0, 31.6, -17.4), (0, 26, -18.2), (0, 20.6, -17.8)], [1.3, 1.5, 1.5, .9], 1.0)
    turn = math.pi * (3 - math.sqrt(5))
    for i in range(120):                                      # tight little curls all over
        h = 1 - 2 * (i + .5) / 120
        w, a = math.sqrt(1 - h * h), i * turn
        x, y, z = 7.2 * w * math.cos(a), 31.4 + 7.2 * w * math.sin(a), 15.4 * h - .8
        if y > 24.4:
            f.ball((x, y, z), (1.75, 1.75, 1.8), .45)
    for r, y0, z0 in ((4.2, 36.0, 12.4), (3.7, 39, 14.8), (3.2, 41.8, 16.8)):
        for i in range(10):
            a = math.tau * i / 10
            f.ball((r * math.sin(a), y0 + r * .9 * math.cos(a), z0 - 1.2 * math.cos(a)), (1.5, 1.5, 1.5), .4)
    f.tube([(0, 45, 17), (0, 47.6, 18.2), (0, 48.4, 20.4)], [2.4, 2.0, 1.3], .8)                                            # a cap of wool between the ears
    for x, y, z in ((0, 49, 20.8), (1.5, 48.6, 19.2), (-1.5, 48.6, 19.2), (0, 49.2, 18)):
        f.ball((x, y, z), (1.3, 1.1, 1.3), .4)
    t.add(f.skin("cream", [], cell=.66, faces=3400, shade=lambda x, y, z: .05 + .05 * np.sin(x * 3.6 + z * 1.4) * np.sin(y * 3.4 - z * 2.4) - .10 * np.clip((28 - y) / 5, 0, 1)))
    g = Flesh()
    g.tube([(0, 45, 18), (0, 44.6, 21.8), (0, 41.6, 25.6), (0, 39.6, 28)], [(3.1, 3.4), (3.4, 3.9), (2.5, 3.0), (2.2, 2.2)], 1.8).ball((0, 46.6, 20.4), (2.8, 2.0, 3), 1.6).ball((2.3, 45.8, 22), (1.3, 1.0, 1.9), .9, both=True)
    t.add(g.skin("charcoal", [], cell=.58, faces=700))
    h = Flesh()
    a, b = legs(h, 3.4, 9.8, 25, 1.36), legs(h, 3.7, -9.6, 25.4, 1.36, True)
    h.ball((3.4, 15.2, 10.6), (1.8, 1.9, 1.8), 1, both=True)
    t.add(h.skin("cream", [], cell=.62, faces=1100))
    eyes(t, g, 3.2, 45.0, 22.8, 1.0, "lamp_amber", False, .2, lid="charcoal")
    eyes(t, g, 3.4, 45.0, 23.2, .6, "black", True, .9)
    ears(t, [(2.5, 45.6, 19.4), (6.4, 44.4, 19.2), (10, 40.8, 20)], 2.1, "charcoal", "skin_deep", .36)
    nostrils(t, g, 1.0, 41.0, 30.6, .36, "black")
    seam(t, g, [(0, 38.6, 31), (1.5, 38.8, 28.6), (2.2, 40.4, 25)], .15, "black", both=True)
    hooves(t, 3.4, a, 1.6, 2.7, "black")
    hooves(t, 3.7, b, 1.6, 2.7, "black")
    return metres(t)


def kid():
    """A goat kid: all legs, a short face, soft hanging ears, two buds where the horns will come, its tail in the air."""
    t = cm("animal_kid_goat_a", 75, .3)
    f = Flesh()
    f.tube([(0, 31.4, -13.4), (0, 31.8, -9.6), (0, 30.2, -2.4), (0, 30.2, 4.6), (0, 31.8, 10), (0, 32.4, 13.4)], [(3.0, 3.4), (4.7, 5.1), (5.2, 5.8), (5.3, 6.1), (4.3, 5.6), (2.9, 4)], 1.6)
    f.tube([(0, 33, 10), (0, 39, 14.4), (0, 43.6, 17.2)], [(3.0, 4.8), (2.4, 3.4), (2.4, 2.8)], 2.4)
    f.tube([(0, 46.4, 17), (0, 45.8, 20.6), (0, 42.8, 24.2), (0, 41.2, 26.4)], [(2.9, 3.1), (3.1, 3.6), (2.2, 2.7), (2.05, 2.1)], 1.6)
    f.ball((0, 48, 19), (2.6, 1.9, 2.8), 1.5).ball((2.1, 46.8, 21), (1.2, .95, 1.8), .9, both=True)
    f.ball((2.6, 30, 9.6), (2.4, 5.2, 3.2), 2, turn=-14, both=True)
    f.ball((2.9, 31, -9), (2.7, 5.4, 4.6), 2, both=True)
    a, b = legs(f, 3.0, 10.2, 27, 1.18), legs(f, 3.3, -9.2, 28, 1.2, True)
    f.ball((3.0, 14.6, 10.9), (1.6, 1.7, 1.6), 1, both=True)
    fur = lambda x, y, z: (z - 7.6) + (y - 31) * .35 - 14 * np.maximum(0, (25.4 - y) / 6) + .5 * np.sin(y * 1.8 + np.abs(x) * 2)
    blaze = lambda x, y, z: np.minimum(.95 - np.abs(x), (z - 19.4) * .7 + (y - 45) * .7 - .4)
    saddle = near([(4, 34, -10, 4.6), (-3, 36, -8, 4.4)], .5, 3)
    t.add(f.skin("sign_white", [("brick", fur), ("brick", saddle), ("sign_white", blaze)], cell=.66, faces=3400, shade=coat(24, 37, .06, .0, .06)))
    eyes(t, f, 3.0, 46.2, 21.4, 1.0, lid="brick")
    ears(t, [(2.4, 47, 17.4), (6.0, 45.4, 17.2), (8.0, 38.6, 19.4)], 2.2, "brick", "peach", .32)
    t.add(twin(tube([(1.3, 48.6, 18), (1.5, 50.4, 17.4), (1.6, 51.0, 17.2)], [.75, .6, .2], "bark", 7, 1)))
    nostrils(t, f, .95, 42.4, 29, .36)
    seam(t, f, [(0, 40.0, 30), (1.4, 40.2, 27.4), (2.0, 41.8, 24)], .16, "charcoal", both=True)
    hooves(t, 3.0, a, 1.4, 2.6)
    hooves(t, 3.3, b, 1.4, 2.6)
    t.add(tube([(0, 33.4, -14.4), (0, 36.4, -17.4), (0, 40.2, -18), (0, 42.4, -16.8)], [1.3, 1.5, 1.3, .25], "sign_white", 7))
    return metres(t)


def dog_lying():
    """The same slim yard dog, asleep: curled into a C on its side, its chin on its paws and its nose at its tail."""
    t = cm("animal_dog_lying_a", 75, .35)
    f = Flesh()

    def at(turn, r, y):                                       # round the C: 0 the rump, 90 the back, 180 the shoulders; the head lies along z
        q = math.radians(turn)
        return 15 + r * math.sin(q), y, r * math.cos(q)
    f.tube([at(-12, 17, 6.4), at(10, 17.4, 7.2), at(36, 18.0, 6.6), at(62, 18.6, 6.0), at(98, 16.8, 7.2), at(134, 15.6, 7.8), at(164, 16.4, 7.8), at(182, 16.6, 8.2)],
           [(4.4, 4.6), (6.6, 6.6), (5.3, 5.7), (4.4, 5.2), (6.8, 6.8), (8.3, 7.6), (6.2, 6.8), (4.2, 5.0)], 2.4)
    hy, hz = 9.4, -8.0
    f.tube([at(170, 16.4, 8.2), (8.6, 8.8, -17.6), (2.6, 9.4, -12.4)], [(4.6, 5.4), (3.6, 4.2), (3.8, 4.2)], 2.4)
    f.ball((0, hy, hz), (5.7, 5.3, 6.2), 2).ball((2.5, hy + 2.5, hz + 3.8), (2, 1.3, 2.4), 1.2, both=True)
    f.tube([(0, hy - .6, hz + 3.4), (0, hy - 2.2, hz + 9.4), (0, hy - 3.0, hz + 14.8)], [(3.7, 3.7), (2.9, 2.8), (2.4, 2.2)], 1.6)
    f.tube([(0, hy - 4.4, hz + 4.4), (0, hy - 5.2, hz + 12.4)], [(2.4, 1.5), (1.7, 1.2)], .9)
    f.ball((13.4, 9.0, -13.4), (6.6, 5.4, 4.8), 3)                                    # the shoulder blade
    f.tube([(13, 8.6, -12), (12.6, 6.4, -3.4), (7.6, 3.6, .8), (2.6, 2.3, 4.2), (.6, 1.8, 7.4)], [(3.4, 3.6), (2.5, 2.8), (1.9, 2.0), (1.6, 1.7), (1.7, 1.6)], 1.6)
    f.tube([(12, 4.4, -10), (9.4, 2.4, -3.6), (3.4, 1.8, -1.0), (-2.2, 1.6, 3.0)], [2.6, 2.1, 1.6, 1.65], 1.4)
    f.ball((18.6, 8.4, 12.0), (6.8, 5.6, 7.2), 3)                                     # the thigh, folded
    f.tube([(18.6, 8.0, 12), (17.4, 6.2, 5.6), (15.6, 5.2, 3.4), (11.4, 4.2, 7.6), (7.0, 3.2, 12.4), (2.6, 2.3, 12.6), (-1.0, 1.8, 11.8)],
           [(4.4, 4.6), (3.8, 3.8), (3.0, 3.0), (2.2, 2.3), (1.9, 2.0), (1.6, 1.6), (1.8, 1.6)], 1.7)
    f.ball((14.0, 5.2, 8.6), (4.0, 3.6, 4.0), 2.4)                                   # no gap between the thigh and the shin
    for x, z, dx, dz in ((.6, 7.6, -.35, 1.0), (-2.2, 3.2, -.7, .8), (-1.2, 11.8, -1.0, -.05)):              # toes
        n = math.hypot(dx, dz)
        dx, dz = dx / n, dz / n
        for i in (-1, 0, 1):
            f.ball((x + dx * (2.0 - .3 * abs(i)) - dz * i * 1.15, 1.25, z + dz * (2.0 - .3 * abs(i)) + dx * i * 1.15), (1.05, 1.2, 1.05), .5)
    f.tube([at(-10, 17, 5.6), (8.4, 4.0, 20.6), (2.0, 2.4, 20.6), (-4.4, 1.8, 17.0), (-7.4, 1.6, 11.0), (-7.8, 1.5, 5.4)], [2.4, 2.1, 1.9, 1.8, 1.5, .6], 1.8)
    f.floor = 0
    ring = lambda x, z: np.hypot(x - 15, z)
    belly = lambda x, y, z: np.minimum(np.minimum(10.6 - ring(x, z), 9.5 - y), np.minimum(np.hypot(x - 18.6, z - 12) - 8.8, np.minimum(6 - z, x - 9)))
    chest = lambda x, y, z: np.minimum(np.minimum(8.0 - y, x - 4.4), np.minimum(13.6 - ring(x, z), -8.0 - z))
    socks = lambda x, y, z: np.minimum(np.minimum(4.4 + .5 * np.sin(z * 1.3) - x, 4.3 - y), np.minimum(z + 1.2, 15.2 - z))
    tip = lambda x, y, z: np.minimum(np.minimum(-5.6 - x, 3.6 - y), 11.6 - z)
    face = lambda x, y, z: np.minimum(z - (hz + 9.0) + (y - hy + 4) * .45, np.minimum(y - 3.4, np.minimum(4.4 - np.abs(x), hz + 17.4 - z)))
    t.add(f.skin("bread", [("cream", belly), ("cream", chest), ("cream", socks), ("cream", tip), ("skin_dark", face)], cell=.92, faces=4500, shade=coat(3, 16, .12, .0, 0)))
    seam(t, f, [(2.0, hy + 1.6, hz + 6.2), (2.9, hy + .8, hz + 5.7), (3.9, hy + .8, hz + 4.8), (4.7, hy + 1.5, hz + 3.8)], .34, "skin_deep", both=True)      # fast asleep
    t.add(tube([(3.0, hy + 3.2, hz - 1.6), (5.0, hy + 7.6, hz - 3.2), (5.8, hy + 11.8, hz - 4.6)], [(1.7, 1.2), (2.7, .8), (.3, .25)], "skin_dark", 8, 3, helper=(.8, 0, -.6)),
          tube([(-3.2, hy + 3.4, hz - 1.6), (-5.9, hy + 4.7, hz - 1.8), (-7.3, hy + 1.4, hz - 1.3), (-7.5, hy - 2.8, hz - .2)], [(1.0, 1.6), (.7, 2.5), (.6, 2.3), (.4, .8)], "skin_dark", 8, 2, helper=(0, 0, 1)))
    t.add(m.blob((0, hy - 1.6, hz + 16.2), (1.4, 1.05, 1.0), "black", subdiv=1, smooth=True))
    mouth = [(p[0] - .10 * n[0], p[1] - .10 * n[1], p[2] - .10 * n[2]) for p, n in zip(*f.onto(curve([(.3, hy - 4.4, hz + 16.6), (2.0, hy - 4.5, hz + 14.4), (2.7, hy - 4.1, hz + 10.4), (3.5, hy - 2.7, hz + 7)], [1] * 4, 3)[0]))]
    t.add(slim(twin(limb(mouth, [.1] + [.22] * (len(mouth) - 2) + [.1], "black", 5))))
    for node, faces in t.nodes.items():                       # the head in front, seen from the side: the C opens to the front
        t.nodes[node] = m.move(m.rotate(faces, "y", 90), 0, 0, 16.5)
    return metres(t)


def _chick(sw, back, peck=False):
    """A day-old chick, facing +z from the origin."""
    t = m.Thing("chick")
    f = Flesh()
    f.tube([(0, 4.8, -3.0), (0, 4.5, -1.0), (0, 4.6, 1.0), (0, 5.4 if not peck else 4.8, 2.0)], [(.9, .9), (2.1, 2.1), (2.1, 2.2), (1.4, 1.4)], .9)
    y, z = (4.6, 4.2) if peck else (7.4, 2.6)
    f.ball((0, y, z), (1.75, 1.7, 1.85), .9)
    f.ball((1.7, 4.9, -.6), (.8, 1.2, 1.7), .5, both=True)
    t.add(f.skin(sw, [(back, lambda x, h, w: np.minimum(.75 - np.abs(x), h - 5.6 - np.maximum(0, w) * .1))] if back else [], cell=.42, faces=250))
    d = (0, -.8, .6) if peck else (0, -.15, 1)
    p = m.add((0, y, z), m.mul(d, 1.5))
    t.add(m.tube(p, m.add(p, m.mul(d, 1.2)), .5, "orange", segments=5, r1=.1))
    (a, b, c), n = f.on(1.5, y + .5, z + .9)
    t.add(twin(m.blob((a, b, c), (.32, .32, .32), "black", subdiv=0, jitter=.001)))
    for s in (1, -1):
        t.add(m.tube((.9 * s, 3.2, 0), (.9 * s, .25, .1), .26, "orange", segments=4, exact=True))
        for q in (-32, 0, 32):
            r = math.radians(q)
            t.add(m.tube((.9 * s, .25, .1), (.9 * s + 1.5 * math.sin(r), .16, .1 + 1.5 * math.cos(r)), .22, "orange", segments=3, r1=.1, exact=True))
    return t.nodes["chick"]


def hen_chicks():
    """A barred hen, the grey and white kind bred here, with her chicks behind her in a row."""
    t = cm("animal_hen_chicks_a", 75, .3)
    f = Flesh()
    f.tube([(0, 28, -13), (0, 24.4, -8), (0, 20, 0), (0, 21, 6), (0, 26, 10), (0, 31, 12)], [(2.4, 3.2), (5.6, 6), (8, 7.8), (6.8, 7), (4.0, 4.4), (2.4, 2.6)], 2.5)
    f.ball((0, 33.4, 13), (2.4, 2.4, 2.7), 1.5)
    f.ball((3.2, 14.6, .6), (2.8, 4, 3.4), 2, both=True)

    def bars(x, y, z):                                        # rings that follow the lie of the feathers
        d = np.where(z > 5, np.hypot(y - 14, z + 6), np.hypot(y - 40, z - 22) * -1 + 60)
        return np.sin(d * 2.6 + .5 * np.sin(np.arctan2(x, y - 20) * 7)) - .15
    t.add(f.skin("concrete", [("charcoal", lambda x, y, z: np.minimum(bars(x, y, z), 32 - y))], cell=.62, faces=2150, shade=lambda x, y, z: .08 - .12 * np.clip((18 - y) / 8, 0, 1)))
    row = [(17.4 + 1.5 * i, -2 - .6 * i, 19 + 1.9 * i, -13 - .3 * i, 1.6, ("concrete", "charcoal")[i % 2], 5.4 - .5 * i) for i in range(4)]
    row += [(17.6 + 1.8 * i, 4 - .4 * i, 17.6 + 2.0 * i, -5.4 - .6 * i, 1.8, ("charcoal", ("concrete", .06))[i % 2]) for i in range(4)]
    feathers(t, f, row, .07)
    for i, (x, up, far) in enumerate(((0, 38.6, -20.6), (1.5, 37.6, -21), (2.8, 35.4, -21), (3.8, 32.4, -20))):          # a short, upright tail
        q = tube([(x * .5, 27, -9.6), (x * .9, (27 + up) / 2 + 1.4, -16), (x * 1.2, up, far)], [(1.0, .5), (1.8, .5), (1.2, .3)], ("charcoal", "concrete")[i % 2], 7, 3, helper=(1, 0, 0))
        t.add(twin(q) if x else q)
    comb = [(11.0, 34.8), (10.8, 36.8), (11.9, 36.2), (12.6, 37.8), (13.5, 36.4), (14.5, 37.0), (15.2, 35.4), (14.8, 34.2)]
    t.add(m.outward(m.rotate(m.prism([(-z, y) for z, y in comb], -.4, .4, "red"), "y", 90)))
    t.add(tube([(0, 33.4, 15), (0, 33.2, 16.8), (0, 32.4, 18.4)], [(1.1, 1.0), (.85, .85), .15], "lamp_amber", 7))
    t.add(twin(m.blob((.8, 31.0, 15.0), (.65, 1.4, .7), "red", subdiv=1, smooth=True)))
    eyes(t, f, 2.3, 34.2, 14.2, .58, lid="concrete")
    feet(t, 3.2, 12.6, .8, .75, "lamp_amber", 5.0)
    for i, (x, z, a, sw, back, peck) in enumerate(((4.4, -27, 16, "yellow", "wood_dark", False), (7.4, -37.4, 4, "yellow", None, False), (4.6, -47.6, -26, "wood_dark", None, True), (-3.4, -55, -46, "yellow", None, False), (-11.6, -33, 34, "yellow", "wood_dark", True))):
        t.add(m.move(m.rotate(_chick(sw, back, peck), "y", a), x, 0, z + 6))
    return metres(t)


def baboon():
    """A male of the kind seen along our roads: high shoulders, a long dark muzzle, a tail that goes up and then falls as if broken."""
    t = cm("animal_baboon_a", 75, .4)
    f = Flesh()
    f.tube([(0, 46, -29), (0, 49, -22), (0, 49, -7), (0, 52, 8), (0, 56, 19)], [(6.4, 7), (9.2, 10), (9.4, 10.8), (11, 14), (9.6, 12.6)], 4)
    f.tube([(0, 56, 10), (0, 65, 22), (0, 71.6, 31)], [(12.4, 15), (11.4, 12.6), (8.6, 9.4)], 6)
    f.ball((0, 74.6, 36), (7.2, 7.0, 7.6), 3)
    f.tube([(0, 73.2, 41), (0, 69.6, 50), (0, 66.2, 58)], [(4.5, 4.4), (3.9, 3.9), (3.8, 3.4)], 2)
    f.tube([(0, 68.0, 41), (0, 63.8, 54)], [(4.4, 3.0), (3.3, 2.2)], 1.8)
    f.tube([(2.1, 74.2, 45), (2.4, 70.0, 56)], [(1.2, 1.1), (1.3, 1.2)], 1.2, both=True)   # the two ridges beside the nose
    f.tube([(5.6, 76.6, 40.4), (3.2, 77.9, 43.9), (0, 77.6, 43.9), (-3.2, 77.9, 43.9), (-5.6, 76.6, 40.4)], [(1.7, 1.5), (2.0, 1.7), (1.7, 1.5), (2.0, 1.7), (1.7, 1.5)], 2.2)      # the brow
    f.ball((5.4, 71.4, 38.6), (3.2, 4.4, 4.6), 2, both=True)                           # cheeks
    f.ball((6, 55, 15), (5, 12, 7.6), 4.4, turn=-12, both=True)
    f.ball((6, 47, -21.6), (5.2, 10, 9), 4.4, both=True)
    f.tube([(7.4, 53, 15.6), (8.0, 42, 13.4), (7.8, 31, 16.4), (7.6, 18, 16.8), (7.4, 6, 16), (7.4, 3, 16.6)], [(4.6, 6), (3.7, 4.5), (3.0, 3.4), (2.6, 2.8), (2.0, 2.3), (2.4, 2.2)], 3, both=True)
    f.tube([(7.2, 45, -22), (8.0, 35.6, -15), (7.8, 25, -20), (7.6, 14.4, -27), (7.4, 6, -27), (7.4, 3, -26)], [(4.8, 8), (4.0, 5.8), (2.8, 3.6), (2.3, 2.7), (2.0, 2.3), (2.4, 2.2)], 3, both=True)
    f.tube([(7.4, 2.0, 16), (7.6, 1.6, 21)], [(2.3, 1.8), (2.6, 1.3)], 1.4, both=True)
    f.tube([(7.4, 2.0, -26.6), (7.7, 1.6, -18.6)], [(2.3, 1.9), (2.7, 1.3)], 1.4, both=True)
    for z in (21, -18.6):
        for i in range(4):
            q = (i - 1.5) * .8
            f.tube([(7.6 + q * 1.15, 1.4, z), (7.7 + q * 1.7, 1.1, z + 5.2 - .5 * abs(q))], [(.75, .9), (.62, .7)], .4, both=True)
        f.tube([(5.8, 1.6, z - 3), (4.2, 1.1, z + .6)], [(.8, .9), (.65, .7)], .5, both=True)                                                                 # the thumb
    f.floor = 0
    face = lambda x, y, z: np.minimum(np.minimum((z - 42.4) * .9 - np.maximum(0, 70 - y) * .25, 79.0 - y), 6.6 - np.abs(x))
    cheeks = near([(6.6, 70.4, 41.4, 4.2, 1), (6.2, 66.6, 38.4, 3.6, 1), (5.4, 80.2, 40.6, 2.2, 1)])
    hands = lambda x, y, z: 6.0 + .6 * np.sin(z * 1.2) - y
    pads = lambda x, y, z: np.minimum(np.minimum(-31.6 - z, 47.6 - y), np.minimum(y - 40.6, 3.9 - np.abs(np.abs(x) - 3)))
    light = lambda x, y, z: np.minimum(np.minimum(43.6 - y + np.maximum(0, z) * .22, y - 34), 20 - np.abs(z + 2)) - np.maximum(0, np.abs(x) - 6)

    def shade(x, y, z):                                       # olive brown, darker along the back; the bare face a little lighter towards the tip
        fur = coat(36, 68, .12, .08, .08, .035)(x, y, z) - .17 + .05 * np.sin(np.arctan2(x, y - 48) * 22) * np.clip((y - 50) / 8, 0, 1) * np.clip((z + 2) / 8, 0, 1)
        fur = fur + .36 * np.clip((cheeks(x, y, z) + 1.4) / 2.4, 0, 1)
        bare = .06 + .10 * np.clip((np.abs(x) - 1.2) / 2, 0, 1) - .26 * np.clip(near([(3.0, 75.4, 46, 3.4, 1)])(x, y, z) / 1.6, 0, 1)
        return np.where(face(x, y, z) > -.05, bare, fur)
    t.add(f.skin("thatch", [("concrete_dark", light), ("charcoal", hands), ("interior", pads), ("interior", face)], cell=.98, faces=3850, shade=shade))
    eyes(t, f, 3.0, 75.4, 46.0, 1.55, "lamp_amber", False, .22)
    eyes(t, f, 3.0, 75.3, 46.6, .9, "black", True, 1.02)
    nostrils(t, f, 1.35, 67.4, 62.4, .85, "black", 1)
    seam(t, f, [(0, 63.6, 62), (2.6, 63.4, 59), (3.9, 65.0, 52), (5.0, 67.4, 44.6)], .28, "black", both=True)
    mane = len(t.nodes[t.name])                                # the edge of the mane over the shoulders
    for z, n in ((6, 9), (0, 9), (-6, 8)):
        locks(t, f, [(1.6, 70, z + 1), (8, 66, z), (13, 56, z + 1), (13, 47, z + 4)], n, 1.9, 1.5, "thatch", lean=(-.6, -5.4, -6.6), thick=.34, both=True, sides=4)
    for q in t.nodes[t.name][mane:]:
        q.tone = -.16
    ears(t, [(6.4, 75, 36), (8.4, 76.6, 35.2), (9.4, 77.6, 34.8)], 2.2, "interior", "interior", .42)
    t.add(tube([(0, 50, -28), (0, 57, -35), (.4, 64, -40.4), (1.4, 66.4, -45), (3, 62, -48.6), (5.6, 48, -50), (7, 35, -49.4), (7.4, 27, -49)], [3.0, 2.3, 2.0, 1.9, 1.7, 1.5, 1.5, .5], "thatch", 9, 4))
    return metres(t)


def pangolin():
    """A ground pangolin walks on its hind legs, front claws held up under its chest, its broad tail out behind for balance."""
    t = cm("animal_pangolin_a", 60, .3)
    spine = [(0, 3.6, -50), (0, 5.0, -40), (0, 8.0, -27), (0, 13.6, -13), (0, 18.0, 0), (0, 18.4, 10), (0, 15.4, 19), (0, 12.6, 26)]
    thick = [(2.6, 1.0), (5.2, 2.2), (8.0, 4.4), (10.4, 8.0), (11.6, 10.4), (10.4, 9.6), (6.8, 6.8), (4.4, 4.6)]
    f = Flesh()
    f.tube(spine, thick, 3, steps=5)
    f.tube([(6.8, 14, -2), (8.0, 8, -.6), (8.0, 3, .4)], [(5, 6.6), (4.4, 5.2), (3.8, 4.2)], 2.6, both=True)                  # short, strong hind legs
    f.tube([(8.0, 1.9, .4), (8.2, 1.7, 4.4)], [(3.7, 2.0), (3.5, 1.6)], 1.4, both=True)
    f.tube([(5.6, 14.6, 13), (7.0, 9.8, 15.4), (5.2, 8.2, 20)], [(3.6, 4.0), (2.7, 2.9), (2.2, 2.2)], 2, both=True)
    f.tube([(0, 12.8, 25), (0, 11.4, 30), (0, 8.8, 35.6), (0, 7.4, 38.6)], [(4.2, 4.3), (3.5, 3.7), (2.0, 2.1), (1.3, 1.3)], 2)
    f.floor = 0
    snout = lambda x, y, z: np.minimum(z - 29 - (y - 10.6) * .9, 40 - z)
    low = lambda x, y, z: np.where(z > -14, np.interp(z, [-14, 0, 10, 20, 28], [6.4, 9.6, 11.4, 10.4, 9.6]) - y - np.maximum(0, np.abs(x) - 5.6) * .9, -3.0)
    t.add(f.skin("thatch", [("skin_mid", low), ("skin_mid", snout)], cell=.8, faces=2300, shade=lambda x, y, z: np.where(z > 30, .0, -.26)))
    line, rad = curve(spine, thick, 8)
    line, rad = np.array(line), np.array(rad)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    seeds, size = [], []
    at, row = 2.0, 0
    while at < s[-1] + 2.4:                                   # rows of scales from the tip of the tail to the forehead, each row half a scale over
        c = [np.interp(at, s, line[:, i]) for i in range(3)]
        w, h = np.interp(at, s, rad[:, 0]), np.interp(at, s, rad[:, 1])
        big = float(np.interp(at / s[-1], [0, .15, .55, .8, 1], [1.5, 2.3, 2.75, 2.2, 1.35]))
        reach = 118 if at < s[-1] * .42 else 104
        n = max(3, round(math.radians(2 * reach) * (w + h) / 2 / (big * 1.62)))
        for i in range(n):
            a = math.radians(-reach + 2 * reach * (i + (.5 if row % 2 else 0)) / n)
            seeds.append((c[0] + 1.3 * w * math.sin(a), c[1] + 1.3 * h * math.cos(a), c[2]))
            size.append(big)
        at += big * 1.28
        row += 1
    for x, y, z in ((13, 13, -2.6), (13, 13, 1.8), (13, 9.6, -3.2), (13, 9.4, .6), (13, 9.2, 3.8), (13, 6.2, -1.8), (13, 6.0, 1.8), (12, 14, 14), (12, 11, 14.4)):
        for q in (1, -1):
            seeds.append((q * x, y, z))
            size.append(2.1)
    rnd = np.random.default_rng(3)
    for p, n, w in zip(*f.onto(seeds), size):
        if p[2] > 32 or p[1] < 1.2:
            continue
        way = np.array([0, -.35 if p[2] > -10 else -.12, -1.0])
        way = way - n * (way @ n)
        way = way / np.linalg.norm(way)
        side = np.cross(n, way)
        top = lambda u, v, up: tuple(p + way * u * w + side * v * w + n * up * w)
        ring = [top(-1.1, -.55, -.12), top(.1, -.98, .04), top(1.05, -.62, .22), top(1.55, 0, .30), top(1.05, .62, .22), top(.1, .98, .04), top(-1.1, .55, -.12)]
        mid, under = top(.25, 0, .42), top(.2, 0, -.30)
        part, tone = m.new_part(), float(rnd.uniform(-.09, .07)) + .04
        t.add(m.outward([m.Face(q, "thatch", tone, "main", False, part) for i in range(7) for q in ((ring[i], ring[(i + 1) % 7], mid), (ring[(i + 1) % 7], ring[i], under))]))
    eyes(t, f, 3.0, 12.2, 31, .62, lid="skin_mid")
    nostrils(t, f, .5, 7.6, 40, .28, "charcoal", 1)
    for i in range(3):                                        # long digging claws in front, blunt nails behind
        x = (i - 1) * 1.15
        t.add(twin(tube([(5.2 + x, 8.2, 21), (5.0 + x, 7.0, 23.8), (4.8 + x * .8, 4.8, 24.6)], [.7, .55, .12], "cream", 6, 3)))
    nails(t, f, 8.2, 4.4, 3.2, "cream", 4, .72, .8)
    return metres(t)


def _pigeon(kind, pose):
    """One pigeon in centimetres. pose: "peck", "stand" or "walk". kind: "town" (grey, two dark bars) or "rock" (red-brown, white specks, bare red skin round the eye)."""
    t = m.Thing("pigeon")
    f = Flesh()
    if pose == "peck":
        body = [(0, 17.0, -16), (0, 14.6, -8.6), (0, 12.0, -1), (0, 10.0, 6), (0, 8.2, 10)]
        neck, head = [(0, 9.0, 8.4), (0, 6.4, 12.2), (0, 4.8, 13.8)], (0, 3.9, 14.6)
    else:
        body = [(0, 9.6, -16), (0, 11.4, -8.6), (0, 12.6, -1), (0, 14.4, 5), (0, 17.0, 7.6)]
        neck, head = [(0, 16.0, 6.4), (0, 20.4, 8.4), (0, 23.0, 9.0 + (1.6 if pose == "walk" else 0))], (0, 24.4, 9.8 + (1.6 if pose == "walk" else 0))
    f.tube(body, [(1.8, 1.2), (4.2, 3.8), (5.6, 5.4), (4.7, 5.0), (2.9, 3.2)], 2)
    f.tube(neck, [(3.0, 3.2), (2.1, 2.2), (1.7, 1.75)], 2)
    f.ball(head, (1.85, 1.8, 2.15), .9)
    f.ball((2.1, 8.4, .4), (1.6, 2.6, 2.0), 1.2, both=True)
    hx, hy, hz = head
    n0 = np.array(neck[0])
    way = np.array(neck[2]) - n0
    way = way / np.linalg.norm(way)
    along = lambda x, y, z: (y - n0[1]) * way[1] + (z - n0[2]) * way[2]
    if kind == "town":
        paint = [("steel", lambda x, y, z: np.minimum(np.minimum(y - 10.6, -4 - z), 6 - np.abs(x)) - 40 * (pose == "x")), ("charcoal", lambda x, y, z: along(x, y, z) - .6),
                 ("tank_green", lambda x, y, z: np.minimum(along(x, y, z) - .4, 3.4 - along(x, y, z) + .3 * np.sin(x * 3))), ("purple", lambda x, y, z: np.minimum(along(x, y, z) + 1.4, .5 - along(x, y, z)))]
        base = "galv_dark"
    else:
        paint = [("skin_dark", lambda x, y, z: along(x, y, z) + 1.0 + .5 * np.sin(np.arctan2(x, 1 + z * 0) * 9)), ("galv_dark", lambda x, y, z: along(x, y, z) - 4.6),
                 ("red", near([(1.7, hy + (.3 if pose != "peck" else .1), hz + .8, .78, 1)]))]
        base = "galv_dark"
    t.add(f.skin(base, paint, cell=.55, faces=760, shade=lambda x, y, z: .05 - .10 * np.clip((9 - y) / 4, 0, 1) * (z < 6)))
    slope = lambda z: np.interp(z, [p[2] for p in body], [p[1] for p in body])
    wing = ("skin_mid", "skin_dark") if kind == "rock" else ("steel", "galv")
    rows = [(slope(-3) - 1.0 + .7 * i, -3 - .5 * i, slope(-16) - .2 + 1.0 * i, -17.6 - .5 * i, 1.05, "charcoal" if kind == "town" or i < 3 else "skin_dark", 2.6 - .5 * i) for i in range(3)]
    rows += [(slope(1) - 1.4 + 1.3 * i, 1.4 - .4 * i, slope(-8) - .6 + 1.3 * i, -9 - .4 * i, 1.2, "charcoal" if kind == "town" and i == 1 else wing[0]) for i in range(3)]
    rows += [(slope(3) - 1.6 + 1.35 * i, 3.8 - .4 * i, slope(-3) - 1.0 + 1.35 * i, -3.4 - .4 * i, 1.25, "charcoal" if kind == "town" and i == 0 else wing[i % 2] if kind == "rock" else wing[1]) for i in range(3)]
    feathers(t, f, rows, .05, far=20, thick=.13)
    if kind == "rock":                                        # white specks on the wing
        pts = [(12, slope(z) + dy, z) for z, dy in ((2.4, .2), (.6, 1.6), (-.6, -.4), (-2.6, 1.0), (-4.4, -.6), (-5.4, 1.6), (-7.4, .4), (.8, -1.2))]
        for p, d in zip(*f.side(pts)):
            t.add(twin(limb([tuple(p - d * .2), tuple(p + d * .55)], [.5, .34], "sign_white", 5)))
    for x in (0, .9):                                         # the tail with a dark band at its end
        r, e = np.array(body[0]), np.array(body[0]) + (np.array(body[0]) - np.array(body[1])) / 7.8 * 6
        q = tube([(x * .5, r[1] + .2, r[2] + 2.4), (x, (r[1] + e[1]) / 2 + .2, (r[2] + e[2]) / 2), (x * 1.5, e[1], e[2])], [(1.0, .5), (1.25, .35), (1.15, .2)], "galv", 6, 2, helper=(0, 1, 0), colour=lambda q, k: "charcoal" if q > .66 else "galv")
        t.add(twin(q) if x else q)
    d = np.array((0, -.86, .5) if pose == "peck" else (0, -.22, .97))
    p = np.array(head) + d * 1.5
    t.add(tube([tuple(p), tuple(p + d * 1.3), tuple(p + d * 2.4 + np.array((0, -.25, 0)))], [(.62, .7), (.46, .5), .12], "interior", 7, 2))
    q = np.array(head) + d * 1.9 + np.cross((1, 0, 0), d) * -.42
    t.add(m.blob(tuple(q), (.5, .36, .46), "sign_white", subdiv=0, smooth=True))
    eyes(t, f, 1.7, hy + (.35 if pose != "peck" else .2), hz + (.7 if pose != "peck" else .3), .44, "lamp_red" if kind == "town" else "lamp_amber", False, .3)
    eyes(t, f, 1.7, hy + (.35 if pose != "peck" else .2), hz + (.7 if pose != "peck" else .3), .24, "black", False, 1.1)
    for s in (1, -1):
        z = 0.4 + (2.4 * s if pose == "walk" else 0)
        t.add(tube([(2.0 * s, 7.6, .4), (2.0 * s, 3.6, z - .5), (2.0 * s, .55, z)], [.55, .42, .42], "seat", 5, 1))
        for a in (-34, 0, 34, 180):
            q = math.radians(a)
            l = 3.0 if a != 180 else 1.7
            t.add(tube([(2.0 * s, .55, z), (2.0 * s + l * .6 * math.sin(q), .45, z + l * .6 * math.cos(q)), (2.0 * s + l * math.sin(q), .2, z + l * math.cos(q))], [.42, .36, .14], "seat", 4, 1))
    return t.nodes["pigeon"]


def pigeons():
    """Three birds of any town square: two grey ones, and the red-brown rock pigeon with its white specks."""
    t = cm("animal_pigeon_a", 75, .3)
    for kind, pose, x, z, a in (("town", "peck", -17, 9, 28), ("rock", "stand", 4, -17, -34), ("town", "walk", 20, 12, -62)):
        t.add(m.move(m.rotate(_pigeon(kind, pose), "y", a), x, 0, z))
    return metres(t)


def vulture():
    """A Cape vulture sunk down between its own shoulders on a rock: pale buff body, dark flight feathers, a bare grey neck in a white ruff."""
    from things.plants import stone
    t = cm("animal_vulture_a", 75, .4)
    t.add(stone((0, 12, -4), (27, 17, 25), ("concrete", "mortar", "concrete", "concrete_dark"), 26, 9, .14, None, 20))
    f = Flesh()
    f.tube([(0, 46, -19), (0, 51, -11), (0, 60, -1), (0, 70, 7), (0, 77, 11)], [(8, 6.4), (13, 12.4), (15.4, 15.4), (12.6, 13), (8.4, 9)], 4)
    f.ball((9.6, 71, 2), (6.4, 9, 9), 5, both=True)                                    # the folded shoulders stand high
    f.tube([(6.4, 48, -1), (7.0, 39, 1), (6.6, 31.6, 1)], [(6.6, 7.4), (4.8, 5.4), (2.9, 3.1)], 3, both=True)
    white = lambda x, y, z: y - 74.6 + (z - 8) * -.2 + 1.0 * np.sin(np.arctan2(x, z - 9) * 8)
    t.add(f.skin("cream", [("sign_white", white)], cell=1.35, faces=1900, shade=lambda x, y, z: .02 + .05 * np.sin(x * .9 + z * .7) * np.sin(y * 1.0) - .09 * np.clip((50 - y) / 14, 0, 1)))
    for i in range(13):                                       # the ruff: soft white tufts round the root of the neck
        a = math.tau * i / 13
        c, s = math.cos(a), math.sin(a)
        t.add(tube([(5.0 * s, 78, 11.4 + 5.4 * c), (9.2 * s, 80.2 + .6 * (i % 2), 11.6 + 9.4 * c), (11.4 * s, 76.4, 11.8 + 11.4 * c)], [(2.3, 1.7), (3.2, 1.7), (1.0, .6)], "sign_white", 6, 2))
    g = Flesh()
    g.tube([(0, 76, 10.6), (0, 84, 17), (0, 90, 18.4), (0, 95, 19.4)], [(5, 5), (3.8, 4.0), (3.3, 3.5), (3.4, 3.6)], 2.4)
    g.ball((0, 97.4, 21.4), (4.2, 4.0, 5.6), 2).ball((2.6, 99.2, 23), (1.6, 1.0, 2.4), 1.2, both=True)
    t.add(g.skin("ash", [("skin_mid", lambda x, y, z: 89.0 + z * 0 - y)], cell=.85, faces=700, shade=lambda x, y, z: .10 + .05 * np.sin(y * 1.9) * (y < 94)))
    t.add(tube([(0, 97.2, 25.4), (0, 97.4, 30.4), (0, 95.4, 33.6), (0, 91.6, 34.4)], [(2.4, 2.8), (1.9, 2.5), (1.4, 1.9), .3], "charcoal", 9, 4))
    seam(t, g, [(1.8, 95.4, 28), (3.8, 95.0, 24.6), (4.4, 95.6, 21.6)], .3, "charcoal", both=True)
    eyes(t, g, 3.5, 98.6, 24, 1.0, "lamp_amber", False, .25, lid="ash")
    eyes(t, g, 3.5, 98.6, 24.4, .54, "black", True, 1.0)
    for x, z1 in ((0, -34), (3.2, -33.4), (6.2, -31.6)):      # the short dark tail over the back of the rock
        q = tube([(x * .5, 49, -14), (x, 38, -25), (x * 1.3, 25, z1)], [(2.6, 1.1), (3.2, .9), (2.6, .6)], "charcoal", 6, 3)
        t.add(twin(q) if x else q)
    row = [(56 - 2.0 * i, 0 - 2.4 * i, 25 + 3.4 * i, -26 - .6 * i, 3.3, ("charcoal", ("charcoal", .10))[i % 2], 8.0 + 1.2 * i) for i in range(5)]
    row += [(65 - 2.6 * i, 4.4 - 3.6 * i, 43 - .8 * i, -9 - 3.2 * i, 3.6, ("skin_deep", ("bark", -.04))[i % 2]) for i in range(4)]
    row += [(74 - 2.4 * i, 7 - 3.6 * i, 58 - 1.8 * i, -1 - 3.8 * i, 3.6, (("sand", .12), ("sand", .04))[i % 2]) for i in range(4)]
    row += [(78.6 - 1.8 * i, 7.4 - 3.6 * i, 68 - 1.4 * i, 4 - 4.0 * i, 3.4, (("cream", -.02), ("cream", .06))[i % 2]) for i in range(4)]
    feathers(t, f, row, .13)
    for s in (1, -1):
        t.add(tube([(6.6 * s, 35, 1), (6.6 * s, 30.4, 1.6), (6.6 * s, 28.2, 1.8)], [2.6, 2.0, 2.1], "ash", 9, 1))
        for a in (-30, 0, 30, 180):
            q = math.radians(a)
            l = 7.6 if a != 180 else 4.6
            x, z = 6.6 * s, 1.8
            t.add(tube([(x, 28.6, z), (x + l * .6 * math.sin(q), 28.4, z + l * .6 * math.cos(q)), (x + l * math.sin(q), 26.6, z + l * math.cos(q))], [1.7, 1.5, 1.0], "ash", 6, 1),
                  tube([(x + l * .96 * math.sin(q), 26.9, z + l * .96 * math.cos(q)), (x + l * 1.2 * math.sin(q), 25.6, z + l * 1.2 * math.cos(q)), (x + l * 1.26 * math.sin(q), 23.4, z + l * 1.26 * math.cos(q))], [.95, .7, .12], "black", 5, 1))
    return metres(t)


def dung_beetle():
    """Head down and hind legs up on its ball, pushing it backwards."""
    t = cm("animal_dungbeetle_a", 75, .06)
    r = 2.1
    ball = m.blob((0, r - .03, -2.75), (r, r, r), "wood_dark", subdiv=3, jitter=.022, seed=4, smooth=True)
    rnd = np.random.default_rng(5)
    for q in ball:
        c = m.centroid(q.pts)
        q.tone = .05 * math.sin(c[0] * 4.1 + c[1] * 2.3) * math.sin(c[2] * 3.7 + c[1]) + float(rnd.uniform(-.03, .03))
    t.add([q for q in ball])
    for i in range(20):                                       # bits of straw stuck in the ball
        u, a = 1 - 2 * (i + .5) / 20, i * 2.39996
        w = math.sqrt(1 - u * u)
        d = np.array((w * math.cos(a), u, w * math.sin(a)))
        if d[1] < -.7:
            continue
        g = np.cross(d, (math.sin(i * 1.7), math.cos(i * 2.3), .4))
        g = g / np.linalg.norm(g) * .46
        p = np.array((0, r - .03, -2.75)) + d * r
        t.add(limb([tuple(p - g - d * .06), tuple(p + d * .035), tuple(p + g - d * .06)], [.05, .075, .05], ("ochre", "thatch", "sand")[i % 3], 5))
    f = Flesh()                                               # the wing cases, tail end up against the ball
    f.tube([(0, 2.62, -.75), (0, 2.34, -.1), (0, 1.86, .75), (0, 1.52, 1.2)], [(.5, .34), (1.08, .74), (1.12, .74), (.98, .62)], .22)
    groove = lambda x, y, z: -.05 + .10 * np.cos(np.arctan2(x, .5) * 15)
    split = lambda x, y, z: np.minimum(.035 - np.abs(x), y - 1.5)
    t.add(f.skin("charcoal", [("black", split)], cell=.115, faces=1300, shade=groove))
    g = Flesh()                                               # the shield behind the head
    g.tube([(0, 1.56, 1.16), (0, 1.22, 1.62), (0, .98, 1.92)], [(.98, .66), (1.12, .66), (.86, .48)], .2)
    t.add(g.skin("black", [], cell=.115, faces=700, shade=lambda x, y, z: .07 + 0 * x))
    h = Flesh()                                               # the head: a flat spade with teeth along its edge
    h.tube([(0, .92, 1.86), (0, .62, 2.26), (0, .40, 2.52)], [(.52, .32), (.66, .2), (.5, .12)], .12, helper=(0, 1, 0))
    for i in range(5):
        a = (i - 2) * .42
        h.tube([(.4 * math.sin(a), .5, 2.38), (.72 * math.sin(a), .30, 2.36 + .34 * math.cos(a))], [(.13, .1), (.06, .06)], .07)
    t.add(h.skin("charcoal", [], cell=.075, faces=600))
    t.add(twin(m.blob((.46, .92, 2.0), (.11, .12, .11), "skin_deep", subdiv=1, smooth=True)))
    t.add(twin(tube([(.34, .8, 2.06), (.7, .74, 2.34), (.92, .62, 2.5)], [.045, .04, .04], "skin_dark", 5, 2)), twin(m.blob((.96, .6, 2.54), (.12, .09, .12), "ochre", subdiv=1, smooth=True)))
    leg = lambda pts, rad: t.add(twin(tube(pts, rad, "black", 7, 3)))
    leg([(.7, 1.0, 1.5), (1.25, .92, 1.9), (1.5, .5, 2.2), (1.62, .04, 2.46)], [.2, .24, .16, .06])                  # front legs, broad and toothed
    for q in range(3):
        t.add(twin(_tooth((1.32 + .09 * q, .82 - .22 * q, 1.98 + .1 * q), (1.72 + .06 * q, .78 - .24 * q, 2.1 + .1 * q), .06)))
    leg([(.8, 1.4, .8), (1.6, 1.62, .7), (1.95, .9, .5), (2.1, .3, .34), (2.24, .03, .3)], [.18, .17, .13, .07, .04])  # middle legs stand on the ground
    leg([(.7, 1.9, .1), (1.45, 2.5, -.3), (1.42, 2.5, -1.1), (1.2, 2.62, -1.62), (.9, 2.98, -1.9)], [.17, .16, .12, .08, .05])   # hind legs hold the ball
    return metres(t)


def _tooth(a, b, r):
    return tube([a, tuple((p + q) / 2 for p, q in zip(a, b)), b], [r, r * .7, r * .2], "black", 5, 1)


def whale_tail():
    """The tail of a southern right whale going down: broad, dark and smooth, a notch in the middle, in a ring of white water."""
    t = cm("animal_whale_tail_a", 75, .8)
    f = Flesh()
    f.tube([(0, 2, 10), (0, 40, 10), (0, 90, 6), (0, 122, 0), (0, 146, -5)], [(38, 52), (28, 40), (19, 25), (17, 14), (18, 9)], 9, helper=(0, 0, 1))
    f.tube([(0, 134, -4), (36, 145, -6), (80, 156, -10), (124, 162, -13), (164, 158, -12), (194, 145, -7), (208, 131, -1)], [(25, 9), (30, 8.4), (27, 7), (21, 5.6), (14, 4.4), (7, 3.2), (2.8, 2.2)], 6, both=True, helper=(0, 0, 1))
    f.floor = 0
    t.add(f.skin("charcoal", [], cell=4.6, faces=2400, shade=lambda x, y, z: .02 + .035 * np.sin(np.abs(x) * .13 + y * .05) + .05 * np.clip((y - 120) / 60, 0, 1)))
    n, rnd = 40, np.random.default_rng(8)
    wild = rnd.uniform(-1, 1, n)
    ring = lambda r, y, w: [((r + w * (.5 * math.sin(3 * a + 1) + .5 * wild[i])) * 1.12 * math.cos(a), y, 6 + (r + w * (.5 * math.sin(3 * a + 1) + .5 * wild[i])) * .92 * math.sin(a)) for i, a in ((i, math.tau * i / n) for i in range(n))]
    part, rows = m.new_part(), [(ring(112, 0, 9), None, 0), (ring(112, 6, 9), "sky", -.20), (ring(88, 6, 8), "sky", -.20), (ring(80, 6, 8), "sign_white", -.04), (ring(66, 6, 7), "sky", -.08), (ring(57, 6, 6), "sign_white", -.02), (ring(30, 6, 0), "sign_white", -.06)]
    fs = [m.Face(rows[0][0], "sky", -.20, "main", False, part), m.Face(rows[-1][0][::-1], "sign_white", -.06, "main", False, part)]
    for (a, _, _), (b, sw, tone) in zip(rows, rows[1:]):
        fs += [m.Face([a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]], sw, tone, "main", False, part) for i in range(n)]
    t.add(m.outward(fs))
    for i in range(15):                                       # foam thrown up round it: soft heaps, with a few jets between them
        a = math.tau * (i + .35 * math.sin(i * 5)) / 15
        k = (1, .66, .85, .55, .95)[i % 5]
        x, z = 45 * math.cos(a), 9 + 56 * math.sin(a)
        t.add(m.blob((x, 6 + 5 * k, z), (15 * k, 13 * k, 15 * k), "sign_white", subdiv=1, jitter=.10, seed=i, smooth=True))
        if i % 2 == 0:
            c, d = math.cos(a + .2), math.sin(a + .2)
            x, z, h = 44 * c, 9 + 54 * d, 20 + 14 * ((i * 7) % 5) / 4
            t.add(limb([(x, 5, z), (x + 5 * c, 6 + h * .6, z + 5 * d), (x + 13 * c, 6 + h, z + 13 * d)], [7, 4.6, 1.2], "sign_white", 6))
    return metres(t)


THINGS = {
    "animal_calf_nguni_a": calf, "animal_lamb_a": lamb, "animal_kid_goat_a": kid, "animal_dog_lying_a": dog_lying, "animal_hen_chicks_a": hen_chicks,
    "animal_baboon_a": baboon, "animal_pangolin_a": pangolin, "animal_pigeon_a": pigeons, "animal_vulture_a": vulture, "animal_dungbeetle_a": dung_beetle,
    "animal_whale_tail_a": whale_tail,
    "animal_impala_a": impala, "animal_elephant_calf_a": elephant_calf, "animal_hyena_a": hyena,
}
