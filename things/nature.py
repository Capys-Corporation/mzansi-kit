"""Plants. The jacaranda in October: an airy purple crown, a purple carpet."""
import math
import random

from kit import mesh as m
from things.plants import foliage, grown


def _scrap(points, sw, part, smooth=False):
    """Four corners, four faces."""
    a, b, c, d = points
    faces = [m.Face(list(f), sw, 0.0, "main", smooth, part) for f in ((a, b, c), (a, d, b), (b, d, c), (c, d, a))]
    return m.outward(faces)


# clump centre and radius, then which of the three great limbs carries it
CLUMPS = (((-2.75, 4.85, 0.30, 1.30), 0), ((-1.45, 6.15, 0.55, 1.32), 0), ((-0.70, 5.05, -1.55, 1.18), 0),
          ((2.80, 5.05, -0.15, 1.28), 1), ((1.50, 6.35, 0.20, 1.32), 1), ((1.50, 4.90, -1.40, 1.02), 1),
          ((0.00, 7.10, -0.15, 1.20), 2), ((0.45, 5.00, 1.55, 1.25), 2))
SCRAPS = 26
LIMBS = ((-0.85, 3.75, 0.05), (1.05, 3.80, -0.20), (0.20, 4.05, 0.55))


def _clump(centre, r, seed):
    """Where the blossom of one clump sits: a heap of five soft balls."""
    rnd = random.Random(seed)
    cx, cy, cz = centre
    spots = [((cx, cy + 0.20 * r, cz), (0.62 * r, 0.52 * r, 0.62 * r))]
    for k in range(4):
        turn = seed * 1.7 + k * math.tau / 4
        out, size = rnd.uniform(0.52, 0.68) * r, rnd.uniform(0.44, 0.54) * r
        spots.append(((cx + out * math.cos(turn), cy + rnd.uniform(-0.18, 0.10) * r, cz + out * math.sin(turn)), (size, 0.80 * size, size)))
    return spots


def jacaranda():
    t = m.Thing("nature_jacaranda_a", smooth_angle=75, ao_reach=1.2, ao_strength=0.30)
    t.add(m.tube((0.04, 0.0, 0.05), (0.04, 1.35, 0.05), 0.30, "bark", segments=7, r1=0.21, smooth=False))
    t.add(m.tube((0.04, 1.30, 0.05), (0.14, 2.35, 0.11), 0.21, "bark", segments=7, r1=0.18, smooth=False))
    for bend in LIMBS:
        t.add(m.tube((0.12, 2.15, 0.10), bend, 0.155, "bark", segments=5, r1=0.105, smooth=False))
    balls = []
    for i, ((x, y, z, r), limb) in enumerate(CLUMPS):
        t.add(m.tube(LIMBS[limb], (x, y - 0.1, z), 0.095, "bark", segments=4, r1=0.035, smooth=False))
        balls += _clump((x, y, z), r, 70 + i)
    t.add(foliage(balls, ("jac_light", ("jac", .06), "jac", "jac_deep"), 900, .34, .13, (.8, .35, .05), .5, 7, core=("jac", -.06), deep=.84))

    # the purple carpet: a thin ragged patch under the crown with loose blossom on and around it
    rnd = random.Random(47)
    part, ring, spokes = m.new_part(), [], 18
    for k in range(spokes):
        reach = rnd.uniform(0.66, 1.08)
        ring.append((2.1 * reach * math.cos(k * math.tau / spokes), 0.0,
                     0.35 + 1.5 * reach * math.sin(k * math.tau / spokes)))
    top = (0.0, 0.06, 0.35)
    faces = [m.Face([ring[k], top, ring[(k + 1) % spokes]], "petal", 0.0, "main", False, part) for k in range(spokes)]
    faces.append(m.Face(ring, "petal", 0.0, "main", False, part))
    t.add(m.outward(faces))
    for i in range(SCRAPS):
        a, d = i * 2.399, 0.52 + 0.48 * (i + 0.5) / SCRAPS
        x, z = 2.9 * d * math.cos(a), 0.35 + 2.2 * d * math.sin(a)
        size, turn = rnd.uniform(0.11, 0.24), rnd.uniform(0, math.tau)
        base = [(x + size * math.cos(turn + k * math.tau / 3), 0.0, z + size * math.sin(turn + k * math.tau / 3))
                for k in range(3)]
        t.add(_scrap((base[0], base[1], base[2], (x, 0.05, z)), "petal", m.new_part()))
    return grown(t)


THINGS = {"nature_jacaranda_a": jacaranda}
