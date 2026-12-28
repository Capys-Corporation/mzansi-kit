"""Stationery and shopping, drawn in millimetres."""
import math

from kit import mesh as m
from things.sport import cells, loft, ribbon, sheet, soft


def _finish(t):
    # The margins are modelled into the page. Keep the print planes at their exact heights.
    return t.scale(.001)._stand()


def _print(t, faces, face, name="screen"):
    """Give just the outward quad to the printer. Its four edges still close the body."""
    faces.remove(face)
    t.add(faces)
    t.part(name, m.centroid(face.pts), [face])


def _page(t, x, z, w, h, base, rim, margin, curl=0, name="screen"):
    """A continuous sheet. Roll the free corner up in successively steeper bands."""
    a, b = w / 2, h / 2
    u, v = a - margin, b - margin
    xs, zs = [-a, -u, u, a], [-b, -v, v, b]
    if curl:
        xs[3:3] = [u + margin * i / 4 for i in (1, 2, 3)]
        zs[3:3] = [v + margin * i / 4 for i in (1, 2, 3)]

    def point(i, j, top):
        dx, dz = xs[i], zs[j]
        q = max(0, (dx + dz - a - b + 2 * margin) / (2 * margin))
        bend = curl * q ** 3 * .32
        level = rim + 1.5 * min(1, (a-abs(dx))/margin, (b-abs(dz))/margin)
        return (x + dx - bend, (level if top else base) + curl * q ** 2, z + dz - bend)

    rows = []
    for j in range(len(zs)):
        rows.append([point(i, j, True) for i in range(len(xs))] +
                    [point(i, j, False) for i in reversed(range(len(xs)))])
    faces = loft(rows, "white", edge=True)
    _print(t, faces, next(f for f in faces if set(f.pts) == {
        point(i, j, True) for i in (1, 2) for j in (1, 2)}), name)


def paper():
    t = m.Thing("office_paper_a")
    _page(t, 0, 0, 210, 297, 0, .48, 16, 14)
    return _finish(t)


def _pen():
    # A retractable ballpoint, nib towards the reader.
    body = m.lathe([(0, -72), (2.7, -72), (2.7, -66), (4.3, -66), (5, -63),
                    (5, 21), (5.3, 23), (5.3, 55), (4.3, 59), (1, 69), (.65, 71), (0, 71)],
                   12, "navy", axis="z", exact=True,
                   colours=["steel"] * 4 + ["navy", "steel", "teal", "navy", "steel", "charcoal", "charcoal"])
    return body + ribbon([(0, 4, -61), (0, 7, -59), (0, 8, -54), (0, 7, -21),
                          (0, 4, -18)], 3.6, 1.5, "galv", (1, 0, 0))


def clipboard():
    t = m.Thing("office_clipboard_a")
    t.add(m.box(-119, 119, 0, 5, -165, 165, "wood", 2))
    _page(t, 0, 6, 210, 297, 4.6, 8.6, 15, 7)
    # Steel spring clip with a hinge pin, a raised thumb plate and rubber feet.
    t.add(m.box(-50, 50, 4, 10, -159, -144, "charcoal", 2),
          m.tube((-48, 11, -148), (48, 11, -148), 4, "galv", 8),
          m.prism([(-28, -162), (28, -162), (34, -148), (31, -144), (-31, -144), (-34, -148)],
                  13, 17, "galv", axis="y", bevel=1))
    t.add(m.path_tube([(-42, 11, -149), (-45, 13, -136), (-40, 12, -131),
                       (40, 12, -131), (45, 13, -136), (42, 11, -149)], 2.3, "steel", 6))
    for s in (-1, 1):
        t.add(m.box(39*s-6, 39*s+6, 8, 15, -137, -128, "charcoal", 2))
    t.add(m.move(m.rotate(_pen(), "y", 7), 143, 5.3, 28))
    cord = [(48, 11, -149), (76, 7, -151), (112, 7, -155), (153, 2, -150),
            (172, 2, -127), (159, 2, -100), (139, 2, -93), (123, 2, -74), (134.3, 5.3, -40)]
    t.add(m.path_tube(soft(cord, 4), 1.25, "navy", 6))
    return _finish(t)


def envelope():
    t = m.Thing("office_envelope_a")
    # DL wallet with the gummed edge folded back and a trifold inside.
    t.add(m.box(-109, 109, 0, 110, -2, 0, "sand"))
    flap = m.prism([(-109, 0), (109, 0), (89, 54), (82, 58), (-82, 58), (-89, 54)],
                   -1.4, 0, "sand", paint_hi=dict(regions=[("mortar", [[
                       (-91, 30), (91, 30), (85, 43), (-85, 43)]])]))
    t.add(m.move(m.rotate(flap, "x", -28), 0, 109, 0))
    letter = m.strip([(45, 12.6), (90, 5), (110, 1), (133, -1), (145, 0)],
                     1.5, -104, 104, "white", lambda y, z, x: (x, y, z))
    t.add(m.rotate(letter, "z", 2, (0, 90, 0)))
    # Side folds meet under the broad lower flap.
    for s in (-1, 1):
        t.add(m.box(109*s-1, 109*s+1, 0, 110, -1, 12, "sand"),
              m.prism([(109.5*s, 2), (109.5*s, 110), (22*s, 49)], 11, 13, "sand", tone=-.15))
    t.add(m.prism([(-110, 0), (110, 0), (110, 5), (39, 67), (32, 70),
                   (-32, 70), (-39, 67), (-110, 5)], 12.4, 14, "sand"),
          m.box(-109, 109, 0, 2, -1, 13, "sand"))
    return _finish(t)


def parcel():
    t = m.Thing("shop_parcel_a")

    def packing(side, x, y, z):
        if side in ("top", "bottom", "left", "right"):
            if abs(z) < 1:
                return "wood_dark"
            if abs(z) < 24:
                return "bread"
        return "sand" if side in ("top", "bottom") else "wood"

    carton = cells([-160, 160], [0, 145], [-110, -24, -1, 1, 24, 110], packing)
    # Lighter end grain on the folded flaps.
    for f in carton:
        if f.sw == "wood" and abs(m.centroid(f.pts)[0]) > 150:
            f.tone = .13
    t.add(carton)
    label = m.box(-83, 83, 20, 125, 109, 115, "white")
    _print(t, label, label[5])
    return _finish(t)


def calendar():
    t = m.Thing("office_calendar_wall_a")
    t.add(m.box(-153, 153, 0, 431, -5, 0, "navy", 2))
    # Turned pages on the back, the next leaves just showing at the foot.
    t.add(m.box(-148, 148, 9, 422, -10.5, -4, "cream", .8),
          m.box(-149, 149, 6, 426, -.5, 4.5, "white", tone=-.19))
    page = m.box(-148, 148, 10, 427, 4, 6, "white")
    t.add(page)
    panel = m.box(-140, 140, 18, 408, 5, 7.5, "white")
    _print(t, panel, panel[5])
    for x in range(-132, 133, 24):
        if abs(x) < 35:
            continue
        for dx in (-2, 2):
            t.add(m.lathe([(10, -1), (12, -1), (12, 1), (10, 1)], 12, "charcoal",
                          (x+dx, 427, -1), axis="x", exact=True))
    t.add(m.path_tube([(-58, 426, 11), (-24, 426, 11), (-14, 441, 1), (-7, 448, 0),
                       (0, 450, 0), (7, 448, 0), (14, 441, 1), (24, 426, 11), (58, 426, 11)],
                      1.5, "steel", 6))
    return _finish(t)


def appointments():
    t = m.Thing("office_book_appointments_a")
    for s, name in [(-1, "screen"), (1, "screen_2")]:
        t.add(m.box(80*s-79, 80*s+79, 0, 4, -110, 110, "maroon", 1.8))
        # The paper block rises into a rounded shoulder at the gutter.
        profile = [(2, 4), (153, 3.6), (153, 14), (149, 16), (18, 16),
                   (14, 19), (9, 19.5), (5, 18), (2, 14)]
        block = m.prism([(s*x, y) for x, y in profile], -105, 105, "cream")
        for f in block:
            if abs(m.centroid(f.pts)[0]) > 151:
                f.tone = -.13
        t.add(block)
        panel = m.box(84*s-65, 84*s+65, 14, 17.5, -103, 103, "cream")
        _print(t, panel, panel[3], name)
    t.add(m.box(-5, 5, .4, 12, -109, 109, "maroon", 2))
    marker = ribbon([(0, 11, -101), (0, 16, -88), (1, 18, 60), (0, 17, 103),
                  (-4, 10, 114), (-12, 1, 129), (-19, .7, 149)], 7, 1.4, "red", (1, 0, 0), 3)
    for f in marker:
        f.pts = [(x, max(0, y), z) for x, y, z in f.pts]
    t.add(marker)
    t.add(m.move(m.rotate(_pen(), "y", -9), 183, 5.3, -5))
    return _finish(t)


def folder():
    t = m.Thing("office_folder_a")
    t.add(m.box(-119, 119, 0, 2, -159, 159, "ochre", .8))
    t.add(m.prism([(-113, .4), (-120, 1), (-123.5, 4), (-123.5, 11), (-120, 14),
                   (-114, 16), (-113, 13), (-118.5, 10), (-118.5, 4), (-113, 1.8)],
                  -159, 159, "ochre", axis="z"))
    # Leaves fan out from the crease. Each curls away at its fore edge.
    for i, (skew, lift) in enumerate([(-8, 3), (17, 11), (-13, 24), (12, 45), (4, 69)]):
        y = 5.8 + i*1.35
        line = [(-119, y), (-80, y+lift*.11), (-17, y+lift*.39),
                (48, y+lift*.78), (91, y+lift)]
        leaf = m.strip(soft(line, 3), 1.2, -148.5, 148.5, "white",
                       lambda x, h, z: (x, h, z + skew*(x+119)/210), tone=-.08*(i % 2))
        t.add(leaf)
    cover = m.prism([(-116, -159), (107, -159), (111, -155), (111, -127),
                     (126, -117), (126, -45), (111, -35), (111, 155), (107, 159),
                     (-116, 159)], 12, 14, "bread", axis="y", bevel=.6)
    t.add(m.rotate(cover, "z", 29, (-116, 13, 0)))
    return _finish(t)


def _bow(radius, length, sw, square):
    """An eye with a rounded or squared shoulder and an offset through hole."""
    rows = []
    for i in range(24):
        a = math.tau*i/24
        u, v = math.sin(a), math.cos(a)
        power = .48 if square else 1
        x = radius*math.copysign(abs(u)**power, u)
        z = 10 + length*(1 + math.copysign(abs(v)**power, v))
        ix, iz = 3.6*u, 16+3.6*v
        rows.append([(x, 0, z), (x, 2.4, z), (ix, 2.4, iz), (ix, 0, iz)])
    return loft(rows, sw, smooth=False, ring=True)


def keys():
    t = m.Thing("gear_keys_a")
    t.add(m.lathe([(14.4, 4.1), (14.7, 3.5), (16.5, 3.5), (16.9, 4.1),
                   (16.9, 5.2), (16.5, 5.6), (14.7, 5.6), (14.4, 5.2)], 36, "steel"))

    def thread(faces, angle):
        # Roll each eye through the split ring, with the blade dropping to the table.
        m.rotate(faces, "z", 23)
        m.rotate(faces, "x", 3.4, (0, 0, 16))
        bottom = min(y for f in faces for x, y, z in f.pts)
        t.add(m.rotate(m.move(faces, dy=-bottom), "y", angle))

    for i, (angle, sw, size) in enumerate([(-67, "galv", 10), (0, "bread", 11), (67, "steel", 9)]):
        key = _bow(8.7, size, sw, i == 1)
        if i == 2:
            key += m.tube((0, 1.8, 24), (0, 1.8, 76), 1.8, sw, 8)
            key += m.prism([(0, 63), (8, 63), (8, 67), (5, 67), (5, 70), (9, 70),
                            (9, 74), (0, 74)], .5, 3, sw, axis="y")
            key += m.tube((0, 1.8, 30), (0, 1.8, 33), 2.6, sw)
        else:
            end = 63 + i*9
            cuts = [2, 4, 1, 3, 2] if i else [1, 2, 4, 2, 3]
            outline = [(-5, 26), (-5, 34), (-3.6, 34), (-3.6, end-3), (-1, end), (2, end-2)]
            for j, depth in enumerate(cuts):
                outline.extend([(4, end-4-4*j), (depth-.6, end-6-4*j)])
            outline.extend([(4, 36), (6, 36), (6, 26)])
            key += m.prism(outline, .25, 2.15, sw, axis="y", bevel=.24)
            key += m.box(-3, -1.6, 1.8, 2.7, 32, end-5, sw, .25, tone=-.32)
        thread(key, angle)
    tag = _bow(10, 22, "teal", True)
    tag += m.box(-7.8, 7.8, 1.7, 3.8, 23, 48, "white", .7)
    thread(tag, 170)
    return _finish(t)


def _tote(t):
    # A soft gusset, pinched under the two handles, with a turned hem.
    rows = []
    for y, width, depth, sag in [(0, 118, 57, 0), (15, 131, 70, 0), (105, 141, 82, 0),
                                 (212, 137, 72, 4), (293, 133, 61, 13), (309, 134, 63, 15)]:
        row = []
        for i in range(24):
            a = i * math.tau/24
            u, v = math.sin(a), math.cos(a)
            x = width*math.copysign(abs(u)**.62, u)
            z = depth*math.copysign(abs(v)**.65, v) + sag*.43*math.sin(7*a)
            row.append((x, y-sag*math.cos(6*a), z))
        rows.append(row)
    inside = [[(x*.93, y, z*.84) for x, y, z in row] for row in rows[:0:-1]]
    bag = loft(rows+inside, "teal", lambda i, j: "tank_green" if 4 <= i <= 6 else "teal")
    for s in (-1, 1):
        path = [(-72, 282, 40*s), (-73, 340, 72*s), (-61, 408, 84*s),
                (-32, 448, 89*s), (8, 456, 90*s), (48, 431, 81*s),
                (68, 376, 70*s), (72, 282, 40*s)]
        bag += ribbon(path, 24, 4, "tank_green", [(1, 0, 0), (1, 0, 0), (1, -.4, 0),
                      (.6, -1, 0), (0, -1, 0), (-.8, -.6, 0), (-1, 0, 0), (-1, 0, 0)], 3)
    # Curled leaves with a central fold, growing from a bunch inside the bag.
    for i in range(8):
        a = i*2.4
        length = 155 + 19*(i % 4)
        grid = []
        for q, width in [(0, 6), (.43, 21), (.64, 39), (.83, 33), (1, 3)]:
            grid.append([(width*w, length*q - 42*q**4, 98*q*q + 14*abs(w)*q)
                         for w in (-1, 0, 1)])
        leaf = sheet(grid, 3, ("leaf_dark", "lime", "leaf")[i % 3])
        bag += m.move(m.rotate(leaf, "y", math.degrees(a)), -44, 215, 0)
    bag += m.tube((-44, 10, 0), (-44, 229, 0), 24, "leaf_dark")
    # A long scored loaf, the cuts follow the crust.
    rows = []
    for y, r in [(0, 26), (18, 38), (260, 42), (313, 42), (320, 39), (328, 42),
                 (357, 42), (364, 39), (372, 42), (401, 41), (408, 38), (416, 40),
                 (445, 37), (464, 29), (475, 15), (477, 5)]:
        rows.append([(r*u, y+(10*u if 300 < y < 430 else 0), r*v)
                     for u, v in m.ngon(0, 0, 1, 12)])
    bread = loft(rows, "bread", lambda i, j: "cream" if i in (4, 7, 10) and 0 < j < 5 else "bread")
    bag += m.move(m.rotate(bread, "z", -9), 8, 12, 0)
    t.add(m.move(bag, 166, 0, -63))


def bags():
    t = m.Thing("shop_bag_shopping_a")
    _tote(t)
    # Kraft carrier with inward pleats and twisted cord handles.
    rows = []
    for y, w, d, inset in [(0, 130, 65, 8), (64, 130, 65, 8), (330, 130, 65, 8),
                           (330, 127, 62, 8), (64, 127, 62, 8), (3, 127, 62, 8)]:
        rows.append([(x-126, y, z) for x, z in [(-w, d), (w, d), (w-inset, 0),
                                                (w, -d), (-w, -d), (-w+inset, 0)]])
    carrier = loft(rows, "sand", smooth=False)
    for f in carrier:
        if abs(m.centroid(f.pts)[2]) == 62:
            f.tone = -.3
    # The face is cut out of the front, so there is no parallel layer behind it.
    front = next(f for f in carrier if m.centroid(f.pts) == (-126, 197, 65))
    carrier.remove(front)
    t.add(carrier)
    for s in (-1, 1):
        line = [(-188, 303, 63*s), (-185, 364, 79*s), (-166, 399, 83*s),
                (-126, 413, 84*s), (-86, 399, 83*s), (-67, 364, 79*s), (-64, 303, 63*s)]
        t.add(m.path_tube(soft(line, 3), 4, "wood_dark", 4, up=(0, 0, 1)))
        for x in (-188, -64):
            t.add(m.tube((x, 304, 55*s), (x, 304, 73*s), 8, "wood", 5))
    panel = loft([[(*p, z) for p in m.rect(x0, y0, x1, y1)]
                  for x0, y0, x1, y1, z in [(-256, 64, 4, 330, 65), (-237, 76, -15, 277, 65),
                                           (-237, 76, -15, 277, 70)]], "sand", smooth=False)
    panel.pop(-2)  # open base replaces the missing front quad
    panel[-1].sw = "white"
    _print(t, panel, panel[-1])
    return _finish(t)


def exam():
    t = m.Thing("school_paper_exam_a")
    t.add(m.rotate(m.box(-105, 105, 0, .75, -148.5, 148.5, "white", tone=-.24),
                   "y", 5, (-94, 0, -138)))
    _page(t, 0, 0, 210, 297, .6, 1.3, 14, 10)
    t.add(m.path_tube([(-101, .4, -134), (-101, 3.9, -134), (-91, 3.9, -144),
                       (-91, .4, -144)], .7, "charcoal", 6, up=(1, 0, 1)))
    pencil = m.lathe([(0, -88), (3.6, -88), (3.6, -80), (4.1, -80), (4.1, -71),
                      (4, -71), (4, 68), (1, 84), (0, 89)], 6, "yellow", axis="z",
                     smooth=False, colours=["pink", "pink", "steel", "steel", "steel",
                                           "yellow", "sand", "charcoal"])
    t.add(m.move(m.rotate(pencil, "y", -8), 153, 4.1*math.sin(math.pi/3), 14))
    rubber = cells([-22, -13, 14, 22], [0, 11], [-10, 10],
                   lambda side, x, y, z: "blue" if -13 < x < 14 else "white")
    t.add(m.move(m.rotate(rubber, "y", 24), 150, 0, -111))
    return _finish(t)


THINGS = {
    "office_paper_a": paper,
    "office_clipboard_a": clipboard,
    "office_envelope_a": envelope,
    "shop_parcel_a": parcel,
    "office_calendar_wall_a": calendar,
    "office_book_appointments_a": appointments,
    "office_folder_a": folder,
    "gear_keys_a": keys,
    "shop_bag_shopping_a": bags,
    "school_paper_exam_a": exam,
}
