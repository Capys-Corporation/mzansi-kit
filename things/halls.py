"""School, clinic and office equipment. Dimensions in centimetres."""
from math import cos, sin, pi

from kit import mesh as m
from kit.mesh import box, prism, rotate, path_tube, tube, rect, ngon


def model(name):
    return m.Thing(name, ao_reach=.14)


def turned(x, y, z, profile, colour, axis="y", n=12, **kw):
    return m.lathe(profile, n, colour, (x, y, z), axis, exact=True, **kw)


def easel():
    t = model("school_easel_paint_a")
    # The board, legs and tray lean together at the rear hinge.
    for s in (-1, 1):
        t.add(m.move(rotate(box(-2, 2, -132, 4, -4, 0, "wood", .45), "z", s*12), dx=3*s))
    t.add(box(-28, 28, -84, -8, -1, 1, "wood_dark", .5),
          box(-9, 9, -11, -5, -8, 2, "wood", .4))
    scene = [("sky", [rect(-19, -68, 19, -16)]),
             ("yellow", [ngon(10, -26, 6, 18)]),
             ("navy", [[(-19, -48), (-9, -34), (4, -34), (9, -42),
                        (14, -39), (19, -44), (19, -66), (-19, -66)]]),
             ("teal", [[(-19, -52), (19, -48), (19, -68), (-19, -68)]]),
             ("white", [[(-8, -55), (-2, -45), (-2, -55)]]),
             ("cream", [[(-1, -55), (-1, -48), (4, -55)]]),
             ("red", [[(-10, -56), (6, -56), (3, -59), (-7, -59)]])]
    t.add(prism(rect(-21, -72, 21, -12.6), .7, 1.3, "white", paint_hi=dict(regions=scene)),
          box(-6, 6, -14, -8, .4, 3, "wood", .4),
          box(-32, 32, -85, -83, -3, 15, "wood", .4),
          box(-32, 32, -84, -80, 14, 16, "wood_dark", .3))
    for x, col in zip((-23, -12, 12, 23), ("red", "yellow", "blue", "teal")):
        t.add(turned(x, -83.4, 8, [(0, 0), (3.5, 0), (4.4, 9), (3.7, 9),
                                    (3.6, 6), (0, 6)], col, n=14))
    for x, angle, h in [(-23, -16, 21), (23, 9, 24), (24, -18, 19)]:
        t.add(rotate(turned(x, -78, 8, [(0, 0), (.5, 0), (.65, h-7), (.9, h-7),
                                         (.9, h-4), (1.2, h-2), (.15, h), (0, h)], "wood",
                             n=8, colours=["wood"]*2 + ["steel"]*2 + ["bark"]*3),
                     "z", angle, (x, -78, 8)))
    for faces in t.nodes.values():
        rotate(faces, "x", -11)
        m.move(faces, dy=129)
    t.add(m.move(rotate(box(-2, 2, -140.894, 0, -6, -2, "wood", .4), "x", 24), dy=129))
    return t.scale(.01).settle()


def lockers():
    t = model("school_lockers_a")
    t.add(box(-49, 49, 0, 10, -18, 18, "charcoal"),
          box(-53.5, 53.5, 9.6, 182.4, -24, -20, "navy", .6))
    for x in (-52.5, -17.5, 17.5, 52.5):
        t.add(box(x-1.5, x+1.5, 9.5, 182.5, -22, 21.6, "navy"))
    for y in (9, 94, 180):
        t.add(box(-53.8, 53.8, y, y+3, -22, 22, "navy"))
    for x in (-35, 0, 35):
        for y in (11, 96):
            door = box(x-16.8, x+16.8, y, y+83, 21, 23, "blue", .55)
            for j in range(4):
                a = y+65+3.4*j
                door += prism([(22, a), (24.6, a), (24.6, a+.8), (22, a+2)],
                              x-10, x+10, "navy", axis="x")
            door += box(x+8, x+14, y+33, y+49, 22, 24, "charcoal", .5)
            door += path_tube([(x+11, y+k, z) for k, z in [(38, 23), (38, 28),
                                                          (46, 28), (46, 23)]], .85, "galv", 4, up=(1, 0, 0))
            if x == -35 and y == 96:
                rotate(door, "y", -104, (x-16, 0, 22))
                t.add(box(-52, -18, 136, 138, -21, 21, "steel"))
                for i, col in enumerate(("red", "cream", "teal", "ochre", "white")):
                    a = -49 + 5*i
                    top = 163 + (i*7)%10
                    t.add(box(a, a+4.7, 137.6, top, -11, 16, col, .35),
                          box(a+.5, a+4.2, top-1, top+.15, -10, 14, "white"),
                          box(a, a+4.7, 142, 144, 15, 16.5, "sand"))
                for i, col in enumerate(("sky", "red", "ochre")):
                    t.add(box(-48+i, -23+i, 96.6+4*i, 101+4*i, -14, 17, col, .4))
            t.add(door)
    return t.scale(.01).settle()


def castors(t, w, d):
    for x in (-w, w):
        for z in (-d, d):
            t.add(turned(x, 4, z, [(0, -1.5), (3.6, -1.5), (4, -1),
                                     (4, 1), (3.6, 1.5), (0, 1.5)], "rubber", "x"),
                  box(x-2, x+2, 4, 9, z-1.4, z+1.4, "steel"),
                  box(x-1, x+1, 8, 12, z-1, z+1, "charcoal"))


def projector():
    t = model("school_projector_a")
    castors(t, 21, 16)
    for x in (-21, 21):
        for z in (-16, 16):
            t.add(box(x-1.3, x+1.3, 10, 94, z-1.3, z+1.3, "galv_dark", .3))
    for y in (10, 52, 93):
        t.add(box(-24, 24, y, y+3, -19, 19, "navy", .6))
    # Screen faces the operator behind the projection lens.
    screen = box(-16, 16, 0, 20, -.7, .7, "charcoal", .3)
    screen += box(-15, 15, 1, 19, -1, 0, "black")
    t.add(box(-16, 16, 54.7, 56.5, -14, 9, "steel", .45),
          box(-14, 14, 56, 56.9, -7, 7, "charcoal"),
          box(-4, 4, 56, 56.8, -13, -8, "galv_dark"),
          m.move(rotate(screen, "x", 16), 0, 56, 8))
    t.add(box(-17, 17, 95.6, 106, -12, 12, "white", 1.4),
          turned(8, 101, 11, [(0, 0), (4.2, 0), (4.2, 3), (3.5, 3),
                               (3.4, 2), (0, 2)], "charcoal", "z", 18),
          turned(8, 101, 13, [(0, -.5), (3, -.5), (3, .2), (2, .6), (0, .8)],
                 "sky", "z", 16, colours=["navy", "navy", "blue", "sky"]),
          box(-12, -6, 105, 106.5, -9, -6, "galv"))
    for i in range(8):
        x = -14 + i*1.7
        t.add(box(x, x+.85, 98, 103.5, 11, 12.6, "interior"))
    for s in (-1, 1):
        for i in range(6):
            z = -8 + i*1.9
            t.add(box(s*16.5-1, s*16.5+1, 98, 103, z, z+.95, "interior"))
    t.add(path_tube([(-8, 100, -11), (-8, 100, -22), (-6, 96, -26),
                     (2, 64, -26), (7, 49, -23), (22, 46, -24),
                     (27, 49, -18), (26, 56, -10), (15, 56, -10)], .54, "rubber", 6))
    return t.scale(.01).settle()


def lectern():
    t = model("school_lectern_a")
    t.add(box(-28, 28, 0, 6, -21, 21, "wood_dark", 1),
          box(-25, 25, 5, 9, -18, 18, "wood", .7),
          box(-20, 20, 8, 111, 10, 13, "wood", .55),
          box(-19, 19, 77, 80, -14, 12, "wood_dark", .4))
    for s in (-1, 1):
        t.add(prism([(-14, 8), (15, 8), (15, 112), (-16, 104)],
                    s*20-2, s*20+2, "wood_dark", axis="x", bevel=.55),
              box(s*20-1, s*20+1, 10, 108, 14, 15.6, "sand", .25))
    desk = box(-31, 31, -4, 0, -23, 23, "wood", .7)
    desk += box(-28, 28, -.6, 2, -21, -19, "wood_dark", .4)
    for i, angle in enumerate((-5, 4)):
        desk += rotate(m.strip([(-18, .2+i*.28), (3, .18+i*.28), (9, .5+i*.3),
                                (12, .8+i*.5)], .26, -11, 10, ("cream", "white")[i],
                               lambda z, y, x: (x, y, z)), "y", angle)
    desk += turned(21, 0, 13, [(0, -1), (3, -1), (3, 1), (1.6, 3), (0, 3)], "charcoal")
    desk += path_tube([(21, 2, 13), (21, 16, 13), (18, 23, 10), (9, 31, -3),
                       (7, 32, -9)], .7, "black", 6)
    desk += tube((7.5, 32, -8), (5, 33, -16), 1.25, "charcoal", 10, r1=2)
    desk += m.blob((5, 33, -16), (2.2, 2.2, 3), "rubber", smooth=True)
    t.add(m.move(rotate(desk, "x", -15), dy=111))
    return t.scale(.01).settle()


def cabinet():
    t = model("school_cabinet_trophies_a")
    t.add(box(-57, 57, 0, 10, -18, 18, "wood_dark", 1),
          box(-60, 60, 8, 176, -20, -17, "maroon"),
          box(-62, 62, 175, 181, -22, 24, "wood", 1),
          box(-60, 60, 9, 34, -19, 21, "wood", .8))
    for y in (33, 79, 126):
        t.add(box(-59, 59, y, y+3, -18, 17, "wood_dark", .5))
    for s in (-1, 1):
        x = 30*s
        t.add(box(2*x-2, 2*x+2, 9, 177, -20, 21, "wood_dark", .6),
              m.frame(x-25, x+25, 38, 172, 16, 22, 4.4, "wood"),
              box(x-27.4, x+27.4, 37, 173, 19, 19.7, "glass", mat="glass"),
              box(3.45*s-.8, 3.45*s+.8, 88, 103, 21.7, 25, "yellow", .4))

    def award(x, y, k, col, shield=False):
        g = box(-10, 10, -.4, 6, -7, 7, "charcoal", .6)
        g += box(-7, 7, 1, 5, 6, 7.6, col)
        if shield:
            def outline(r):
                return [(a*r, 21+b*r) for a, b in [(0, -17), (10, -10), (14, -2),
                                                     (14, 12), (0, 16), (-14, 12),
                                                     (-14, -2), (-10, -10)]]
            g += prism(outline(1), -2, 2, "wood", bevel=.7)
            g += prism(outline(.76), 1, 3, col)
            g += prism(outline(.6), 2, 4, "maroon")
        else:
            g += turned(0, 5, 0, [(0, 0), (7, 0), (7, 2), (2, 5), (2, 11),
                                   (7, 14), (10, 20), (11, 30), (9.8, 30),
                                   (8, 20), (0, 15)], col)
            for s in (-1, 1):
                g += path_tube([(s*a, b, 0) for a, b in [(7, 20), (14, 24), (16, 30),
                                                           (15, 32), (10, 31)]], 1.2, col, 4, up=(0, 0, 1))
        for f in g:
            f.pts = [(x+k*a, y+k*b, k*c) for a, b, c in f.pts]
        t.add(g)

    for i, y in enumerate((36, 82, 129)):
        for j, x in enumerate((-43, -16, 16, 43) if i == 0 else (-29, 29)):
            award(x, y, .73 if i == 0 else (.78, 1.05, .88)[(j+i)%3], "yellow" if (i+j)%3 else "galv",
                  (i+j)%2 == 0)
    return t.scale(.01).settle()


def wheel(t, x, r, z, width):
    t.add(turned(x, r, z, [(0, -width), (r*.84, -width), (r, -.72*width),
                            (r, .72*width), (r*.84, width), (0, width)], "rubber", "x", 18),
          tube((x-width-.4, r, z), (x+width+.4, r, z), .64*r, "steel", 8),
          tube((x-width-1, r, z), (x+width+1, r, z), .24*r, "charcoal", 6))


def walker():
    t = model("care_frame_walking_a")
    for s in (-1, 1):
        x = 25*s
        t.add(path_tube([(x, 6, 22), (x, 79, 14), (x, 85, 10), (x, 85, -15),
                         (x, 80, -19), (x, 2, -27)], 1.4, "galv", 6, up=(1, 0, 0)),
              tube((x, 37, -23.5), (x, 37, 18.6), 1.1, "steel", 6),
              turned(x, 85, -14, [(0, 0), (2, 0), (2.3, 2), (2, 15), (2.3, 17),
                                    (2, 19), (0, 19)], "charcoal", "z"),
              turned(x, 0, -27, [(0, 0), (2.5, 0), (2, 5), (0, 5)], "rubber"),
              tube((x-.65*s, 6, 22), (x+2*s, 6, 22), 1.65, "charcoal", 6))
        wheel(t, 28*s, 6, 22, 1.4)
        for y, z in ((34, 19), (66, 15.4)):
            t.add(tube((x, y-3, z+.33), (x, y+3, z-.33), 2, "blue", 6))
        t.add(tube((x, 34, 19+s), (-x, 66, 15.4+s), 1.2, "steel", 7))
    t.add(tube((0, 50, 14), (0, 50, 21), 2.4, "blue", 7),
          path_tube([(-25, 67, 15), (-20, 69, 21), (20, 69, 21), (25, 67, 15)],
                    1.4, "galv", 6))
    return t.scale(.01).settle()


def port(x):
    """A pierced rectangular pane. Connect a circular opening to four straight edges."""
    faces = []
    part = m.new_part()
    outer, inner = [], []
    for i in range(24):
        a = i*pi/12
        u, v = cos(a), sin(a)
        k = max(abs(u), abs(v))
        outer.append((x+21*u/k, 109+14*v/k))
        inner.append((x+8*u, 109+8*v))

    def pane(a, b, c, d):
        faces.append(m.Face([a, b, c, d], "glass", mat="glass", part=part))

    for i in range(24):
        a, b = outer[i-1], outer[i]
        c, d = inner[i], inner[i-1]
        pane((*a, 26), (*b, 26), (*c, 26), (*d, 26))
        pane((*d, 25), (*c, 25), (*b, 25), (*a, 25))
        pane((*a, 25), (*b, 25), (*b, 26), (*a, 26))
        pane((*c, 25), (*d, 25), (*d, 26), (*c, 26))
    return m.outward(faces)


def incubator():
    t = model("care_incubator_a")
    castors(t, 35, 20)
    t.add(box(-39, 39, 10, 15, -24, 24, "galv", 1),
          box(-45, 45, 78, 91, -29, 29, "white", 2),
          box(-44, 44, 90, 96, -28, 28, "sky", 1),
          box(-37, 37, 95, 101, -19, 19, "cream", 2.5),
          box(-32, 32, 33, 36, -21, 21, "white", .7),
          box(-32, -1, 79, 89, 28, 31, "navy", .7),
          box(-30, -17, 81, 87, 30, 31.8, "teal"),
          box(-42, 42, 95, 123, -26, -25, "glass", mat="glass"))
    for x, col in ((-12, "lamp_green"), (-6, "white")):
        t.add(tube((x, 84, 30), (x, 84, 32), 1.7, col, 7))
    for s in (-1, 1):
        x = 31*s
        t.add(box(x-3, x+3, 14, 80, -15, 15, "steel", 1),
              port(21*s),
              turned(s*21, 109, 25, [(7.6, -1), (9.6, -1), (9.6, 2), (9, 3),
                                      (7.6, 3)], "white", "z", 24),
              prism([(-25.5, 95), (25.5, 95), (25.5, 123), (15.7, 133.5), (-15.7, 133.5), (-25.5, 123)],
                    s*42-.6, s*42+.6, "glass", axis="x", mat="glass"),
              box(s*42-1, s*42+1, 95, 124, 24, 27, "white"))
    t.add(prism([(-26, 122.7), (-16, 134), (16, 134), (26, 122.7),
                 (24.8, 122.7), (15.5, 133), (-15.5, 133), (-24.8, 122.7)],
                -42, 42, "glass", axis="x", mat="glass"))
    return t.scale(.01).settle()


def lightbox():
    t = model("care_box_light_a")
    t.add(box(-22, 22, 2, 52, -4, 0, "steel", .6),
          box(-23, 23, 0, 54, -2, 4, "galv", 1),
          box(-5, 5, 50, 53, 4, 6.5, "charcoal", .3),
          box(14, 18, .7, 2.3, 3, 4.7, "teal"))
    bones = []

    def bone(a, b, r):
        x, y = a
        u, v = b[0]-x, b[1]-y
        length = (u*u+v*v)**.5
        outline = [(-.6, .06), (-1, .16), (-.65, .52), (-1, .82), (-.55, .94),
                   (.55, .94), (1, .82), (.65, .52), (1, .16), (.6, .06)]
        bones.append(("white", [[(x+u*h-v*w*r/length, y+v*h+u*w*r/length)
                                  for w, h in outline]]))

    bone((-2, 11), (-2, 18), 1.9)
    bone((2, 11), (2, 18), 1.4)
    for j in range(2):
        for i in range(4):
            bones.append(("glass", [ngon(-2.8+i*1.9-.4*j, 18.8+1.65*j, .88, 6, ry=.74)]))
    for x, top in [(-5, 42), (-1, 44), (3, 42.5), (6.5, 39)]:
        y = 31-abs(x)*.36
        pts = [(x*.6, 21.5), (x, y)] + [(x*(1+.45*k), y+(top-y)*k) for k in (.46, .76, 1)]
        for a, b, r in zip(pts, pts[1:], (1.12, .94, .82, .72)):
            bone(a, b, r)
    bone((-4.6, 20), (-9, 24), 1.15)
    bone((-9, 24), (-11, 28), .95)
    bone((-11, 28), (-12, 31), .85)
    film = [("navy", [rect(-15, 10, 15, 50.5)])] + bones
    t.add(prism(rect(-21, 3, 21, 52), 3, 5, "sign_white", paint_hi=dict(regions=film)))
    return t.scale(.01).settle()


def oxygen():
    t = model("care_cylinder_oxygen_a")
    t.add(box(-14, 14, 0, 3, -12, 15, "steel", .6),
          tube((-16, 9, -12), (16, 9, -12), 1.6, "steel", 6),
          path_tube([(-12, 2, -11), (-12, 96, -11), (-12, 110, -19), (-9, 114, -20),
                     (9, 114, -20), (12, 110, -19), (12, 96, -11), (12, 2, -11)],
                    1.5, "steel", 6),
          tube((-8, 114, -20), (8, 114, -20), 2, "rubber", 7),
          turned(0, 2.6, 0, [(0, 0), (10, 0), (11, 2), (11, 80), (10.4, 83),
                              (8, 86), (4, 88), (3, 90), (0, 90)], "charcoal", n=20,
                 colours=["charcoal"]*3 + ["white"]*5),
          turned(0, 92, 0, [(0, 0), (3, 0), (3, 4), (2, 4), (2, 9), (0, 9)], "ochre"),
          tube((0, 98, 0), (-10, 98, 0), 1.6, "ochre", 6),
          tube((-10, 98, 0), (-10, 102, 0), 1.4, "steel", 6),
          tube((0, 100, 0), (0, 103, 0), 4.4, "teal", 8),
          turned(-10, 104, 0, [(0, -2), (5, -2), (5, 2), (4.3, 2), (4.3, 1), (0, 1)],
                 "black", "z", 16, colours=["black"]*4 + ["white"]),
          tube((-10, 104, 1.1), (-8, 106, 1.1), .46, "red", 5),
          tube((0, 97, 0), (10, 97, 0), 1.4, "ochre", 6))
    for s in (-1, 1):
        wheel(t, 16*s, 9, -12, 2)
        t.add(tube((12*s, 62, -11), (12*s, 62, 0), 1.25, "steel", 6))
    # Flattened links follow the bottle shoulder to shoulder.
    for i in range(17):
        a = i*pi/16
        link = turned(0, 0, 0, [(.52, -.38), (1.45, -.38), (1.45, .38), (.52, .38)],
                      "galv", "z", 8)
        for f in link:
            f.pts = [(x, y*1.32, z) for x, y, z in f.pts]
        rotate(link, "z", 90)
        rotate(link, "x", 55 if i%2 else -25)
        rotate(link, "y", a*180/pi-90)
        t.add(m.move(link, 12*cos(a), 62-2*sin(a), 12*sin(a)))
    t.add(path_tube([(9, 97, 0), (17, 97, 3), (23, 89, 5), (24, 54, 6),
                     (21, 40, 8), (16, 38, 12), (11, 42, 16), (9, 56, 17),
                     (7, 76, 14)], .56, "sky", 6),
          path_tube([(2, 80, 12), (0, 92, 7), (1, 98, 0), (10, 93, 3),
                     (13, 80, 10)], .6, "teal", 4, up=(0, 0, 1)),
          tube((7, 74, 14), (7, 79, 14), 1.4, "white", 6))
    for i in range(-4, 5):
        a = i*pi/5
        t.add(tube((-10+3*sin(a), 104+3*cos(a), .85),
                   (-10+3.7*sin(a), 104+3.7*cos(a), 1.26), .23, "black", 4))
    mask = turned(7, 80, 10, [(0, 0), (6, 0), (6.2, .6), (5.4, 1), (5, 2), (2, 5), (0, 5)], "sky", "z", 12)
    for f in mask:
        f.pts = [(7+(x-7)*(1-.06*(y-80)), 80+1.4*(y-80), z) for x, y, z in f.pts]
    t.add(mask)
    return t.scale(.01).settle()


def shredder():
    t = model("office_shredder_a")
    t.add(box(-17, 17, 0, 4, -12, 12, "charcoal", .8),
          box(-17, 17, 3, 42, -12, 8.8, "interior", 1),
          m.frame(-11, 9, 11, 36, 8.6, 12, 6, "charcoal"),
          box(-11.5, 11.5, 8, 37, 11, 11.5, "glass", mat="glass"),
          box(-18, 18, 41, 50, -13, 13, "galv", 1.5),
          box(-13, 13, 49, 50.6, -2, 2, "black", .45),
          box(-6, 6, 47, 49, 12, 13.5, "charcoal", .4),
          box(11, 13, 49, 50.6, 7, 9, "lamp_green", .35),
          m.strip([(50, 0), (55, .2), (60, -.3), (64, -1.8), (66, -3.4)],
                  .19, -10.5, 10.5, "white", lambda y, z, x: (x, y, z)))
    # Shorter, crossed curls settle behind the long fresh strips.
    for i in range(24):
        x = -9+i*.78
        z = 8.66+.18*(i%4)
        y = 16+3*sin(1.8*i)
        t.add(m.strip([(8, x), (12, x-2), (y, x+1), (y+2, x+4)],
                      .87, z, z+.12, "concrete", lambda h, a, d: (a, h, d)))
    for i in range(20):
        x = -8.6+i*.94
        y = 22+5*sin(i*2)+2*cos(i)
        z = 9.51+.15*(i%6)
        curl = 2.05*cos(i*5)
        t.add(m.strip([(7, x), (12, x+curl), (y-2, x-curl), (y, x), (y+.6, x+curl)],
                      .8, z, z+.09, "white",
                      lambda h, a, depth: (a, h, depth)))
    return t.scale(.01).settle()


THINGS = {
    "school_easel_paint_a": easel,
    "school_lockers_a": lockers,
    "school_projector_a": projector,
    "school_lectern_a": lectern,
    "school_cabinet_trophies_a": cabinet,
    "care_frame_walking_a": walker,
    "care_incubator_a": incubator,
    "care_box_light_a": lightbox,
    "care_cylinder_oxygen_a": oxygen,
    "office_shredder_a": shredder,
}
