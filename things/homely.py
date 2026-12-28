"""Home, yard and school, in centimetres."""
from math import sin, cos, pi, tau
from random import Random

from kit import mesh as m
from things.common import cm, metres


def fabric(rows, cols, point, colour):
    """Sew two gridded surfaces together at their four hems."""
    part = m.new_part()
    faces = []

    def patch(i, j, corners):
        pts = [point(*p) for p in corners]
        for k in (1, 2):
            faces.append(m.Face([pts[0], pts[k], pts[k+1]], colour(i, j), smooth=True, part=part))

    for i in range(rows):
        for j in range(cols):
            cell = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            for s in (1, -1):
                patch(i, j, [(a, b, s) for a, b in cell[::s]])
            for a, b in zip(cell, cell[1:]+cell[:1]):
                if any(a[k] == b[k] and a[k] in (0, limit) for k, limit in enumerate((rows, cols))):
                    patch(i, j, [(*b, 1), (*a, 1), (*a, -1), (*b, -1)])
    return m.outward(faces)


def horse():
    t = cm("gear_clothes_horse_a")
    for s in (-1, 1):
        for d in (-1, 1):
            x = s*(53+d*1.25)
            t.add(m.tube((x, 1, d*32), (x, 96, -d*32), 1.35, "white"),
                  m.tube((x, 1, d*32), (x, 6, d*28.63), 1.8, "navy"))
        t.add(m.tube((s*50, 48.5, 0), (s*56.6, 48.5, 0), 2, "navy"),
              m.tube((53*s, 96, -34), (53*s, 96, 34), 1.8, "navy"))
        t.add(m.tube((-54, 96, 32*s), (54, 96, 32*s), 1, "white"))
    for z in range(-24, 25, 8):
        t.add(m.tube((-53, 96, z), (53, 96, z), .65, "white"))
    for x, z, width, drop, base, trim in [(-26, 24, 44, 62, "sky", "navy"),
                                         (22, 8, 39, 46, "yellow", "cream"),
                                         (-5, -24, 58, 71, "seat", "cream")]:
        def point(i, j, s):
            u = j/6-1
            a = min(pi, max(0, (i-5)*pi/4))
            v = [1, .94, .91, .86, .49, 0, 0, 0, 0, 0, .49, .86, .91, .94, 1][i]
            r = .78 + .29*s + v*(2.1+1.35*sin(9*u+x+v))
            return (x+width*u*(.5-.025*v)+v*sin(x),
                    96+r*sin(a)-v*(drop-(9 if i > 9 else 0)+2*sin(6*u)+3*u),
                    z+r*cos(a)+v*1.3*sin(u*6))
        t.add(fabric(14, 12, point, lambda i, j: trim if i in (1, 12) else base))
    return metres(t)


def hammock():
    t = cm("yard_hammock_a")
    t.add(m.box(-102, 102, 9, 17, -4, 4, "wood_dark", bevel=1))
    for s in (-1, 1):
        x = s*84
        t.add(m.box(x-5, x+5, 0, 10, -57, 57, "wood", bevel=1))
        for d in (-1, 1):
            t.add(m.tube((s*88, 12, d*7), (s*157, 132, d*7), 4.6, "wood", 4, smooth=False, phase=45),
                  m.tube((x, 6, d*44), (s*108, 47, d*7), 2.3, "wood_dark"))
        for a, h in [(89, 14), (153, 125)]:
            t.add(m.tube((s*a, h, -12), (s*a, h, 12), 2.4, "charcoal"))
        t.add(m.tube((s*106, 89, -52), (s*106, 89, 52), 2, "sand", 8))
        for j in range(-5, 6):
            t.add(m.tube((s*153, 125, 0), (s*106, 89, j*9.4), .58, "cream", 5, exact=True))

    def point(i, j, s):
        u, v = i/8-1, j/10-1
        sag = 1-u*u
        return (106*u, 89-48*sag+sag*(17*v*v+1.7*cos(5*pi*v))+.55*s, 49*v*(1-.19*sag))

    bands = ["maroon", "seat", "orange", "yellow", "cream", "teal", "navy", "sky", "teal", "cream"]
    t.add(fabric(16, 20, point, lambda i, j: bands[min(j, 19-j)]))
    return metres(t)


def clock():
    t = cm("gear_alarm_clock_a")
    t.add(m.lathe([(0, -3), (5.1, -3), (5.8, -2.55), (6, -2), (6, 2.1),
                   (5.65, 2.65), (5.25, 2.65), (5.1, 2.05), (0, 2.05)],
                  40, "maroon", (0, 7, 0), "z", colours=["maroon"]*4+["ochre", "yellow", "wood", "cream"]))
    for i in range(12):
        w = .19 if i%3 == 0 else .12
        t.add(m.rotate(m.box(-w, w, 11.6-5*w, 11.74, 1.95, 2.26, "navy"), "z", i*30, (0, 7, 0)))
    # 10:10. The hour hand has travelled five degrees past ten.
    for angle, length, w, z, sw in [(55, 2.9, .27, 2.48, "navy"), (-60, 3.86, .16, 2.76, "maroon")]:
        hand = m.prism([(-w, -.65), (w, -.65), (w, length-.45), (0, length), (-w, length-.45)], z-.17, z, sw)
        t.add(m.move(m.rotate(hand, "z", angle), 0, 7))
    t.add(m.tube((0, 7, 1.9), (0, 7, 2.99), .39, "ochre", 10))
    for s in (-1, 1):
        t.add(m.tube((s*2.5, 2.4, .85), (s*3.9, .29, 2.05), .44, "ochre", 7, r1=.68))
        bell = m.lathe([(0, .95), (1.2, .7), (2.25, -.45), (2.55, -.45), (2.45, .35),
                        (2, 1.24), (1.15, 1.84), (0, 2)], 20, "maroon", exact=True,
                       colours=["wood_dark", "wood_dark", "yellow", "ochre", "maroon"])
        bell += m.tube((0, -2, 0), (0, 2.27, 0), .36, "ochre", 8)
        t.add(m.move(m.rotate(bell, "z", -s*33), s*3.84, 12.9))
        t.add(m.tube((s*2.4, 7, -2.8), (s*2.4, 7, -3.78), .48, "steel", 7),
              m.box(s*2.4-1, s*2.4+1, 6.6, 7.4, -4, -3.45, "ochre", bevel=.13))
    t.add(m.tube((0, 3, -1.9), (0, .35, -3.55), .56, "ochre", 7),
          m.tube((0, 12, 0), (0, 14, 0), .13, "steel"),
          m.tube((-.92, 14, 0), (.92, 14, 0), .45, "charcoal", 7),
          m.path_tube([(-3, 13, -1), (-2, 15.8, -1), (-1.45, 16.2, -1),
                       (1.45, 16.2, -1), (2, 15.8, -1), (3, 13, -1)], .17, "ochre", sides=6))
    return metres(t)


def frames():
    t = cm("gear_picture_frames_a")
    for i, (x, w, h, angle, wood, sky, ridge, near) in enumerate([
            (-17.7, 16, 21, 16, "wood", "peach", "maroon", "purple"),
            (0, 18, 14, 0, "wood_dark", "sky", "navy", "teal"),
            (15.9, 12, 17, -18, "ochre", "jac_light", "jac_deep", "navy")]):
        a, b = w/2-2, h-2
        sun = m.ngon(a*(.45 if i != 1 else -.53), b*.77, 1.25, 18)
        hills = [[(-1, .47), (-.52, .66), (.12, .38), (.62, .5), (1, .42)],
                 [(-1, .39), (-.38, .43), (-.15, .64), (.53, .64), (.76, .44), (1, .55)],
                 [(-1, .52), (-.38, .67), (.43, .33), (1, .44)]][i]
        land = [(-a, 2), (a, 2)] + [(a*u, 2+(b-2)*v) for u, v in reversed(hills)]
        shore = [(-a, 2), (a, 2), (a, b*.32), (a*.14, b*.39), (-a, b*.28)]
        paint = [(sky, [m.rect(-a, 2, a, b)]), ("lamp_white", [sun]), (ridge, [land]), (near, [shore])]
        if i == 1:
            paint += [("glass", [m.rect(-4, 2.7, 2, 3)]), ("cream", [m.rect(-5, 3.35, -2, 3.6)])]
        pic = m.prism(m.rect(-w/2+.5, .5, w/2-.5, h-.5), -.85, .35, "cream", paint_hi=dict(regions=paint))
        pic += m.frame(-w/2+1.22, w/2-1.22, 1.22, h-1.22, -.65, 1, 1.22, wood)
        pic += m.frame(-w/2+1.66, w/2-1.66, 1.66, h-1.66, -.25, .7, .49, "sand")
        pic += m.box(-1.65, 1.65, .35, h*.61, -1.42, -.68, "wood_dark", bevel=.15)
        m.rotate(pic, "x", -10)
        # Splayed easel leg from the hinge to the table.
        pic += m.prism([(-.95-h*.1, h*.56), (-2-h*.1, h*.56), (-h*.47, -sin(pi/18)),
                        (-h*.47+1, -sin(pi/18))], -1.5, 1.5, wood, axis="x")
        pic += m.tube((-1.94, h*.55, -1.23-h*.1), (1.94, h*.55, -1.23-h*.1), .45, "ochre")
        t.add(m.move(m.rotate(pic, "y", angle), x, 0, 0 if i == 1 else -3))
    return metres(t)


def knives():
    t = cm("gear_knife_block_a")
    t.add(m.box(-8, 8, 0, 2, -12, 9, "wood_dark", bevel=.55))
    # Triangular heel carries the weight of the forward leaning block.
    t.add(m.prism([(-1.6, 1.5), (7.8, 1.5), (6.3, 4), (2.7, 11)], -5.7, 5.7,
                  "wood", axis="x", bevel=.48))
    # Cut the bottom level. The blade slots and grips share a 26 degree rake.
    block = m.box(-7.25, 7.25, -4, 21, -4.7, 4.7, "bread", bevel=.55)
    for f in block:
        f.pts = [(x, y if y > 0 else y+4+.488*z, z) for x, y, z in f.pts]
    for z, xs, depth in [(-2.35, [-4.6, 0, 4.6], 3.35), (2.2, [-2.4, 2.4], 2.7)]:
        for x in xs:
            rise = 8 if x == 4.6 else 0
            h = 21.4+rise
            d = depth*.42
            knife = m.box(-.53, .53, 20.8, 21.54, -depth*.57, depth*.57, "wood_dark", bevel=.15)
            knife += m.prism([(-depth*.48, 20), (depth*.48, 20), (depth*.48, h+.42),
                              (-depth*.48, h+.42)], -.14, .14, "galv", axis="x")
            knife += m.box(-.97, .97, h, h+1.3, -d-.28, d+.28, "steel", bevel=.25)
            grip = [(-d, 1), (d, 1), (.77*d, 3), (d, 7), (d+.17, 10), (d, 11.8),
                    (-d-.4, 11.45), (-d, 10), (-.81*d, 5)]
            knife += m.move(m.prism(grip, -.91, .91, "charcoal", axis="x", bevel=.31), 0, h)
            for y in (2.65, 6.4, 10):
                knife += m.tube((-1, h+y, 0), (1, h+y, 0), .31, "galv", 8, exact=True)
            block += m.move(knife, x, 0, z)
    t.add(m.move(m.rotate(block, "x", 26), 0, 1.46, -6))
    return metres(t)


def tray(w, d, h, sw):
    faces = m.box(-w, w, 0, .68, -d, d, sw, bevel=.22)
    for s in (-1, 1):
        faces += m.box(-w, w, .4, h, s*(d-.35)-.35, s*(d-.35)+.35, sw, bevel=.13)
        faces += m.box(s*(w-.35)-.35, s*(w-.35)+.35, .39, h-.06, -d+.63, d-.63, sw, bevel=.14)
    return faces


def sewing():
    t = cm("gear_sewing_box_a")
    t.add(tray(15, 9, 7, "wood"))
    for s in (-1, 1):
        t.add(m.move(tray(7.45, 9, 4, "bread"), 19*s, 7.5))
        for d in (-1, 1):
            for x in (2.5, 11):
                t.add(m.tube((x*s, 4, d*9.33), ((x+11.5)*s, 9.5, d*9.33), .78, "wood_dark"))
                for a, y in [(x, 4), (x+11.5, 9.5)]:
                    t.add(m.tube((a*s, y, d*8.55), (a*s, y, d*10.35), .47, "ochre"))
        t.add(m.box(-.9, .9, 3, 19, s*9.38-.6, s*9.38+.6, "wood_dark", bevel=.28))
    t.add(m.tube((0, 18.7, -10), (0, 18.7, 10), 1.1, "wood", 8))
    for i, sw in enumerate(["navy", "pink", "teal", "cream", "red", "jac"]):
        t.add(m.lathe([(0, 8), (2.4, 8), (2.4, 8.6), (2, 8.6), (2, 13.5), (2.4, 13.5),
                       (2.4, 14.1), (.64, 14.1), (.64, 11), (0, 11)], 12, "sand",
                      (-22+6*(i%2), 0, 5.4*(i//2-1)), exact=True,
                      colours=["sand"]*3+[sw]+["sand"]*3+["wood_dark"]*2))
    t.add(m.blob((19, 10, -3), (5, 4.35, 4.7), "seat", smooth=True))
    for i, sw in enumerate(["yellow", "sky", "cream", "navy", "lime"]):
        p = (19+3.2*cos(4*i), 16+sin(i), -3+3*sin(4*i))
        t.add(m.tube((19, 10, -3), p, .09, "steel", 4), m.blob(p, (.51,)*3, sw, subdiv=0))
    # A folded scrap under the scissors keeps both bows visible over the lip.
    t.add(m.box(12.6, 25.6, 8, 10.59, 1.55, 8.1, "cream", bevel=.64))
    for s in (-1, 1):
        t.add(m.lathe([(1.03, 10.5), (1.5, 10.5), (1.5, 11.08), (1.03, 11.08)],
                      14, "navy", (15, 0, 4.5+s*1.55), exact=True),
              m.prism([(16, 4.5+s*1.6), (16, 4.5+s*.7), (24.9, 4.5-s*1.28),
                       (19, 4.5+s*.42)], 10.64+s*.23, 11.07+s*.23, "steel", axis="y"))
    t.add(m.tube((20, 10.5, 4.5), (20, 11.62, 4.5), .41, "ochre"))
    for i, sw in enumerate(["cream", "sky", "jac_light", "teal"]):
        x = -6 if i < 2 else 6
        t.add(m.rotate(m.box(x-4.7, x+4.7, .55+i%2*3, 3.8+i%2*3, -7, 7, sw, bevel=1), "y", 4*(-1)**i))
    return metres(t)


def compost():
    t = cm("yard_compost_a")
    for x in (-47, 47):
        for z in (-44, 44):
            t.add(m.box(x-3, x+3, 0, 96, z-3, z+3, "wood_dark", bevel=.7))
    for i in range(7):
        y = 3+i*13
        sw = ["wood", "thatch", "wood"][i%3]
        for s in (-1, 1):
            t.add(m.box(50*s-1.4, 50*s+1.4, y, y+10, -47, 47, sw, tone=-.04*i))
            if s == 1 and i >= 3:
                continue
            t.add(m.box(-50, 50, y, y+10, 47*s-1.45, 47*s+1.45, sw))
            for x in (-46, 46):
                t.add(m.tube((x, y+5, 48*s), (x, y+5, 49.3*s), 1.1, "charcoal", 5))
    # A cutaway at the front reveals alternating green and brown layers.
    for i, sw in enumerate(["bark", "wood_dark", "leaf_dark", "skin_deep", "thatch", "wood_dark"]):
        y = i*10
        front = 42-max(0, i-2)*6
        edge = [(x, front+4*sin(.2*x+i)+2*cos(.33*x-i)) for x in range(40, -45, -8)]
        layer = m.prism([(-47, -46), (47, -46), (47, front-6), *edge, (-47, front-7)],
                        y, y+15, sw, axis="y")
        for face in layer:
            face.pts = [(x*(.92-.068*i), h+min(3, h)*sin(.23*x+.17*z+i), z*(.92-.068*i)) for x, h, z in face.pts]
        t.add(layer)
    t.add(m.blob((0, 57, -9), (44, 24, 36), "wood_dark", jitter=.025))
    rng = Random(28)
    for i in range(36):
        x, z = rng.uniform(-36, 36), rng.uniform(-34, 17)
        y = max(64, 57+22*(max(0, 1-(x/49)**2-((z+9)/39)**2))**.5)
        sw = rng.choice(["leaf", "leaf_dark", "ochre", "thatch", "bark"])

        def blade(k, j, s):
            return ((k-1.5)*6, (k-1.5)**2+abs(j-1)*2+s*.58, (j-1)*[1, 5, 5, .7][k])

        leaf = m.rotate(fabric(3, 2, blade, lambda k, j: sw), "z", rng.uniform(-32, 32))
        t.add(m.move(m.rotate(leaf, "y", rng.uniform(0, 360)), x, y-1, z))
    for x, y, z, angle in [(-22, 78, 0, 32), (18, 78, -19, -48), (9, 79, 6, 64), (-8, 78, -24, 126)]:
        def curl(k, j, s):
            a = (k-3)*.54
            return (9*sin(a), 5-(9+s)*cos(a), (j-.5)*5+1.4*k)

        peel = fabric(6, 1, curl, lambda k, j: "yellow")
        t.add(m.move(m.rotate(peel, "y", angle), x, y, z))
    fork = m.box(-11, 11, 0, 4, -1.6, 1.6, "charcoal", bevel=.7)
    for x in (-9, -3, 3, 9):
        fork += m.tube((x, 2, 0), (x, -27, 4), 1.36, "charcoal", r1=.63)
    fork += m.tube((0, 2, 0), (0, 15, 0), 3, "charcoal", r1=2.1)
    fork += m.tube((0, 13, 0), (0, 71, 0), 1.94, "sand")
    fork += m.path_tube([(-6, 82, 0), (-6, 76, 0), (0, 69, 0), (6, 76, 0), (6, 82, 0)], 1.65, "charcoal", sides=6)
    fork += m.tube((-7.5, 82, 0), (7.5, 82, 0), 2, "seat")
    t.add(m.move(m.rotate(fork, "z", -13), 28, 81, 11))
    return metres(t)


def chime():
    t = cm("yard_wind_chime_a")
    t.add(m.box(-17, 17, 0, 4, -17, 17, "wood_dark", bevel=1),
          m.box(-14, 14, 3, 7, -14, 14, "wood", bevel=.8),
          m.box(-13, -7, 6, 132, -3, 3, "wood", bevel=.6),
          m.box(-14, 19, 125, 130, -2.6, 2.6, "wood_dark", bevel=.5),
          m.tube((-10, 103, 0), (6, 127, 0), 1.6, "wood_dark"),
          m.path_tube([(14, 127, 0), (14, 119, 0), (13, 117, 0), (10, 117, 0),
                       (9, 119, 0), (9, 121, 0)], .75, "charcoal", sides=6))
    for i, bottom in enumerate([58, 44, 51, 40, 55, 47]):
        a = i*tau/6+.25
        x, z = 11+9*cos(a), 9*sin(a)
        if i%2 == 0:
            t.add(m.tube((11, 117.5, 0), (x, 101, z), .35, "cream"))
        t.add(m.tube((x, 100, z), (x, 91, z), .34, "wood_dark"),
              m.tube((x-1.5, 91.5, z), (x+1.5, 91.5, z), .35, "ochre"),
              m.lathe([(1.31, bottom), (1.73, bottom), (1.73, 94), (1.31, 94)], 14,
                      "galv", (x, 0, z), exact=True, colours=["steel", "galv", "steel", "charcoal"]))
    t.add(m.lathe([(0, 99), (11, 99), (12, 100), (12, 102), (10, 103), (0, 103)], 24,
                  "wood", (11, 0, 0), colours=["wood_dark", "wood", "ochre", "wood"]),
          m.tube((11, 101, 0), (11, 28, 0), .4, "wood_dark"),
          m.tube((11, 63, 0), (11, 66, 0), 6.7, "wood", 12),
          m.blob((11, 34, 0), (2, 2.7, 2), "ochre", smooth=True),
          m.prism([(11, 31), (16, 24), (11, 14), (6, 24)], -.74, .74, "teal", bevel=.43))
    return metres(t)


def microscope():
    t = cm("school_microscope_a")
    t.add(m.prism([(-7, -10), (7, -10), (8, 8), (6, 10), (-6, 10), (-8, 8)],
                  0, 3, "cream", axis="y", bevel=.87))
    t.add(m.lathe([(0, 2.6), (4, 2.6), (4, 4.5), (3.5, 5), (2.5, 5), (2, 4.64), (0, 4.64)],
                  20, "charcoal", (0, 0, 2), exact=True, colours=["charcoal"]*4+["steel", "lamp_white"]))
    arm = [(-9, 2), (-4, 2), (-4, 16), (-3, 19), (0, 20.6), (3.8, 20.6),
           (3.8, 25), (-2, 25), (-6, 23.4), (-9, 20), (-10, 16)]
    t.add(m.prism(arm, -2.6, 2.6, "cream", axis="x", bevel=.57))
    for s in (-1, 1):
        t.add(m.tube((s*2.3, 13, -6.5), (s*4.5, 13, -6.5), 3.23, "charcoal", 12),
              m.tube((s*4.4, 13, -6.5), (s*5.74, 13, -6.5), 1.7, "steel", 9),
              m.tube((s*5.6, 13, -6.5), (s*6, 13, -6.5), .88, "charcoal", 8))
        t.add(m.box(s*3.2-.42, s*3.2+.42, 11, 11.76, -2.45, 3.2, "steel", bevel=.13),
              m.tube((s*3.2, 11.3, -2), (s*3.2, 12.1, -2), .6, "charcoal"))
    stage = m.frame(-1.25, 1.25, -1.25, 1.25, 0, 1.32, 5.15, "charcoal")
    t.add(m.move(m.rotate(stage, "x", -90), 0, 10, 2),
          m.box(-3.85, 3.85, 11.28, 11.54, .7, 3.3, "glass"),
          m.tube((0, 18.85, 2), (0, 21, 2), 3.3, "charcoal", 12))
    for angle, length, band in [(0, 5.8, "blue"), (-52, 3.8, "seat"), (52, 4.6, "ochre")]:
        lens = m.lathe([(0, -length), (.67, -length), (.67, .35-length), (1, .35-length),
                        (1, 1-length), (1.18, 1.23-length), (1.18, 0), (0, 0)],
                       14, "galv", exact=True, colours=["navy", "charcoal", "steel", band, "steel", "galv"])
        t.add(m.move(m.rotate(lens, "z", angle), 0, 19.7, 2))
    head = m.lathe([(0, 0), (2.24, 0), (2.24, 7), (1.5, 7.7), (1.5, 11.5),
                    (1.84, 11.5), (1.84, 12.7), (1.18, 12.7), (1.18, 12.32), (0, 12.32)],
                   18, "cream", exact=True, colours=["cream"]*3+["charcoal"]*5+["navy"])
    t.add(m.move(m.rotate(head, "x", 27), 0, 22.9, 1.5))
    return metres(t)


def tub(height, sw):
    """Rounded rectangular lunch tin with a rolled rim and recessed floor."""
    loops = []
    for inset, y in [(1, 0), (.42, .43), (0, height-.28), (.1, height), (.48, height),
                     (.86, .95), (1.18, .55)]:
        loops.append([(x+(2-inset)*cos(a), y, z+(2-inset)*sin(a))
                      for i, (x, z) in enumerate([(10, 6), (-10, 6), (-10, -6), (10, -6)])
                      for a in [(i+j/4)*pi/2 for j in range(5)]])
    part = m.new_part()
    faces = [m.Face(loops[0][::-1], sw, part=part), m.Face(loops[-1], sw, part=part)]
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            faces.append(m.Face([a[i-1], a[i], b[i], b[i-1]], sw, part=part, smooth=True))
    return m.outward(faces)


def lunch():
    t = cm("school_lunchbox_a")
    t.add(tub(5, "jac_deep"), m.move(m.rotate(tub(1.8, "jac_light"), "x", 108), 0, 13.07, -7.34))
    for x in (-7, 7):
        t.add(m.tube((x-2, 5, -8), (x+2, 5, -8), .63, "purple", 8))
    t.add(m.box(-2.55, 2.55, 2.6, 5.3, 7.55, 8.6, "jac_light", bevel=.33))
    for i in range(2):
        half = []
        for y, h, sw, extra in [(.5, 1.48, "bread", 0), (1.91, .46, "leaf", .25),
                                (2.28, .65, "meat", -.11), (2.85, .42, "yellow", .16),
                                (3.2, 1.72, "bread", 0)]:
            a = 5.16+extra
            outline = [(-a, -a), (a-.5, -a), (-a, a-.5)]
            paint = None
            if y > 3:
                paint = dict(regions=[("cream", [[(-4.7, -4.7), (3.52, -4.7), (-4.7, 3.52)]])])
            half += m.prism(outline, y, y+h, sw, axis="y", bevel=.15, paint_hi=paint)
        t.add(m.move(m.rotate(half, "y", i*180), -5.42, 0, 1.37))
    t.add(m.blob((6.5, 3.76, 2.67), (4.07, 3.32, 4.07), "orange", subdiv=2, smooth=True),
          m.tube((6.5, 6.8, 2.67), (6.5, 7.26, 2.67), .69, "leaf_dark", r1=.32))
    bottle = m.lathe([(0, 0), (2.2, 0), (2.78, .57), (2.78, 2), (2.57, 2.46),
                      (2.57, 10), (2.79, 10.55), (2.79, 11.7), (2.36, 12.55),
                      (1.36, 13.4), (1.36, 14), (1.62, 14), (1.62, 15.57), (1.39, 15.8), (0, 15.8)],
                     18, "pink", (0, 0, 0), axis="z", exact=True,
                     colours=["pink"]*9+["cream"]*2+["purple"]*3)
    for face in bottle:
        face.pts = [(x*.72, y*.72, z) for x, y, z in face.pts]
    t.add(m.move(m.rotate(bottle, "y", 90), -9.7, 2.5, -5.29))
    return metres(t)


THINGS = {
    "gear_clothes_horse_a": horse,
    "gear_sewing_box_a": sewing,
    "gear_alarm_clock_a": clock,
    "gear_picture_frames_a": frames,
    "gear_knife_block_a": knives,
    "yard_hammock_a": hammock,
    "yard_compost_a": compost,
    "yard_wind_chime_a": chime,
    "school_microscope_a": microscope,
    "school_lunchbox_a": lunch,
}
