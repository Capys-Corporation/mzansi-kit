"""At the toll plaza, along the pavement and in the park."""
from math import cos, sin, tau

from kit import mesh as m
from kit.mesh import box, tube, prism, rect, rotate


def turned(profile, colour, n=16, **kw):
    return m.lathe(profile, n, colour, exact=True, **kw)


def toll():
    t = m.Thing("road_booth_toll_a")
    # Looking down the lane, the driver's right is beside the island.
    t.add(box(.24, 2.36, 0, .18, -1.98, 1.98, "concrete", .08),
          box(.54, 2.12, .16, 1.13, -1.24, 1.24, "cream", .04),
          box(.51, 2.15, .22, .4, -1.27, 1.27, "navy"),
          box(.5, 2.16, .93, 1.04, -1.28, 1.28, "teal"),
          box(.48, 2.18, 2.19, 2.52, -1.29, 1.29, "cream", .035),
          box(.36, 2.3, 2.49, 2.63, -1.4, 1.4, "navy", .03))
    for x in (.62, 2.04):
        for z in (-1.15, 1.15):
            t.add(box(x-.09, x+.09, 1.09, 2.24, z-.09, z+.09, "navy"))
        for y in (1.16, 2.16):
            t.add(box(x-.067, x+.067, y-.046, y+.046, -1.064, 1.064, "navy"))
    for z in (-1.15, 1.15):
        t.add(box(.66, 2, 1.1, 2.23, z-.025, z+.025, "glass", mat="glass"),
              box(1.26, 1.33, 1.1, 2.23, z-.066, z+.066, "navy"))
    # A half-open sash on a second track, ledge and rear access door.
    for x, z in ((.65, -.52), (.565, -.01)):
        t.add(box(x-.016, x+.016, 1.16, 2.14, z-.55, z+.55, "glass", mat="glass"))
        for p in (z-.53, z+.53):
            t.add(box(x-.04, x+.04, 1.15, 2.15, p-.028, p+.028, "navy"))
    t.add(box(.29, .84, 1.06, 1.145, -.94, 1.01, "galv", .016),
          box(1.95, 2.08, 1.09, 2.23, -1.13, 1.13, "cream"),
          box(2.05, 2.22, .17, 2.25, -.54, .54, "navy", .025),
          box(2.2, 2.25, .23, 2.19, -.46, .46, "teal"),
          box(2.23, 2.29, 1.27, 2, -.35, .35, "glass"),
          box(2.24, 2.34, 1, 1.06, .18, .4, "steel"))
    for i in range(5):
        t.add(box(.85, 1.78, .47+i*.08, .51+i*.08, -1.29, -1.22, "galv_dark"))
    for x in (-3.62, 1.34):
        if x < 0:
            t.add(box(x-.24, x+.24, 0, .68, -.44, .44, "concrete", .06))
        t.add(box(x-.15, x+.15, .6 if x < 0 else 2.58, 4.62, -.19, .19, "galv"),
              tube((x, 3.55, 0), (x+(.94 if x < 0 else -.94), 4.54, 0), .102, "galv_dark"))
    t.add(box(-3.97, 2.43, 4.48, 4.71, -.21, .21, "navy"),
          box(-4.02, 2.49, 4.68, 4.96, -1.58, 1.58, "teal", .045),
          box(-4.06, 2.53, 4.93, 5.03, -1.62, 1.62, "white", .024),
          box(-2.65, -.64, 4.31, 4.91, 1.42, 1.65, "navy", .04),
          box(-2.56, -.73, 4.39, 4.83, 1.63, 1.69, "sign_white"))
    for i in range(9):
        x = -3.7+i*.73
        t.add(box(x, x+.06, 5, 5.08, -1.54, 1.54, "galv"))
    for z in (-1, 1):
        t.add(box(-2.36, -.84, 4.59, 4.7, z-.1, z+.1, "lamp_white"))
    t.add(box(.32, .75, .16, 1.39, 1.4, 1.87, "navy", .04),
          tube((.52, 1.14, 1.82), (.52, 1.14, 1.98), .17, "galv", 8),
          box(.79, 1.14, 1.14, 2.07, 1.21, 1.51, "charcoal", .045))
    t.add(box(.85, 1.08, .84, 1.27, 1.18, 1.406, "charcoal"),
          box(.72, 1.12, 1.1, 1.29, -.77, -.25, "charcoal", .03))
    for y, sw in ((1.84, "lamp_red"), (1.42, "tank_green")):
        t.add(tube((.965, y, 1.48), (.965, y, 1.56), .127, sw, 8))
    stripes = [("sign_red", [rect(x, 1.076, x+.32, 1.204)]) for x in [-3.2+i*.69 for i in range(6)]]
    t.add(prism(rect(-3.29, 1.07, .71, 1.21), 1.955, 2.04, "white",
                paint_hi=dict(regions=stripes), paint_lo=dict(regions=stripes)))
    return t.settle()


def arrow():
    t = m.Thing("road_board_arrow_a")
    t.add(box(-.76, .76, .35, .49, -.78, .69, "galv_dark", .025),
          tube((-.99, .3, 0), (.99, .3, 0), .075, "charcoal"),
          box(-.57, .57, .47, .87, -.71, -.22, "galv", .04),
          box(-.6, .6, .84, .92, -.74, -.19, "navy", .02))
    for s in (-1, 1):
        x = s*.91
        t.add(turned([(.14, -.1), (.25, -.1), (.3, -.065), (.3, .065), (.25, .1), (.14, .1)],
                     "rubber", at=(x, .3, 0), axis="x"),
              tube((x-.112, .3, 0), (x+.112, .3, 0), .156, "galv", 8),
              tube((x, .3, 0), (x+s*.14, .3, 0), .075, "charcoal"),
              prism([(-.46, .4), (-.28, .71), (.28, .71), (.46, .4),
                     (.405, .4), (.25, .655), (-.25, .655), (-.405, .4)],
                    x-.18, x+.18, "navy", axis="x"))
        for z in (-.64, .56):
            t.add(box(s*.66-.04, s*.66+.04, .025, .6, z-.04, z+.04, "steel"),
                  box(s*.66-.1, s*.66+.1, 0, .05, z-.1, z+.1, "charcoal"))
        x = s*.46
        t.add(box(x-.055, x+.055, .46, 2.5, -.07, .07, "galv"),
              tube((x, .46, .61), (x, 1.24, .01), .045, "galv_dark"),
              tube((s*.68, .39, -.62), (0, .39, -2.04), .066, "steel", 4, smooth=False),
              box(s*.59-.1, s*.59+.1, .37, .47, .66, .74, "lamp_red"))
    t.add(box(-.034, .034, .44, .53, -2.14, -2.06, "charcoal"),
          box(-.044, .044, .51, .56, -2.138, -1.914, "charcoal", .009),
          box(-.085, .085, .33, .46, -2.27, -1.8, "galv", .035),
          box(-1.21, 1.21, 1.28, 2.54, .045, .23, "charcoal", .045),
          box(-1.155, 1.155, 1.335, 2.485, .2, .265, "black"))
    for i in range(-5, 6):
        for j in ([0, -abs(i+5), abs(i+5)] if i in (-4, -3, -2) else [0]):
            t.add(turned([(0, .25), (.079, .25), (.079, .327), (.068, .327), (.061, .355), (0, .36)],
                         "charcoal", 10, axis="z", at=(i*.196, 1.91+j*.164, 0),
                         colours=["charcoal"]*3+["lamp_amber", "reflect"]))
    return t.settle()


def camera():
    t = m.Thing("road_camera_speed_a", ao_reach=.3)
    t.add(box(-.29, .29, 0, .19, -.29, .29, "concrete", .035),
          box(-.21, .21, .17, .245, -.21, .21, "galv_dark", .012),
          tube((0, .22, 0), (0, 3.24, 0), .114, "galv", 10),
          box(-.09, .09, .57, 1, .065, .144, "galv_dark", .018),
          box(-.063, .063, .6, .97, .13, .17, "steel", .009),
          box(-.021, .021, .87, .91, .16, .196, "black"),
          box(-.23, .23, 3.11, 3.29, -.2, .2, "galv_dark", .035),
          box(-.31, .31, 3.26, 4.03, -.36, .32, "cream", .045),
          box(-.34, .34, 4, 4.09, -.4, .48, "galv", .025),
          box(-.26, .26, 3.32, 3.98, .3, .37, "charcoal", .02),
          box(-.17, .17, 3.4, 3.54, .35, .409, "lamp_white", .012),
          turned([(0, .35), (.164, .35), (.164, .465), (.131, .465), (.12, .402),
                  (.093, .41), (.075, .438), (0, .45)], "black", axis="z", at=(0, 3.777, 0),
                 colours=["black", "black", "galv_dark", "black", "steel", "navy", "glass"]),
          box(-.238, .238, 3.33, 3.95, -.406, -.33, "galv", .022))
    for s in (-1, 1):
        for z in (-.16, .16):
            t.add(tube((.16*s, .23, z), (.16*s, .282, z), .026, "steel", 6, exact=True))
    # Projecting sun hood above the lens, with short side cheeks.
    t.add(box(-.207, .207, 3.94, 3.97, .35, .538, "charcoal"))
    for x in (-.193, .193):
        t.add(prism([(.35, 3.8), (.41, 3.8), (.531, 3.953), (.35, 3.953)],
                    x-.012, x+.012, "charcoal", axis="x"))
    t.add(box(.184, .269, 3.577, 3.704, -.441, -.35, "charcoal", .012))
    for y in (3.46, 3.83):
        t.add(box(-.27, -.2, y-.055, y+.055, -.433, -.35, "charcoal"))
    for s in (-1, 1):
        for i in range(4):
            x = s*.31
            t.add(box(x-.028, x+.028, 3.42+i*.08, 3.456+i*.08, -.24, .06, "galv_dark"))
    return t.settle()


def phone():
    t = m.Thing("street_phone_public_a", ao_reach=.18)
    t.add(box(-.22, .22, 0, .09, -.21, .21, "concrete", .018),
          box(-.085, .085, .08, 1.45, -.1, .07, "maroon", .012),
          box(-.362, .362, .98, 1.98, -.225, -.14, "maroon", .026),
          box(-.36, .36, .97, 1.035, -.19, .29, "cream", .015),
          box(-.395, .395, 1.95, 2.04, -.243, .45, "maroon", .03))
    for x in (-.345, .345):
        t.add(prism([(-.19, 1), (.13, 1), (.407, 1.59), (.407, 1.98), (-.19, 1.98)],
                    x-.028, x+.028, "maroon", axis="x", bevel=.012))
    t.add(box(-.215, .217, 1.18, 1.78, -.16, .065, "galv_dark", .028),
          box(-.065, .19, 1.215, 1.75, .05, .092, "galv", .013),
          box(-.033, .16, 1.57, 1.65, .08, .121, "charcoal", .008),
          box(.02, .126, 1.685, 1.71, .08, .125, "black"),
          box(.001, .123, 1.245, 1.302, .08, .13, "interior", .01))
    for i in range(3):
        for j in range(4):
            x, y = .002+i*.06, 1.365+j*.052
            t.add(box(x-.022, x+.022, y-.017, y+.017, .084, .123, "cream", .005))
    # Rear service cover with two recessed-looking fasteners.
    t.add(box(-.171, .171, 1.24, 1.724, -.257, -.21, "maroon", .012, tone=-.12))
    for y in (1.293, 1.67):
        t.add(tube((0, y, -.25), (0, y, -.274), .019, "galv_dark"))
    # The earpiece rests on a fork. The armoured cord loops below the shelf lip.
    t.add(box(-.208, -.082, 1.535, 1.61, .046, .164, "black", .01),
          prism([(-.193, 1.316), (-.11, 1.316), (-.118, 1.414), (-.118, 1.566),
                 (-.105, 1.67), (-.198, 1.67), (-.187, 1.56), (-.187, 1.41)],
                .153, .217, "navy", bevel=.012))
    for y in (1.34, 1.651):
        t.add(turned([(0, .087), (.068, .087), (.073, .114), (.06, .189), (.043, .228), (0, .235)],
                     "navy", 12, at=(-.151, y, 0), axis="z"))
    t.add(m.path_tube([(-.15, 1.3, .174), (-.18, 1.2, .31), (-.16, .96, .355),
                       (-.11, .88, .36), (-.035, .867, .36), (.04, .94, .348),
                       (.074, 1.09, .31), (.07, 1.13, .05), (.07, 1.2, .018)], .013, "black", 6))
    return t.settle()


def meter():
    t = m.Thing("street_meter_parking_a", ao_reach=.14)
    t.add(turned([(0, 0), (.14, 0), (.14, .043), (.086, .081), (.066, .18),
                  (.043, .19), (.043, 1.04), (0, 1.04)], "galv_dark"),
          prism([(-.086, .94), (.086, .94), (.115, 1.19), (.146, 1.31),
                 (-.146, 1.31), (-.115, 1.19)], -.099, .099, "tank_green", bevel=.016),
          turned([(0, -.124), (.142, -.124), (.191, -.077), (.191, .107),
                  (.171, .133), (.148, .133), (.145, .108), (0, .108)], "tank_green", 24,
                 axis="z", at=(0, 1.354, 0), colours=["tank_rib"]*2+["tank_green", "steel", "steel", "charcoal", "charcoal"]),
          box(-.078, .078, .988, 1.18, -.138, -.082, "tank_rib", .01),
          tube((0, 1.08, -.13), (0, 1.08, -.16), .025, "steel"),
          box(-.049, .049, 1.075, 1.097, .09, .129, "black"),
          tube((0, 1.172, .088), (0, 1.172, .152), .041, "galv", 12),
          box(-.067, .067, 1.159, 1.185, .14, .18, "steel", .005),
          tube((.054, 1.172, .17), (.054, 1.172, .204), .019, "charcoal", 10))
    # Just under a quarter of the dial left in the red, needle in the paid sector.
    def point(a, r):
        return r*sin(a), 1.322+r*cos(a)

    arc = [point((i-8)*.112, .157) for i in range(17)]
    zones = []
    for i in range(-7, 7):
        a, b = i*.111+.006, (i+1)*.111-.006
        zones.append(("red" if i < -4 else "tank_green",
                      [[point(a, .108), point(a, .143), point(b, .143), point(b, .108)]]))
    t.add(prism([(-.115, 1.33), *arc, (.115, 1.33)], .1, .14, "cream", paint_hi=dict(regions=zones)),
          prism([(-.012, 1.337), (.015, 1.337), point(.36, .125)], .134, .166, "black"),
          tube((0, 1.34, .124), (0, 1.34, .173), .022, "steel"))
    return t.settle()


def cast_post(t, top):
    t.add(turned([(0, 0), (.221, 0), (.221, .07), (.191, .098), (.19, .14),
                  (.155, .18), (.155, .231), (.155, .269), (.14, .58), (.16, .6), (.16, .65), (.125, .68), (.125, .718),
                  (.117, .76), (.081, .81), (.064, top-.24), (.095, top-.2),
                  (.095, top-.14), (.075, top-.12), (.113, top), (0, top)], "charcoal", 12,
                 colours=["ochre" if i in (6, 11, 16) else "charcoal" for i in range(20)]))


def lamp():
    t = m.Thing("street_lamp_park_a", ao_reach=.26)
    cast_post(t, 2.68)
    # Milk glass between the six corner irons.
    t.add(turned([(0, 2.65), (.13, 2.65), (.204, 2.74), (.204, 2.78), (0, 2.78)],
                 "charcoal", 6, smooth=False),
          turned([(0, 2.76), (.174, 2.76), (.252, 3.28), (0, 3.28)], "lamp_white", 6, smooth=False),
          turned([(0, 3.245), (.278, 3.245), (.318, 3.29), (.318, 3.32),
                  (.199, 3.367), (.09, 3.51), (0, 3.525)], "charcoal", 6, smooth=False,
                 colours=["charcoal", "charcoal", "ochre", "tank_green", "tank_green", "charcoal"]),
          turned([(0, 3.493), (.102, 3.493), (.102, 3.54), (.044, 3.562), (.06, 3.61),
                  (.044, 3.66), (0, 3.725)], "charcoal", 10))
    for i in range(6):
        a = tau*i/6
        t.add(tube((.174*sin(a), 2.77, .174*cos(a)), (.25*sin(a), 3.26, .25*cos(a)),
                   .022, "charcoal", 5, exact=True))
    return t.settle()


def fountain():
    t = m.Thing("street_fountain_drinking_a", ao_reach=.2)
    t.add(turned([(0, 0), (.245, 0), (.245, .066), (.187, .103), (.145, .15),
                  (.145, .687), (.175, .703), (.175, .716), (0, .716)], "teal", 20),
          turned([(0, .699), (.182, .729), (.265, .768), (.316, .848), (.316, .89),
                  (.298, .906), (.244, .906), (.224, .885), (.197, .821),
                  (.064, .778), (.042, .778), (.042, .758), (0, .758)], "steel", 24,
                 colours=["teal"]*4+["galv"]*3+["steel", "steel", "galv", "charcoal", "black"]),
          tube((0, .602, .12), (0, .602, .176), .066, "galv", 8),
          tube((0, .602, .167), (0, .602, .206), .046, "blue", 8),
          box(-.254, .254, 0, .164, .155, .55, "concrete", .025),
          box(-.27, .27, .146, .204, .134, .566, "concrete_dark", .012))
    for i in range(5):
        z = .217+i*.063
        t.add(box(-.225, .225, .198, .217, z, z+.027, "charcoal"))
    # A raised guard behind the angled outlet.
    t.add(turned([(0, .89), (.046, .89), (.046, .934), (.036, .952), (0, .952)],
                 "galv_dark", 12, at=(0, 0, -.265)),
          m.path_tube([(-.04, .92, -.28), (-.04, .99, -.28), (0, 1.008, -.28),
                       (.04, .99, -.28), (.04, .92, -.28)], .014, "steel", 5),
          rotate(turned([(0, 0), (.029, 0), (.029, .069), (.017, .069), (.017, .045), (0, .045)],
                        "galv", 12, at=(0, .922, -.256), colours=["galv"]*3+["black"]*2),
                 "x", 36, (0, .922, -.256)))
    return t.settle()


def plinth():
    t = m.Thing("town_plinth_empty_a")
    # Split joints in the two stone treads, staggered around the corners.
    for i, r in enumerate((1.2, .923)):
        y = i*.16
        t.add(box(-r+.05, r-.05, y, y+.143, -r+.05, r-.05, "concrete_dark"))
        for a in range(0, 360, 90):
            for j in range(3):
                x = -r+j*(2*r-.32)/3
                t.add(rotate(box(x+.003, x+(2*r-.32)/3-.003, y, y+.164,
                                 r-.32, r, "concrete", .009, tone=(j-1)*.045), "y", a))
    for r, lo, hi, colour, edge in (
            (.67, .298, .453, "concrete_dark", .025), (.615, .43, .563, "sand", .034),
            (.531, .536, .61, "bark", .01), (.495, .585, 1.777, "mortar", .035),
            (.527, 1.75, 1.82, "bark", .012), (.57, 1.802, 1.92, "sand", .023),
            (.645, 1.9, 2.06, "concrete_dark", .037)):
        t.add(box(-r, r, lo, hi, -r, r, colour, edge))
    t.add(box(-.335, .335, 1.01, 1.489, .48, .531, "wood_dark", .012),
          box(-.31, .31, 1.035, 1.464, .521, .559, "ochre", .009))
    for x in (-.273, .273):
        for y in (1.076, 1.423):
            t.add(tube((x, y, .55), (x, y, .577), .016, "wood_dark"))
    return t.settle()


def clock():
    t = m.Thing("town_clock_post_a", ao_reach=.32)
    cast_post(t, 2.92)
    centre = (0, 3.32, 0)
    t.add(turned([(0, -.144), (.453, -.144), (.48, -.107), (.48, .107),
                  (.453, .144), (0, .144)], "navy", 24, at=centre, axis="z"),
          turned([(0, 3.77), (.086, 3.77), (.086, 3.83), (.052, 3.86), (0, 3.925)], "ochre", 10))
    for s in (-1, 1):
        t.add(m.path_tube([(0, 2.56, 0), (s*.18, 2.668, 0), (s*.33, 2.842, 0),
                           (s*.33, 3.03, 0)], .031, "navy", 4, up=(0, 0, 1)))
    marks = []
    for i in range(12):
        a = tau*i/12
        w, r = (.021, .287) if i % 3 == 0 else (.014, .318)
        marks.append(("navy", [[(u*cos(a)+v*sin(a), v*cos(a)-u*sin(a)) for u, v in rect(-w, r, w, .374)]]))
    dial = prism(m.ngon(0, 0, .402, 24), .129, .176, "lamp_white", paint_hi=dict(regions=marks))
    dial += turned([(.39, .135), (.441, .135), (.441, .183), (.413, .207), (.39, .207)],
                   "ochre", 24, axis="z")
    # 10:10, with five degrees of hour-hand travel since ten o'clock.
    for angle, length, width, z in ((55, .233, .026, .199), (-60, .303, .015, .226)):
        hand = prism([(-width, -.044), (width, -.044), (width, length-.05),
                      (0, length), (-width, length-.05)], z-.029, z, "navy")
        dial += rotate(hand, "z", angle)
    dial += tube((0, 0, .16), (0, 0, .249), .043, "brick", 8)
    for angle in (0, 180):
        t.add(m.move(rotate(m.copy(dial), "y", angle), *centre))
    return t.settle()


def guard():
    t = m.Thing("street_tree_guard_a", ao_reach=.32)
    t.add(box(-.64, .64, 0, .078, -.64, .64, "wood_dark", .021),
          tube((0, .05, 0), (0, 1.64, 0), .062, "bark", 8, r1=.036),
          tube((0, 1.61, 0), (-.08, 2.98, .04), .039, "bark", r1=.015))
    for i in range(12):
        a = tau*(i+.5)/12
        x, z = .477*sin(a), .477*cos(a)
        t.add(tube((x, .056, z), (x, 1.31, z), .017, "charcoal", 4, smooth=False))
    for y in (.2, 1.14, 1.275):
        t.add(turned([(.451, y), (.494, y), (.494, y+.044), (.451, y+.044)],
                     "charcoal", 12, phase=15, smooth=False))
    for s in (-1, 1):
        x = s*.307
        t.add(tube((x, .057, 0), (x, 1.574, 0), .045, "wood", 6))
        y = 1.363+s*.048
        for side in (-1, 1):
            z = side*.038
            t.add(box(min(x, 0)-.012, max(x, 0)+.012, y, y+.063, z-.007, z+.007, "tank_green"))
        for u in (0, x):
            t.add(tube((u, y-.003, 0), (u, y+.066, 0), .049, "tank_green", 6))
    for i in range(10):
        a = i*2.4
        y = 1.56+i*.119
        d = .57-.033*i
        start = (-.058*(y-1.62), y, .029*(y-1.62))
        tip = (start[0]+d*sin(a), y+.345, start[2]+d*cos(a))
        t.add(tube(start, tip, .025, "bark", 5, r1=.011),
              m.blob(tip, (.343, .296, .328), "leaf", jitter=.18, seed=15+i, low_sw="leaf_dark",
                     top_sw="lime" if i%3 == 1 else "leaf"))
    t.add(m.blob((-.08, 3.036, .04), (.34, .4, .347), "leaf", jitter=.16, top_sw="lime"))
    return t.settle()


THINGS = {
    "road_booth_toll_a": toll,
    "road_board_arrow_a": arrow,
    "road_camera_speed_a": camera,
    "street_phone_public_a": phone,
    "street_meter_parking_a": meter,
    "street_lamp_park_a": lamp,
    "street_fountain_drinking_a": fountain,
    "town_plinth_empty_a": plinth,
    "town_clock_post_a": clock,
    "street_tree_guard_a": guard,
}
