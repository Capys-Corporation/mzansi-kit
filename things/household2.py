"""Household, classroom and garden things, in centimetres."""
from math import cos, sin, radians, tau, pi, atan2, asin, degrees

from kit import mesh as m
from things.common import cm, metres


def plunger():
    t = cm("gear_plunger_a")
    # Follow the inside of the bell out to its flexible rolled skirt.
    t.add(m.lathe([(0, 5.7), (2, 5.5), (4, 4.4), (5.3, 2.6), (6, 0),
                   (6.9, 0), (7, .35), (6.85, .7), (6.5, .85), (5.9, 3.3),
                   (4.5, 5.4), (2.5, 6.6), (2, 6.9), (1.8, 8.7), (1.6, 9), (0, 9)],
                  32, "red", colours=["maroon"] * 4 + ["seat", "red"]))
    t.add(m.lathe([(0, 8), (1.12, 8), (1.12, 43), (1.05, 43.3), (.8, 43.5), (0, 43.5)],
                  12, "sand", colours=["wood", "sand", "bread"]))
    for y in (7.3, 8):
        t.add(m.lathe([(1.62, y), (2, y + .12), (2, y + .38), (1.62, y + .5)], 10, "red"))
    return metres(t)


def _loft(rings, colours, tip=None):
    """Join matching rings, closing both ends."""
    part = m.new_part()
    faces = [m.Face(rings[0][::-1], colours[0], part=part)]
    if tip is None:
        faces.append(m.Face(rings[-1], colours[-1], part=part))
    else:
        rim = rings[-1]
        for p, q in zip(rim, rim[1:] + rim[:1]):
            faces.append(m.Face([p, q, tip], colours[-1], smooth=True, part=part))
    for a, b, sw in zip(rings, rings[1:], colours):
        for i in range(len(a)):
            faces.append(m.Face([a[i-1], a[i], b[i], b[i-1]], sw, smooth=True, part=part))
    return m.outward(faces)


def duster():
    t = cm("gear_duster_feather_a")
    t.add(m.lathe([(0, 0), (1, 0), (1.35, .6), (1.35, 1.5), (1, 2.2),
                   (1.24, 6), (1, 11), (.78, 13), (.78, 28), (1.25, 29), (0, 29)],
                  10, "wood", axis="x", colours=["wood_dark"]*4 + ["bread", "sand", "bread", "wood"]))
    t.add(m.lathe([(0, 27), (1, 27), (1.2, 27.5), (1.55, 30), (1.6, 31), (0, 31)],
                  10, "maroon", axis="x", colours=["maroon"]*2 + ["ochre", "maroon"]))
    t.add(m.path_tube([(x, 0, z) for x, z in [(.4, -.6), (-2.8, -1.4), (-4, -.9),
                                              (-4.4, 0), (-4, .9), (-2.8, 1.4), (.4, .6)]],
                      .24, "wood_dark", sides=6))
    # Sweep thin vanes outwards, curling back towards the shaft at the tips.
    for layer, count in enumerate((8, 5, 2)):
        for i in range(count):
            a = tau*i/count + .42*layer
            reach = 21 + 2.8*layer + 1.6*sin(7*i)
            spread = (8.7, 5.6, 2.2)[layer] + .6*cos(4*i)
            rings = []
            for j in range(9):
                u = j/9
                r = .65 + spread*sin(u*1.95) + .8*sin(5*i)*u**3
                x = 30 + reach*u
                z = 2.5*u*u*cos(3*i)
                w = .26 + 1.65*sin(pi*u**1.35)
                h = .16*w
                rings.append([(x, r+h, z), (x, r, z+w), (x, r-h, z), (x, r, z-w)])
            sw = ("charcoal", "rubber", "navy", "black", "charcoal")[i % 5]
            tip = (30 + reach, .65 + spread*sin(1.95) + .8*sin(5*i), 2.5*cos(3*i))
            t.add(m.rotate(_loft(rings, [sw]*8, tip), "x", degrees(a)))
    # Rest the lowest feather and the butt of the handle on the same plane.
    angle = max(atan2(-1.35-y, x-.6) for f in t.nodes[t.name] for x, y, z in f.pts if x > 28)
    m.rotate(t.nodes[t.name], "z", degrees(angle))
    return metres(t)


def laundry():
    t = cm("gear_laundry_basket_a")
    t.add(m.box(-25, 25, 0, 2.8, -16, 16, "teal", bevel=.85))
    for s in (-1, 1):
        for i in range(-8, 9):
            x = i*3
            t.add(m.box(x-.79, x+.79, 2, 23, s*15.4-.56, s*15.4+.56, "teal", bevel=.23))
        for i in range(-4, 5):
            z = i*3.15
            t.add(m.box(s*24.3-.65, s*24.3+.65, 2, 23, z-.88, z+.88, "teal", bevel=.22))
        t.add(m.path_tube([(s*x, y, z) for x, y, z in [(24, 22, -8), (26, 26, -8),
                    (26.5, 27, -6), (26.5, 27, 6), (26, 26, 8), (24, 22, 8)]],
                          1.12, "navy", sides=8, up=(1, 0, 0)))
    for y, h, w in [(11, 1.5, .85), (22, 2.4, 1.35)]:
        for s in (-1, 1):
            t.add(m.box(-24.6, 24.6, y, y+h, s*15.4-w, s*15.4+w, "teal", bevel=.36))
            t.add(m.box(s*24.3-w, s*24.3+w, y, y+h, -16, 16, "teal", bevel=.4))
    for i, sw in enumerate(("navy", "sky", "white", "jac", "blue")):
        t.add(m.rotate(m.box(-22, 22, 1+i*4, 7+i*4, -13, 13, sw, bevel=2.5), "y", (-1)**i*4))
    for x, z, sw in [(-13, -2, "white"), (1, 2, "jac_light"), (13, -4, "cream")]:
        t.add(m.blob((x, 22, z), (10, 6, 10), sw, jitter=.12, smooth=True))
    # Striped towels draped over opposite rails.
    for x, s, sw, hem in [(-10, 1, "yellow", "cream"), (11, -1, "pink", "maroon")]:
        rings = []
        for z, y, dz, dy in [(6, 23, 0, 1), (10, 26, 0, 1), (16, 26, .4, 1),
                             (18, 24, 1, 0), (18.5, 14, 1, 0), (18.6, 12.5, 1, 0),
                             (18.7, 11.5, 1, 0), (18.8, 10, 1, 0)]:
            rings.append([(x+u*1.85, y+dy*v+.12*u, s*(z+dz*v))
                          for side in (1, -1) for u in range(-4*side, 5*side, side)
                          for v in [.45*side+.45*cos(u*2)]])
        t.add(_loft(rings, [sw]*4 + [hem, sw, hem]))
    return metres(t)


def teapot():
    t = cm("gear_teapot_enamel_a")
    t.add(m.lathe([(0, 0), (6.6, 0), (7, .5), (7.8, 2), (8.2, 5), (8, 8),
                   (7.2, 10), (5.7, 11.5), (5.65, 12), (6, 12.2), (6, 12.65),
                   (5.7, 12.8), (0, 12.8)], 32, "cream", colours=["navy"]*2+["cream"]*6+["navy"]))
    t.add(m.lathe([(0, 12.4), (5.35, 12.4), (5.6, 13.1), (4.7, 13.7), (2, 14.35), (0, 14.4)],
                  28, "teal"))
    t.add(m.lathe([(0, 14), (1, 14), (.82, 15), (1.45, 15.4), (1.5, 16.2),
                   (1.1, 16.6), (0, 16.7)], 10, "navy"))
    t.add(m.path_tube([(x, y, 0) for x, y in [(-6, 10.5), (-10, 11.8), (-12.5, 11.5),
                 (-14, 10), (-14.2, 8), (-13, 5.5), (-10, 3.6), (-7, 3.5)]],
                      .86, "teal", sides=10, up=(0, 0, 1)))
    # Return down the bore from the curled pouring lip.
    sections = [(6, 4, 2.6, 20), (9, 5.5, 2.2, 34), (11, 8, 1.6, 62),
                (12, 11, 1.2, 66), (13, 12.5, 1.15, 46), (14.7, 13.5, 1.4, 32),
                (15, 13.7, 1.45, 32), (15, 13.7, 1.1, 32), (13, 12.5, .85, 46), (12, 11, .8, 66)]
    rings = [[(x-r*sin(radians(a))*cos(i*tau/16), y+r*cos(radians(a))*cos(i*tau/16),
               r*sin(i*tau/16)) for i in range(16)] for x, y, r, a in sections]
    t.add(_loft(rings, ["cream"]*5 + ["navy"]*2 + ["interior"]*2))
    return metres(t)


def colander():
    t = cm("gear_colander_a")
    t.add(m.lathe([(5, 0), (5.7, 0), (5.3, 2), (4.85, 2)], 24, "maroon"))
    # Perforate each panel of the bowl. The inner and outer holes share a
    # six-sided reveal, so the holes are open even when seen from below.
    n = 24
    profile = [(0, 1.5), (5, 1.5), (8.5, 3.8), (10.9, 7), (12, 10.8),
               (12.35, 11), (12.35, 11.5), (11.7, 11.5), (11.65, 10.8),
               (10.55, 7), (8.15, 3.8), (4.65, 1.9), (0, 1.9)]
    bowl = m.lathe(profile, n, "red", colours=["red"]*4 + ["maroon"]*3 + ["red"])
    part = bowl[0].part
    faces = bowl[:n] + bowl[4*n:8*n] + bowl[11*n:]
    for row in range(1, 4):
        for i in range(n):
            holes = []
            for band in (row, 11-row):
                a, b, c, d = bowl[band*n+i].pts
                hole = []
                for j in range(6):
                    u = .5 + .24*cos(j*tau/6)
                    v = .5 + (.14 + row*.016)*sin(j*tau/6)
                    hole.append(tuple((1-v)*((1-u)*p+u*q) + v*((1-u)*s+u*r)
                                      for p, q, r, s in zip(a, b, c, d)))
                holes.append(hole)
                for p, q, k, l in [(b, c, 5, 7), (c, d, 1, 2), (d, a, 2, 4), (a, b, 4, 5)]:
                    start, end = hole[k], hole[l % 6]
                    if l-k == 2:
                        mid = hole[(k+1) % 6]
                        panels = [[p, q, mid], [p, mid, start], [q, end, mid]]
                    else:
                        panels = [[p, q, end, start]]
                    for panel in panels:
                        faces.append(m.Face(panel, "red", smooth=True, part=part))
            outer, inner = holes
            for j in range(6):
                faces.append(m.Face([outer[j-1], outer[j], inner[-j], inner[1-j]], "maroon", part=part))
    t.add(faces)
    for s in (-1, 1):
        t.add(m.path_tube([(s*x, y, z) for x, y, z in [(10.6, 10, -4), (14.8, 11, -4),
                (16, 11.5, -3), (16, 11.5, 3), (14.8, 11, 4), (10.6, 10, 4)]],
                          .53, "maroon", sides=6, up=(0, 1, 0)))
    return metres(t)


def breadbin():
    t = cm("gear_breadbin_a")
    # Quarter-round sliding cover between two pressed end panels.
    curve = [(-2 + 15*cos(i*pi/24), 6 + 15*sin(i*pi/24)) for i in range(13)]
    outline = [(-13, 1), (13, 1)] + curve + [(-11.5, 21), (-13, 19.5)]
    t.add(m.prism([(-12.6, .6), (12.6, .6), (12.6, 5.7), (-2, 20.6),
                   (-12, 20.6), (-12.6, 19.5)], -19.4, 19.4, "teal", axis="x", bevel=.42))
    for s in (-1, 1):
        x = s*19.8
        t.add(m.prism(outline, x-.8, x+.8, "cream", axis="x", bevel=.48))
        t.add(m.tube((s*20, 6, -2), (s*21, 6, -2), 1.2, "ochre", segments=10))
    t.add(m.box(-20, 20, 0, 1.65, -12.8, 12.85, "navy", bevel=.45))
    t.add(m.box(-19.6, 19.6, 4.6, 7.2, 10.8, 12.75, "navy", bevel=.2))
    t.add(m.prism([(12.95, 6.65)] + curve[1:] + [(-3, 21), (-3, 19), (11, 6.2)],
                  -19.25, 19.25, "teal", axis="x", bevel=.22))
    for s in (-1, 1):
        t.add(m.box(s*5-.7, s*5+.7, 7.3, 8.7, 12, 15.2, "ochre", bevel=.24))
    t.add(m.box(-6.4, 6.4, 7.05, 8.95, 14.3, 16, "wood", bevel=.57))
    return metres(t)


def bottle():
    t = cm("gear_hot_bottle_a")
    # A soft rectangular section with a raised cable at each knit rib.
    rings = []
    sections = [(-14, 7, 1), (-13, 9, 2), (-11, 9.7, 2.5), (-9, 10, 2.7),
                (-8, 10, 2.8), (-7, 10, 2.85), (6, 10, 2.85), (7, 10, 2.8),
                (8, 10, 2.7), (10, 9.5, 2.45), (12, 7.5, 2), (13.5, 3.6, 1.55),
                (16, 3.5, 1.5)]
    for z, w, h in sections:
        rings.append([(w*u, side*h*(1-.24*u*u-.34*u**12), z)
                      for side in (1, -1) for i in range(-10*side, 11*side, side)
                      for u in [i/10]])
    bands = ["pink"]*3 + ["cream", "maroon", "pink", "maroon", "cream"] + ["pink"]*4
    t.add(_loft(rings, bands))
    for i in range(-8, 9, 2):
        u = i/10
        points = [(w*u, h*(1-.24*u*u-.34*u**12)-.05, z) for z, w, h in sections]
        for a, b, sw in [(0, 3, "pink"), (5, 6, "pink"), (8, 12, "pink")]:
            t.add(m.path_tube(points[a:b+1], .22, sw, sides=4, tone=.09, up=(1, 0, 0)))
    neck = m.lathe([(0, 15), (2.8, 15), (3, 16.5), (4.9, 19), (5, 19.7), (4.8, 20),
                    (4.2, 20), (2, 17.4), (0, 17.4)], 12, "red", axis="z", colours=["red"]*6+["maroon"])
    for f in neck:
        f.pts = [(x, y*.46, z) for x, y, z in f.pts]
    t.add(neck, m.lathe([(0, 17), (1.28, 17), (1.28, 19.4), (0, 19.4)], 8, "cream", axis="z"),
          m.box(-1.55, 1.55, -.38, .38, 19, 20.8, "cream", bevel=.23))
    return metres(t)


def _land(lon, lat):
    # Simplified coastlines in degrees. No political boundaries.
    continents = [
        [(-17, 15), (-10, 29), (0, 36), (12, 37), (12, 33), (32, 31),
         (43, 12), (51, 12), (49, 6), (41, -3), (40, -15), (34, -20),
         (35, -25), (27, -34), (18, -35), (12, -20), (13, -10), (9, 4),
         (1, 6), (-9, 4), (-16, 11)],
        [(43, -24), (45, -15), (51, -12), (48, -25)],
        [(-10, 37), (-9, 43), (1, 44), (-5, 49), (10, 55), (9, 59),
         (24, 71), (42, 66), (70, 73), (115, 76), (178, 67), (163, 55),
         (142, 59), (135, 44), (129, 41), (129, 35), (126, 34), (125, 40),
         (119, 39), (122, 36), (120, 32), (122, 30), (117, 23), (108, 21),
         (106, 20), (109, 15), (109, 11), (105, 9), (103, 12), (100, 14),
         (100, 8), (104, 2), (102, 1), (98, 6), (98, 16), (95, 16),
         (92, 21), (89, 22), (86, 20), (80, 15), (80, 10), (77, 8),
         (74, 14), (72, 20), (69, 21), (66, 25), (57, 25), (51, 28),
         (57, 22), (52, 16), (44, 13), (35, 32), (27, 37), (13, 44), (6, 43)],
        [(-9, 51), (-4, 59), (2, 52)], [(130, 31), (144, 45), (142, 35)],
        [(80, 9), (82, 7), (81, 5), (79, 6)],  # Sri Lanka
        [(95, 6), (101, 3), (106, -5), (103, -6), (96, 1)],  # Sumatra
        [(106, -6), (115, -8), (114, -10), (106, -8)],
        [(109, 2), (117, 7), (119, 1), (116, -4), (110, -3)],  # Borneo
        [(120, 19), (123, 17), (124, 12), (121, 13)],
        [(122, 9), (126, 10), (126, 5), (123, 6)],
        [(130, 0), (152, -9), (135, -9)],
        [(112, -22), (130, -12), (138, -17), (143, -11), (154, -27),
         (148, -39), (131, -31), (115, -35)],
        [(-168, 66), (-145, 71), (-109, 72), (-75, 76), (-80, 59), (-60, 54),
         (-53, 47), (-75, 40), (-82, 26), (-97, 28), (-91, 17), (-78, 9),
         (-86, 9), (-105, 20), (-124, 40), (-129, 54), (-147, 61), (-165, 57)],
        [(-73, 78), (-21, 83), (-20, 71), (-45, 60)],
        [(-81, 9), (-68, 12), (-50, 4), (-35, -6), (-44, -23),
         (-54, -34), (-66, -55), (-74, -51), (-71, -19), (-81, -5)]]
    if lat < -72:
        return "white"
    for coast in continents:
        inside = False
        for (x, y), (u, v) in zip(coast, coast[1:]+coast[:1]):
            if (y > lat) != (v > lat) and lon < x+(u-x)*(lat-y)/(v-y):
                inside = not inside
        if inside:
            return "leaf" if abs(lat) < 13 or abs(lat) > 40 else "lime"
    return "blue"


def globe():
    t = cm("school_globe_a")
    t.add(m.lathe([(0, 0), (8, 0), (8.4, .5), (8, 1), (5, 1.6), (2, 1.9),
                   (1.25, 2.6), (1.25, 5), (0, 5)], 20, "navy", exact=True,
                  colours=["navy"]*2 + ["ochre"] + ["navy"]*3 + ["ochre"]))
    arc = [(14.3*cos(i*pi/32), 14.3*sin(i*pi/32), 0) for i in range(-16, 17)]
    mount = m.path_tube(arc, .66, "ochre", sides=4, up=(0, 0, 1))
    for s in (-1, 1):
        mount += m.tube((0, s*12, 0), (0, s*14.6, 0), .48, "navy", segments=8)
    # Split the cells around South and South-East Asia into thirds.
    # The neighbouring cells share the extra vertices along the border.
    ball = []
    part = m.new_part()

    def point(i, j):
        lon, lat = radians(i*2.5), radians(j*2.5)
        return m.mul((sin(lon)*cos(lat), sin(lat), cos(lon)*cos(lat)), 12.5)

    def detailed(i, j):
        return 24 <= i < 54 and -6 <= j < 12

    for i in range(-72, 72, 3):
        for j in range(-36, 36, 3):
            if detailed(i, j):
                for x in range(i, i+3):
                    for y in range(j, j+3):
                        pts = [point(x, y), point(x+1, y), point(x+1, y+1), point(x, y+1)]
                        ball.append(m.Face(pts, "blue", smooth=True, part=part))
                continue
            rim = []
            for x, y, dx, dy in [(i, j, 1, 0), (i+3, j, 0, 1),
                                 (i+3, j+3, -1, 0), (i, j+3, 0, -1)]:
                if dx and abs(y) == 36:
                    continue
                step = 1 if detailed(i+3*dy, j-3*dx) else 3
                rim.extend(point(x+k*dx, y+k*dy) for k in range(0, 3, step))
            if len(rim) > 4:
                centre = point(i+1.5, j+1.5)
                for a, b in zip(rim, rim[1:] + rim[:1]):
                    ball.append(m.Face([a, b, centre], "blue", smooth=True, part=part))
            else:
                ball.append(m.Face(rim, "blue", smooth=True, part=part))
    # Round the steps at the shore by averaging neighbouring coast points
    # and projecting them back to the sphere.
    edges = {}
    coast = {}
    for f in ball:
        x, y, z = m.norm(m.centroid(f.pts))
        f.sw = _land(degrees(atan2(x, z)), degrees(asin(y)))
        for p, q in zip(f.pts, f.pts[1:]+f.pts[:1]):
            key = tuple(sorted((p, q)))
            if key in edges and edges[key] != (f.sw == "blue"):
                coast.setdefault(p, []).append(q)
                coast.setdefault(q, []).append(p)
            edges[key] = f.sw == "blue"
    rounded = {p: m.mul(m.norm(m.add(m.mul(p, 2), m.centroid(ns))), 12.5) for p, ns in coast.items() if len(ns) == 2}
    for f in ball:
        f.pts = [rounded.get(p, p) for p in f.pts]
    m.rotate(ball, "y", -78)  # keep the Bay of Bengal clear of the meridian hoop
    t.add(m.move(m.rotate(mount + ball, "z", -23.5), dy=19))
    return metres(t)


def abacus():
    t = cm("school_abacus_a")
    for s in (-1, 1):
        x = 14*s
        t.add(m.box(x-1, x+1, 1, 31.5, -1.3, 1.3, "bread", bevel=.37),
              m.box(x-1.5, x+1.5, 0, 1.8, -5.5, 5.5, "wood", bevel=.42))
    for y in (2.4, 30.4):
        t.add(m.box(-13.6, 13.6, y-.86, y+.86, -1.08, 1.08, "sand", bevel=.28))
    for j, left in enumerate((10, 9, 8, 7, 6, 2, 2, 4, 1, 0)):
        y = 4.65 + j*2.6
        t.add(m.tube((-13.5, y, 0), (13.5, y, 0), .16, "steel", segments=6))
        for i in range(10):
            x = -12.1+i*1.8 if i < left else 12.1-(9-i)*1.8
            sw = ("red", "yellow", "tank_rib", "blue", "orange")[j % 5]
            t.add(m.lathe([(0, -.86), (.76, -.86), (1.19, 0), (.76, .86), (0, .86)],
                          7, sw, at=(x, y, 0), axis="x", exact=True, phase=13))
    return metres(t)


def feeder():
    t = cm("yard_bird_feeder_a")
    for a in (0, 90):
        foot = m.box(-29, 29, 0, 5, -3.1, 3.1, "wood_dark", bevel=.8) if a == 0 else []
        for s in (-1, 1):
            if a:
                foot += m.box(*sorted((s*2.6, s*29)), 0, 4.7, -3, 3, "wood_dark", bevel=.6)
            foot += m.bar((s*18, 3, 0), (s*1.8, 22, 0), 2, "wood")
        t.add(m.rotate(foot, "y", a))
    t.add(m.box(-3.5, 3.5, 2, 118, -3.5, 3.5, "wood", bevel=.6))
    for s in (-1, 1):
        t.add(m.bar((0, 99, 0), (s*15, 118, 0), 1.8, "wood_dark"))
    t.add(m.box(-20, 20, 116, 118, -16, 16, "bread", bevel=.5))
    for s in (-1, 1):
        t.add(m.box(-20, 20, 117, 121, s*15-.85, s*15+.85, "wood_dark", bevel=.35),
              m.box(s*19-.8, s*19+.8, 117.3, 121, -14.6, 14.6, "wood_dark", bevel=.32))
        for z in (-12, 12):
            t.add(m.box(s*16-1.4, s*16+1.4, 117, 143, z-1.4, z+1.4, "wood", bevel=.3))
        t.add(m.bar((s*17, 140, -12), (s*17, 140, 12), 1.45, "wood"))
        t.add(m.prism([(0, 150), (s*24, 135), (s*24, 138), (0, 153)], -20, 20,
                      "tank_green", bevel=.44))
        for z in (-18, 18):
            t.add(m.bar((0, 151, z), (s*23, 136.5, z), 1.45, "tank_rib"))
    t.add(m.box(-1.7, 1.7, 150, 154, -20.5, 20.5, "tank_rib", bevel=.7))
    t.add(m.blob((0, 117.3, 0), (13, 4.8, 10), "ochre", jitter=.08))
    for i in range(36):
        r = (i/36)**.5
        t.add(m.blob((12*r*cos(i*2.4), 117.4+4.6*(1-.85*r*r)**.5, 9*r*sin(i*2.4)),
                     (1.15, .88, .83), ("cream", "bread", "wood_dark", "yellow")[i % 4], subdiv=0, jitter=.12, seed=i))
    return metres(t)


THINGS = {
    "gear_plunger_a": plunger,
    "gear_duster_feather_a": duster,
    "gear_laundry_basket_a": laundry,
    "gear_teapot_enamel_a": teapot,
    "gear_colander_a": colander,
    "gear_breadbin_a": breadbin,
    "gear_hot_bottle_a": bottle,
    "school_globe_a": globe,
    "school_abacus_a": abacus,
    "yard_bird_feeder_a": feeder,
}
