"""Household things: bathroom, bedroom, washing, warmth and power for when the lights are off. In centimetres."""
import math
import random

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh
from things.animals import tube
from things.common import cm, metres


def _holed(outer, inner, y0, y1, sw, axis="y"):
    """A flat plate with a hole right through it; both outlines have the same number of corners, as (x, z) - or (x, y) for axis z."""
    at = (lambda p, h: (p[0], h, p[1])) if axis == "y" else (lambda p, h: (p[0], p[1], h))
    n, part = len(outer), m.new_part()
    rows = [[at(p, h) for p in line] for line, h in ((outer, y0), (outer, y1), (inner, y1), (inner, y0))]
    return m.outward([m.Face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], sw, 0.0, "main", False, part) for a, b in zip(rows, rows[1:] + rows[:1]) for k in range(n)])


def _around(points, x, z, r, turn=0.0):
    """A hole: as many corners on a circle as the outline has, each on the side of its own corner."""
    n = len(points)
    a0 = math.atan2(points[0][1] - z, points[0][0] - x) + turn
    way = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) > 0 else -1
    return [(x + r * math.cos(a0 + way * math.tau * i / n), z + r * math.sin(a0 + way * math.tau * i / n)) for i in range(n)]


def ribbon(line, thick, lo, hi, sw, at, smooth=False):
    """A band of even thickness along a bent line of (s, h): cloth, a strap, a flat bar. at(s, h, t) places it."""
    side = []
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1])
        side.append(((b[1] - a[1]) / q * thick / 2, -(b[0] - a[0]) / q * thick / 2))
    ring = [(p[0] + d[0], p[1] + d[1]) for p, d in zip(line, side)] + [(p[0] - d[0], p[1] - d[1]) for p, d in zip(line[::-1], side[::-1])]
    n, k, part = len(ring), len(line), m.new_part()
    lo, hi = [at(*p, lo) for p in ring], [at(*p, hi) for p in ring]
    faces = [m.Face([lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]], sw, 0.0, "main", smooth and i not in (k - 1, n - 1), part) for i in range(n)]
    for i in range(k - 1):
        for e in (lo, hi):
            q = [e[i], e[i + 1], e[n - 2 - i], e[n - 1 - i]]
            faces.append(m.Face(q if e is hi else q[::-1], sw, 0.0, "main", False, part))
    return m.outward(faces)


def _hammer():
    """Lying on the ground, the head at 0 and the handle along x."""
    head = [(-1.8, -5.8), (1.8, -5.8), (1.8, -3.6), (1.1, -3), (1.1, -1.7), (1.7, -1.3), (1.7, 1.4), (1.9, 3.4), (3.0, 5.4), (4.8, 6.8), (4.4, 7.4), (1.8, 6.6), (-.4, 4.6), (-1.4, 2.4), (-1.7, 1.2), (-1.7, -1.3), (-1.1, -1.7), (-1.1, -3), (-1.8, -3.6)]
    return m.prism(head, 0, 3.2, "steel", axis="y", bevel=.35) + tube([(-1.9, 1.6, 0), (4, 1.6, 0), (10, 1.5, 0), (17, 1.6, 0), (24, 1.6, 0)], [(1.2, .8), (1.3, .9), (1.2, .9), (1.6, 1.2), (1.5, 1.2)], "wood", 10, 2)


def _driver(sw):
    return m.lathe([(0, 0), (1.3, .3), (1.7, 1.4), (1.7, 6.6), (1.1, 8.0), (1.4, 9.6), (0, 9.6)], 12, sw, at=(0, 1.65, 0), axis="x") + m.tube((9, 1.65, 0), (19, 1.5, 0), .5, "steel", segments=8) + m.box(18.6, 21, 1.2, 1.8, -.8, .8, "steel")


def _spanner():
    out = [(2.6 * math.cos(math.tau * i / 14), 2.6 * math.sin(math.tau * i / 14)) for i in range(14)]
    jaw = [(17, -1), (18.4, -2.7), (21, -3), (22.6, -1.7), (20, -1.4), (19.6, 0), (20.4, 1.2), (23, .6), (22.4, 2.4), (20, 3.2), (17.8, 2.4), (17, 1)]
    return _holed(out, [(x * .56, z * .56) for x, z in out], 0, 1.4, "steel") + m.prism([(2.2, -1.1), (17.4, -.9), (17.4, .9), (2.2, 1.1)], .2, 1.2, "steel", axis="y") + m.prism(jaw, 0, 1.4, "steel", axis="y")


def _pliers():
    jaws = m.prism([(-.4, 1.3), (-2.4, 1.2), (-6, .6), (-6, .06), (-3, .06), (-.4, .06)], 0, 1.4, "steel", axis="y")
    out = jaws + m.prism([(-.4, -.06), (-3, -.06), (-6, -.06), (-6, -.6), (-2.4, -1.2), (-.4, -1.3)], 0, 1.4, "steel", axis="y") + m.lathe([(0, 0), (1.7, 0), (1.7, 1.7), (0, 1.7)], 10, "steel")
    for s in (1, -1):
        out += m.path_tube([(.6, .8, s * .8), (3, .8, s * 1.9), (7, .8, s * 2.6), (12, .8, s * 2.0)], .78, "red", sides=7)
    return out


def _lay(faces, x, y, z, turn=0.0):
    return m.move(m.rotate(faces, "y", turn), x, y, z)


def _tile(a, b, y0, y1, lo, hi, sw, axis):
    """One wall tile: a low lid with slanting edges."""
    k = .5
    if axis == "z":
        lid = [(a, y0, lo), (b, y0, lo), (b, y1, lo), (a, y1, lo)], [(a + k, y0 + k, hi), (b - k, y0 + k, hi), (b - k, y1 - k, hi), (a + k, y1 - k, hi)]
    else:
        lid = [(lo, y0, -a), (lo, y0, -b), (lo, y1, -b), (lo, y1, -a)], [(hi, y0 + k, -a - k), (hi, y0 + k, -b + k), (hi, y1 - k, -b + k), (hi, y1 - k, -a - k)]
    part, (p, q) = m.new_part(), lid
    return m.outward([m.Face(f, sw, 0.0, "main", False, part) for f in [p[::-1], q] + [[p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]] for i in range(4)]])


def loft(rows, sw, colour=None, low=None, high=None, smooth=True, tone=0.0):
    """A closed skin over rings of corners, all with the same number of them, from the first ring to the last.
    colour(i, k, half) names the paint of one half of the panel after ring i and corner k; low and high paint the ends."""
    part, n, faces = m.new_part(), len(rows[0]), []
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            j = (k + 1) % n
            one, two = (colour(i, k, 0) or sw, colour(i, k, 1) or sw) if colour else (sw, sw)
            if one == two:
                faces.append(m.Face([a[k], a[j], b[j], b[k]], one, tone, "main", smooth, part))
            else:
                faces += [m.Face([a[k], a[j], b[j]], one, tone, "main", smooth, part), m.Face([a[k], b[j], b[k]], two, tone, "main", smooth, part)]
    for ring, name, turn in ((rows[0], low or sw, True), (rows[-1], high or sw, False)):
        mid = m.centroid(ring)
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            faces.append(m.Face([mid, b, a] if turn else [mid, a, b], name, tone, "main", smooth, part))
    return m.outward(faces)


def egg(w, l, y, z=0.0, p=2.0, n=24, x=0.0):
    """A level ring, w and l its half width and half length; p = 2 is an oval, more is squarer."""
    f = lambda c: math.copysign(abs(c) ** (2 / p), c)
    return [(x + w * f(math.sin(math.tau * i / n)), y, z + l * f(math.cos(math.tau * i / n))) for i in range(n)]


def foot(w, front, back, y, n=28, heel=.76):
    """A ring in the shape of a foot. y: one height, or (toe, side, heel)."""
    a, b, c = y if isinstance(y, tuple) else (y, y, y)
    out = []
    for i in range(n):
        s, q = math.sin(math.tau * i / n), math.cos(math.tau * i / n)
        t = min(1.0, max(0.0, (q + .7) / 1.3))
        wide = heel + (1 - heel) * t * t * (3 - 2 * t)
        high = b + (a - b) * q * q if q > 0 else b + (c - b) * q * q
        out.append((w * wide * math.copysign(abs(s) ** .82, s) + .5 * max(0.0, q) ** 2, high, (front + back) / 2 + (front - back) / 2 * q))
    return out


def _link(x, y, z, turn, tilt, long=1.45, r=1.3, w=.5):
    """One oval link of a chain, `long` its half straight side, lying along `turn` and rolled over by `tilt`."""
    path = []
    for i in range(12):
        a = math.tau * (i + .5) / 12
        path.append((math.copysign(long, math.sin(a)) + r * math.sin(a), r * math.cos(a)))
    part, rows = m.new_part(), []
    for i, (u, v) in enumerate(path):
        (a, b), (c, d) = path[i - 1], path[(i + 1) % 12]
        n = m.norm((b - d, 0, c - a))
        rows.append([(u + n[0] * w * math.cos(q), w * math.sin(q), v + n[2] * w * math.cos(q)) for q in (math.tau * k / 6 for k in range(6))])
    out = [m.Face([a[k], b[k], b[(k + 1) % 6], a[(k + 1) % 6]], "galv", 0.0, "main", True, part) for a, b in zip(rows, rows[1:] + rows[:1]) for k in range(6)]
    m.rotate(m.outward(out), "x", tilt)
    return m.move(m.rotate(out, "y", turn), x, y, z)


def block(x, y, z, w, h, d, sw, bevel=0.0):
    """A box standing on y, centred on x and z."""
    return m.box(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, sw, bevel=bevel)


def disc(x, y, z, r, h, sw, axis="y", n=14):
    """A round slice that starts at y (or z, or x) and is h thick."""
    return m.lathe([(0, 0), (r, 0), (r, h), (0, h)], n, sw, at=(x, y, z), axis=axis)


def iron():
    t = cm("gear_iron_a", 50)
    def plan(k, y, cut=0.0):                                  # the outline of an iron: a point in front, square behind
        half = [(0, 13), (1.6, 11.4), (3.3, 8.6), (4.7, 5), (5.5, 1), (5.8, -4), (5.7, -8), (4.8, -9.6), (2.4, -10)]
        both = half + [(-x, z) for x, z in half[:0:-1]]
        return [(x * k, y, (z + 1) * (1 - (1 - k) * .75) - 1 - cut * (z > 0) * z / 13) for x, z in both]
    t.add(loft([plan(.96, 0), plan(1, .35), plan(1, 1.2), plan(.96, 1.5)], "galv"), loft([plan(.92, 1.3), plan(.95, 1.8), plan(.94, 3.6), plan(.86, 5.2, .8), plan(.66, 6.3, 2.2), plan(.4, 6.7, 3)], "teal"))
    t.add(tube([(0, 5.2, 6.6), (0, 8.4, 6.2), (0, 11.0, 4.0), (0, 11.5, -1), (0, 10.8, -5.6), (0, 8, -7.4), (0, 5, -7)], [(1.5, 1.6), (1.4, 1.3), (1.5, 1.25), (1.6, 1.25), (1.6, 1.3), (1.7, 1.4), (1.9, 1.7)], "sign_white", 12, 3))
    t.add(m.lathe([(0, 6), (2.3, 6), (2.3, 7.3), (1.9, 7.8), (0, 7.8)], 12, "charcoal", at=(0, 0, 1.6)), m.box(-.25, .25, 7.6, 8.1, 1.6, 3.4, "sign_white"), m.lathe([(0, 0), (.55, 0), (.55, .5), (0, .5)], 8, "lamp_red", at=(0, 6.5, -3.2)))
    # the cord leaves the back of the handle and ends in a plug with three round pins
    t.add(m.tube((0, 9.6, -6.6), (0, 10.2, -9.6), .85, "charcoal", segments=8, r1=.6))
    t.add(m.path_tube([(0, 10.1, -9.2), (.4, 9.6, -12), (2, 6.2, -14.8), (5, 2, -16.6), (9, .55, -17.2), (14, .55, -15.4), (16.8, .55, -11), (16.6, .9, -6), (16.4, 1.6, -3.4)], .5, "charcoal", sides=7))
    t.add(m.box(13.6, 19.2, 0, 3.2, -4, .4, "sign_white", bevel=.8), *[m.tube((16.4 + a, 1.6 + b, 0), (16.4 + a, 1.6 + b, 2.6), .42, "galv", segments=6) for a, b in ((0, .8), (-1.5, -.5), (1.5, -.5))])
    return metres(t)


def kettle():
    t = cm("gear_kettle_a", 60)
    t.add(m.lathe([(0, 0), (8.2, 0), (8.2, 1.4), (7.4, 2.2), (0, 2.2)], 14, "charcoal"), m.lathe([(0, 2), (7.5, 2), (7.7, 3.2), (7.4, 7), (6.6, 13), (5.9, 18), (5.6, 19), (0, 19)], 14, "galv"))
    t.add(m.lathe([(0, 18.8), (5.4, 18.8), (5.3, 19.8), (3.6, 20.9), (0, 21.3)], 14, "charcoal"), m.lathe([(0, 21), (1.1, 21), (1.6, 22), (1.2, 22.7), (0, 22.8)], 10, "charcoal"))
    # Tapered open channel. The dark inside follows the fold of the steel.
    channel = m.strip([(-1, 1), (-.86, 0), (-.5, -.7), (0, -1), (.5, -.7), (.86, 0), (1, 1)],
                      .25, 0, 1, "galv",
                      lambda u, v, k: (-4.7-5.3*k, 16+2.3*k+v*(2.6-1.75*k), u*(3.3-2*k)))
    t.add(m.recolour(channel, "charcoal", lambda f, n, p: n[1] > .1))
    t.add(tube([(4.6, 17.6, 0), (8.6, 18.4, 0), (11.6, 17.0, 0), (12.6, 12.6, 0), (11.6, 8, 0), (9, 5.6, 0), (6, 5.2, 0)], [(1.3, 1.2), (1.4, 1.0), (1.5, 1.0), (1.5, 1.0), (1.5, 1.0), (1.4, 1.0), (1.3, 1.1)], "charcoal", 12, 3))
    t.add(m.box(8.9, 10.6, 18.2, 19.8, -.8, .8, "lamp_red", bevel=.4))
    scale = [("sky", [m.rect(-.92, -4.1, .92, 4.1)])]
    for i in range(5):
        y = -3.4 + i*1.65
        scale.append(("navy", [m.rect(-.9, y, .24 if i%2 == 0 else -.22, y+.24)]))
    gauge = m.prism(m.rect(-1.23, -4.55, 1.23, 4.55), -.86, .35, "charcoal",
                    bevel=.16, paint_hi=dict(regions=scale))
    t.add(m.move(m.rotate(gauge, "x", -7.8), 0, 10, 7.06))
    t.add(m.lathe([(7.1, 2.5), (7.86, 2.5), (7.86, 3.55), (7.1, 3.55)], 24, "teal"),
          m.lathe([(5, 18.75), (5.85, 18.75), (5.85, 19.4), (5, 19.4)], 24, "teal"))
    # the cord from the stand
    t.add(m.path_tube([(-3, .7, -6.6), (-1.6, .5, -8.4), (2, .5, -8.9), (6.4, .5, -8.2)], .45, "charcoal", sides=6))
    return metres(t)


def microwave():
    t = cm("gear_microwave_a", 40)
    t.add(m.box(-24, 24, 1.4, 28, -17, 17, "sign_white", bevel=1),
          m.box(-22.6, 11, 3.4, 26, 16.4, 18.4, "black", bevel=.5))
    glints = [[(x, 7), (x+w, 7), (x+w+9, 22), (x+9, 22)] for x, w in ((-17, 3), (-12, 1))]
    t.add(m.prism(m.rect(-20, 6, 6, 23), 18, 19.1, "interior", bevel=.44,
                  paint_hi=dict(regions=[("ash", [g]) for g in glints])),
          m.path_tube([(8.6, 6, 18), (8.6, 6.6, 20.2), (8.6, 22, 20.2),
                       (8.6, 22.6, 18)], .76, "steel", 8))
    # Seven-segment timer showing half a minute.
    marks = [m.rect(16.4, y, 16.75, y+.34) for y in (22.4, 23.6)]
    for x, digit in ((14, 0), (17.3, 3), (19.7, 0)):
        for y in ([21.55, 22.9, 24.25] if digit else [21.55, 24.25]):
            marks.append(m.rect(x+.28, y, x+1.52, y+.22))
        for dx in ([1.56] if digit else [0, 1.56]):
            for y in (21.83, 23.17):
                marks.append(m.rect(x+dx, y, x+dx+.23, y+1))
    t.add(m.prism(m.rect(13, 20.6, 22.4, 25.4), 16.4, 18, "black",
                  paint_hi=dict(regions=[("lamp_green", [q]) for q in marks])))
    for i in range(3):
        for k in range(3):
            sw = ("red", "ash", "teal")[i] if k == 0 else "galv_dark"
            t.add(block(14.9 + 2.8*i, 9.6 + 3*k, 17, 2.1, 1.9, 1.6, sw, .3))
    t.add(disc(17.7, 6, 16.6, 2.2, 2.4, "charcoal", "z"),
          disc(17.7, 6, 18.5, 1.7, 1.1, "steel", "z"))
    for x in (-19, 19):
        for z in (-12, 12):
            t.add(disc(x, 0, z, 1.4, 1.8, "charcoal", n=8))
    for s in (1, -1):                                         # air slots in both sides
        for i in range(6):
            z = -13 + 3 * i
            t.add(m.box(*sorted((s * 23.4, s * 24.5)), 17, 24, z, z + 1.3, "charcoal"))
    # the back: a steel plate with slots, the hump of the works, the cord hanging down
    t.add(m.box(-22, 22, 3.4, 26, -17.6, -16.4, "galv", bevel=.3), m.box(-21, -4, 6, 22, -19, -17, "galv_dark", bevel=.8))
    for i in range(5):
        t.add(m.box(2, 18, 13 + 2.4 * i, 14.2 + 2.4 * i, -18.2, -17.2, "charcoal"), m.box(-18, -7, 9 + 2.4 * i, 10.2 + 2.4 * i, -19.5, -18.6, "charcoal"))
    t.add(m.box(9, 13, 6, 10, -18.6, -17, "charcoal", bevel=.4), m.path_tube([(11, 8, -18), (11, 7.4, -18.8), (11.6, 2, -18.9), (14, .55, -18.9), (19, .55, -18.4), (22, .55, -17.8)], .55, "charcoal", sides=6))
    return metres(t)


def twin_tub():
    t = cm("gear_washing_machine_a", 40, .4)
    t.add(m.box(-38, 38, 4, 82, -22, 22, "sign_white", 2),
          m.box(-36, 36, 0, 6, -20, 20, "charcoal", 1),
          m.box(-38.5, 38.5, 79, 84, -22, 22, "sky", 1.3),
          m.box(-38, 38, 83, 97, -22, -10, "sign_white", 1.4),
          m.box(-36, 36, 85, 95.5, -11, -9, "navy", .65))
    for x, w in ((-14, 22), (23, 13)):
        t.add(m.box(x-w, x+w, 83, 86, -9, 20, "navy", 1),
              m.box(x-w+1, x+w-1, 85.5, 87, -8, 19, "sky", .6),
              m.box(x-6, x+6, 86, 88.4, 13, 17, "sign_white", .7))
    for x, a in ((-26, -32), (-10, 0), (22, 55)):
        t.add(disc(x, 90.6, -10, 3.6, 3.2, "sign_white", "z", 9),
              m.rotate(m.box(x-.55, x+.55, 88, 93.3, -7.4, -5.9, "teal"), "z", a, (x, 90.6, 0)))
    for s in (-1, 1):
        for z in (-11, -3, 5, 13):
            t.add(m.box(*sorted((37*s, 38.7*s)), 16, 70, z, z+3, "sign_white", .65))
    t.add(m.box(-37, 37, 7, 12, 20, 22.8, "sky", .8),
          m.box(-32, 32, 10, 41, -23.5, -21, "galv", .75))
    for i in range(5):
        t.add(m.box(-22, 22, 16+4*i, 18+4*i, -24.7, -23, "charcoal"))
    t.add(m.path_tube([(37, 20, -12), (45, 18, -12), (47, 8, -10), (50, 2, -5),
                       (58, 2, 8)], 1.8, "ash", 8),
          m.tube((56, 2, 5), (59, 2, 10), 2.25, "navy", 8))
    for i in range(5):
        p = (45+.4*i, 18-2*i, -12+.4*i)
        t.add(m.tube(p, m.add(p, (.2, -1, .2)), 2.15, "galv_dark", 6, exact=True))
    return metres(t)


def toaster():
    t = cm("gear_toaster_a", 55, .09)
    # Roll the steel shell over the shoulders into a polished slot surround.
    rings = []
    for y, w, d in ((1, 11.9, 7), (1.8, 12.9, 8), (3, 12.9, 8), (13.5, 12.9, 8),
                    (15.8, 12.2, 7.4), (16.5, 11.6, 6.8), (17.1, 10.2, 6.1)):
        rings.append([(sx*(w-3)+3*math.cos(a), y, sz*(d-3)+3*math.sin(a))
                      for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
                      for a in [math.pi*(k+i/4)/2 for i in range(5)]])
    t.add(loft(rings, "red", lambda i, k, h: "steel" if i in (1, 5) else "red", high="galv"),
          m.box(-11.5, 11.5, 0, 1.6, -6.7, 6.7, "charcoal", .55))
    for z, h in ((-3, 22.6), (3, 21.6)):
        crust = [(-7, 12), (7, 12), (7, h-3.4), (7.7, h-2.4), (7.4, h-.8),
                 (5.8, h), (-5.8, h), (-7.4, h-.8), (-7.7, h-2.4), (-7, h-3.4)]
        regions = [("sand", [m._inset(crust, .65)]), ("cream", [m._inset(crust, 1.2)])]
        for x, y in ((-4, 2), (-3, 2.6), (1, 3), (3, 2), (4, 3.2)):
            regions.append(("sand", [m.ngon(x, h-y, .29, 6)]))
        t.add(m.box(-9.2, 9.2, 16.6, 17.5, z-1.55, z+1.55, "black", .27),
              m.prism(crust, z-.85, z+.85, "bread", bevel=.21,
                      paint_lo=dict(regions=regions), paint_hi=dict(regions=regions)))
    t.add(m.box(12.5, 13.4, 4, 14, -1, 1, "charcoal", .3),
          m.box(13, 16, 11, 12.6, -2, 2, "charcoal", .48),
          disc(12.5, 6, 4.4, 1.8, 1.4, "steel", "x"), disc(13.6, 6, 4.4, 1.3, 1, "black", "x"),
          m.box(14.3, 15, 6, 7.1, 4.2, 4.6, "white"),
          disc(12.6, 6, -4, .86, .84, "lamp_amber", "x", 8),
          m.path_tube([(-12.4, 3, 0), (-13.6, 2.6, 0), (-14.2, .6, 1), (-14, .5, 4),
                       (-13, .5, 7)], .5, "charcoal", sides=6))
    return metres(t)


def fan():
    t = cm("gear_fan_a", 50, .3)
    t.add(m.lathe([(0, 0), (19, 0), (19, 1.6), (6, 3.6), (2.4, 5), (0, 5)], 14, "sign_white"), m.tube((0, 4, 0), (0, 74, 0), 1.8, "galv", segments=10), m.tube((0, 70, 0), (0, 108, 0), 1.3, "sign_white", segments=10), m.lathe([(0, 70), (2.8, 70), (2.8, 75), (0, 75)], 10, "charcoal"))
    t.add(m.lathe([(0, -14), (4.6, -13), (5.6, -9), (5.6, 0), (4, 2), (0, 2)], 12, "sign_white", at=(0, 114, 0), axis="z"))
    for i in range(3):
        blade = tube([(0, 3, 0), (3.6, 10, 1), (3.4, 17.4, 1.4)], [(2, .5), (5.4, .4), (3.6, .3)], "sky", 8, 3, helper=(.3, 0, 1))
        t.add(m.move(m.rotate(blade, "z", 120 * i), 0, 114, 4.4))
    t.add(m.lathe([(0, 1.6), (3.4, 1.6), (3, 7), (0, 7.6)], 12, "blue", at=(0, 114, 0), axis="z"))
    hoop = lambda r, z, w=.55: t.add(_ring(0, 114, z, r, w, "galv"))
    for r, z in ((22, 4), (21, 8.6), (13, 10.4), (21, -.6)):
        hoop(r, z)
    for i in range(16):
        a = math.tau * i / 16
        c, s = math.cos(a), math.sin(a)
        t.add(m.path_tube([(5 * c, 114 + 5 * s, -1.6), (13 * c, 114 + 13 * s, -1.6), (21 * c, 114 + 21 * s, -.6), (22 * c, 114 + 22 * s, 4), (21 * c, 114 + 21 * s, 8.6), (13 * c, 114 + 13 * s, 10.4), (2 * c, 114 + 2 * s, 11)], .28, "galv", sides=3, up=(-s, c, 0)))
    t.add(disc(0, 114, 10.4, 3, 1.2, "sign_white", "z"))
    return metres(t)


def _ring(x, y, z, r, w, sw, axis="z", n=20, sides=6):
    """A round bar bent into a closed ring."""
    part, rows = m.new_part(), []
    for i in range(n):
        a = math.tau * i / n
        row = []
        for k in range(sides):
            b = math.tau * k / sides
            q, h = r + w * math.cos(b), w * math.sin(b)
            p = {"z": (q * math.cos(a), q * math.sin(a), h), "y": (q * math.sin(a), h, q * math.cos(a)), "x": (h, q * math.cos(a), q * math.sin(a))}[axis]
            row.append((x + p[0], y + p[1], z + p[2]))
        rows.append(row)
    out = []
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        out += [m.Face([a[k], b[k], b[(k + 1) % sides], a[(k + 1) % sides]], sw, 0.0, "main", True, part) for k in range(sides)]
    return m.outward(out)


def bar_heater():
    t = cm("gear_heater_bar_a", 50)
    t.add(m.box(-21, 21, 4, 30, -5, -1, "teal", bevel=1.2),
          m.frame(-18.2, 18.2, 7, 26.6, -2, 1.4, 2.6, "teal"))
    # Two curved reflectors meet on a ridge between the elements.
    for y in (12, 22):
        profile = [(y + k, -.6 + .14 * k * k) for k in range(-5, 6)]
        t.add(m.strip(profile, .65, -18.6, 18.6, "galv", lambda h, z, x: (x, h, z), smooth=True))
    for y in (12, 22):
        t.add(m.tube((-17, y, 3), (17, y, 3), 1.1, "ember", segments=8))
        for x in (-17, 17):
            t.add(m.box(x - 1.1, x + 1.1, y - 1.8, y + 1.8, -1, 4.6, "sign_white", bevel=.3))
    for i in range(17):                                        # the guard: upright wires held by three cross wires
        x = -18 + 2.25 * i
        t.add(m.path_tube([(x, 5.6, .8), (x, 8, 6.4), (x, 26, 6.4), (x, 28.2, .8)], .2, "galv_dark", sides=4, up=(1, 0, 0)))
    for y in (8.4, 17, 25.6):
        t.add(m.tube((-18.4, y, 6.5), (18.4, y, 6.5), .27, "galv_dark", segments=5))
    for x in (-15, 15):
        t.add(m.box(x - 1.6, x + 1.6, 0, 5, -9, 8, "charcoal", bevel=.6))
    # behind: air slots, a carrying grip and the cord
    for i in range(5):
        for x in (-9, 0, 9):
            t.add(m.box(x - 3.6, x + 3.6, 17 + 2.1 * i, 18 + 2.1 * i, -5.6, -4.6, "charcoal"))
    t.add(m.path_tube([(-6, 28.6, -3.4), (-5.4, 31.4, -3.4), (5.4, 31.4, -3.4), (6, 28.6, -3.4)], .7, "charcoal", sides=7, up=(0, 0, 1)), m.box(-4, 4, 8, 14, -6.2, -4.6, "charcoal", bevel=.4))
    for x in (11, 15):
        t.add(m.box(x - 1.9, x + 1.9, 29, 30.6, -4.9, -.8, "charcoal", bevel=.3),
              m.box(x - 1.3, x + 1.3, 30, 31.4, -4.4, -1.3, "lamp_red", bevel=.3))
    for x in (-19.4, 19.4):
        t.add(m.box(x - 1, x + 1, 6, 28, -.4, 4.2, "teal", bevel=.6))
    t.add(m.path_tube([(0, 11, -6), (0, 10.4, -7.6), (1, 4, -8.4), (4, .5, -8.6), (9, .5, -7.8), (12, .5, -8.4)], .5, "charcoal", sides=6))
    return metres(t)


def gas_heater():
    """The heater on wheels; its back is open, so the gas bottle shows."""
    t = cm("gear_heater_gas_a", 45, .3)
    t.add(m.box(-21, 21, 24, 72, -4, 12, "charcoal", bevel=1.6), m.box(-21, 21, 6, 25, 9.6, 12, "charcoal"), m.box(-21, 21, 6, 9, -18, 10, "charcoal"), m.box(-18, 18, 26, 64, 11, 13, "steel"))
    for x in (-20, 20):
        t.add(m.box(x - 1, x + 1, 6, 72, -18, 11, "charcoal", bevel=.6))
    t.add(m.box(-21, 21, 69, 72.6, -18, 10, "charcoal", bevel=1), m.box(-19.4, 19.4, 58, 62, -17.8, -16.4, "charcoal"))
    for i in range(3):
        t.add(m.box(-15.6 + 10.6 * i, -5.6 + 10.6 * i, 30, 58, 12.6, 14.4, ("ember", "ember", "bread")[i], bevel=.4))
    for i in range(8):
        t.add(m.tube((-17.4 + 4.97 * i, 27, 16.4), (-17.4 + 4.97 * i, 63, 16.4), .4, "galv", segments=5))
    for y in (27, 45, 63):
        t.add(m.tube((-18.4, y, 16.4), (18.4, y, 16.4), .55, "galv", segments=5))
    for x in (-18, 18):
        t.add(m.tube((x, 45, 11), (x, 45, 16.6), .6, "galv", segments=5))
    t.add(disc(12, 71.6, 4, 2.6, 2.4, "sign_white"), m.box(-21.4, 21.4, 12, 14, 11.6, 12.8, "black"))
    # the bottle: a round shoulder, a collar, the regulator and an orange hose
    t.add(m.lathe([(0, 8.6), (9, 8.6), (9, 10), (11.6, 12.4), (12, 15), (12, 36), (11, 40), (7.4, 43), (3, 44.4), (0, 44.4)], 14, "galv", at=(-3, 0, -8)), m.lathe([(5.6, 42.6), (6.2, 42.6), (6.2, 49), (5.6, 49)], 12, "galv_dark", at=(-3, 0, -8)))
    t.add(m.lathe([(0, 44), (1.5, 44), (1.5, 47.6), (0, 47.6)], 8, "ochre", at=(-3, 0, -8)), m.lathe([(0, 47.4), (3.6, 47.4), (3.6, 49.6), (2.4, 50.6), (0, 50.6)], 12, "charcoal", at=(-3, 0, -8)))
    t.add(m.path_tube([(0, 49, -8.6), (5, 49.2, -9.6), (12, 46, -10), (14.6, 38, -9), (14, 32, -6), (12, 30, -3.6)], .9, "orange", sides=7))
    for x in (-17, 17):
        for z in (-14, 8):
            t.add(m.lathe([(0, -1.6), (3, -1.6), (3, 1.6), (0, 1.6)], 10, "rubber", at=(x, 3, z), axis="x"), m.tube((x, 3, z), (x, 8, z), 1, "steel", segments=6))
    return metres(t)


def bathtub():
    t = cm("gear_bath_a", 60, .4)
    spec = ((7, 24, 66), (10, 28, 71), (18, 31, 76), (52, 36, 81), (53, 38.4, 84), (55, 39, 85), (56.6, 38, 84), (56, 34, 80), (44, 30.6, 76), (28, 27, 71.4))
    rows = [egg(w, l, y, 0, 3.4, 28) for y, w, l in spec]
    t.add(loft(rows, "sign_white", high="sky"))
    for sx in (1, -1):                                        # lion feet: a knee, an ankle and three toes
        for sz in (1, -1):
            out = m.norm((sx, 0, sz * .9))
            at = lambda r, y: (sx * 19 + out[0] * r, y, sz * 57 + out[2] * r)
            t.add(tube([at(-2, 17), at(4.6, 14), at(6.4, 9), at(3.4, 5), at(4.4, 2.2)], [(4.2, 3.4), (4.4, 3.4), (3.2, 2.8), (2.2, 2.2), (3.2, 2.1)], "lamp_amber", 8, 2))
            for k in (-1, 0, 1):
                side = (-out[2] * k * 2.4, out[0] * k * 2.4)
                x, _, z = at(7.2 - .8 * abs(k), 0)
                t.add(m.blob((x + side[0], 1.7, z + side[1]), (1.9, 1.7, 1.9), "lamp_amber", smooth=True, subdiv=0, jitter=.001))
    for x in (-8, 8):
        t.add(m.tube((x, 50, -83), (x, 64, -83), 1.6, "steel", segments=8), m.lathe([(0, 64), (3.4, 64), (3, 67), (0, 67)], 8, "steel", at=(x, 0, -83)))
    t.add(tube([(0, 52, -83.4), (0, 66, -83.4), (0, 69, -77), (0, 65, -71)], [1.8, 1.7, 1.7, 1.6], "steel", 8), m.tube((-8, 59, -83), (8, 59, -83), 1.3, "steel", segments=8))
    t.add(m.path_tube([(0, 56, -84), (0, 50, -84.6), (0, 14, -80), (0, 0, -78)], 1.3, "steel", sides=7))
    return metres(t)


def toilet_seat():
    t = cm("gear_toilet_a", 55, .3)
    ring = lambda w, f, b, y: [(x, y, z) for x, _, z in egg(w, (f - b) / 2, 0, (f + b) / 2, 2.3, 26)]
    rows = [ring(12, 15, -28, 0), ring(12, 15, -28, 2), ring(10.4, 11, -27, 5), ring(10.6, 11, -26, 14), ring(13.4, 18, -24, 24), ring(17.4, 27, -22, 34), ring(18.6, 29.4, -20, 38), ring(18.2, 29, -19.6, 39.2),
            ring(13, 23.4, -12, 39.2), ring(12.6, 22.6, -11, 34), ring(10, 18, -7, 28)]
    t.add(loft(rows, "sign_white", high="sky"), _oval(0, 38.8, 5, 19.2, 25, 12.2, 17, 2.0, "wood", 26))
    lid = egg(18.6, 23.4, 0, 0, 2.3, 26)                      # it stands open, leaning on the cistern
    lean = loft([[(x * k, 23.4 + y * k, z) for x, _, y in lid] for k, z in ((.95, -1.1), (1, -.5), (1, .5), (.95, 1.1))], "wood")
    t.add(m.move(m.rotate(lean, "x", -4.5), 0, 40.4, -16.6), *[m.lathe([(0, x - 1.6), (1.3, x - 1.6), (1.3, x + 1.6), (0, x + 1.6)], 8, "steel", at=(0, 40.4, -17.4), axis="x") for x in (-7, 7)])
    t.add(m.box(-10, 10, 0, 40, -33, -18, "sign_white", bevel=1.6), m.box(-19.6, 19.6, 37, 74, -38.4, -22.4, "sign_white", bevel=2), m.box(-20.8, 20.8, 73.2, 77.2, -39.4, -21.2, "sign_white", bevel=1.2))
    t.add(m.lathe([(0, 19), (1.9, 19), (1.9, 20.4), (0, 20.4)], 10, "steel", at=(0, 67, -28), axis="x"), m.path_tube([(20.2, 67, -28), (21, 66.8, -26), (21, 66, -20.6)], .75, "steel", sides=7))
    t.add(m.path_tube([(-15, 38, -33), (-15, 24, -33), (-15, 22, -36), (-15, 22, -39)], .8, "steel", sides=7), disc(-15, 22, -39.6, 2.2, 1.0, "steel", "z", 10))
    return metres(t)


def _oval(x, y, z, a, b, c, d, h, sw, n=22):
    """A flat oval ring: outside a by b, hole c by d."""
    part = m.new_part()
    ring = lambda w, l, q: [(x + w * math.sin(math.tau * i / n), q, z + l * math.cos(math.tau * i / n)) for i in range(n)]
    rows = [ring(a, b, y), ring(a, b, y + h), ring(c, d, y + h), ring(c, d, y)]
    out = []
    for i in range(4):
        p, q = rows[i], rows[(i + 1) % 4]
        out += [m.Face([p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]], sw, 0.0, "main", True, part) for k in range(n)]
    return m.outward(out)


def washbasin():
    t = cm("gear_washbasin_a", 60, .3)
    n = 28
    def ring(w, front, back, y, square=2.2):                  # round in front, straight behind where the taps stand
        out = []
        for x, _, z in egg(1, 1, 0, 0, square, n):
            out.append((x * w, y, z * front if z > 0 else max(-1.0, z * 1.45) * back))
        return out
    t.add(m.lathe([(0, 0), (12, 0), (11.4, 2.6), (8.4, 7), (7.2, 16), (7.4, 56), (10, 68), (0, 68)], 14, "sign_white", at=(0, 0, -3)))
    rows = [ring(9, 8, 11, 62), ring(17, 13.5, 20, 68), ring(24.4, 20, 25.4, 77), ring(26.6, 22, 26.6, 83), ring(26.8, 22.2, 26.8, 86.6), ring(26, 21.4, 26, 87.6), ring(22.6, 18.4, 12.6, 87.2), ring(21.4, 17.2, 11.6, 84), ring(16, 12.6, 8.4, 76.4), ring(6, 5, 3.4, 73.6)]
    t.add(loft(rows, "sign_white"))
    t.add(tube([(0, 86, -19), (0, 96, -19), (0, 98.4, -13), (0, 94, -7.6)], [1.9, 1.7, 1.7, 1.6], "steel", 9), disc(0, 72.8, 0, 2.2, 1.5, "steel"))
    for x, sw in ((-10, "blue"), (10, "red")):
        t.add(m.tube((x, 86, -19), (x, 90, -19), 1.4, "steel", segments=8), m.lathe([(0, 90), (3, 90), (2.4, 93.4), (0, 93.4)], 8, "steel", at=(x, 0, -19)), disc(x, 93.1, -19, 1.4, 1.2, sw, n=8))
    t.add(m.box(15.4, 22, 87, 89.8, -23, -17, "pink", bevel=.9))
    t.add(m.path_tube([(0, 66, -11), (0, 60, -13), (0, 57, -17), (0, 57, -24)], 1.7, "steel", sides=8), disc(0, 57, -25.4, 3.2, 1.6, "steel", "z", 10))
    return metres(t)


def shower():
    t = cm("gear_shower_a", 45, .5)
    t.add(m.box(-45, 45, 0, 9, -45, 45, "sign_white", bevel=1),
          m.box(-42, 42, 8, 10, -42, 42, "white"),
          m.prism([(-42, 39), (39, 39), (39, -42), (44.5, -42), (44.5, 44.5), (-42, 44.5)],
                  7, 14, "sign_white", axis="y", bevel=.8))
    t.add(m.lathe([(0, 9), (5, 9), (5, 10.8), (3.8, 11), (0, 11)], 12, "steel",
                  at=(0, 0, -23), exact=True, colours=["steel"] * 3 + ["charcoal"]))
    for z in (-25, -23, -21):
        t.add(m.box(-3.6, 3.6, 10, 11.4, z - .42, z + .42, "steel"))
    # two walls of tiles, white joints showing between them
    tiles = []
    for r in range(8):
        for c in range(4):
            x, y = -40.3 + 21.3 * c, 10.2 + 24.25 * r
            tiles.append(("blue" if r == 5 else "sky", [m.rect(x, y, x + 20.4, y + 23.35)]))
    t.add(m.prism(m.rect(-45, 9, 45, 205), -45, -41.2, "sign_white", paint_hi=dict(regions=tiles)),
          m.prism(m.rect(-41.2, 9, 45, 205), -45, -41.2, "sign_white", axis="x", paint_hi=dict(regions=tiles)))
    t.add(m.tube((1, 100, -39), (1, 186, -39), 1.2, "steel", segments=8, exact=True), tube([(1, 184, -39), (1, 196, -37), (1, 197, -24), (1, 191, -17)], [1.2, 1.2, 1.2, 1.4], "steel", 8), m.move(m.rotate(m.lathe([(0, 0), (8, 0), (9, .6), (9, 2), (3, 4), (0, 5)], 14, "steel", exact=True, colours=["charcoal", "galv", "steel"]), "x", 24), 1, 186.4, -15.4))
    t.add(m.tube((1, 178, -42), (1, 178, -38.6), 1.4, "steel", segments=8, exact=True))
    for x, sw in ((-9, "red"), (11, "blue")):
        t.add(m.tube((x, 104, -42), (x, 104, -36), 1.6, "steel", segments=8, exact=True), m.lathe([(0, 0), (3.4, 0), (3, 3), (0, 3)], 8, "steel", exact=True, at=(x, 104, -37), axis="z"), disc(x, 104, -34.4, 1.4, 1.2, sw, "z", 8))
    t.add(m.tube((-9, 104, -39), (11, 104, -39), 1.2, "steel", segments=8, exact=True))
    # the rail with the curtain, on a post at the open corner
    t.add(m.tube((-43, 200, 42), (43, 200, 42), 1.2, "steel", segments=8, exact=True), m.tube((43, 200, -43), (43, 200, 43), 1.2, "steel", segments=8, exact=True), m.tube((43, 9, 43), (43, 201, 43), 1.3, "steel", segments=8, exact=True))
    # A gathered curtain. The folds spread towards a wavy hem below the hooks.
    folds = [(i / 32, math.sin(i * math.pi / 4)) for i in range(33)]

    def drape(u, fold, y):
        drop = (195 - y) / 180
        return (20 + 20 * u - 8 * drop * (1 - u), y + drop * (1.4 * fold + 2 * u), 42 + (2 + 2 * drop) * fold)

    t.add(m.strip(folds, .18, 15, 195, "yellow", drape, smooth=True))
    for x in (20, 25, 30, 35, 40):
        t.add(m.lathe([(1.4, -.5), (2.5, -.5), (2.5, .5), (1.4, .5)], 8, "galv", axis="x",
                      at=(x, 199, 42), exact=True),
              m.box(x - .6, x + .6, 192, 197, 41, 43, "galv"))
    # Corner shelf with a soap bar and a capped bottle.
    t.add(m.prism([(-43, -43), (-13, -43), (-43, -13)], 114, 117, "sign_white", axis="y", bevel=.6),
          m.lathe([(0, 116), (4, 116), (4, 130), (2, 133), (2, 136), (0, 136)], 10, "blue",
                  at=(-35, 0, -32), exact=True, colours=["blue"] * 3 + ["white"]),
          m.box(-29, -21, 116, 120, -40, -34, "cream", bevel=1.5))
    # outside, on the plaster: the two water pipes with their stop taps
    for x, sw in ((-9, "red"), (11, "blue")):
        t.add(m.tube((x, 104, -44), (x, 104, -46.6), 1.4, "ochre", segments=7, exact=True), m.tube((x, 9, -46.4), (x, 105, -46.4), 1.1, "ochre", segments=7, exact=True), m.lathe([(0, 40), (2, 40), (2, 46), (0, 46)], 8, "steel", exact=True, at=(x, 0, -46.4)))
        t.add(m.tube((x, 43, -46), (x, 43, -49), .7, "steel", segments=6), m.box(x - 3, x + 3, 42, 44, -49.6, -48.6, sw))
    return metres(t)


def mirror():
    t = cm("gear_mirror_a", 45, .28)
    def arch(r, bottom):
        return [(-r, bottom), (r, bottom)] + [(r*math.cos(a), 132+r*math.sin(a))
                                               for a in (i*math.pi/16 for i in range(17))]

    # Two highlights cut directly into the silvering.
    light = [("glass", [[(-18, 49), (-18, 79), (18, 126), (18, 96)]]),
             ("sign_white", [[(-18, 39), (-18, 43), (18, 90), (18, 86)]])]
    frame = m.prism(arch(22, 1), -2, 2, "wood_dark", bevel=.85)
    frame += m.prism(arch(20.5, 4), 1.4, 2.9, "wood", bevel=.55)
    frame += m.prism(arch(19, 6), 2.5, 3.6, "sky", paint_hi=dict(regions=light))
    t.add(m.rotate(frame, "x", -6))
    for x in (-16, 16):
        t.add(m.tube((x, 111, -12), (x, 1, -41), 1.85, "wood", 10),
              m.box(x-2.8, x+2.8, 107, 115, -16, -12, "ochre", .6),
              m.box(x-2.7, x+2.7, 0, 4, -3, 3, "wood_dark", .7),
              m.tube((x, 35, -4), (x, 35, -33), .68, "ochre", 6))
    t.add(m.tube((-17, 20, -36), (17, 20, -36), 1.4, "wood_dark", 8))
    return metres(t)


def clock():
    t = cm("gear_clock_a", 50)
    t.add(m.lathe([(0, 0), (15, 0), (16, 1.4), (16, 3.6), (14.4, 4.6), (14, 3), (0, 3)], 14, "red", at=(0, 16, 0), axis="z", colours=["red", "red", "red", "red", "red", "sign_white"]))
    for i in range(12):
        t.add(m.move(m.rotate(m.box(-.5 - .3 * (i % 3 == 0), .5 + .3 * (i % 3 == 0), 10.6 - 1.2 * (i % 3 == 0), 13, 2.6, 3.6, "black"), "z", 30 * i), 0, 16, 0))
    t.add(m.move(m.rotate(m.box(-.7, .7, -1.6, 7.6, 3.4, 4.2, "black"), "z", 58), 0, 16, 0), m.move(m.rotate(m.box(-.5, .5, -2, 11, 4.0, 4.7, "black"), "z", -62), 0, 16, 0), m.move(m.rotate(m.box(-.2, .2, -3, 11.6, 4.6, 5.0, "charcoal"), "z", 160), 0, 16, 0), disc(0, 16, 3.2, 1.2, 2.2, "charcoal", "z", 10))
    return metres(t)


def bedside():
    t = cm("gear_lamp_table_a", 45, .3)
    t.add(m.box(-23, 23, 16, 52, -20, 20, "wood", bevel=1), m.box(-25, 25, 51, 54, -22, 22, "wood_dark", bevel=.7))
    for y in (19, 35):
        t.add(m.box(-20, 20, y, y + 13.6, 19, 21.4, "wood_dark", bevel=.5), m.blob((0, y + 7, 22.2), (1.6, 1.6, 1.4), "lamp_amber", smooth=True))
    for x in (-20, 20):
        for z in (-16, 16):
            t.add(m.tube((x, 18, z), (x * 1.06, 0, z * 1.06), 2.2, "wood_dark", segments=8, r1=1.4))
    t.add(m.lathe([(0, 53.6), (6.8, 53.6), (7, 55), (4.2, 56.4), (3.2, 58), (4.6, 61), (6.2, 65), (6.3, 68.6), (4.8, 72.4), (2.4, 75.4), (1.5, 77.4), (1.4, 83), (0, 83)], 14, "teal", at=(-8, 0, -4)), m.blob((-8, 85.4, -4), (3, 3.8, 3), "lamp_white", smooth=True))
    t.add(m.lathe([(8, 98.2), (12.8, 78), (13.4, 78), (8.6, 98.2)], 14, "cream", at=(-8, 0, -4)))
    for i in range(3):                                        # the wires that carry the shade
        a = math.tau * i / 3 + .5
        t.add(m.tube((-8, 81.6, -4), (-8 + 12.2 * math.sin(a), 81.6, -4 + 12.2 * math.cos(a)), .35, "steel", segments=5))
    t.add(m.rotate(m.box(6, 18, 53.6, 57, -2, 14, "red", bevel=.3) + m.box(6.6, 18.2, 54.1, 56.5, -1.6, 13.6, "cream"), "y", -12, about=(12, 0, 6)))
    t.add(m.box(-20, 20, 19, 49, -20.6, -19.6, "wood_dark"), m.path_tube([(-8, 54.6, -10), (-8, 54.5, -21), (-8, 53, -23), (-8, 30, -22.6), (-8, 2, -22.4), (-6, .5, -21), (4, .5, -20)], .5, "charcoal", sides=6))
    return metres(t)


def bookshelf():
    t = cm("gear_bookshelf_a", 40, .4)
    for x in (-39, 39):
        t.add(m.box(x - 1.4, x + 1.4, 0, 180, -14, 14, "wood"))
    t.add(m.box(-38, 38, 2, 179, -14, -12.6, "wood_dark"))
    for y in (6, 41, 76, 111, 146, 178):
        t.add(m.box(-38.2, 38.2, y - 1.6, y + .2, -13, 14 if y < 178 else 14.6, "wood"))
    rnd, sws = random.Random(7), ("red", "blue", "tank_green", "ochre", "maroon", "teal", "navy", "cream", "orange", "purple")
    for r, y in enumerate((6, 41, 76, 111, 146)):
        x = -36.4
        stop = (34, 10, 34, 20, 4)[r]
        while x < stop:
            w, h = rnd.uniform(2.4, 5), rnd.uniform(20, 29)
            t.add(m.box(x, x + w - .25, y, y + h, -11, rnd.uniform(7, 10), sws[rnd.randrange(10)]))
            x += w
    t.add(m.lathe([(0, 41), (5, 41), (7, 50), (4, 60), (4.6, 62), (0, 62)], 14, "teal", at=(24, 0, 0)), m.box(26, 36, 111, 126, -2, 0, "wood_dark"), m.box(27.4, 34.6, 112.4, 124.6, -.4, .5, "sky"), m.blob((18, 152, 0), (6, 6, 6), "blue", subdiv=2, smooth=True), m.lathe([(0, 146), (4.4, 146), (4, 147.4), (0, 147.4)], 12, "wood_dark", at=(18, 0, 0)))
    return metres(t)


def bunk():
    t = cm("gear_bunk_bed_a", 40, .5)
    for x in (-46, 46):
        for z in (-97, 97):
            t.add(m.box(x - 3, x + 3, 0, 168, z - 3, z + 3, "blue", bevel=.6))
    for y, sw in ((36, "yellow"), (122, "teal")):
        t.add(m.box(-46, 46, y - 8, y, -96, 96, "blue"), m.box(-44, 44, y - .4, y + 14, -93, 93, "sign_white", bevel=3), m.box(-45, 45, y + 6, y + 15.6, -93.6, 48, sw, bevel=2.4), m.box(-45.3, 45.3, y + 7, y + 16.2, 40, 52, "sign_white", bevel=2), m.box(-32, 32, y + 13, y + 23, 58, 90, "sign_white", bevel=4))
        for z in (-97, 97):
            t.add(m.box(-44, 44, y + 28, y + 34, z - 1.4, z + 1.4, "blue"), m.box(-44, 44, y + 16, y + 20, z - 1.2, z + 1.2, "blue"))
    # the guard: at the ladder it ends in a post of its own that stands on the frame; the wall side has one too
    for y in (146, 158):
        t.add(m.box(44.4, 47.6, y, y + 5, -95, 43, "blue"))
    t.add(m.box(43.6, 48.4, 114, 166, 41, 46, "blue", bevel=.6), m.box(-47.6, -44.4, 150, 156, -95, 95, "blue"))
    for z in (52, 84):
        t.add(m.tube((49, 0, z), (49, 162, z), 1.8, "steel", segments=8), m.box(45, 50, 116, 119, z - 2.6, z + 2.6, "steel"))
    for i in range(6):
        t.add(m.tube((49, 24 + 18 * i, 52), (49, 24 + 18 * i, 84), 1.5, "steel", segments=8))
    return metres(t)


def cot():
    t = cm("gear_cot_a", 40, .4)
    for z in (-60, 60):
        t.add(m.box(-32, 32, 20, 26, z - 2, z + 2, "sign_white"), m.box(-32, 32, 88, 94, z - 2, z + 2, "sign_white", bevel=.8))
        for x in (-31, 31):
            t.add(m.box(x - 2.4, x + 2.4, 0, 95, z - 2.6, z + 2.6, "sign_white", bevel=.7))
        for i in range(7):
            t.add(m.tube((-24 + 8 * i, 25, z), (-24 + 8 * i, 89, z), .9, "sign_white", segments=5))
    for x in (-31, 31):
        t.add(m.box(x - 1.4, x + 1.4, 20, 26, -58.5, 58.5, "sign_white"), m.box(x - 1.4, x + 1.4, 88, 93, -58.5, 58.5, "sign_white"))
        for i in range(14):
            t.add(m.tube((x, 25, -52 + 8 * i), (x, 89, -52 + 8 * i), .9, "sign_white", segments=5))
    turn = lambda *a: t.add(*[m.rotate(q, "y", 180) for q in a])    # the teddy looks to the front
    turn(m.box(-30.2, 30.2, 24, 27.6, -58.6, 58.6, "wood"), m.box(-29, 29, 27, 38, -57, 57, "sky", bevel=2.4), m.box(-29.3, 29.3, 33, 41, -57.3, 10, "yellow", bevel=1.8), m.box(-29.7, 29.7, 35, 41.8, 4, 12, "sign_white", bevel=1.4))
    f = Flesh()                                               # a brown teddy, sitting up against the end
    f.ball((0, 46, 46), (8, 9, 7), 2).ball((0, 60, 47), (7.4, 6.8, 6.6), 1.4).ball((0, 58.4, 41.4), (3.4, 2.7, 3), 1).ball((5.6, 66, 47.6), (2.9, 3, 1.9), .8, both=True)
    f.tube([(6, 51, 45), (10.4, 46, 42), (10.4, 42.4, 38)], [2.6, 2.5, 2.6], 1, both=True).tube([(4.6, 41.4, 42), (7.4, 40.8, 34), (8, 42, 29)], [3.2, 3, 3.3], 1.2, both=True)
    pale = lambda x, y, z: np.maximum(np.maximum(40.8 - z - np.abs(x) * .12 - np.abs(y - 58) * .1, 5 - np.sqrt(x * x + (y - 46) ** 2) - np.maximum(0, z - 45) * 9), 2.0 - np.sqrt((np.abs(x) - 5.7) ** 2 + (y - 66.2) ** 2) - np.maximum(0, z - 47) * 9)
    turn(f.skin("wood", [("sand", pale)], cell=1.15, faces=1050))
    for x, y, z, r in ((2.9, 62, 40.6, .95), (-2.9, 62, 40.6, .95), (0, 59.6, 38.6, 1.2)):
        turn(m.blob((x, y, z), (r, r, r), "black", smooth=True))
    for s in (1, -1):                                         # its bow
        turn(m.blob((s * 2.2, 53.4, 40), (2.5, 1.7, 1.6), "red", subdiv=0, smooth=True, jitter=.001))
    return metres(t)


def pram():
    t = cm("gear_pram_a", 60, .4)
    E = lambda w, l, y, z=0.0: egg(w, l, y, z, 3, 28)
    t.add(loft([E(9, 22, 51), E(14.4, 29, 54), E(17, 32.6, 61), E(17.8, 34, 70), E(18.8, 35, 70.6), E(19.2, 35.4, 72.4), E(18.8, 35, 74.2), E(17.2, 33.4, 74.2), E(16.4, 32.6, 70), E(15, 31, 64)], "navy", lambda i, k, _: "sign_white" if 3 <= i <= 6 else "sky" if i > 6 else None, high="sky"))
    t.add(loft([E(9, 10, 63, 12), E(14, 14.6, 69, 13), E(16, 16.4, 74, 13.6), E(14.8, 15.4, 76.8, 13.6), E(9, 9.6, 77.8, 13.6)], "yellow", lambda i, k, _: "cream" if i in (1,) else None))
    t.add(m.box(-16, 16, 70, 77.4, -5, 3, "sign_white", bevel=2.4), m.box(-12, 12, 63.4, 72, -26, -8, "sign_white", bevel=3))
    # the folding hood: bows that turn about one pin on each side, cloth between them
    rows, bows = [], [74, 95, 116, 138, 160, 181]
    for i in range(15):
        f = math.pi * (.04 + .92 * i / 14)
        def at(r, w, a):
            a = math.radians(a)
            return (w * math.cos(f), 74.8 + r * math.sin(f) ** .8 * math.sin(a), -11 + r * math.sin(f) ** .8 * math.cos(a))
        out = []
        for a, b in zip(bows, bows[1:]):
            out += [at(24.6, 18.8, a), at(23.4, 18.4, (a + b) / 2)]
        out.append(at(24.6, 18.8, bows[-1]))
        rows.append(out + [at(22.4, 17.4, a) for a in bows[::-1]])
    t.add(loft(rows, "navy", lambda i, k, _: "sky" if k >= 11 else "sign_white" if k == 16 else None))
    for x in (-18.8, 18.8):
        t.add(disc(x - 1, 74.4, -11, 2.2, 2, "steel", "x", 10))
    for x in (-19, 19):
        for z in (-26, 26):
            t.add(_ring(x, 13, z, 11.6, 1.5, "rubber", "x", 18), m.tube((x - 1.6, 13, z), (x + 1.6, 13, z), 2, "galv", segments=8))
            for i in range(6):
                a = math.tau * i / 6
                t.add(m.tube((x, 13, z), (x, 13 + 11.4 * math.cos(a), z + 11.4 * math.sin(a)), .4, "galv", segments=4))
        t.add(m.tube((x * .82, 13, -26), (x * .82, 60, 17), 1.1, "steel", segments=8), m.tube((x * .82, 13, 26), (x * .82, 60, -17), 1.1, "steel", segments=8), m.path_tube([(x * .82, 32, 6), (x * .86, 66, -36), (x * .86, 92, -54), (x * .86, 97.4, -56)], 1.1, "steel", sides=8))
    for z in (-26, 26):
        t.add(m.tube((-19, 13, z), (19, 13, z), .8, "steel", segments=7))
    t.add(m.tube((-17.6, 98, -56), (17.6, 98, -56), 1.7, "charcoal", segments=9))
    return metres(t)


def ironing_board():
    t = cm("gear_ironing_board_a", 45, .3)
    top = [(-16.6, -58), (16.6, -58), (18, -55), (18, 14), (16.4, 30), (13, 44), (7.6, 54), (0, 58), (-7.6, 54), (-13, 44), (-16.4, 30), (-18, 14), (-18, -55)]
    t.add(m.prism(top, 84, 87.6, "sky", axis="y", bevel=.8), m.prism([(x * .95, z * .98) for x, z in top], 82.6, 84.4, "steel", axis="y"))
    for s in (1, -1):
        t.add(m.tube((s * 10, 83, 34), (s * 15, 1.4, -42), 1.1, "steel", segments=8), m.tube((s * 7, 83, -34), (s * 13, 1.4, 44), 1.1, "steel", segments=8))
    t.add(m.tube((-20, 1.4, -42), (20, 1.4, -42), 1.4, "charcoal", segments=8), m.tube((-18, 1.4, 44), (18, 1.4, 44), 1.4, "charcoal", segments=8), m.tube((-13.4, 46.8, 0), (13.4, 46.8, 0), .9, "steel", segments=8))
    shirt = [(-14, -30), (14, -30), (14, 6), (26, -2), (30, 8), (15, 19), (6, 21), (0, 17), (-6, 21), (-15, 19), (-30, 8), (-26, -2), (-14, 6)]
    at = lambda line: [(x * .56, z * .9 + 2) for x, z in line]
    t.add(m.prism(at(shirt), 87.3, 88.6, "yellow", axis="y"), m.prism(at([(-6.4, 21), (0, 13), (6.4, 21), (3, 23), (0, 19), (-3, 23)]), 88.2, 89.3, "cream", axis="y"))
    for i in range(4):
        t.add(m.lathe([(0, 88.3), (.7, 88.3), (.7, 89.1), (0, 89.1)], 6, "cream", at=(0, 0, 8 - 9 * i), smooth=False))
    return metres(t)


def mop():
    """A round bucket with a wringer hooked into it, the mop standing in the wringer; floor soap and a cloth."""
    t = cm("gear_mop_bucket_a", 60, .3)
    X = -9.6
    t.add(m.lathe([(0, 0), (11, 0), (15, 27), (16, 27), (16, 28.6), (14.4, 28.6), (12.6, 17), (0, 17)], 14, "red", at=(X, 0, 0), colours=["red"] * 6 + ["sky"]))
    t.add(m.path_tube([(X + 15.8 * math.cos(math.pi * i / 10), 27 - 6 * math.sin(math.pi * i / 10), 16.4 * math.sin(math.pi * i / 10)) for i in range(11)], .4, "galv", sides=5))
    a, b = X - 2, -4.6                                        # the middle of the wringer
    t.add(m.lathe([(5, 17.6), (9.4, 29), (10.4, 29), (10.4, 30.4), (8.8, 30.4), (4.2, 18)], 12, "yellow", at=(a, 0, b)))
    for i in range(18):                                       # many thin strings, most into the wringer, some over its edge
        q = i * 2.4
        over = i % 2 == 0
        c, s = math.cos(q), math.sin(q)
        r = (11.6 if over else 6.6) + .5 * math.sin(i * 5)
        end = (a + r * c, 23 - 3 * math.sin(i * 3) if over else 25, b + r * s)
        if over and math.hypot(end[0] - X, end[2]) > 13.6 and math.hypot(end[0] - X, end[2]) < 17.4:
            end = (end[0], 29.4, end[2])
        t.add(tube([(a + 1.2 * c, 43, b + 1.2 * s), (a + 4.6 * c, 40.6, b + 4.6 * s), (a + (r - 1) * c, 35, b + (r - 1) * s), end], [.8, .95, .95, .7], "cream" if i % 3 else "sand", 6, 2))
    t.add(m.blob((a, 36, b), (6.4, 6.4, 6.4), "cream", smooth=True))
    t.add(m.lathe([(0, 39.6), (3, 39.6), (3, 42.6), (1.9, 47), (0, 47)], 12, "blue", at=(a, 0, b)), m.tube((a, 45, b), (a, 127.4, b), 1.3, "wood", segments=10), m.lathe([(0, 124), (1.7, 124), (1.7, 127.6), (0, 128)], 10, "blue", at=(a, 0, b)))
    # a plain bottle of floor soap, and a cloth over the edge
    t.add(loft([egg(5.4, 3.6, 0, 7, 3, 18, 19.6), egg(5.8, 4, .8, 7, 3, 18, 19.6), egg(5.8, 4, 17, 7, 3, 18, 19.6), egg(4.4, 3.2, 20.4, 7, 2.4, 18, 19.6), egg(1.8, 1.8, 22.4, 7, 2, 18, 19.6), egg(1.8, 1.8, 24, 7, 2, 18, 19.6)], "leaf"))
    t.add(m.lathe([(0, 23), (2.3, 23), (2.3, 26.6), (0, 26.6)], 10, "sign_white", at=(19.6, 0, 7)), m.box(16, 23.2, 5.4, 14.4, 10.4, 11.4, "sign_white"), m.box(16.6, 22.6, 11, 12.6, 11.2, 11.8, "blue"))
    q = math.radians(30)
    cloth = ribbon([(-5, 24 - 9), (-4.4, 23), (-3.8, 29.2), (-1.8, 29.9), (-.2, 29.0), (.1, 21), (.6, 12.6)], .7, -5, 5, "blue", lambda s, h, y: (y, h, s))
    t.add(m.move(m.rotate(m.move(cloth, 0, 0, 16.2), "y", 38), X, 0, 0))
    return metres(t)


def suitcase():
    t = cm("gear_suitcase_a", 50, .3)
    t.add(m.box(-22, 22, 5, 66, -13, 13, "orange", bevel=3.4))
    for i in range(5):
        x = -14 + 7 * i
        t.add(m.box(x - 1, x + 1, 9, 62, -13.7, 13.7, "brick_light", bevel=.4))
    t.add(m.box(-22.4, 22.4, 4.6, 66.4, -.8, .8, "charcoal", bevel=.3))
    for x in (-18, 18):
        for z in (-9, 9):
            t.add(m.lathe([(0, -1.4), (2.6, -1.4), (2.6, 1.4), (0, 1.4)], 9, "rubber", at=(x, 2.6, z), axis="x"), m.box(x - 1.8, x + 1.8, 3, 6, z - 1.8, z + 1.8, "charcoal"))
    for x in (-8, 8):
        t.add(m.tube((x, 64, -9), (x, 98, -9), .8, "steel", segments=7))
    t.add(m.box(-10, 10, 97, 100, -10.6, -7.4, "charcoal", bevel=.8), m.path_tube([(-7, 66, 3), (-6, 69, 3), (6, 69, 3), (7, 66, 3)], 1, "charcoal", sides=7, up=(0, 0, 1)))
    return metres(t)


def checked_bag():
    """The big woven bag with a plain check of our own, and a zip."""
    t = cm("gear_bag_checked_a", 45, .3)
    n = 56
    def ring(w, d, y, r=5.0):                                 # corners at even steps along a rounded oblong
        r = min(r, w - .1, d - .1)
        legs = [(2 * (w - r), lambda q: (-w + r + q, d)), (math.pi / 2 * r, lambda q: (w - r + r * math.sin(q / r), d - r + r * math.cos(q / r))), (2 * (d - r), lambda q: (w, d - r - q)), (math.pi / 2 * r, lambda q: (w - r + r * math.cos(q / r), -d + r - r * math.sin(q / r)))]
        half = sum(q for q, _ in legs)
        out = []
        for i in range(n):
            q, s = half * 2 * i / n, 1
            if q >= half:
                q, s = q - half, -1
            for size, f in legs:
                if q <= size:
                    x, z = f(q)
                    break
                q -= size
            out.append((s * x, y, s * z))
        return out
    prof = [(27.4, 11.4, 0), (29, 13.2, 1.2), (29.6, 14, 4), (29.9, 14.6, 7), (30, 14.9, 10), (30, 15, 13), (29.8, 14.9, 16), (29.6, 14.6, 19), (29.3, 14.2, 22), (29, 13.6, 25), (28.7, 12.8, 28), (28.5, 11.8, 31), (28.2, 9.8, 34), (27.8, 6.8, 36.6), (27.4, 3.4, 38.2), (27, 1.2, 38.8)]
    def check(i, k, _):
        a, b = k % 4, i % 4
        return "navy" if a == 1 and b == 2 else "blue" if a == 1 else "red" if b == 2 else "maroon" if a == 3 and b == 0 else "sign_white"
    t.add(loft([ring(*p) if p[1] > 9 else [(x * p[0] / 28.2, p[2], z * p[1] / 9.8) for x, _, z in ring(28.2, 9.8, 0)] for p in prof], "sign_white", check, low="blue", high="charcoal"))
    t.add(m.box(-26.6, 26.6, 38.4, 39.6, -.9, .9, "charcoal"), m.box(21, 25.6, 39.2, 40.2, -.6, .6, "steel"))
    side = lambda y: float(np.interp(y, [p[2] for p in prof[:12]] + [40, 53], [p[1] for p in prof[:12]] + [11.4, 8]))
    for s in (1, -1):                                         # two carrying straps, sewn on
        t.add(ribbon([(-12, 0), (-12, 2.4), (-12, 7), (-12, 13), (-12, 19), (-12, 24), (-10.6, 34), (-6.6, 38.6), (0, 40), (6.6, 38.6), (10.6, 34), (12, 24), (12, 19), (12, 13), (12, 7), (12, 2.4), (12, 0)], 1.6, -.3, .3, "blue", lambda p, h, y: (p, 12 + h, s * (side(12 + h) + (.25 if h > 1 else -.5) + y)), smooth=True))
        for x in (-12, 12):
            t.add(m.box(x - 2, x + 2, 11.6, 14.8, *sorted((s * 14.4, s * 16.0)), "navy", bevel=.3))
    return metres(t)


def umbrella():
    t = cm("gear_umbrella_a", 45, .3)
    part, fs = m.new_part(), []
    rim = [(52 * math.sin(math.tau * i / 16) * (1 if i % 2 == 0 else .90), 74 - (0 if i % 2 == 0 else -1.6), 52 * math.cos(math.tau * i / 16) * (1 if i % 2 == 0 else .90)) for i in range(16)]
    mid = [(32 * math.sin(math.tau * i / 16) * (1 if i % 2 == 0 else .95), 87 - (0 if i % 2 == 0 else .6), 32 * math.cos(math.tau * i / 16) * (1 if i % 2 == 0 else .95)) for i in range(16)]
    top, low = (0, 95, 0), (0, 93.6, 0)
    d = lambda p: (p[0] * .985, p[1] - 1.4, p[2] * .985)
    for i in range(16):
        k = (i + 1) % 16
        sw = ("red", "yellow")[(i // 2) % 2]
        for q, c in (([mid[i], mid[k], top], sw), ([rim[i], rim[k], mid[k], mid[i]], sw), ([d(mid[k]), d(mid[i]), low], sw), ([d(rim[k]), d(rim[i]), d(mid[i]), d(mid[k])], sw), ([rim[k], rim[i], d(rim[i]), d(rim[k])], sw)):
            fs.append(m.Face(q, c, 0.0, "main", False, part))
    t.add(m.outward(fs), m.tube((0, 8, 0), (0, 100, 0), .8, "steel", segments=8), tube([(0, 14, 0), (0, 5, 0), (0, 1.4, 4), (0, 5, 8), (0, 8, 8)], [1.3, 1.4, 1.5, 1.5, 1.2], "wood", 9))
    for i in range(8):
        a = math.tau * i / 8
        t.add(m.tube((0, 72, 0), (30 * math.sin(a), 85.4, 30 * math.cos(a)), .3, "galv", segments=4))
    for faces in t.nodes.values():                            # it lies open on the ground
        m.rotate(faces, "x", 58)
    return metres(t)


def generator():
    t = cm("gear_generator_a", 45, .3)
    pipe = lambda a, b, r=1.5: t.add(m.tube(a, b, r, "black", segments=8, exact=True))
    for z in (-21, 21):                                       # the frame
        t.add(m.path_tube([(-31, 20, z), (-31, 56, z), (29, 56, z), (29, 2.6, z), (-31, 2.6, z), (-31, 19, z)], 1.6, "black", sides=8, up=(0, 0, 1)))
        t.add(m.tube((-31, 17, z), (-31, 22, z), 1.95, "black", segments=10, exact=True))
    for x in (-28, 26):
        pipe((x, 56, -21), (x, 56, 21)), pipe((x, 2.6, -21), (x, 2.6, 21))
    for x in (-20, 17):                                       # the engine stands on two cross bars, the tank hangs on two more
        pipe((x, 4.2, -21), (x, 4.2, 21)), pipe((x, 37, -21), (x, 37, 21), 1.1)
        for z in (-21, 21):
            t.add(m.box(x - 1.2, x + 1.2, 36, 56, z - .5, z + .5, "black"))
        for z in (-11, 11):
            t.add(m.lathe([(0, 4.6), (2.4, 4.6), (2.4, 9), (0, 9)], 10, "rubber", exact=True, at=(x, 0, z)))
    for x in (-27, 25):
        for z in (-20, 20):
            t.add(m.lathe([(0, 0), (2.6, 0), (2.2, 3), (0, 3)], 10, "rubber", exact=True, at=(x, 0, z)))
    t.add(loft([egg(24, 15, 37.4, 0, 5, 28), egg(26, 17.6, 40, 0, 5, 28), egg(26, 17.6, 48, 0, 5, 28), egg(22, 14, 52.6, 0, 4, 28), egg(12, 7, 53.6, 0, 3, 28)], "red"))
    t.add(m.lathe([(0, 53), (4.2, 53), (4.2, 55.4), (3.4, 56), (0, 56)], 14, "black", exact=True, at=(10, 0, 0)))
    # the engine: crank case, finned cylinder, starter with its cord, exhaust; behind it the round generator
    t.add(m.box(-25, -4, 8, 25, -12, 12, "charcoal", bevel=1.6), m.box(-21, -7, 24, 36, -9, 9, "galv_dark"))
    for i in range(5):
        t.add(m.box(-22.4, -5.6, 25 + 2.3 * i, 26.1 + 2.3 * i, -10.6, 10.6, "galv"))
    t.add(m.lathe([(0, -29.6), (3, -29.6), (8.4, -29), (10.4, -27.4), (10.4, -24), (0, -24)], 16, "red", exact=True, at=(0, 17.4, 0), axis="x"))
    t.add(m.lathe([(0, -30.4), (3.4, -30.4), (3.4, -29), (0, -29)], 10, "black", at=(0, 17.4, 0), axis="x"), m.tube((-27.4, 25.6, 0), (-27.4, 31, 5), .35, "sign_white", segments=5), m.tube((-27.4, 31, 1.6), (-27.4, 31, 8.4), 1.1, "black", segments=8, exact=True))
    t.add(m.lathe([(0, -4.6), (11.6, -4.6), (12, -3), (12, 14), (10.4, 17), (4, 18.4), (0, 18.4)], 16, "galv", exact=True, at=(0, 18, 0), axis="x"))
    # Slots in the starter cover, with a matching pattern on the alternator.
    slots = []
    for i in range(12):
        a = math.tau * i / 12
        slots.append(("charcoal", [[(r * math.sin(a) + w * math.cos(a), r * math.cos(a) - w * math.sin(a))
                                    for r, w in ((4.7, -.7), (8.4, -.7), (8.4, .7), (4.7, .7))]]))
    t.add(m.move(m.prism(m.ngon(0, 0, 9, 16), -29.9, -28, "red", axis="x", paint_lo=dict(regions=slots)), dy=17.4),
          m.move(m.prism(m.ngon(0, 0, 9, 16), 16.4, 18.5, "galv", axis="x", paint_hi=dict(regions=slots)), dy=18))
    t.add(m.path_tube([(-14, 29, -8), (-14, 29, -13), (-9, 29, -15), (-3, 29, -15)], 1.3, "steel", sides=8), m.lathe([(0, -4), (3.6, -4), (4.4, -3), (4.4, 12), (3.6, 13), (0, 13)], 12, "steel", exact=True, at=(0, 29, -15), axis="x"), m.tube((12, 29, -15), (17, 29, -15), 1.1, "charcoal", segments=8, exact=True))
    t.add(m.path_tube([(-14, 28, 8), (-14, 28, 14), (-14, 28, 15)], 1.6, "charcoal", sides=8), m.box(-20, -8, 23.4, 33.4, 13.6, 18.6, "black", bevel=1.2))
    # the front plate: two plugs, a switch, a lamp
    t.add(m.box(-3, 24, 12, 34, 11, 18, "sign_white", bevel=.7), m.box(20, 22, 6, 13, 12, 14, "black"), m.box(-1, 1, 6, 13, 12, 14, "black"))
    for x in (4.4, 14.4):
        t.add(m.box(x - 3.8, x + 3.8, 14.4, 22, 17.6, 18.8, "blue", bevel=.4))
        for a, b in ((0, 1.6), (-1.6, -1.2), (1.6, -1.2)):
            t.add(m.lathe([(0, 0), (.75, 0), (.75, 1.6), (0, 1.6)], 5, "black", at=(x + a, 18.2 + b, 17.9), axis="z", smooth=False))
    t.add(m.box(3, 7, 25.4, 30.6, 17.6, 19.4, "lamp_red", bevel=.4), disc(14.4, 28, 17.6, 2.6, 1.2, "charcoal", "z", 12), m.box(14.1, 14.7, 28, 30.2, 18.6, 19.6, "sign_white"))
    # Fuel tap, hose to the carburettor and ribs on the air cleaner.
    t.add(m.tube((-10, 40, 13), (-10, 34, 13), 1.6, "steel", segments=8),
          m.path_tube([(-10, 35, 13), (-5, 33, 15), (-5, 22, 15), (-10, 20, 15), (-13, 25, 15)],
                      .65, "rubber", sides=6))
    for i in range(4):
        t.add(m.box(-18, -10, 25 + i * 2, 25.9 + i * 2, 18, 19.4, "charcoal"))
    for z in (-9, 9):
        for y in (12, 16, 20, 24):
            t.add(m.box(-3, 14, y, y + .8, z - 4, z + 4, "galv_dark"))
    for x in (4.4, 14.4):
        t.add(m.box(x - 4, x + 4, 21.6, 23, 17, 20, "navy"))
    return metres(t)


def inverter():
    t = cm("gear_inverter_battery_a", 45, .4)
    t.add(m.box(-60, 60, 0, 190, -6, -2, "cream"))
    t.add(m.box(-22, 22, 118, 172, -3, 12, "sign_white", bevel=1.8), m.box(-10, 10, 150, 162, 11, 13, "black", bevel=.4), m.box(-7, 7, 153, 159, 12.6, 13.6, "lamp_green"), m.box(-20, 20, 122, 126, 11.4, 12.8, "steel"))
    for i in range(3):
        t.add(disc(-8 + 8 * i, 142, 11.6, 1.5, 1.4, ("lamp_green", "lamp_amber", "steel")[i], "z", 10))
    t.add(m.box(-28, 28, 22, 82, -3, 16, "charcoal", bevel=2), m.box(-20, 20, 34, 38, 15.4, 16.8, "lamp_green"), m.box(-20, -4, 60, 72, 15.4, 16.6, "steel"))
    t.add(m.box(32, 52, 100, 130, -3, 7, "steel", bevel=.8), m.box(35, 49, 104, 126, 6.4, 7.8, "sign_white"))
    for i in range(4):
        t.add(m.box(36.6 + 3 * i, 38.6 + 3 * i, 112, 118, 7.4, 9.6, "black"))
    for p, sw in (([(-8, 119, 6), (-8, 100, 6), (-8, 80, 6)], "red"), ([(4, 119, 6), (4, 100, 6), (4, 80, 6)], "black"), ([(20, 136, 4), (30, 136, 4), (42, 136, 3), (42, 128, 3)], "sign_white"), ([(0, 171, 4), (0, 180, 4), (0, 190, 4)], "charcoal")):
        t.add(m.path_tube(p, 1.3, sw, sides=7))
    return metres(t)


def solar_panel():
    t = cm("gear_solar_panel_a", 40, .4)
    panel = m.box(-57, 57, 0, 170, -2, 2, "galv") + m.box(-54.6, 54.6, 2.4, 167.6, 1.6, 2.6, "navy")
    for i in range(1, 6):
        panel += m.box(-54.4 + 18.13 * i - .5, -54.4 + 18.13 * i + .5, 2.6, 167.4, 2.3, 3.0, "sky")
    for i in range(1, 9):
        panel += m.box(-54.4, 54.4, 2.4 + 18.3 * i - .35, 2.4 + 18.3 * i + .35, 2.2, 2.85, "sky")
    t.add(m.move(m.rotate(panel, "x", -58), 0, 8, 44))
    for x in (-44, 44):
        t.add(m.tube((x, 2, 44), (x, 2, -100), 1.8, "steel", segments=8), m.tube((x, 2, -92), (x, 88, -86), 1.8, "steel", segments=8), m.tube((x, 2, -30), (x, 48, -26), 1.8, "steel", segments=8), m.tube((x, 2, 44), (x, 10, 44), 1.8, "steel", segments=8))
    return metres(t)


def candles():
    t = cm("gear_candles_a", 60)
    for x, z, h in ((-5, 0, 13), (6, 3, 8), (2, -7, 17)):
        t.add(m.lathe([(0, 0), (3.6, 0), (4.8, 1.0), (4.4, 1.3), (3.2, .7), (0, .7)], 14, "steel", at=(x, 0, z)), m.lathe([(0, .5), (2.5, .5), (2.2, 1.1), (1.7, 1.5), (0, 1.5)], 12, "sign_white", at=(x, 0, z)))
        f = Flesh()
        f.tube([(x, 2.6, z), (x, h * .5 + 1, z), (x, h, z)], [1.7, 1.6, 1.6], 1)
        for i in range(4):
            a = i * 1.7 + x
            f.tube([(x + 1.3 * math.cos(a), h - .4, z + 1.3 * math.sin(a)), (x + 1.75 * math.cos(a), h - 2 - i, z + 1.75 * math.sin(a))], [.6, .5], .5)
        t.add(f.skin("sign_white", [], cell=.45, faces=360), m.tube((x, h, z), (x + .1, h + 1.9, z), .2, "black", segments=5))
        t.add(m.lathe([(0, 0), (.7, .8), (.75, 1.5), (.4, 2.8), (0, 4.2)], 9, "lamp_amber", at=(x + .1, h + 1.4, z)))
    # a matchbox, its drawer half open with the matches in it, and a used match
    box = m.box(-2.8, 2.8, 0, 1.7, -1.9, 1.9, "red") + m.box(-2.2, 2.2, 1.5, 1.98, -1.4, 1.4, "yellow") + m.prism([(0, -1.0), (1.4, 0), (0, 1.0), (-1.4, 0)], 1.8, 2.25, "red", axis="y")
    for s in (1, -1):
        box += m.box(-2.5, 2.5, .3, 1.4, *sorted((s * 1.8, s * 2.16)), "charcoal")
    box += m.box(2.8, 5, .03, .66, -1.65, 1.65, "sand") + m.box(4.7, 5, .03, 1.5, -1.65, 1.65, "sand")
    for s in (1, -1):
        box += m.box(2.8, 5, .03, 1.5, *sorted((s * 1.4, s * 1.65)), "sand")
    for i in range(4):
        z = -1.0 + .67 * i
        box += m.box(1, 4.1, .62, .96, z - .16, z + .16, "bread") + m.box(3.9, 4.5, .36, 1.22, z - .24, z + .24, "red")
    t.add(m.move(m.rotate(box, "y", -24), 8.6, 0, -5.6))
    t.add(m.tube((9, .25, 8.4), (13.4, .25, 9.2), .25, "wood", segments=5), m.blob((13.6, .42, 9.24), (.5, .42, .42), "black", smooth=True))
    return metres(t)


def torch():
    t = cm("gear_rechargeable_lamp_a", 50)                    # the lamp for when the lights are off
    t.add(m.box(-7, 7, 0, 5, -5, 5, "charcoal", bevel=1.2), m.lathe([(0, 4.6), (4.7, 4.6), (4.7, 22), (0, 22)], 14, "galv"), m.lathe([(0, 21.6), (6.3, 21.6), (6.2, 23.4), (5, 25), (0, 25.4)], 14, "charcoal"))
    t.add(m.lathe([(0, 4.6), (6, 4.6), (5.6, 6), (0, 6)], 14, "charcoal"))
    for i in range(8):                                        # the light strips stand round a bright metal core
        t.add(m.rotate(m.box(-1.25, 1.25, 6.6, 21, 4, 5.25, "lamp_white", bevel=.25), "y", 45 * i))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        t.add(m.tube((5.9 * math.cos(a), 5, 5.9 * math.sin(a)), (5.9 * math.cos(a), 22.4, 5.9 * math.sin(a)), .5, "charcoal", segments=6))
    t.add(m.path_tube([(-6.6, 23.2, 0), (-6.6, 30.6, 0), (-3.4, 34, 0), (3.4, 34, 0), (6.6, 30.6, 0), (6.6, 23.2, 0)], .8, "yellow", sides=8, up=(0, 0, 1)))
    for s in (1, -1):                                         # the handle turns on two pins
        t.add(m.lathe([(0, min(s * 5.4, s * 7.5)), (1.5, min(s * 5.4, s * 7.5)), (1.5, max(s * 5.4, s * 7.5)), (0, max(s * 5.4, s * 7.5))], 12, "charcoal", at=(0, 23.2, 0), axis="x"))
    t.add(disc(0, 2.4, 4.6, 1.3, 1.0, "lamp_green", "z", 10), disc(-4, 2.4, 4.6, .6, .8, "lamp_red", "z", 8))
    t.add(m.box(-2, 2, 1.2, 3.8, -5.6, -4.8, "black", bevel=.2), m.box(-.7, .7, 1.8, 3.2, -5.9, -5.4, "steel"))
    return metres(t)


def toolbox():
    """An open carrying box; the tools lie in it."""
    t = cm("gear_toolbox_a", 45, .3)
    rect = lambda w, d: [(-w, -d), (w, -d), (w, d), (-w, d)]
    t.add(m.box(-24, 24, 0, 10, -11, 11, "red", bevel=.8), _holed(rect(23.4, 10.4), rect(22.4, 9.4), 9, 17, "red"), _holed(rect(24.8, 11.8), rect(22.4, 9.4), 16.4, 18, "maroon"), m.box(-23, 23, 9.6, 10.6, -10, 10, "charcoal"))
    for x in (-23.4, 23.4):
        t.add(m.prism([(-9.6, 17.4), (9.6, 17.4), (2.8, 31.5), (-2.8, 31.5)], x - .7, x + .7, "red", axis="x", bevel=.2))
        t.add(disc(x - 1.2, 28.6, 0, 2.2, 2.4, "steel", "x", 10))
    t.add(m.tube((-24, 28.6, 0), (24, 28.6, 0), 1.5, "wood", segments=10))
    t.add(m.box(-17, 17, 5, 11.4, 10.6, 11.6, "maroon", bevel=.2))
    t.add(_lay(_hammer(), -17, 14.6, -4, 4), _lay(_driver("yellow"), -14, 13.4, 3.4, 8), _lay(_driver("blue"), 19, 13.4, 7.2, 176), _lay(_spanner(), -20, 13.6, 7.4, 2), _lay(_pliers(), 8, 14.6, -1.2, -10))
    t.add(m.box(-22, 22, 10.4, 13.6, -9.6, 9.6, "charcoal"), m.box(14.4, 21, 13.4, 19.6, -8.8, -4.4, "yellow", bevel=1), m.box(13.6, 15, 13.6, 14.4, -7.4, -5.6, "steel"))
    return metres(t)


def ladder():
    t = cm("gear_ladder_a", 40, .3)
    for s, sw in ((1, "yellow"), (-1, "galv")):
        for x in (-1, 1):
            t.add(_beam((x * 24, 0, s * 42), (x * 17, 178, s * 3), 3.4, 1.6, sw))
    for i in range(6):
        q = (i + .8) / 6.6
        w = 24 - 7 * q
        z = 42 - 39 * q
        t.add(m.box(-w, w, 178 * q - 1.2, 178 * q + 1.2, z - 4, z + 4, "yellow", bevel=.4), m.tube((-w, 178 * q, -z), (w, 178 * q, -z), 1, "galv", segments=7))
    t.add(m.box(-18.4, 18.4, 177, 181, -8, 8, "charcoal", bevel=.8))
    for x in (-21.4, 21.4):
        t.add(m.tube((x, 80, 24), (x, 78, -24), .7, "steel", segments=6))
    return metres(t)


def _beam(a, b, wide, thick, sw):
    """A flat beam between two points."""
    d = m.norm(m.sub(b, a))
    u = (1.0, 0.0, 0.0)
    u = m.sub(u, m.mul(d, m.dot(u, d)))
    u = m.norm(u) if any(u) else (0.0, 0.0, 1.0)          # along x there is no "x across it": use z, or the beam is flat
    v = m.cross(d, u)
    ring = lambda p: [m.add(p, m.add(m.mul(u, x * thick), m.mul(v, z * wide))) for x, z in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
    r0, r1, part = ring(a), ring(b), m.new_part()
    fs = [r0[::-1], r1] + [[r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]] for i in range(4)]
    return m.outward([m.Face(q, sw, 0.0, "main", False, part) for q in fs])


def hand_tools():
    t = cm("gear_hand_tools_a", 45)                           # hammer, saw, spanner, screwdriver on a board
    t.add(m.box(-34, 34, 0, 1.6, -20, 20, "wood_dark", bevel=.4))
    t.add(_lay(_hammer(), -26, 1.55, -9.6, -86))
    # the saw: a tapering blade with real teeth, a wooden grip with a hole for the fingers
    back, tooth = [(-10, -3), (17, 1.6)], []
    for i in range(26):
        x = 17 - 26 * i / 25
        tooth.append((x - (0 if i % 2 else .7), 4.2 + 2.2 * i / 25 + (0 if i % 2 else 1.3)))
    grip = [(-9, -4.4), (-9.6, 1), (-8.4, 5), (-9, 7.6), (-13, 8.2), (-17, 7.4), (-19.6, 8.8), (-20.6, 6.6), (-19, 3), (-19.4, -1), (-21, -4), (-18.4, -5.2), (-14, -4.4)]
    saw = m.prism(back + tooth, .5, 1.0, "galv", axis="y") + _holed(grip, _around(grip, -14.4, 1.6, 3.0), 0, 2.2, "orange")
    for z in (-2, 4.4):
        saw += m.lathe([(0, 0), (.7, 0), (.7, 2.5), (0, 2.5)], 8, "steel", at=(-10.6, 0, z))
    t.add(m.move(m.rotate(saw, "y", 58), -1, 1.55, -1))
    t.add(_lay(_spanner(), 17.6, 1.55, 12.6, 88), _lay(_driver("yellow"), 28.6, 1.5, 12, 93))
    return metres(t)


def drill():
    t = cm("gear_drill_a", 52, .1)
    # Rubber end cap, vented motor shell and torque collar.
    def turn(profile, sw, n=20):
        t.add(m.lathe(profile, n, sw, at=(0, 21, 0), axis="z", exact=True))

    turn([(0, -10), (3, -10), (3.8, -9), (3.8, -7), (0, -7)], "rubber")
    turn([(0, -8), (3.8, -8), (4.2, -7.4), (4.2, 1.5), (3.9, 4), (0, 4)], "jac_deep")
    turn([(0, 3.8), (3.65, 3.8), (3.65, 7.3), (3, 7.7), (0, 7.7)], "rubber")
    turn([(3.4, 4.1), (3.9, 4.1), (3.9, 4.7), (3.4, 4.7)], "charcoal")
    turn([(0, 7.5), (2.45, 7.5), (2.6, 8.1), (2.6, 11.6), (1.7, 13), (0, 13)], "charcoal")
    turn([(0, 12.7), (1.65, 12.7), (1.1, 13.9), (.43, 13.9), (.43, 21.6), (0, 22)], "steel", 12)
    for i in range(12):
        ribs = m.box(-.32, .32, 3.4, 3.92, 5.1, 7, "charcoal")
        ribs += m.box(-.2, .2, 2.4, 2.8, 8.3, 11.2, "black")
        t.add(m.move(m.rotate(ribs, "z", 30*i), dy=21))
    for s in (-1, 1):
        for z in (-6.6, -5.4, -4.2, -3):
            t.add(m.rotate(m.box(*sorted((3.7*s, 4.32*s)), 19.5, 22.5, z, z+.53, "black"),
                           "x", 16, (0, 21, z)))
    t.add(m.prism([(-4, 19), (3, 19), (1, 5), (-5.4, 5)], -2.1, 2.1, "charcoal", axis="x", bevel=.7),
          m.prism([(-3.6, 18), (-.5, 18), (-2.6, 6), (-5, 6)], -2.24, 2.24, "charcoal", axis="x", bevel=.37),
          m.box(-1.45, 1.45, 13.4, 17.5, 1.5, 4.4, "charcoal", bevel=.46),
          m.box(-2.7, 2.7, 15.9, 17.3, -.6, 1.3, "black", .32))
    t.add(m.box(-3.8, 3.8, 0, 5, -8.4, 4.4, "charcoal", bevel=.9),
          m.box(-3.45, 3.45, 4.6, 6.6, -7.9, 4, "jac_deep", .5),
          m.box(-1.8, 1.8, 2, 4.5, 4, 4.9, "charcoal", .4))
    for z in (-6, -4.5, -3, -1.5):
        t.add(m.box(-3.96, 3.96, 1.25, 3.8, z, z+.64, "rubber"))
    return metres(t)


def paint_tins():
    t = cm("gear_paint_tins_a", 60)
    for x, z, sw in ((-11, 0, "teal"), (12, -3, "yellow")):
        t.add(m.lathe([(0, 0), (9, 0), (9, 18), (9.5, 18.4), (9.5, 19.4), (8.4, 19.4), (8.2, 16), (0, 16)], 14, "steel", at=(x, 0, z), colours=["steel"] * 6 + [sw]), m.lathe([(8.8, 4), (9.3, 4), (9.3, 13), (8.8, 13)], 14, sw, at=(x, 0, z)))
        t.add(m.path_tube([(x + 9.4 * math.cos(q), 16 - 9 * math.sin(q) * .6, z + 9.9 * math.sin(q)) for q in (math.pi * i / 8 for i in range(9))], .3, "galv", sides=4), *[disc(x + s * 9.2 - .5, 16, z, .9, 1, "galv", "x", 8) for s in (1, -1)])
    roll = m.tube((-7, 0, 0), (7, 0, 0), 2.6, "teal", segments=12) + m.path_tube([(6, 0, 0), (9, 0, 0), (9, -.2, 7), (0, -.6, 9), (0, -.8, 13)], .45, "steel", sides=6) + m.tube((0, -.8, 12), (0, -1.3, 24), 1.4, "red", segments=10)
    t.add(m.move(m.rotate(roll, "y", 24), -2, 2.65, 16))
    return metres(t)


def padlock():
    t = cm("gear_padlock_chain_a", 60)
    count = 13
    # the chain lies in a loop that both ends of the lock's shackle close
    loop = []
    for i in range(721):
        a = math.radians(18 + 324 * i / 720)
        loop.append((10.6 * math.sin(a) * (1 - .10 * math.cos(a)), 8.6 * math.cos(a) - 5.2))
    along = [0.0]
    for a, b in zip(loop, loop[1:]):
        along.append(along[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    pitch = along[-1] / count
    for i in range(count):
        k = min(range(len(loop)), key=lambda j: abs(along[j] - (i + .5) * pitch))
        (ax, az), (bx, bz) = loop[max(0, k - 20)], loop[min(720, k + 20)]
        near = min(i, count - 1 - i)
        tilt = (90, 0)[i % 2] - 45 * min(1.0, near / 3)
        t.add(_link(loop[k][0], 1.95 - .25 * min(1.0, near / 3), loop[k][1], math.degrees(math.atan2(-(bz - az), bx - ax)), tilt, long=(pitch - 1.6) / 2, r=1.3))
    lock = m.box(-3.6, 3.6, .1, 3.9, 5.4, 11.8, "lamp_amber", bevel=.7) + m.path_tube([(-2.3, 1.95, 6), (-2.3, 1.95, 3.4), (-1.5, 1.95, 1.9), (0, 1.95, 1.3), (1.5, 1.95, 1.9), (2.3, 1.95, 3.4), (2.3, 1.95, 6)], .62, "steel", sides=8)
    lock += m.box(-2.4, 2.4, 3.8, 4.05, 7, 10.2, "ochre") + m.lathe([(0, 11.6), (1.1, 11.6), (1.1, 12.1), (0, 12.1)], 10, "steel", at=(0, 2, 0), axis="z") + m.box(-.18, .18, 1.3, 2.7, 12, 12.3, "black")
    t.add(lock)
    for i, turn in enumerate((40, 76)):                       # two keys on a ring
        key = _oval(0, .02 + .5 * i, 0, 1.5, 1.4, .6, .5, .42, "steel", 12) + m.prism([(-.42, 1.2), (.42, 1.2), (.42, 2.4), (.9, 2.7), (.42, 3.1), (.95, 3.5), (.42, 3.9), (.7, 4.3), (.2, 4.9), (-.42, 4.7)], .04 + .5 * i, .42 + .5 * i, "steel", axis="y")
        t.add(m.move(m.rotate(m.move(key, 0, 0, 1.3), "y", turn), 7.4, 0, 9.4))
    t.add(_ring(7.4, .72, 9.4, 1.1, .2, "galv_dark", "y", 16, 5))
    return metres(t)


def takkies():
    t = cm("gear_takkies_a", 50, .2)
    n = 28
    rows = [foot(4.3, 13.6, -13.0, 2.0), foot(4.7, 14.2, -13.4, 3.0), foot(4.6, 13.3, -13.4, (5.0, 4.6, 5)), foot(4.3, 10.4, -13.2, (6.4, 5.8, 7)), foot(4.0, 7.2, -13, (7.4, 7.0, 9)),
            foot(3.7, 4.4, -12.9, (8.5, 8.0, 10.4)), foot(3.4, 2.0, -12.8, (9.7, 8.8, 12.2)), foot(3.0, 1.3, -12.2, (9.5, 8.6, 11.9)), foot(2.8, .4, -11.9, (6, 6, 6))]
    def paint(i, k, _):
        k = min(k, n - 1 - k) if k > n // 2 else k            # both sides the same
        if i >= 6:
            return "cream" if i == 6 else "interior"
        return "sign_white" if (i < 3 and k < 4) or (i < 6 and k >= n // 2 - 1) else None
    faces = loft(rows, "teal", paint, high="interior")

    def on(r, a, lift=.25):                                   # a spot on the upper: r rings from the sole, a corners from the toe
        i, k = min(int(r), 6), math.floor(a)
        u, v = r - i, a - k
        q = [rows[i + p][(k + s) % n] for p in (0, 1) for s in (0, 1)]
        x, y, z = (sum(c * w for c, w in zip(col, ((1 - u) * (1 - v), (1 - u) * v, u * (1 - v), u * v))) for col in zip(*q))
        return x, y + lift, z + lift * .6

    edge = [foot(w, f, b, y) for w, f, b, y in ((4.9, 14.4, -13.8, 0), (5.2, 14.9, -14.2, .5), (5.2, 14.9, -14.2, 1.1), (5.2, 14.9, -14.2, 1.6), (5.2, 14.9, -14.2, 2.6), (4.9, 14.6, -13.9, 3.0))]
    faces += loft(edge, "sign_white", lambda i, k, _: "navy" if i == 2 else None)
    faces += tube([(0, 6.8, 4.9), (0, 8.7, 2.3), (0, 10.1, .4), (0, 11.0, -1.2), (0, 11.5, -2.5)], [(1.8, .4), (2.1, .45), (2.4, .45), (2.4, .4), (1.7, .3)], "sky", 10, 3, helper=(0, 0, -1))
    for i in range(5):                                        # laces, lying on the shoe from hole to hole
        r = 3.25 + .62 * i
        w = 2.4 + .55 * i
        faces += m.path_tube([on(r, -w, .1), on(r + .1, -w * .5, .5), on(r + .15, 0, .62), on(r + .1, w * .5, .5), on(r, w, .1)], .32, "sign_white", sides=4)
    x, y, z = on(5.9, 0, .7)
    for s in (1, -1):                                         # the bow
        faces += m.path_tube([(x, y, z), (x + s * 1.6, y + .5, z + .9), (x + s * 3.4, y - .2, z + 1.2), (x + s * 3.9, y - .6, z + 2.2), (x + s * 3.1, y - .6, z + 3.0), (x + s * 1.4, y + .1, z + 2.0), (x, y, z + .3)], .28, "sign_white", sides=4)
    t.add(m.move(m.copy(faces), 5.8, 0, 0), m.move(m.rotate(m.mirror_x(faces), "y", -13), -5.8, 0, -2))
    return metres(t)


def gumboots():
    t = cm("gear_gumboots_a", 55, .3)
    n = 24
    f = lambda *a: foot(*a, n=n)
    rows = [f(4.6, 15.6, -10.8, 1.8), f(5.1, 16.7, -11.2, 3.0), f(5.2, 16.9, -11.3, (5.2, 5.0, 5)), f(5.0, 14.6, -11.2, (7.6, 7.0, 7)), f(4.8, 9.6, -11, (9.4, 9.2, 9.2)), f(4.5, 2.6, -10.9, (12.4, 12.4, 12.4)),
            f(4.5, .6, -11.2, 17), f(5.0, .9, -12.2, 25), f(5.7, 1.5, -13.2, 33.4), f(6.2, 1.9, -13.7, 33.8), f(6.4, 2.2, -13.9, 38.6), f(6.2, 2.0, -13.7, 39.4), f(5.5, 1.3, -13.0, 39.4), f(5.1, .7, -12.5, 34), f(4.2, 0, -10.8, 14)]
    b = loft(rows, "tank_green", lambda i, k, _: "ochre" if i == 0 else "tank_rib" if 8 <= i <= 11 else "black" if i > 11 else None, low="ochre", high="black")
    b += loft([f(4.9, 16.4, -11.2, 1.0), f(5.4, 17.0, -11.8, 1.4), f(5.4, 17.0, -11.8, 2.4), f(5.0, 16.4, -11.3, 2.8)], "ochre")
    b += loft([f(4.7, 16.2, .4, 0), f(5.0, 16.6, .2, .5), f(5.0, 16.6, 0, 1.3)], "ochre") + loft([egg(3.7, 4.2, 0, -7.2, 2.3, n), egg(3.9, 4.5, .4, -7.2, 2.3, n), egg(3.9, 4.5, 1.3, -7.2, 2.3, n)], "ochre")
    t.add(m.move(m.copy(b), 7.2, 0, -1), m.move(m.rotate(m.mirror_x(b), "y", -15), -7, 0, -1))
    return metres(t)


def blanket_pile():
    """Four folded blankets; bands and saw teeth of our own drawing."""
    t = cm("gear_blankets_folded_a", 50, .3)
    y = 0.0
    for i, (sw, band, tooth) in enumerate((("teal", "yellow", "cream"), ("maroon", "cream", "ochre"), ("ochre", "navy", "cream"), ("sky", "sign_white", "navy"))):
        w, d, h = 26.8 - i * .7, 19 - (i % 2) * .8, 6.9
        line = [(d - 2, 0), (d - .3, .7), (d, 1.8), (d - 1.3, h / 2), (d, h - 1.8), (d - .3, h - .7), (d - 2, h), (d * .5, h), (0, h), (-d * .5, h), (-d + 1.6, h), (-d, h - 1.6), (-d + 1.4, h / 2), (-d, 1.6), (-d + 1.6, 0), (0, 0)]
        xs = [-1, -.97, -.8, -.73, -.6, -.47, -.4, -.12, 0, .12, .4, .47, .6, .73, .8, .97, 1]
        what = {2: band, 4: "teeth", 5: band, 10: band, 11: "teeth", 13: band}
        rows = [[(x * w, 3.45 + (q - 3.45) * (.86 if abs(x) == 1 else 1) + .25 * math.sin(3 * x + i), z * (.97 if abs(x) == 1 else 1)) for z, q in line] for x in xs]
        def paint(a, k, half):
            c = what.get(a)
            return (tooth if (half + k) % 2 else band) if c == "teeth" else c
        t.add(m.move(m.rotate(loft(rows, sw, paint), "y", (0, 1.6, -1.2, 2)[i]), (0, .4, -.5, .2)[i], y, 0))
        y += 6.6
    return metres(t)


def pots_pans():
    t = cm("gear_pots_pans_a", 60)
    t.add(m.lathe([(0, 0), (12, 0), (12.6, 1), (12.6, 14), (11.6, 14), (11.4, 2), (0, 2)], 14, "steel", at=(-12, 0, 0)), m.lathe([(0, 0), (13, 0), (12.4, 1.8), (4, 3.6), (0, 3.8)], 14, "galv", at=(-12, 14, 0)), m.blob((-12, 19, 0), (1.9, 1.5, 1.9), "black", smooth=True))
    for s in (-1, 1):
        t.add(m.path_tube([(-12 + s * 12.2, 10, -3), (-12 + s * 15.4, 10.4, -2.6), (-12 + s * 15.4, 10.4, 2.6), (-12 + s * 12.2, 10, 3)], .8, "black", sides=7))
    t.add(m.lathe([(0, 0), (11, 0), (14, 4), (13.2, 4.2), (10.4, 1), (0, 1)], 14, "charcoal", at=(17, 0, 5)), m.tube((17, 3.4, 18), (17, 6, 38), 1.4, "red", segments=9), m.lathe([(0, 1.2), (3.4, 1.2), (4.6, 1.6), (0, 1.8)], 12, "sign_white", at=(16, 0, 4)), m.blob((16, 2, 4), (1.8, 1, 1.8), "yellow", smooth=True))
    return metres(t)


def radio():
    t = cm("gear_radio_a", 50)
    t.add(m.box(-16, 16, 0, 18, -5, 5, "red", bevel=1.6), m.lathe([(0, 4.4), (6.6, 4.4), (6.6, 5.6), (5.8, 5.6), (5.4, 5.2), (0, 5.2)], 14, "charcoal", at=(-8, 8.4, 0), axis="z"))
    for r in (1.6, 3.2, 4.6):
        t.add(_ring(-8, 8.4, 5.3, r, .28, "steel", "z", 16, 4))
    t.add(m.box(1.4, 14, 11, 15, 4.6, 5.5, "lamp_white"), m.box(8.4, 9, 11.4, 14.6, 5.2, 5.9, "red"))
    for x in (4, 11.4):
        t.add(m.lathe([(0, 4.6), (2.4, 4.6), (2.1, 7), (0, 7)], 10, "sign_white", at=(x, 5.6, 0), axis="z"))
    t.add(m.tube((14, 17, -4), (25, 40, -8), .35, "galv", segments=6), m.path_tube([(-13, 17, 0), (-12, 22, 0), (12, 22, 0), (13, 17, 0)], .9, "charcoal", sides=7, up=(0, 0, 1)))
    return metres(t)


def laptop():
    t = cm("gear_laptop_a", 40)
    t.add(m.box(-17, 17, 0, 1.6, -11.5, 11.5, "steel", bevel=.4), m.box(-4.6, 4.6, 1.2, 1.9, 5.4, 10.6, "galv"))
    for r in range(4):
        for i in range(11):
            t.add(m.box(-15.2 + 2.77 * i, -15.2 + 2.77 * i + 2.3, 1.2, 2.1, -9.4 + 3.4 * r, -9.4 + 3.4 * r + 2.7, "charcoal"))
    q = lambda x0, y0, x1, y1, sw: (sw, [m.rect(x0, y0, x1, y1)])
    page = [q(-14.6, 18.6, 14.6, 20.4, "navy"), q(-14.6, 2.4, -7.4, 17.8, "sign_white"), q(-6.6, 10.6, 14.6, 17.8, "sign_white"), q(-6.6, 2.4, 3.6, 9.8, "yellow"), q(4.4, 2.4, 14.6, 9.8, "teal")]
    page += [q(-13.6, 15.4 - 2.6 * i, -8.4 - i % 2, 16.4 - 2.6 * i, "ash") for i in range(5)] + [q(-5 + 3.2 * i, 11.6, -3 + 3.2 * i, 11.6 + h, "blue" if i % 2 else "sky") for i, h in enumerate((2, 3.4, 2.8, 4.4, 5.2, 4))]
    lid = m.box(-17, 17, 0, 22.6, -.6, .5, "steel", bevel=.3) + m.prism(m.rect(-15.8, 1.4, 15.8, 21.4), .2, .9, "sky", axis="z", paint_hi=dict(regions=page))
    t.add(m.move(m.rotate(lid, "x", -16), 0, 1, -11.2), m.tube((-13, 1.9, -11.5), (-8, 1.9, -11.5), .6, "charcoal", segments=8), m.tube((8, 1.9, -11.5), (13, 1.9, -11.5), .6, "charcoal", segments=8))
    for z in (-7, -4, 1):
        t.add(m.box(-17.3, -16.4, .75, 1.2, z, z + 1.7, "black"))
    t.add(m.lathe([(0, 0), (3.4, 0), (3.6, 7.6), (3.2, 7.6), (3, 6.4), (0, 6.4)], 12, "red", at=(25, 0, 2), colours=["red"] * 4 + ["wood_dark"]), m.path_tube([(28.2, 6, 2), (30.6, 5.6, 2), (30.6, 2.4, 2), (28.2, 1.8, 2)], .6, "red", sides=7, up=(0, 0, 1)))
    return metres(t)


def desk():
    t = cm("gear_desk_chair_a", 40, .5)
    t.add(m.box(-65, 65, 72, 75.6, -34, 30, "wood", bevel=.6), m.box(-64, -60, 0, 73, -32, 28, "wood_dark"), m.box(24, 64, 14, 73, -32, 27, "wood_dark"), m.box(-61, 25, 40, 72.4, -32, -30, "wood_dark"), m.box(26, 62, 0, 14.4, -30, 24, "charcoal"))
    for y in (17, 35, 53):
        t.add(m.box(26, 62, y, y + 16, 26, 28.4, "wood", bevel=.4), m.box(40, 48, y + 8, y + 9.6, 28, 30, "steel"))
    t.add(m.box(-34, 8, 90, 116, -20, -17.6, "charcoal", bevel=.6), m.box(-32, 6, 92, 114, -18, -17, "sky"), m.box(-16, -10, 77, 96, -22.4, -19.4, "charcoal"), m.box(-24, -2, 75.4, 77, -26, -13, "charcoal", bevel=.4), m.box(-32, 2, 75.4, 77, 2, 14, "sign_white", bevel=.4), m.box(8, 13, 75.4, 77.6, 5, 12, "sign_white", bevel=.7), m.box(34, 54, 75.4, 78.4, -10, 14, "red", bevel=.3), m.box(34.6, 54.4, 75.9, 77.9, -9.6, 13.6, "cream"), m.lathe([(0, 75.4), (4, 75.4), (4, 86), (3.4, 86), (3.2, 77), (0, 77)], 12, "teal", at=(26, 0, -20)))
    for r in range(3):
        t.add(m.box(-30.6, .6, 76.6, 77.5, 3.4 + 3.4 * r, 5.8 + 3.4 * r, "ash"))
    t.add(m.path_tube([(-13, 80, -22), (-13, 77.6, -27), (-13, 76.2, -33), (-13, 74, -35), (-13, 60, -34.6), (-13, 41, -33)], .6, "charcoal", sides=6))
    for i, sw in enumerate(("yellow", "blue", "orange")):
        t.add(m.tube((25 + i, 77, -20), (23 + 3 * i, 93, -22 + 2 * i), .5, sw, segments=6))
    # the chair on wheels: one flat bar bends from under the seat up behind the back
    t.add(m.box(-34, 10, 44, 51, 40, 82, "blue", bevel=2.6), m.box(-31, 7, 60, 100, 82, 88, "blue", bevel=2.4), m.box(-20, -4, 41, 45, 52, 72, "charcoal", bevel=.5))
    t.add(ribbon([(60, 43), (84, 43), (89.4, 46), (90, 54), (88.6, 84)], 1.6, -15.4, -8.6, "charcoal", lambda s, h, y: (y, h, s)))
    t.add(m.lathe([(0, 9), (3.6, 9), (3.4, 26), (2.2, 26.4), (2.2, 42), (0, 42)], 12, "charcoal", at=(-12, 0, 61), colours=["charcoal"] * 3 + ["steel"] * 2))
    for i in range(5):
        a = math.tau * i / 5
        x, z = -12 + 27 * math.sin(a), 61 + 27 * math.cos(a)
        t.add(m.tube((-12, 11, 61), (x, 7, z), 2.4, "charcoal", segments=8, r1=1.6), m.lathe([(0, -1.5), (3, -1.5), (3, 1.5), (0, 1.5)], 10, "rubber", at=(x, 3, z), axis="x"))
    return metres(t)


THINGS = {
    "gear_iron_a": iron, "gear_kettle_a": kettle, "gear_microwave_a": microwave, "gear_washing_machine_a": twin_tub, "gear_toaster_a": toaster,
    "gear_fan_a": fan, "gear_heater_bar_a": bar_heater, "gear_heater_gas_a": gas_heater, "gear_bath_a": bathtub, "gear_toilet_a": toilet_seat,
    "gear_washbasin_a": washbasin, "gear_shower_a": shower, "gear_mirror_a": mirror, "gear_clock_a": clock, "gear_lamp_table_a": bedside,
    "gear_bookshelf_a": bookshelf, "gear_bunk_bed_a": bunk, "gear_cot_a": cot, "gear_pram_a": pram, "gear_ironing_board_a": ironing_board,
    "gear_mop_bucket_a": mop, "gear_suitcase_a": suitcase, "gear_bag_checked_a": checked_bag, "gear_umbrella_a": umbrella, "gear_generator_a": generator,
    "gear_inverter_battery_a": inverter, "gear_solar_panel_a": solar_panel, "gear_candles_a": candles, "gear_rechargeable_lamp_a": torch,
    "gear_toolbox_a": toolbox, "gear_ladder_a": ladder, "gear_hand_tools_a": hand_tools, "gear_drill_a": drill, "gear_paint_tins_a": paint_tins,
    "gear_padlock_chain_a": padlock, "gear_takkies_a": takkies, "gear_gumboots_a": gumboots, "gear_blankets_folded_a": blanket_pile,
    "gear_pots_pans_a": pots_pans, "gear_radio_a": radio, "gear_laptop_a": laptop, "gear_desk_chair_a": desk,
}
