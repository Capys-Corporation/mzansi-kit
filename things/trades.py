"""Street, shop and home. Dimensions here are centimetres."""
from math import atan2, cos, sin, tau

from kit import mesh as m
from things.common import cm, metres


def _stool(t, x, z, w, d, h, seat):
    for s in (-1, 1):
        a = x+s*(w/2-4)
        for b in (z-d/2+4, z+d/2-4):
            t.add(m.box(a-2, a+2, 0, h-4, b-2, b+2, "wood_dark", .45))
        t.add(m.box(a-1.5, a+1.5, h-12, h-4, z-d/2+4, z+d/2-4, "wood"))
        t.add(m.box(x-w/2+4, x+w/2-4, h-11, h-4, z+s*(d/2-4)-1, z+s*(d/2-4)+1, "wood"))
    t.add(m.box(x-w/2, x+w/2, h-5, h, z-d/2, z+d/2, seat, 1.5))


def newspaper():
    t = cm("street_stand_newspaper_a")
    for x in (-23, 23):
        t.add(m.box(x-2, x+2, 0, 4, -29, 29, "navy", .6),
              m.tube((x, 2, -24), (x, 107, -24), 1.55, "steel", 8))
    rack = m.box(-25, 25, 0, 116, -2, 0, "blue", .65)
    for x in (-23, 23):
        rack += m.box(x-1.5, x+1.5, -3, 118, -4, 1, "navy", .6)
    for i in range(3):
        y = 5 + 36*i
        rack += m.box(-25, 25, y-2, y+.25, -1, 11, "navy", .4)
        rack += m.box(-24.7, 24.7, y-.6, y+4, 9, 11.5, "blue", .5)
        # Bundles backed by a second, slightly skewed edition.
        rack += m.box(-17+i, 18+i, y, y+32, -.2, 4.4, "concrete", .8)
        lines = [("charcoal", [m.rect(-15, 26, 15, 28.5)]),
                 ("galv_dark", [m.rect(-15, 24, 15, 25)])]
        for j in range(3):
            x = -15+j*10.4
            photo = j == i
            if photo:
                lines.append(("ash", [m.rect(x, 13, x+9, 22)]))
            for k in range(4 if photo else 10):
                lines.append(("galv_dark", [m.rect(x, 5+k*1.8, x+8.8-(k%3), 5.75+k*1.8)]))
        stack = m.prism(m.rect(-17, 0, 17, 30), 7.9, 9.3, "white", bevel=.7,
                        paint_hi=dict(regions=lines))
        # Fan the folded sections just behind the front page.
        for j in range(3):
            z = 4.2+j*1.28
            stack += m.strip([(0, z), (14, z+.12), (25, z-.18), (30.8-.28*j, z-.8)],
                             .52, -17.5+.36*j, 17.5-.36*j, "white",
                             lambda h, depth, x: (x, h, depth), tone=-.06*j)
        stack += m.tube((-16.6, 29.4, 8), (16.6, 29.4, 8), 1.25, "white", 8)
        for f in stack:
            f.pts = [(x+.08*(i-1)*v, v+y, z) for x, v, z in f.pts]
        rack += stack
    t.add(m.move(m.rotate(rack, "x", -23), 0, 6, 21))
    return metres(t)


def shoeshine():
    t = cm("street_box_shoeshine_a", reach=.16)
    _stool(t, -37, -13, 31, 29, 33, "bread")
    t.add(m.box(-19, 27, 1, 21, -15, 15, "wood", .8),
          m.box(-20, 28, 0, 3, -16, 16, "wood_dark", .55),
          m.box(-20, 28, 20, 23, -16, 16, "bread", .55),
          m.box(-17, 25, 5, 18, 14, 16.5, "wood_dark", .6),
          m.path_tube([(-1, 12, 16), (-1, 12, 19), (9, 12, 19), (9, 12, 16)], .65, "ochre", 6))
    for x in (-16, 24):
        t.add(m.box(x-2, x+2, 17, 22, -16.8, -14.5, "charcoal"))
    t.add(m.prism([(-10, 22), (10, 22), (5, 27), (6, 34), (-6, 38), (-5, 27)],
                  0, 8, "wood_dark", "x", .5))
    sole = [(-5, -14), (5, -14), (5, -5), (7, 5), (6, 11), (3, 14), (-3, 14),
            (-6, 11), (-7, 5), (-5, -5)]
    rest = m.prism(sole, -2, 1, "bread", "y", .48) + m.prism(sole, .8, 2.1, "rubber", "y")
    t.add(m.move(m.rotate(rest, "x", 16), 4, 36, 0))
    for z, sw in [(-8, "maroon"), (3, "black")]:
        t.add(m.lathe([(0, 22.7), (4.6, 22.7), (4.6, 25), (5, 25), (5, 26),
                       (4.5, 26.4), (4, 26.4), (3.7, 26), (0, 26)], 10, sw, (-12, 0, z),
                      colours=["steel", "charcoal", "ochre", "ochre", sw]))
    for x, z, sw in [(16, -5, "bark"), (23, 3, "sand")]:
        for i in range(7):
            b = z-7+2*i
            t.add(m.box(x-2.35, x+2.35, 22.8, 26.6, b, b+1.85, sw, tone=-.08*(i%2)))
        t.add(m.box(x-2.8, x+2.8, 26, 28.4, z-7.8, z+7.8, "wood_dark", .8))
    # A polishing rag rolling over the near corner.
    rag = m.prism([(9, 22.8), (15, 22.8), (16.6, 21), (17.5, 13), (19, 12),
                   (18, 22), (16, 24.4), (9, 24)], -19, -7, "sky", "x", smooth=True)
    for f in rag:
        f.pts = [(x, y+.18*(x+13), z) for x, y, z in f.pts]
    t.add(rag)
    return metres(t)


def notice():
    t = cm("street_board_notice_a")
    for x in (-66, 66):
        t.add(m.box(x-4, x+4, 0, 202, -5, 5, "wood_dark", .8),
              m.box(x-5, x+5, 0, 18, -6, 6, "galv_dark", .8))
        for y in (102, 183):
            t.add(m.tube((x, y, 4), (x, y, 6.4), 1.6, "steel"))
    t.add(m.box(-63, 63, 96, 190, -3, 2, "wood"),
          m.box(-60, 60, 99, 187, 1, 4.5, "sand"),
          m.frame(-58, 58, 101, 185, 2.5, 8, 5, "wood_dark"))
    for y in (96, 189):
        t.add(m.box(-71, 71, y-3, y+3, -8, -2, "wood_dark", .6))
    t.add(m.box(-71, 71, 190, 204, -4, 4, "wood"),
          m.prism([(-23, 193), (0, 202), (23, 193), (23, 196), (0, 205), (-23, 196)],
                  -78, 78, "tank_green", "x"),
          m.tube((-79, 205, 0), (79, 205, 0), 2, "tank_rib", 8))
    for i, (x, y, w, h, tilt, sw) in enumerate([
            (-41, 180, 21, 30, -7, "white"), (-6, 176, 32, 22, 4, "cream"),
            (34, 181, 25, 35, -4, "sky"), (-35, 137, 30, 21, 5, "cream"),
            (1, 140, 21, 30, -3, "white"), (38, 134, 22, 23, 8, "white")]):
        sheet = m.strip([(-h, 11+i%3), (-h+4, 8.7), (-9, 7.5), (0, 7)], .45,
                        -w/2, w/2, sw, lambda v, z, u: (u, v, z), smooth=True)
        sheet += m.tube((0, -2.6, 4), (0, -2.6, 8), .55, "steel")
        sheet += m.blob((0, -2.6, 8.5), (1.7, 1.7, 1.7), ("red", "blue", "ochre")[i%3], smooth=True)
        t.add(m.move(m.rotate(sheet, "z", tilt), x, y, 0))
    return metres(t)


def washers():
    t = cm("shop_washers_laundry_a")
    t.add(m.box(-63, 63, 0, 15, -34, 35, "galv_dark", 1.4),
          m.box(-59, 59, 3, 10, 34, 37, "charcoal", .6))
    for s in (-1, 1):
        x = s*30.6
        t.add(m.box(x-30, x+30, 14, 98, -32, 30, "white", 1.5),
              m.box(x-30.3, x+30.3, 97, 100, -33, 32, "steel", .7),
              m.box(x-27, x+27, 81, 95, 29, 33, "navy", .8),
              m.box(x-24, x-7, 84, 92, 32, 35, "galv", .55),
              m.box(x-22, x-9, 88, 90, 34, 36.6, "charcoal"),
              m.box(x+11, x+23, 85, 91, 32, 35, "black"),
              m.tube((x+2, 88, 32), (x+2, 88, 37), 4, "white", 9))
        for j in range(3):
            a = x+13+3.5*j
            t.add(m.tube((a, 88, 34), (a, 88, 37), .9, ("lime", "sky", "sky")[j]))
        t.add(m.lathe([(0, 29), (23, 29), (24, 32), (24, 37), (22, 40), (18, 40),
                       (17, 38), (17, 32), (0, 32)], 24, "steel", (x, 52, 0), "z",
                      colours=["rubber", "rubber", "galv_dark", "galv", "white", "steel", "rubber", "navy"]),
              m.lathe([(0, 37), (17.6, 37), (17.6, 38.5), (13, 41), (0, 42)],
                      20, "glass", (x, 52, 0), "z", exact=True, mat="glass"),
              m.box(x+18, x+23, 45, 59, 36, 42, "charcoal", 1.2))
        # Cloth bunched against the window, one fold draped over the next.
        for i, (a, y, w, sw) in enumerate([(-4, 53, 10, "sky"), (6, 51, 8, "pink" if s>0 else "yellow"),
                                           (0, 47, 11, "white"), (-2, 43, 7, "blue")]):
            fold = [(w*j/6, y+1.8*sin(.65*j+i)+.9*cos(.42*j)+.026*j*j) for j in range(-6, 7)]
            t.add(m.strip(fold, 5, 31, 35.1+.49*i, sw,
                          lambda u, v, z: (x+s*(a+u), v, z), smooth=True))
        t.add(m.box(x-24, x+24, 21, 79, -34, -31, "galv", .7))
        for y in range(61, 76, 4):
            t.add(m.box(x-16, x+16, y, y+1.8, -36, -33, "charcoal"))
        t.add(m.tube((x+19, 89, -31), (x+19, 89, -38), 2.5, "blue", 8))
    t.add(m.box(-12, 12, 99, 114, 5, 29, "charcoal", 1),
          m.box(-10, 10, 101, 112, 28, 31, "steel", .5),
          m.box(-8, 2, 106, 108, 30, 33, "black"),
          m.tube((6, 106, 30), (6, 106, 34), 2.4, "maroon", 7))
    return metres(t)


def tyres():
    t = cm("shop_rack_tyres_a")
    for s in (-1, 1):
        for p in (-1, 1):
            x, z = 37*s, 21*p
            t.add(m.box(x-2, x+2, 0, 144, z-2, z+2, "navy"),
                  m.box(x-3, x+3, 0, 3, z-3, z+3, "steel"))
        for y in (8, 78, 136):
            t.add(m.box(36*s-1.5, 36*s+1.5, y, y+4, -22, 22, "galv_dark"))
        for y in (8, 78):
            t.add(m.box(-38, 38, y-1, y+5, 19*s-2, 19*s+2, "brick", .6))
    # 205/55 R16. Two deep grooves and alternating recessed shoulders.
    for y, centres in [(39, (-23, 0, 23)), (109, (-19, 10))]:
        for x in centres:
            wheel = m.lathe([(20.3, -8), (22, -10), (28, -10.25), (31.6, -9),
                             (31.6, -4), (30.3, -3.5), (31.6, -3), (31.6, 3),
                             (30.3, 3.5), (31.6, 4), (31.6, 9), (28, 10.25),
                             (22, 10), (20.3, 8)], 24, "rubber", axis="x",
                            colours=["black", "rubber", "rubber", "charcoal", "black", "black",
                                     "rubber", "black", "black", "charcoal", "rubber", "rubber", "black"])
            for i, f in enumerate(wheel):
                if i//24 in (3, 9):
                    f.smooth = False
                    f.tone = -.25 if i%2 else -.04
                points = []
                for a, b, c in f.pts:
                    # Recess every other shoulder vertex, with opposing chevrons.
                    if abs(a) == 9:
                        k = round(24*atan2(c, b)/tau)
                        if k%2:
                            b, c = b*.96, c*.96
                    points.append((a, b, c))
                f.pts = points
            t.add(m.move(wheel, x, y, 0))
    return metres(t)


def workbench():
    t = cm("shop_workbench_a")
    for x in (-68, 68):
        for z in (-29, 29):
            t.add(m.box(x-3, x+3, 1, 87, z-3, z+3, "navy", .6),
                  m.box(x-4, x+4, 0, 3, z-4, z+4, "charcoal"))
        t.add(m.box(x-2, x+2, 83, 163, -38, -32, "navy"))
    t.add(m.box(-75, 75, 85, 91, -35, 35, "wood", 1),
          m.box(-69, 69, 16, 20, -29, 29, "galv_dark", .6),
          m.box(-67, 67, 70, 86, -26, 28, "charcoal"),
          m.box(-72, 72, 94, 162, -35, -30, "galv_dark", 1),
          m.box(-73, 73, 159, 164, -37, -27, "navy", .55))
    for x in (-32, 32):
        t.add(m.box(x-31, x+31, 71, 84, 27, 31, "blue", .7),
              m.box(x-10, x+10, 77, 81, 30, 34, "steel", .6))
    # Open spanners with ring ends, hung from pegs.
    for i, x in enumerate((-55, -39, -23, -7)):
        y = 116+4*i
        t.add(m.tube((x, 149, -31), (x, 149, -21), 1.4, "ochre"),
              m.lathe([(2.6, -30.3), (4.4, -30.3), (4.4, -26), (2.6, -26)], 8, "galv",
                      (x, 147, 0), "z"),
              m.box(x-1.7, x+1.7, y+4, 144, -29.8, -26.4, "steel", .45))
        jaw = [(-5, 0), (-5, 5), (-2, 8), (2, 8), (5, 5), (5, 0), (3, -1),
               (3, 3), (0, 5), (-3, 3), (-3, -1)]
        t.add(m.prism([(a+x, b+y) for a, b in jaw], -30.2, -26, "galv"))
    t.add(m.box(10, 63, 128, 132, -31, -21, "navy", .6))
    for x in (16, 26, 36):
        t.add(m.tube((x, 108+x/4, -25), (x, 136, -25), .85, "steel"),
              m.tube((x, 131, -25), (x, 145, -25), 3, "seat", 8))
    t.add(m.box(51, 55, 108, 148, -28, -24, "bread", .7),
          m.box(44, 62, 143, 150, -30.4, -22, "charcoal", 1))
    # Cast body, fixed and moving jaws, screw boss and sliding handle.
    x = -46
    t.add(m.tube((x, 90, 20), (x, 95, 20), 12, "maroon", 12),
          m.box(x-6, x+6, 94, 103, 9, 44, "maroon", 1),
          m.box(x-9, x+9, 100, 106, 3, 21, "maroon", 1))
    for s in (-1, 1):
        profile = [(2, 101), (10, 101), (6, 112), (.35, 112), (.35, 108)]
        t.add(m.prism([(32+s*a, y) for a, y in profile], x-8, x+8, "maroon", "x", .5),
              m.box(x-8.5, x+8.5, 111, 114, 29+s*3, 35+s*3, "steel", .4))
    t.add(m.tube((x, 98, 43), (x, 98, 51), 3.6, "charcoal", 8),
          m.tube((x-8, 87, 48), (x+6, 106.25, 48), 1, "galv", 6))
    for a, b in [(-8, 87), (6, 106.25)]:
        t.add(m.blob((x+a, b, 48), (1.8, 1.8, 1.8), "steel", smooth=True))
    return metres(t)


def compressor():
    t = cm("shop_compressor_a")
    t.add(m.lathe([(0, -36), (8, -35), (13, -32), (16, -26), (16, 26),
                   (13, 32), (8, 35), (0, 36)], 12, "jac_deep", (0, 24, 0), "x"),
          m.box(-27, -16, 7, 14, -10, 10, "charcoal", .6),
          m.tube((-22, 9, -20), (-22, 9, 20), 1.6, "steel"),
          m.box(20, 27, 2, 13, -6, 6, "jac_deep", .8),
          m.box(19, 28, 0, 4, -7, 7, "rubber", .8))
    for s in (-1, 1):
        t.add(m.lathe([(0, -3), (8, -3), (9, -2), (9, 2), (8, 3), (5, 3),
                       (4, 3.7), (0, 3.7)], 20, "rubber", (-22, 9, 15*s), "z",
                      exact=True, colours=["rubber"]*5+["steel", "galv"]))
        t.add(m.path_tube([(24, 31, s*8), (36, 43, s*8), (41, 54, s*8),
                           (41, 54, s*2)], 1.4, "galv_dark", 6))
    t.add(m.tube((41, 54, -7), (41, 54, 23), 2, "navy", 8),
          m.box(-26, 19, 38, 42, -11, 12, "navy", .7),
          m.tube((-14, 50, -11), (-14, 50, 10), 9, "steel", 10),
          m.tube((-14, 50, -14), (-14, 50, -9), 8.5, "navy", 10),
          m.box(3, 15, 41, 60, -8, 8, "charcoal", 1))
    for y in (48, 51, 54, 57, 60):
        t.add(m.box(1, 17, y, y+1.4, -9, 9, "galv_dark"))
    guard = [(-24, 44), (-21, 41), (15, 41), (20, 46), (20, 55),
             (15, 60), (-16, 60), (-22, 57), (-24, 53)]
    t.add(m.prism(guard, 9.5, 15, "navy", bevel=1))
    for x in range(-18, 16, 4):
        t.add(m.box(x, x+1.7, 46, 55, 14, 16.3, "black"))
    # Regulator, Bourdon gauge and the hose looped over the tow handle.
    t.add(m.tube((24, 37, 2), (24, 49, 2), 2, "ochre", 8),
          m.tube((24, 48, 1), (24, 48, 10), 4.7, "charcoal", 10),
          m.tube((24, 48, 9), (24, 48, 11), 3.9, "white", 10),
          m.tube((23.5, 47.5, 10.8), (26, 50, 11.5), .38, "maroon"))
    coil = [(24, 42, 2), (29, 42, 9), (33, 49, 13), (37, 54, 14)]
    for j in range(49):
        a = j*tau/16
        coil.append((41+11*sin(a), 40+15.9*cos(a), 14+j*.15))
    coil += [(49, 54, 22), (54, 48, 22), (54, 35, 22)]
    t.add(m.path_tube(coil, .94, "sky", 6, up=(0, 0, 1)),
          m.tube((54, 36, 22), (54, 31, 22), 1.5, "ochre", 6),
          m.tube((54, 32, 22), (54, 28, 22), .8, "steel"))
    return metres(t)


def chair():
    t = cm("gear_high_chair_a")
    for s in (-1, 1):
        for p in (-1, 1):
            leg = m.lathe([(0, 0), (2.1, 0), (2.1, 4), (1.8, 4.4), (2.5, 61), (0, 61)],
                          12, "bread", exact=True, colours=["navy"]*3+["bread"])
            for f in leg:
                f.pts = [(x+s*(27-11*y/61), y, z+p*(32-19*y/61)) for x, y, z in f.pts]
            t.add(leg)
        t.add(m.box(18*s-2.6, 18*s+2.6, 58, 79, -16, 16, "sky", 1.8),
              m.box(18*s-3, 18*s+3, 76, 81, -17, 19, "white", 1.3))
    t.add(m.box(-21, 21, 57, 63, -19, 19, "white", 2),
          m.box(-16, 16, 62, 66, -16, 18, "sky", 1.8),
          m.box(-23, 23, 34, 37, 18, 31, "navy", 1),
          m.box(-20, 20, 36, 38, 21, 30, "bread", .7))
    back = m.box(-20, 20, 0, 43, -5, 0, "white", 2)
    back += m.box(-16, 16, 2, 40, -.8, 4, "sky", 2)
    # The lap belt rests on the pad and returns into slots at both ends.
    back += m.box(-15.5, 15.5, 10, 14, 3.6, 4.45, "navy")
    back += m.box(-3.5, 3.5, 9, 15, 4.2, 6, "ochre", .6)
    t.add(m.move(m.rotate(back, "x", -10), 0, 60, -13))
    tray = [(-25, 7), (-22, 3), (-15, 3), (-11, 9), (-6, 11), (6, 11),
            (11, 9), (15, 3), (22, 3), (25, 7), (25, 30), (21, 34), (-21, 34), (-25, 30)]
    t.add(m.prism(tray, 80, 84, "cream", "y", 1.2),
          m.box(-2.4, 2.4, 65, 81, 13, 15, "navy", .45))
    rim = [(-23, 84, 9), (-23, 84, 28), (-20, 84, 32), (20, 84, 32), (23, 84, 28), (23, 84, 9)]
    t.add(m.path_tube(rim, 1, "cream", 6, up=(0, 1, 0)))
    return metres(t)


def _cloth(sections, sw, n=16):
    """Oval cross sections with deeper folds towards the hem."""
    rings = []
    for x, y, z, w, d, ripple in sections:
        rings.append([(x+w*sin(a), y+ripple*.7*cos(3*a), z+d*cos(a)+ripple*sin(5*a+.5))
                      for a in (tau*j/n for j in range(n))])
    part = m.new_part()
    faces = [m.Face(rings[0][::-1], sw, part=part), m.Face(rings[-1], sw, part=part)]
    for low, high in zip(rings, rings[1:]):
        for j in range(n):
            faces.append(m.Face([low[j-1], low[j], high[j], high[j-1]], sw, smooth=True, part=part))
    return m.outward(faces)


def stand():
    t = cm("gear_hat_stand_a")
    t.add(m.lathe([(0, 4), (5, 4), (6, 9), (4, 17), (3, 30), (3, 145), (4, 150),
                   (3, 166), (2, 172), (0, 172)], 10, "wood_dark"),
          m.blob((0, 173, 0), (4, 4.5, 4), "wood", smooth=True),
          m.lathe([(19, 43), (21, 43), (21, 46), (19, 46)], 24, "wood"))
    for angle in range(0, 360, 90):
        leg = m.path_tube([(0, 19, 0), (9, 11, 0), (23, 8, 0), (29, 5, 0),
                           (30, 1, 0)], 2.6, "wood_dark", 6, up=(0, 0, 1))
        leg += m.tube((2, 44.5, 0), (20, 44.5, 0), 1, "ochre")
        hook = m.path_tube([(0, 145, 0), (12, 148, 0), (20, 154, 0), (23, 163, 0),
                            (25, 166, 0), (28, 166, 0), (30, 162, 0)], 1.6, "wood", 6, up=(0, 0, 1))
        hook += m.blob((30, 162, 0), (2.2, 2.5, 2.2), "wood_dark", smooth=True)
        t.add(m.rotate(leg, "y", angle+45), m.rotate(hook, "y", angle))
    hat = m.lathe([(0, 10), (8, 10), (9, 0), (17, -1), (18, 0), (11, 1),
                   (10.5, 4), (10, 10), (8, 12), (5, 11), (0, 11)], 24, "sand",
                  colours=["wood", "wood", "bread", "sand", "sand", "maroon", "sand"])
    t.add(m.move(m.rotate(hat, "z", -24), 29, 154, 0))
    # Hang a winter coat by its collar from the forward hook.
    t.add(_cloth([(0, 73, 28, 21, 9, 2.5), (1, 79, 28, 20, 9, 2.2),
                  (0, 106, 27, 16, 8, 1.6), (-1, 126, 28, 14, 8, 1),
                  (0, 147, 28, 18, 10, .8), (0, 155, 28, 15, 8, .5),
                  (0, 163, 28, 5, 5, 0)], "teal", 24))
    for s in (-1, 1):
        t.add(_cloth([(s*20, 96+s*3, 34, 5, 5, .7), (s*20, 102+s*3, 34, 5, 5, .6),
                      (s*22, 123, 30, 5.8, 6, .5), (s*19, 144, 28, 6, 7, .5),
                      (s*15, 152, 28, 6, 6, .3), (s*10, 157, 28, 4, 4, 0)], "teal", 10))
        lapel = [(s*x, y) for x, y in [(1, 131), (12, 149), (8, 150), (11, 155), (5, 162)]]
        collar = m.prism(lapel, 33, 38.7, "tank_green")
        for f in collar:
            f.pts = [(x, y, z-.32*max(0, y-149)-.2*abs(x)) for x, y, z in f.pts]
        t.add(collar)
    for y in (100, 111, 122):
        t.add(m.tube((0, y, 32), (0, y, 37.5), 1.3, "ochre"))
    return metres(t)


def piano():
    t = cm("party_piano_a")
    _stool(t, 0, 63, 56, 34, 48, "interior")
    t.add(m.box(-71, 71, 4, 118, -32, -4, "wood_dark", 1.2),
          m.box(-73, 73, 117, 121, -34, -1, "wood", .85),
          m.box(-72, 72, 2, 9, -33, 1, "wood_dark", .65),
          m.box(-66, 66, 12, 62, -6, -1, "wood", .8),
          m.box(-72, 72, 65, 70, -7, 30, "wood_dark", .8),
          m.box(-62, 62, 69, 71.5, 8, 27, "black"),
          m.box(-66, 66, 74, 80, -6, 13, "wood", 1),
          m.box(-63, 63, 73, 75, 11, 12.8, "maroon"))
    for s in (-1, 1):
        x = s*68
        t.add(m.box(x-3.5, x+3.5, 6, 117.5, -8, 1.5, "wood_dark", .6),
              m.box(x-5, x+5, 68, 78, -5, 29, "wood", 1),
              m.box(x-4.5, x+4.5, 3, 10, -9, 29, "wood_dark", .7),
              m.lathe([(0, 9), (4, 9), (4, 16), (3, 18), (2.5, 44), (4, 52),
                       (4, 55), (3, 57), (4, 61), (4, 66), (0, 66)], 12, "wood",
                      (x, 0, 23), exact=True))
        for z in (-26, 23):
            t.add(m.tube((x, 0, z), (x, 5, z), 3, "ochre", 8))
    # 52 naturals from A0 through C8. No accidental after B or E.
    for i in range(52):
        x = (i-26)*2.35
        t.add(m.box(x+.08, x+2.27, 71, 74, 12.7, 29, "sign_white"))
        if i < 51 and i%7 not in (1, 4):
            t.add(m.box(x+1.66, x+3.04, 73.97, 75.9, 13.6, 23, "black"))
    # Open music desk and ledge.
    t.add(m.box(-34, 34, 80, 83, -5, 12, "wood_dark", .55),
          m.box(-34, 34, 82, 85, 10, 12, "wood", .4))
    desk = m.frame(-27, 27, 3, 21, 0, 2.5, 3, "wood")
    for x in range(-20, 21, 10):
        desk += m.box(x-1, x+1, 1, 23, .25, 2.25, "wood")
    t.add(m.move(m.rotate(desk, "x", -12), 0, 82, 7))
    for x in (-7, 0, 7):
        t.add(m.tube((x, 6, 0), (x, 4, 12), 1.3, "ochre", 6),
              m.blob((x, 4, 13), (2.3, 1.35, 5), "ochre", smooth=True))
    for x in range(-60, 61, 30):
        t.add(m.box(x-3, x+3, 8, 118, -35, -31, "wood", .45))
    return metres(t)


THINGS = {
    "street_stand_newspaper_a": newspaper,
    "street_box_shoeshine_a": shoeshine,
    "street_board_notice_a": notice,
    "shop_washers_laundry_a": washers,
    "shop_rack_tyres_a": tyres,
    "shop_workbench_a": workbench,
    "shop_compressor_a": compressor,
    "gear_high_chair_a": chair,
    "gear_hat_stand_a": stand,
    "party_piano_a": piano,
}
