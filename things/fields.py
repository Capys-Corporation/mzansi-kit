"""Farm, sport and yard. Work in centimetres until the final settle."""
from math import cos, pi, sin
from random import Random

from kit import mesh as m


def loft(rings, sw, smooth=True, colours=()):
    """Sweep a closed contour through matching sections, with solid end caps."""
    part = m.new_part()
    faces = []
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(a)):
            faces.append(m.Face([a[i-1], a[i], b[i], b[i-1]],
                                colours[k] if colours else sw, smooth=smooth, part=part))
    for ring in (rings[0][::-1], rings[-1]):
        faces.append(m.Face(ring, sw, part=part))
    return m.outward(faces)


def wheel(x, y, z, r, width, hub):
    h = width / 2
    profile = [(0, -h), (.64*r, -h), (.84*r, -h), (r, -.7*h),
               (r, .7*h), (.84*r, h), (.64*r, h), (0, h)]
    return m.lathe(profile, 16, hub, (x, y, z), "x", exact=True,
                   colours=[hub] + ["rubber"]*5 + [hub])


def pivot():
    t = m.Thing("farm_pivot_irrigation_a")
    for x in (-2000, 2000):
        t.add(m.box(x-10, x+10, 61, 86, -218, 218, "galv_dark"),
              m.box(x-26, x+26, 375, 429, -28, 28, "tank_green", 4))
        for s in (-1, 1):
            t.add(wheel(x, 65, s*210, 65, 38, "cream"),
                  m.tube((x, 76, s*191), (x, 411, 0), 10, "steel", 4),
                  m.tube((x, 77, s*80), (x, 244, s*95), 5, "steel", 4),
                  m.tube((x, 76, s*191), (x*.75, 493, 0), 4, "galv_dark", 4))
    main = [(i*250, 420+168*(1-(i/8)**2), 0) for i in range(-8, 9)]
    t.add(m.path_tube(main, 10, "galv", 8, up=(0, 0, 1)))
    for s in (-1, 1):
        rail = [(x, y-248*(1-(x/2000)**2), s*85*(1-(x/2000)**2)) for x, y, z in main]
        t.add(m.path_tube(rail, 4, "steel", 4, up=(0, 0, 1)))
        for i in range(1, 16, 2):
            for j in (i-1, i+1):
                t.add(m.tube(rail[i], main[j], 4, "galv_dark", 4))
            if s == 1:
                x, y, z = rail[i]
                t.add(m.tube((x, y, -z), rail[i], 4, "galv", 4))
    for x, y, z in main[1:-1]:
        t.add(m.path_tube([(x, y, 0), (x, y+25, 0), (x, y+25, 31),
                           (x, 167, 31)], 3, "charcoal", 4, up=(1, 0, 0)),
              m.tube((x, 173, 31), (x, 150, 31), 6, "tank_green", 6, 11))
    return t.scale(.01).settle()


def trailer():
    t = m.Thing("farm_trailer_flat_a")
    for z in (-78, 12):
        t.add(m.tube((-98, 37, z), (98, 37, z), 6, "charcoal"))
        for s in (-1, 1):
            x = 90*s
            t.add(wheel(x, 37, z, 37, 26, "sand"),
                  m.tube((x, 37, z), (109*s, 37, z), 10, "steel", 8, 8),
                  m.box(62*s-6, 62*s+6, 35, 69, z-9, z+9, "charcoal", 2))
            for i in range(6):
                a = pi*i/3
                y, p = 37+16*cos(a), z+16*sin(a)
                t.add(m.tube((101*s, y, p), (106*s, y, p), 2.2, "charcoal", 6))
    for s in (-1, 1):
        t.add(m.box(62*s-6, 62*s+6, 60, 82, -197, 194, "maroon"),
              m.box(106*s-4, 106*s+4, 75, 90, -200, 200, "brick_dark", 1),
              m.tube((62*s, 68, 165), (0, 55, 313), 9, "maroon", 4, phase=45),
              m.box(85*s-12, 85*s+12, 66, 78, -205, -198, "lamp_red", 2))
        for z in (-167, -33, 167):
            t.add(m.box(110*s-3, 110*s+3, 79, 86, z-6, z+6, "lamp_amber", 1))
    for z in (-195, -125, -45, 45, 125, 195):
        t.add(m.box(-105, 105, 64, 83, z-5, z+5, "maroon"))
    for i in range(12):
        x = -102+17*i
        t.add(m.box(x, x+16.9, 82, 90.5, -199, 199, "wood", 1, tone=(i*7 % 5-2)*.07))
    t.add(m.box(-8, 8, 47, 63, 293, 326, "maroon", 2),
          m.lathe([(6, 51), (11, 51), (13, 54), (11, 59), (6, 59)], 8, "steel", (0, 0, 334)),
          m.box(-26, 26, 56, 67, 254, 263, "brick_dark"))
    rng = Random(6)
    for x, z in ((-76, 124), (56, -143), (67, -125), (-37, -86)):
        for _ in range(8):
            a = rng.uniform(-1, 1)
            p = (x+rng.uniform(-11, 11), 90, z+rng.uniform(-9, 9))
            t.add(m.tube(p, m.add(p, (23*sin(a), rng.uniform(2, 6), 32*cos(a))),
                         1.1, rng.choice(["sand", "thatch", "bread"]), 3, .36))
    return t.scale(.01).settle()


def canoe():
    t = m.Thing("sport_canoe_a")
    # From the flat keel across both gunwales and back along the inside.
    rings = []
    for i in range(-10, 11):
        u = abs(i/10)
        w, b, h = 45-44*u**2, 23*u**4, 38+18*u**4
        side = [(w*.54, b), (w*.82, b+5), (w, b+15), (w*.96, h),
                (w*.87, h), (w*.92, b+16), (w*.75, b+8), (w*.5, b+3)]
        rings.append([(s*x, y, i*22.85) for s, seq in ((1, side), (-1, side[::-1])) for x, y in seq])
    hull = loft(rings, "brick")
    for i, f in enumerate(hull[:-2]):
        j = i % 16
        f.sw = "cream" if 5 <= j <= 11 else "wood_dark" if j in (4, 12) else "brick"
    t.add(hull)
    for s in (-1, 1):
        t.add(m.path_tube([r[3 if s == 1 else 12] for r in rings], 2.25, "wood_dark", 4, up=(0, 1, 0)))
        for i in range(4):
            z = 105*s+6*i-9
            reach = .94*(45-44*(z/228.5)**2)
            t.add(m.box(-reach, reach, 26, 30, z-2.9, z+2.9, "wood", .6, tone=.04*i))
        # Short end decks follow the rise and taper of the gunwales.
        deck = []
        for z, w, h in ((182.8, 15.3, 45.4), (205.65, 8.8, 49.8), (228.5, 1, 56)):
            deck.append([(x, h+y, s*z) for x, y in ((-w, -1.6), (w, -1.6), (w, 1), (-w, 1))])
        t.add(loft(deck, "wood_dark", False))
        t.add(m.box(-1.3, 1.3, 23, 56, *sorted((s*226, s*229)), "brick"))
    t.add(m.box(-42, 42, 31, 35, -4, 4, "wood", 1))
    paddle = m.tube((0, 0, -37), (0, 0, 71), 1.8, "wood_dark", 8)
    paddle += m.tube((-6, 0, 70), (6, 0, 70), 2.6, "wood", 8)
    blade = [(-2, -29), (-8, -40), (-10, -71), (-7, -77), (7, -77), (10, -71), (8, -40), (2, -29)]
    paddle += m.prism(blade, -1.5, 1.5, "bread", "y", .7)
    # The blade sits on the rear seat, the shaft on the centre thwart.
    m.move(m.rotate(paddle, "y", 13), 0, 36.4, -43)
    t.add(m.rotate(paddle, "x", -2.8, about=(0, 36.4, 0)))
    return t.scale(.01).settle()


def sprayer():
    t = m.Thing("farm_sprayer_knapsack_a")
    # A kidney-shaped moulding, hollowed towards the wearer's spine.
    outline = [(-14, -10), (14, -10), (17, -8), (18, -5), (18, 7), (16, 10),
               (12, 10), (6, 8), (0, 7), (-6, 8), (-12, 10), (-16, 10), (-18, 7), (-18, -5), (-17, -8)]
    t.add(loft([[(x*k, h, z*k) for x, z in outline]
                for k, h in ((.95, 4), (1, 8), (1, 40), (.96, 44), (.79, 47))], "cream"),
          loft([[(x*k, h, z*k) for x, z in outline]
                for k, h in ((1, 0), (1.05, 1), (1.05, 6), (.97, 8))], "navy"))
    for x, r, h in ((-6, 7, 52), (10, 4, 54)):
        t.add(m.lathe([(0, 45), (r*.85, 45), (r*.85, h-3), (r, h-3),
                       (r, h-.6), (r-.6, h), (0, h)], 9, "maroon", (x, 0, -1),
                      colours=["cream", "cream", "maroon"]))
    t.add(m.path_tube([(-9, 43, 5), (-9, 53, 5), (-6, 56, 5), (6, 56, 5),
                       (9, 53, 5), (9, 43, 5)], 1.5, "navy", 6, up=(0, 0, 1)))
    for s in (-1, 1):
        x = s*10
        strap = [(6, 41), (12, 45), (18, 45), (23, 41), (25, 33), (24, 24), (20, 16), (9, 4)]
        t.add(loft([[(x+u, y+v, z+v) for u, v in ((-2.3, -.43), (2.3, -.43), (2.3, .43), (-2.3, .43))] for z, y in strap], "navy"),
              m.box(x-2.8, x+2.8, 19, 22, 20, 24, "steel", .45))
    t.add(m.tube((-21, 12, 2), (-15, 12, 2), 3.6, "navy", 8),
          m.path_tube([(-20, 12, 2), (-21, 12, 15), (-27, 14, 25), (-27, 14, 34)], 1, "steel", 6),
          m.tube((-27, 14, 27), (-27, 14, 40), 1.65, "maroon", 8),
          m.path_tube([(10, 50, -1), (16, 50, -6), (23, 43, -10), (26, 22, -12),
                       (29, 8, -10), (35, 3, -5), (41, 5, 2), (42, 12, 7), (37, 18, 9),
                       (25, 20, 9), (21, 23, 9)], .79, "charcoal", 6),
          m.tube((21, 21, 9), (21, 37, 9), 1.7, "navy", 8),
          m.box(16, 21, 31, 35, 7, 11, "navy", .6),
          m.tube((21, 36, 9), (21, 81, 9), .64, "steel"),
          m.path_tube([(21, 80, 9), (21, 83, 9), (24, 85, 9), (28, 85, 9)], .75, "steel", 6),
          m.tube((26, 85, 9), (30, 85, 9), 1.1, "maroon", 8, 1.8))
    return t.scale(.01).settle()


def grapes():
    t = m.Thing("farm_crates_grapes_a")
    rng = Random(24)
    for s, sw in ((-1, "tank_green"), (1, "blue")):
        cx, cz = 21*s, 4*s
        crate = m.box(-19.8, 19.8, 0, 1.5, -14.8, 14.8, sw)
        for angle, w, d in ((0, 20, 15), (90, 15, 20)):
            wall = []
            for y, h, lip in ((1, 2, 0), (7, 1.2, 0), (12, 1.8, .45)):
                wall += m.box(-w, w, y, y+h+.25*(angle/90), d-1.3, d+lip, sw)
            for i in range(-3, 4):
                x = (w-1)*i/3
                wall += m.box(x-.94, x+.94, 1.4, 12.6, d-1, d+.2, sw)
            for a in (angle, angle+180):
                crate += m.rotate(m.copy(wall), "y", a)
        # Dark lower bunches under the individual table grapes.
        floor = 11 if s < 0 else 4.5
        crate += m.box(-16, 16, 1, floor, -10, 10, "purple", tone=-.42)
        if s < 0:
            for side in (-1, 1):
                for j in range(10):
                    crate += m.blob((-15+3.33*j, 6+1.6*sin(j*2), side*10.7), (2.25, 2.8, 2.3), "purple", 0, jitter=.07, smooth=True)
        for row in range(3):
            for col in range(4):
                x, z = -13.5+9*col, -8.5+8.5*row
                colour = "lime" if (col+row+s) % 5 == 0 else "purple"
                for i in range(7):
                    a = i*pi/3+.5*row
                    r = 2.74 if i < 6 else 0
                    y = floor + (1.55 if not r else rng.uniform(.1, .9))
                    crate += m.blob((x+r*cos(a), y, z+r*sin(a)), (1.94, 2.12, 1.94),
                                    colour, 0, jitter=.045, seed=10*col+i, smooth=True)
        for x, z in ((-7, -4), (8, 5)):
            crate += m.tube((x, floor, z), (x+3, floor+6, z), .38, "wood", 4)
            leaf = [(0, 0), (1, -3), (3, -2), (5, -4), (5, -2), (9, 0),
                    (5, 2), (5, 4), (3, 2), (1, 3)]
            crate += m.move(m.rotate(m.prism(leaf, 0, .32, "leaf", "y"), "z", -14),
                            x+2, floor+4.9, z)
        t.add(m.move(crate, cx, 0, cz))
    return t.scale(.01).settle()


def hockey():
    t = m.Thing("sport_hockey_set_a")
    # Flat playing face underneath, broad rounded toe curling back to the shaft.
    hook = [(0, -1.6), (19, -2.65), (22, -2.2), (24, -.9), (25, 1.3), (25, 4.1),
            (24, 6.9), (22, 9.4), (19, 11), (16, 11.6), (14.3, 10.8), (14, 9),
            (14.7, 7.6), (17, 6.6), (18.8, 5), (19.1, 3.6), (18.6, 2.4), (17, 1.9), (0, 1.6)]
    for s, sw, trim in ((1, "navy", "sky"), (-1, "maroon", "peach")):
        stick = m.prism(hook, 0, 2.7, sw, "y", .62)
        profile = [(0, -68), (1.6, -68), (1.68, -67.5)]
        colours = [sw, sw]
        for j in range(10):
            profile.extend([(1.56, -67+2.8*j), (1.56, -64.7+2.8*j)])
            colours.extend(["sand", "cream"])
        profile.extend([(1.54, -39), (1.54, -37), (1.34, -36), (1.34, -32),
                        (1.36, -25), (1.4, -23), (1.44, -6), (1.44, -3), (1.44, 5), (0, 5)])
        colours.extend(["cream", trim, sw, sw, trim, "cream", sw, trim, sw, sw])
        stick += m.lathe(profile, 12, sw, (0, 1.68, 0), "x", colours=colours, exact=True)
        t.add(m.move(m.rotate(stick, "y", 0 if s == 1 else 180), 21*s, 0, -10*s))
    t.add(m.blob((25, 3.65, 0), (3.65,)*3, "white", 2, smooth=True))
    return t.scale(.01).settle()


def fishing():
    t = m.Thing("sport_rod_fishing_a")
    # Laid on one side, with the guides and the spinning reel facing forward.
    t.add(m.tube((-105, 3, 0), (107, 3, 0), 1.08, "navy", 8, .27),
          m.lathe([(0, -106), (2.15, -106), (2.15, -103), (1.85, -102),
                   (1.66, -78), (1.3, -77), (1.3, -65), (1.7, -64), (1.6, -53),
                   (1, -52), (0, -52)], 10, "sand", (0, 3, 0), "x", exact=True,
                  colours=["rubber"]*3+["sand"]*2+["steel", "black", "sand", "black", "black"]),
          m.path_tube([(-71, 3, 0), (-74, 3, 7), (-78, 3, 10), (-73, 3, 12)], 1.1, "charcoal", 6),
          m.lathe([(0, -77), (2.9, -75), (3, -70), (3.6, -69), (3.6, -68),
                   (2.6, -68), (2.6, -64), (3.4, -64), (3.4, -63), (0, -62)], 8, "steel",
                  (0, 3.6, 11), "x", colours=["navy"]*3+["steel", "steel", "sky", "steel", "steel", "navy"]),
          m.path_tube([(-73, 5, 11), (-73, 9, 11), (-78, 9, 15), (-78, 13, 15)], .55, "steel", 6),
          m.tube((-78, 10, 15), (-78, 14, 15), 1, "wood_dark"))
    line = [(-64, 3, 12)]
    for i, x in enumerate((-36, 4, 38, 66, 89, 107)):
        r = 2.4-.34*i
        z = 1+1.33*r
        line.append((x, 3, z))
        t.add(m.lathe([(r, -.27), (r+.38, -.27), (r+.38, .27), (r, .27)], 10, "steel",
                      (x, 3, z), "x", exact=True),
              m.tube((x-3, 3, 0), (x, 3, z-r), .38, "charcoal"),
              m.tube((x-4, 3, 0), (x-1, 3, 0), 1-.1*i, "navy"))
    t.add(m.path_tube(line, .1, "galv", 4))
    # The butt rests on the ground and the tip falls back down past the reel.
    for f in t.nodes[t.name]:
        f.pts = [(x, y - max(0, (-77-x)*.0294, (x+30)*.012), z) for x, y, z in f.pts]
    rod = list(t.nodes[t.name])
    # Hinged lid and compartment tray.
    t.add(m.box(-22.3, 22.3, 0, 3, 11.6, 35.4, "tank_green", 1),
          m.box(-19.4, 19.4, 2, 9, 15.4, 31.6, "cream", .8),
          m.box(-22, 22, .8, 12, 33, 35, "tank_green"),
          m.box(-22, 22, 1, 12, 12, 14, "tank_green"),
          m.box(-5, 5, 5, 11, 34, 36, "ochre", .5))
    lid = m.box(-22, 22, 0, 23, -3, 0, "tank_green", 1)
    lid += m.box(-20, 20, 2, 21, -.8, .9, "tank_rib", .6)
    lid += m.path_tube([(-8, 11, -2), (-8, 11, -7), (8, 11, -7), (8, 11, -2)], 1, "cream", 6)
    t.add(m.move(m.rotate(lid, "x", -19), 0, 11, 14))
    for x in (-21, -7, 7, 21):
        t.add(m.box(x-.8, x+.8, 2, 11.4, 13.6, 33.4, "tank_green"))
    for x, sw in ((-14, "orange"), (0, "red"), (14, "lime")):
        t.add(m.lathe([(0, -9), (.4, -9), (.5, -4), (2.3, -2), (2.6, 1), (1.8, 3),
                       (.45, 4), (.36, 8), (0, 8)], 10, sw, (x, 11, 23), "z", exact=True,
                      colours=["navy", "navy", "white", "white", sw, sw, sw, sw]))
    t.scale(.01).settle()
    # Rest the two independent objects on the same plane.
    for group in (rod, t.nodes[t.name][len(rod):]):
        m.move(group, dy=-min(p[1] for f in group for p in f.pts))
    return t


def golf():
    t = m.Thing("sport_golf_bag_a")
    body = m.lathe([(0, 0), (12, 0), (12.5, 2), (12.5, 7), (11, 9), (10, 52),
                    (11.7, 73), (12, 82), (13, 83), (13, 88), (10, 88), (9, 74), (0, 73)],
                   16, "navy", colours=["rubber"]*3+["sand", "navy", "navy", "maroon",
                                            "cream", "navy", "sand", "interior", "black"], exact=True)
    for x, y, z, w, h, d in ((0, 32, 11, 17, 41, 10), (-10, 26, 0, 10, 31, 16),
                             (0, 65, 11, 16, 14, 9)):
        body += m.box(x-w/2, x+w/2, y-h/2, y+h/2, z-d/2, z+d/2, "maroon", 3)
        body += m.box(x-w/2+2, x+w/2-2, y+2, y+3, z+d/2-2, z+d/2+.6, "sand")
    sling = [(-10, 77), (-17, 73), (-25, 61), (-29, 49), (-29, 39), (-26, 30), (-14, 19)]
    body += m.strip([(y, x) for x, y in sling], 1.2, -3, 3, "wood", lambda y, x, z: (x, y, z))
    for i, (x, z, h) in enumerate(((-6, 2, 122), (-4, -5, 115), (1, 5, 107),
                                    (5, -4, 111), (6, 2, 102), (0, -1, 99))):
        a, b = 1.62*x, 1.65*z
        body += m.tube((x*.8, 72, z*.8), (a, h, b), .81, "steel", 6, .57)
        body += m.tube((a, h-2, b), (a, h+2, b), 1, "charcoal")
        if i < 2:
            head = m.blob((-3, 2, 0), (6-i, 3.6, 4.6-i), "navy" if not i else "maroon",
                          low_sw="steel", smooth=True)
        elif i == 5:
            head = m.box(-5, 5, 0, 2.4, -1.5, 1.5, "charcoal", .5)
        else:
            head = m.prism([(-1, 0), (2, 0), (8, 1), (9, 4.8), (7, 5.5), (0, 3)],
                           -1.3, 1.3, "galv", bevel=.48)
        body += m.move(m.rotate(head, "y", (21, -26, -40, 32, -12, 85)[i]), a, h, b)
    t.add(m.move(m.rotate(body, "z", -22), 0, 4.5, 0))
    for s in (-1, 1):
        t.add(m.tube((36, 69, 6*s), (60, 1, 24*s), 1.05, "steel"),
              m.tube((60, .6, 24*s), (59, 5, 23*s), 1.8, "rubber"),
              m.tube((48, 35, 15*s), (8, 8, 4*s), .51, "charcoal", 5))
    return t.scale(.01).settle()


def picnic():
    t = m.Thing("yard_basket_picnic_a")
    # Single double-sided blanket with a rippled hem. Adjacent checks share edges.
    part = m.new_part()
    cloth = []
    def point(i, j, layer):
        x, z = 7*i-42, 7*j-35
        edge = max(0, abs(x)-23, abs(z)-16)/19
        return (x+edge*sin(j*2), .26*layer+edge*(1.25+1.2*sin(i*2+j*1.7)), z+edge*cos(i*2))

    for i in range(12):
        for j in range(10):
            sw = ("cream", "peach", "brick")[(i%2)+(j%2)]
            corners = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            a, b = [[point(x, z, k) for x, z in corners] for k in (0, 1)]
            cloth.extend([m.Face(a, sw, part=part), m.Face(b[::-1], sw, part=part)])
            for k, hem in enumerate((j == 0, i == 11, j == 9, i == 0)):
                if hem:
                    n = (k+1)%4
                    cloth.append(m.Face([a[n], a[k], b[k], b[n]], sw, part=part))
    t.add(cloth, m.box(-21, 21, .15, 2, -15, 15, "wood", .6))
    for angle, w, d in ((0, 21, 15), (90, 15, 21)):
        wall = []
        for i in range(-w+1, w, 3):
            wall += m.box(i-.65, i+.65, 1, 19.1, d-1.1, d+.15, "wood")
        n = 10 if w == 21 else 6
        for row in range(6):
            y = 1.3+row*3.22
            path = []
            for i in range(n+1):
                x = -w + 2*w*i/n
                z = d+.43*(-1)**(row+i)
                path.append([(x, y+h, z+v) for h, v in ((0, -.8), (3.18, -.8), (3.18, .4), (0, .4))])
            wall += loft(path, "sand" if row%2 else "bread")
        for a in (angle, angle+180):
            t.add(m.rotate(m.copy(wall), "y", a))
    for s in (-1, 1):
        t.add(m.box(-21.8, 21.8, 20, 22, s*15-2, s*15+2, "wood", .4),
              m.box(s*21-1, s*21+1, 20.2, 21.8, -15, 15, "wood", .4))
    t.add(m.path_tube([(0, 18, -15), (0, 33, -15), (0, 42, -12), (0, 47, -6),
                       (0, 48, 0), (0, 47, 6), (0, 42, 12), (0, 33, 15), (0, 18, 15)],
                      1.35, "wood", 6, up=(1, 0, 0)),
          m.box(-1.4, 1.4, 20, 23, -15, 15, "wood_dark"))
    for angle in (0, -102):
        lid = m.box(-21, -.6, 0, 1.6, -15, 15, "thatch", .45)
        for j in range(6):
            lid += m.box(-20, -1, 1, 2.45, -14.3+4.9*j, -10.3+4.9*j, "thatch", tone=.13)
        for x in (-18, -4):
            lid += m.box(x-1, x+1, .8, 2.6, -14, 14, "wood")
        t.add(m.move(m.rotate(lid, "z", angle), 0, 21.8, 0))
    t.add(m.box(1, 19, 1, 16, -13, 13, "cream", 2))
    for z, sw in ((4, "sky"), (11, "maroon")):
        t.add(m.lathe([(0, 15), (2.95, 15), (3.6, 24), (3.2, 24), (2.6, 16), (0, 16)],
                      14, sw, (12, 0, z), colours=[sw, sw, "cream", "interior", "interior"], exact=True))
    loaf = m.blob((0, 0, 0), (5, 10, 5), "bread", 1, smooth=True)
    for h in (1, 4, 7):
        loaf += m.move(m.rotate(m.blob((0, 0, 0), (.65, .64, 2.85), "sand", 1, smooth=True), "x", 17), 4.65*(1-(h/10)**2)**.5, h, 0)
    t.add(m.move(m.rotate(loaf, "z", -22), 12, 21, -6))
    return t.scale(.01).settle()


def mower():
    t = m.Thing("yard_mower_a")
    deck = [(-22, -31), (22, -31), (22, -18), (25, -11), (25, 9), (21, 18),
            (21, 29), (16, 33), (-16, 33), (-21, 29), (-21, 18), (-25, 9), (-25, -11), (-22, -18)]
    t.add(m.prism(deck, 5, 15, "jac_deep", "y", 1.7),
          m.lathe([(0, 14), (23, 14), (21, 18), (15, 19), (0, 19)], 10, "jac_deep"))
    for z, r in ((-25, 12), (24, 9)):
        t.add(m.tube((-26, r, z), (26, r, z), 1.8, "steel"))
        for s in (-1, 1):
            t.add(wheel(s*25, r, z, r, 5.5, "cream"),
                  m.tube((s*27, r, z), (s*29, r, z), r*.31, "jac_deep", 8))
    # Finned cylinder, exhaust shield, petrol tank and recoil starter.
    t.add(m.box(-12, 12, 17, 30, -13, 12, "charcoal", 2),
          m.box(-10, 10, 21, 30, 8, 17, "steel", 1.6),
          m.box(-14, 14, 28, 38, -15, 6, "cream", 3),
          m.tube((-8, 36, -8), (-8, 40, -8), 3.7, "charcoal", 8))
    for x in range(-7, 8, 3):
        t.add(m.box(x-.67, x+.67, 23, 28, 16, 17.8, "charcoal"))
    for y in (21, 24, 27):
        t.add(m.box(9, 15, y, y+1, -7, 7, "galv_dark"))
    t.add(m.lathe([(0, 33), (11, 33), (11, 38), (9, 41), (5, 41), (4, 42), (0, 42)],
                  10, "navy", (1, 0, 3), colours=["navy"]*3+["charcoal", "navy", "navy"]))
    for i in range(12):
        t.add(m.move(m.rotate(m.box(-.63, .63, 40, 41.6, 5.6, 8.7, "navy"), "y", 30*i), 1, 0, 3))
    # Canvas catcher tapers to the rear, under a rigid hinged cover.
    bag = []
    for z, w, base, top in ((-24, 15, 10, 26), (-38, 19, 7, 34),
                            (-62, 18, 5, 33), (-77, 16, 9, 31)):
        contour = [(-w+3, base), (w-3, base), (w, base+4), (w-1, top-2),
                   (w-4, top), (-w+4, top), (-w+1, top-2), (-w, base+4)]
        bag.append([(x, y, z) for x, y in contour])
    t.add(loft(bag, "interior", False),
          m.prism([(-78, 29), (-77, 34), (-36, 37), (-25, 27), (-36, 31)],
                  -19, 19, "navy", "x", 1),
          m.path_tube([(0, 34, -62), (0, 41, -62), (0, 41, -47), (0, 34, -47)], 1.3, "rubber", 6))
    for s in (-1, 1):
        x = 20*s
        t.add(m.path_tube([(x, 12, -22), (x, 24, -24), (x, 58, -58),
                           (x, 94, -103), (x, 99, -117)], 1.4, "steel", 6, up=(1, 0, 0)),
              m.tube((18*s, 58, -58), (23*s, 58, -58), 3, "jac_deep", 8))
    t.add(m.tube((-21, 99, -117), (21, 99, -117), 2, "rubber", 8),
          m.path_tube([(-20, 93, -102), (-17, 104, -114), (17, 104, -114),
                       (20, 93, -102)], .73, "maroon", 6),
          m.tube((6, 37, -4), (20, 70, -73), .42, "sand"),
          m.tube((15, 70, -73), (24, 70, -73), 1.5, "charcoal", 8))
    return t.scale(.01).settle()


THINGS = {
    "farm_sprayer_knapsack_a": sprayer,
    "farm_crates_grapes_a": grapes,
    "farm_pivot_irrigation_a": pivot,
    "farm_trailer_flat_a": trailer,
    "sport_canoe_a": canoe,
    "sport_hockey_set_a": hockey,
    "sport_rod_fishing_a": fishing,
    "sport_golf_bag_a": golf,
    "yard_basket_picnic_a": picnic,
    "yard_mower_a": mower,
}
