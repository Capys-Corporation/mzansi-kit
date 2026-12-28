"""Home and kitchen. Dimensions in centimetres."""
from math import cos, pi, sin, tau

from kit import mesh as m
from things.common import cm, metres


def turn(profile, sw, at=(0, 0, 0), axis="y", n=20, **kw):
    return m.lathe(profile, n, sw, at=at, axis=axis, exact=True, **kw)


def rounded(w, d, r, x=0, z=0):
    """Rounded rectangle, four samples around each corner."""
    return [(x + sx*(w/2-r) + r*cos(i*tau/12),
             z + sz*(d/2-r) + r*sin(i*tau/12))
            for j, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))
            for i in range(j*3, j*3+4)]


def shell(w, d, r, bottom, top, sw, bevel, x=0, z=0):
    return m.prism(rounded(w, d, r, x, z), bottom, top, sw, "y", bevel)


def blender():
    t = cm("gear_blender_a")
    t.add(turn([(0, 0), (8, 0), (8, 1), (0, 1)], "rubber"),
          turn([(0, .7), (8.5, .7), (9, 1.6), (9, 4), (7, 10),
                (6, 11), (0, 11)], "maroon"),
          turn([(0, 10.6), (6.3, 10.6), (6.3, 12.4), (5.6, 13), (0, 13)], "charcoal"))
    for x, colour in zip((-3.6, -1.2, 1.2, 3.6), ("orange", "cream", "cream", "cream")):
        t.add(m.box(x-1, x+1, 3, 4.7, 6.6, 9.5-.06*x*x, colour, .28))
    # Pull the glass rim out into a pouring lip opposite the grip.
    jug = turn([(0, 12.6), (5.5, 12.6), (7.4, 30), (7.6, 33),
                (7.1, 33), (6.9, 30), (5, 13.6), (0, 13.6)], "glass", mat="glass")
    for f in jug:
        f.pts = [(x-2.35 if x < -6.9 and abs(z) < .1 and y > 32 else x, y, z)
                 for x, y, z in f.pts]
    t.add(jug, m.path_tube([(6, 29, 0), (10.5, 29, 0), (12, 27, 0), (11, 18, 0),
                             (9.5, 16, 0), (5.4, 16, 0)], 1.06, "maroon", 6),
          turn([(0, 32.6), (7.9, 32.6), (8, 33.4), (7.4, 34.2),
                (3, 34.7), (0, 34.7)], "charcoal"),
          turn([(0, 34.3), (2.6, 34.3), (2.8, 35.8), (0, 35.8)], "galv"),
          m.tube((0, 13, 0), (0, 15.3, 0), 1, "steel", 6))
    for i in range(4):
        t.add(m.rotate(m.prism([(0, 14), (3, 14), (4.4, 15.7), (2.65, 14.55),
                                (0, 14.5)], -.55, .55, "galv"), "y", i*90))
    for i, sw in enumerate(("yellow", "red", "lime", "peach", "orange", "red", "yellow", "lime")):
        a = i*tau/5
        t.add(m.blob((3.35*cos(a), 16.1 if i < 5 else 20, 3.35*sin(a)),
                     (2.34, 2.55, 2.35), sw, jitter=.13, seed=i, smooth=True))
    return metres(t)


def mixer():
    t = cm("gear_mixer_stand_a")
    t.add(shell(23, 37, 8, 0, 1, "rubber", .3, z=-6),
          shell(24, 39, 9, .7, 4, "cream", 1.25, z=-6),
          m.prism([(-25, 3), (-24, 24), (-21, 28), (-16, 28), (-13, 24),
                   (-12, 8), (-9, 3)], -7, 7, "cream", "x", 1.9),
          turn([(0, 3.7), (8, 3.7), (8, 5), (0, 5)], "charcoal"),
          turn([(0, 4.8), (6, 4.8), (6, 6), (9, 8), (10.5, 12),
                (11, 18), (11.5, 18.5), (11, 19), (10.5, 18.6), (10, 12),
                (8.5, 8.5), (5, 6.5), (0, 6.5)], "steel", n=24))
    pivot = (0, 24, -19)
    head = shell(16, 35, 7, 23, 33, "brick", 3, z=-9)
    head += shell(15, 34, 7, 22.2, 24.8, "maroon", 1, z=-9)
    head += turn([(0, 20), (4, 20), (5, 22.8), (0, 22.8)], "charcoal")
    head += m.tube((0, 15, 0), (0, 21, 0), 1, "steel", 6)
    for i in range(4):
        loop = [(r, h, 0) for r, h in [(-.5, 16), (-3.4, 13), (-4, 10),
                                       (-2.5, 8), (0, 7.5), (2.5, 8), (4, 10),
                                       (3.4, 13), (.5, 16)]]
        head += m.rotate(m.path_tube(loop, .21, "galv", 4, up=(0, 0, 1)), "y", 45*i)
    t.add(m.rotate(head, "x", -24, pivot),
          m.tube((-8.4, 24, -19), (8.4, 24, -19), 2.4, "steel", 8),
          m.tube((6, 15, -18), (9, 15, -18), 2.6, "maroon", 8),
          m.box(8.6, 9.3, 15, 17, -18.3, -17.7, "cream", .15))
    return metres(t)


def press():
    t = cm("gear_press_sandwich_a")
    pivot = (0, 5, -10)
    for upper in (False, True):
        half = shell(30, 21, 3, 0, 3, "navy", 1.2)
        half += shell(29, 20, 2.5, 2.6, 4, "charcoal", .45)
        for i in range(-7, 8):
            half += m.box(i*1.75-.28, i*1.75+.28, 3.7, 4.45, -8, 8, "charcoal", tone=.1)
        half += m.path_tube([(-10, 1.6, 9), (-10, 1.6, 13), (-8, 1.6, 15),
                             (8, 1.6, 15), (10, 1.6, 13), (10, 1.6, 9)], 1.2, "navy", 6)
        if upper:
            for x, sw in ((-1.5, "lamp_red"), (1.5, "lamp_green")):
                half += m.tube((x, .4, 6), (x, -.5, 6), .83, sw, 6)
            half = m.rotate(half, "z", 180, pivot)
            half = m.rotate(half, "x", -48, pivot)
        t.add(half)
    t.add(m.tube((-14, 5, -10), (14, 5, -10), 1.95, "steel", 8))
    for x in (-6.3, 6.3):
        t.add(shell(11, 11, 1.6, 4.2, 5.4, "bread", .45, x),
              m.prism(rounded(10.6, 10.7, 1, x, .45), 5.15, 6, "yellow", "y"),
              shell(11, 11, 1.6, 5.8, 7.1, "bread", .5, x),
              shell(10, 10, 1.25, 6.8, 7.4, "sand", .26, x))
        for i in range(-2, 3):
            t.add(m.box(x+i*1.6-.21, x+i*1.6+.21, 7.0, 7.55, -4, 4, "wood"))
    return metres(t)


def vacuum():
    t = cm("gear_vacuum_a")
    t.add(shell(27, 40, 12, 3, 12, "charcoal", 3),
          shell(27.5, 39, 12, 11, 23, "purple", 4),
          shell(22, 24, 9, 19, 25, "jac", 2.8, z=5),
          m.path_tube([(-8, 23, 3), (-7, 28, 3), (-5, 29, 3), (5, 29, 3),
                       (7, 28, 3), (8, 23, 3)], 1.3, "charcoal", 6))
    for s in (-1, 1):
        t.add(turn([(0, 11*s), (9, 11*s), (9, 15*s), (8, 16*s), (0, 16*s)],
                   "rubber", (0, 9, -9), "x"),
              m.tube((15*s, 9, -9), (16.6*s, 9, -9), 6, "galv_dark", 9),
              m.tube((16*s, 9, -9), (17*s, 9, -9), 3, "purple", 8))
    t.add(m.tube((-2, 3, 14), (2, 3, 14), 3, "rubber", 6),
          m.tube((0, 14, 15), (0, 14, 24), 3.8, "charcoal", 8),
          m.tube((7, 21, -12), (7, 24, -12), 3, "cream", 7))
    for i in range(-3, 4):
        t.add(m.box(i*2-.55, i*2+.55, 12, 18, -19.8, -18, "interior", .35))
    hose = [(0, 14, 22), (0, 14, 33), (-4, 15, 44), (-13, 18, 50),
            (-24, 23, 49), (-31, 31, 42), (-32, 41, 31), (-29, 51, 20),
            (-21, 61, 10), (-11, 69, 3), (2, 76, -2), (15, 81, -3),
            (26, 83, 0), (33, 83, 6), (36, 81, 14)]
    # Round off each hose bend and let the lower loop sag under its weight.
    curve = [hose[0]]
    for i, (a, b) in enumerate(zip(hose, hose[1:])):
        for u in ((.25, .75) if i < 5 or i > 10 else (.5,)):
            x, y, z = (p+(q-p)*u for p, q in zip(a, b))
            curve.append((x, y-10*sin(pi*(y-14)/69), z))
    curve.append(hose[-1])
    t.add(m.path_tube(curve, 2.35, "charcoal", 8),
          m.path_tube([(36, 81.4, 13), (36, 79, 22), (36, 75, 27),
                       (36, 65, 32)], 2.65, "purple", 8),
          m.tube((36, 67, 31), (36, 5, 62), 1.7, "galv", 6),
          m.tube((36, 12, 58.5), (36, 3, 63), 2.6, "charcoal", 6),
          shell(29, 11, 2, 0, 4, "charcoal", 1.3, 36, 64),
          shell(27, 8, 2, 3, 5, "purple", .8, 36, 64))
    t.add(m.path_tube([(0, 8, -18), (0, 5, -25), (3, .5, -32), (12, .5, -36),
                       (23, .5, -33), (29, .5, -24), (28, .5, -14), (23, .5, -7)],
                      .48, "rubber", 6),
          m.box(20, 25, 0, 3, -8, -2, "charcoal", .8))
    for x, y in ((21.4, 1), (23.6, 1), (22.5, 2.3)):
        t.add(m.tube((x, y, -3), (x, y, .4), .26, "steel"))
    return metres(t)


def scale():
    t = cm("gear_scale_kitchen_a")
    t.add(shell(18, 17, 3, 0, 2, "maroon", .7),
          m.prism([(-8, 1), (-5, 11), (3, 11), (6, 1)], -5, 5, "brick", "x", 1),
          turn([(0, -4), (6.4, -4), (7.5, 3), (7.5, 8), (7, 8.6),
                (6.5, 8.6), (6.5, 6.7), (0, 6.7)], "galv", (0, 8.6, 0), "z", 32))
    marks = []
    for i in range(40):
        a = tau*i/40
        inner = 4.65 if i % 5 == 0 else 5.5
        marks.append([(r*sin(a)+w*cos(a), r*cos(a)-w*sin(a))
                      for r, w in ((inner, -.09), (6, -.09), (6, .09), (inner, .09))])
    face = m.prism(m.ngon(0, 0, 6.65, 40), 6.3, 8.1, "cream",
                   paint_hi=dict(regions=[("navy", marks)]))
    hand = m.prism([(-.25, -1.4), (.25, -1.4), (.13, 4.9), (0, 5.6), (-.13, 4.9)],
                   7.9, 8.49, "red")
    t.add(m.move(face, dy=8.6), m.move(m.rotate(hand, "z", -49), dy=8.6),
          m.tube((0, 8.6, 8), (0, 8.6, 8.8), .59, "charcoal", 6),
          turn([(0, 13), (2, 13), (2, 16.5), (6, 17), (6, 18), (0, 18)], "maroon"),
          turn([(0, 17.7), (5, 17.7), (8, 19), (11, 24), (11.5, 24.4),
                (11, 24.8), (10.6, 24.4), (7.6, 19.4), (5, 18.2), (0, 18.2)], "steel", n=28),
          turn([(0, 18), (5, 18), (7.8, 19.3), (9.5, 22.5), (7, 23),
                (3, 25.2), (1, 25.6), (0, 25.65)], "white", n=18))
    return metres(t)


def cabinet():
    t = cm("gear_cabinet_bathroom_a")
    t.add(m.box(-22, 22, 1, 59, -7, -5, "cream"))
    for x in (-22, 22):
        t.add(m.box(x-1, x+1, 0, 60, -7.5, 7, "wood", .36))
    for y in (1, 21, 40, 59):
        t.add(m.box(-21.6, 21.6, y-1, y+1, -7.3, 6.5, "wood", .32))
    for y in (7, 53):
        t.add(m.tube((-22, y-3, 7), (-22, y+3, 7), 1, "steel", 6))
    door = m.box(-22.5, 22.5, .4, 59.6, 7, 9, "wood_dark", .42)
    shine = [(-20, 33), (2, 57), (9, 57), (-20, 25)]
    glint = [(-20, 22), (12, 57), (14, 57), (-20, 20)]
    door += m.prism(m.rect(-21, 2, 21, 58), 8.6, 9.6, "glass",
                    paint_hi=dict(regions=[("white", [shine, glint])]))
    door += m.tube((19, 28, 9), (19, 28, 12), 1.2, "steel", 7)
    t.add(m.rotate(door, "y", -32, (-22, 0, 7)))
    for x, y, h, sw in ((14, 2, 14, "sky"), (5, 2, 11, "white"),
                        (11, 41, 13, "teal"), (-1, 41, 9, "peach"), (-11, 22, 11, "jac")):
        t.add(turn([(0, -.2), (3.5, -.2), (3.5, h-3), (3, h-2), (1.5, h-1),
                    (1.5, h), (0, h)], sw, (x, y, 0), n=12),
              m.tube((x, y+h-.3, 0), (x, y+h+2, 0), 1.8, "navy", 6))
    t.add(turn([(0, 21.8), (3, 21.8), (4, 30), (3.5, 30), (2.5, 22.5),
                (0, 22.5)], "cream", (14, 0, 1), n=16))
    for s, sw in ((-1, "red"), (1, "blue")):
        brush = m.box(-.56, .56, 0, 16.8, -.41, .41, sw, .25)
        brush += m.box(-.5, .5, 14, 16.5, .2, 1.4, "white", .14)
        t.add(m.move(m.rotate(brush, "z", -14*s), 14+s*.6, 22.2, 1))
    return metres(t)


def rocker():
    t = cm("gear_chair_rocking_a")
    # Each shoe bears on the central pair of facets.
    arc = [(z, .004*z*z) for z in range(-48, 49, 6)]
    for s in (-1, 1):
        x = 26*s
        t.add(m.prism(arc + [(z, y+4) for z, y in arc[::-1]],
                      x-2.3, x+2.3, "wood_dark", "x", .64),
              m.tube((x, 3, 22), (x, 62, 19), 2.1, "wood"),
              m.tube((x, 3, -22), (x, 42, -19), 2.1, "wood"),
              m.tube((x, 36, -18), (x, 103, -35), 2.25, "wood"),
              shell(9, 57, 4, 60, 64, "wood", 1.4, x, 0),
              m.tube((x, 23, -21), (x, 23, 21), 1.7, "wood_dark"))
    for z in (-21, 21):
        t.add(m.tube((-26, 19, z), (26, 19, z), 1.6, "wood", 6))
    t.add(shell(55, 51, 5, 36, 41, "wood_dark", 1.3, z=2),
          shell(48, 46, 8, 40, 49, "seat", 4, z=3),
          m.box(-27, 27, 95, 105, -37, -31, "wood", 1.7),
          m.box(-27, 27, 48, 53, -24, -19, "wood", .9))
    for x in range(-18, 19, 6):
        t.add(m.prism([(-23, 51), (-25, 66), (-32, 90), (-35, 98),
                       (-32, 98), (-29, 90), (-22, 66), (-20, 51)],
                      x-2, x+2, "wood", "x", .55))
    return metres(t)


def beanbag():
    """Eight gores pinched at the seams, with the filling pushed up at the back."""
    t = cm("gear_beanbag_a", 65)
    part = m.new_part()
    faces = []
    rings = []
    for r, h, rise, shift in [(30, 0, 0, 0), (41, 4, 0, 0), (48, 15, 2, 0),
                              (49, 27, 6, -1), (46, 35, 14, -4), (39, 39, 24, -8),
                              (33, 38, 28, -9), (29, 34, 22, -6), (26, 28, 11, 0),
                              (22, 23, 4, 4), (13, 20, 0, 6)]:
        row = []
        for i in range(48):
            # A narrow strip of the fabric itself forms each seam.
            panel, k = divmod(i, 6)
            a = tau*panel/8 + (.012 if k == 0 else k*tau/40-.012) + shift*.009
            back = ((1-cos(a))/2)**2
            seam = k in (0, 5)
            radius = r*(1+.022*sin(3*a+h*.05)+.015*cos(7*a)-.026*seam)
            y = h + rise*back + min(h/15, 1)*(1.4*sin(3*a)+.9*cos(5*a)-.6*seam)
            row.append((radius*sin(a), y, radius*cos(a)+shift))
        rings.append(row)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(48):
            faces.append(m.Face([lower[i-1], lower[i], upper[i], upper[i-1]],
                                "navy" if i%6 == 0 else "teal", smooth=True, part=part))
    for i in range(48):
        faces.append(m.Face([rings[0][i], rings[0][i-1], (0, 0, 0)], "teal", part=part))
        faces.append(m.Face([rings[-1][i-1], rings[-1][i], (0, 19, 6)],
                            "teal", smooth=True, part=part))
    t.add(m.outward(faces))
    return metres(t)


def rug():
    t = cm("gear_rug_woven_a")
    part = m.new_part()
    faces = []

    def curl(x, y, z):
        # Bend around a diagonal line. The outer face follows a longer arc.
        d = (x+z-88)/2**.5
        if d <= 0:
            return x, y, z
        a = d/14
        travel = ((14-y)*sin(a)-d)/2**.5
        return x+travel, 14-(14-y)*cos(a), z+travel

    def point(i, j, h):
        return curl(i*6.25, h, j*6.25)

    def cloth(points, colour):
        faces.append(m.Face(points, colour, part=part, smooth=True))

    for i in range(-12, 12):
        for j in range(-7, 7):
            u, v = i+.5, j+.5
            edge = min(12-abs(u), 7-abs(v))
            dx = u - round(u/6)*6
            corners = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if dx*v > 0:
                corners = corners[1:] + corners[:1]
            for indices in ((0, 1, 2), (0, 2, 3)):
                tri = [corners[k] for k in indices]
                x, z = (sum(p[k] for p in tri)/3 for k in (0, 1))
                distance = abs(x-round(x/6)*6)+abs(z)
                if edge < 2:
                    sw = "maroon" if edge < 1 else "bread"
                elif abs(v) > 3:
                    sw = "brick" if abs(v) > 4 else "cream"
                else:
                    sw = ("bread", "brick", "cream", "navy")[min(3, int(distance))]
                cloth([point(a, b, 1) for a, b in reversed(tri)], sw)
                cloth([point(a, b, 0) for a, b in tri], "maroon")
            for (a, b), (c, d) in zip(corners, corners[1:]+corners[:1]):
                if (a == c and abs(a) == 12) or (b == d and abs(b) == 7):
                    cloth([point(c, d, 0), point(a, b, 0), point(a, b, 1),
                           point(c, d, 1)], "maroon")
    t.add(m.outward(faces))
    for s in (-1, 1):
        for i in range(28):
            z = (i-13.5)*3.05
            end = 80+.7*sin(4*i)
            t.add(m.tube(curl(s*74, .5, z), curl(s*end, .53, z+.6*cos(i)),
                         .65, "cream", 4, r1=.74, phase=45))
    return metres(t)


def cooker():
    t = cm("gear_cooker_pressure_a")
    t.add(turn([(0, 0), (10, 0), (11.7, .8), (12, 2), (12, 15),
                (12.7, 15.5), (12.7, 16.4), (0, 16.4)], "steel", n=28),
          turn([(0, 16), (12, 16), (12, 17.2), (0, 17.2)], "rubber", n=28),
          turn([(0, 16.9), (12.6, 16.9), (12.6, 17.9), (11, 18.5),
                (9, 19.6), (5, 20.3), (0, 20.5)], "galv", n=28))
    for s in (-1, 1):
        t.add(m.box(11*s-1.5, 11*s+1.5, 10, 14, -4, 4, "galv_dark", .48))
        grip = m.prism([(11, -5), (19, -6), (21, -5), (21, 5), (19, 6), (11, 5),
                        (11, 2.6), (17.5, 3), (17.5, -3), (11, -2.6)],
                       11, 14.5, "charcoal", "y", .65)
        t.add(grip if s > 0 else m.mirror_x(grip))
    bridge = [(-13.6, 14.4), (-13.6, 19), (-10.5, 21.7), (-6, 22.7),
              (6, 22.7), (10.5, 21.7), (13.6, 19), (13.6, 14.4),
              (12, 14.4), (12, 18.2), (9.9, 20.3), (5, 21.2),
              (-5, 21.2), (-9.9, 20.3), (-12, 18.2), (-12, 14.4)]
    t.add(m.prism(bridge, -1.6, 1.6, "galv_dark", bevel=.27),
          m.tube((0, 20, 0), (0, 24, 0), 1.25, "charcoal", 8),
          turn([(0, 23.6), (2, 23.6), (3.7, 24.6), (3.7, 26), (3, 26.5),
                (0, 26.5)], "charcoal"),
          m.tube((0, 19, 7), (0, 22, 7), .77, "steel", 6),
          turn([(0, 21.6), (1.9, 21.6), (1.6, 24.5), (0, 24.5)],
               "charcoal", (0, 0, 7), n=14),
          m.tube((0, 24, 7), (0, 25, 7), .85, "red", 6))
    return metres(t)


THINGS = {
    "gear_blender_a": blender,
    "gear_mixer_stand_a": mixer,
    "gear_press_sandwich_a": press,
    "gear_vacuum_a": vacuum,
    "gear_scale_kitchen_a": scale,
    "gear_cabinet_bathroom_a": cabinet,
    "gear_chair_rocking_a": rocker,
    "gear_beanbag_a": beanbag,
    "gear_rug_woven_a": rug,
    "gear_cooker_pressure_a": cooker,
}
