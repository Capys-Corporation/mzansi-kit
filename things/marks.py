"""Freestanding display marks. Outlines and edge radii are in centimetres."""
from math import atan2, cos, hypot, pi, sin

from kit import mesh as m
from things.common import cm, metres


def _arc(x, y, r, a, sweep, n):
    return [(x + r*cos(a + sweep*i/n), y + r*sin(a + sweep*i/n)) for i in range(n+1)]


def _rounded(corners):
    """Replace each corner with a tangent arc of the given radius."""
    out = []
    for i, (x, y, r) in enumerate(corners):
        u, v, _ = corners[i-1]
        w, h, _ = corners[(i+1) % len(corners)]
        a, b = atan2(y-v, x-u), atan2(h-y, w-x)
        turn = (b-a+pi) % (2*pi) - pi
        start = a - (pi/2 if turn > 0 else -pi/2)
        d = r / cos(turn/2)
        out += _arc(x-d*cos(start+turn/2), y-d*sin(start+turn/2), r, start, turn,
                    max(3, round(abs(turn)*4)))
    return out


def _curve(a, b, c, d, n=8):
    """Cubic up to, but excluding, the next join."""
    return [tuple((1-t)**3*p + 3*t*(1-t)**2*q + 3*t*t*(1-t)*r + t**3*s
                  for p, q, r, s in zip(a, b, c, d)) for t in (i/n for i in range(n))]


def _shell(rings, front, back, loop=False):
    """Skin the edge from back to front. For the pin, continue through the bore."""
    part = m.new_part()
    faces = []
    if loop:
        rings = rings + rings[:1]
    else:
        faces = [m.Face(rings[0][::-1], back, part=part), m.Face(rings[-1], front, part=part)]
    for a, b in zip(rings, rings[1:]):
        sw = front if a[0][2] + b[0][2] > 0 else back
        for i in range(len(a)):
            faces.append(m.Face([a[i-1], a[i], b[i], b[i-1]], sw, smooth=True, part=part))
    return m.outward(faces)


def _edge(poly, lo=-3.6, hi=3.6, radius=1.55, inside=False, steps=3):
    if m._area2(poly) < 0:
        poly = poly[::-1]
    rings = []
    for end, sign in [(lo, -1), (hi, 1)]:
        for j in (range(steps, -1, -1) if sign < 0 else range(steps+1)):
            angle = j*pi/(2*steps)
            z = end - sign*radius*(1-sin(angle))
            rings.append([(x, y, z) for x, y in m._inset(poly, (-radius if inside else radius)*(1-cos(angle)))])
    return rings


def tick():
    t = cm("mark_tick_a")
    # Semicircular ends and a smaller inside fillet at the elbow.
    r = 50**.5
    outline = (_arc(-26, 23, r, -3*pi/4, -pi, 14)
               + _arc(-9, 16+3*2**.5, 3, -3*pi/4, pi/2, 6)
               + _arc(26, 41, r, 3*pi/4, -pi, 14)
               + _arc(-9, 6, r, -pi/4, -pi/2, 7))
    t.add(_shell(_edge(outline), "lamp_green", "teal"))
    return metres(t)


def cross():
    t = cm("mark_cross_a")
    arm = _arc(-10, 10, 3, -pi/2, pi/2, 6) + _arc(0, 23, 7, pi, -pi, 14)
    outline = [(x*cos(a)-y*sin(a), x*sin(a)+y*cos(a))
               for a in (pi/4, -pi/4, -3*pi/4, -5*pi/4) for x, y in arm]
    t.add(_shell(_edge(outline), "jac", "jac_deep"))
    return metres(t)


def heart():
    t = cm("mark_heart_a")
    half = (_curve((0, 41), (2, 41), (4, 48), (14, 48))
            + _curve((14, 48), (23, 48), (28, 41), (28, 33))
            + _curve((28, 33), (28, 21), (14, 10), (3, 1.3), 10)
            + _curve((3, 1.3), (2, .5), (1, 0), (0, 0), 3))
    poly = half + [(0, 0)] + [(-x, y) for x, y in half[:0:-1]]
    # Both faces swell out towards the middle, like a moulded cushion.
    rings = []
    for i in range(-7, 8):
        a = i*pi/16
        rings.append([(x*cos(a), 26+(y-26)*cos(a), 4*sin(a)) for x, y in poly])
    t.add(_shell(rings, "lamp_red", "red"))
    return metres(t)


def star():
    t = cm("mark_star_a")
    corners = []
    for i in range(10):
        a = pi/2 + i*pi/5
        r = 14 if i % 2 else 31
        corners.append((r*cos(a), r*sin(a), 2.6))
    t.add(_shell(_edge(_rounded(corners), radius=1.9), "reflect", "lamp_amber"))
    return metres(t)


def _button(x, y, r, z, half, sw, back=None):
    return m.lathe([(0, -half), (.76*r, -half), (.93*r, -.84*half), (r, -.45*half),
                    (r, .45*half), (.93*r, .84*half), (.76*r, half), (0, half)],
                   28, sw, at=(x, y, z), axis="z", colours=[back or sw]*4 + [sw])


def bell():
    t = cm("mark_bell_a")
    half = (_curve((0, 45), (9, 45), (15, 38), (15, 29))
            + _curve((15, 29), (15, 15), (21, 15), (21, 11))
            + _curve((21, 11), (21, 9), (20, 8), (18, 8), 4))
    outline = half + [(18, 8), (-18, 8)] + [(-x, y) for x, y in half[:0:-1]]
    t.add(_shell(_edge(outline, -3.9, 1.5, 1.2), "yellow", "yellow"),
          _button(0, 44, 5, -1, 2, "yellow"), _button(0, 5.7, 5.7, -1, 2.1, "yellow"),
          _button(14, 41, 8.3, 2.1, 1.9, "lamp_red"))
    return metres(t)


def question():
    t = cm("mark_question_a")
    outline = (_arc(0, 36, 16, pi, -pi, 22)
               + _curve((16, 36), (16, 24), (5.5, 25), (5.5, 18), 9)[1:]
               + _arc(0, 18, 5.5, 0, -pi, 12)
               + _curve((-5.5, 18), (-5.5, 29), (5, 29), (5, 36), 9)[1:]
               + _arc(0, 36, 5, 0, pi, 14)
               + _arc(-10.5, 36, 5.5, 0, -pi, 12)[1:-1])
    t.add(_shell(_edge(outline), "sky", "blue"), _button(0, 5.3, 5.3, 0, 3.6, "sky", "blue"),
          m.box(-1, 1, 9.5, 14, -1.8, -.4, "glass", bevel=.3, mat="glass"))
    return metres(t)


def bubble():
    t = cm("mark_bubble_a")
    body = _rounded([(-32, 11, 9), (-20, 11, 2), (-23, -2, 1.7), (-5, 11, 3),
                     (32, 11, 9), (32, 51, 9), (-32, 51, 9)])
    panel = _rounded([(-29, 14, 6), (29, 14, 6), (29, 48, 6), (-29, 48, 6)])
    t.add(_shell(_edge(body, -3.8, 2.1, 1.2), "blue", "blue"))
    t.part("screen", (0, 31, 3.6), _shell(_edge(panel, 1.6, 3.6, .75), "sign_white", "sign_white"))
    return metres(t)


def thought():
    t = cm("mark_thought_a")
    half = (_curve((0, 55), (6, 55), (10, 52), (12, 49), 6)
            + _curve((12, 49), (19, 51), (25, 46), (25, 41))
            + _curve((25, 41), (35, 37), (33, 24), (23, 23), 10)
            + _curve((23, 23), (20, 17), (12, 16), (8, 19))
            + _curve((8, 19), (6, 17), (3, 16), (0, 16), 4))
    cloud = half + [(0, 16)] + [(-x, y) for x, y in half[:0:-1]]
    t.add(_shell(_edge(cloud, -3.8, 2.1, 1.25, steps=2), "jac", "jac"))
    panel = m._inset(cloud[::-1], 2.5)
    t.part("screen", (0, 35, 3.6), _shell(_edge(panel, 1.6, 3.6, .75, steps=2), "sign_white", "sign_white"))
    for x, y, r in [(-19, 3, 3), (-13, 11, 4.5)]:
        profile = [(r*cos(i*pi/10), min(r, 3.6)*sin(i*pi/10)) for i in range(-5, 6)]
        t.add(m.lathe(profile, 18, "jac", at=(x, y, 0), axis="z", exact=True))
    support = m.box(-.8, .8, 0, 21, -.7, .7, "glass", bevel=.25, mat="glass")
    t.add(m.move(m.rotate(support, "z", -36.87), -19, 3, 0))
    return metres(t)


def arrow():
    t = cm("mark_arrow_a")
    outline = _rounded([(-34, -8, 4), (3, -8, 2.5), (3, -24, 3), (34, 0, 3),
                        (3, 24, 3), (3, 8, 2.5), (-34, 8, 4)])
    t.add(_shell(_edge(outline), "ember", "orange"))
    return metres(t)


def pin():
    t = cm("mark_pin_a")
    half = (_curve((0, 1), (1.4, 1), (2, 2), (4, 5), 4)
            + _curve((4, 5), (10, 14), (18, 24), (18, 34), 12))
    outline = half + _arc(0, 34, 18, 0, pi, 24) + [(-x, y) for x, y in half[:0:-1]]
    # Each ray from the centre meets both the lip of the hole and the outer edge.
    hole = [(8*cos(atan2(y-34, x)), 34+8*sin(atan2(y-34, x))) for x, y in outline]
    bore = _edge(hole, radius=1.4, inside=True)
    t.add(_shell(_edge(outline, radius=1.4) + bore[::-1], "pink", "red", loop=True),
          m.lathe([(0, 0), (3.6, 0), (4, .35), (4, 1.2), (3.5, 1.6), (0, 1.6)], 28, "red"))
    return metres(t)


THINGS = {
    "mark_tick_a": tick, "mark_cross_a": cross, "mark_heart_a": heart,
    "mark_star_a": star, "mark_bell_a": bell, "mark_question_a": question,
    "mark_bubble_a": bubble, "mark_thought_a": thought, "mark_arrow_a": arrow,
    "mark_pin_a": pin,
}
