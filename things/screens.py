"""Displays in millimetres. The screen closes the opening in the bezel."""
import math

from kit import mesh as m


def rounded(x, y, w, h, r, steps=4):
    points = []
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(steps + 1):
            angle = (i + j / steps) * math.pi / 2
            points.append((x + a * (w/2-r) + r*math.cos(angle),
                           y + b * (h/2-r) + r*math.sin(angle)))
    return points


def display(t, w, h, border, depth, radius, shell, x=0, y=0, z=0, tilt=0,
            rise=1.5, lit=False, node="screen", trim="charcoal", markings=()):
    """Origin at the bottom of the front rim. Join each corner arc to one square corner."""
    part = m.new_part()
    casing = []
    bevel = min(radius*.4, depth*.18)
    mid = h/2 + border

    def ring(d, inset):
        return [(a, b, d) for a, b in rounded(0, mid, w+2*(border-inset),
                                              h+2*(border-inset), radius-inset)]

    def join(a, b, sw):
        for i in range(len(a)):
            casing.append(m.Face([a[i-1], a[i], b[i], b[i-1]], sw, part=part))

    back = ring(-depth, bevel)
    if markings:
        for tri, sw in m.paint_triangles([p[:2] for p in back], shell, markings):
            casing.append(m.Face([(a, b, -depth) for a, b in tri[::-1]], sw, part=part))
    else:
        casing.append(m.Face(back[::-1], shell, part=part))
    edge = ring(-depth+bevel, 0)
    lip = ring(-bevel, 0)
    rim = ring(0, bevel)
    join(back, edge, shell)
    join(edge, lip, shell)
    join(lip, rim, trim)
    inner = [(a*w/2, mid+b*h/2, 0) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for i in range(4):
        k = 5*i
        casing.append(m.Face([rim[k-1], rim[k], inner[i], inner[i-1]], trim, part=part))
        for j in range(k, k+4):
            casing.append(m.Face([rim[j], rim[j+1], inner[i]], trim, part=part))
    front = [(a, b, rise) for a, b, _ in inner]
    join(inner, front, "rubber")
    # Saturate the palette ramp so baked corner shade cannot tint the artwork.
    screen = m.Face(front, "sign_white" if lit else "black", 1 if lit else -1, part=part)
    m.move(m.rotate(casing + [screen], "x", -tilt), x, y, z)
    t.add(casing)
    t.part(node, m.centroid(screen.pts), [screen])


def finish(t):
    # Keep the exact stepped bezel and the small clearances of the fittings.
    return t.scale(.001)._stand()


def handset(t, y=0, tilt=0):
    lens = [(sw, [m.ngon(-24, 138, r, 16)]) for sw, r in
            (("steel", 6), ("black", 5), ("glass", 3), ("navy", 2))]
    lens.append(("lamp_white", [m.ngon(-11, 138, 2.2, 12)]))
    display(t, 68, 144, 4, 8, 8, "navy", y=y, tilt=tilt, markings=lens)
    bits = []
    for side, bottom, top in ((1, 81, 96), (-1, 96, 119)):
        bits += m.box(38*side-1, 38*side+1, bottom, top, -5.7, -2.3, "navy", .7, .39)
    bits += m.box(-8, 8, 149, 150.5, -.6, .4, "charcoal", .3, -.5)
    t.add(m.move(m.rotate(bits, "x", -tilt), dy=y))


def upright():
    t = m.Thing("gear_phone_upright_a")
    handset(t)
    return finish(t)


def desk():
    t = m.Thing("gear_phone_desk_a")
    handset(t, 15, 17)
    for s in (-1, 1):
        x = 25*s
        t.add(m.path_tube([(x, 17.5, 3), (x, 11, 3), (x, 11, -11), (x, 81, -30),
                           (x, 85, -40), (x, 2, -76), (x, 2, 6)],
                          2, "steel", 8, up=(1, 0, 0)))
        t.add(m.tube((x, 2, 4), (x, 12, 2), 2, "steel", 8))
        for z in (-58, -4):
            t.add(m.tube((x, 2, z-8), (x, 2, z+8), 3.9, "rubber", 8))
    t.add(m.tube((-25, 2, -68), (25, 2, -68), 2, "steel", 8))
    return finish(t)


def tablet():
    t = m.Thing("gear_tablet_a")
    display(t, 224, 140, 10, 8, 9, "galv", y=7, tilt=22,
            markings=[("black", [m.ngon(106, 144, 4, 16)])])
    t.add(m.prism(rounded(0, -48, 250, 124, 7), 0, 5, "maroon", "y", 1))
    fold = [(-109, 4), (-50, 95), (-43, 94), (-5, 4), (-12, 4),
            (-47, 87), (-102, 4)]
    t.add(m.prism(fold, -116, 116, "maroon", "x", 1, .045))
    t.add(m.box(-119, 119, 4, 8, 1, 6, "maroon", 1.4))
    return finish(t)


def keyboard(t, pitch, y, z):
    """15-unit ANSI layout, compact with a half-height function row."""
    rows = [[1]*14, [1]*13+[2], [1.5]+[1]*12+[1.5], [1.75]+[1]*11+[2.25],
            [2.25]+[1]*10+[2.75], [1.25]*3+[6.25]+[1.25]*4]
    for i, row in enumerate(rows):
        x = -7.5*pitch
        for j, width in enumerate(row):
            a = z+i*pitch
            b = a + pitch - 2
            if i == 0:
                a += pitch*.32
                if j in (1, 5, 9, 13):
                    x += pitch/4
            t.add(m.box(x+1, x+width*pitch-1, y-1, y+2.5, a, b, "charcoal",
                        tone=.14 if i and width == 1 else .035))
            x += width*pitch


def laptop():
    t = m.Thing("gear_laptop_plain_a")
    display(t, 304, 190, 7, 7, 6, "steel", y=11, z=-103, tilt=14)
    well = [("charcoal", [m.rect(-145, -94, 145, 25)])]
    t.add(m.prism(rounded(0, 0, 318, 222, 8), 0, 12, "steel", "y", 2,
                  paint_hi=dict(regions=well)))
    for s in (-1, 1):
        t.add(m.tube((s*95, 12, -106), (s*143, 12, -106), 5, "steel", 8, tone=-.46, phase=8))
        for z in (-69, -42):
            t.add(m.box(159*s-1, 159*s+1, 4, 8, z, z+14, "steel", tone=-.54))
    keyboard(t, 19, 12, -91)
    t.add(m.prism(rounded(0, 63, 115, 70, 4), 11, 12.6, "steel", "y", tone=-.18))
    return finish(t)


def monitor():
    t = m.Thing("office_monitor_a")
    display(t, 528, 297, 11, 25, 6, "charcoal", y=114, rise=5)
    t.add(m.prism(rounded(0, -24, 240, 178, 24), 0, 13, "steering", "y", 4),
          m.box(-30, 30, 8, 270, -77, -43, "steel", 6),
          m.box(-93, 93, 193, 314, -51, -21, "charcoal", 8))
    t.add(m.prism(rounded(-52, 185, 308, 129, 8), 0, 14, "charcoal", "y", 3, -.24))
    keys = len(t.nodes[t.name])
    keyboard(t, 19, 14, 128)
    m.move(t.nodes[t.name][keys:], dx=-52)
    t.add(m.path_tube([(-150, 6, 123), (-159, 2, 78), (-189, 2, 5), (-186, 2, -78),
                       (-155, 4, -114), (-108, 18, -119), (-76, 87, -85), (-64, 202, -40)],
                      2, "rubber", 6))
    mouse = m.lathe([(0, 0), (28, 0), (32, 8), (31, 18), (25, 29), (14, 35), (0, 36)],
                    16, "charcoal", exact=True, colours=["rubber", "rubber", "charcoal"])
    for f in mouse:
        f.pts = [(x+178, y, z*1.72+184+y*.35) for x, y, z in f.pts]
    t.add(mouse, m.tube((174, 31, 170), (182, 31, 170), 8, "steel", 8))
    return finish(t)


def television():
    t = m.Thing("gear_tv_flat_a")
    display(t, 1216, 684, 12, 26, 6, "charcoal", y=72, rise=5, trim="rubber")
    t.add(m.box(-468, 468, 94, 418, -66, -22, "charcoal", 14, -.08))
    for s in (-1, 1):
        for i in range(24):
            x = s*(105+i*14)
            t.add(m.box(x-4, x+4, 332, 383, -68, -62, "charcoal", tone=-.45))
        for d in (-1, 1):
            blade = m.prism([(s*438, 0), (s*470, 0), (s*407, 83), (s*380, 83)],
                          -29, -7, "steering", bevel=4)
            # Splay each blade in depth from the same socket.
            for f in blade:
                f.pts = [(x, y, z+d*(83-y)*1.60) for x, y, z in f.pts]
            t.add(blade)
    t.add(m.box(-42, 42, 59, 76, -22, -4, "charcoal", 3, -.32))
    return finish(t)


def billboard():
    t = m.Thing("street_screen_led_a")
    display(t, 6000, 3000, 90, 340, 38, "steering", y=4550, rise=5, lit=True)
    t.add(m.box(-960, 960, 0, 420, -1300, 400, "concrete", 55),
          m.box(-695, 695, 408, 503, -1100, 200, "charcoal", 16),
          m.tube((0, 490, -450), (0, 7020, -450), 406, "galv_dark", 16))
    for s in (-1, 1):
        for x in (-555, 0, 555):
            t.add(m.tube((x, 490, -450+s*520), (x, 576, -450+s*520), 60, "steel", 4))
        t.add(m.tube((s*310, 3790, -470), (s*1740, 5020, -470), 105, "galv_dark", 8))
    for y in (4930, 6820):
        t.add(m.box(-2780, 2780, y, y+245, -605, -310, "galv_dark", 18))
    for x in (-2430, -1350, 1350, 2430):
        t.add(m.box(x-74, x+74, 4650, 7340, -476, -320, "steel"))
    # Rear catwalk with an entry gap beside the ladder.
    t.add(m.box(-2730, 2730, 4390, 4520, -1610, -385, "charcoal", 20))
    for x in (-2460, -1180, 1180, 2460):
        t.add(m.tube((x, 4480, -1380), (x, 4740, -420), 42, "steel", 6))
    for x in (-2690, -1450, -200, 1040, 1950):
        t.add(m.tube((x, 4500, -1550), (x, 5550, -1550), 28, "galv", 6))
    for y in (5040, 5540):
        t.add(m.path_tube([(-2690, y, -330), (-2690, y, -1550), (1950, y, -1550)],
                          25, "galv", 6))
    for x in (2080, 2610):
        t.add(m.tube((x, 1200, -1630), (x, 5520, -1630), 38, "galv", 6))
    for y in range(1260, 4510, 290):
        t.add(m.tube((2070, y, -1630), (2620, y, -1630), 21, "steel", 6))
    return finish(t)


def stage():
    t = m.Thing("party_screen_stage_a")
    display(t, 4000, 2250, 55, 160, 18, "charcoal", y=690, rise=5)
    # Triangular truss, two chords at the audience side, one behind.
    def span(start, end, across, count):
        step = m.mul(m.sub(end, start), 1/count)
        points = [m.mul(across, -120), m.mul(across, 120), (0, 0, -205)]
        for i, offset in enumerate(points):
            t.add(m.tube(m.add(start, offset), m.add(end, offset), 25, "galv", 6))
            for j in range(count):
                a = m.add(start, m.mul(step, j))
                b = m.add(a, step)
                p, q = offset, points[i-1]
                if j % 2:
                    p, q = q, p
                t.add(m.tube(m.add(a, p), m.add(b, q), 14, "galv_dark", 4))
    span((-2390, 3260, -80), (2390, 3260, -80), (0, 1, 0), 14)
    for s in (-1, 1):
        x = 2240*s
        span((x, 86, -80), (x, 3140, -80), (1, 0, 0), 10)
        t.add(m.box(x-325, x+325, 0, 110, -840, 570, "steering", 22))
        for z in (-562, 300):
            t.add(m.box(x-250, x+250, 106, 320, z-186, z+186, "concrete_dark", 24),
                  m.path_tube([(x-92, 307, z), (x-92, 390, z), (x+92, 390, z),
                               (x+92, 307, z)], 17, "charcoal", 6))
        for y in (840, 2860):
            t.add(m.box(x-202, x+202, y-54, y+54, -128, -32, "charcoal", tone=-.22))
        t.add(m.box(s*1580-50, s*1580+50, 3020, 3170, -128, -32, "charcoal", tone=-.22))
    return finish(t)


def menu():
    t = m.Thing("shop_board_menu_a")
    for x, node in zip((-978, 0, 978), ("screen", "screen_2", "screen_3")):
        display(t, 944, 531, 14, 62, 9, "charcoal", x=x, rise=5, lit=True, node=node)
        for s in (-1, 1):
            a = x+s*225
            t.add(m.box(a-27, a+27, 51, 508, -104, -56, "galv_dark", 6))
        for i in range(16):
            a = x-300+i*40
            t.add(m.box(a, a+23, 487, 521, -65, -58, "charcoal", tone=-.4))
    for y in (110, 384):
        t.add(m.box(-1390, 1390, y, y+67, -137, -97, "steering", 6))
    return finish(t)


def held():
    t = m.Thing("gear_hand_phone_a", smooth_angle=68)
    handset(t, 92)
    skin = "skin_warm"

    def close_rings(rings, sw):
        sides = len(rings[0])
        part = m.new_part()
        faces = [m.Face(rings[0], sw, part=part), m.Face(rings[-1][::-1], sw, part=part)]
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                for tri in ([a[i-1], b[i-1], b[i]], [b[i], a[i], a[i-1]]):
                    faces.append(m.Face(tri, sw, smooth=True, part=part))
        t.add(m.outward(faces))

    def loft(rows, sw=skin, sides=10):
        # Cross sections through wrist, palm or digit, narrowing at the joints.
        rings = [[(x+rx*math.cos(a), y, z+rz*math.sin(a))
                  for a in (math.tau*i/sides for i in range(sides))]
                 for x, y, z, rx, rz in rows]
        close_rings(rings, sw)

    loft([(-16, 0, -22, 44, 38), (-16, 22, -22, 42, 36), (-15, 45, -21, 39, 34)],
         "blue", 16)
    loft([(-16, 23, -22, 42, 37), (-16, 27, -22, 47, 40), (-15, 39, -21, 46, 39),
          (-15, 42, -21, 44, 37), (-15, 45, -21, 46, 39),
          (-15, 54, -20, 44, 37), (-15, 57, -20, 40, 34)], "sky", 16)
    loft([(-15, 48, -20, 33, 25), (-14, 73, -20, 29, 21), (-11, 89, -21, 30, 20),
          (-6, 108, -24, 37, 20), (-3, 130, -25, 43, 19), (-2, 153, -24, 42, 17),
          (0, 170, -22, 37, 14), (3, 183, -20, 26, 10), (5, 189, -19, 13, 6)], sides=16)
    loft([(-25, 99, -22, 10, 8), (-33, 115, -19, 15, 13), (-41, 132, -13, 12, 12),
          (-46, 149, -3, 10, 11), (-47, 164, 1, 10, 10), (-46, 178, 4, 9, 9),
          (-45, 184, 5, 7, 7), (-45, 187, 5, 3, 3)])

    # Each finger bends around the long edge. Rotate the section with the
    # knuckle, then taper the pad to a rounded end just outside the bezel.
    for y, r, end in ((117, 8, -5), (136, 9.5, 0), (157, 10, 1), (179, 9, -2)):
        rows = [(10, -10, -22, 0, 1.1), (29, -5, -20, 15, 1), (39, -2, -16, 36, 1),
                (44, 0, -10, 68, .98), (45, 2, end, 90, .94),
                (45, 3, end+4, 96, .74), (44, 3, end+7, 100, .47),
                (43, 3, end+8, 105, .22)]
        rings = []
        for x, dy, z, angle, scale in rows:
            a = math.radians(angle)
            rings.append([(x-math.sin(a)*u, y+dy+v, z+math.cos(a)*u)
                          for u, v in m.ngon(0, 0, r*scale, 10)])
        close_rings(rings, skin)
    return finish(t)


THINGS = {
    "gear_phone_upright_a": upright,
    "gear_phone_desk_a": desk,
    "gear_tablet_a": tablet,
    "gear_laptop_plain_a": laptop,
    "office_monitor_a": monitor,
    "gear_tv_flat_a": television,
    "street_screen_led_a": billboard,
    "party_screen_stage_a": stage,
    "shop_board_menu_a": menu,
    "gear_hand_phone_a": held,
}
