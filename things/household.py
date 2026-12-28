"""Kitchen, laundry and yard. Dimensions here are in centimetres."""
import math

from kit import mesh as m
from things.common import cm, metres


def grater():
    """23 cm box grater. Press each cutting edge out of the sheet itself."""
    t = cm("gear_grater_a", 42, .08)
    for side in range(4):
        wide = side % 2 == 0
        w, d = (5.6, 4) if wide else (4, 5.6)
        outline = [(-w, .3), (w, .3), (w - 1.3, 18.2), (1.3 - w, 18.2)]
        holes = []
        if side == 1:  # slicing slots
            for y in (4, 8.5, 13):
                holes.append(m.ngon(0, y, 2.8 - y * .04, 8, ry=.56))
        else:
            rows, cols = [(8, 5), None, (9, 5), (7, 3)][side]
            for j in range(rows):
                y = 2 + j * 14 / (rows - 1)
                span = (w - 1.3 * y / 18) * (.79 if wide else .66)
                for i in range(cols - j % 2):
                    x = span * ((2 * i + j % 2) / (cols - 1) - 1)
                    holes.append(m.ngon(x, y, .47 if side == 2 else .64, 6, ry=.57))
        part, faces = m.new_part(), []

        def point(p, offset):
            x, y = p
            return (x, y, d - 1.3 * (y - .3) / 17.9 + offset)

        def join(a, b, colour):
            for i in range(len(a)):
                faces.append(m.Face([a[i-1], a[i], b[i]], colour, part=part))
                faces.append(m.Face([a[i-1], b[i], b[i-1]], colour, part=part))

        # Identical triangulations inside and outside. Leave the holes empty.
        for tri, sw in m.paint_triangles(outline, "galv", [("black", [r]) for r in holes]):
            if sw == "galv":
                for ring, z in ((tri, 0), (tri[::-1], -.19)):
                    faces.append(m.Face([point(p, z) for p in ring], sw, part=part))
        join([point(p, -.19) for p in outline], [point(p, 0) for p in outline], "galv")
        for ring in holes:
            x, y = m.centroid([(a, b, 0) for a, b in ring])[:2]
            lip = [point((x + .72*(a-x), y + .72*(b-y)), .33 - .32*(b-y)) for a, b in ring]
            join([point(p, 0) for p in ring], lip, "sign_white")
            join(lip, [point(p, -.19) for p in ring], "charcoal")
        t.add(m.rotate(m.outward(faces), "y", 90 * side))
    t.add(m.rotate(m.frame(-5.15, 5.15, -3.55, 3.55, -.85, 0, .85, "teal"), "x", 90),
          m.box(-4.6, 4.6, 17.8, 18.65, -3, 3, "teal", .26))
    t.add(m.path_tube([(-3.6, 18, 0), (-3.6, 21.4, 0), (-2.8, 22, 0),
                       (2.8, 22, 0), (3.6, 21.4, 0), (3.6, 18, 0)], .84, "teal", 10))
    return metres(t)


def torch():
    """Two D cells in a 20 cm rubber-armoured torch."""
    t = cm("gear_torch_a", 48, .07)
    def shell(profile, sw, **kw):
        t.add(m.lathe(profile, 24, sw, axis="z", **kw))
    shell([(0, -10), (2.3, -10), (2.55, -9.7), (2.55, -8.5), (2.1, -8),
           (2.1, 3), (3.25, 6), (3.25, 9.7), (3, 10), (2.72, 10),
           (2.72, 6), (0, 6)], "rubber")
    shell([(1.9, -8.3), (2.24, -8.3), (2.24, 2.6), (2, 3)], "yellow")
    shell([(2.3, 4), (2.93, 4.9), (3.32, 6), (3.32, 6.9), (2.8, 6.9)], "yellow")
    shell([(0, 5.7), (2.9, 5.7), (2.9, 9.1), (2.66, 9.1), (1.6, 8), (.74, 6.8), (0, 6.8)], "galv")
    shell([(0, 6.6), (.72, 6.6), (.72, 7.3), (.45, 7.7), (0, 7.8)], "lamp_white")
    shell([(0, 9.2), (2.84, 9.2), (2.84, 9.45), (0, 9.45)], "glass", mat="glass")
    for i in range(12):
        t.add(m.rotate(m.box(-.32, .32, 2, 2.42, -7.6, -.8, "rubber", .13), "z", i * 30))
    t.add(m.box(-1, 1, 1.8, 2.58, -.43, 3.3, "black", .3),
          m.box(-.72, .72, 2.3, 2.97, .9, 2.85, "red", .22))
    m.rotate(t.nodes[t.name], "x", -2.27)
    return metres(t)


def pegs():
    """20 cm slotted basket with 75 mm spring pegs."""
    t = cm("gear_pegs_basket_a", 45, .08)
    t.add(m.box(-9.6, 9.6, 0, 1.2, -6.6, 6.6, "teal", .4))
    for y in (4, 7.9):
        t.add(m.move(m.rotate(m.frame(-9, 9, -6, 6, -1, 0, .98, "teal"), "x", 90), dy=y))
    for angle in range(0, 360, 90):
        w, d = (9.2, 6.2) if angle % 180 == 0 else (6.2, 9.2)
        for i in range(int(w) + 1):
            x = w * (2 * i / int(w) - 1)
            t.add(m.rotate(m.box(x-.5, x+.5, .5, 8.4, d-.42, d+.42, "teal"), "y", angle))
    t.add(m.path_tube([(-9.45, 8, 0), (-9.45, 13, 0), (-8, 15, 0),
                       (8, 15, 0), (9.45, 13, 0), (9.45, 8, 0)], .55, "yellow", 8))

    def peg(x, y, z, angle, colour, tilt=0):
        jaw = [(.04, 0), (.66, 0), (.78, 3), (1, 7.5), (.39, 7.5),
               (.13, 3.9), (.04, 2.6), (.36, 2.15), (.36, 1.8), (.04, 1.43)]
        pair = m.both_sides(m.prism(jaw, -.57, .57, colour))
        pair += m.tube((0, 3.36, -.67), (0, 3.36, .67), .43, "steel", segments=8, exact=True)
        for s in (-1, 1):
            pair += m.box(*sorted((.55*s, .91*s)), 3.2, 3.55, -.46, .46, "steel")
        t.add(m.move(m.rotate(m.rotate(pair, "z", angle), "y", tilt), x, y, z))

    colours = ["yellow", "pink", "sky", "lime", "orange", "cream"]
    for j in range(4):
        for i in range(4):
            peg(-7 + i*4.3, .95, -4.6 + j*2.8, (-23, 8, -18, -15)[i], colours[(i+2*j)%6], j*26)
    for i, x in enumerate((-6, -2, 2, 6)):
        peg(x, 6.45, 6.45, 0, colours[i], 82 + i*5)
    for i in range(4):
        peg(-6 + i*4, 2.1, -5.8, -24 + 13*i, colours[5-i], 14)
    return metres(t)


def dustpan():
    """25 cm pan with a clip-in hand brush."""
    t = cm("gear_dustpan_a", 45, .1)
    pan = [(-12.5, 11), (-10.2, -8), (-8, -10), (8, -10), (10.2, -8), (12.5, 11)]
    t.add(m.prism(pan, 0, .48, "blue", axis="y", bevel=.12),
          m.prism([(9.8, 0), (11.8, 0), (11.8, .15), (10, .64)], -12.5, 12.5, "rubber", axis="x"))
    for s in (-1, 1):
        cheek = m.prism([(-8.6, .15), (10.6, .15), (9.7, 1), (-5, 5), (-8.6, 5)], 9.6, 10.16, "blue", axis="x")
        for f in cheek:
            f.pts = [(x + .12*(z+8), y, z) for x, y, z in f.pts]
        t.add(cheek if s == 1 else m.mirror_x(cheek))
    t.add(m.box(-9.8, 9.8, .18, 5, -9, -8.35, "blue", .16))
    for y, sw, end in ((3.6, "blue", -24), (6.1, "yellow", -23)):
        t.add(m.path_tube([(0, y, -6), (0, y+.25, -10), (0, y+1.4, end+2)], 1.32, sw, 10),
              m.lathe([(1, -.6), (2, -.6), (2, .6), (1, .6)], 16, sw, at=(0, y+1.4, end)))
    t.add(m.box(-2, 2, 1, 4.6, -10, -8, "blue", .5),
          m.box(-3, 3, 5.4, 7.4, -7.6, 8, "yellow", .84))
    for i in range(9):
        for j in range(4):
            x, z = (j - 1.5)*1.34, (i - 4)*1.61
            t.add(m.tube((x, 5.65, z), (x*1.48, .43, z*1.24), .69,
                         "sand" if i % 3 else "bread", 6, r1=.96, exact=True))
    return metres(t)


def kist():
    """900 mm pine blanket chest. The rear hinge pins lie on the lid joint."""
    t = cm("gear_kist_a", 40)
    for x in (-38, 38):
        for z in (-17, 17):
            t.add(m.box(x-4, x+4, 0, 6, z-4, z+4, "wood_dark", .9))
    t.add(m.box(-44, 44, 4, 7, -22, 22, "wood_dark", .65))
    for i in range(4):
        y = 6 + i*8.8
        for s in (-1, 1):
            t.add(m.box(-43, 43, y, y+8.8, s*21-1.3, s*21+1.3, "wood", .31, tone=(.04, -.04, .01, -.02)[i]),
                  m.box(s*42-1.2, s*42+1.2, y, y+8.8, -20.5, 20.5, "wood", .32, tone=.04*(i%2)))
    for i in range(5):
        z = -23 + i*9.2
        t.add(m.box(-45, 45, 41.2, 46, z, z+9.2, "wood", .48, tone=.05*(i%2)))
    for s in (-1, 1):
        x = 30*s
        t.add(m.box(x-2.3, x+2.3, 45.5, 46.7, -23, 23, "charcoal"),
              m.tube((x-3, 41.3, -23), (x+3, 41.3, -23), 1.28, "black", 8))
        for z in (-22.5, 22.5):
            t.add(m.box(x-2.3, x+2.3, 6, 41, z-.77, z+.77, "charcoal"),
                  m.box(x-2.3, x+2.3, 41.5, 46.5, z-.77, z+.77, "charcoal"))
            for y in (9, 24, 38, 44):
                t.add(m.tube((x, y, z), (x, y, z*1.06), .72, "steel", 6, exact=True))
        for z in (-8, 8):
            t.add(m.box(*sorted((42*s, 44.5*s)), 23, 29, z-2, z+2, "charcoal", .45))
        t.add(m.path_tube([(43*s, 26, -8), (46*s, 26, -8), (46*s, 20, -7),
                           (46*s, 20, 7), (46*s, 26, 8), (43*s, 26, 8)], .82, "black", 8))
    t.add(m.box(-4, 4, 32, 40, 21.5, 23.6, "charcoal", .5),
          m.box(-2.4, 2.4, 35, 45, 22.6, 24.5, "ochre", .6),
          m.tube((-3, 43, 24), (3, 43, 24), .87, "charcoal", 8),
          m.tube((0, 37.6, 23.8), (0, 37.6, 25.5), 1.2, "black", 8))
    return metres(t)


def flask():
    """One litre vacuum flask with screw stopper and insulated drinking cup."""
    t = cm("gear_flask_tea_a", 52, .09)
    t.add(m.lathe([(0, 0), (4.7, 0), (5.1, .5), (5.1, 2), (4.96, 2.25),
                   (4.96, 3.6), (4.96, 4.25), (4.96, 20.4), (4.96, 21.05), (4.96, 22),
                   (5.1, 22.3), (5.1, 23.8), (4.8, 24.2), (4.5, 25), (3, 26.4),
                   (3, 27.6), (0, 27.6)], 28, "teal",
                  colours=["charcoal"]*3 + ["steel", "teal", "cream", "teal", "cream", "teal",
                                               "steel", "steel", "charcoal", "teal", "teal", "steel", "steel"]),
          m.lathe([(0, 27.3), (2.65, 27.3), (2.65, 28), (3.1, 28), (3.1, 29.7),
                   (2.8, 30), (0, 30)], 20, "charcoal"))
    t.add(m.path_tube([(-4.5, 22.9, 0), (-7, 22.9, 0), (-8.3, 21.5, 0),
                       (-8.3, 9, 0), (-7, 7.8, 0), (-4.5, 7.8, 0)], .93, "charcoal", 10))
    t.add(m.lathe([(0, 0), (3.8, 0), (4.2, .4), (4.6, 7.1), (4.6, 7.9),
                   (4.14, 7.9), (4.14, 7), (3.8, 1), (0, 1)], 28, "teal", at=(12, 0, 2),
                  colours=["teal"]*3 + ["steel", "steel", "galv_dark", "charcoal", "black"]),
          m.path_tube([(16, 6.55, 2), (18.5, 6.55, 2), (19.2, 5.9, 2),
                       (19, 3, 2), (17, 1.8, 2), (15.85, 1.8, 2)], .59, "teal", 8))
    return metres(t)


def watering_can():
    """Ten litre can, 26 cm across, with a removable perforated rose."""
    t = cm("yard_watering_can_a", 50, .16)
    t.add(m.lathe([(0, 0), (12.1, 0), (12.8, .7), (12.8, 2), (12.5, 2.4),
                   (13, 23), (13.3, 23.5), (13.3, 24.6), (12.6, 25), (9.5, 27),
                   (9.5, 27.8), (8.8, 27.8), (8.8, 26.3), (12.2, 24), (11.9, 1), (0, 1)],
                  28, "tank_green", colours=["tank_rib"]*4 + ["tank_green"] + ["tank_rib"]*3 +
                  ["tank_green"]*3 + ["tank_green"]*4))
    t.add(m.path_tube([(-11.8, 22, 0), (-17, 22, 0), (-20, 19, 0), (-20, 11, 0),
                       (-17, 6, 0), (-12, 5, 0)], 1.45, "tank_rib", 12),
          m.path_tube([(-11, 25, 0), (-10, 32, 0), (-7, 36.5, 0), (-4, 37.5, 0),
                       (5, 37.5, 0), (9, 35, 0), (11, 25, 0)], 1.45, "tank_rib", 12))
    t.add(m.tube((10.6, 5, 0), (33.5, 27.9, 0), 3.6, "tank_green", 14, r1=1.55),
          m.tube((12.4, 23, 0), (26, 20, 0), .7, "tank_rib", 8))
    rose = m.lathe([(0, 0), (2, 0), (2, 2.8), (4.9, 5.4), (5.1, 6.6), (4.7, 7), (0, 7)],
                   20, "yellow", colours=["charcoal", "charcoal", "yellow", "yellow", "yellow", "sand"])
    for r, n in ((0, 1), (1.7, 6), (3.5, 12)):
        for x, z in m.ngon(0, 0, r, n):
            rose += m.tube((x, 6.6, z), (x, 7.18, z), .31, "charcoal", 6, exact=True)
    t.add(m.move(m.rotate(rose, "z", -45), 32.4, 26.8, 0))
    return metres(t)


def birdbath():
    """Cast stone, 52 cm rim. A low island of river stones offers a dry perch."""
    t = cm("yard_birdbath_a", 46)
    t.add(m.lathe([(0, 0), (15, 0), (16, 1), (16, 3.5), (15, 4.6), (12, 5),
                   (11, 8), (8, 12), (6.6, 17), (5, 46), (6.5, 51), (9, 54), (10, 58), (0, 58)],
                  24, "concrete", colours=["concrete_dark"]*4 + ["concrete"]),
          m.lathe([(0, 57), (9, 57), (14, 58.5), (21, 62), (25, 66), (26, 69),
                   (26, 71), (25, 72), (23, 72), (22, 71), (20.5, 68), (16, 65), (10, 64), (0, 64)],
                  32, "concrete", colours=["concrete"]*5 + ["mortar"]*4 + ["concrete_dark"]))
    for y, r in ((13, 8.5), (50, 7), (54, 10)):
        t.add(m.lathe([(r-2, y-1), (r, y-1), (r+.45, y), (r, y+1), (r-2, y+1)], 20, "mortar"))
    t.add(m.lathe([(0, 64.5), (16, 64.5), (21.9, 69.4), (0, 69.4)], 32, "sky", tone=.09))
    for x, z, r in ((-14, -7, 4.2), (-9, -10, 3.2), (-15, -2, 2.5)):
        t.add(m.blob((x, 68.3, z), (r, r*.78, r*.84), "concrete_dark", smooth=True))
    for r in (3, 6):
        t.add(m.lathe([(r-.6, 69), (r+.45, 69), (r, 69.67)], 16, "glass", exact=True, at=(6, 0, 4)))
    return metres(t)


def rolling_pin():
    """46 cm rolling pin on a 40 by 30 cm laminated breadboard."""
    t = cm("gear_rolling_pin_a", 48, .12)
    for i in range(8):
        x = -20 + 5*i
        t.add(m.box(x, x+5, 0, 2, -15, 15, "wood", .16, tone=(.08, -.04, 0, .12)[i%4]))
    dough = [(x*(1+.046*math.sin(i*4)), z*(1+.065*math.cos(i*3))) for i, (x, z) in
             enumerate(m.ngon(0, 0, 15.2, 26, ry=12.6))]
    t.add(m.prism(dough, 1.9, 2.46, "cream", axis="y", bevel=.14))
    roller = m.lathe([(0, -14), (2.7, -14), (3, -13.65), (3, 13.65), (2.7, 14), (0, 14)],
                     28, "sand", axis="x")
    handle = m.lathe([(0, 13.7), (1, 13.7), (1, 14.6), (1.65, 14.8), (1.65, 15.4),
                      (1.1, 16.2), (1.13, 17), (1.8, 20.7), (1.8, 21.8), (1.4, 22.6),
                      (.7, 23), (0, 23)], 20, "wood_dark", axis="x", colours=["steel"]*2 + ["wood_dark"])
    roller += m.both_sides(handle)
    t.add(m.move(m.rotate(roller, "y", -13), 0, 5.4, -2))
    return metres(t)


def hosepipe():
    """Half-inch hose on a saddle below a standpipe tap."""
    t = cm("yard_hosepipe_a", 48, .18)
    t.add(m.box(-9, 9, 0, 4, -8, 9, "concrete", .8),
          m.tube((0, 3, 0), (0, 81, 0), 2, "galv", 12),
          m.tube((0, 79, 0), (0, 83, 0), 2.5, "galv_dark", 10),
          m.tube((0, 81, 0), (0, 81, 10), 1.6, "ochre", 10),
          m.tube((0, 81, 7), (0, 86, 7), 1.3, "ochre", 8),
          m.tube((-4.5, 86, 7), (4.5, 86, 7), .96, "red", 8),
          m.path_tube([(0, 81, 8), (0, 81, 13), (0, 79, 15), (0, 76, 15)], 1.42, "ochre", 10),
          m.tube((0, 73, 15), (0, 77, 15), 1.64, "orange", 10))
    t.add(m.box(-8, 8, 59, 61, .8, 16, "charcoal", .6),
          m.box(-8, 8, 58, 66, 15, 16.8, "charcoal", .7))
    # Start at the tap, run down the left side and wind forwards around the saddle.
    line = [(0, 74, 15), (-1, 70, 15), (-6, 69, 13), (-15, 67, 10),
            (-20, 63, 6), (-22, 56, 4), (-21, 48, 4)]
    for i in range(6*26+1):
        a = i*math.tau/26
        r = 19.8 + .8*math.sin(a/3)
        line.append((-r*math.cos(a), 39 - 23*math.sin(a), 3.6 + 1.82*i/26))
    line += [(-20, 30, 14.8), (-17, 19, 15), (-14, 14, 15.5), (-10, 11, 16), (-5, 9, 16.5), (0, 8, 17),
             (6, 8, 17.5), (11, 9, 18), (17, 11.5, 18), (21, 15, 18), (24, 20, 18), (25, 24, 18), (25, 32, 18)]
    t.add(m.path_tube(line, .98, "tank_rib", 8, up=(0, 0, 1)))
    t.add(m.lathe([(0, 29), (2.1, 29), (2.1, 33), (1.25, 33), (1.25, 40),
                   (2.15, 42), (2.15, 46), (1.9, 46.4), (1.52, 46.4), (1.52, 45.2), (0, 45.2)],
                  16, "orange", at=(25, 0, 18), colours=["orange"]*3 + ["rubber", "orange", "orange", "rubber", "rubber", "black", "black"]))
    return metres(t)


THINGS = {
    "gear_grater_a": grater,
    "gear_torch_a": torch,
    "gear_pegs_basket_a": pegs,
    "gear_dustpan_a": dustpan,
    "gear_kist_a": kist,
    "gear_flask_tea_a": flask,
    "yard_watering_can_a": watering_can,
    "yard_birdbath_a": birdbath,
    "gear_rolling_pin_a": rolling_pin,
    "yard_hosepipe_a": hosepipe,
}
