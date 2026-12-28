"""Sports equipment and instruments, in centimetres."""
from math import cos, sin, pi, radians

from kit import mesh as m
from things.common import cm, metres
from things.sport import loft


def _numbers():
    # Block figures on the rim. Coordinates run from the bottom left.
    shapes = [
        "00404606", "20303616051425", "004041111242460605353303",
        "004046060535341413333101", "06161333364640303202",
        "004044141545460603333101", "0040441415454606", "060535102046",
        "00404606", "0040460602323101",
    ]
    result = []
    for i, value in enumerate((20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)):
        a = radians(18 * i)
        for j, digit in enumerate(str(value)):
            def points(code):
                ring = []
                for u, v in zip(code[::2], code[1::2]):
                    x = (int(u) - 2 + 5.5 * (j - (len(str(value)) - 1) / 2)) * .35
                    y = 19.7 + (int(v) - 3) * .39
                    ring.append((x*cos(a) + y*sin(a), 173 + y*cos(a) - x*sin(a)))
                return ring
            rings = [points(shapes[int(digit)])]
            for hole in {"0": ["11313515"], "6": ["11313313"], "8": ["11313212", "14343515"],
                         "9": ["14343515"]}.get(digit, []):
                rings.append(points(hole))
            result.append(("white", rings))
    return result


def dartboard():
    t = cm("sport_dartboard_a")
    # Standard 1.73 m bull, 340 mm playing diameter.
    t.add(m.prism(m.ngon(0, 173, 22.6, 40), -6, -2, "black", bevel=.5,
                  paint_hi=dict(regions=_numbers())))
    profile = [(0, -3), (17.35, -3), (17.35, 0), (17, 0), (16.2, 0), (10.7, 0),
               (9.9, 0), (1.6, 0), (.64, 0), (0, 0)]
    board = m.lathe(profile, 40, "steel", (0, 173, 0), "z", phase=81, smooth=False)
    for i, f in enumerate(board):
        row, k = divmod(i, 40)
        dark = (k // 2) % 2 == 0
        f.sw = ["black", "black", "steel", "red" if dark else "tank_green", "black" if dark else "cream",
                "red" if dark else "tank_green", "black" if dark else "cream", "tank_green", "red"][row]
    t.add(board)
    for x, y, angle in [(-6, 177, -12), (1, 185, 6), (6, 169, 14)]:
        dart = m.lathe([(0, -1), (.14, -1), (.14, 2), (.48, 2.6), (.42, 6), (.23, 7), (.18, 14), (0, 14)],
                       8, "steel", axis="z", exact=True, colours=["steel"]*3 + ["ochre", "steel", "navy"])
        for a in (0, 90):
            dart += m.rotate(m.prism([(10, 0), (12, 1.7), (14.6, 1.2), (15, 0), (14.6, -1.2), (12, -1.7)],
                                     -.07, .07, "sky" if a else "blue", axis="x"), "z", a+25)
        t.add(m.move(m.rotate(m.rotate(dart, "y", angle), "x", -10), x, y))
    t.add(m.tube((0, 40, -8), (0, 184, -8), 2.6, "charcoal"),
          m.box(-7, 7, 160, 181, -12, -5, "navy", .7))
    for y in (51, 112, 148):
        t.add(m.tube((0, y, -8), (0, y+5, -8), 3.6, "steel"))
    for x, z in [(-40, 19), (40, 19), (0, -54)]:
        t.add(m.tube((0, 54, -8), (x, 2, z), 2, "charcoal"),
              m.tube((0, 40, -8), (.65*x, 20, -8+.65*(z+8)), 1, "steel"),
              m.tube((x, 0, z), (x, 5, z), 3.4, "rubber"))
    return metres(t)


def net():
    t = cm("sport_net_volleyball_a")
    for s in (-1, 1):
        x = 550*s
        t.add(m.tube((x, 0, 0), (x, 256, 0), 5, "galv", 10),
              m.tube((x, 0, 0), (x, 134, 0), 12, "blue", 10),
              m.tube((x, 130, 0), (x, 138, 0), 12.5, "navy", 10),
              m.box(475*s-2.5, 475*s+2.5, 144, 242, -3.5, 3.5, "white"))
        for y in (145, 240):
            t.add(m.tube((475*s, y, 0), (x, y, 0), .75, "charcoal", 4))
        t.add(m.lathe([(0, 233)] + [(1.15, 233+i*10) for i in range(10)] + [(0, 323)],
                      6, "red", (450*s, 0, 0), colours=["white", "red"]*6))
    for y, h in [(143, 5), (236, 7)]:
        t.add(m.box(-477, 477, y, y+h, -.8, .8, "white"))
    for x in range(-470, 471, 10):
        t.add(m.bar((x, 146, 0), (x, 238, 0), .62, "black"))
    for y in range(153, 236, 10):
        t.add(m.bar((-476, y, 0), (476, y, 0), .62, "black"))
    # Project six square patches onto a sphere. Each patch has three
    # parallel panels and shares every point of its border with its neighbours.
    ball, part = [], m.new_part()
    for axis in range(3):
        for side in (-1, 1):
            def vertex(u, v):
                xyz = (side*3, side*u, v)
                return m.mul(m.norm(xyz[-axis:] + xyz[:-axis]), 10.5)

            for u in range(-3, 3):
                colour = ("blue", "white", "yellow")[(u+3)//2]
                for v in range(-3, 3):
                    a, b = vertex(u, v), vertex(u+1, v)
                    c, d = vertex(u+1, v+1), vertex(u, v+1)
                    for tri in ((a, b, c), (a, c, d)):
                        ball.append(m.Face(tri, colour, smooth=True, part=part))
    t.add(m.move(ball, 310, 10.5, 47))
    return metres(t)


def ring():
    t = cm("sport_ring_boxing_a")
    t.add(m.box(-365, 365, 12, 93, -365, 365, "navy", 4),
          m.box(-369, 369, 89, 100, -369, 369, "sky", 3))
    for x in (-335, 0, 335):
        for z in (-335, 0, 335):
            t.add(m.box(x-15, x+15, 0, 20, z-15, z+15, "charcoal"))
    for a, sw in enumerate(("red", "white", "blue", "white")):
        g = m.tube((336, 88, 336), (336, 233, 336), 8, "steel", 10)
        g += m.move(m.rotate(m.box(-19, 19, 119, 237, -12, 12, sw, 5), "y", 45), 305, 0, 305)
        for i, y in enumerate((140, 170, 200, 230)):
            g += m.tube((336, y, 336), (305, y, 305), 4, "charcoal")
            g += m.tube((-305, y, 305), (305, y, 305), 2.5, ("blue", "white", "white", "red")[i])
        for x in (-102, 102):
            g += m.box(x-3, x+3, 136, 234, 301, 309, "cream", 1)
        t.add(m.rotate(g, "y", a*90))
    for i in range(4):
        z = 355+27*i
        t.add(m.box(201+i, 289-i, 0, 80-20*i, z, z+28, "charcoal"),
              m.box(198, 292, 75-20*i, 83-20*i, z-1, z+30, "galv", 2))
    return metres(t)


def treadmill():
    t = cm("sport_treadmill_a")
    # Two exposed end rollers sit between the side mouldings.
    t.add(m.box(-34, 34, 5, 15, -83, 83, "charcoal", 2),
          m.box(-26, 26, 10, 18, -71, 81, "rubber", 1),
          m.prism([(-94, 7), (-94, 20), (-88, 26), (-70, 26), (-59, 18), (-59, 10)],
                  -39, 39, "navy", axis="x", bevel=2))
    for z in (-70, 81):
        t.add(m.tube((-35, 13, z), (35, 13, z), 5, "rubber", 10))
    for s in (-1, 1):
        x = s*33
        t.add(m.box(x-6, x+6, 5, 19, -79, 88, "steel", 1.8),
              m.box(x-5, x+5, 15, 20, -57, 77, "charcoal", .8),
              m.box(x-6.4, x+6.4, 4, 20, 75, 90, "navy", 2))
        for z in (-78, 73):
            t.add(m.tube((x, 0, z), (x, 9, z), 5, "rubber"))
        t.add(m.prism([(-72, 14), (-61, 14), (-34, 116), (-43, 116)],
                      x-4, x+4, "navy", axis="x", bevel=1.5),
              m.path_tube([(x, 106, -42), (x, 106, -32), (x, 101, -24), (x, 97, 4)],
                          3, "galv", 8),
              m.tube((x, 100.5, -21), (x, 96.5, 7), 3.5, "rubber", 9))
    panel = m.box(-42, 42, -18, 18, -6, 4, "charcoal", 3)
    panel += m.box(-23, 23, -6, 14, 2, 6.3, "black", 1)
    panel += m.box(-19, 19, -3, 11, 5, 8.4, "glass", .7)
    for x, colour in [(-11, "lime"), (0, "red"), (11, "sky")]:
        panel += m.tube((x, -11, 3), (x, -11, 6.5), 3, colour, 8)
    for s in (-1, 1):
        for y in (-4, 2, 8):
            panel += m.box(31*s-4, 31*s+4, y-1, y+1, 3, 6.4, "steel", .6)
    t.add(m.move(m.rotate(panel, "x", -38), 0, 122, -46))
    return metres(t)


def scooter():
    t = cm("sport_scooter_kick_a")
    t.add(m.prism([(-6, -27), (-4, -31), (4, -31), (6, -27), (6, 21), (4, 25), (-4, 25), (-6, 21)],
                  5, 8.5, "maroon", axis="y", bevel=.7),
          m.box(-5, 5, 8, 9.6, -25, 18, "charcoal", .5))
    for z in (-37, 37):
        t.add(m.lathe([(0, -2), (6.6, -2), (8, -1.2), (8, 1.2), (6.6, 2), (0, 2)],
                      20, "rubber", (0, 8, z), "x", exact=True, colours=["cream", "rubber", "rubber", "rubber", "cream"]),
              m.tube((-4.6, 8, z), (4.6, 8, z), 1, "steel", 8))
        for s in (-1, 1):
            t.add(m.tube((s, 8, z), (2.5*s, 8, z), 4.2, "maroon", 8))
    for x in (-3.3, 3.3):
        t.add(m.prism([(-39, 7), (-38, 10), (-25, 8), (-25, 5.6)], x-.7, x+.7, "maroon", axis="x"),
              m.prism([(39, 7), (39, 10), (36, 20), (32, 20), (35, 7)], x-.7, x+.7, "red", axis="x"))
    # Curved sprung heel brake follows the back tyre.
    t.add(m.strip([(-43, 16), (-40, 17.8), (-37, 18.3), (-34, 17.9), (-31, 16), (-27, 9)],
                  1.1, -3.2, 3.2, "steel", lambda z, y, x: (x, y, z), smooth=True),
          m.box(-3, 3, 7, 10, -29, -25, "steel", .5),
          m.tube((-4, 19, 34), (4, 19, 34), 2.2, "red"),
          m.tube((0, 7, 18), (0, 25, 33), 3.2, "red", 8),
          m.tube((0, 18, 34), (0, 67, 26), 2.3, "red", 10),
          m.tube((0, 65, 26.3), (0, 100, 20.6), 1.75, "galv", 9))
    for y in (28, 66, 96):
        z = 34-(y-18)*.163
        t.add(m.tube((0, y-2, z+.33), (0, y+2, z-.33), 2.8, "charcoal", 8))
    t.add(m.tube((-22, 100, 20.6), (22, 100, 20.6), 1.6, "steel", 9))
    for s in (-1, 1):
        t.add(m.tube((11*s, 100, 20.6), (23*s, 100, 20.6), 2.2, "rubber", 8),
              m.tube((10*s, 100, 20.6), (12*s, 100, 20.6), 2.6, "red", 8))
    return metres(t)


def skates():
    t = cm("sport_skates_a", reach=.09)

    def oval(y, width, heel, toe):
        return [(x, y, z) for x, z in m.ngon(0, (heel+toe)/2, width, 16, ry=(toe-heel)/2)]

    for s in (-1, 1):
        rows = [(7, 5.3, -14, 15), (8.4, 5.6, -14, 15.4), (9, 5.3, -13.7, 15),
                (11.4, 5.3, -13.6, 14.7), (13.4, 5, -13.4, 12.8), (14.4, 4.9, -13, 8.5),
                (17, 4.8, -12.6, 4.2), (21, 4.8, -12.6, 1.7), (26, 5.2, -13, 1.8),
                (28, 5.5, -13.4, 2), (29.6, 5.3, -13.2, 1.9), (30, 4.4, -12, .9),
                (29, 3.9, -11.5, .3), (18, 3.6, -11, 0)]
        def leather(i, k):
            if i < 2:
                return ("wood_dark", "sand")[i]
            if i >= 8:
                return ("teal", "teal", "cream", "cream", "interior")[i-8]
            return "teal" if i >= 5 and k in (3, 4) else "white"

        boot = loft([oval(*row) for row in rows], "white", leather, ("wood_dark", "interior"))
        boot += m.box(-2.6, 2.6, 5.4, 7.6, -12, 12, "steel", .6)
        for z in (-9, 9):
            boot += m.box(-3, 3, 3, 6.2, z-2, z+2, "charcoal", .6)
            boot += m.tube((-6.4, 3, z), (6.4, 3, z), .68, "steel")
            for x in (-4.6, 4.6):
                boot += m.lathe([(0, -1.5), (2.6, -1.5), (3, -1.1), (3, 1.1), (2.6, 1.5), (0, 1.5)],
                                16, "pink", (x, 3, z), "x", exact=True)
                boot += m.tube((x, 3, z), (x*1.39, 3, z), 1.45, "cream", 6)
        boot += m.tube((0, 7, 10.5), (0, 3, 15), 1, "steel")
        boot += m.tube((0, 4.6, 13.4), (0, 2, 16), 1.8, "pink", 8, r1=2.5)
        eyes = [(14, 9), (15.4, 6.1), (17.1, 3.6), (19.6, 2), (22.5, 1.1), (25, 1.2)]
        for (y, z), (h, d) in zip(eyes, eyes[1:]):
            for side in (-1, 1):
                boot += m.path_tube([(side*2.35, y-.65, z-1.2), (side*1.6, y+.5, z+.6),
                                     (0, (y+h)/2+.65, (z+d)/2+1.1), (-side*1.6, h+.45, d+.6),
                                     (-side*2.35, h-.65, d-1.2)], .34, "maroon", 4, up=(0, 1, 1))
        t.add(m.move(m.rotate(boot, "y", s*11), s*8.3, 0, 4*s))
    return metres(t)


def mats():
    t = cm("sport_mats_yoga_a")
    bands = [("jac_light", [m.rect(-29, z, 29, z+w)]) for z, w in [(-86, 2), (-82, 1), (81, 1), (84, 2)]]
    t.add(m.prism([(-30.5, -89), (-28, -91.5), (28, -91.5), (30.5, -89), (30.5, 89),
                   (28, 91.5), (-28, 91.5), (-30.5, 89)], 0, .65, "jac_deep", axis="y",
                  paint_hi=dict(regions=bands)))
    # Wound foam with a hollow core, contrasting edges and two webbing straps.
    end = [(2.5+i*.6, 30.5) for i in range(7)]
    profile = end + [(6.1, 19), (6.45, 19), (6.45, 15), (6.1, 15)]
    profile += [(r, -x) for r, x in reversed(profile)]
    colours = ["seat", "pink"]*3 + ["pink", "navy", "navy", "navy"]
    roll = m.lathe(profile, 24, "pink", (0, 6.45, 0), "x",
                   colours=colours + ["pink"] + colours[::-1] + ["maroon"])
    for x in (-17, 17):
        roll += m.box(x-2.4, x+2.4, 12.1, 13.5, -2, 2, "steel", .4)
    roll += m.strip([(-18, 13), (-14, 15), (-8, 16.5), (8, 16.5), (14, 15), (18, 13)],
                    .55, -1.5, 1.5, "navy", lambda x, y, z: (x, y, z))
    t.add(m.move(m.rotate(roll, "y", 78), 43, 0, 49))
    profile = [(32.5*sin(i*pi/24), -32.5*cos(i*pi/24)) for i in range(25)]
    t.add(m.lathe(profile, 32, "teal", (69, 32.5, -32), colours=["teal" if i%4 else "tank_rib" for i in range(24)]))
    return metres(t)


def saxophone():
    t = cm("party_saxophone_a", reach=.15)
    # Swept cone. Each station gives height, forward offset, bore radius
    # and angle of the cross section. Turn back inside the bell at the lip.
    stations = [(73, -19, 1, 105), (74, -14, 1.1, 102), (74.5, -10, 1.2, 90),
                (74, -7, 1.3, 67), (72, -4.5, 1.35, 40), (69, -3.5, 1.4, 12),
                (63, -3, 1.55, 4), (19, 0, 3.1, 4), (16, .7, 3.35, 23),
                (13.5, 2.5, 3.5, 49), (12.2, 5, 3.65, 76), (12, 7.5, 3.8, 98),
                (13, 10.5, 3.96, 123), (15, 12.5, 4.1, 149), (18, 13.6, 4.2, 166),
                (24, 14.7, 4.5, 170), (30, 16, 5, 164), (34, 17.7, 6, 150),
                (36, 19.4, 7.3, 143), (36.5, 19.8, 7.45, 143), (36.7, 20, 7, 143),
                (36, 19.4, 6.65, 143), (34, 17.7, 5.4, 150), (30, 16, 4.4, 164),
                (24, 14.7, 3.9, 170), (18, 13.6, 3.6, 166)]
    rows = [[(x, y+v*sin(radians(a)), z+v*cos(radians(a))) for x, v in m.ngon(0, 0, r, 20)]
            for y, z, r, a in stations]
    t.add(loft(rows, "yellow", lambda i, k: "wood_dark" if i >= 22 else "ochre" if i >= 20 else "yellow",
               ("ochre", "wood_dark")),
          m.tube((0, 73.6, -16), (0, 71.2, -25), 1.55, "black", 10, r1=.77),
          m.tube((0, 73.3, -17), (0, 72.8, -19), 1.75, "ochre"),
          m.tube((0, 61, -2.9), (0, 64, -3.1), 2.1, "ochre", 10),
          m.tube((0, 28, 1), (0, 28, 10.92), .85, "ochre"))
    for s in (-1, 1):
        t.add(m.tube((3.9*s, 21, -.7), (3.1*s, 59, -3.3), .37, "ochre"),
              m.tube((3*s, 23, -2.4), (2.4*s, 55, -4.6), .26, "yellow"))
        for y in (24, 40, 54):
            z = -(y-19)*.068
            t.add(m.tube((0, y, z), (4*s, y, z-.6), .6, "yellow"),
                  m.tube((3.5*s, y, z-.5), (2.6*s, y, z-2.2), .5, "yellow"))
        for y in (20, 25, 30):
            z = 14+(y-20)*.19
            t.add(m.tube(((4.17+(y-20)*.078)*s, y, z), (5.5*s, y, z), 2, "ochre", 8),
                  m.tube((5*s, y, z), (5.9*s, y, z), 1.55, "yellow", 8))
    for i, y in enumerate((24, 28, 32, 36, 42, 46, 50, 54)):
        z = -(y-19)*.068
        r = 3.1-(y-19)*.035
        x = 3.7 if i < 4 else -3.4
        t.add(m.tube((0, y, z), (0, y, z+r+.5), 1.75, "ochre", 8),
              m.tube((x, y, z-.6), (0, y, z+r+.6), .42, "yellow"),
              m.tube((0, y, z+r+.25), (0, y, z+r+1), 1.2, "cream", 8))
    # Folding tripod and padded yoke.
    t.add(m.tube((0, 3, -7), (0, 39, -7), 1.25, "charcoal"),
          m.path_tube([(-3.65, 38, 1), (-3.65, 38, -5), (0, 38, -7), (3.65, 38, -5), (3.65, 38, 1)], 1.5, "rubber", 8),
          m.path_tube([(0, 11, -7), (0, 9, -3), (0, 9, 10), (0, 14, 16)], 1.45, "rubber", 8))
    for x, z in ((-17, 17), (17, 17), (0, -23)):
        t.add(m.tube((0, 6, -7), (x, 1.4, z), 1.12, "charcoal"),
              m.tube((x, 0, z), (x, 3, z), 2, "rubber"))
    return metres(t)


def violin():
    t = cm("party_violin_a", reach=.09)
    # Full size, 356 mm body. Neck points away from the player.
    half = [(0, 18), (4, 17.6), (7.5, 16.4), (9.5, 14.6), (10.3, 12.2),
            (10.4, 9.8), (9.7, 7.3), (8, 5), (8.6, 3.7), (7, 3.6), (6, 2.8),
            (5.5, 1), (5.6, -1.4), (6.1, -3.1), (7, -4), (8, -4.1), (7.4, -5.3),
            (8.1, -7.5), (8.3, -10), (7.8, -12.7), (6.6, -15), (4.8, -16.5), (2.4, -17.4), (0, -17.6)]
    outline = half[:-1] + [(-x, z) for x, z in half[:0:-1]]
    sound = [(3.1, -2.8), (2.6, -3), (2.5, -3.6), (3.1, -3.9), (3.8, -3.5),
             (4.3, -.6), (4.9, -.3), (4.4, -.1), (5, 2.8), (5.6, 2.6), (6, 3.3), (5.4, 3.9),
             (4.6, 3.7), (4.1, 2.9), (3.7, .4), (3.1, .2), (3.6, -.1), (3.3, -3.2)]
    face = []
    for s in (-1, 1):
        face.append(("black", [[(x*s, z) for x, z in sound]]))
    body = m.prism(outline, 0, 4.4, "wood", axis="y", bevel=.21, paint_hi=dict(regions=face))
    m.recolour(body, "brick_dark", lambda f, n, c: abs(n[1]) < .5)
    t.add(body, m.tube((0, 3.55, -16), (0, 3.55, -37.6), 1.42, "wood", 12, r1=1.17, exact=True),
          m.prism([(-2.2, -4), (2.2, -4), (1.32, -31), (-1.32, -31)], 4.25, 5.85, "black", axis="y"),
          m.prism([(-1, 17.8), (1, 17.8), (2, 7), (-2, 7)], 4, 5.65, "black", axis="y", bevel=.24),
          m.prism(m.ngon(-5, 13, 3.5, 16, ry=3.1), 4, 5.8, "wood_dark", axis="y", bevel=.42))
    t.add(m.prism([(-2.5, 4.2), (-1.1, 4.2), (-.75, 5.1), (.75, 5.1), (1.1, 4.2), (2.5, 4.2),
                   (1.85, 5.6), (2.25, 7), (1, 7.35), (-1, 7.35), (-2.25, 7), (-1.85, 5.6)],
                  .55, 1.25, "cream"))
    for i in range(4):
        x, s, z = i-1.5, (-1 if i%2 else 1), -31.8-i*1.55
        t.add(m.path_tube([(x, 5.45, 8), (x, 7.3, .9), (.62*x, 5.84, -30.6), (.5*x, 4.75, z)],
                          .085, "galv", 3, up=(1, .4, 0)),
              m.tube((0, 3.6, z), (3.2*s, 3.6, z), .32, "black"),
              m.tube((2.65*s, 3.6, z), (3.5*s, 3.6, z), .73, "black", 7))
    t.add(m.lathe([(0, -1.9), (.8, -1.9), (1.25, -1.4), (1.7, -.7), (1.7, .7), (1.25, 1.4), (.8, 1.9), (0, 1.9)],
                  16, "wood", (0, 3.6, -38.6), "x", exact=True, colours=["wood_dark", "ochre", "wood", "ochre", "wood", "ochre", "wood_dark"]))
    # Cambered stick and ribbon of hair, lying on their side.
    t.add(m.path_tube([(15, .5, 10.2), (15.8, .5, -11), (15.5, .5, -32), (15, .5, -47)],
                      .4, "wood_dark", 6),
          m.box(14.5, 17.6, 0, 1.7, 17, 24, "black", .2),
          m.box(16.8, 17.2, .1, .83, -46.65, 17.2, "cream"),
          m.prism([(14.7, -48.2), (17.7, -48), (17.7, -46.5), (15, -44.8)], 0, 1.65, "wood_dark", axis="y"),
          m.tube((15, .5, 9.9), (15, .5, 26), .5, "black"))
    return metres(t, stand=False)._stand()


def decks():
    t = cm("party_decks_dj_a", reach=.14)
    for x in (-36, 36):
        t.add(m.box(x-22.5, x+22.5, 1.4, 10, -18, 18, "charcoal", 1.2),
              m.box(x-22, x+22, 8, 11.5, -17.5, 17.5, "galv_dark", .6))
        for dx in (-17, 17):
            for z in (-14, 14):
                t.add(m.tube((x+dx, 0, z), (x+dx, 3, z), 2.35, "rubber"))
        # Slip mat, vinyl and blank paper label on a stepped aluminium platter.
        t.add(m.lathe([(0, 11), (15.8, 11), (16, 12), (16, 13.6), (15.5, 14), (15, 14),
                       (15, 14.45), (12.8, 14.45), (12.5, 14.45), (5, 14.45), (0, 14.45)],
                      32, "black", (x-4, 0, 0), colours=["steel", "black", "steel", "white", "charcoal",
                      "black", "rubber", "charcoal", "black", "pink" if x < 0 else "sky"]),
              m.tube((x-4, 14, 0), (x-4, 15.9, 0), .48, "steel"),
              m.tube((x+15, 10, -10), (x+15, 16, -10), 3, "black", 8),
              m.tube((x+15, 15, -10), (x+15, 18.4, -10), 1.85, "steel"),
              m.path_tube([(x+16, 17, -15), (x+15, 17, -10), (x+14, 17, 2), (x+12, 17, 6),
                           (x+6, 16, 9)], .57, "steel", 8),
              m.tube((x+16, 17, -16), (x+15.35, 17, -12), 1.7, "charcoal"),
              m.move(m.rotate(m.box(-1.9, 1.9, 14.4, 17, -1, 1, "navy", .3), "y", 30), x+6, 0, 9),
              m.tube((x-18, 11, 14), (x-18, 13, 14), 1.65, "red", 7),
              m.box(x+17, x+18, 10, 12.8, -2, 14, "black"),
              m.box(x+15, x+20, 12, 14.2, 5, 7, "white", .3))
    t.add(m.box(-13, 13, 0, 11.6, -18, 18, "navy", .9))
    for x in (-9, -3, 3, 9):
        for z, colour in [(-14, "sky"), (-9, "steel"), (-4, "steel")]:
            t.add(m.tube((x, 11, z), (x, 14, z), 1.35, colour, 6))
        d = {-9: 7, -3: 3, 3: 6, 9: 2}[x]
        t.add(m.box(x-.6, x+.6, 11, 13, 0, 10, "black"),
              m.box(x-2, x+2, 12.5, 14.4, d-1, d+1, "white", .3))
    t.add(m.box(-8, 8, 11, 13, 13, 14.3, "black"), m.box(-4, -2, 12, 14.4, 11.8, 15.5, "red", .3))
    # Headset resting on the edges of its ear cushions.
    band = [(11*cos(i*pi/16), 5, 29+13*sin(i*pi/16)) for i in range(17)]
    t.add(m.path_tube(band, 1.3, "charcoal", 4, up=(0, 1, 0)))
    for s in (-1, 1):
        cup = m.lathe([(0, -3), (4, -3), (5, -2), (5, 0), (4.5, 1), (4, 2.7), (3, 3.5), (0, 3.5)],
                      16, "rubber", (8, 5, 26), "x", exact=True,
                      colours=["black", "rubber", "rubber", "sky", "charcoal", "navy", "navy"])
        t.add(cup if s > 0 else m.mirror_x(cup),
              m.tube((s*11, 5, 26), (s*11, 5, 32), .85, "steel"))
    return metres(t)


THINGS = {
    "sport_dartboard_a": dartboard,
    "sport_net_volleyball_a": net,
    "sport_ring_boxing_a": ring,
    "sport_treadmill_a": treadmill,
    "sport_scooter_kick_a": scooter,
    "sport_skates_a": skates,
    "sport_mats_yoga_a": mats,
    "party_saxophone_a": saxophone,
    "party_violin_a": violin,
    "party_decks_dj_a": decks,
}
