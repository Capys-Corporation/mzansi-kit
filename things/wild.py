"""More animals of farm, bush, coast and town, in centimetres, facing +z."""
import math

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.animals import cat_face, cat_head, coat, ears, eyes, feather, feathers, feet, hooves, legs, locks, near, nostrils, paw, seam, tube, twin
from things.common import cm, metres
from things.plants import limb


def four(f, front, back, k):
    """Two pairs of legs. Each leg: [(y, z, across, along), ...] from the top down, with x first."""
    for x, rows in (front, back):
        f.tube([(x, y, z) for y, z, _, _ in rows], [(a, b) for _, _, a, b in rows], k, both=True)


def nails(t, f, x, z, r, sw, n=4, size=1.0, y=1.0):
    for i in range(n):
        q = math.radians(-48 + 96 * i / (n - 1))
        t.add(twin(m.blob((x + r * math.sin(q), y, z + r * math.cos(q)), (size, size * .9, size * 1.1), sw, subdiv=1, smooth=True)))


def horse():
    t = cm("animal_horse_a", 75, .5)
    f = Flesh()
    f.tube([(0, 122, -70), (0, 124, -52), (0, 114, -18), (0, 113, 12), (0, 120, 40), (0, 123, 54)], [(12, 14), (21, 23), (23.4, 26.4), (23.6, 27.4), (19, 26), (12, 19)], 6)
    f.tube([(0, 124, 40), (0, 145, 60), (0, 161, 73)], [(10.4, 24), (8, 15.6), (7.2, 11)], 10)
    f.tube([(0, 165, 72), (0, 158, 84), (0, 144, 98), (0, 135, 106)], [(7.6, 9.4), (7.8, 10), (5.8, 7.4), (5.6, 5.8)], 5)
    f.ball((3, 154, 80), (5, 9, 10), 4, both=True).ball((4.6, 162.6, 82), (3, 2.2, 4.6), 2, both=True).ball((0, 133.6, 107), (5.8, 5, 5), 3)
    f.ball((11, 114, 42), (8.6, 22, 13), 8, turn=-12, both=True)
    f.ball((11.5, 115, -52), (11.6, 23, 20), 8, both=True)
    a, b = legs(f, 12, 45, 92, 4.2), legs(f, 13, -50, 97, 4.4, True)
    socks = lambda x, y, z: np.where(z < 0, 27, 15) - y
    blaze = lambda x, y, z: np.minimum(2.1 - np.abs(x), (z - 80) * .72 + (y - 160) * .7 + 3)
    muzzle = lambda x, y, z: np.minimum((z - 100) * .7 - (y - 140) * .7, y - 120)
    t.add(f.skin("skin_dark", [("skin_deep", muzzle), ("sign_white", blaze), ("sign_white", socks)], cell=2.2, faces=3700, shade=coat(90, 146, .06, .06, .10)))
    locks(t, f, [(0, 142, 34), (0, 158, 48), (0, 172, 62), (0, 176, 72)], 12, 7, 4.6, "black", (2.6, 0, 0), .5)
    t.add(tube([(0, 172, 74), (.6, 170, 84), (1.0, 160, 91)], [(3.4, 2.2), (3.0, 1.3), .4], "black", 6))
    g = Flesh()
    g.tube([(0, 131, -78), (0, 126, -89), (0, 104, -95), (0, 76, -94), (0, 54, -91)], [(3, 3), (4.6, 4.4), (6.4, 5.4), (5.6, 5), (1.4, 1.4)], 2)
    for x, z in ((3.4, 2), (-3.4, 2), (3, -3), (-3, -3), (0, -4.6), (0, 4)):
        g.tube([(x * .5, 118, -91 + z * .5), (x * 1.2, 92, -95 + z), (x * 1.0, 62, -93 + z), (x * .6, 47 + abs(x), -91 + z * .4)], [2.2, 2.8, 2.2, .7], .7)
    t.add(g.skin("black", [], cell=1.5, faces=900))
    eyes(t, f, 7.6, 160, 83, 2.5, lid="skin_dark")
    nostrils(t, f, 3.6, 137.4, 113, 1.4)
    seam(t, f, [(0, 130.6, 113), (4, 131.4, 109), (5.6, 135, 101)], .4, "black", both=True)
    ears(t, [(4, 171, 71), (5.8, 179.6, 71), (5.4, 188, 73.4)], 3.6, "skin_dark", "skin_deep", .4)
    hooves(t, 12, a, 4.7, 8, split=False)
    hooves(t, 13, b, 4.7, 8, split=False)
    return metres(t)


def pig():
    t = cm("animal_pig_a", 75, .45)
    f = Flesh()
    f.tube([(0, 47, -50), (0, 48, -36), (0, 44, -10), (0, 43, 12), (0, 46, 32), (0, 47, 44)], [(10, 12), (17.6, 18.6), (20.6, 21.6), (20.6, 21.6), (18, 19), (14, 15)], 5)
    f.tube([(0, 48, 44), (0, 45.6, 55), (0, 40, 64), (0, 38.6, 67.4)], [(12, 13), (9, 9.8), (6.2, 6.2), (5.2, 5.0)], 5)
    f.ball((6, 38, 53), (6.4, 7.6, 9), 4, both=True)
    f.ball((0, 34, 62), (4.6, 3.4, 6), 2)
    f.ball((11, 44, -32), (10.4, 16, 15), 6, both=True)
    f.ball((11, 42, 28), (9.4, 14.6, 12), 6, both=True)
    four(f, (11.5, [(34, 28, 7.4, 8.6), (22, 29, 5.0, 5.6), (15, 29.4, 4.4, 4.8), (8, 29, 3.6, 3.9), (4, 30, 3.8, 4.1)]), (12, [(35, -32, 8.4, 10.6), (24, -28.4, 5.8, 7.4), (15.5, -34, 4.2, 5.0), (9, -34.4, 3.6, 4.0), (4, -33, 3.8, 4.1)]), 4)
    a, b = 29.8, -33.2
    dark = near([(14, 54, -26, 12), (-12, 58, 6, 11), (9, 37, 8, 8), (-17, 42, -34, 9), (6, 57, 42, 7), (-17, 44, 26, 6)], .8, 7)
    t.add(f.skin("skin_light", [("charcoal", dark)], cell=1.7, faces=3500, shade=coat(28, 64, .03, .02, .08)))
    t.add(tube([(0, 38.4, 69), (0, 38.4, 73.2), (0, 38.3, 74.4)], [(6.0, 5.4), (6.5, 5.9), (5.7, 5.1)], "pink", 14, 2))
    t.add(twin(m.blob((2.1, 38.6, 74.2), (1.15, 1.6, .7), "maroon", subdiv=1, smooth=True)))
    eyes(t, f, 7.8, 51, 57, 1.5, lid="skin_light")
    seam(t, f, [(0, 33.2, 72), (3.6, 33.2, 68), (7.4, 35.6, 61)], .42, "maroon", both=True)
    ears(t, [(7, 56, 46), (12.4, 61.4, 50.0), (16.2, 60.0, 57.6)], 6.0, "skin_light", "pink", .22, 4)
    hooves(t, 11.5, a, 4.0, 5.4)
    hooves(t, 12, b, 4.0, 5.4)
    curl = [(0, 54, -52), (0, 55, -60)] + [(3.0 * math.sin(q), 58.4 - 3.4 * math.cos(q), -63.6 - .75 * q) for q in [.35 + i * .8 for i in range(9)]]
    t.add(tube(curl, [2.0, 1.6] + [1.3] * 6 + [1.0, .8, .3], "skin_light", 6, 2))
    return metres(t)


def duck():
    t = cm("animal_duck_a", 75, .3)
    f = Flesh()
    f.tube([(0, 20.4, -20), (0, 17, -13), (0, 13.5, -3), (0, 13.8, 6), (0, 18.4, 11), (0, 26, 11.6), (0, 30, 12.4)], [(2.4, 1.4), (5.6, 4.6), (8.0, 7.2), (7.4, 7.2), (4.8, 5.2), (3.1, 3.3), (3, 3)], 3)
    f.ball((0, 32.2, 13.6), (3.5, 3.5, 4.2), 1.5).ball((2, 31.4, 15.4), (1.8, 1.9, 2), 1, both=True)
    f.ball((3.4, 9.6, .6), (2.2, 3, 2.6), 1.4, both=True)
    t.add(f.skin("sign_white", [], cell=.72, faces=2000, shade=lambda x, y, z: -.05 * np.clip((13 - y) / 6, 0, 1) + .03 * np.sin(z * 1.4 + y * .8) * np.sin(y * 1.3)))
    row = [(13.4 + 1.3 * i, -1 - .7 * i, 14.6 + 1.3 * i, -18.4 - .4 * i, 1.5, ("sign_white", -.10 + .02 * i), 3.0 - .6 * i) for i in range(4)]
    row += [(13.4 + 1.6 * i, 5 - .7 * i, 14.4 + 1.6 * i, -8 - 1.0 * i, 1.7, ("sign_white", -.03 if i % 2 else .0)) for i in range(4)]
    feathers(t, f, row, .06)
    for x, z in ((0, -27), (1.5, -26)):                       # tail feathers and the curl of a drake
        q = tube([(x * .4, 19.4, -16), (x * .8, 21, -21.6), (x, 23.4, z)], [(1.3, .5), (1.6, .4), (.7, .2)], "sign_white", 6, 2, helper=(0, 1, 0))
        t.add(twin(q) if x else q)
    t.add(tube([(0, 21, -18), (0, 24.4, -21.6), (0, 27, -20.4), (0, 26.4, -18)], [.8, .7, .6, .2], "sign_white", 6, 4))
    t.add(tube([(0, 32, 15), (0, 31.2, 19), (0, 30.7, 22), (0, 30.9, 23.6)], [(1.9, 1.7), (1.8, 1.05), (2.0, .6), (1.3, .3)], "orange", 10, helper=(0, 1, 0)))
    t.add(twin(m.blob((.75, 32.4, 19), (.28, .2, .5), "skin_deep", subdiv=1, smooth=True)))
    seam(t, f, [(0, 30.4, 19), (2.4, 30.4, 17), (3.2, 30.8, 15.6)], .16, "orange", both=True)
    eyes(t, f, 3, 33.4, 15.2, .66, lid="sign_white")
    for s in (1, -1):
        t.add(tube([(3.4 * s, 9, 1), (3.6 * s, 4, 1), (3.6 * s, 1.4, 1.6)], [1, .8, .8], "orange", 7))
        t.add(m.move(_web(3.0, 7.0), 3.6 * s, 0, .4))
    return metres(t)


def fin(points, radii, sw, up=False, steps=5, sides=10, colour=None):
    """A flat fin with a round front edge, standing up or lying out. radii: (half length front to back, half thickness)."""
    pts, rad = curve(points, radii, steps)
    if up:                                                    # the ring starts across the body: thickness first
        return limb(pts, [(b, a) for a, b in rad], sw, sides, colour=colour, helper=(0, 0, 1))
    return limb(pts, rad, sw, sides, colour=colour, helper=(0, 1, 0))


def shark():
    t = cm("animal_shark_a", 75, .5)
    f = Flesh()
    f.tube([(0, 62, 142), (0, 61, 118), (0, 58, 72), (0, 57, 20), (0, 60, -50), (0, 62, -108), (0, 63, -138)], [(5, 5), (18, 16), (31, 30), (36, 37), (25, 27), (9, 10), (3, 4)], 6, steps=5)
    f.ball((0, 48, 108), (15, 9, 22), 8)                                              # the jaw
    under = lambda x, y, z: 54 + 3.0 * np.sin(z * .075) + 1.6 * np.sin(z * .19 + 1) - y - np.maximum(0, -z - 108) * .5 - np.maximum(0, np.abs(x) - 34) * .5
    t.add(f.skin("steel", [("sign_white", under)], cell=2.7, faces=3250, shade=lambda x, y, z: -.16 * np.clip((y - 64) / 26, 0, 1)))
    for a, b in (([(0, 62, -116), (0, 82, -138), (0, 102, -156), (0, 118, -170)], [(17, 3.6), (14, 3), (8, 2), (2, .8)]), ([(0, 60, -118), (0, 42, -140), (0, 28, -153), (0, 20, -160)], [(14, 3.4), (11, 2.6), (6, 1.7), (1.6, .7)]),
                 ([(0, 78, 30), (0, 100, 14), (0, 122, -4), (0, 133, -16)], [(30, 5.4), (21, 4), (10, 2.4), (2.4, .9)]), ([(0, 70, -86), (0, 79, -93), (0, 86, -101)], [(9, 2.2), (5, 1.5), (1.4, .6)])):
        t.add(fin(a, b, "steel", up=True))
    t.add(twin(fin([(20, 45, 52), (48, 35, 36), (76, 25, 13), (92, 19.6, -2)], [(21, 5.4), (17, 4), (9.6, 2.4), (2.2, .9)], "steel", colour=lambda i, k: "charcoal" if i > 12 else ("sign_white" if k in (3, 4, 5, 6) else "steel"))))
    t.add(twin(fin([(7, 42, -70), (15, 36, -82), (22, 31, -94)], [(10, 3), (7, 2), (1.6, .7)], "sign_white")))
    for i in range(5):                                        # five gill slits
        z = 80 - 6.4 * i
        seam(t, f, [(30, 72 - .6 * i, z - 1.2), (38, 60, z), (34, 50, z + 1.6)], .75, "charcoal", both=True)
    line = [(0, 47.0, 134), (8, 45.6, 129), (15, 42.6, 119), (19, 39.4, 107), (20.4, 40.4, 99)]
    seam(t, f, line, 1.3, "maroon", both=True)
    pts = np.array(curve(line, [1] * 5, 12)[0])
    for i in range(3, len(pts) - 6, 5):                       # upper and lower teeth along the lip
        (x, y, z), n = f.on(*pts[i])
        for s, at in ((-1, .6), (1, -.7)):
            t.add(twin(tube([(x - n[0] * .6, y + at, z - n[2] * .6), (x + n[0] * .6, y + at + s * 2.2, z + n[2] * .6)], [(1.0, .5), .1], "cream", 5, 1)))
    eyes(t, f, 22, 66, 114, 2.8, lid=None)
    nostrils(t, f, 8, 58, 136, 1.4, "charcoal", .8)
    t.add(tube([(0, 0, 10), (0, 12, 10), (0, 24, 10)], [(16, 16), (3, 3), (3, 3)], "steel", 12, 2))
    return metres(t)


def dolphin():
    t = cm("animal_dolphin_a", 75, .5)
    f = Flesh()
    f.tube([(0, 48, 90), (0, 56, 76), (0, 74, 46), (0, 85, 4), (0, 78, -40), (0, 58, -76), (0, 45, -94)], [(5, 6), (12.6, 14), (19, 20.6), (21.4, 22.6), (14.6, 17), (5.4, 7.4), (3, 4)], 6, steps=5)
    f.ball((0, 60.6, 82), (10.6, 10, 12), 6)                                          # the round forehead
    f.tube([(0, 47, 88), (0, 40.6, 100), (0, 36.4, 110)], [(6.2, 4.6), (4.2, 3.1), (3.0, 2.2)], 2.4)
    mid = lambda z: np.interp(z, [-96, -76, -40, 4, 44, 74, 90, 110], [38, 49, 66, 72, 62, 51, 46, 37])
    under = lambda x, y, z: mid(z) - y - np.maximum(0, -z - 58) * .5 - np.maximum(0, np.abs(x) - 20) * 9
    cape = lambda x, y, z: y - mid(z) - 13 - 5 * np.cos((z - 4) * .045) + np.maximum(0, z - 84) * 1.5
    t.add(f.skin("steel", [("sign_white", under), ("galv_dark", cape)], cell=2.1, faces=3200, shade=lambda x, y, z: -.10 * np.clip((y - mid(z) - 6) / 16, 0, 1)))
    t.add(fin([(0, 92, 18), (0, 108, 8), (0, 122, -8), (0, 129, -22)], [(24, 4.6), (17, 3.2), (9, 2), (2, .8)], "galv_dark", up=True))
    t.add(twin(fin([(10, 65, 46), (25, 51, 36), (36, 40, 23), (42, 33, 12)], [(12, 4.2), (10, 3.2), (6.6, 2.2), (1.8, .8)], "galv_dark")))
    t.add(twin(fin([(-1, 46, -88), (12, 40.6, -98), (24, 37, -109), (33, 35, -121)], [(10, 3.6), (10, 2.9), (6.4, 2), (1.6, .7)], "steel")))
    eyes(t, f, 11, 54, 79, 1.7, lid="steel")
    seam(t, f, [(0, 37.6, 113), (4, 39.4, 107), (5.4, 43.6, 97), (8.4, 48, 87), (10.4, 50.4, 81)], .5, "charcoal", both=True)
    (_, y, z), n = f.on(0, 84, 62)
    t.add(m.blob((0, y, z), (2.0, .6, 1.2), "charcoal", subdiv=1, smooth=True))       # the blow hole
    t.add(tube([(0, 0, 0), (0, 12, 0), (0, 66, 0)], [(16, 16), (2.6, 2.6), (2.6, 2.6)], "steel", 12, 2))
    return metres(t)


def seal():
    t = cm("animal_seal_a", 75, .5)
    f = Flesh()
    f.tube([(0, 11, -86), (0, 17, -62), (0, 27, -24), (0, 40, 8), (0, 60, 28), (0, 77, 37)], [(8, 7), (16, 14), (25, 23), (25, 25), (16.6, 18), (10.6, 11.4)], 6, steps=4)
    f.ball((0, 85, 42), (10, 10, 12.4), 4).tube([(0, 83, 50), (0, 81, 58)], [(6.8, 5.8), (4.8, 4.0)], 4).ball((3, 79.4, 57), (3.6, 3, 4), 2, both=True)
    f.tube([(15, 38, 16), (31, 20, 22), (41, 7, 17), (57, 2.6, 2)], [(10, 8), (11, 5), (10.6, 3.4), (3.6, 1.7)], 5, both=True, helper=(0, 1, 0), steps=5)
    f.tube([(5, 11, -80), (13, 6, -96), (20, 2.8, -116)], [(7, 5), (8, 3.4), (4.6, 1.6)], 4, both=True, helper=(0, 1, 0), steps=4)
    f.floor = 0
    t.add(f.skin("skin_deep", [], cell=2.3, faces=3500, shade=lambda x, y, z: .20 * np.clip((30 + (z + 20) * .5 - y) / 22, 0, 1) * (np.abs(x) < 26) + .10 * np.clip((z - 36) / 20, 0, 1)
                     - .12 * np.clip((np.abs(x) - 28) / 14, 0, 1) - .10 * np.clip((-z - 86) / 14, 0, 1) + .03 * np.sin(z * .32 + y * .2) * np.sin(x * .3)))
    eyes(t, f, 7.4, 88.6, 51, 2.0, lid="skin_deep")
    t.add(m.blob((0, 84.0, 61.6), (2.6, 1.9, 1.5), "black", subdiv=1, smooth=True))
    seam(t, f, [(0, 81.4, 63), (0, 79.6, 62.4)], .35, "black")
    seam(t, f, [(0, 79.4, 62), (3.6, 77.8, 59), (6.6, 78.6, 52)], .35, "black", both=True)
    ears(t, [(9.0, 88, 41), (11.6, 86, 38.6), (12.6, 82.4, 37)], 1.5, "skin_deep", "skin_deep", .5)
    for i in range(3):
        t.add(twin(tube([(3.4, 80.4 - i * .9, 59.4), (8, 79.4 - 2.2 * i, 61), (12.4, 77 - 3.4 * i, 59)], [.34, .28, .12], "cream", 5, 2)))
    return metres(t)


def butterfly():
    """Feeding on a flower, wings up and out, in our own pattern."""
    t = cm("animal_butterfly_a", 75, .2)
    t.add(tube([(0, 0, 0), (.4, 6, .2), (0, 12, 0)], [.34, .26, .24], "leaf", 6), twin(tube([(0, 3, 0), (2.2, 5, .6), (4.4, 4.6, 1)], [(.4, .2), (1.1, .2), .1], "leaf", 6, helper=(0, 1, 0))))
    for i in range(13):                                       # the petals, a little cupped
        q = math.tau * i / 13
        c, s, up = math.cos(q), math.sin(q), .16 * (i % 2)
        t.add(tube([(c * .5, 12, s * .5), (c * 2.2, 12.5 + up, s * 2.2), (c * 3.7, 12.7 + up, s * 3.7), (c * 4.5, 12.5 + up, s * 4.5)], [(.4, .16), (.78, .15), (.8, .13), (.25, .08)], ("yellow"), 6, 2, helper=(0, 1, 0)))
    t.add(m.blob((0, 12.5, 0), (1.5, .75, 1.5), "skin_deep", subdiv=2, smooth=True))
    for i in range(14):
        q, r = i * 2.4, .32 * math.sqrt(i)
        t.add(m.blob((r * math.cos(q), 13.1 - r * r * .22, r * math.sin(q)), (.17, .17, .17), "ochre", subdiv=0))
    body = Flesh()
    body.tube([(0, 13.6, -3.4), (0, 13.7, -1.6), (0, 14.1, .2)], [.26, .44, .5], .3).ball((0, 14.35, .9), (.62, .62, .85), .3).ball((0, 14.5, 2.0), (.46, .46, .44), .2)
    t.add(body.skin("charcoal", [], cell=.15, faces=420))
    t.add(twin(m.blob((.34, 14.6, 2.2), (.2, .24, .22), "skin_deep", subdiv=1, smooth=True)))
    t.add(twin(tube([(.16, 14.8, 2.2), (.9, 16.2, 3.6), (1.5, 16.8, 4.4)], [.09, .07, .07], "charcoal", 5, 3), ), twin(m.blob((1.52, 16.84, 4.46), (.16, .16, .2), "charcoal", subdiv=0)))
    for z in (.2, .8, 1.4):                                   # the feet stand on the flower
        t.add(twin(tube([(.35, 13.9, z), (.95, 13.7, z * 1.25), (1.1, 12.7, z * 1.5 - .1)], [.09, .07, .05], "charcoal", 5, 2)))
    t.add(tube([(0, 14.3, 2.3), (0, 13.7, 2.7), (0, 13.0, 1.4)], [.07, .06, .05], "charcoal", 5, 3))
    fore = [(0, 1.6), (1.4, 3.6), (4.0, 5.5), (6.2, 5.9), (7.1, 5.2), (7.0, 3.8), (6.2, 1.9), (4.6, .6), (2.4, -.1), (0, .2)]
    hind = [(0, .5), (2.6, .4), (4.8, -.2), (5.8, -1.6), (5.6, -3.2), (4.4, -4.6), (2.8, -5.0), (1.4, -4.0), (.3, -1.6)]
    smooth = lambda o: [(x, z) for x, z, _ in curve([(x, z, 0) for x, z in o] + [(o[0][0], o[0][1], 0)], [1] * (len(o) + 1), 3)[0][:-1]]
    flat = lambda o, h, sw, y=0: m.move(m.rotate(m.prism(o, -h, h, sw), "x", 90), 0, y, 0)

    def cells(root, rim, near_, far_, half):                  # the orange fields between the dark veins
        out = []
        for a, b in rim:
            w = [(root[0] + (a[0] - root[0]) * near_, root[1] + (a[1] - root[1]) * near_), (root[0] + (a[0] - root[0]) * far_, root[1] + (a[1] - root[1]) * far_),
                 (root[0] + (b[0] - root[0]) * far_, root[1] + (b[1] - root[1]) * far_), (root[0] + (b[0] - root[0]) * near_, root[1] + (b[1] - root[1]) * near_)]
            c = (sum(p[0] for p in w) / 4, sum(p[1] for p in w) / 4)
            w = [(p[0] + (c[0] - p[0]) * half / max(.3, math.dist(p, c)), p[1] + (c[1] - p[1]) * half / max(.3, math.dist(p, c))) for p in w]
            out.append(w)
        return out
    side = []
    for shape, down, root, idx in ((fore, 0, (-.6, .8), [(2.4, 4.4), (4.9, 5.7), (6.75, 5.3), (6.6, 3.5), (5.7, 1.5), (3.4, .3)]), (hind, -.16, (-.4, .2), [(3.4, .3), (5.3, -.8), (5.7, -2.6), (4.7, -4.3), (3.0, -4.8), (1.5, -4.1)])):
        side += flat(smooth(shape), .06, "charcoal", down)
        for w in cells(root, list(zip(idx, idx[1:])), .30, .82, .16):
            side += flat(w, .09, "orange", down)
        for a, b in zip(idx, idx[1:]):                        # a pale dot at the edge of each field
            c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            side += m.blob((root[0] + (c[0] - root[0]) * .91, down, root[1] + (c[1] - root[1]) * .91), (.2, .12, .2), "sign_white", subdiv=1, smooth=True)
    side = m.rotate(m.move(side, .25, 14.5, .7), "z", 36, about=(.25, 14.5, .7))
    t.add(twin(m.outward(side)))
    return metres(t)


def bee():
    t = cm("animal_bee_a", 75, .1)
    f = Flesh()
    f.tube([(0, 1.7, -2.5), (0, 1.95, -1.7), (0, 2.2, -.8), (0, 2.35, -.2)], [.14, .62, .74, .5], .2).ball((0, 2.45, .5), (.74, .74, .76), .22).ball((0, 2.25, 1.5), (.56, .54, .42), .14)
    turn = math.pi * (3 - math.sqrt(5))                       # the furry chest: soft tufts melted into the skin
    for i in range(70):
        h = 1 - 2 * (i + .5) / 70
        w = math.sqrt(1 - h * h)
        if h < .82:
            f.ball((.74 * w * math.cos(i * turn), 2.45 + .74 * w * math.sin(i * turn), .5 + .74 * h), (.15, .15, .15), .035)
    bands = lambda x, y, z: np.minimum(np.cos((z + .45 + (y - 2) * .25) * 9.6) * .3 + .02, -.18 - z)
    t.add(f.skin("lamp_amber", [("black", bands), ("black", lambda x, y, z: z - 1.14), ("black", lambda x, y, z: -2.1 - z)], cell=.085, faces=2600, shade=lambda x, y, z: .16 * np.clip((np.sqrt(x * x + (y - 2.45) ** 2 + (z - .5) ** 2) - .74) / .14, -1, 1) * (z > -.2)))
    t.add(twin(m.blob((.42, 2.38, 1.62), (.2, .32, .24), "skin_deep", subdiv=2, smooth=True)))
    for q in (0, 1):                                          # clear wings with dark veins
        a, b, c = (.3, 2.95, .55 - .5 * q), (1.5, 3.62 - .24 * q, .1 - .75 * q), (2.8 - .75 * q, 3.95 - .4 * q, -.5 - .95 * q)
        t.add(twin(tube([a, b, c], [(.14, .05), (.56 - .1 * q, .045), (.32, .03)], "steel", 9, 4, helper=(0, 1, 0))))
        t.add(twin(tube([a, (b[0], b[1] + .02, b[2] + .50 - .1 * q), (c[0] + .1, c[1], c[2] + .24)], [.075, .06, .035], "skin_deep", 5, 3)))
        t.add(twin(tube([a, b, c], [.07, .058, .035], "skin_deep", 5, 3)))
    for z, out in ((.95, 1.3), (.45, 1.55), (-.05, 1.35)):
        t.add(twin(tube([(.4, 2.0, z), (.95, 1.9, z * 1.4 - .05), (out, 1.0, z * 1.9 - .2), (out + .1, .08, z * 2.4 - .35)], [.11, .12, .10, .05], "black", 6, 2)))
    t.add(twin(m.blob((1.48, .8, -.42), (.17, .3, .15), "yellow", subdiv=1, smooth=True)))   # pollen on the hind legs
    t.add(twin(tube([(.16, 2.6, 1.8), (.42, 2.95, 2.25), (.6, 2.75, 2.85)], [.06, .055, .06], "black", 5, 2)))
    return metres(t)


def monkey():
    t = cm("animal_monkey_vervet_a", 75, .3)
    f = Flesh()
    f.tube([(0, 8.4, -8), (0, 16, -7), (0, 25, -3), (0, 32, 1), (0, 36, 2.6)], [(6.2, 5.6), (6.8, 6.4), (6, 6), (5, 4.8), (3.2, 3.2)], 2.5)
    f.ball((0, 41.4, 4.6), (4.6, 4.7, 4.8), 1.5).ball((0, 38.8, 9.2), (2.5, 2.2, 2.4), 1.2).ball((1.8, 43, 7.8), (1.6, 1.0, 1.4), 1, both=True)
    f.tube([(4.8, 10, -7), (8, 14.6, 2.6), (7.6, 7, 5), (7.4, 2.2, 4)], [(4.2, 4.6), 3.2, 1.8, 1.5], 2, both=True)
    f.tube([(7.4, 1.6, 3), (7.8, 1.2, 11)], [(1.6, 1.3), (1.5, .8)], 1, both=True)
    f.tube([(4.6, 32, 2), (7.0, 24, 3.4), (6.8, 17, 9), (6.0, 14.4, 12.4)], [2.2, 1.7, 1.25, 1.2], 1.6, both=True)
    f.floor = 0
    face = lambda x, y, z: 3.7 - np.sqrt(x ** 2 + ((y - 40.0) * .92) ** 2) - np.maximum(0, 7.0 - z) * 3
    white = lambda x, y, z: 5.2 - np.sqrt(x ** 2 + ((y - 41.0) * .90) ** 2) - np.maximum(0, 5.0 - z) * 3
    front = lambda x, y, z: np.minimum(np.minimum(z - 1 - np.abs(x) * .4 + (30 - y) * .18, 35 - y), y - 7) - np.maximum(0, np.abs(x) - 4)
    hands = lambda x, y, z: np.maximum(np.maximum(3.0 - y, z - 11.0 - np.maximum(0, y - 20) * 9), -1)
    t.add(f.skin("concrete_dark", [("sign_white", front), ("sign_white", white), ("charcoal", face), ("charcoal", hands)], cell=.72, faces=3700, shade=coat(8, 40, .12, .04, 0, .04)))
    for i in range(4):                                        # fingers and toes
        t.add(twin(tube([(5.0 + i * .7, 14.4, 12.6), (4.8 + i * .75, 13.6, 14.4), (4.8 + i * .7, 11.8, 14.6)], [.45, .4, .25], "charcoal", 5, 2)))
        t.add(twin(tube([(6.6 + i * .8, 1.0, 10.4), (6.4 + i * .95, 1.1, 12.8), (6.4 + i * .98, .4, 14.2)], [.55, .45, .25], "charcoal", 5, 2)))
    eyes(t, f, 1.7, 41.5, 9, .62, "lamp_amber", False, .1, lid="charcoal")
    eyes(t, f, 1.7, 41.5, 9.4, .34, "black", True, .75)
    nostrils(t, f, .55, 39.4, 12, .26, "black", 1)
    seam(t, f, [(0, 37.8, 12), (1.6, 37.6, 11), (2.6, 38.2, 9.4)], .14, "ash", both=True)
    ears(t, [(4.0, 41.4, 3.6), (5.4, 42.2, 3.2), (6.1, 42.8, 3.0)], 1.6, "charcoal", "charcoal", .4)
    t.add(tube([(0, 10, -11), (0, 5, -17), (1, 1.7, -25), (5, 1.4, -34), (13, 1.4, -40), (21, 1.4, -41)], [2.0, 1.6, 1.35, 1.2, 1.1, .7], "concrete_dark", 9, 4, colour=lambda q, i: "charcoal" if q > .85 else "concrete_dark"))
    return metres(t)


def _web(wide, long, sw="orange"):
    """A webbed foot: three toes with skin between."""
    f = Flesh()
    f.tube([(0, .9, 0), (0, .6, long * .6), (0, .45, long)], [(1.0, .8), (wide * .62, .45), (wide * .8, .3)], .6)
    for a in (-24, 0, 24):
        q = math.radians(a)
        f.tube([(0, .8, 0), (long * 1.05 * math.sin(q), .5, long * 1.05 * math.cos(q))], [.7, .42], .6)
    return f.skin(sw, [], cell=.42, faces=240)


def _cat(name, k, fur, paint, tail, eye, lean=1.0, head=1.0, faces=4200, cell=1.35, leg=1.0):
    """The spotted cats share a body; sizes in centimetres of a leopard. paint(k, f) gives the coat."""
    t = cm(name, 75, .5)
    f = Flesh()
    P = lambda rows: [tuple(v * k for v in r) for r in rows]
    f.tube(P([(0, 58, -47), (0, 60, -36), (0, 55, -12), (0, 56, 8), (0, 61, 26), (0, 63, 35)]),
           [(6 * k, 8 * k), (10 * k * lean, 12.4 * k), (10 * k * lean, 11.8 * k), (11.6 * k * lean, 15 * k), (10.6 * k * lean, 14.6 * k), (7.4 * k, 10.6 * k)], 4 * k)
    f.tube(P([(0, 64, 30), (0, 71, 40), (0, 75, 47)]), [(7.4 * k, 10.4 * k), (6.4 * k, 8 * k), (6.4 * k, 7 * k)], 6 * k)
    hy, hz, hk = 77 * k, 50 * k, 1.12 * k * head
    cat_head(f, hy, hz, hk)
    f.ball((6.2 * k, 58 * k, 25 * k), (4.8 * k, 12.4 * k, 8.6 * k), 5 * k, turn=-12, both=True)
    f.ball((6.2 * k, 57 * k, -34 * k), (5.6 * k, 12.6 * k, 12 * k), 5 * k, both=True)
    four(f, (7 * k, [(47 * k, 27 * k, 5.4 * leg * k, 6.6 * k), (36 * k, 25.6 * k, 4.4 * leg * k, 5.2 * k), (28 * k, 27.4 * k, 3.7 * leg * k, 4.0 * k), (22 * k, 28 * k, 3.5 * leg * k, 3.7 * k), (10 * k, 26.4 * k, 3.0 * leg * k, 3.2 * k), (5 * k, 26.4 * k, 3.4 * leg * k, 3.5 * k)]),
         (7.6 * k, [(49 * k, -33 * k, 5.8 * k, 9.4 * k), (38 * k, -27 * k, 4.8 * leg * k, 7 * k), (29 * k, -32 * k, 3.5 * leg * k, 4.6 * k), (21.6 * k, -40 * k, 2.9 * leg * k, 3.8 * k), (11 * k, -38.6 * k, 2.9 * leg * k, 3.2 * k), (5 * k, -37.4 * k, 3.3 * leg * k, 3.5 * k)]), 3.2 * k)
    paw(f, 7 * k, 27 * k, 3.9 * leg * k, 6.6 * k)
    paw(f, 7.6 * k, -37 * k, 3.7 * leg * k, 6.4 * k)
    under = lambda x, y, z: np.minimum(np.minimum(47.5 * k + (z / 20 / k) ** 2 * 1.4 * k - y, y - 41 * k), 22 * k - np.abs(z + 2 * k)) - np.maximum(0, np.abs(x) - 6 * k)
    lips = near([(1.7 * hk, hy - 3.7 * hk, hz + 11 * hk, 3.0 * hk, 1), (0, hy - 6 * hk, hz + 8.6 * hk, 3.4 * hk)])
    chest = lambda x, y, z: np.minimum(np.minimum(4.6 * k - np.abs(x) * 1.05 - np.maximum(0, 58 * k - y) * .5, z - 34 * k), 76 * k - y)
    t.add(f.skin(fur, [("cream", under), ("cream", chest), *paint(k, f, (hy, hz, hk)), ("cream", lips)], cell=cell * k, faces=faces, shade=coat(44 * k, 74 * k, .10, .06, .06)))
    cat_face(t, f, hy, hz, hk, fur, eye, "black")
    ears(t, [(4.7 * hk, hy + 4.6 * hk, hz - 1.4 * hk), (5.9 * hk, hy + 7.6 * hk, hz - 1.4 * hk), (6.2 * hk, hy + 9.8 * hk, hz - 1.2 * hk)], 2.9 * hk, fur, "cream", .40)
    t.add(tail(k))
    return t


def _spots(k, f, n, r, seed=3, ring=0.0, low=30, gap=6.0, neck=True, legs=3):
    """Spots spread evenly over a body: seeds round the spine, never two close together, each brought to the skin of f.
    ring: how much of the middle stays the colour of the coat (a rosette, open on one side)."""
    rnd = np.random.default_rng(seed)
    big, small = [], []
    a = rnd.uniform(-2.5, 2.5, 1500)
    many = f.onto(np.stack([14 * k * np.sin(a), 58 * k + 15 * k * np.cos(a), rnd.uniform(-48, 34, 1500) * k], 1))[0]
    for p in many:
        if p[1] >= low * k and len(big) < n and all(np.linalg.norm(p - q) >= gap * k for q in big):
            big.append(p)
    for s in (1, -1):                                         # down the legs
        for z0 in (27, -33):
            for i in range(legs + 1):
                for b in range(3):
                    a = math.tau * (b + .5 * (i % 2)) / 3 + .6
                    small.append(np.array([(7.2 * s + 4.4 * math.sin(a)) * k, (45 - 26 / legs * i) * k, (z0 + (3 if z0 > 0 else -5 * (i > 1)) + 5 * math.cos(a)) * k]))
        if neck:                                              # and up the neck to the crown
            for i, (y, z) in enumerate(((68, 34), (73, 40), (78, 43), (70, 40), (64, 38), (84, 48), (85, 53))):
                small.append(np.array([(5 if i < 5 else 2.2) * s * k, y * k, z * k]))
    on = lambda rows: f.onto(rows)[0]
    small = on(small)
    big = np.array([p for p in big if np.linalg.norm(small - p, axis=1).min() > gap * k * .8])
    size = r * k * (1 + .18 * np.sin(np.arange(len(big)) * 2.4))
    way = np.arange(len(big)) * 2.4

    def g(x, y, z):
        p = np.stack([x, y, z], 1)
        away = p[:, None, :] - big[None]
        d = np.sqrt((away ** 2).sum(2))
        out = size[None] - d
        if ring:
            gap_ = away[:, :, 2] * np.cos(way) + away[:, :, 1] * np.sin(way)   # the open side
            out = np.minimum(out, np.maximum(d - size[None] * ring, -9) - np.maximum(0, gap_ - size[None] * .55) * 2.4)
        s = np.sqrt(((p[:, None, :] - small[None]) ** 2).sum(2))
        return np.maximum(out.max(1), (r * k * (.62 if ring else .8) - s).max(1))
    return g


def leopard():
    long = lambda k: tube([(0, 61 * k, -44 * k), (0, 59 * k, -53 * k), (0, 48 * k, -62 * k), (0, 28 * k, -68 * k), (0, 17 * k, -78 * k), (0, 22 * k, -90 * k), (0, 32 * k, -93 * k)],
                          [4 * k, 3.4 * k, 2.9 * k, 2.7 * k, 2.7 * k, 2.5 * k, 1.2 * k], "bread", 9, 5, colour=lambda q, i: "black" if q > .30 and int(q * 24) % 3 == 0 else "bread")
    return metres(_cat("animal_leopard_a", 1.0, "bread", lambda k, f, h: [("black", _spots(k, f, 60, 3.1, gap=7.3, ring=.52))], long, "lime", head=1.06, cell=1.15, faces=5500, leg=1.08))


def cheetah():
    def paint(k, f, h):
        hy, hz, hk = h
        tears = lambda x, y, z: np.minimum(.62 * hk - np.abs(np.abs(x) - (2.0 * hk + np.maximum(0, y - hy + 2 * hk) * .22)), np.minimum(z - hz - 6 * hk, np.minimum(hy + 1.2 * hk - y, y - hy + 4.4 * hk)))
        return [("black", _spots(k, f, 120, 1.45, seed=8, gap=5.2, legs=4)), ("black", tears)]
    long = lambda k: tube([(0, 61 * k, -44 * k), (0, 58 * k, -53 * k), (0, 47 * k, -60 * k), (0, 28 * k, -65 * k), (0, 18 * k, -74 * k), (0, 21 * k, -87 * k)],
                          [3.4 * k, 2.8 * k, 2.4 * k, 2.2 * k, 2.3 * k, 1.6 * k], "sand", 9, 5, colour=lambda q, i: "black" if .5 < q < .92 and int(q * 24) % 3 == 0 else ("sign_white" if q > .92 else "sand"))
    return metres(_cat("animal_cheetah_a", 1.08, "sand", paint, long, "lamp_amber", lean=.82, head=.92, cell=1.2, faces=5800, leg=.9))


def buffalo():
    t = cm("animal_buffalo_a", 75, .6)
    f = Flesh()
    f.tube([(0, 112, -84), (0, 114, -66), (0, 104, -24), (0, 102, 14), (0, 113, 48), (0, 112, 68)], [(16, 20), (30, 34), (36, 42), (38, 45), (32, 42), (21, 30)], 8)
    f.tube([(0, 110, 60), (0, 111, 82), (0, 112, 92)], [(19, 28), (15.6, 21), (14, 16)], 9)
    f.tube([(0, 116, 92), (0, 105, 106), (0, 92, 118), (0, 86, 125)], [(13.4, 14.4), (12.6, 14), (10.4, 11), (11, 9.4)], 6)
    f.ball((0, 82, 126), (10.6, 7, 7), 4).ball((9, 111, 102), (5, 4, 7), 4, both=True)
    f.ball((17, 104, 46), (11.6, 28, 16), 10, both=True)
    f.ball((18, 106, -62), (13.4, 27, 21), 10, both=True)
    a, b = legs(f, 18, 48, 78, 6.2), legs(f, 19, -62, 84, 6.4, True)

    def dust(x, y, z):                                        # folds of the neck, a dusty belly and back
        line = lambda d, w: np.exp(-(d / w) ** 2)
        return .10 * np.clip((y - 128) / 20, 0, 1) + .06 * np.clip((70 - y) / 50, 0, 1) + .05 * np.sin(x * .21 + z * .13) * np.sin(y * .17 - z * .08) \
            - .10 * (line(z - 70 - (y - 110) * .15, 2.6) + line(z - 80 - (y - 110) * .15, 2.4) + line(z + 52 + (y - 100) * .1, 3) * (y > 74)) * np.clip(np.abs(x) / 14, 0, 1)
    t.add(f.skin("charcoal", [], cell=2.9, faces=4060, shade=dust))
    (_, y, z), n = f.on(0, 88, 150)
    t.add(m.blob((0, y, z - 1.0), (7.6, 4.6, 2.6), "black", subdiv=2, smooth=True))
    nostrils(t, f, 6.4, 88.6, 140, 2.0, "black")
    seam(t, f, [(0, 78.6, 138), (7, 79, 132), (10.6, 83, 119)], .7, "black", both=True)
    horn = tube([(1.0, 126.3, 93), (13, 127.2, 92), (27, 113, 88), (43, 107, 84), (54, 118, 82), (51, 133, 84), (43, 139, 87)], [(9.4, 11), (9, 9), 6.4, 5.2, 4.2, 2.6, .8], "steel", 10, 4, colour=lambda q, i: "ash" if q < .35 else ("galv_dark" if q < .75 else "charcoal"))
    t.add(twin(horn))
    eyes(t, f, 12, 109, 105, 2.9, lid="charcoal")
    ears(t, [(13, 107.6, 92), (28, 97, 88.4), (39, 84.4, 90)], 8.3, "charcoal", "ash", .30)
    hooves(t, 18, a, 7.2, 12, "black")
    hooves(t, 19, b, 7.2, 12, "black")
    t.add(tube([(0, 121, -94), (0, 112, -107), (0, 80, -110), (0, 62, -108), (0, 52, -108), (0, 30, -107)], [5.4, 3.4, 2.4, 2.2, 5, .8], "charcoal", 8, colour=lambda q, i: "black" if q > .62 else "charcoal"))
    return metres(t)


def warthog():
    t = cm("animal_warthog_a", 75, .4)
    f = Flesh()
    f.tube([(0, 50, -38), (0, 51, -28), (0, 46.4, -6), (0, 46.4, 14), (0, 51, 28), (0, 51, 36)], [(6.6, 8), (11.8, 13.2), (13.8, 15.6), (13.8, 16.4), (12.4, 15.6), (9.6, 12)], 4)
    f.tube([(0, 52, 33), (0, 50.4, 45), (0, 42, 57), (0, 35.6, 67)], [(10, 11.4), (10.4, 10.6), (7, 7.2), (6.4, 5.4)], 4)
    f.ball((10.4, 44.4, 50), (4.0, 3.0, 3.2), 1.6, both=True).ball((6.8, 42.6, 58.4), (2.6, 2.4, 2.4), 1.2, both=True).ball((5.4, 57, 47), (3, 2, 3.6), 2, both=True)
    f.ball((0, 31.6, 62), (4.4, 2.8, 6), 2)
    f.ball((7.4, 48, 25), (5.8, 12.4, 8.6), 4, both=True)
    f.ball((7.6, 49, -27), (6.8, 12.4, 12), 4, both=True)
    a, b = legs(f, 8, 26, 34, 2.4), legs(f, 8.4, -27, 37, 2.45, True)
    t.add(f.skin("bark", [], cell=1.4, faces=3600, shade=coat(32, 60, .10, .05, .10, .04)))
    t.add(tube([(0, 35.4, 66.6), (0, 35.2, 71.6), (0, 35.1, 72.6)], [(6.2, 5.0), (6.6, 5.4), (5.8, 4.6)], "charcoal", 12, 2), twin(m.blob((2.2, 35.4, 72.6), (1.1, 1.5, .6), "black", subdiv=1, smooth=True)))
    seam(t, f, [(0, 30, 70), (4, 30.4, 66), (6.6, 34, 58)], .4, "black", both=True)
    t.add(twin(tube([(4.6, 33, 63), (10, 33.6, 66), (13.4, 40, 65), (10.6, 47, 61.6)], [2.1, 2.0, 1.5, .25], "cream", 8, 4)), twin(tube([(4.8, 31.6, 61), (8.6, 32.6, 62), (9.8, 36.4, 61.6)], [1.4, 1.1, .2], "cream", 7, 3)))
    eyes(t, f, 7.6, 55.4, 49.4, 1.5, lid="bark")
    ears(t, [(6.6, 57.6, 40), (11.6, 62.6, 38), (15, 69, 39)], 4.4, "bark", "skin_mid", .34)
    locks(t, f, [(0, 66, 42), (0, 72, 30), (0, 70, 16), (0, 66, 0), (0, 64, -14)], 15, 9.4, 2.7, "skin_deep", (3.2, -1.4, -4.4), .5)
    locks(t, f, [(0, 66, 42), (0, 72, 30), (0, 70, 16), (0, 66, 0)], 11, 9.0, 2.5, "skin_dark", (-3.2, -1.4, -4.0), .5)
    hooves(t, 8, a, 2.6, 4, "charcoal")
    hooves(t, 8.4, b, 2.6, 4, "charcoal")
    t.add(tube([(0, 56, -39), (0, 62, -46), (0, 78, -49), (0, 86, -48), (0, 90, -48.6), (0, 96, -51)], [2.0, 1.3, .8, .8, 2.0, .3], "bark", 7, colour=lambda q, i: "black" if q > .68 else "bark"))
    return metres(t)


def secretary():
    t = cm("animal_secretarybird_a", 75, .35)
    f = Flesh()
    f.tube([(0, 81, -22), (0, 84, -11), (0, 84, 2), (0, 88, 12)], [(4.4, 4.4), (9.6, 9.8), (10.6, 11.2), (6, 6.8)], 3)
    f.tube([(0, 88, 8), (0, 98, 14), (0, 109, 16)], [5.4, 3.7, 3.0], 2.6)
    f.ball((0, 113.6, 17.6), (3.7, 3.7, 4.6), 1.3)
    f.tube([(4.4, 78, 0), (4.6, 68, 1), (4.5, 59, -1)], [(5.4, 7.4), (4.6, 5.8), (1.9, 2.1)], 2.4, both=True)       # black breeches down to the knee
    dark = lambda x, y, z: 75 + 1.0 * np.sin(z * 1.1 + x) - y
    mask = lambda x, y, z: np.minimum(np.abs(x) - 1.3, 2.9 - np.sqrt((y - 114.2) ** 2 + (z - 19.8) ** 2 * .8))
    t.add(f.skin("galv", [("black", dark), ("orange", mask)], cell=.95, faces=2600, shade=lambda x, y, z: -.12 * np.clip((y - 82) / 10, 0, 1) * (y < 100) + .04 * np.sin(z * 1.2 + y * .9) * np.sin(y * 1.4)))
    row = [(80 + 1.8 * i, 0 - .6 * i, 77.6 + 2.2 * i, -30 - .8 * i, 2.4, "black", 5.0 - .9 * i) for i in range(4)]
    row += [(81.6 + 2.5 * i, 8 - .8 * i, 79 + 2.9 * i, -14 - .8 * i, 2.5, "galv_dark") for i in range(4)]
    row += [(83 + 2.6 * i, 10.4 - .8 * i, 82 + 2.8 * i, -3 - .8 * i, 2.4, "steel") for i in range(3)]
    feathers(t, f, row, .075, thick=.10)
    for x, y0, z1, y1, sw in ((4.4, 79, -46, 62, "black"), (3.0, 80, -52, 60, "black"), (1.3, 81.4, -68, 52, "steel")):     # the tail with its two long feathers
        t.add(twin(tube([(x * .6, y0, -16), (x, (y0 + y1) / 2 + 4, (z1 - 16) / 2), (x, y1 + 4, z1 + 6), (x * .9, y1, z1)], [(1.7, .5), (2.3, .5), (2.1, .45), (1.0, .25)], sw, 6, 4,
                        colour=lambda q, i, s=sw: s if s == "black" else ("sign_white" if q > .93 else ("black" if .70 < q <= .93 else s)))))
    for i, (dx, up, back) in enumerate(((0, 4, 9), (2.0, 2.6, 10), (4.4, 1.0, 9), (1.0, -1.6, 12), (3.2, -3.6, 11), (5.4, -5.4, 9))):       # the quills at the back of the head
        q = tube([(dx * .35, 114.6 - i * .5, 14.6), (dx * .8, 114.8 + up * .55, 14 - back * .55), (dx * 1.15, 112.6 + up * .4, 13 - back)], [(.55, .4), (1.2, .32), (1.0, .25)], "black", 6, 3, helper=(0, 1, 0))
        t.add(twin(q) if dx else q)
    t.add(tube([(0, 114, 20.6), (0, 113.9, 24.6), (0, 111, 27)], [(1.9, 1.9), (1.4, 1.6), .25], "galv_dark", 8))
    eyes(t, f, 3.2, 114.8, 19.6, .85, lid="black")
    feet(t, 4.5, 62, -1, 1.4, "peach", 8.4, knee=.8)
    return metres(t)


def flamingo():
    t = cm("animal_flamingo_a", 75, .35)
    f = Flesh()
    f.tube([(0, 77, -26), (0, 80, -16), (0, 82, -2), (0, 85, 9), (0, 89, 14)], [(2.4, 2), (7.4, 7.4), (10.6, 11.4), (8.2, 9.4), (4, 4.6)], 3)
    f.tube([(0, 88, 12), (0, 97, 21.4), (0, 111, 20), (0, 122, 11.6), (0, 133, 11), (0, 139, 17)], [3.7, 2.6, 2.2, 2.1, 2.1, 2.2], 2)
    f.ball((0, 139.4, 19.6), (3.0, 3.1, 4.1), 1.2)
    f.ball((4, 74, 0), (3.2, 5.6, 4.6), 2, both=True)
    soft = lambda x, y, z: .20 - .10 * np.clip((y - 78) / 14, 0, 1) * (y < 98) + .05 * np.sin(z * 1.2 + y * .7) * np.sin(y * 1.2)
    t.add(f.skin("pink", [], cell=1.0, faces=2500, shade=soft))
    row = [(77 + 1.4 * i, -4 - .8 * i, 76 + 1.4 * i, -31 - 1.0 * i, 1.8, "black", 3.4 - .9 * i) for i in range(3)]
    row += [(78.4 + 2.4 * i, 5 - .8 * i, 77.6 + 2.6 * i, -18 - 1.4 * i, 2.4, ("pink", .16)) for i in range(4)]
    row += [(80 + 2.6 * i, 8 - .8 * i, 79 + 2.8 * i, -5 - 1.0 * i, 2.3, "pink" if i % 2 else ("pink", -.05)) for i in range(4)]
    feathers(t, f, row, .07)
    t.add(tube([(0, 139.4, 21.6), (0, 138.4, 26.6), (0, 133.4, 30.4), (0, 128.6, 29.8)], [(2.1, 2.5), (2.0, 2.4), (1.4, 1.8), .3], "cream", 9, 4, colour=lambda q, i: "black" if q > .55 else "cream"))
    seam(t, f, [(1.9, 138, 24), (2.4, 137.8, 21.6)], .2, "maroon", both=True)
    eyes(t, f, 2.7, 140.6, 20.6, .75, "lamp_amber", lid=None)
    feet(t, 3.4, 73, 0, 1.0, "pink", 7, knee=2.4, back=False)
    for s in (1, -1):
        t.add(m.move(_web(3.0, 6.0, "pink"), 3.4 * s, .1, .4))
    return metres(t)


def fish_eagle():
    t = cm("animal_fish_eagle_a", 75, .35)
    t.add(tube([(0, 0, 0), (1, 22, 0), (-1, 46, 0), (0, 60, 1)], [7.4, 6.2, 5.6, 5.4], "bark", 12, 4, helper=(0, 0, 1)))
    t.add(m.lathe([(0, 0), (5.0, 0), (4.2, .7), (0, .9)], 12, "thatch", at=(0, 59.8, 1)))
    for x, y, z in ((5.4, 22, 3.0), (-3.4, 14, 5.4), (3.0, 48, -4.0)):              # knots in the dry wood
        t.add(m.blob((x, y, z), (1.9, 2.6, 1.9), "wood_dark", subdiv=1, smooth=True))
    t.add(tube([(-5, 40, 1), (-10, 44, 2), (-13, 49, 2)], [2.2, 1.6, 1.0], "bark", 8, 2))
    f = Flesh()
    f.tube([(0, 71, -15), (0, 76, -9), (0, 84, -1), (0, 93, 5), (0, 100, 6.6)], [(5, 4), (9, 8.6), (10.8, 11), (8, 8.6), (5.4, 5.8)], 3)
    f.ball((0, 104.4, 8), (5.0, 4.9, 6.0), 2)
    f.ball((4.4, 72, 1.4), (4.4, 7.6, 5.4), 2, both=True)
    f.ball((8.4, 92, 2), (3.4, 7, 6), 2.6, both=True)
    hood = lambda x, y, z: y - 86 + z * .35 + 1.0 * np.sin(np.arctan2(x, z) * 7)
    t.add(f.skin("brick_dark", [("sign_white", hood)], cell=.95, faces=2700, shade=lambda x, y, z: .05 * np.sin(x * 1.3 + z * .9) * np.sin(y * 1.5) - .05 * np.clip((80 - y) / 10, 0, 1)))
    for x, z1 in ((0, -25), (2.4, -24.4), (4.6, -23)):        # the short white tail
        q = tube([(x * .6, 74, -10), (x, 66, -19), (x * 1.25, 56, z1)], [(2.0, .8), (2.5, .7), (2.2, .5)], "sign_white", 6, 3)
        t.add(twin(q) if x else q)
    row = [(80 - 1.4 * i, 2 - 2.0 * i, 59 + 2.2 * i, -22 + .4 * i, 2.6, "black", 3.4 + .9 * i) for i in range(4)]
    row += [(90 - 2.2 * i, 4.4 - 3.0 * i, 74 - 1.0 * i, -8 - 2.6 * i, 2.8, "charcoal") for i in range(4)]
    row += [(97 - 2.4 * i, 6 - 2.8 * i, 86 - 1.8 * i, -1 - 3.2 * i, 2.7, "black" if i % 2 else "charcoal") for i in range(4)]
    row += [(97.6, 8.4, 88, 5.6, 2.3, "brick_dark")]
    feathers(t, f, row, .115)
    t.add(tube([(0, 104.6, 12.4), (0, 104.6, 16.4), (0, 100.6, 19)], [(2.4, 2.7), (1.9, 2.4), .3], "charcoal", 9, colour=lambda q, i: "yellow" if q < .4 else "charcoal"))
    seam(t, f, [(1.8, 102.6, 14), (3.6, 102.8, 11)], .45, "yellow", both=True)
    eyes(t, f, 4.1, 105.8, 11, 1.05, "skin_deep", lid="sign_white")
    for s in (1, -1):
        t.add(tube([(4 * s, 68, 1.4), (3.8 * s, 64, 2), (3.8 * s, 61.6, 2.2)], [2.2, 1.6, 1.7], "yellow", 8, 1))
        for a in (-30, 0, 30):
            x = 3.8 * s + a * .06
            t.add(tube([(3.8 * s, 62, 2), (x, 61.9, 4.8), (x + a * .02, 60.2, 6.8)], [1.4, 1.1, .9], "yellow", 6, 2), tube([(x + a * .02, 60.4, 6.5), (x + a * .024, 58.8, 7.7), (x + a * .024, 56.8, 7.4)], [.8, .6, .12], "black", 5, 2))
    return metres(t)


def gull():
    t = cm("animal_kelp_gull_a", 75, .3)
    f = Flesh()
    f.tube([(0, 20.4, -24), (0, 21, -17), (0, 21, -4), (0, 22, 7), (0, 28, 12), (0, 34, 13.4)], [(2.4, 1.6), (5.2, 4.8), (7.6, 7.8), (6.9, 7.4), (4.3, 4.8), (3.3, 3.5)], 2.5)
    f.ball((0, 36, 14.6), (3.4, 3.4, 4.2), 1.2)
    f.ball((3, 14.6, -1), (2.2, 3.4, 3), 1.6, both=True)
    back = lambda x, y, z: np.minimum(np.minimum(y - 24.4 + np.maximum(0, np.abs(x) - 3) * .1, 6 - z - np.maximum(0, y - 26) * 1.2), z + 22)
    t.add(f.skin("sign_white", [("charcoal", back)], cell=.72, faces=2300, shade=lambda x, y, z: .03 * np.sin(z * 1.5 + y) * np.sin(y * 1.7)))
    for x in (0, 1.6):                                        # the white tail
        q = tube([(x * .5, 21.4, -20), (x, 20.6, -26), (x * 1.5, 19.6, -32)], [(1.4, .5), (1.8, .4), (1.4, .25)], "sign_white", 6, 2, helper=(0, 1, 0))
        t.add(twin(q) if x else q)
    row = [(20.2 + .8 * i, -2 - .6 * i, 19.2 + .9 * i, -34 - 2.0 * i, 1.25, "black", 3.2 - .8 * i) for i in range(4)]
    row += [(19.6 + 1.5 * i, 4 - .5 * i, 19.6 + 1.3 * i, -17 - 1.4 * i, 1.6, "charcoal") for i in range(4)]
    row += [(20.6 + 1.7 * i, 6.6 - .4 * i, 21 + 1.5 * i, -5 - 1.0 * i, 1.6, "charcoal") for i in range(4)]
    feathers(t, f, row, .03, thick=.09)
    t.add(tube([(0, 35.8, 17.4), (0, 35.4, 21.4), (0, 33.4, 24.4)], [(1.4, 1.6), (1.1, 1.55), .3], "yellow", 8, colour=lambda q, i: "red" if .55 < q < .8 and i in (3, 4, 5) else "yellow"))
    eyes(t, f, 2.9, 37, 16, .7, lid="sign_white")
    t.add(twin(tube([(3, 14, -1), (3, 6, -1.8), (3, 1.2, -1)], [1.0, .7, .75], "ochre", 7)))
    for s in (1, -1):
        t.add(m.move(_web(2.4, 5.4, "ochre"), 3 * s, 0, -1.4))
    return metres(t)


def hippo():
    t = cm("animal_hippo_a", 75, .6)
    f = Flesh()
    f.tube([(0, 82, -112), (0, 85, -88), (0, 76, -38), (0, 75, 14), (0, 84, 52), (0, 90, 70)], [(24, 28), (43, 45), (57, 55), (57, 56), (46, 47), (36, 38)], 12)
    f.tube([(0, 91, 66), (0, 93, 88), (0, 89, 106)], [(34, 35), (29, 30), (25, 27)], 10)
    f.tube([(0, 98, 98), (0, 91, 118), (0, 84, 134)], [(19, 19), (17, 15), (19, 13)], 9)                   # the bridge of the nose
    f.ball((12.6, 81, 140), (14, 14.6, 15), 6, both=True)                                                 # the great upper lip
    f.ball((13, 74, 122), (13, 13, 17), 7, both=True)
    f.tube([(0, 66, 104), (0, 62.5, 124), (0, 64, 140)], [(21, 11), (21, 9.6), (17, 8)], 4)                 # the lower jaw
    f.ball((13.4, 111, 100), (6.4, 6.6, 8), 4, both=True)
    f.ball((10, 95.6, 145), (4.8, 4.2, 5.4), 3, both=True)
    f.ball((21, 78, 82), (12, 18, 16), 9, both=True)                                                       # heavy cheeks and neck folds
    four(f, (30, [(60, 46, 21, 27), (40, 49, 17, 18), (24, 52, 14.4, 15), (9, 53, 15.4, 16.6)]), (31, [(62, -78, 24, 33), (42, -74, 18.4, 22), (27, -80, 14.6, 16), (9, -78, 15.4, 16.6)]), 10)
    for z, x in ((53, 30), (-78, 31)):
        for i in range(4):
            q = math.radians(-54 + 36 * i)
            f.ball((x + 13 * math.sin(q), 5, z + 14 * math.cos(q)), (5.4, 6, 5.4), 2.4, both=True)
    f.floor = 0
    warm = lambda x, y, z: .12 * np.clip((72 - y) / 40, 0, 1) * (y > 26) - .16 * np.clip((y - 96) / 30, 0, 1) - .05 * np.clip((22 - y) / 20, 0, 1) + .03 * np.sin(x * .16 + z * .11) * np.sin(y * .19)
    t.add(f.skin("ash", [], cell=3.6, faces=4300, shade=warm))
    seam(t, f, [(0, 72, 156), (12, 69, 154), (23, 70, 142), (25.6, 72, 126), (24, 77, 110)], 1.0, "charcoal", both=True)
    eyes(t, f, 17, 114, 104, 3.4, lid="ash")
    nostrils(t, f, 10, 98, 150, 2.4, "charcoal", .8)
    ears(t, [(15, 114, 84), (21, 122, 82), (23.4, 129, 83)], 6.4, "ash", "skin_warm", .42)
    for z, x in ((53, 30), (-78, 31)):
        for i in range(4):
            q = math.radians(-54 + 36 * i)
            (a, b, c), n = f.on(x + 20 * math.sin(q), 4.6, z + 21 * math.cos(q))
            t.add(twin(m.blob((a - n[0] * 1.3, 4.4, c - n[2] * 1.3), (3.4, 3.8, 2.6), "concrete_dark", subdiv=1, smooth=True)))
    t.add(tube([(0, 100, -124), (0, 94, -141), (0, 72, -144), (0, 62, -142)], [(6, 5), (4.6, 3), (3.4, 1.8), (3.4, 1.2)], "ash", 8, 3, colour=lambda q, i: "charcoal" if q > .86 else "ash"))
    return metres(t)


def crocodile():
    t = cm("animal_crocodile_a", 75, .5)
    spine = [(0, 25, 96), (0, 27, 74), (0, 26, 40), (0, 25, 0), (0, 25, -44), (0, 23, -80), (-6, 17, -122), (-22, 12, -162), (-46, 9, -190), (-70, 7, -204)]
    f = Flesh()
    f.tube(spine, [(14, 11), (19, 14), (28, 17), (31, 18), (27, 16.4), (17, 14.6), (10.6, 12), (7, 9.4), (3.8, 6.6), (1.2, 2.4)], 5, steps=5)
    f.tube([(0, 26, 92), (0, 26.4, 108), (0, 24, 122)], [(16, 11), (18, 11), (14, 9)], 5)                     # the skull, wide at the jaw joints
    f.tube([(0, 23.6, 118), (0, 21.6, 136), (0, 20.6, 154), (0, 21, 168)], [(13, 6.4), (10.4, 5), (8.6, 4.4), (8.4, 4.6)], 3)    # upper jaw
    f.tube([(0, 16.6, 108), (0, 14.4, 130), (0, 14, 152), (0, 14.6, 165)], [(15, 4.6), (10.8, 3.8), (8.2, 3.4), (7, 3.2)], 2)    # lower jaw
    f.ball((15, 22, 100), (6, 8, 10), 5, both=True)
    f.ball((6.6, 34, 113), (3.6, 4.2, 6.4), 2.4, both=True)
    f.ball((3.2, 25, 167), (3.2, 2.8, 3.6), 2, both=True)
    f.ball((8.6, 21, 142), (3, 3.6, 5), 2, both=True)
    f.tube([(23, 24, 54), (37, 25, 46), (46, 12, 54), (47, 5, 58)], [(9, 8), (6.6, 6), (4.8, 4.6), (4.8, 4)], 5, both=True)
    f.tube([(20, 24, -56), (37, 27, -42), (47, 13, -56), (48, 5, -58)], [(12, 9.4), (8.6, 7), (5.4, 5.2), (5.2, 4.2)], 5, both=True)
    toes = []
    for z0, x0, n in ((58, 47, 5), (-58, 48, 4)):
        for i in range(n):
            q = math.radians(-20 + (100 / (n - 1)) * i)
            a, b = (x0, 3.4, z0), (x0 + 15 * math.sin(q), 1.8, z0 + 15 * math.cos(q))
            f.tube([a, b], [(3.4, 2.6), (2.2, 2.0)], 2.2, both=True)
            toes.append((b, q))
    f.floor = 0
    belly = lambda x, y, z: np.minimum(np.where(z > 100, 17.6, 15.0) - y - np.maximum(0, -z - 90) * .10, 24 - np.abs(x)) - np.maximum(0, np.abs(x) - 17) * .6
    bands = lambda x, y, z: np.minimum(np.sin(z * .125 + .5 + .5 * np.sin(np.abs(x) * .3)) * 3 - 2.2, y - 19 + np.clip(-z - 80, 0, 40) * .3) - np.maximum(0, z - 84)
    rough = lambda x, y, z: .07 * np.sin(z * .95) * np.sin(np.abs(x) * .62 + y * .5) - .10 * np.clip((y - 24) / 18, 0, 1) + .05 * np.clip((20 - y) / 14, 0, 1)
    t.add(f.skin("bark", [("charcoal", bands), ("sand", belly)], cell=2.6, faces=4800, shade=rough))
    line = curve(spine, [1] * len(spine), 8)[0]
    zs = np.array([p[2] for p in line])
    middle = lambda z: float(np.interp(-z, -zs, [p[0] for p in line]))
    scales = [(x, z0 + (z1 - z0) * (i + (.5 if row == 1 else 0)) / n, 4.6 - .5 * row, 3.4 - .5 * row, 1.30)
              for row, (x, z0, z1, n) in enumerate(((4.4, 66, -84, 14), (12.6, 60, -76, 12), (20.4, 50, -60, 10))) for i in range(n)]
    scales += [(3.6, 84, 3.0, 3.0, 1.2), (9, 82, 3.0, 3.0, 1.2)]
    for (x, z, r, high, long), (a, b, c), n in zip(scales, *f.onto([(q[0], 60, q[1]) for q in scales])):   # each with a ridge, half in the skin
        q = m.lathe([(0, -r * .4), (r, -r * .4), (r * .86, r * .10), (r * .30, high), (0, high * 1.05)], 6, "charcoal", smooth=False)
        for g in q:
            g.pts = [(p[0] * .82, p[1], p[2] * long) for p in g.pts]
        q = m.move(m.rotate(m.rotate(q, "x", math.degrees(math.atan2(n[2], n[1]))), "z", -math.degrees(math.asin(max(-1, min(1, n[0]))))), a, b, c)
        t.add(twin(q))
    for i, (a, b, c) in enumerate(f.onto([(middle(-92 - 10 * i), 60, -92 - 10 * i) for i in range(11)])[0]):       # the saw along the tail
        q = i / 10
        high = 7.4 - 4.0 * q
        t.add(limb([(a, b - 1.2, c + 4.6), (a, b + high * .45, c + .8), (a, b + high, c - 3.4), (a, b - 1.0, c - 5.0)], [(1.2, .6), (1.2, 1.6), (.35, .5), (.8, .5)], "charcoal", 5, smooth=False))
    eyes(t, f, 9.6, 35.4, 115, 2.1, "lamp_amber", False, .15)
    (a, b, c), n = f.on(9.6, 35.4, 115)
    t.add(twin(m.blob((a + n[0] * 1.2, b + n[1] * 1.2, c + n[2] * 1.2), (.7, 1.7, .7), "black", subdiv=1, smooth=True)))
    nostrils(t, f, 3.2, 30, 169, 1.0, "black", .8)
    seam(t, f, [(0, 17.4, 176), (7, 17.4, 168), (8.6, 17.6, 152), (11.4, 18.2, 134), (16, 20.4, 114), (20, 23, 104)], .7, "charcoal", both=True)
    for i, (a, b, c) in enumerate(f.onto([(float(np.interp(122 + 4.4 * i, [118, 136, 168], [14.5, 11.4, 9.2])), 17.8, 122 + 4.4 * i) for i in range(11)])[0]):      # teeth: from above and below in turn
        s = 1 if i % 2 else -1
        t.add(twin(m.lathe([(0, 0), (1.15, 0), (.8, 2.0 * s), (0, 4.2 * s)], 6, "sign_white", at=(a - .7, 17.8 - 1.4 * s, c))))
    for (a, b, c), q in toes:
        t.add(twin(tube([(a - .6 * math.sin(q), b + .1, c - .6 * math.cos(q)), (a + 2.6 * math.sin(q), b, c + 2.6 * math.cos(q)), (a + 5 * math.sin(q), .4, c + 5 * math.cos(q))], [1.3, 1.1, .2], "charcoal", 5, 1)))
    return metres(t)


def _buck(name, k, fur, paint, faces=4300, cell=1.25, hump=0.0, thick=1.0, leg=1.0, face_len=1.0, neck=1.0, low=0.0, shade=(.12, .06, .12)):
    """An antelope a little bigger than a springbok; returns the thing and its flesh so horns can be put on.
    low: how far the head hangs."""
    t = cm(name, 75, .4)
    f = Flesh()
    f.tube([(0, 70 * k, -33 * k), (0, 71 * k, -25 * k), (0, 66 * k, -8 * k), (0, 66 * k, 9 * k), (0, (71 + hump) * k, 22 * k), (0, (72 + hump * .6) * k, 30 * k)],
           [(6.8 * k, 7.8 * k), (10 * thick * k, 11.4 * k), (11 * thick * k, 13 * thick * k), (11.4 * thick * k, 14.4 * thick * k), (9.4 * thick * k, (13.4 + hump * .5) * k), (6 * k, 9.6 * k)], 3.4 * k)
    hy, hz = 98.6 - low, 38.4 + low * .55
    f.tube([(0, 73 * k, 22 * k), (0, (72 + hy) / 2 * k, (22 + hz) / 2 * k + 2.4 * k), (0, (hy - 3) * k, hz * k)], [(6.4 * thick * neck * k, 12 * neck * k), (4.8 * neck * k, 7.8 * neck * k), (4.3 * k, 5.4 * k)], 6 * k)
    f.tube([(0, hy * k, hz * k), (0, (hy - 1) * k, (hz + 6) * k), (0, (hy - 6.8) * k, (hz + 6 + 7.4 * face_len) * k), (0, (hy - 10.4) * k, (hz + 6 + 12.4 * face_len) * k)], [(4.6 * k, 4.9 * k), (4.7 * k, 5.4 * k), (3.3 * k, 4.0 * k), (3.3 * k, 3.2 * k)], 3 * k)
    f.ball((3 * k, (hy + .6) * k, (hz + 6) * k), (2 * k, 1.5 * k, 3 * k), 1.6 * k, both=True)
    f.ball((5 * k, 67 * k, 20 * k), (4.4 * k, 11.6 * k, 6.8 * k), 4 * k, turn=-14, both=True)
    f.ball((5.6 * k, 68 * k, -25 * k), (5.5 * k, 12 * k, 11 * k), 4 * k, both=True)
    a, b = legs(f, 6.2 * k, 23 * k, 53 * k, 1.95 * leg * k), legs(f, 6.8 * k, -24.6 * k, 55 * k, 2.0 * leg * k, True)
    t.add(f.skin(fur, paint(k), cell=cell * k, faces=faces, shade=coat(52 * k, 84 * k, *shade)))
    eyes(t, f, 4.7 * k, (hy + .4) * k, (hz + 6.6) * k, 1.45 * k, lid=fur)
    (_, y, z), _n = f.on(0, (hy - 8.6) * k, (hz + 30) * k)
    t.add(m.blob((0, y, z - .5 * k), (2.0 * k, 1.5 * k, 1.1 * k), "black", subdiv=1, smooth=True))
    seam(t, f, [(0, (hy - 13.4) * k, (hz + 9 + 12.4 * face_len) * k), (2.4 * k, (hy - 13) * k, (hz + 5 + 12.4 * face_len) * k), (3.3 * k, (hy - 10.4) * k, (hz + 5 + 7.4 * face_len) * k)], .22 * k, "black", both=True)
    hooves(t, 6.2 * k, a, 2.2 * k, 4.6 * k, "black")
    hooves(t, 6.8 * k, b, 2.2 * k, 4.6 * k, "black")
    return t, f


def _switch(k, sw, end, brush=2.6, low=26, sides=7):
    """A buck's tail: a thin root that starts inside the rump and a brush of hair."""
    return tube([(0, 75 * k, -34 * k), (0, 73 * k, -40.4 * k), (0, 62 * k, -43 * k), (0, (low + 18) * k, -42 * k), (0, (low + 11) * k, -42 * k), (0, low * k, -41.6 * k)],
                [2.0 * k, 1.6 * k, 1.2 * k, 1.3 * k, brush * k, .4 * k], sw, sides, colour=lambda q, i: end if q > .62 else sw)


def kudu():
    def paint(k):
        def lines(x, y, z):                                   # thin white lines over the back and down the flank
            q = z / k + 1.0 * np.sin(y / k * .22)
            i = np.clip(np.round((q + 24) / 6.4), 0, 6)
            return np.minimum(.92 * k - np.abs(q + 24 - 6.4 * i) * k, y - (59 + 2 * np.cos(i * 2.1)) * k)
        spine = lambda x, y, z: np.minimum(1.0 * k - np.abs(x), np.minimum(y - 76 * k, 14 * k - z))
        chev = lambda x, y, z: np.minimum(.95 * k - np.abs(z - 49.2 * k + np.abs(x) * .9), y - 93 * k)
        lip = near([(0, 84.6 * k, 57 * k, 3.0 * k)])
        return [("sign_white", lines), ("sign_white", spine), ("sign_white", chev), ("sign_white", lip), ("skin_deep", lambda x, y, z: 21 * k - y)]
    k = 1.42
    t, f = _buck("animal_kudu_a", k, "ash", paint, 3500, 1.05, hump=5, thick=1.06, neck=1.12)
    turn = [(2.6 + 1.1 * i * .9 + (4.6 + .5 * i) * (1 - math.cos(i * .72)) * .55, 103 + 6.6 * i, 37 - 1.6 * i + (4.6 + .5 * i) * math.sin(i * .72) * .8) for i in range(11)]
    turn = [(2.6, 99, 38)] + turn
    t.add(twin(tube([(x * k, y * k, z * k) for x, y, z in turn], [2.4 * k] + [(2.3 - .17 * i) * k for i in range(10)] + [.2], "bark", 9, 3, colour=lambda q, i: "cream" if q > .93 else "bark")))
    ears(t, [(4 * k, 100 * k, 36 * k), (10 * k, 104 * k, 34 * k), (15.6 * k, 109.6 * k, 34 * k)], 4.4 * k, "ash", "peach", .30)
    locks(t, f, [(0, 86 * k, 50 * k), (0, 78 * k, 41 * k), (0, 66 * k, 36 * k)], 12, 4.6 * k, 2.3 * k, "skin_deep", (0, -4.4 * k, .6 * k))
    locks(t, f, [(0, 106 * k, 30 * k), (0, 92 * k, 14 * k), (0, 90 * k, 6 * k)], 9, 3.4 * k, 2.4 * k, "skin_deep")
    t.add(_switch(k, "ash", "black", 2.0, 40))
    return metres(t)


def gemsbok():
    def paint(k):
        up = lambda z: 57.5 + .0042 * (z / k) ** 2
        band = lambda x, y, z: np.minimum(np.minimum((up(z) + 4.6) * k - y, y - 40 * k), 29 * k - np.abs(z + 1 * k)) - np.maximum(0, np.abs(z) - 24 * k) * 1.2
        belly = lambda x, y, z: np.minimum(np.minimum(up(z) * k - y, y - 40 * k), 19 * k - np.abs(z)) - np.maximum(0, np.abs(z) - 15 * k) * .8
        thigh = lambda x, y, z: np.minimum(54 * k - y, y - 33 * k)
        socks = lambda x, y, z: 33 * k - y
        shin = lambda x, y, z: np.minimum(1.5 * k - np.abs(y - 20 * k) * .2, np.where(z > 0, z - 25.2 * k, z + 29.6 * k))
        face = lambda x, y, z: (z - 41 * k) * .75 - (y - 99 * k) * .35 + 1.0 * k
        mask = lambda x, y, z: np.minimum(np.minimum((1.9 + .24 * np.maximum(0, y / k - 94)) * k - np.abs(x), y - 88.6 * k), z - 44 * k)
        cheek = lambda x, y, z: np.minimum(1.35 * k - np.abs((z - 47.6 * k) + (y - 98 * k) * .30), np.minimum(np.abs(x) - 2.7 * k, np.minimum(101 * k - y, y - 89 * k)))
        spine = lambda x, y, z: np.minimum(1.2 * k - np.abs(x), np.minimum(y - 75 * k, 20 * k - z))
        return [("sign_white", socks), ("black", thigh), ("black", band), ("sign_white", belly), ("black", spine), ("sign_white", face), ("black", mask), ("black", cheek)]
    k = 1.2
    t, f = _buck("animal_gemsbok_a", k, "ash", paint, 4100, 1.05, hump=3, thick=1.12, neck=1.15, shade=(.08, .03, .04))
    ring = lambda q, i: "charcoal" if q < .5 and int(q * 20) % 2 else "black"
    t.add(twin(tube([(2.0 * k, 99 * k, 38 * k), (4 * k, 122 * k, 30 * k), (6.8 * k, 160 * k, 17 * k)], [1.9 * k, 1.35 * k, .2 * k], "black", 8, 9, colour=ring)))
    ears(t, [(4 * k, 100 * k, 35.6 * k), (9 * k, 105 * k, 34 * k), (12.4 * k, 110.6 * k, 34 * k)], 3.6 * k, "sign_white", "black", .32)
    locks(t, f, [(0, 104 * k, 30 * k), (0, 92 * k, 16 * k), (0, 88 * k, 8 * k)], 9, 2.8 * k, 2.4 * k, "black")
    g = Flesh()
    g.tube([(0, 75 * k, -33 * k), (0, 74 * k, -40 * k), (0, 62 * k, -44 * k), (0, 46 * k, -43.6 * k), (0, 28 * k, -42 * k)], [2 * k, 1.9 * k, 2.4 * k, 3.4 * k, .9 * k], 1)
    for x, z in ((1.5, 1.4), (-1.5, 1.4), (1.3, -1.6), (-1.3, -1.6)):
        g.tube([(x * .6 * k, 60 * k, (-44 + z * .6) * k), (x * 1.5 * k, 44 * k, (-43.4 + z * 1.4) * k), (x * k, (27 + abs(x)) * k, (-42 + z) * k)], [1.2 * k, 1.5 * k, .5 * k], .5 * k)
    t.add(g.skin("black", [], cell=.95 * k, faces=480))
    return metres(t)


def wildebeest():
    def paint(k):
        def bars(x, y, z):                                    # the brindled stripes on neck and shoulder
            q = z / k + .10 * (y / k - 70) + 1.1 * np.sin(y / k * .4)
            i = np.clip(np.round((q + 8) / 4.6), 0, 8)
            return np.minimum((1.12 - .03 * np.abs(i - 5)) * k - np.abs(q + 8 - 4.6 * i) * k, y - (61 + 3 * np.sin(i * 1.9)) * k)
        face = lambda x, y, z: np.minimum((z - 47 * k) * .75 - (y - 95 * k) * .5, np.minimum(y - 72 * k, z - 46 * k))
        return [("charcoal", bars), ("black", face)]
    k = 1.22
    t, f = _buck("animal_wildebeest_a", k, "concrete_dark", paint, 3850, 1.1, hump=8, thick=1.2, face_len=1.42, neck=1.3, low=7, leg=1.05, shade=(.18, .02, .22))
    t.add(twin(tube([(1.0 * k, 95.4 * k, 42 * k), (9 * k, 94.4 * k, 43.4 * k), (16.4 * k, 93.6 * k, 42.6 * k), (19 * k, 100 * k, 41.6 * k), (14 * k, 106 * k, 41.6 * k)], [3.0 * k, 2.3 * k, 1.7 * k, 1.3 * k, .2 * k], "charcoal", 9, 4)))
    ears(t, [(4 * k, 91 * k, 40 * k), (10.6 * k, 88.6 * k, 37 * k), (16 * k, 86 * k, 37 * k)], 3.2 * k, "concrete_dark", "charcoal", .30)
    locks(t, f, [(0, 99 * k, 38 * k), (0, 96 * k, 26 * k), (0, 94 * k, 10 * k)], 11, 7.4 * k, 4.0 * k, "black", (2.2 * k, -.6 * k, -1.6 * k), .5)
    locks(t, f, [(0, 80 * k, 56 * k), (0, 75 * k, 46 * k), (0, 64 * k, 38 * k)], 10, 6 * k, 2.9 * k, "black", (0, -5.4 * k, .8 * k), .5)
    g = Flesh()
    g.tube([(0, 75 * k, -33 * k), (0, 74 * k, -40 * k), (0, 62 * k, -44 * k), (0, 44 * k, -43.6 * k), (0, 24 * k, -42 * k)], [2 * k, 1.9 * k, 2.2 * k, 3.2 * k, .9 * k], 1)
    for x, z in ((1.5, 1.4), (-1.5, 1.4), (1.3, -1.6), (-1.3, -1.6)):
        g.tube([(x * .6 * k, 58 * k, (-44 + z * .6) * k), (x * 1.5 * k, 42 * k, (-43.4 + z * 1.4) * k), (x * k, (23 + abs(x)) * k, (-42 + z) * k)], [1.2 * k, 1.5 * k, .5 * k], .5 * k)
    t.add(g.skin("black", [], cell=.95 * k, faces=440))
    return metres(t)


def meerkat():
    t = cm("animal_meerkat_a", 75, .3)
    f = Flesh()
    f.tube([(0, 5.6, -1.4), (0, 11, -.6), (0, 17, 0), (0, 21.6, .2), (0, 24.4, .5)], [(4.3, 4), (4.2, 4), (3.2, 3.2), (2.4, 2.4), (2.1, 2.1)], 1.6)
    f.ball((0, 26.6, 1.2), (2.7, 2.6, 2.9), 1).tube([(0, 26.2, 3), (0, 25.6, 5.4)], [(1.6, 1.5), (.8, .8)], 1)
    f.tube([(2.6, 7, -.6), (3.4, 4, .8), (2.8, 1.4, -.4), (2.8, .9, 2.8)], [(2, 2.4), 1.7, 1.1, (1, .8)], 1.1, both=True)
    f.tube([(2.6, 19, .6), (3.4, 15, 2), (2, 13.6, 4)], [1.1, .9, .7], .9, both=True)
    front = lambda x, y, z: np.minimum(np.minimum(z - 1.2, 24 - y), y - 5) - np.maximum(0, np.abs(x) - 1.8)
    mask = near([(1.8, 27, 3, 1.15, 1), (0, 25.6, 5.8, .7)])
    bars = lambda x, y, z: np.minimum(np.minimum(np.sin(y * 1.9) * .5 - .2, -1.2 - z), np.minimum(y - 7, 19 - y))
    t.add(f.skin("sand", [("cream", front), ("skin_deep", bars), ("skin_deep", mask)], cell=.42, faces=3000))
    eyes(t, f, 1.6, 27.1, 3.4, .42)
    ears(t, [(2.3, 27, .2), (3.0, 27.6, .2), (3.3, 28.1, .3)], .95, "skin_deep", "skin_deep", .4)
    t.add(tube([(0, 5, -4), (0, 1.8, -7), (0, .9, -13), (0, .9, -22)], [1.4, 1.05, .8, .5], "sand", 8, 4, colour=lambda q, i: "skin_deep" if q > .84 else "sand"))
    return metres(t)


def tortoise():
    """In the pattern of a leopard tortoise: raised plates, each with a dark heart and dark edges."""
    t = cm("animal_tortoise_a", 75, .3)
    seeds, big = [], []
    top = lambda a, q: (13.2 * math.sin(a) * math.cos(q), 5.0 + 13.4 * math.sin(q), 17.0 * math.cos(a) * math.cos(q))
    for z in (-11.6, -5.9, 0, 5.9, 11.6):                     # five down the middle
        big.append((0, 5 + 13.4 * math.sqrt(max(.05, 1 - (z / 17.0) ** 2)), z))
    for z in (-10.4, -3.5, 3.5, 10.4):                        # four on each side
        for s in (1, -1):
            c = math.sqrt(1 - (z / 17.0) ** 2)
            big.append((s * 13.2 * c * math.cos(.74), 5 + 13.4 * c * math.sin(.74), z))
    for i in range(22):                                       # the rim
        seeds.append(top(math.tau * (i + .5) / 22, .06))
    f = Flesh()
    f.ball((0, 5.0, 0), (12.6, 12.8, 16.4), 2)
    for p in big:
        f.ball(tuple(v * .84 + w for v, w in zip(p, (0, .9, 0))), (3.6, 3.2, 3.6), 2.4)
    f.tube([(13.0 * math.sin(math.tau * i / 16), 5.4, 16.8 * math.cos(math.tau * i / 16)) for i in range(17)], [(1.3, 1.5)] * 17, 1.4)
    f.floor = 3.6
    pts = np.array(big + seeds)
    size = np.array([4.0] * len(big) + [1.5] * len(seeds))

    def plates(x, y, z):
        d = np.sqrt(((np.stack([x, y, z], 1)[:, None, :] - pts[None]) ** 2).sum(2)) - size * .5
        d.sort(axis=1)
        return d[:, 1] - d[:, 0] - .95
    hearts = lambda x, y, z: (np.array([2.0] * len(big) + [.8] * len(seeds))[None] - np.sqrt(((np.stack([x, y, z], 1)[:, None, :] - pts[None] * np.array([1, 1.02, 1])) ** 2).sum(2))).max(1)
    under = lambda x, y, z: 4.6 - y - np.maximum(0, np.hypot(x, z * .78) - 12.2) * 3
    t.add(f.skin("skin_deep", [("ochre", plates), ("skin_deep", hearts), ("sand", under)], cell=.62, faces=3350, shade=lambda x, y, z: .05 - .10 * np.clip((9 - y) / 6, 0, 1)))
    f = Flesh()
    f.tube([(0, 6.4, 12), (0, 8.4, 18.4), (0, 10.4, 21.6)], [(2.7, 2.7), (2.2, 2.2), (2.1, 2.1)], 1.4).ball((0, 12, 23.4), (2.5, 2.2, 3.0), 1).tube([(0, 11.8, 25), (0, 11.2, 26.8)], [(1.8, 1.6), (1.1, 1.0)], .8)
    f.tube([(8.4, 6.4, 11), (11.0, 5.0, 13.6), (11.4, 2.0, 15)], [(3.2, 3.2), (2.8, 2.6), (2.5, 2.3)], 1, both=True)
    f.tube([(8.4, 6, -11), (10.6, 4.4, -13.4), (10.9, 2.0, -14.2)], [(3.2, 3.2), (2.8, 2.7), (2.5, 2.4)], 1, both=True)
    f.tube([(0, 5.4, -15), (0, 4.2, -18.6), (0, 3.2, -20.4)], [1.6, 1.0, .3], 1)
    for i in range(5):                                        # scales down the front of the forelegs
        f.ball((11.4 + (.9 if i % 2 else -.7), 6.2 - .9 * i, 15.6 + .28 * i), (.9, .8, .8), .3, both=True)
    f.floor = 0
    t.add(f.skin("thatch", [], cell=.5, faces=1900, shade=lambda x, y, z: .05 * np.sin(z * 2.4) * np.sin(y * 2.8) - .10 * np.clip((4 - y) / 4, 0, 1)))
    eyes(t, f, 2.1, 12.6, 24.4, .55, lid="thatch")
    seam(t, f, [(0, 11.0, 29), (1.4, 10.9, 26.4), (2.2, 11.1, 24)], .14, "charcoal", both=True)
    nostrils(t, f, .5, 12.0, 28.4, .17, "charcoal", 1)
    for z, x in ((15, 11.4), (-14.2, 10.9)):
        nails(t, f, x, z, 2.4, "cream", 4, .55, .62)
    return metres(t)


def _wader(name, body, neck, head, legs, coat, paint, bill, eye, foot, tail=None, cell=1.0, faces=2800, sw_leg="charcoal", r_leg=1.0, knee=1.6):
    t = cm(name, 75, .35)
    f = Flesh()
    f.tube(*body, 3)
    f.tube(*neck, 2.6)
    f.ball(*head, 1.3)
    f.ball(*legs, 2.4, both=True)
    if tail:
        for pts, rad in tail:
            f.tube(pts, rad, 1.6)
    t.add(f.skin(coat, paint, cell=cell, faces=faces))
    t.add(tube(bill[0], bill[1], bill[2], 8, 3))
    eyes(t, f, *eye)
    feet(t, *foot[:1], foot[1], foot[2], r_leg, sw_leg, foot[3], knee=knee)
    return t, f


def crane():
    t = cm("animal_blue_crane_a", 75, .35)
    f = Flesh()
    f.tube([(0, 88, -24), (0, 89, -13), (0, 87, 2), (0, 90, 14)], [(4.6, 4.6), (10, 10), (11, 11.6), (6, 7)], 3)
    f.tube([(0, 89, 10), (0, 98, 18.6), (0, 111, 20), (0, 122, 18.6)], [5.2, 3.2, 2.3, 2.3], 2.6)
    f.ball((0, 126.4, 19.6), (4.0, 4.0, 4.6), 1.3).ball((0, 124.6, 15.8), (3.4, 3.4, 3.4), 1.6)               # the full cheeks and nape of this crane
    f.ball((4, 78, -1), (3.6, 7, 4.8), 2.4, both=True)
    crown = lambda x, y, z: np.minimum(y - 127.6 + (z - 20) * .12, 9 + 0 * x)
    t.add(f.skin("glass", [("sign_white", crown)], cell=1.0, faces=2600, shade=lambda x, y, z: -.16 - .10 * np.clip((y - 84) / 12, 0, 1) * (y < 104) + .04 * np.sin(z * 1.1 + y * .8) * np.sin(y * 1.3)))
    row = [(84 + 2.2 * i, 7 - .8 * i, 80 + 2.6 * i, -24 - .6 * i, 2.6, "galv_dark") for i in range(4)]
    row += [(86 + 2.4 * i, 11 - 1.0 * i, 84 + 2.8 * i, -8 - .8 * i, 2.4, "glass") for i in range(4)]
    feathers(t, f, row, .07)
    for i, (x, top, far, low) in enumerate(((0, 94, -51, 25), (2.2, 93.4, -49, 32), (4.4, 92, -46.6, 40), (6.4, 90.4, -44, 50), (8.0, 88.6, -40, 60))):    # the long plumes that trail to the ground
        q = tube([(x * .8, top - 1, -9), (x, top - 7, -29 + .6 * i), (x * 1.1, (top + low) / 2 - 2, far + 4), (x * 1.0, low, far)], [(1.7, .5), (2.5, .55), (2.2, .5), (.5, .25)], "galv_dark", 6, 4,
                 colour=lambda q, k: "charcoal" if q > .52 else "galv_dark", helper=(0, .55, .8) if False else None)
        t.add(twin(q) if x else q)
    t.add(tube([(0, 126, 22.6), (0, 125.6, 28.6), (0, 124.4, 33.6)], [(1.6, 1.6), (1.1, 1.1), .25], "ochre", 8))
    seam(t, f, [(0, 125.2, 25), (2.4, 125.2, 23), (3.6, 125.6, 20.6)], .2, "charcoal", both=True)
    eyes(t, f, 3.5, 127, 21.6, .8)
    feet(t, 4, 76, -1, 1.1, "charcoal", 8.4, knee=1.8)
    return metres(t)


def weaver():
    """Two hanging nests, one old and dry and one still green, and a weaver with a strip of grass in its bill."""
    t = cm("animal_weaver_nest_a", 75, .3)
    t.add(m.lathe([(0, 0), (10.6, 0), (10.2, 1.6), (7.4, 3.0), (0, 3.6)], 14, "brick_light"))
    bough = [(-3, 1, 0), (-5, 26, 0), (-3.4, 54, 0), (1, 78, 0), (9, 89, 0), (19, 92, 0), (27, 90, 0)]
    t.add(tube(bough, [2.6, 2.1, 1.8, 1.5, 1.2, .8, .3], "bark", 8, 4))
    t.add(tube([(-2.6, 62, 0), (-9, 78, 1), (-17, 85, 1), (-24, 84, 1)], [1.3, 1.0, .7, .25], "bark", 7, 4))
    leaf = lambda x, y, z, dx, dy, dz, sw: t.add(tube([(x, y, z), (x + dx * .5, y + dy * .5 + .6, z + dz * .5), (x + dx, y + dy, z + dz)], [(.4, .2), (1.35, .26), .12], sw, 6, 2, helper=(0, 1, 0)))
    for i, (x, y, z, dx, dy, dz) in enumerate(((27, 90, 0, 5, -3, 1), (25, 90.6, 0, 2, 2, 4), (22, 91.4, 0, 2, -3, -5), (15, 91.4, 0, -1, 4, 4), (12, 90.4, 0, 3, 3, -5), (5, 84.5, 0, -4, 4, 2),
                                               (-24, 84, 1, -5, -2, 1), (-22, 84.6, 1, -2, 3, 4), (-20, 84.8, 1, -2, 2, -5), (-13, 82, 1, 0, 5, 3), (-4.6, 40, 0, -6, 3, 2), (-4.4, 44, 0, 5, 4, -2))):
        leaf(x, y, z, dx, dy, dz, "leaf" if i % 3 else "leaf_dark")

    def nest(x, y, k, side, sw, dark):                        # a ball of woven grass on a strap, with its door in a short tunnel below
        f = Flesh()
        f.ball((x, y, 0), (8.6 * k, 9.6 * k, 8.2 * k), 3)
        f.tube([(x + 4.4 * side * k, y - 5 * k, 0), (x + 6.6 * side * k, y - 12.4 * k, 0), (x + 6.8 * side * k, y - 16.4 * k, 0)], [5.2 * k, 4.2 * k, 3.7 * k], 3)
        f.tube([(x, y + 7 * k, 0), (x - .6 * side, y + 12 * k, 0), (x - 1.0 * side, y + 18.6 * k, 0)], [3.6 * k, 1.5, 1.0], 3)
        f.floor = y - 18.4 * k

        def weave(p, q, r):
            a = np.arctan2(r, p - x)
            return .15 * np.sin(a * 9 + q * 1.15) * np.sin(a * 9 - q * 1.15) - .05
        t.add(f.skin(sw, [(dark, lambda p, q, r: y - 18.2 * k - q + np.maximum(0, 2.7 * k - np.hypot(p - x - 6.8 * side * k, r)) * .4)], cell=.95, faces=1600 if k == 1 else 1380, shade=weave))
        t.add(m.lathe([(0, 0), (2.6 * k, 0), (2.6 * k, .9), (0, .9)], 12, "interior", at=(x + 6.8 * side * k, y - 18.7 * k, 0)))
        for i in range(9):                                    # loose ends
            a = math.tau * i / 9 + side
            (p, q, r), n = f.on(x + 14 * k * math.sin(a), y - 4 + 5.0 * math.sin(i * 2.3), 12 * k * math.cos(a))
            t.add(tube([(p - n[0] * .3, q, r - n[2] * .3), (p + n[0] * 1.6, q - 1.4, r + n[2] * 1.6), (p + n[0] * 2.2, q - 4.4, r + n[2] * 2.2)], [.24, .2, .08], sw, 4, 2))
    nest(15.4, 71.8, 1.0, 1, "thatch", "skin_deep")
    nest(-17.6, 68.4, .84, -1, "lime", "leaf_dark")
    g = Flesh()                                               # the bird, on the bend of the bough
    x, y = 4.0, 84.4
    g.tube([(x - 1.0, y + 1.6, -5.6), (x - .6, y + 2.6, -3.0), (x, y + 4.4, .4), (x, y + 7.0, 2.6)], [(1.5, 1.3), (2.9, 2.8), (3.3, 3.2), (2.4, 2.4)], 1.2).ball((x, y + 9.4, 3.8), (2.5, 2.4, 2.6), 1)
    t.add(g.skin("yellow", [("black", near([(x, y + 8.8, 6.0, 2.7)]))], cell=.42, faces=1100, shade=lambda p, q, r: -.05 + .05 * np.clip((r - 0) / 4, -1, 1)))
    t.add(tube([(x, y + 9.4, 5.8), (x, y + 9.2, 7.4), (x, y + 8.8, 8.6)], [(1.1, 1.2), (.8, .9), .15], "charcoal", 7))
    t.add(tube([(x - 4.6, y + 5.4, 9.4), (x - .8, y + 9.0, 8.0), (x + 2.6, y + 8.2, 8.4), (x + 6.2, y + 4.6, 9.0)], [(.12, .1), (.36, .14), (.36, .14), (.1, .08)], "lime", 5, 3))
    t.add(m.blob((x + 1.9, y + 10.0, 5.3), (.5, .55, .5), "red", subdiv=1, smooth=True), m.blob((x - 1.9, y + 10.0, 5.3), (.5, .55, .5), "red", subdiv=1, smooth=True))
    for s in (1, -1):
        for i, sw in enumerate(("skin_dark", "ochre", "skin_dark", "ochre")):
            t.add(feather((x + s * 2.9, y + 5.4 - .5 * i, 1.4), (x + s * (3.4 + .1 * i), y + 3.8 - .5 * i, -2.8), (x + s * 1.9, y + 2.6 - .6 * i, -7.6 + .7 * i), .95, sw, .24, (1, 0, 0)))
        t.add(tube([(x + s * .5 - .6, y + 1.8, -5), (x + s * 1.0 - .8, y + .8, -8), (x + s * 1.5 - 1.0, y, -11)], [(.9, .4), (1.1, .3), (.7, .2)], "skin_dark", 6, 2, helper=(0, 1, 0)))
        t.add(tube([(x + s * 1.3, y + 2.2, .6), (x + s * 1.4, y + .4, 1.2), (x + s * 1.3, y - .2, 1.6)], [.5, .4, .4], "peach", 5, 1))
    return metres(t)


def snake():
    t = cm("animal_puff_adder_a", 75, .25)
    pts = [(-26, 1.4, -16), (-14, 2.6, -22), (4, 3.8, -18), (10, 4.2, -4), (-2, 4.2, 5), (-15, 4.0, 10), (-14, 3.8, 22), (2, 3.4, 26), (14, 3.2, 20), (19, 3.2, 27), (20, 3.4, 33)]
    rad = [(.6, .5), (2.2, 2), (4.4, 3.8), (5, 4.2), (5, 4.2), (4.8, 4), (4.4, 3.8), (3.8, 3.4), (2.9, 2.7), (2.2, 2.2), (2.6, 2.2)]
    f = Flesh()
    f.tube(pts, rad, 1.0, steps=6)
    f.tube([(20, 3.6, 33), (20.6, 3.4, 37.4), (21, 3, 41)], [(3.6, 2.2), (4, 2.3), (1.9, 1.5)], 1.6)
    c, _ = curve(pts, rad, 10)
    c = np.array(c)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])

    def chevron(x, y, z):                                     # dark arrowheads across the back, with a pale edge
        p = np.stack([x, y, z], 1)
        d = ((p[:, None, :] - c[None]) ** 2).sum(2)
        i = d.argmin(1)
        away = np.sqrt((x - c[i, 0]) ** 2 + (z - c[i, 2]) ** 2)
        return ((s[i] + away * .9) % 7.4), y, s[i]
    dark = lambda x, y, z: (lambda q: np.minimum(1.5 - np.abs(q[0] - 3.7), y - 2.0))(chevron(x, y, z))
    pale = lambda x, y, z: (lambda q: np.minimum(.75 - np.abs(q[0] - 5.9), y - 2.0))(chevron(x, y, z))
    t.add(f.skin("ochre", [("skin_deep", dark), ("cream", pale)], cell=.72, faces=5200))
    for sx in (1, -1):
        t.add(m.blob((20.7 + 2.3 * sx, 5.0, 38.4), (.5, .5, .5), "black", subdiv=1, smooth=True))
    t.add(tube([(21, 2.6, 42.4), (21.2, 2.4, 45)], [.3, .22], "black", 5, 1), tube([(21.2, 2.4, 44.8), (22, 2.5, 46.6)], [.2, .1], "black", 5, 1), tube([(21.2, 2.4, 44.8), (20.6, 2.5, 46.8)], [.2, .1], "black", 5, 1))
    return metres(t)


def fish():
    """A snoek, long and silver, lying on a board with a cut lemon."""
    t = cm("animal_snoek_a", 75, .25)
    t.add(m.box(-56, 56, 0, 2.4, -13, 13, "wood", bevel=.8))
    y = 5.4                                                   # it lies on its side: x along the fish, z towards its belly
    f = Flesh()
    f.tube([(-47, y, 0), (-40, y, 0), (-24, y, 0), (-2, y, .4), (18, y, .3), (30, y, 0)], [(2.0, 1.2), (2.4, 1.8), (5.0, 2.7), (6.6, 3.2), (6.4, 3.1), (5.6, 2.8)], 1.4, helper=(0, 1, 0))
    f.tube([(28, y, 0), (38, y, .4), (46, y, 1.0), (50.6, y, 1.2)], [(5.6, 2.8), (4.4, 2.5), (2.4, 1.6), (.8, .8)], 1.4, helper=(0, 1, 0))
    f.tube([(30, y - .2, 2.6), (40, y - .2, 3.0), (49.6, y - .2, 2.6), (52.4, y - .2, 2.4)], [(3.0, 2.2), (2.0, 1.6), (1.0, .9), (.4, .4)], .6, helper=(0, 1, 0))   # the long lower jaw
    f.floor = 2.35
    back = lambda x, h, z: -1.9 - z - .16 * np.maximum(0, x - 20) * .3 + .25 * np.sin(x * .8)
    belly = lambda x, h, z: z - 2.6 + .12 * np.maximum(0, -x - 10)
    t.add(f.skin("galv", [("navy", back), ("sign_white", belly)], cell=.72, faces=2600, shade=lambda x, h, z: .05 * np.sin(x * 1.3 + z) * np.sin(z * 1.9) + .03))
    fin = lambda pts, rad, sw: t.add(limb(*curve(pts, rad, 3), sw, 6, helper=(0, 1, 0)))
    for s in (1, -1):                                         # the forked tail
        fin([(-45, y, .6 * s), (-50, y - .5, 4.4 * s), (-55, y - 1.4, 9.4 * s)], [(2.0, .8), (1.9, .5), (.4, .2)], "galv_dark")
    n = 13                                                    # the long, low sail on the back, a saw of spines
    for i in range(n):
        x = 24 - 3.1 * i
        z = -float(np.interp(-x, [-30, -18, 2, 24], [5.6, 6.4, 6.6, 5.0]))
        fin([(x + 1.6, y, z + 1.4), (x, y - .3, z - 1.4), (x - 2.6, y - .6, z - 3.8 + .12 * i)], [(1.7, .5), (1.5, .34), (.2, .15)], "charcoal")
    for i in range(5):                                        # small fins above and below the tail root
        x = -20 - 4.6 * i
        z = float(np.interp(-x, [18, 24, 40], [5.6, 5.0, 2.4]))
        for s in (1, -1):
            fin([(x + 1.4, y, s * (z - 1.0)), (x - .6, y - .2, s * (z + 1.0)), (x - 3.0, y - .4, s * (z + 2.0))], [(1.3, .45), (1.0, .3), (.2, .15)], "galv_dark")
    fin([(26, y + 2.4, 1.0), (21, y + 3.4, 2.4), (15, y + 3.0, 3.4)], [(1.3, .5), (1.6, .35), (.3, .2)], "galv_dark")
    fin([(24, y - .5, 5.2), (20.6, y - 1.0, 7.4), (18, y - 1.4, 8.4)], [(1.2, .5), (1.0, .35), (.2, .2)], "galv_dark")
    (a, b, c), n_ = f.on(39.4, 12, -.6)
    t.add(m.blob((a, b - .2, c), (1.9, .8, 1.9), "lamp_white", subdiv=1, smooth=True), m.blob((a, b + .25, c), (1.0, .62, 1.0), "black", subdiv=1, smooth=True))
    seam(t, f, [(51, 9, 1.9), (45, 9, 2.0), (38.6, 9, 2.6)], .24, "charcoal")
    seam(t, f, [(33.4, 9, -3.6), (31.0, 9.5, 0), (32.4, 9, 3.8), (35, 9, 4.6)], .24, "charcoal")
    seam(t, f, [(29, 10, -.6), (14, 10, -.9), (-4, 10, -.2), (-24, 10, 0), (-40, 9, 0)], .16, "galv_dark")
    t.add(m.move(_lemon(), 42, 2.3, -8.6))
    t.add(m.lathe([(0, 0), (1.5, 0), (2.6, 1.0), (2.9, 2.2), (2.7, 2.4), (0, 2.4)], 14, "yellow", at=(33, 2.3, -9.4), exact=True), m.lathe([(0, 2.3), (2.4, 2.3), (2.4, 2.55), (0, 2.55)], 14, "lamp_white", at=(33, 2.3, -9.4)))
    return metres(t)


def _lemon():
    g = Flesh()
    g.ball((0, 2.7, 0), (3.6, 2.7, 2.7), 1).tube([(3, 2.7, 0), (4.6, 2.7, 0)], [1.2, .6], 1)
    return g.skin("yellow", [], cell=.5, faces=260)


def crab():
    t = cm("animal_crab_a", 75, .25)
    f = Flesh()
    f.ball((0, 6, 0), (8.6, 3.4, 6), 2).ball((4.4, 6.8, .6), (4.4, 2.8, 4.6), 2, both=True)
    f.tube([(7, 6, 4), (12, 7, 8), (10.6, 6.6, 12)], [1.5, 1.4, 1.5], 1, both=True)
    f.ball((8.6, 6.8, 14), (2.6, 2.1, 3.4), 1.4, both=True)
    f.tube([(8, 7, 16), (6, 7, 19), (4, 6.8, 20)], [1.4, 1, .3], .8, both=True).tube([(10, 6.6, 16), (9, 6.4, 19.6), (6.6, 6.4, 21.6)], [1, .8, .25], .6, both=True)
    for i, (a, l) in enumerate(((8, 1.0), (-14, 1.08), (-36, 1.04), (-60, .9))):
        q = math.radians(a)
        c, s = math.cos(q), math.sin(q)
        f.tube([(7 * c, 5.4, 5.4 * s), (13 * l * c + 1, 8.4, 13 * l * s), (17 * l * c + 1, 4, 17 * l * s), (18.6 * l * c + 1, .3, 18.6 * l * s)], [1.25, 1.05, .75, .25], .8, both=True)
    t.add(f.skin("orange", [("cream", lambda x, y, z: 4.4 - y - np.maximum(0, np.abs(x) - 8) * 5), ("maroon", lambda x, y, z: z - 18.2)], cell=.62, faces=3600))
    for s in (1, -1):
        t.add(tube([(2.2 * s, 7.6, 5), (2.5 * s, 9.8, 6)], [.45, .4], "orange", 6, 1), m.blob((2.5 * s, 10.4, 6.2), (.8, .9, .8), "black", subdiv=1, smooth=True))
    return metres(t)


THINGS = {
    "animal_horse_a": horse, "animal_pig_a": pig, "animal_duck_a": duck, "animal_leopard_a": leopard, "animal_cheetah_a": cheetah,
    "animal_buffalo_a": buffalo, "animal_hippo_a": hippo, "animal_crocodile_a": crocodile, "animal_kudu_a": kudu, "animal_gemsbok_a": gemsbok,
    "animal_wildebeest_a": wildebeest, "animal_warthog_a": warthog, "animal_meerkat_a": meerkat, "animal_monkey_vervet_a": monkey,
    "animal_tortoise_a": tortoise, "animal_flamingo_a": flamingo, "animal_blue_crane_a": crane, "animal_secretarybird_a": secretary,
    "animal_fish_eagle_a": fish_eagle, "animal_kelp_gull_a": gull, "animal_weaver_nest_a": weaver, "animal_shark_a": shark,
    "animal_dolphin_a": dolphin, "animal_seal_a": seal, "animal_puff_adder_a": snake, "animal_snoek_a": fish, "animal_crab_a": crab,
    "animal_butterfly_a": butterfly, "animal_bee_a": bee,
}
