"""Farm animals, pets, birds and wild animals, in centimetres. They stand still; none is a portrait of a breed's show type.

The body, neck, legs and head of each are melted into one skin (kit/flesh.py). Ears, horns, hooves, eyes and tails are
their own pieces.
"""
import math

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.common import cm, metres
from things.plants import limb


def tube(points, radii, sw, sides=8, steps=3, colour=None, helper=None):
    """A bent, tapering piece: a horn, a tail, an ear."""
    pts, rad = curve(points, radii, steps)
    return limb(pts, rad, sw, sides, colour=(lambda i, k: colour(i / (len(pts) - 1), k)) if colour else None, helper=helper)


def twin(make):
    """The same piece left and right."""
    return make + m.mirror_x(m.copy(make))


def eyes(t, f, x, y, z, r, sw="black", shine=True, proud=.2, lid=None):
    """A pair of eyes on the skin. lid: the coat's colour, for a brow that shades the eye."""
    (a, b, c), n = f.on(x, y, z)
    put = lambda q, by: tuple(p + d * by for p, d in zip(q, n))
    out = m.blob(put((a, b, c), r * (proud - .5)), (r, r, r), sw, subdiv=1, smooth=True)
    if shine:
        s = put((a, b, c), r * (proud + .32))
        out += m.blob((s[0], s[1] + r * .38, s[2] + r * .34), (r * .27,) * 3, "sign_white", subdiv=0)
    if lid:
        q = put((a, b, c), r * (proud - .72))
        out += m.blob((q[0], q[1] + r * .74, q[2] - r * .12), (r * 1.12, r * .78, r * 1.35), lid, subdiv=1, smooth=True)
    t.add(twin(out))


def seam(t, f, points, r, sw="charcoal", both=False, sink=.35):
    """A thin line that lies on the skin through these places: a mouth, a fold."""
    pts = []
    for (a, b, c), n in zip(*f.onto(curve(points, [1] * len(points), 3)[0])):
        pts.append((a - n[0] * r * sink, b - n[1] * r * sink, c - n[2] * r * sink))
    line = limb(pts, [r * .45] + [r] * (len(pts) - 2) + [r * .45], sw, 5)
    t.add(twin(line) if both else line)


def nostrils(t, f, x, y, z, r, sw="black", tall=1.3):
    (a, b, c), n = f.on(x, y, z)
    t.add(twin(m.blob((a - n[0] * r * .55, b - n[1] * r * .55, c - n[2] * r * .55), (r, r * tall, r), sw, subdiv=1, smooth=True)))


def coat(low, high, deep=.20, pale=.10, legs=.18, wave=.02):
    """The light and dark of a real coat: darker along the back, paler under the belly, darker again down the legs.
    low, high: the heights of the belly and the back."""
    def g(x, y, z):
        q = np.clip((y - low) / (high - low), 0, 1)
        down = np.clip((low * .92 - y) / (low * .75), 0, 1)
        return pale * (1 - q) ** 2 * (1 - down) - deep * q ** 2.2 - legs * down + wave * np.sin(x * 9 / high * 5 + z * 7 / high * 5) * np.sin(y * 11 / high * 5)
    return g


def ears(t, points, wide, sw, inner=None, thick=.30, steps=3):
    """A cupped ear: base, middle, tip. wide: half width in the middle."""
    (a, b, c) = points
    radii = [(wide * .55, wide * thick * 1.5), (wide, wide * thick), (wide * .12, wide * .10)]
    front = (lambda q, k: inner if k in (3, 4) and .15 < q < .8 else sw) if inner else None
    t.add(twin(tube([a, b, c], radii, sw, 8, steps, colour=front, helper=(0, 0, -1))))


def hooves(t, x, z, r, high, sw="charcoal", long=1.12, low=0.0, split=True):
    """A pair of hooves that stand flat: two toes each, or one round hoof for the horse family (split=False)."""
    if not split:
        ring = [(x, low + high, z - r * .06), (x, low + high * .8, z), (x, low + high * .4, z + r * .14), (x, low, z + r * .28)]
        t.add(twin(limb(ring, [(r * .84, r * .86), (r * .98, r * 1.02), (r * 1.05, r * long), (r * 1.13, r * 1.12 * long)], sw, 10, helper=(0, 0, 1))))
        return
    out = []
    for s in (1, -1):
        ring = [(x + s * r * .40, low + high, z - r * .10), (x + s * r * .47, low + high * .72, z + r * .02), (x + s * r * .52, low + high * .34, z + r * .22), (x + s * r * .54, low, z + r * .36)]
        out += limb(ring, [(r * .50, r * .84), (r * .56, r * 1.02), (r * .56, r * 1.12), (r * .52, r * 1.22)], sw, 8, helper=(0, 0, 1))
    t.add(twin(out))


def legs(f, x, z, elbow, r, hind=False, k=None, long=0.0):
    """A pair of hoofed legs in the skin, with a knee or a hock, a thin shin and an ankle above the hoof. elbow: the height
    where the leg leaves the body; r: about the thickness of the shin. Gives back where the hoof stands (z)."""
    if hind:
        rows = [(1.06, .02, 2.1, 3.7), (.86, .07, 1.6, 2.5), (.70, .02, 1.12, 1.55), (.585, -.085, .98, 1.22), (.525, -.125, 1.16, 1.5), (.45, -.115, .92, 1.16),
                (.29, -.085, .82, .98), (.15, -.06, 1.04, 1.18), (.095, -.035, .92, 1.0)]
    else:
        rows = [(1.06, -.02, 2.0, 2.7), (.84, 0, 1.55, 1.9), (.66, .015, 1.12, 1.28), (.545, .025, 1.24, 1.36), (.46, .015, .92, 1.04), (.29, 0, .82, .98), (.15, 0, 1.04, 1.18), (.095, .025, .92, 1.0)]
    f.tube([(x, elbow * h, z + elbow * dz) for h, dz, _, _ in rows], [(r * a, r * b) for _, _, a, b in rows], k or r * 1.3, both=True)
    return z + elbow * rows[-1][1]


def locks(t, f, path, n, long, wide, sw, lean=(0, 0, 0), thick=.34, both=False, sides=6):
    """Hair that stands on the skin along a line (a mane, a beard, a crest): n flat locks, each rooted in the skin."""
    line = np.array(curve(path, [1] * len(path), 8)[0])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    want = [(np.interp(q, s, line[:, 0]), np.interp(q, s, line[:, 1]), np.interp(q, s, line[:, 2])) for q in np.linspace(0, s[-1], n)]
    out = []
    for i, (p, d) in enumerate(zip(*f.onto(want))):
        far = long * (.55 + .45 * math.sin(math.pi * (i + .8) / (n + .6))) * (1 + .10 * (i % 2))
        at = lambda q, l: tuple(p[j] + d[j] * far * q + lean[j] * l for j in range(3))
        out += tube([at(-.3 * wide / far, 0), at(.55, .35), at(1, 1)], [(wide * .9, wide * thick), (wide, wide * thick * .9), (wide * .22, wide * thick * .3)], sw, sides, 2, helper=(1, 0, 0))
    t.add(twin(out) if both else out)


def near(points, wave=0.0, step=9.0):
    """A coat patch: soft balls (x, y, z, r); a fifth value means on both sides. wave: how ragged the edge is."""
    def g(x, y, z):
        out = None
        for q in points:
            d = q[3] - np.sqrt(((np.abs(x) if len(q) == 5 else x) - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2)
            out = d if out is None else np.maximum(out, d)
        return out + wave * (np.sin(y / step * 2.1 + z / step) + np.sin(z / step * 1.7 - x / step * 1.3))
    return g


def donkey():
    t = cm("animal_donkey_a", 75, .45)
    f = Flesh()
    f.tube([(0, 91, -50), (0, 92, -38), (0, 86, -12), (0, 86, 12), (0, 91, 32), (0, 92, 42)], [(8, 11), (15.5, 17), (17.8, 20.4), (18.4, 21.6), (14.4, 20), (8.6, 14.4)], 4)
    f.tube([(0, 95, 30), (0, 108, 44), (0, 119, 54)], [(8.2, 16), (6.4, 11.6), (5.6, 8)], 8)
    f.tube([(0, 121, 54), (0, 117, 64), (0, 107.4, 74), (0, 99.6, 81)], [(6.6, 7.8), (6.4, 8), (4.7, 6.0), (4.7, 5.0)], 5)
    f.ball((0, 98.5, 82.6), (5.4, 5.6, 5.4), 4).ball((3.4, 121, 63), (3, 2, 4), 2, both=True)
    f.ball((2.6, 112, 61), (4.4, 7.4, 8), 4, both=True)
    f.ball((8, 88, 31), (6.8, 17, 10), 7, turn=-12, both=True)
    f.ball((8.5, 87, -37), (8.8, 17.4, 15), 7, both=True)
    a, b = legs(f, 9, 33, 72, 3.2), legs(f, 9.8, -36, 74, 3.3, True)
    belly = lambda x, y, z: np.minimum(75 - y, 22 - np.abs(z)) - np.maximum(0, np.abs(x) - 12)
    muzzle = lambda x, y, z: np.minimum((z - 74) * .75 - (y - 104) * .7, y - 88)
    ring = near([(6.4, 117.5, 63.5, 3.6, 1)])
    back = lambda x, y, z: np.minimum(np.minimum(1.9 - np.abs(x), y - 96), 34 - z)
    cross = lambda x, y, z: np.minimum(1.7 - np.abs(z - 27), y - 84)
    t.add(f.skin("ash", [("cream", belly), ("cream", muzzle), ("cream", ring), ("charcoal", back), ("charcoal", cross)], cell=1.8, faces=3300, shade=coat(68, 108, .14, .06, .10)))
    locks(t, f, [(0, 113, 22), (0, 126, 38), (0, 138, 50), (0, 136, 62)], 11, 6.4, 3.3, "charcoal")
    eyes(t, f, 6.4, 117.5, 63.5, 1.7, lid="ash")
    seam(t, f, [(0, 97.4, 92), (3.4, 98.2, 86), (4.8, 101.4, 78)], .34, both=True)
    nostrils(t, f, 2.8, 101.4, 90, .95)
    ears(t, [(3, 123, 53), (6.8, 136, 51.5), (9.6, 152, 52.5)], 3.9, "ash", "cream", .36)
    hooves(t, 9, a, 3.5, 7, split=False)
    hooves(t, 9.8, b, 3.5, 7, split=False)
    t.add(tube([(0, 98, -52), (0, 95, -61), (0, 78, -64), (0, 60, -62), (0, 52, -61), (0, 36, -61)], [3, 2.0, 1.4, 1.3, 2.9, .4], "ash", 7, colour=lambda q, k: "charcoal" if q > .62 else "ash"))
    return metres(t)


def cow():
    t = cm("animal_cow_nguni_a", 75, .5)
    f = Flesh()
    f.tube([(0, 113, -76), (0, 114, -62), (0, 105, -30), (0, 101, 4), (0, 106, 36), (0, 108, 56)], [(12, 13), (20, 20), (26, 27), (28, 30), (23, 29), (14, 21)], 5)
    f.ball((0, 127, 40), (8, 11, 17), 10)                                             # a low hump, as on a Nguni
    f.tube([(0, 113, 48), (0, 124, 70), (0, 131, 84)], [(12, 22), (9.4, 16), (8.6, 12)], 9)
    f.tube([(0, 98, 60), (0, 105, 75), (0, 117, 86)], [(2.4, 8), (2.2, 8), (2.2, 5)], 7)  # dewlap
    f.tube([(0, 134, 83), (0, 131, 94), (0, 120, 107), (0, 111.4, 115)], [(8.6, 8.8), (9.4, 10.4), (7, 8.2), (7.2, 6.6)], 5)
    f.ball((0, 109.6, 117.5), (7.8, 6.0, 5.6), 4).ball((6, 133.4, 95), (3.6, 2.6, 5), 3, both=True)
    f.ball((13, 100, 44), (9.4, 21, 14), 8, turn=-14, both=True)
    f.ball((13, 108, -58), (11.4, 20, 19), 9, both=True)
    f.ball((9, 122, -66), (4, 5, 7), 6, both=True)                                    # hip bones
    a, b = legs(f, 13, 47, 80, 4.4), legs(f, 14.3, -57, 86, 4.5, True)
    f.ball((0, 80, -42), (10, 9.6, 12.6), 6)
    udder = near([(0, 73, -42, 11.4)])
    patch = near([(24, 118, 10, 23), (22, 98, -34, 15), (-24, 110, -30, 24), (-25, 98, 27, 17), (14, 124, 50, 14), (0, 134, -8, 12), (-13, 118, 60, 12), (0, 132, 76, 13), (18, 118, -66, 11)], 1.5, 8)
    specks = near([(27, 92, 6, 3.4), (26, 104, -14, 3.0), (25, 90, 20, 2.6), (-27, 112, 4, 3.4), (-27, 96, -8, 3.0), (-26, 100, 6, 2.4), (19, 118, 44, 2.6), (22, 116, -24, 2.8), (-17, 92, 47, 2.8)])
    head = lambda x, y, z: np.minimum((z - 80) * .75 + (y - 118) * .5, y - 100)
    nose = lambda x, y, z: np.minimum((z - 108) * .72 - (y - 113) * .7, y - 98)
    t.add(f.skin("sign_white", [("pink", udder), ("maroon", patch), ("maroon", specks), ("maroon", head), ("skin_deep", nose)], cell=2.4, faces=4000, shade=coat(78, 134, .06, .0, .08)))
    eyes(t, f, 9, 132, 97, 2.3, lid="maroon")
    ears(t, [(7.5, 135, 86), (17, 134, 84), (28, 130, 84)], 5.6, "maroon", "peach", .36)
    t.add(twin(tube([(5, 139, 86), (15, 143, 84), (25, 152, 86), (27, 166, 89)], [2.8, 2.4, 1.6, .35], "cream", 8, 4, colour=lambda q, k: "charcoal" if q > .85 else "cream")))
    nostrils(t, f, 3.6, 113, 123, 1.4)
    seam(t, f, [(0, 106.4, 125), (5, 106.6, 120), (7.6, 110, 111)], .5, "black", both=True)
    for x, z in ((4, -38), (4, -46)):
        t.add(twin(m.tube((x, 74, z), (x * 1.05, 67.5, z), 1.5, "pink", segments=6, r1=1.0)))
    hooves(t, 13, a, 5.0, 8.5)
    hooves(t, 14.3, b, 5.0, 8.5)
    t.add(tube([(0, 121, -80), (0, 117, -89), (0, 96, -91), (0, 70, -89), (0, 60, -89), (0, 42, -88)], [3.4, 2.4, 1.9, 1.6, 3.6, .5], "sign_white", 7, colour=lambda q, k: "maroon" if q > .62 else "sign_white"))
    return metres(t)


def goat():
    t = cm("animal_goat_a", 75, .4)
    f = Flesh()
    f.tube([(0, 65, -33), (0, 65, -25), (0, 60, -8), (0, 59, 9), (0, 62, 24), (0, 63, 30)], [(6, 6.5), (9.8, 10.4), (12.4, 13.4), (12.8, 14), (10.4, 13.2), (6.4, 9)], 3)
    f.tube([(0, 65, 22), (0, 74, 32), (0, 81, 38)], [(6.2, 11), (4.8, 7.6), (4.4, 5.4)], 5)
    f.tube([(0, 85, 37), (0, 83.4, 43), (0, 78, 49.5), (0, 75, 53)], [(4.6, 4.8), (4.7, 5.3), (3.2, 3.9), (3.0, 3.1)], 3)
    f.ball((3.2, 85, 43), (2, 1.5, 2.8), 1.5, both=True)
    f.ball((5.4, 61, 21), (4.6, 10.8, 6.4), 4, turn=-12, both=True)
    f.ball((6, 61, -24), (5.6, 11.4, 9.6), 4, both=True)
    a, b = legs(f, 6.3, 22.6, 50, 2.2), legs(f, 6.8, -23.6, 50, 2.25, True)
    fur = lambda x, y, z: (z - 17) + (y - 60) * .35 - 14 * np.maximum(0, (50 - y) / 12) + 1.0 * np.sin(y * .9 + np.abs(x))
    blaze = lambda x, y, z: np.minimum(1.6 - np.abs(x), (z - 43) * .7 + (y - 82) * .7 - 1)
    t.add(f.skin("sign_white", [("brick", fur), ("sign_white", blaze)], cell=1.3, faces=3200, shade=coat(46, 74, .08, .0, .08)))
    eyes(t, f, 4.6, 84.6, 43.6, 1.3, lid="brick")
    ears(t, [(3.6, 85.5, 38), (9.0, 82, 37.5), (12.4, 71, 41)], 3.2, "brick", "peach", .34)
    t.add(twin(tube([(2, 88, 38), (3.4, 95, 35.5), (6, 101, 30), (8, 103, 25)], [2.0, 1.6, 1.1, .25], "bark", 8, 3)))
    t.add(tube([(0, 76, 52), (0, 70.5, 52), (0, 62, 49.5)], [2.0, 1.8, .25], "sign_white", 7))
    nostrils(t, f, 1.5, 76.6, 57, .55)
    seam(t, f, [(0, 73.8, 58), (2.2, 74.2, 54), (3.0, 76.4, 49)], .24, both=True)
    hooves(t, 6.3, a, 2.5, 4.6)
    hooves(t, 6.8, b, 2.5, 4.6)
    t.add(tube([(0, 68, -34), (0, 74, -39), (0, 80, -40), (0, 83, -38)], [2.4, 2.5, 2.2, .4], "sign_white", 7))
    return metres(t)


def sheep():
    t = cm("animal_sheep_a", 80, .4)
    f = Flesh()
    f.tube([(0, 57, -24), (0, 58, -14), (0, 57, 0), (0, 58, 14), (0, 60, 22)], [(10, 11), (14, 15), (15, 16.4), (14, 15.4), (9, 11)], 4)
    f.tube([(0, 65, 20), (0, 73, 30), (0, 77, 34)], [(9, 11), (7.4, 8.4), (6.2, 6)], 5)
    turn = math.pi * (3 - math.sqrt(5))                                               # the wool: soft lumps laid like seeds, all the way round
    for i in range(96):
        h = 1 - 2 * (i + .5) / 96
        w, a = math.sqrt(1 - h * h), i * turn
        x, y, z = 15.6 * w * math.cos(a), 57.5 + 16.4 * w * math.sin(a), 29.5 * h
        if y > 41:
            f.ball((x, y, z), (5.2, 5.2, 5.4), 1.2)
    for i in range(12):                                                               # and round the neck
        a = math.tau * i / 12
        f.ball((7.4 * math.sin(a), 71 + 7.4 * math.cos(a), 29.5 - 3 * math.cos(a)), (3.8, 3.8, 3.8), 1.0)
    f.ball((0, 81.6, 33), (4.8, 3.4, 4.0), 1.4)
    t.add(f.skin("cream", [], cell=1.35, faces=3550, shade=lambda x, y, z: .05 * np.sin(x * 1.9 + z * .7) * np.sin(y * 1.7 - z * 1.3) - .10 * np.clip((50 - y) / 12, 0, 1)))
    g = Flesh()
    g.tube([(0, 78.4, 34), (0, 77.4, 41), (0, 71, 48), (0, 68, 51.4)], [(4.9, 5.2), (5.2, 5.8), (3.8, 4.5), (3.4, 3.4)], 3).ball((3.6, 80, 41), (2, 1.6, 3), 1.4, both=True)
    t.add(g.skin("charcoal", [], cell=.9, faces=700))
    h = Flesh()
    a, b = legs(h, 7.2, 17.5, 46, 2.3), legs(h, 7.4, -18, 48, 2.35, True)
    t.add(h.skin("charcoal", [], cell=1.0, faces=1100))
    eyes(t, g, 5, 79, 42.6, 1.35, "lamp_amber", False, .2, lid="charcoal")
    eyes(t, g, 5.4, 79, 43.4, .75, "black", True, .95)
    ears(t, [(4.2, 80, 37), (10.4, 78.4, 37), (16, 73.6, 38)], 3.1, "charcoal", "skin_deep", .36)
    nostrils(t, g, 1.6, 70, 56, .55, "black")
    seam(t, g, [(0, 66.8, 57), (2.4, 67.2, 53), (3.4, 69.6, 47)], .22, "black", both=True)
    hooves(t, 7.2, a, 2.5, 4.2, "black")
    hooves(t, 7.4, b, 2.5, 4.2, "black")
    return metres(t)


def dog():
    """An Africanis kind of dog: lean, short coated, one ear that tips over, a tail that curls up."""
    t = cm("animal_dog_a", 75, .35)
    f = Flesh()
    f.tube([(0, 47, -25), (0, 47, -17), (0, 46, -5), (0, 43.4, 8), (0, 45, 18), (0, 47.6, 23)], [(4.8, 5.4), (6.8, 7.6), (6.6, 7.2), (8.2, 10.4), (7.4, 9.8), (4.8, 6.4)], 3)
    f.tube([(0, 48.4, 18), (0, 56, 24.4), (0, 61, 28)], [(5.4, 7.8), (4.6, 6), (4.6, 5.2)], 4)
    f.ball((0, 64.4, 29.6), (5.9, 5.4, 6.2), 2).ball((2.6, 67, 33.4), (2, 1.3, 2.4), 1.2, both=True)
    f.tube([(0, 63.8, 33), (0, 62.2, 39), (0, 61.4, 44.4)], [(3.7, 3.7), (2.9, 2.8), (2.4, 2.2)], 1.8)
    f.tube([(0, 60, 34), (0, 59.2, 42)], [(2.4, 1.5), (1.7, 1.2)], .9)
    f.ball((3.8, 46.4, 16), (3.7, 8.6, 5.4), 3, turn=-14, both=True)
    f.tube([(4.4, 40, 14.4), (4.6, 32, 12.8), (4.6, 24, 14.6), (4.6, 20.4, 15), (4.6, 9, 14.2), (4.6, 4.6, 14)], [(3.0, 3.8), (2.4, 2.8), 2.0, 2.1, 1.7, 1.9], 1.8, both=True)
    f.ball((3.9, 45, -17.5), (4.0, 8.6, 7.4), 3, both=True)
    f.tube([(4.9, 39, -16.4), (5.3, 31, -12.8), (5.3, 24, -16), (5.3, 17.4, -21.8), (5.3, 9, -20.6), (5.3, 4, -19.8)], [(3.7, 5.4), (3.0, 4.0), (2.1, 2.5), (1.7, 2.2), 1.6, 1.8], 1.8, both=True)
    paw(f, 4.6, 14.4, 2.25, 4.0)
    paw(f, 5.3, -19.4, 2.15, 3.9)
    f.floor = 0
    belly = lambda x, y, z: np.minimum(np.minimum(38.6 + np.maximum(0, z - 5) * .8 - y, z + 8), y - 34) - np.maximum(0, np.abs(x) - 4.6) * 1.4
    chest = lambda x, y, z: np.minimum(3.6 - np.abs(x) - np.maximum(0, y - 50) * .25, np.minimum(z - 17 - np.maximum(0, y - 44) * .55, 60 - y))
    socks = lambda x, y, z: 8.4 + .8 * np.sin(z * 1.3 + x) - y
    face = lambda x, y, z: z - 39.0 + (y - 60) * .45
    t.add(f.skin("bread", [("cream", belly), ("cream", chest), ("cream", socks), ("skin_dark", face)], cell=.95, faces=3900, shade=coat(38, 56, .12, .04, .04)))
    eyes(t, f, 3.1, 66.2, 35, 1.15, "skin_deep", lid="bread")
    ear = lambda s: tube([(3.0, 67.6, 28), (5.2, 72.4, 28), (6.2, 77.4, 28.6)] if s > 0 else [(-3.0, 67.0, 28), (-5.2, 72.4, 28.6), (-7.4, 73.6, 31.8), (-9.2, 70.0, 34.6)],
                         [(1.7, 1.2), (2.7, .8), (.3, .25)] if s > 0 else [(1.8, 1.0), (2.4, .6), (2.2, .5), (.4, .25)], "skin_dark", 8, 3, colour=lambda q, k: "peach" if s > 0 and k in (3, 4) and .15 < q < .8 else "skin_dark", helper=(0, 0, -1))
    t.add(ear(1), ear(-1))
    t.add(m.blob((0, 62.8, 45.8), (1.4, 1.05, 1.0), "black", subdiv=1, smooth=True))
    seam(t, f, [(0, 60.6, 47), (1.7, 60.2, 45), (2.6, 60.6, 40), (3.3, 61.8, 36.6)], .22, "black", both=True)
    t.add(tube([(0, 50, -23), (0, 53.6, -30), (0, 61, -33.4), (0, 67.6, -30.4), (0, 68, -25.6)], [2.4, 2.0, 1.8, 1.4, .4], "bread", 7, 4, colour=lambda q, k: "cream" if q > .78 else "bread"))
    return metres(t)


def cat():
    t = cm("animal_cat_a", 75, .3)
    f = Flesh()
    f.tube([(0, 5, -7), (0, 10, -5.4), (0, 17, -1.6), (0, 22, 1.4), (0, 25.5, 2.6)], [(7, 7), (6.8, 7.4), (5.2, 5.8), (4.2, 4.6), (3.4, 3.6)], 3, helper=(0, 0, -1))
    f.ball((0, 29.2, 3.6), (4.7, 4.2, 4.4), 1.6)
    f.ball((1.2, 27.4, 7.4), (1.6, 1.35, 1.5), 1.2, both=True)
    f.ball((0, 26.3, 6.8), (1.4, 1.1, 1.4), 1)
    f.ball((5.4, 6.4, -2.6), (3.2, 6, 6.4), 2.5, both=True)                             # haunches
    f.tube([(6.2, 1.7, -3), (6, 1.5, 3), (5.9, 1.4, 5.4)], [(1.9, 1.6), (1.8, 1.4), (1.7, 1.2)], 1.2, both=True)
    f.tube([(2.5, 19, 3.6), (2.5, 12, 5.4), (2.4, 5, 6), (2.4, 2, 6.2)], [(2.4, 2.6), 1.7, 1.45, 1.5], 1.4, both=True)
    f.tube([(2.4, 1.5, 6.4), (2.4, 1.3, 8.6)], [(1.6, 1.4), (1.6, 1.2)], .8, both=True)
    f.tube([(0, 3, -12), (6, 1.9, -15.4), (12.4, 1.7, -11), (13.4, 1.7, -3), (10.8, 1.6, 4)], [1.8, 1.6, 1.5, 1.4, 1.0], 2)
    stripes = lambda x, y, z: np.where((y > 6) & (y < 26), np.sin((y - .25 * np.abs(x) - .5 * z) * 1.05) * 1.4 - .5 - np.maximum(0, z - .7) * 1.2, -2.0)
    crown = lambda x, y, z: np.where((y > 29.5) & (z < 7.2), np.sin(np.abs(x) * 2.6 + 1.6) * .8 - .1 - np.maximum(0, 31 - y), -2.0)
    ring = lambda x, y, z: np.where((y < 4.4) & (x > 5) & ((x > 9) | (z < -11)), np.sin(np.arctan2(x - 4, z + 5) * 9) * 1.2 - .1, -2.0)
    bib = lambda x, y, z: np.minimum(3.2 - np.abs(x), np.minimum(z - 2.2, 26.8 - y)) - np.maximum(0, 13 - y)
    mouth = near([(0, 27.0, 8.2, 2.7)])
    paws = lambda x, y, z: np.minimum(3.0 - y, z - 3.2) - np.where(x > 8.6, 9, 0)
    t.add(f.skin("ash", [("charcoal", stripes), ("charcoal", crown), ("charcoal", ring), ("sign_white", bib), ("sign_white", mouth), ("sign_white", paws)], cell=.52, faces=3300))
    eyes(t, f, 2.1, 30.0, 7.4, .95, "lime", False, -.02)
    eyes(t, f, 2.2, 30.0, 7.8, .5, "black", True, .78)
    t.add(m.blob((0, 28.2, 8.9), (.6, .42, .45), "pink", subdiv=1, smooth=True))
    ears(t, [(2.8, 32, 3.2), (3.5, 34, 3.1), (4.0, 36.8, 3)], 1.75, "ash", "pink", .22)
    for y, dy in ((27.7, .5), (27.2, -.2)):
        t.add(twin(m.tube((1.9, y, 8.2), (6.2, y + dy, 7.6), .09, "sign_white", segments=4, r1=.04)))
    return metres(t)


def feet(t, x, top, z, r, sw, toe, back=True, knee=0.0):
    """Two bird legs with three toes forward and one back. knee: how far the joint in the middle bends back."""
    leg = tube([(x, top, z), (x, top * .55, z - knee), (x, r * 1.2, z + r * .5)], [r * 1.25, r, r * .95], sw, 7)
    for a in (-34, 0, 34) + ((180,) if back else ()):
        q = math.radians(a)
        long = toe * (.55 if a == 180 else 1.0)
        leg += tube([(x, r * 1.1, z + r * .5), (x + long * .6 * math.sin(q), r * .95, z + r * .5 + long * .6 * math.cos(q)),
                     (x + long * math.sin(q), r * .35, z + r * .5 + long * math.cos(q))], [r * .9, r * .8, r * .3], sw, 6, 2)
    t.add(twin(leg))


def feather(a, b, c, wide, sw, thick=.16, up=(0, 1, 0)):
    return tube([a, b, c], [(wide * .6, wide * thick), (wide, wide * thick), (wide * .25, wide * thick * .5)], sw, 6, 3, helper=up)


def feathers(t, f, rows, lift=.10, far=40.0, thick=.15):
    """Long feathers that lie along both sides of a body like tiles: (y0, z0, y1, z1, half width, colour) from root to tip.
    A seventh number is how far out the tip stands when it reaches past the body. Lay the lowest first. colour: a swatch, or
    (swatch, lighter or darker)."""
    roots = [(far, r[0] + (r[2] - r[0]) * q, r[1] + (r[3] - r[1]) * q) for r in rows for q in (0, .55, 1)]
    pts, nrm = f.side(roots)
    for i, r in enumerate(rows):
        p, n = pts[3 * i:3 * i + 3], nrm[3 * i:3 * i + 3]
        w = r[4]
        ways = [tuple(p[j] + n[j] * (w * thick * (.35 if j else -1.1) + lift * i * bool(j))) for j in range(3)]
        if len(r) > 6:
            ways[2] = (r[6], r[2], r[3])
        q, rad = curve(ways, [(w * .34, w * thick * .6), (w, w * thick * 1.1), (w * .22, w * thick * .5)], 3)
        sw, tone = r[5] if isinstance(r[5], tuple) else (r[5], 0.0)
        t.add(twin(limb(q, rad, sw, 6, helper=tuple(n[1]), tone=tone)))


def chicken():
    t = cm("animal_chicken_a", 75, .3)
    f = Flesh()
    f.tube([(0, 28, -11), (0, 24, -7), (0, 20.5, 0), (0, 22, 6), (0, 27, 9.4), (0, 32, 10.8)], [(2.6, 4), (5.4, 6), (7.6, 7.8), (6.4, 6.8), (4, 4.4), (2.5, 2.7)], 2.5)
    f.ball((0, 34.6, 11.6), (2.5, 2.5, 2.8), 1.5)
    f.ball((3.2, 15.5, .6), (2.6, 4, 3.2), 2, both=True)
    hackle = lambda x, y, z: (y - 25) + (z - 6) * .55 + .9 * np.sin(np.arctan2(x, z - 7) * 9)
    t.add(f.skin("brick", [("orange", hackle)], cell=.75, faces=2100, shade=lambda x, y, z: .06 * np.sin(z * 1.6 + y) * np.sin(y * 1.5) - .10 * np.clip((18 - y) / 8, 0, 1)))
    row = [(18.4 + 1.5 * i, -3 - .6 * i, 18.6 + 1.7 * i, -12.4 - .3 * i, 1.5, "tank_green" if i % 2 else "black", 5.2 - .5 * i) for i in range(4)]
    row += [(18.4 + 1.8 * i, 3.4 - .4 * i, 18 + 2.0 * i, -5.4 - .6 * i, 1.7, "brick_dark" if i % 2 else ("brick_dark", -.12)) for i in range(4)]
    feathers(t, f, row, .07)
    for i, (x, up, far) in enumerate(((0, 47, 25), (1.5, 45, 27), (3.0, 41.5, 26), (4.4, 37.5, 25.5), (1.0, 40, 29), (2.6, 36, 28))):   # sickle feathers of the tail
        q = tube([(x * .5, 27 - .4 * i, -8), (x * .9, up - 7, -11.4 - .3 * i), (x * 1.3, up, -17 - .4 * i), (x * 1.6, up - 5, -far + 1.6), (x * 1.8, up - 12, -far - .6)],
                 [(1.0, .5), (1.6, .45), (1.7, .4), (1.2, .3), (.25, .12)], "tank_green" if i % 2 else "black", 7, 4, helper=(1, 0, 0))
        t.add(twin(q) if x else q)
    comb = [(9.0, 36.0), (8.6, 39.2), (10.0, 38.3), (10.7, 40.6), (11.9, 38.9), (13.0, 40.2), (13.6, 38.0), (14.4, 37.0), (13.2, 35.4)]
    t.add(m.outward(m.rotate(m.prism([(-z, y) for z, y in comb], -.45, .45, "red"), "y", 90)))
    t.add(tube([(0, 34.7, 13.6), (0, 34.6, 15.4), (0, 33.8, 17.2)], [(1.2, 1.1), (.9, .9), .15], "lamp_amber", 7))
    t.add(twin(m.blob((.9, 31.8, 13.8), (.75, 1.8, .8), "red", subdiv=1, smooth=True)))
    eyes(t, f, 2.4, 35.4, 12.8, .6, lid="orange")
    feet(t, 3.2, 13.5, .8, .75, "lamp_amber", 5.2)
    return metres(t)


def guineafowl():
    t = cm("animal_guineafowl_a", 75, .3)
    f = Flesh()
    f.tube([(0, 18, -21), (0, 23, -14), (0, 29, -5), (0, 28.5, 5), (0, 31, 11.5), (0, 35.4, 14)], [(2.8, 2.2), (6.8, 6.2), (9.8, 10.2), (8.8, 9.4), (4.8, 5.6), (2.5, 2.8)], 3)
    f.ball((3.4, 20.0, 0), (3, 4, 3.4), 2, both=True)
    t.add(f.skin("charcoal", [], cell=.95, faces=1600))
    rows = [(17 + 2.6 * i, 2 - 1.0 * i, 17.4 + 2.4 * i, -15 - .8 * i, 1.7, ("charcoal", .10 if i % 2 else .02)) for i in range(4)]
    feathers(t, f, rows, .05)
    want = []
    for r in range(11):                                       # white dots all over the plumage, laid like a net
        z = -18.4 + 2.75 * r
        y = float(np.interp(z, [-21, -14, -5, 5, 11.5], [18, 23, 29, 28.5, 31]))
        n = 13 if r > 1 else 9
        for i in range(n):
            a = math.radians(-128 + 256 * (i + (.5 if r % 2 else 0)) / n)
            want.append((12 * math.sin(a), y + 12 * math.cos(a), z))
    for p, d in zip(*f.onto(want)):
        if p[1] > 19.5 or p[2] < -8:
            t.add(limb([tuple(p - d * .3), tuple(p + d * .16)], [.62, .4], "sign_white", 5))
    t.add(tube([(0, 33.5, 13.4), (0, 39, 14.6), (0, 44.6, 15.2)], [2.5, 1.6, 1.6], "sky", 9))
    g = Flesh()
    g.ball((0, 45.6, 16.2), (2.0, 2.0, 2.3), 1).tube([(0, 45.2, 17.8), (0, 44.9, 19.4), (0, 44.2, 20.8)], [(.9, 1.0), (.75, .8), .3], .8)
    t.add(g.skin("blue", [("red", lambda x, y, z: z - 18.1)], cell=.42, faces=420))
    t.add(tube([(0, 46.6, 16), (0, 49, 15), (0, 50.6, 13.4)], [1.2, .9, .3], "ochre", 7), twin(m.blob((.9, 43.6, 17.8), (.5, 1.2, .5), "red", subdiv=1, smooth=True)))
    eyes(t, g, 1.8, 46.1, 17.2, .5, lid="blue")
    feet(t, 3.4, 18, 0, .75, "charcoal", 5.2)
    return metres(t)


def elephant():
    t = cm("animal_elephant_a", 75, .8)
    f = Flesh()
    f.tube([(0, 212, -128), (0, 222, -104), (0, 212, -50), (0, 210, 8), (0, 226, 62), (0, 232, 88)], [(38, 44), (56, 64), (70, 82), (71, 84), (56, 70), (40, 52)], 16)
    f.tube([(0, 262, 104), (0, 254, 124), (0, 236, 146)], [(40, 44), (39, 44), (28, 34)], 16)
    f.ball((15, 296, 104), (22, 18, 27), 14, both=True)                              # the two humps of the forehead
    f.tube([(0, 238, 146), (0, 205, 166), (0, 160, 173), (0, 110, 170), (0, 64, 168), (0, 34, 176), (0, 20, 194), (0, 27, 210)], [(27, 30), (21, 23), (17, 18), (13.5, 14), (10.6, 11), (9, 9.4), (7.8, 8), (6.2, 6.4)], 10)
    f.ball((18, 212, 134), (14, 13, 16), 10, both=True)
    f.ball((0, 198, 138), (13, 11, 20), 8)                                            # the lower lip
    for x, rows in ((37, [(66, 196, 26, 36), (62, 150, 24, 27), (62, 104, 21.5, 22), (61, 70, 20, 20.5), (60, 34, 18.6, 19), (61, 10, 22, 23)]),
                    (37, [(-98, 194, 30, 42), (-94, 148, 26, 31), (-92, 104, 21.5, 23), (-99, 72, 19.4, 20.6), (-101, 34, 18, 18.6), (-99, 10, 21.4, 22.4)])):
        f.tube([(x, b, a) for a, b, _, _ in rows], [(c, d) for _, _, c, d in rows], 14, both=True)
    f.floor = 0

    def folds(x, y, z):                                       # wrinkles round the trunk, the knees and the shoulder, as shade
        line = lambda d, w: np.exp(-(d / w) ** 2)
        trunk = np.clip((z - 148) / 12, 0, 1) * np.clip((232 - y) / 20, 0, 1)
        knees = line(np.minimum(np.minimum(np.abs(y - 92), np.abs(y - 80)), np.abs(y - 68)), 2.6) * (z < 100)
        body = line(z - 34 - (y - 200) * .16, 5) * (y > 130) * np.clip(np.abs(x) / 40, 0, 1) + line(z + 62 + (y - 190) * .16, 5) * (y > 140) * np.clip(np.abs(x) / 40, 0, 1)
        return -.13 * trunk * np.maximum(0, np.sin(y * .50 + z * .35)) - .10 * knees - .09 * body - .08 * np.clip((60 - y) / 60, 0, 1) * (z < 130) + .03 * np.sin(x * .12 + z * .09) * np.sin(y * .13 - z * .05) - .05 * np.clip((y - 262) / 40, 0, 1)
    t.add(f.skin("ash", [], cell=4.8, faces=3850, shade=folds))
    g = Flesh()                                               # the wide ears of the African elephant, one thin leaf with a folded top edge
    for c, r in (((70, 262, 82), (42, 38, 5)), ((66, 222, 84), (35, 38, 5)), ((56, 184, 90), (19, 30, 5)), ((42, 254, 100), (20, 36, 7))):
        g.ball(c, r, 12)
    g.tube([(40, 286, 98), (66, 298, 84), (96, 288, 76), (108, 264, 76)], [(5, 7), (5, 7), (4, 6), (3, 4)], 4)
    inner = lambda x, y, z: np.minimum(z - (86 + (66 - x) * .14), 30 - np.sqrt(((x - 66) * .95) ** 2 + ((y - 236) * .62) ** 2))
    side = g.skin("ash", [], cell=4.0, faces=800, shade=lambda x, y, z: -.16 * np.clip(inner(x, y, z) / 9, 0, 1) - .09 * np.maximum(0, np.sin(np.arctan2(y - 262, x - 34) * 9)) * np.clip((np.hypot(x - 34, y - 262) - 22) / 20, 0, 1))
    t.add(twin(m.rotate(side, "y", 30, about=(38, 250, 100))))
    t.add(twin(tube([(19, 214, 142), (25, 190, 164), (29, 172, 190), (26, 170, 218), (22, 178, 236)], [7.4, 6.8, 5.8, 3.9, .9], "cream", 10, 4)))
    eyes(t, f, 38, 256, 136, 4.6, lid="ash")
    seam(t, f, [(0, 188, 158), (12, 192, 154), (24, 204, 146), (28, 214, 138)], 1.2, "charcoal", both=True)
    (_, y, z), n = f.on(0, 27, 224)
    t.add(twin(m.blob((2.4, y, z - .4), (1.5, 1.8, .9), "charcoal", subdiv=1, smooth=True)))
    for z, x in ((62, 37), (-98, 37)):
        for a in (-52, -18, 18, 52):
            q = math.radians(a)
            (b, c, d), n = f.on(x + 32 * math.sin(q), 6, z + 32 * math.cos(q), .5)
            t.add(twin(m.blob((b - n[0], 5.6, d - n[2]), (5.0, 5.4, 3.0), "cream", subdiv=1, smooth=True)))
    t.add(tube([(0, 240, -150), (0, 222, -172), (0, 130, -170), (0, 108, -169), (0, 84, -168)], [7.5, 5, 3, 5.6, 1], "ash", 8, colour=lambda q, k: "charcoal" if q > .6 else "ash"))
    return metres(t)


def hadeda():
    t = cm("animal_hadeda_a", 75, .3)
    f = Flesh()
    f.tube([(0, 26.5, -22), (0, 28.5, -16), (0, 30, -6), (0, 31, 5), (0, 36, 12), (0, 43.5, 16), (0, 48.6, 18)], [(3, 1.8), (5.6, 5), (8, 8.4), (7.4, 8), (4.4, 4.8), (2.7, 2.8), (2.4, 2.4)], 3)
    f.ball((0, 50.4, 19.6), (2.6, 2.6, 3.4), 1.5)
    f.ball((3, 23.5, -2), (2.6, 4.6, 3.4), 2, both=True)
    t.add(f.skin("ash", [("galv_dark", lambda x, y, z: y - 41)], cell=.85, faces=1900, shade=lambda x, y, z: -.10 * np.clip((y - 28) / 10, 0, 1) + .06 * np.sin(z * 1.5 + y) * np.sin(y * 1.7)))
    for i, (x, y, z) in enumerate(((0, 24.6, -34), (1.9, 25, -33), (3.6, 25.8, -31))):             # the tail
        q = feather((x * .5, 27.5, -18), (x * .9, 26.6 + .3 * i, -26), (x, y, z), 2.4, "charcoal", .13)
        t.add(twin(q) if x else q)
    row = [(27.5 + 1.3 * i, -1 - .8 * i, 25.6 + 1.2 * i, -25 - 1.2 * i, 1.9, "charcoal", 5.2 - .9 * i) for i in range(4)]    # flight feathers
    row += [(28.6 + 1.9 * i, 5.0 - .5 * i, 26.4 + 2.1 * i, -10.5 - 1.2 * i, 2.0, "galv_dark") for i in range(4)]             # the row over them
    row += [(29.6 + 1.8 * i, 8.0 - .4 * i, 28.2 + 2.0 * i, -2.4 - 1.2 * i, 1.8, sw) for i, sw in enumerate(("tank_green", "purple", "tank_green", "teal"))]   # the shine on the shoulder
    feathers(t, f, row, .13, thick=.16)
    t.add(tube([(0, 50.4, 21), (0, 50.2, 28), (0, 47, 34.4), (0, 41, 38.4)], [(1.4, 1.5), (1.05, 1.15), .8, .25], "charcoal", 8, 4))
    t.add(tube([(0, 51.2, 21.6), (0, 51.0, 26), (0, 49.4, 30.4)], [(.7, .9), (.5, .7), .15], "red", 6))
    seam(t, f, [(2.6, 49.4, 21.6), (2.5, 49.0, 19.4), (2.4, 48.6, 17.4)], .34, "sign_white", both=True)
    eyes(t, f, 2.4, 51.2, 20.6, .62, lid="galv_dark")
    feet(t, 3, 22, -2, .8, "charcoal", 6, knee=1.4)
    return metres(t)


def ostrich():
    t = cm("animal_ostrich_a", 75, .45)
    f = Flesh()
    f.tube([(0, 124, -44), (0, 121, -30), (0, 117, -8), (0, 117, 14), (0, 124, 30), (0, 130, 38)], [(11, 12), (20, 20), (25, 25), (22, 22), (12, 14), (7, 8)], 6)
    rnd = np.random.default_rng(6)
    for r in range(4):                                        # the loose black feathers: soft locks that hang back over each other
        for i in range(9):
            a = math.radians(-112 + 28 * i + (14 if r % 2 else 0))
            if a > math.radians(118):
                continue
            z, w = 16 - 15 * r, rnd.uniform(.9, 1.1)
            s, c = math.sin(a), math.cos(a)
            f.tube([(21 * s, 118 + 20 * c, z), (26.5 * s * w, 116 + 23 * c, z - 11), (28 * s * w, 111 + 23 * c, z - 21)], [5.6, 6.0, 1.8], 2)
    t.add(f.skin("black", [], cell=2.3, faces=1980, shade=lambda x, y, z: .12 * np.sin(z * .55 + y * .3) * np.sin(np.arctan2(x, y - 116) * 8) + .06))

    def plume(a, b, c, d, w):                                 # broad and soft, curled over at the end
        return tube([a, b, c, d], [(w * .4, w * .28), (w, w * .42), (w * 1.05, w * .42), (w * .3, w * .2)], "sign_white", 6, 2, helper=(1, 0, 0))
    for i in range(4):                                        # white plumes on the wings
        y, z = 112 - 3.6 * i, -6 - 6.4 * i
        t.add(twin(plume((22, y + 3, z + 8), (27.5, y - 1, z - 4), (27, y - 8, z - 15), (24, y - 15, z - 17), 5.0)))
    for x, y, d in ((0, 136, 0), (7, 134, 1), (-7, 134, 1), (13, 128, 3), (-13, 128, 3), (4, 126, 2), (-4, 126, 2)):       # and in the tail
        t.add(plume((x * .5, y - 8, -38), (x * .9, y + 1, -50 + d), (x * 1.15, y - 1, -62 + d), (x * 1.3, y - 10, -68 + d), 5.4))
    t.add(tube([(0, 125, 31), (0, 136, 46), (0, 158, 53), (0, 184, 50), (0, 203, 51)], [(8.4, 9.6), 5.6, 4.0, 3.5, 3.6], "peach", 10, 4))
    t.add(m.path_tube([(5.6 * math.sin(q), 137 + 3.2 * math.cos(q), 45.8 - 4.4 * math.cos(q)) for q in [math.tau * i / 12 for i in range(13)]], 1.5, "sign_white", sides=6, smooth=True))
    g = Flesh()
    g.tube([(0, 200, 50.6), (0, 205.6, 52), (0, 207, 56)], [3.7, 4.6, 5.0], 2).tube([(0, 206.6, 57), (0, 205, 64), (0, 203.8, 70)], [(4.2, 3.2), (3.6, 2.1), (2.1, 1.1)], 2)
    t.add(g.skin("peach", [("ochre", lambda x, y, z: z - 61)], cell=1.0, faces=520))
    eyes(t, g, 5, 208.4, 56, 2.1, lid="peach")
    seam(t, g, [(0, 203.4, 72), (2.6, 203.6, 66), (4.2, 204.4, 59)], .34, "charcoal", both=True)
    nostrils(t, g, 1.3, 206, 67, .42, "charcoal", .7)
    for i in range(7):
        a = (i - 3) * .42
        t.add(tube([(2.6 * math.sin(a), 209, 51.6), (4.0 * math.sin(a), 212.6, 50), (5.4 * math.sin(a), 214.6 - abs(i - 3) * .5, 46.6)], [.6, .45, .12], "charcoal", 5, 2))
    h = Flesh()
    h.tube([(11, 108, -2), (12, 94, 4), (12.4, 80, 7), (12.2, 66, 2.6), (12, 56, -1.6), (12, 50, -2), (12, 34, .8), (12, 12, 4.6), (12, 5, 6)], [(10, 14), (8.6, 11), (6.2, 7), (4.4, 4.8), (4.4, 4.8), 4.0, 3.0, 3.2, 3.5], 3)
    h.tube([(12.2, 3.4, 4), (11.8, 3.2, 14), (11.6, 2.4, 25)], [(3.6, 3.2), (3.7, 3.0), (2.0, 1.8)], 2).tube([(14.4, 2.8, 6), (18, 2.2, 15)], [2.5, 1.5], 1.5)
    h.floor = 0
    t.add(twin(h.skin("peach", [], cell=1.35, faces=760, shade=lambda x, y, z: -.10 * np.clip((60 - y) / 40, 0, 1) + .05 * np.sin(y * 1.1) * (z > 2) * (y < 48))))
    t.add(twin(tube([(11.6, 2.4, 22), (11.6, 2.3, 27), (11.6, .6, 30.4)], [1.9, 1.6, .3], "charcoal", 6, 1)))
    return metres(t)


def springbok():
    t = cm("animal_springbok_a", 75, .4)
    f = Flesh()
    f.tube([(0, 69, -31), (0, 69, -24), (0, 64, -8), (0, 63.5, 9), (0, 67, 22), (0, 68, 28)], [(6.4, 7), (9.2, 10.2), (9.8, 11.6), (10.2, 12.6), (8.2, 11.6), (5.4, 8)], 3)
    f.tube([(0, 69, 22), (0, 80, 31), (0, 89, 36)], [(5.6, 10), (4.2, 6.4), (3.7, 4.6)], 5)
    f.tube([(0, 93, 35.6), (0, 91.8, 41), (0, 86.8, 47.5), (0, 83.8, 51.6)], [(4.2, 4.4), (4.3, 4.9), (2.9, 3.5), (2.7, 2.7)], 2.5)
    f.ball((2.8, 93, 41), (1.8, 1.3, 2.6), 1.4, both=True)
    f.ball((4.4, 65, 19), (3.9, 10, 6), 3.5, turn=-14, both=True)
    f.ball((5, 66, -23), (4.9, 11, 9.8), 3.5, both=True)
    a, b = legs(f, 5.7, 22, 52, 1.7), legs(f, 6.2, -22.6, 54, 1.75, True)
    low = lambda z: 59.5 + .0035 * z * z
    band = lambda x, y, z: np.minimum(np.minimum(low(z) + 5.2 - y, y - 50), 25 - np.abs(z + 1))
    belly = lambda x, y, z: np.minimum(np.minimum(low(z) - y, y - 50 - np.maximum(0, np.abs(z) - 14) * 1.3), 26 - np.abs(z + 1))
    rump = lambda x, y, z: np.minimum(5.6 - np.abs(x) + (y - 66) * .1, np.minimum(-26 - z, y - 54))
    throat = lambda x, y, z: np.minimum(np.minimum((z - 27) * .8 - (y - 72) * .75, y - 58.5), 3.4 - np.abs(x))
    inner = lambda x, y, z: np.minimum(5.0 - np.abs(x), 52 - y)
    face = lambda x, y, z: (z - 39.2) * .75 - (y - 92) * .45
    cheek = lambda x, y, z: np.minimum(.85 - np.abs((z - 45.4) * .62 + (y - 88.6) * .78 - .2) + np.maximum(0, 46 - z) * 0, np.minimum(np.minimum(z - 41.6, 51 - z), np.abs(x) - 1.7))
    t.add(f.skin("ochre", [("skin_deep", band), ("sign_white", belly), ("sign_white", rump), ("sign_white", throat), ("sign_white", inner), ("sign_white", face), ("skin_deep", cheek)], cell=1.1, faces=4300, shade=coat(48, 76, .10, .0, .0)))
    eyes(t, f, 4.2, 92.6, 41.6, 1.4, lid="ochre")
    t.add(m.blob((0, 85, 54), (1.5, 1.1, .8), "black", subdiv=1, smooth=True))
    seam(t, f, [(0, 82.0, 56), (1.9, 82.2, 53), (2.6, 84, 47.6)], .2, "black", both=True)
    ears(t, [(3, 94.6, 34.5), (7.0, 101, 33.4), (9.6, 109.4, 34)], 2.8, "ochre", "cream", .34)
    ring = lambda q, k: "charcoal" if q < .7 and int(q * 22) % 2 else "black"
    t.add(twin(tube([(1.9, 93.6, 37.8), (4, 103, 36), (7.4, 112, 33), (7.6, 118, 32), (5, 121.5, 33.5)], [2.0, 1.7, 1.25, .8, .2], "black", 8, 5, colour=ring)))
    hooves(t, 5.7, a, 1.95, 4.2, "black")
    hooves(t, 6.2, b, 1.95, 4.2, "black")
    t.add(tube([(0, 73, -32), (0, 70, -39), (0, 60, -41), (0, 51, -39.6)], [1.9, 1.4, 1.0, .5], "sign_white", 7, colour=lambda q, k: "black" if q > .7 else "sign_white"))
    return metres(t)


def zebra():
    t = cm("animal_zebra_a", 75, .5)
    f = Flesh()
    f.tube([(0, 104, -58), (0, 106, -45), (0, 98, -16), (0, 96.5, 10), (0, 102, 34), (0, 104, 45)], [(10, 12), (17.6, 19), (21.4, 23.4), (22, 25), (16.6, 22.4), (9.8, 15.6)], 5)
    f.tube([(0, 107, 33), (0, 122, 49), (0, 134, 61)], [(9.4, 18.4), (7.4, 13.4), (6.8, 9.8)], 9)
    f.tube([(0, 137, 60), (0, 133, 71), (0, 122, 82), (0, 114.4, 89)], [(7.2, 8.6), (7.2, 9), (5.3, 6.8), (5.2, 5.4)], 5)
    f.ball((3, 128.5, 68), (4.8, 8, 9), 4, both=True).ball((4, 137, 70), (3, 2, 4), 2, both=True).ball((0, 113, 90), (5.4, 4.8, 4.6), 3)
    f.ball((9.4, 98, 34), (7.2, 18.4, 11), 7, turn=-12, both=True)
    f.ball((9.6, 99, -43), (9.4, 19, 16.4), 7, both=True)
    la, lb = legs(f, 10.8, 36, 79, 3.6), legs(f, 11.6, -41, 82, 3.7, True)
    def stripes(x, y, z):                                     # upright on the body, slanting over the rump, rings on the legs
        lean = np.clip((-z - 14) / 26, 0, 1)
        body = np.sin((z + lean * (y - 104) * .95 * 1.0) * .60 + .5) - .05
        neck = np.sin((z * .72 + (y - 100) * .70) * .62 + 1.2) - .02
        head = np.sin(((z - 60) * .75 - (y - 137) * .66) * .95) - .05
        rings = np.sin(y * .80 + .012 * (y - 80) ** 2 * (y < 80) * 0) - .1
        w = np.clip((y + (z - 30) * .8 - 116) / 8, 0, 1)
        out = body * (1 - w) + neck * w
        v = np.clip(((z - 59) * .8 - (y - 142) * .35 - 2) / 3, 0, 1)
        out = out * (1 - v) + head * v
        q = np.clip((80 - y) / 7, 0, 1)
        return (out * (1 - q) + rings * q) * 2.2 - np.clip((78 - y) / 3, 0, 1) * np.clip((8 - np.abs(x)) / 2, 0, 1) * 6 * (np.abs(z) < 30)
    muzzle = lambda x, y, z: np.minimum((z - 81) * .72 - (y - 120) * .7, y - 100)
    t.add(f.skin("sign_white", [("black", stripes), ("black", muzzle)], cell=1.7, faces=6700))
    for i in range(13):                                       # the brush of a mane, striped like the neck
        q = i / 12
        (x, y, z), n = f.on(0, 119 + 34 * q, 24 + 32 * q)
        t.add(tube([(0, y - 1, z), (0, y + n[1] * 4.0, z + n[2] * 4.0), (0, y + n[1] * (5.6 + math.sin(math.pi * q) * 2), z + n[2] * (5.6 + math.sin(math.pi * q) * 2) + .6)], [(1.5, 2.6), (1.4, 2.5), (.5, 1.2)], "sign_white" if i % 3 == 1 else "black", 6, 1, helper=(1, 0, 0) if False else (0, 0, 1)))
    eyes(t, f, 7.4, 134.6, 71, 2.0, lid="black")
    nostrils(t, f, 3.2, 116, 95, 1.1, "charcoal")
    ears(t, [(4, 141, 61), (7.4, 150, 60), (9.0, 161, 61.4)], 4.3, "sign_white", "charcoal", .36)
    hooves(t, 10.8, la, 4.0, 7.5, "charcoal", split=False)
    hooves(t, 11.6, lb, 4.0, 7.5, "charcoal", split=False)
    t.add(tube([(0, 111, -60), (0, 109, -70), (0, 92, -73.6), (0, 72, -72), (0, 62, -71.6), (0, 42, -70)], [3.0, 2.2, 1.7, 1.5, 3.2, .5], "sign_white", 7, 4, colour=lambda q, k: "black" if q > .62 or int(q * 18) % 2 else "sign_white"))
    return metres(t)


def rhino():
    t = cm("animal_rhino_a", 75, .6)
    f = Flesh()
    f.tube([(0, 118, -104), (0, 120, -86), (0, 108, -40), (0, 105, 8), (0, 118, 48), (0, 122, 70)], [(24, 28), (38, 44), (48, 54), (48, 56), (40, 50), (30, 38)], 10)
    f.ball((0, 160, 50), (17, 16, 26), 18)                                            # the hump over the shoulders
    f.tube([(0, 126, 66), (0, 120, 92), (0, 108, 112)], [(30, 40), (25, 33), (21, 27)], 12)
    f.tube([(0, 112, 106), (0, 97, 130), (0, 79, 152), (0, 72, 162)], [(21, 24), (19, 21), (17.4, 16.4), (18, 13)], 8)
    f.ball((0, 67, 163), (19.6, 11, 9.6), 5)                                          # the wide lip of a grazer
    f.ball((15, 111, 118), (5, 4, 8), 4, both=True)
    f.ball((0, 82, 132), (13, 13, 20), 8)                                             # the jaw
    for rows, x in (([(56, 108, 17, 28), (57, 80, 16, 20), (59, 50, 13.4, 14), (58, 26, 12.2, 12.6), (59, 9, 14, 14.8)], 25),
                    ([(-78, 112, 21, 34), (-76, 84, 18, 25), (-72, 58, 14.4, 17), (-80, 38, 12.2, 13), (-80, 20, 12, 12.4), (-79, 9, 14, 14.8)], 26)):
        f.tube([(x, b, a) for a, b, _, _ in rows], [(c, d) for _, _, c, d in rows], 7, both=True)
        for q in (-50, 0, 50):
            c = math.radians(q)
            f.ball((x + 12 * math.sin(c), 5.4, rows[-1][0] + 12.4 * math.cos(c)), (6, 6.4, 5.4), 2.4, both=True)
    f.floor = 0

    def folds(x, y, z):                                       # the heavy folds behind the neck, before the hind legs and round the knees, as shadow
        line = lambda d, w: np.exp(-(d / w) ** 2)
        side = np.clip(np.abs(x) / 24, 0, 1)
        out = line(z - 36 - (y - 110) * .10, 3.4) * (y > 62) * side + line(z + 58 + (y - 100) * .16, 3.4) * (y > 66) * (y < 150) * side
        out = out + line(z - 78 - (y - 110) * .22, 3.0) * (y > 80) + .8 * line(z - 90 - (y - 110) * .22, 2.6) * (y > 80)
        return -.16 * out + .05 * np.clip((90 - y) / 50, 0, 1) * (y > 50) - .06 * np.clip((40 - y) / 40, 0, 1) - .05 * np.clip((y - 130) / 30, 0, 1) + .025 * np.sin(x * .22 + z * .17) * np.sin(y * .24 - z * .09)
    t.add(f.skin("ash", [], cell=3.7, faces=4800, shade=folds))
    t.add(tube([(0, 76, 157), (0, 100, 170), (0, 130, 173), (0, 163, 164)], [(11, 12), (8.4, 9), (5, 5.4), .8], "concrete_dark", 10, 4), tube([(0, 96, 138), (0, 115, 147), (0, 136, 145)], [(9.4, 10.6), (6.2, 7), .8], "concrete_dark", 10, 3))
    eyes(t, f, 20, 106, 126, 3.4, lid="ash")
    ears(t, [(12, 134, 96), (20, 150, 94), (22, 166, 98)], 8.4, "ash", "skin_mid", .42)
    nostrils(t, f, 11, 76, 172, 3.0, "charcoal", 1.2)
    seam(t, f, [(0, 62, 174), (13, 62, 168), (19, 64.6, 156), (20, 70, 142)], .9, "charcoal", both=True)
    for z, x in ((59, 25), (-79, 26)):
        for q in (-50, 0, 50):
            c = math.radians(q)
            (a, b, e), n = f.on(x + 20 * math.sin(c), 5, z + 20 * math.cos(c))
            t.add(twin(m.blob((a - n[0] * 1.4, 4.8, e - n[2] * 1.4), (4.6 - .6 * abs(math.sin(c)), 4.4, 3.0), "concrete_dark", subdiv=1, smooth=True)))
    t.add(tube([(0, 134, -122), (0, 124, -134), (0, 100, -138), (0, 84, -136), (0, 74, -135)], [6, 4.6, 3.2, 3.2, .8], "ash", 8, colour=lambda q, k: "charcoal" if q > .72 else "ash"))
    return metres(t)


def _net(seeds, gap):
    """A giraffe's coat: every patch ends where it comes near the next one."""
    pts = np.array(seeds, float)
    def g(x, y, z):
        p = np.stack([x, y, z], 1)
        d = np.sqrt(((p[:, None, :] - pts[None]) ** 2).sum(2))
        d.sort(axis=1)
        return d[:, 1] - d[:, 0] - gap
    return g


def giraffe():
    t = cm("animal_giraffe_a", 75, .8)
    f = Flesh()
    f.tube([(0, 254, -66), (0, 258, -52), (0, 262, -18), (0, 272, 22), (0, 287, 48), (0, 292, 58)], [(20, 22), (31, 35), (36, 42), (37, 47), (27, 40), (18, 28)], 9)
    f.tube([(0, 284, 40), (0, 324, 62), (0, 372, 81), (0, 420, 96), (0, 455, 104)], [(19, 38), (14.6, 26), (12.2, 18), (10.6, 13.4), (9.6, 11.4)], 14)
    f.tube([(0, 468, 101), (0, 466, 113), (0, 453, 130), (0, 443, 143)], [(10.4, 11.4), (11.2, 12.6), (8, 9.4), (7.4, 7.2)], 6)
    f.ball((18, 262, 40), (13, 34, 18), 10, turn=-10, both=True)
    f.tube([(17.5, 236, 44), (18, 200, 46), (18, 156, 47), (18, 142, 47), (18, 96, 45), (18, 30, 45), (18, 20, 45), (18, 10, 47)], [(12, 15), 9.6, 8.4, 8.8, 5.8, 5.4, 6.6, 6.8], 9, both=True)
    f.ball((18, 252, -50), (15, 32, 24), 10, both=True)
    f.tube([(19, 226, -52), (20, 188, -46), (20, 156, -54), (20, 138, -62), (20, 118, -63), (20, 30, -60), (20, 20, -59.6), (20, 10, -58)], [(14, 19), (10.4, 13), 8.4, 7.8, 6.2, 5.4, 6.6, 6.8], 9, both=True)
    seeds = []
    for i in range(9):                                        # seeds in rings round the body and the neck
        z, y = -76 + 17 * i, 262 + max(0, i - 3) * 3
        for k in range(10):
            a = math.tau * (k + .5 * (i % 2)) / 10
            seeds.append((40 * math.sin(a), y + 44 * math.cos(a), z + 4 * math.sin(3 * a + i)))
    for i in range(11):
        q = i / 10
        y, z, r = 312 + 146 * q, 58 + 48 * q, 22 - 10 * q
        for k in range(6):
            a = math.tau * (k + .5 * (i % 2)) / 6
            seeds.append((r * .8 * math.sin(a), y - r * .5 * math.cos(a), z + r * math.cos(a)))
    for z0 in (45, -52):
        for i in range(4):
            for k in range(4):
                a = math.tau * (k + .5 * (i % 2)) / 4
                for s in (1, -1):
                    seeds.append((s * (18.5 + 13 * math.sin(a)), 226 - 21 * i, z0 + 14 * math.cos(a)))
    net = _net(seeds, 3.4)
    coat = lambda x, y, z: np.minimum(net(x, y, z), np.minimum((y - 158) * .3, (466 - y) * .4 - np.maximum(0, z - 106)))
    lips = lambda x, y, z: np.minimum((z - 136) * .8 - (y - 448) * .6, y - 430)
    t.add(f.skin("cream", [("brick", coat), ("sand", lips)], cell=4.1, faces=5200))
    t.add(tube([(0, 316, 38), (0, 350, 53), (0, 400, 74), (0, 452, 91), (0, 470, 96)], [(1.7, 4), (2.3, 7), (2.3, 7), (2.2, 5.4), (1.0, 1.6)], "brick_dark", 7))
    eyes(t, f, 11.4, 467, 116, 2.9)
    ears(t, [(8, 473, 99), (21, 480, 96), (33, 478, 94)], 5.6, "sand", "peach")
    t.add(twin(tube([(4.8, 475, 106), (6.4, 487, 104), (7, 498, 104)], [2.8, 2.4, 3.2], "sand", 8, colour=lambda q, k: "charcoal" if q > .66 else "sand")))
    t.add(twin(m.blob((3.4, 446.5, 150), (1.2, 1.5, 1.0), "charcoal", subdiv=1, smooth=True)))
    hooves(t, 18, 47.5, 7.2, 13)
    hooves(t, 20, -57.5, 7.2, 13)
    t.add(tube([(0, 268, -84), (0, 238, -96), (0, 180, -92), (0, 160, -92), (0, 128, -91)], [4.2, 3, 2, 5.4, .8], "cream", 8, colour=lambda q, k: "black" if q > .55 else "cream"))
    return metres(t)


def cat_head(f, y, z, k):
    """The head of a big cat, melted into f: skull, brow, cheekbones, a broad bridge, the two lips and a chin. y, z: the middle of the skull."""
    f.ball((0, y, z), (7.2 * k, 6.8 * k, 7.6 * k), 3 * k)
    f.tube([(0, y + 2.6 * k, z + 3 * k), (0, y - .2 * k, z + 11.4 * k)], [(3.9 * k, 3.0 * k), (3.2 * k, 2.4 * k)], 2.4 * k)
    f.ball((4.6 * k, y - 1.6 * k, z + 3.6 * k), (2.6 * k, 3.2 * k, 3.6 * k), 2 * k, both=True)
    f.ball((3.0 * k, y + 3.4 * k, z + 5.4 * k), (2.0 * k, 1.1 * k, 2.0 * k), 1.4 * k, both=True)
    f.ball((1.9 * k, y - 3.4 * k, z + 10.6 * k), (2.6 * k, 2.3 * k, 3.2 * k), 1.0 * k, both=True)
    f.ball((0, y - 6.0 * k, z + 8.6 * k), (2.5 * k, 1.9 * k, 3.2 * k), 1.2 * k)


def cat_face(t, f, y, z, k, fur, eye, nose, tears=None):
    """Eyes with a dark rim, nose, mouth and whiskers on that head."""
    rim = f.on(3.6 * k, y + 1.5 * k, z + 8 * k)
    a, n = rim
    t.add(twin(m.blob(tuple(p - q * .75 * k for p, q in zip(a, n)), (1.75 * k, 1.35 * k, 1.35 * k), "black", subdiv=1, smooth=True)))
    eyes(t, f, 3.6 * k, y + 1.5 * k, z + 8 * k, 1.12 * k, eye, False, .22)
    b = tuple(p + q * .55 * k for p, q in zip(a, n))
    t.add(twin(m.blob(b, (.52 * k, .62 * k, .52 * k), "black", subdiv=1, smooth=True) + m.blob((b[0], b[1] + .34 * k, b[2] + .42 * k), (.24 * k,) * 3, "sign_white", subdiv=0)))
    t.add(m.blob((0, y - 1.2 * k, z + 13.0 * k), (1.75 * k, 1.05 * k, 1.1 * k), nose, subdiv=1, smooth=True))
    seam(t, f, [(0, y - 2.0 * k, z + 14 * k), (0, y - 4.4 * k, z + 13.4 * k)], .26 * k, "black")
    seam(t, f, [(0, y - 4.6 * k, z + 13.2 * k), (2.2 * k, y - 5.5 * k, z + 12.6 * k), (3.8 * k, y - 4.7 * k, z + 9.4 * k)], .28 * k, "black", both=True)


def paw(f, x, z, r, long):
    """A cat's or dog's foot in the skin: a pad and four toes."""
    f.tube([(x, r * .95, z), (x, r * .85, z + long * .6)], [(r, r * .95), (r * 1.06, r * .8)], r * .6, both=True)
    for i in range(4):
        q = (i - 1.5) * .52
        f.ball((x + r * q, r * .58, z + long * (.98 - .16 * abs(i - 1.5))), (r * .36, r * .56, r * .62), r * .22, both=True)


def lion():
    t = cm("animal_lion_a", 75, .5)
    f = Flesh()
    f.tube([(0, 84, -64), (0, 85, -50), (0, 82, -20), (0, 81, 8), (0, 86, 32), (0, 90, 46)], [(9, 11), (15.6, 18), (16, 18.6), (18.4, 23), (17, 23), (12.5, 18)], 6)
    f.tube([(0, 92, 40), (0, 101, 54), (0, 107, 62)], [(12, 16), (11, 13.6), (11.6, 12)], 8)
    cat_head(f, 110, 66, 1.62)
    f.ball((10, 82, 34), (7.6, 19, 13), 7, turn=-12, both=True)
    f.tube([(10.8, 70, 36), (11.6, 55, 35), (11.8, 43, 37), (11.8, 36, 38), (11.8, 18, 36), (11.8, 9, 36)], [(8.4, 10), (7, 8), (6, 6.4), (5.8, 6), (5, 5.2), (5.4, 5.6)], 5, both=True)
    paw(f, 11.8, 37, 6.4, 11)
    f.ball((9.4, 83, -46), (8.6, 18, 17), 7, both=True)
    f.tube([(11, 71, -44), (12.4, 56, -36), (12.6, 44, -42), (12.6, 33, -53), (12.6, 20, -52), (12.6, 9, -50)], [(9, 13), (7.6, 10), (5.4, 6.2), (4.4, 5.2), 4.5, 5.0], 5, both=True)
    paw(f, 12.6, -50, 6.0, 10)
    under = lambda x, y, z: np.minimum(np.minimum(65 + (z / 30) ** 2 * 2 - y, y - 50), 26 - np.abs(z)) - np.maximum(0, np.abs(x) - 10)
    lips = near([(2.6, 104, 83.6, 5.0, 1), (0, 100, 80, 5.4)])
    t.add(f.skin("sand", [("cream", under), ("cream", lips)], cell=1.75, faces=2940, shade=coat(60, 108, .10, .06, .10)))
    g = Flesh()                                               # the mane: long locks that lie back from the face and down over the chest
    g.tube([(0, 83, 43), (0, 92, 41), (0, 108, 45), (0, 120, 52)], [(14, 13), (20, 17), (19, 15), (12, 10)], 6)
    rnd = np.random.default_rng(4)
    for n, r0, z0, r1, z1, thick, drop in ((13, 13.0, 63, 21, 54, 4.4, 4), (15, 17, 55, 27, 43, 5.4, 8), (15, 19, 44, 29, 26, 6.0, 12)):
        for i in range(n):
            a = math.tau * (i + .5) / n
            s, c = math.sin(a), math.cos(a)
            w = rnd.uniform(.88, 1.12)
            low = 1.25 if c < 0 else 1.0
            p0 = (r0 * s, 106 + r0 * c * low, z0)
            p1 = ((r0 + r1) / 2 * 1.06 * s, 106 + (r0 + r1) / 2 * 1.08 * c * low - drop * .2, (z0 + z1) / 2 + 2)
            p2 = (r1 * w * s, 106 + r1 * w * c * low - drop * (.5 + abs(s) * .8), z1 - 3 * (w - 1) * 10)
            g.tube([p0, p1, p2], [thick, thick * .95, thick * .28], 1.5, both=False)
    for x, z in ((0, 52), (6.5, 49), (-6.5, 49), (11, 43), (-11, 43)):
        g.tube([(x, 84, z), (x * 1.1, 72, z + 3), (x * .9, 60 + abs(x) * .7, z - 1)], [5.4, 5.0, 1.2], 1.6)
    t.add(g.skin("skin_dark", [("skin_mid", lambda x, y, z: z - 54 + 1.6 * np.sin(np.arctan2(x, y - 106) * 13))], cell=1.75, faces=2940,
                 shade=lambda x, y, z: .10 * np.sin(np.arctan2(x, y - 104) * 22) * np.clip(np.hypot(x, y - 104) / 20, 0, 1) - .10 * np.clip((46 - z) / 24, 0, 1)))
    cat_face(t, f, 110, 66, 1.62, "sand", "lamp_amber", "skin_deep")
    ears(t, [(10.6, 118, 63), (14.0, 123.5, 62), (15.4, 128, 62)], 5.0, "sand", "peach", .36)
    t.add(tube([(0, 90, -63), (0, 90, -74), (0, 77, -86), (0, 50, -92), (0, 38, -99), (0, 40, -110)], [4.4, 3.8, 2.8, 2.3, 2.2, 2], "sand", 8, 4), tube([(0, 39.4, -108), (0, 41, -114), (0, 43, -124)], [2.2, 4.6, .5], "skin_dark", 8))
    return metres(t)


def penguin():
    t = cm("animal_penguin_a", 75, .35)
    f = Flesh()
    f.tube([(0, 6, -2), (0, 14, 0), (0, 26, 1), (0, 36, .4), (0, 43, -.2), (0, 47, .4)], [(6.6, 7), (10, 10), (10.2, 10.4), (7.8, 8), (5.2, 5.4), (4.7, 5)], 3, helper=(0, 0, -1))
    f.ball((0, 50.6, 1.2), (5.0, 4.9, 5.4), 2)
    f.tube([(0, 5.4, -8), (0, 3.4, -11.6), (0, 2.4, -14)], [(4.4, 2.2), (3.2, 1.3), (1.6, .8)], 2)
    front = lambda x, y, z: np.minimum(np.minimum(z + 1.4 - np.maximum(0, y - 35) * .32 - .04 * np.maximum(0, np.abs(x) - 5) ** 2, 41.5 - y), y - 2.2)
    def band(x, y, z):                                        # the black horseshoe of the African penguin
        w = np.sqrt((x / 1.0) ** 2 + (np.minimum(y - 27, 0) * .2) ** 2)
        top = np.abs(np.sqrt(x ** 2 + np.maximum(y - 27.5, 0) ** 2) - 7.4)
        return np.minimum(1.05 - top, np.minimum(z - .6, y - 8))
    cheek = lambda x, y, z: np.where((y > 44) & (np.abs(x) > 1.6), np.minimum(1.85 - np.abs(np.sqrt((y - 50.4) ** 2 + (z - 3.0) ** 2) - 3.25), 5.8 - z), -1.0)
    t.add(f.skin("black", [("sign_white", front), ("black", band), ("sign_white", cheek)], cell=.78, faces=2900, shade=lambda x, y, z: .06 * np.sin(z * 1.1 + x * .7) * np.sin(y * 1.2) * (z < 0)))
    for s in (1,):
        wing = Flesh()
        wing.tube([(7.2, 38, 0), (10.6, 31, -.6), (13, 22, -1.2), (14.4, 14, -2)], [(1.5, 3), (1.4, 3.8), (1.1, 3), (.6, 1.4)], 1, helper=(0, 0, 1))
        t.add(twin(wing.skin("black", [], cell=.7, faces=260)))
    foot = Flesh()
    foot.tube([(4.4, 2, 1), (4.7, 1.4, 6)], [(2.2, 1.8), (2.6, 1.2)], 1)
    for a in (-22, 0, 22):
        q = math.radians(a)
        foot.tube([(4.7, 1.3, 5), (4.7 + 7 * math.sin(q), .95, 5 + 7 * math.cos(q))], [1.2, .85], 1)
    t.add(twin(foot.skin("charcoal", [], cell=.5, faces=340)))
    t.add(tube([(0, 50.6, 5.4), (0, 50.2, 9.4), (0, 48.6, 13)], [(1.6, 2.1), (1.2, 1.7), .4], "charcoal", 8, 4, colour=lambda q, k: "ash" if .55 < q < .72 else "charcoal"))
    seam(t, f, [(4.0, 53.0, 2.6), (3.5, 53.2, 4.4), (2.3, 52.6, 5.8), (1.9, 51.4, 6.6)], .42, "pink", both=True)
    eyes(t, f, 4.1, 51.4, 4.4, .62)
    return metres(t)


THINGS = {
    "animal_cow_nguni_a": cow, "animal_goat_a": goat, "animal_sheep_a": sheep, "animal_donkey_a": donkey, "animal_dog_a": dog, "animal_cat_a": cat,
    "animal_chicken_a": chicken, "animal_guineafowl_a": guineafowl, "animal_hadeda_a": hadeda, "animal_ostrich_a": ostrich,
    "animal_springbok_a": springbok, "animal_elephant_a": elephant, "animal_rhino_a": rhino, "animal_giraffe_a": giraffe,
    "animal_zebra_a": zebra, "animal_lion_a": lion, "animal_penguin_a": penguin,
}
