"""Farm and garden. Dimensions in centimetres until the final settle."""
from math import atan, atan2, cos, degrees, pi, sin
from random import Random

from kit import mesh as m


def finish(t):
    return t.scale(.01).settle()


def loft(rings, sw, colours=(), smooth=True):
    """Closed skin with a shared edge at each change of fabric or colour."""
    part = m.new_part()
    faces = []

    def face(points, colour):
        faces.append(m.Face(points, colour, smooth=smooth, part=part))

    face(rings[0][::-1], sw)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(a)):
            quad = [a[i-1], a[i], b[i], b[i-1]]
            colour = colours[k] if colours else sw
            face(quad[:3], colour)
            face([quad[0], *quad[2:]], colour)
    face(rings[-1], sw)
    return m.outward(faces)


def ramp():
    t = m.Thing("farm_ramp_loading_a")
    # 900 mm rise, with a level bridging deck at the truck end.
    angle = degrees(atan(.3))
    for i in range(6):
        x = -45 + i*15
        t.add(m.rotate(m.box(x, x+14.9, 0, 5, -314, 0, "wood", .45, .04*(i%3)), "x", angle),
              m.box(x, x+14.9, 89.7, 94.8, -395, -299, "wood", .45, .04*(i%3)))
    for i in range(13):
        z = -12-24*i
        t.add(m.rotate(m.box(-43, 43, 4.5, 8.5, z-3, z+3, "wood_dark", .55), "x", angle))
    for s in (-1, 1):
        x = s*47
        for z in (0, -100, -200, -300, -390):
            h = min(-.3*z, 90)
            t.add(m.box(x-4, x+4, 0, h+127, z-4, z+4, "galv_dark"),
                  m.box(x-6, x+6, 0, 5, z-7, z+7, "charcoal"))
            if z and s == 1:
                t.add(m.box(-45, 45, h-10, h+1, z-3, z+3, "steel"))
        for h in (0, 19, 47, 75, 108):
            x = s*(41 if not h else 53)
            sw = "charcoal" if not h else "wood"
            t.add(m.prism([(-394, h+80), (-300, h+80), (0, h-10 if h else 0),
                           (0, h+3), (-300, h+93), (-394, h+93)], x-3, x+3, sw, "x", .5))
        for z in (-100, -200, -300, -390):
            for y in (70, 103):
                h = min(-.3*z, 90)+y
                t.add(m.tube((s*55, h, z), (s*58, h, z), 2, "steel", 4))
        t.add(m.tube((s*47, 5, -205), (s*47, 87, -388), 4.7, "steel", 4))
    return finish(t)


def feeder():
    t = m.Thing("farm_feeder_hay_a")
    # Folded trough, open between the cheeks.
    t.add(m.prism([(-41, 43), (-32, 26), (32, 26), (41, 43), (38, 43),
                   (30, 29), (-30, 29), (-38, 43)], -88, 88, "galv", "x"))
    for s in (-1, 1):
        x = 86*s
        t.add(m.prism([(-41, 44), (-32, 26), (32, 26), (41, 44)], x-2.5, x+2.5, "galv_dark", "x"),
              m.prism([(-44, 124), (-10, 54), (10, 54), (44, 124)], x-2, x+2, "wood", "x", .7))
        for d in (-1, 1):
            t.add(m.tube((x, 0, d*40), (x, 58, d*8), 3.5, "charcoal"),
                  m.tube((x, 53, d*9), (x, 125, d*44), 3, "charcoal"))
        for y, z in ((54, 9), (124, 44)):
            t.add(m.tube((-90, y, s*z), (90, y, s*z), 3, "charcoal"))
        for x in range(-75, 76, 15):
            t.add(m.tube((x, 54, 9*s), (x, 124, 44*s), 1.5, "steel", 5))
    rnd = Random(71)
    sections = []
    for x in range(-85, 86, 10):
        peak = rnd.uniform(133, 145)
        sections.append([(x, y, z) for z, y in
                         [(-7, 56), (7, 56), (39, 121), (28, peak-6),
                          (rnd.uniform(-10, 10), peak), (-30, peak-4), (-39, 121)]])
    t.add(loft(sections, "thatch"))
    for i in range(16):
        x = -75+i*10
        z = 19*sin(2*i)
        t.add(m.path_tube([(x, 121, z), (x+4, 144+5*cos(i), z+6),
                           (x+9, 139+6*sin(i), z+14)], 1.8, "sand", 3,
                          tone=-.08*(i%4), up=(1, 0, 0)))
    for s in (-1, 1):
        for i in range(27):
            x = rnd.uniform(-78, 78)
            y = rnd.uniform(73, 128)
            z = (y-40)*.5
            drop = rnd.uniform(10, 32)
            dx = rnd.uniform(-9, 9)
            t.add(m.path_tube([(x, y-6, s*(z-17)), (x+dx, y+5, s*(z+5)),
                               (x+dx*1.4, y, s*(z+11)), (x+dx*2, y-drop, s*(z+14))],
                              rnd.uniform(1, 2.4), "sand", 3, tone=rnd.uniform(-.36, .08), up=(1, 0, 0)))
    return finish(t)


def stool():
    t = m.Thing("farm_stool_milking_a")
    t.add(m.lathe([(0, 38), (15, 38), (17, 39), (17, 41.5), (16, 42.5), (0, 42.5)],
                  12, "wood", (-18, 0, 0), colours=["wood_dark", "wood_dark", "wood", "wood", "wood"]))
    feet = []
    for a in (0, 2*pi/3, -2*pi/3):
        def leg(y):
            return (-18+sin(a)*(19-.24*y), y, -cos(a)*(19-.24*y))
        t.add(m.tube(leg(.49), leg(39), 2.1, "wood", 8, r1=2.8),
              m.tube(leg(34), leg(38.5), 3, "wood_dark", 8),
              m.tube(leg(38), (-18+sin(a)*9, 42.7, -cos(a)*9), 1.65, "wood_dark", 8))
        feet.append(leg(14))
    for i in range(3):
        t.add(m.tube(feet[i-1], feet[i], 1.2, "wood_dark"))
    # Rolled lip, foot ring and a nearly full ten litre pail.
    t.add(m.lathe([(0, 0), (11, 0), (11, 1.6), (10.6, 1.8), (13.8, 25), (14.4, 25.3),
                   (14.4, 26.2), (13.2, 26.2), (12.4, 20), (0, 20)], 12, "galv", (18, 0, 5),
                  colours=["steel", "steel", "steel", "galv", "white", "galv", "galv", "galv_dark", "white"]))
    for s in (-1, 1):
        t.add(m.tube((18+s*12, 23, 5), (18+s*15, 23, 5), 1.8, "charcoal", 7))
    t.add(m.path_tube([(18+14.7*cos(i*pi/12), 23+15*sin(i*pi/12), 5-6*sin(i*pi/12))
                       for i in range(13)], .44, "steel", 5),
          m.tube((14, 37.8, -.9), (22, 37.8, -.9), 1, "wood_dark", 7))
    return finish(t)


def bales():
    t = m.Thing("farm_bales_wool_a")
    # Each webbing band shares its edges with the indented sack.
    for s, cloth in ((-1, "sand"), (1, "mortar")):
        rings, colours = [], []
        for z in (-60, -56, -42, -39, -35, -31, -6, -2, 2, 6, 31, 35, 39, 42, 56, 60):
            r = 31 if abs(z) == 60 else 34 if abs(z) in (2, 35, 39) else 36
            rings.append([(s*39+x, 36+y+max(0, y/36)*2.3*sin(z*.21+s+x*.04), z+s*7) for x, y in
                          [(-r+7, -r), (r-7, -r), (r, -r+7), (r, r-8), (r-7, r),
                           (-r+7, r), (-r, r-8), (-r, -r+7)]])
            colours.append("tank_green" if z in (-35, 2, 39) else cloth)
        t.add(loft(rings, cloth, colours[1:]))
        for end in (-1, 1):
            z = end*60+s*7
            for d in (-1, 1):
                x = s*39
                t.add(m.prism([(x-29, 36+d*26), (x+29, 36+d*26), (x+23, 36+d*8),
                               (x+8, 36+d*(2+end*s)), (x-21, 36+d*6)], z-2, z+2, cloth, bevel=.8, tone=.09*d))
            rnd = Random(14+s+end)
            for i in range(5 if end == s else 2):
                t.add(m.blob((x+end*7+rnd.uniform(-10, 10), 36+rnd.uniform(-2, 3), z+end*(3 if end == s else 1)),
                             (8, rnd.uniform(4, 8), rnd.uniform(6, 10)), "white", 1, .09, i, smooth=True))
    return finish(t)


def sack(x, y, z, sw, trim, width, depth, height, seed):
    """A slouching gusseted bag with a turned hem and a dark hollow."""
    rnd = Random(seed)
    rings = []
    for h, rx, rz, shift in [(0, .65, .58, 0), (.1, .91, .92, 0), (.38, 1, 1, .05),
                              (.84, .89, .82, -.05), (.91, .95, .9, -.05), (1, .96, .9, -.05),
                              (.995, .86, .78, -.05), (.48, .78, .68, 0)]:
        ring = []
        for i in range(14):
            a = i*pi/7
            fold = 1 + .08*cos(5*a) + rnd.uniform(-.04, .04)
            ring.append((x+width*(shift+rx*fold*sin(a)),
                         y+height*h*(1+.045*sin(3*a)+.025*cos(a)), z+depth*rz*fold*cos(a)))
        rings.append(ring)
    return loft(rings, sw, [sw, sw, sw, sw, trim, trim, "bark"])


def ladder():
    t = m.Thing("farm_ladder_orchard_a")
    for s in (-1, 1):
        rail = m.box(-3, 3, 0, 240, -4, 4, "wood", .6)
        for f in rail:
            f.pts = [(x+s*(52-y/6), y, z+62-y*.25) for x, y, z in f.pts]
        t.add(rail)
    for i in range(8):
        y = 26+i*28
        w, z = 53-y/6, 62-y*.25
        t.add(m.box(-w, w, y-2, y+2, z-4.5, z+4.5, "sand", .6))
    t.add(m.tube((0, 1, -75), (0, 235, 1), 4.2, "wood_dark", 8, r1=3.5),
          m.tube((-17, 235, 3), (17, 235, 3), 3, "steel", 8),
          m.box(-17, 17, 238, 242, -4, 8, "wood_dark", .6))
    # Two canvas loops come over the fifth rung.
    t.add(sack(-9, 65, 60, "tank_rib", "cream", 20, 15, 41, 2))
    for s in (-1, 1):
        rings = []
        for y, z, dy, dz in [(98, 69, 0, 1), (128, 44, .7, .7), (142, 33, .5, 1),
                             (142, 21, 1, -.6), (133, 20, 0, -1), (97, 50, -.5, -.8)]:
            rings.append([(-9+s*11+u, y+k*dy, z+k*dz) for u, k in
                          [(-2, -1), (2, -1), (2, 1), (-2, 1)]])
        t.add(loft(rings, "cream"))
    return finish(t)


def tank():
    t = m.Thing("farm_tank_diesel_a")
    # Nominal 1000 litres, a one metre bore and 1.3 m between heads.
    half = [(0, 70), (39, 70), (47, 67), (50, 63), (50, 48), (51, 47), (51, 43), (50, 42)]
    t.add(m.lathe([(r, -x) for r, x in half] + half[::-1], 24, "brick_light", (0, 188, 0), "x",
                  colours=["brick_light"]*5+["maroon"]+["brick_light"]*3+["maroon"]+["brick_light"]*5))
    for s in (-1, 1):
        x = 45*s
        for d in (-1, 1):
            z = 38*d
            t.add(m.box(x-4, x+4, 0, 137, z-4, z+4, "charcoal", .5),
                  m.box(x-9, x+9, 0, 4, z-9, z+9, "steel"))
        t.add(m.prism([(-45, 130), (45, 130), (45, 158), (39, 158), (25, 145),
                       (0, 139), (-25, 145), (-39, 158), (-45, 158)], x-6, x+6, "charcoal", "x"),
              m.box(-48, 48, 122, 135, x-3, x+3, "galv_dark"),
              m.tube((x, 6, -38), (x, 129, 38), 3.5, "galv_dark", 4),
              m.tube((-45, 6, s*38), (45, 129, s*38), 3.5, "galv_dark", 4))
    t.add(m.lathe([(0, 235), (8, 235), (8, 245), (10, 245), (10, 250), (0, 250)], 8,
                  "galv", (-30, 0, 0), colours=["steel", "steel", "charcoal", "charcoal", "charcoal"]),
          m.lathe([(0, 235), (3, 235), (3, 247), (6, 247), (6, 249), (3, 251), (0, 251)],
                  8, "steel", (34, 0, 0)))
    # Outlet, slack delivery hose and nozzle in its cradle on the upright.
    t.add(m.tube((34, 155, 32), (34, 155, 61), 4, "galv_dark", 8),
          m.tube((34, 155, 53), (34, 166, 53), 1.8, "steel"),
          m.box(31, 48, 164, 167, 51, 55, "maroon"),
          m.path_tube([(34, 155, 59), (34, 150, 69), (20, 91, 70), (16, 39, 68),
                       (26, 20, 67), (49, 18, 65), (65, 31, 60), (66, 65, 55), (61, 89, 52)],
                      2.3, "rubber", 6),
          m.box(42, 62, 113, 120, 36, 51, "steel"),
          m.prism([(58, 86), (65, 88), (60, 107), (62, 115), (54, 123), (48, 118), (52, 105)],
                  47, 56, "navy", bevel=1),
          m.path_tube([(51, 119, 52), (39, 122, 52), (30, 118, 52)], 2, "steel", 6),
          m.path_tube([(52, 112, 52), (45, 105, 52), (50, 95, 52), (58, 95, 52)], 1.25, "charcoal", 4, up=(0, 0, 1)))
    # Flush warning triangle on a plate bolted to the drum.
    paint = [("yellow", [[(-43, 174), (3, 174), (-20, 213)]]),
             ("black", [[(-23, 197), (-17, 197), (-18.5, 185), (-21.5, 185)], m.rect(-22, 178, -18, 182)])]
    t.add(m.prism([(-48, 171), (8, 171), (-20, 219)], 46, 54, "black", paint_hi=dict(regions=paint)))
    return finish(t)


def leaf(p, a, length, width, rise, sw):
    """Fold a pointed blade along its midrib."""
    side = (-sin(a), 0, cos(a))
    axis = (length*cos(a), rise, length*sin(a))
    shoulder = m.add(p, m.mul(axis, .37))
    tip = m.add(p, axis)
    ring = [p, m.add(shoulder, m.mul(side, width)), tip, m.sub(shoulder, m.mul(side, width))]
    faces, part = [], m.new_part()
    for j, h in enumerate((width*.65, -width*.32)):
        middle = m.add(shoulder, (0, h, 0))
        for i in range(4):
            faces.append(m.Face([ring[i-1], ring[i], middle][::1-2*j], sw, smooth=True, part=part))
    return m.outward(faces)


def trellis():
    t = m.Thing("yard_trellis_beans_a")
    rnd = Random(37)
    rings = []
    for x in range(-105, 106, 15):
        h = rnd.uniform(9, 15) if abs(x) < 105 else 4
        rings.append([(x, 0, -23), (x, h, -12), (x, h+1, 10), (x, 0, 24)])
    t.add(loft(rings, "wood_dark"))
    for s in (-1, 1):
        t.add(m.tube((s*94, 0, 0), (s*91, 194, 0), 3.5, "wood", 8, r1=2.6),
              m.tube((s*91, 177, 1), (s*91, 185, 1), 5.7, "sand", 6))
    for y in (20, 181):
        t.add(m.tube((-101, y, 3), (101, y, 3), 2.3, "wood", 8))
    for j in range(6):
        x = j*31-77
        t.add(m.tube((x, 19, 3), (x, 182, 3), .65, "cream", 4))
        vine = [(x+4*sin(i*2+j), 8+i*14, 3+4*cos(i*2+j)) for i in range(13-j%3)]
        t.add(m.path_tube(vine, 1.15, "leaf_dark", 4, up=(1, 0, 0)))
        for i, p in enumerate(vine[1:]):
            a = i*2.4+j
            for d in (0, 1.7, 3.6):
                t.add(leaf(p, a+d, rnd.uniform(12, 21), rnd.uniform(4, 7),
                           rnd.uniform(-9, 9), rnd.choice(["leaf", "leaf_dark", "leaf"])))
            if (i+j)%3 == 0 and i >= 2:
                s = -1 if (i+j)%2 else 1
                dx = rnd.uniform(-9, 9)
                tip = m.add(p, (dx, -3, s*12))
                t.add(m.tube(p, tip, .8, "leaf", 4))
                for k in ((-1, 1) if i%3 == 1 else (1,)):
                    scale = .78 + .07*((j+i+k)%6)
                    pod = [m.add(tip, (k*u, v*scale, s*w)) for u, v, w in
                           [(0, 0, 0), (3, -6, 3), (4, -16, 4), (2, -23, 3)]]
                    t.add(m.path_tube(pod, 1.5, "lime", 4, up=(0, 0, 1)),
                          m.tube(pod[-1], m.add(pod[-1], (-3*k, -4, 0)), 1.2, "lime", 4, r1=.2))
    return finish(t)


def bench():
    t = m.Thing("yard_bench_potting_a")
    for s in (-1, 1):
        x = s*56
        t.add(m.box(x-3, x+3, 0, 86, 21, 27, "tank_rib", .5),
              m.box(x-3, x+3, 0, 139, -34, -28, "tank_rib", .5))
        for y in (16, 84):
            t.add(m.box(x-4, x+4, y-8, y+1, -28.5, 24, "tank_green"),
                  m.box(-58, 58, y-7.5, y+.7, s*28-2, s*28+2, "tank_green"))
    for i in range(5):
        z = i*12-29
        t.add(m.box(-65, 65, 84.5, 89, z, z+11.8, "wood", .45, tone=.05*(i%3)),
              m.box(-53.5, 53.5, 16.5, 20, z, z+11.8, "wood", tone=.06*(i%2)))
    for y in (96, 113, 130):
        t.add(m.box(-61, 61, y-7, y+7, -30, -26, "wood", .4))
    t.add(m.box(-65, 65, 137, 141, -35, -10, "tank_rib", .6))

    def pot(x, y, z, r, colour):
        profile = [(0, 0), (.65, 0), (.88, 1.32), (1, 1.32), (1, 1.72),
                   (.83, 1.72), (.54, .17), (0, .17)]
        t.add(m.lathe([(a*r, b*r) for a, b in profile], 16, colour, (x, y-.2, z), exact=True,
                      colours=[colour]*5+["brick_dark", "wood_dark"]))

    pot(-46, 141, -21, 9, "brick_light")
    pot(-26, 141, -21, 7, "tile")
    pot(44, 141, -21, 10, "brick")
    pot(-43, 89, -4, 16, "brick")
    pot(-18, 89, 9, 10, "brick_light")
    pot(23, 20, 1, 22, "tile")
    t.add(sack(38, 88.7, -3, "cream", "maroon", 20, 17, 36, 18),
          m.blob((37, 112, -3), (13, 10, 10), "wood_dark", 1, .12))
    # A dished steel scoop with a turned handle, laid diagonally.
    blade = loft([[(x, y+h, z) for h, z in [(0, 0), (2, -r), (3, -r), (1, 0), (3, r), (2, r)]]
                  for x, y, r in [(-14, 0, .6), (-5, 0, 5), (0, 0, 5), (3, 1, 1)]], "steel")
    blade += m.tube((2, 1.8, 0), (9, 2, 0), .85, "steel")
    blade += m.lathe([(0, 7), (1.7, 7), (2.2, 19), (1.5, 21), (0, 21)], 7, "maroon", (0, 2, 0), "x")
    t.add(m.move(m.rotate(blade, "y", -15), 9, 88.9, 19))
    return finish(t)


def swing():
    t = m.Thing("yard_swing_tyre_a")
    t.add(m.tube((-122, 230, 0), (122, 230, 0), 7.5, "wood_dark", 9))
    for s in (-1, 1):
        x = s*103
        for d in (-1, 1):
            t.add(m.tube((x, 2, d*89), (x, 231, 0), 6.3, "wood", 8),
                  m.tube((x, 157, d*29), (s*65, 230, 0), 3.8, "wood_dark", 6),
                  m.tube((x, 104, d*49), (x+s*10, 104, d*49), 2.6, "steel"))
        t.add(m.box(x+2.5*s-5.5, x+2.5*s+5.5, 99, 109, -57, 57, "wood_dark", .6),
              m.tube((x, 229, -10), (x, 229, 10), 3, "steel", 6))
        # Ropes tied off at the cross beam, through the tyre and back up the far wall.
        t.add(m.lathe([(0, -3), (8.4, -3), (8.4, 3), (0, 3)], 9, "thatch", (s*26, 230, 0), "x"),
              m.path_tube([(s*26, 228, 0), (s*15, 112, 0), (s*12, 104, 11),
                           (s*10, 86, 11), (s*10, 82, 0), (s*10, 86, -11),
                           (s*12, 104, -11), (s*15, 112, 0)], 1.55, "sand", 6, up=(1, 0, 0)),
              m.tube((s*15, 110, 0), (s*15.7, 119, 0), 2.8, "thatch", 7))
    side = [(18, 6), (18, 8), (23, 10), (28, 10), (31, 7), (32, 6)]
    t.add(m.lathe(side+[(r, -z) for r, z in side[::-1]], 28, "rubber", (0, 70, 0), "z"))
    for i in range(32):
        tread = m.rotate(m.box(-2, 2, 31, 32.6, -6.7, 6.7, "black"), "y", 12 if i%2 else -12)
        t.add(m.move(m.rotate(tread, "z", i*360/32), dy=70))
    rnd = Random(59)
    patch = [(rnd.uniform(38, 51)*cos(i*pi/10), rnd.uniform(67, 83)*sin(i*pi/10)) for i in range(20)]
    t.add(m.prism(patch, 0, .35, "thatch", "y"))
    return finish(t)


def rose(p, angle, pink):
    """Rolled petals with alternating scallops on the inner and outer rims."""
    sw, core = ("pink", "red") if pink else ("red", "maroon")
    flower = m.lathe([(0, -1), (4, 0), (8, 5), (7, 8), (4.6, 5),
                      (3.8, 10), (0, 7)], 8, sw, exact=True,
                     colours=["leaf_dark", sw, sw, core, sw, core])
    for f in flower:
        f.pts = [(x, y+(.11*x if y < 5 else 1.1*cos(4*a)), z)
                 for x, y, z in f.pts for a in [atan2(x, z)]]
    return m.move(m.rotate(m.rotate(flower, "x", 66), "y", angle), *p)


def arch():
    t = m.Thing("yard_arch_roses_a")
    for d in (-1, 1):
        z = d*32
        for s in (-1, 1):
            x = 68*s
            t.add(m.box(x-4, x+4, 0, 173, z-4, z+4, "cream", .55),
                  m.box(x-5, x+5, 0, 12, z-5, z+5, "bark"))
        arc = [(r*cos(i*pi/18), 170+r*sin(i*pi/18)) for r, steps in
               [(72, range(19)), (64, range(18, -1, -1))] for i in steps]
        t.add(m.prism(arc, z-3, z+3, "cream"))
    for i in range(13):
        slat = m.box(70, 74, -4, 4, -43, 43, "sand")
        t.add(m.move(m.rotate(slat, "z", i*15), dy=170))
    rnd = Random(32)
    for s in (-1, 1):
        for i in range(1, 8):
            y = i*21
            t.add(m.box(68*s-2, 68*s+2, y-2, y+2, -33, 33, "sand"))
        for d in (-1, 1):
            path = []
            for i in range(13):
                a = i*1.5+s
                # Swing clear of the post where the lower turn runs parallel to it.
                reach = 8.5 if i in (2, 3) and s == 1 else 6
                path.append((s*(68+reach*sin(a)), 4+i*14, d*(32+5*cos(a))))
            for i in range(1, 8 if s == 1 else 6):
                path.append((s*69*cos(i*.21), 170+69*sin(i*.21), d*(33+6*sin(i*2))))
            t.add(m.path_tube(path, 1.9, "leaf_dark", 4, up=(0, 0, 1)))
            for i, p in enumerate(path[1:]):
                for j in range(2 + i%2):
                    t.add(leaf(p, j*2.1+i, rnd.uniform(14, 22), rnd.uniform(5, 8),
                               rnd.uniform(-7, 10), rnd.choice(["leaf_dark", "leaf", "leaf"])))
                if i in ((3, 9, 15) if s == d else (5, 9, 14)):
                    q = m.add(p, (rnd.uniform(-9, 9), 5, 10*d))
                    t.add(m.tube(p, q, 1.3, "leaf_dark", 4),
                          rose(q, rnd.uniform(-42, 42)+(180 if d == -1 else 0), i%3 == 0))
    return finish(t)


THINGS = {
    "farm_ramp_loading_a": ramp,
    "farm_feeder_hay_a": feeder,
    "farm_stool_milking_a": stool,
    "farm_bales_wool_a": bales,
    "farm_ladder_orchard_a": ladder,
    "farm_tank_diesel_a": tank,
    "yard_trellis_beans_a": trellis,
    "yard_bench_potting_a": bench,
    "yard_swing_tyre_a": swing,
    "yard_arch_roses_a": arch,
}
