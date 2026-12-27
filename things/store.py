"""A corner cafe, a general dealer, a shop unit with a roller shutter, a sweets table, a car wash and petrol
pumps. Invented signs, plain packets, no brands."""
import math

from kit import mesh as m
from kit import shopletters
from things.common import corrugations, on_side, pot_plant, window
from things.container import _board
from things.home import back_door, bricks, downpipe, hang, sash, vent, waste
from things.stall import _fruit


def _put(faces, x, z, degrees):
    """Hang pieces made for a front wall (x along it, z = 0 the wall) on a wall that starts at x, z."""
    return m.move(m.rotate(faces, "y", degrees), x, 0.0, z)


def _block(plan, y0, y1, sw, paint, top_sw):
    """A closed building block on any footprint. plan runs so that the first wall is the front, left to right as
    you look at it; paint[i] = regions of wall i in its own (across, up)."""
    out, n = [], len(plan)
    for i, (a, b) in enumerate(zip(plan, plan[1:] + plan[:1])):
        w = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[0] - a[0]) / w, 0.0, (b[1] - a[1]) / w)
        out += m.painted_wall((a[0], y0, a[1]), u, (0, 1, 0), w, y1 - y0, sw, paint.get(i, ()))
    part = out[0].part
    out.append(m.Face([(x, y1, z) for x, z in plan], top_sw, 0.0, "main", False, part))
    out.append(m.Face([(x, y0, z) for x, z in plan[::-1]], sw, 0.0, "main", False, part))
    return out


def _ring(plan, out, deep, y0, y1, sw):
    """A closed kerb right round a footprint, mitred at the corners: a parapet or its coping. It stands `out` proud
    of the wall and is `deep` thick. One piece, so nothing overlaps at the corners."""
    flat = [(x, -z) for x, z in plan]
    outer = [(x, -z) for x, z in m._inset(flat, -out)]
    inner = [(x, -z) for x, z in m._inset(flat, deep - out)]
    part, faces, n = m.new_part(), [], len(plan)
    for i in range(n):
        j = (i + 1) % n
        (ax, az), (bx, bz), (cx, cz), (dx, dz) = outer[i], outer[j], inner[j], inner[i]
        for pts in (((ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)),
                    ((cx, y0, cz), (dx, y0, dz), (dx, y1, dz), (cx, y1, cz)),
                    ((ax, y1, az), (bx, y1, bz), (cx, y1, cz), (dx, y1, dz)),
                    ((bx, y0, bz), (ax, y0, az), (dx, y0, dz), (cx, y0, cz))):
            faces.append(m.Face(list(pts), sw, 0.0, "main", False, part))
    return m.outward(faces)


def _show_window(x0, y0, x1, y1, shelves, goods):
    """What is painted behind a shop window: a dark room, shelves and things on them. goods: rows of
    (colour, width, height), from the lowest shelf up."""
    out = [("interior", [m.rect(x0, y0, x1, y1)])]
    for y, row in zip(shelves, goods):
        x = x0 + 0.10
        for sw, w, h in row:
            if x + w > x1 - 0.06:
                break
            out.append((sw, [m.rect(x, y, x + w, y + h)]))
            x += w + 0.07
        out.append(("wood", [m.rect(x0 + 0.02, y - 0.05, x1 - 0.02, y)]))
    return out


def _awning(x0, x1, y, drop, reach, colours, n):
    """A striped canvas shade on a wall at z = 0, with a hanging edge."""
    out = []
    side = [(0.0, y), (0.0, y - 0.05), (reach - 0.03, y - drop - 0.05), (reach - 0.03, y - drop - 0.24),
            (reach, y - drop - 0.24), (reach, y - drop)]
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        out += m.prism(side, a, b, colours[i % 2], axis="x")
    return out


def _door(x0, x1, y0, y1, sw, frame="sign_white", glass=True):
    """A shop door on a wall at z = 0: frame, leaf, a pane and a handle."""
    out = m.box(x0 - 0.08, x0, y0, y1 + 0.08, -0.01, 0.09, frame) + m.box(x1, x1 + 0.08, y0, y1 + 0.08, -0.01, 0.09, frame)
    out += m.box(x0, x1, y1, y1 + 0.08, -0.01, 0.09, frame)
    pane = [("glass" if glass else sw, [m.rect(x0 + 0.13, y0 + 0.75, x1 - 0.13, y1 - 0.14)])]
    out += m.prism(m.rect(x0, y0, x1, y1), -0.01, 0.045, sw, axis="z", paint_hi=dict(regions=pane))
    out += m.box(x1 - 0.12, x1 - 0.06, y0 + 0.92, y0 + 1.16, 0.03, 0.085, "ochre")
    return out


# ---------------------------------------------------------------- the corner cafe
def cafe():
    """The old cafe on the corner: the door cut across the corner, striped shades, a raised front with the name."""
    t = m.Thing("shop_cafe_corner_a", smooth_angle=40, ao_reach=0.55, ao_strength=0.32)
    X, Z, C, H = 3.3, 2.7, 1.9, 3.60
    plan = [(-X, Z), (X - C, Z), (X, Z - C), (X, -Z), (-X, -Z)]
    w0, w1, w2 = 2 * X - C, C * math.sqrt(2), 2 * Z - C

    def dado(w):
        return [("maroon", [m.rect(0, 0, w, 0.62)]), ("sign_white", [m.rect(0, 0.62, w, 0.68)])]

    goods = [[("bread", 0.34, 0.20), ("bread", 0.34, 0.20), ("sign_red", 0.16, 0.26), ("yellow", 0.22, 0.24), ("bread", 0.34, 0.20)],
             [("pink", 0.17, 0.26), ("lime", 0.17, 0.26), ("orange", 0.17, 0.26), ("sky", 0.17, 0.26), ("yellow", 0.17, 0.26),
              ("red", 0.17, 0.26), ("pink", 0.17, 0.26)],
             [("teal", 0.24, 0.22), ("sign_white", 0.30, 0.18), ("orange", 0.24, 0.22), ("blue", 0.24, 0.24), ("yellow", 0.2, 0.2)]]
    front = dado(w0)
    for a, b in ((0.35, 2.20), (2.50, 4.35)):
        front += _show_window(a, 0.95, b, 2.35, (1.02, 1.47, 1.92), goods if a < 1 else goods[1:] + goods[:1])
    side = dado(w2) + _show_window(0.50, 0.95, 2.35, 2.35, (1.02, 1.47, 1.92), goods[2:] + goods[:2])
    corner = dado(w1)
    back = 2 * Z
    t.add(_block(plan, 0.0, H, "cream", {0: front, 1: corner, 2: side, 3: dado(2 * X), 4: dado(back)}, "concrete_dark"))

    for a, b in ((0.35, 2.20), (2.50, 4.35)):
        t.add(m.move(window(a, 0.95, b, 2.35, 0.0, frame="wood_dark", panes=3), -X, 0.0, Z))
    t.add(_put(window(0.50, 0.95, 2.35, 2.35, 0.0, frame="wood_dark", panes=3), X, Z - C, 90))

    # the door on the corner, two steps up, its own small shade
    t.add(_put(_door(w1 / 2 - 0.55, w1 / 2 + 0.55, 0.16, 2.28, "maroon"), X - C, Z, 45))
    for k, (reach, high) in enumerate(((0.62, 0.08), (0.32, 0.16))):
        t.add(_put(m.box(w1 / 2 - 0.95 + 0.2 * k, w1 / 2 + 0.95 - 0.2 * k, 0.0, high, -0.02 - 0.03 * k, reach, "concrete"), X - C, Z, 45))
    t.add(_put(_awning(0.18, w1 - 0.18, 2.86, 0.26, 0.72, ("sign_red", "sign_white"), 5), X - C, Z, 45))
    t.add(m.move(_awning(0.12, w0 - 0.22, 2.86, 0.32, 0.95, ("sign_red", "sign_white"), 11), -X, 0.0, Z))
    t.add(_put(_awning(0.24, 2.60, 2.86, 0.32, 0.95, ("sign_red", "sign_white"), 5), X, Z - C, 90))

    # the parapet with its white coping, raised over the front and over the door
    t.add(_ring(plan, 0.0, 0.20, H, H + 0.36, "cream"))
    t.add(_ring(plan, 0.06, 0.30, H + 0.36, H + 0.45, "sign_white"))
    # the name on a stepped board
    gable = [(0.75, H - 0.10), (w0 - 0.75, H - 0.10), (w0 - 0.75, H + 0.78), (w0 - 1.35, H + 0.78), (w0 - 1.35, H + 1.10),
             (1.35, H + 1.10), (1.35, H + 0.78), (0.75, H + 0.78)]
    inner = m._inset(gable, 0.07)
    name = [("sign_white", ring) for ring in shopletters.word("CAFE", w0 / 2, H + 0.40, 0.54, stroke=0.23)]
    name += [("yellow", [m.ngon(w0 / 2 + s * 1.42, H + 0.42, 0.10, 8, 22.5)]) for s in (-1, 1)]
    t.add(m.move(m.prism(gable, -0.05, 0.13, "sign_white", axis="z", paint_hi=dict(regions=[("maroon", [inner])] + name)),
                 -X, 0.0, Z))
    small = [("maroon", ring) for ring in shopletters.word("OPEN", w1 / 2, 3.24, 0.30, stroke=0.23)]
    t.add(_put(_board(w1 / 2 - 0.72, 3.02, w1 / 2 + 0.72, 3.46, -0.01, "sign_white", small, frame="maroon", deep=0.07),
               X - C, Z, 45))

    # outside: a newspaper rack without words, a crate of oranges and a plant
    t.add(m.box(-0.62, -0.16, 0.0, 0.62, Z + 0.10, Z + 0.42, "teal"))
    for y, sw in ((0.18, "sign_white"), (0.40, "sand")):
        t.add(m.box(-0.57, -0.21, y, y + 0.17, Z + 0.38, Z + 0.45, sw))
    t.add(pot_plant(X - C - 0.12, Z + 0.34, seed=8, pot="tile"))
    # the wall behind: a gated kitchen door, a barred store window and one of the wash room, pipes, the cold room's fan
    rain = m.box(-0.15, 0.15, H - 0.16, H + 0.10, -0.01, 0.20, "galv_dark") + downpipe(0.0, H - 0.14, 0.03, "galv")
    back = back_door(1.55, "teal", "tank_rib", gate="sign_white") + sash(-0.75, 1.55, 0.45, 2.25, bars=5) + sash(-1.95, 1.80, -1.45, 2.30, panes=1) + waste(-0.45, 0.80) + waste(-1.70, 0.50)
    back += vent(0.55, 2.75) + vent(2.60, 2.75) + m.box(2.45, 3.00, 1.62, 2.12, -0.01, 0.10, "galv") + m.prism(m.ngon(2.725, 1.87, 0.19, 10), 0.09, 0.125, "charcoal", axis="z")
    t.add(hang(back, "back", -Z), hang(m.copy(rain), "back", -Z, X - 0.28))
    # the side wall: two high barred windows, a rain pipe and a painted board of what is sold
    loaf = [(-0.72, 1.42), (-0.02, 1.42), (-0.02, 1.74), (-0.12, 1.90), (-0.28, 1.96), (-0.46, 1.96), (-0.62, 1.90), (-0.72, 1.74)]
    carton = [(0.22, 1.34), (0.60, 1.34), (0.60, 1.86), (0.41, 2.10), (0.22, 1.86)]
    sold = _board(-0.95, 1.12, 0.85, 2.30, -0.004, "teal", [("bread", [loaf]), ("sign_white", [carton]), ("sky", [m.rect(0.22, 1.46, 0.60, 1.64)])], frame="sign_white", deep=0.05)
    side = sash(-2.35, 1.75, -1.45, 2.35, bars=4) + m.move(sold, 0.05, 0, 0) + sash(1.35, 1.75, 2.25, 2.35, bars=4) + vent(-1.9, 2.8) + vent(1.8, 2.8)
    t.add(hang(side, "right", -X), hang(rain, "right", -X, -1.18))
    t.add(m.box(-1.7, -0.7, H - 0.002, H + 0.62, -1.9, -1.2, "galv", bevel=0.04))      # the cold room's machine
    return t.settle()


# ---------------------------------------------------------------- the general dealer
def _sack(x, z, sw, band, y=0.0, turn=0):
    """A sack of maize meal standing up: plain, with one painted band."""
    out = m.box(x - 0.20, x + 0.20, y, y + 0.58, z - 0.12, z + 0.12, sw, bevel=0.07)
    out += m.box(x - 0.13, x + 0.13, y + 0.20, y + 0.40, z + 0.10, z + 0.142, band)
    return m.rotate(out, "y", turn, about=(x, 0, z))


def dealer():
    """The store on the farm road: white walls, a red polished stoep as deep as a room, iron roof."""
    t = m.Thing("shop_dealer_general_a", smooth_angle=40, ao_reach=0.6, ao_strength=0.34)
    X, Z0, Z1, S, F, H = 4.0, -3.4, 1.15, 3.35, 0.36, 3.05       # S: the edge of the stoep, F: its floor
    w = 2 * X
    dado = [("teal", [m.rect(0, 0, w, 1.02)])]
    front = list(dado)
    front += _show_window(0.75, 1.30, 2.45, 2.40, (1.36, 1.86), [
        [("blue", 0.2, 0.3), ("red", 0.2, 0.3), ("yellow", 0.26, 0.22), ("sign_white", 0.3, 0.26), ("orange", 0.2, 0.3)],
        [("sign_white", 0.24, 0.28), ("lime", 0.2, 0.3), ("pink", 0.2, 0.3), ("sky", 0.3, 0.22), ("red", 0.2, 0.3)]])
    front += _show_window(5.55, 1.30, 7.25, 2.40, (1.36, 1.86), [
        [("sand", 0.36, 0.30), ("sand", 0.36, 0.30), ("galv", 0.26, 0.24), ("blue", 0.3, 0.3)],
        [("red", 0.2, 0.3), ("yellow", 0.2, 0.3), ("red", 0.2, 0.3), ("yellow", 0.2, 0.3), ("teal", 0.24, 0.24)]])
    front += [("interior", [m.rect(3.25, F, 4.75, 2.50)])]                       # both halves of the door stand open
    d = Z1 - Z0
    t.add(m.walls(-X, X, 0.0, H, Z0, Z1, "sign_white", levels=(2.2,),
                  paint={"front": (front, ()), "back": (dado, ()), "left": ([("teal", [m.rect(0, 0, d, 1.02)])], ()),
                         "right": ([("teal", [m.rect(0, 0, d, 1.02)])], ())}))
    for a, b in ((-X + 0.75, -X + 2.45), (-X + 5.55, -X + 7.25)):
        t.add(window(a, 1.30, b, 2.40, Z1, frame="teal", panes=1, bars=5))
    for side, x in (("left", X), ("right", -X)):
        pane = m.box(-0.5, 0.5, 1.35, 2.25, 0.004, 0.012, "interior") + window(-0.5, 1.35, 0.5, 2.25, 0.0, frame="teal", bars=3)
        t.add(on_side(pane, side, x, -1.2))

    # the door: frame, two leaves folded back against the wall, a counter seen inside
    for x0, x1, y0, y1 in ((-0.85, -0.75, F, 2.60), (0.75, 0.85, F, 2.60), (-0.75, 0.75, 2.50, 2.60)):
        t.add(m.box(x0, x1, y0, y1, Z1 - 0.01, Z1 + 0.11, "wood_dark"))
    for s in (-1, 1):
        leaf = m.box(0.87, 1.50, F + 0.02, 2.46, Z1 + 0.02, Z1 + 0.075, "teal")
        leaf += m.box(0.97, 1.40, F + 0.95, 2.32, Z1 + 0.05, Z1 + 0.10, "sign_white")
        t.add(m.mirror_x(leaf) if s < 0 else leaf)
    t.add(m.box(-0.75, 0.75, F, 1.28, Z1 - 0.005, Z1 + 0.025, "wood"))
    for x, sw in ((-0.55, "yellow"), (-0.33, "pink"), (0.42, "sky")):
        t.add(m.box(x, x + 0.16, 1.28, 1.54, Z1 - 0.005, Z1 + 0.025, sw))

    # the red stoep and its steps
    t.add(m.box(-X - 0.10, X + 0.10, 0.0, F, Z1 - 0.02, S, "maroon", bevel=0.03))
    for k in range(2):
        t.add(m.box(-1.0 - 0.05 * k, 1.0 + 0.05 * k, 0.0, F - 0.12 * (k + 1), S - 0.05 + 0.02 * k, S + 0.30 * (k + 1), "concrete", bevel=0.015))
    posts = (-X + 0.12, -2.0, 2.0, X - 0.12)
    for x in posts:
        t.add(m.box(x - 0.13, x + 0.13, F - 0.01, F + 0.42, S - 0.34, S - 0.08, "sign_white", bevel=0.015))
        t.add(m.tube((x, F + 0.40, S - 0.21), (x, 2.66, S - 0.21), 0.062, "teal", segments=6))
    t.add(m.box(-X - 0.10, X + 0.10, 2.62, 2.76, S - 0.27, S - 0.15, "teal"))
    # a low rail between the outer posts
    for a, b in ((posts[0], posts[1]), (posts[2], posts[3])):
        t.add(m.box(a + 0.12, b - 0.12, F + 0.80, F + 0.88, S - 0.25, S - 0.17, "sign_white"))
        for k in range(4):
            x = a + (b - a) * (k + 1) / 5
            t.add(m.bar((x, F, S - 0.21), (x, F + 0.80, S - 0.21), 0.022, "sign_white"))

    # iron roof: two slopes over the store, a flatter one over the stoep, white boards on the gables
    ridge_z, ridge_y, eave = (Z0 + Z1) / 2, 4.32, 0.30
    for z_end, name in ((Z1, 1), (Z0, -1)):
        run = abs(z_end - ridge_z) + eave

        def slope(s, h, k, sign=name, run=run):
            return (s, ridge_y - k * run * 0.50 + h, ridge_z + sign * k * run)

        t.add(m.strip(corrugations(-X - 0.30, X + 0.30, 0.80, 0.055), 0.018, 0.0, 1.0, "galv", slope))
    t.add(m.prism([(Z0, H), (Z1, H), (Z1, H + 0.125), (ridge_z, ridge_y - 0.007), (Z0, H + 0.125)], -X, X, "sign_white", axis="x"))
    t.add(m.box(-X - 0.32, X + 0.32, ridge_y + 0.015, ridge_y + 0.10, ridge_z - 0.10, ridge_z + 0.10, "galv_dark"))

    def porch(s, h, k):
        z = Z1 - 0.02 + k * (S + 0.22 - Z1)
        return (s, 3.02 - 0.115 * (z - Z1) + h, z)

    t.add(m.strip(corrugations(-X - 0.30, X + 0.30, 0.80, 0.050), 0.018, 0.0, 1.0, "galv", porch))

    # the name, in letters as high as the board allows, standing on the porch roof
    name = [("maroon", r) for r in shopletters.word("GENERAL DEALER", 0.0, 3.33, 0.42, stroke=0.23, gap=0.13)]
    t.add(_board(-2.62, 3.02, 2.62, 3.64, S - 0.30, "sign_white", name, frame="maroon", deep=0.07))
    for x in (-2.2, -0.75, 0.75, 2.2):                    # four feet on the sheet, two stays to a plate behind
        t.add(m.box(x - 0.035, x + 0.035, 2.80, 3.60, S - 0.36, S - 0.295, "wood_dark"))
        if abs(x) > 2:
            t.add(m.bar((x, 3.46, S - 0.33), (x, 2.93, S - 1.10), 0.028, "wood_dark"), m.box(x - 0.08, x + 0.08, 2.885, 2.965, S - 1.18, S - 1.02, "wood_dark"))

    # behind: the store room's gated door and barred window, a small high one, the gutter and the rain water tank
    t.add(m.box(-X - 0.28, X + 0.28, 2.985, 3.075, Z0 - 0.39, Z0 - 0.27, "galv_dark"))
    back = back_door(-0.95, "teal", "tank_rib", w=0.92, h=2.1, step=0.16, gate="charcoal") + sash(0.55, 1.35, 1.75, 2.25, frame="teal", bars=5, up=2) + sash(-2.75, 1.70, -2.15, 2.25, panes=1, frame="teal") + waste(-2.45, 0.72) + vent(0.0, 2.72) + vent(-2.45, 2.72)
    back += m.box(2.54, 3.62, 0.0, 0.30, 0.02, 1.02, "concrete")
    shape = [(0.0, 0.0), (0.46, 0.0), (0.47, 0.04), (0.47, 0.42), (0.495, 0.47), (0.47, 0.52), (0.47, 0.98), (0.495, 1.03), (0.47, 1.08), (0.47, 1.36), (0.38, 1.48), (0.17, 1.57), (0.17, 1.63), (0.0, 1.64)]
    back += m.lathe(shape, 14, "tank_green", at=(3.08, 0.295, 0.52), exact=True, colours=["tank_rib" if i in (3, 4, 6, 7, 11, 12) else "tank_green" for i in range(14)])
    back += m.tube((2.72, 0.42, 0.72), (2.56, 0.42, 0.81), 0.030, "ochre", segments=6) + m.path_tube([(3.08, 3.00, 0.33), (3.08, 2.30, 0.33), (3.08, 2.12, 0.45), (3.08, 1.90, 0.45)], 0.05, "galv", sides=4, smooth=False, up=(1, 0, 0))
    t.add(hang(back, "back", Z0))

    # on the stoep: a bench, meal sacks, a tin bath and a broom
    t.add(m.box(-3.45, -1.75, F + 0.42, F + 0.48, Z1 + 0.30, Z1 + 0.68, "wood"))
    t.add(m.box(-3.45, -1.75, F + 0.62, F + 0.86, Z1 + 0.22, Z1 + 0.27, "wood"))
    for x in (-3.35, -1.95):
        t.add(m.box(x, x + 0.08, F, F + 0.84, Z1 + 0.265, Z1 + 0.62, "wood_dark"))
    for x, z, sw, turn in ((2.15, 0.42, "sign_red", 6), (2.62, 0.40, "blue", -5), (3.08, 0.44, "sign_red", 8)):
        t.add(_sack(x, Z1 + z, "sand", sw, y=F, turn=turn))
    t.add(m.lathe([(0.0, 0.0), (0.24, 0.0), (0.33, 0.26), (0.29, 0.26), (0.21, 0.05), (0.0, 0.05)], 9, "galv", at=(1.35, F, Z1 + 1.55)))
    t.add(m.tube((1.62, F + 0.22, Z1 + 0.32), (1.70, F + 1.35, Z1 + 0.14), 0.018, "wood", segments=4))
    t.add(m.prism([(1.50, F), (1.75, F), (1.67, F + 0.26), (1.59, F + 0.26)], Z1 + 0.28, Z1 + 0.35, "ochre", axis="z"))
    return t.settle()


# ---------------------------------------------------------------- one unit of a row of shops
def shop_unit():
    """One shop out of a row: half the front behind a roller shutter that is not yet all the way up. A tailor."""
    t = m.Thing("shop_unit_shutter_a", smooth_angle=35, ao_reach=0.55, ao_strength=0.32)
    X, Z0, Z1, H = 2.5, -3.6, 1.9, 4.45
    wx0, wx1, wy0, wy1 = -2.05, 0.55, 0.45, 2.65           # the window; the shutter hides the top of it
    dx0, dx1 = 0.95, 2.05
    a = lambda x: x + X
    front = [("teal", [m.rect(0.0, 3.16, 2 * X, 4.33)]), ("interior", [m.rect(a(wx0), wy0, a(wx1), wy1)])]
    # in the window: a dress on a stand, rolls of cloth
    dress = [(-1.72, 0.95), (-1.18, 0.95), (-1.33, 1.42), (-1.27, 1.78), (-1.40, 1.78), (-1.45, 1.70), (-1.50, 1.78),
             (-1.63, 1.78), (-1.57, 1.42)]
    front += [("wood_dark", [m.rect(a(-1.47), 0.50, a(-1.43), 0.96)]), ("wood_dark", [m.rect(a(-1.62), 0.47, a(-1.28), 0.53)]),
              ("orange", [[(a(x), y) for x, y in dress]]), ("yellow", [m.rect(a(-1.56), 1.40, a(-1.34), 1.46)])]
    for i, sw in enumerate(("pink", "sky", "yellow", "jac", "lime")):
        front.append((sw, [m.rect(a(-0.75 + i * 0.23), 0.55, a(-0.60 + i * 0.23), 1.32 + 0.10 * (i % 2))]))
    # the sides stay flat so that the units stand in a row: a painted band, and the name again for who comes from the side
    deep = Z1 - Z0
    band = lambda w: [("blue", [m.rect(0, 0, w, 0.95)]), ("orange", [m.rect(0, 0.95, w, 1.03)])]
    side = band(deep) + [("blue", [m.rect(0.75, 2.05, deep - 0.75, 3.35)])] + [("sign_white", r) for r in shopletters.word("TAILOR", deep / 2, 2.70, 0.68, stroke=0.23, gap=0.15)]
    t.add(m.walls(-X, X, 0.0, H, Z0, Z1, "sign_white", paint={"front": (front, ()), "back": (band(2 * X), ()), "left": (side, ()), "right": (side, ())}, top_sw="concrete_dark"))
    # behind: a gated door, two high barred windows, the rain pipe from the roof, a waste pipe and the meter box
    back = back_door(0.95, "blue", "navy", gate="sign_white") + sash(-1.35, 1.75, -0.05, 2.35, panes=3, bars=6) + sash(-2.10, 1.85, -1.68, 2.30, panes=1) + waste(-1.88, 0.55)
    back += m.box(1.98, 2.28, H - 0.30, H - 0.02, -0.01, 0.20, "galv_dark") + downpipe(2.13, H - 0.27, 0.03, "galv") + vent(-0.7, 3.2) + vent(0.95, 3.2) + m.box(-0.34, -0.04, 1.12, 1.48, -0.01, 0.09, "galv")
    t.add(hang(back, "back", Z0))

    # piers between the shops, the plinth, the window and the door
    for x0, x1 in ((-X, -X + 0.24), (X - 0.24, X)):
        t.add(m.prism(m.rect(x0, 0.0, x1, 3.0), Z1, Z1 + 0.22, "brick", axis="z", paint_hi=dict(regions=bricks(x0 - 0.01, x1 + 0.01, 0.0, 3.0, lay=0.12, course=0.10, share=0.13))))
    t.add(m.prism(m.rect(-X + 0.24, 0.0, 0.74, 0.30), Z1 - 0.01, Z1 + 0.13, "brick", axis="z", paint_hi=dict(regions=bricks(-X + 0.24, 0.74, 0.0, 0.30, lay=0.24, course=0.10, share=0.25))))
    t.add(m.frame(wx0, wx1, wy0, wy1, Z1 - 0.01, Z1 + 0.08, 0.07, "galv"))
    t.add(m.box(wx0 + 0.03, wx1 - 0.03, wy0, 2.08, Z1 + 0.03, Z1 + 0.045, "glass", mat="glass"))
    t.add(m.bar(((wx0 + wx1) / 2, wy0, Z1 + 0.055), ((wx0 + wx1) / 2, wy1, Z1 + 0.055), 0.030, "galv"))
    t.add(m.move(_door(dx0, dx1, 0.10, 2.20, "blue"), 0, 0, Z1))
    t.add(m.box(dx0 - 0.15, dx1 + 0.15, 0.0, 0.10, Z1 - 0.01, Z1 + 0.40, "concrete"))
    over = m.box(dx0 - 0.03, dx1 + 0.03, 2.36, 2.64, Z1 - 0.01, Z1 + 0.05, "glass")
    t.add(over)

    # the roller shutter: box, guides, slats
    z0 = Z1 + 0.10
    t.add(m.box(wx0 - 0.14, wx1 + 0.14, 2.64, 2.98, Z1 - 0.01, Z1 + 0.36, "galv", bevel=0.05))
    for x in (wx0 - 0.10, wx1 - 0.02):
        t.add(m.box(x, x + 0.12, 0.30, 2.66, Z1 + 0.03, z0 + 0.11, "galv_dark"))
    for k in range(7):
        y = 1.93 + 0.11 * k
        slat = [(z0 - 0.02, y), (z0, y), (z0 + 0.055, y + 0.035), (z0 + 0.055, y + 0.075), (z0, y + 0.11), (z0 - 0.02, y + 0.11)]
        t.add(m.prism(slat, wx0, wx1, "galv", axis="x", tone=0.04))
    t.add(m.box(wx0, wx1, 1.86, 1.94, z0 - 0.045, z0 + 0.085, "charcoal"))

    # the long canopy over the pavement, on two posts
    t.add(m.box(-X, X, 3.00, 3.16, Z1, Z1 + 1.65, "concrete"))
    t.add(m.box(-X, X, 2.96, 3.20, Z1 + 1.65, Z1 + 1.70, "blue"))
    for x in (-X + 0.12, X - 0.12):
        t.add(m.tube((x, 0.10, Z1 + 1.45), (x, 3.0, Z1 + 1.45), 0.065, "blue", segments=8))
    t.add(m.box(-X, X, 0.0, 0.10, Z1 + 0.40, Z1 + 1.70, "concrete", tone=-0.04))
    for x0, x1, a0, a1 in ((-X + 0.24, dx0 - 0.15, 0.13, 0.22), (-X, dx0 - 0.15, 0.22, 0.40), (dx1 + 0.15, X, 0.22, 0.40)):
        t.add(m.box(x0, x1, 0.0, 0.10, Z1 + a0, Z1 + a1, "concrete", tone=-0.04))
    # coping, sign and the aircon box
    t.add(m.box(-X, X, H, H + 0.12, Z1 - 0.22, Z1 + 0.08, "blue"))
    t.add(m.box(-X, X, H, H + 0.12, Z0, Z0 + 0.22, "blue"))
    for x0, x1 in ((-X, -X + 0.12), (X - 0.12, X)):
        t.add(m.box(x0, x1, H, H + 0.12, Z0 + 0.22, Z1 - 0.22, "blue"))
    name = [("sign_white", r) for r in shopletters.word("TAILOR", 0.38, 3.74, 0.52, stroke=0.23, gap=0.15)]
    reel = [("sign_white", [m.rect(-1.94, 3.46, -1.42, 3.55)]), ("sign_white", [m.rect(-1.94, 3.93, -1.42, 4.02)]),
            ("orange", [m.rect(-1.86, 3.57, -1.50, 3.91)])]
    t.add(_board(-2.15, 3.36, 2.15, 4.12, Z1 - 0.01, "blue", name + reel, frame="sign_white", deep=0.09))
    t.add(m.box(1.0, 1.8, H - 0.002, H + 0.48, -1.4, -0.6, "galv", bevel=0.04))
    # on the pavement: a cane basket of offcuts by the door
    t.add(m.lathe([(0.0, 0.10), (0.15, 0.10), (0.20, 0.45), (0.0, 0.40)], 8, "sand", at=(0.56, 0.0, Z1 + 0.62), smooth=False))
    for x, z, sw in ((0.50, 0.58, "pink"), (0.62, 0.64, "teal")):
        t.add(m.tube((x, 0.38, Z1 + z), (x + 0.05, 0.62, Z1 + z + 0.03), 0.045, sw, segments=6, smooth=False))
    return t.settle()


# ---------------------------------------------------------------- sweets and loose things
def sweets_table():
    """A folding table at the school gate: jars, packets on a string, single things in a tray, a crate to sit on."""
    t = m.Thing("shop_table_sweets_a", smooth_angle=45, ao_reach=0.3, ao_strength=0.30)
    top = 0.72
    t.add(m.box(-0.70, 0.70, top - 0.04, top, -0.30, 0.30, "wood"))
    for x in (-0.60, 0.56):
        for a, s in ((x, -1), (x + 0.032, 1)):
            leg = m.tube((a, 0.0, 0.26 * s), (a, top - 0.03, -0.24 * s), 0.017, "charcoal", segments=4, phase=45)
            t.add(m.move(leg, 0, -min(p[1] for f in leg for p in f.pts), 0))
    # an oilcloth with big dots, hanging down in front
    dots = [("sign_white", [m.ngon(-0.55 + 0.22 * i, top - (0.13 if i % 2 else 0.24), 0.045, 6)]) for i in range(6)]
    t.add(m.prism(m.rect(-0.73, top - 0.34, 0.73, top + 0.022), 0.30, 0.325, "teal", axis="z", paint_hi=dict(regions=dots)))
    t.add(m.box(-0.73, 0.73, top, top + 0.022, -0.31, 0.30, "teal"))
    y = top + 0.022
    # jars: sweets inside, a bright lid
    for i, (x, sw) in enumerate(((-0.58, "red"), (-0.38, "yellow"), (-0.18, "lime"))):
        t.add(m.tube((x, y, -0.14), (x, y + 0.20, -0.14), 0.080, sw, segments=8, smooth=False))
        t.add(m.tube((x, y + 0.20, -0.14), (x, y + 0.245, -0.14), 0.060, "sign_white" if i % 2 else "blue", segments=8, smooth=False))
    # a tray of loose things in rows
    t.add(m.box(-0.66, -0.02, y - 0.001, y + 0.035, 0.03, 0.25, "wood_dark"))
    for i in range(6):
        for k in range(2):
            sw = ("pink", "yellow", "sky", "orange", "lime", "red")[(i + 3 * k) % 6]
            t.add(m.box(-0.63 + 0.10 * i, -0.56 + 0.10 * i, y + 0.03, y + 0.075, 0.055 + 0.095 * k, 0.12 + 0.095 * k, sw))
    # naartjies, which every such table has
    for i, (x, z) in enumerate(((0.14, 0.04), (0.26, 0.05), (0.20, 0.15), (0.20, 0.08))):
        r = 0.062
        t.add(_fruit(x, y - 0.003 + r + (0.085 if i == 3 else 0.0), z, r, "orange", 0.94))
    # packets pegged to a line between two canes
    for x in (-0.66, 0.66):
        t.add(m.tube((x, y, -0.26), (x, 1.17, -0.26), 0.014, "wood", segments=4))
    t.add(m.bar((-0.66, 1.125, -0.26), (0.66, 1.125, -0.26), 0.008, "charcoal"))
    for i in range(6):
        x = -0.54 + 0.216 * i
        sw = ("yellow", "sign_red", "blue", "orange", "tank_rib", "sign_red")[i]
        band = [("sign_white", [m.ngon(x, 1.035, 0.036, 6, 30)])]
        t.add(m.prism([(x - 0.07, 0.94), (x + 0.07, 0.94), (x + 0.078, 0.955), (x + 0.066, 1.035), (x + 0.078, 1.115), (x + 0.07, 1.13),
                       (x - 0.07, 1.13), (x - 0.078, 1.115), (x - 0.066, 1.035), (x - 0.078, 0.955)], -0.275, -0.235, sw, axis="z",
                      paint_hi=dict(regions=band)))
    # the money tin (closed) and an upturned crate for a seat
    t.add(m.box(0.44, 0.62, y - 0.001, y + 0.11, -0.10, 0.03, "charcoal"))
    for y0, y1 in ((0.0, 0.07), (0.13, 0.20), (0.26, 0.33)):
        t.add(m.box(0.10, 0.50, y0, y1, -0.78, -0.42, "red"))
    t.add(m.box(0.125, 0.475, 0.02, 0.31, -0.755, -0.445, "red", tone=-0.22))
    # a cooler box beside the table
    t.add(m.box(0.80, 1.10, 0.0, 0.30, -0.20, 0.22, "blue", bevel=0.025))
    t.add(m.box(0.785, 1.115, 0.297, 0.37, -0.215, 0.235, "sign_white", bevel=0.02))
    return t.settle()


# ---------------------------------------------------------------- the car wash under a gazebo
def car_wash():
    """A pop-up gazebo, a drum of water, buckets, a hose and a board on the pavement."""
    t = m.Thing("shop_carwash_gazebo_a", smooth_angle=45, ao_reach=0.45, ao_strength=0.30)
    R, eave, top = 1.5, 2.12, 2.86
    for x in (-R + 0.06, R - 0.06):
        for z in (-R + 0.06, R - 0.06):
            t.add(m.box(x - 0.028, x + 0.028, 0.0, eave + 0.02, z - 0.028, z + 0.028, "sign_white"))
            t.add(m.box(x - 0.09, x + 0.09, 0.0, 0.045, z - 0.09, z + 0.09, "charcoal"))
    # the canvas: four slopes in two colours over a hanging edge all round
    part, faces = m.new_part(), []
    apex, low = (0.0, top, 0.0), (0.0, top - 0.05, 0.0)
    ring = [(-R, R), (0.0, R), (R, R), (R, 0.0), (R, -R), (0.0, -R), (-R, -R), (-R, 0.0)]
    inner = [(x * 0.98, z * 0.98) for x, z in ring]
    for i in range(8):
        j, sw = (i + 1) % 8, ("blue", "sign_white")[i % 2]
        a, b, c, d = ring[i], ring[j], inner[i], inner[j]
        A, B = (a[0], eave, a[1]), (b[0], eave, b[1])
        Al, Bl = (a[0], eave - 0.24, a[1]), (b[0], eave - 0.24, b[1])
        Cl, Dl = (c[0], eave - 0.24, c[1]), (d[0], eave - 0.24, d[1])
        C, D = (c[0], eave - 0.02, c[1]), (d[0], eave - 0.02, d[1])
        for pts in ([apex, A, B], [A, Al, Bl, B], [Al, Cl, Dl, Bl], [Cl, C, D, Dl], [C, low, D]):
            faces.append(m.Face(pts, sw, 0.0, "main", False, part))
    t.add(m.outward(faces))
    t.add(m.tube((0, top - 0.05, 0), (0, top + 0.04, 0), 0.05, "charcoal", segments=6, smooth=False))

    # the drum of water on blocks, with a tap; the hose lies in rings and runs to a gun
    for x in (-1.12, -0.78):
        t.add(m.box(x - 0.11, x + 0.11, 0.0, 0.20, -1.16, -0.72, "concrete"))
    drum = [(0.0, 0.0), (0.28, 0.0), (0.285, 0.28), (0.305, 0.30), (0.285, 0.32), (0.285, 0.57), (0.305, 0.59), (0.285, 0.61), (0.28, 0.88), (0.0, 0.88)]
    t.add(m.lathe(drum, 12, "blue", at=(-0.95, 0.20, -0.94)))
    t.add(m.tube((-0.95, 0.32, -0.68), (-0.95, 0.32, -0.55), 0.025, "ochre", segments=5))
    for r, y in ((0.27, 0.026), (0.255, 0.070)):
        loop = [(-0.62 + r * math.cos(math.tau * i / 10), y, -0.28 + r * math.sin(math.tau * i / 10)) for i in range(11)]
        t.add(m.path_tube(loop, 0.026, "tank_rib", sides=4))
    t.add(m.path_tube([(-0.36, 0.05, -0.28), (-0.10, 0.03, 0.05), (0.25, 0.03, 0.10), (0.42, 0.03, 0.32)], 0.022, "tank_rib", sides=4))
    t.add(m.tube((0.40, 0.035, 0.30), (0.56, 0.06, 0.50), 0.034, "yellow", segments=5, smooth=False))

    # buckets with suds, a sponge, a stool with cloths, a line of chamois cloths
    for x, z, sw in ((0.10, -0.55, "red"), (0.62, -0.30, "yellow"), (-0.18, 0.62, "sky")):
        t.add(m.lathe([(0.0, 0.0), (0.12, 0.0), (0.165, 0.30), (0.145, 0.30), (0.135, 0.25), (0.0, 0.25)], 9, sw, at=(x, 0, z)))
        t.add(m.blob((x, 0.29, z), (0.125, 0.065, 0.125), "sign_white", subdiv=1, jitter=0.18, seed=int(x * 50) + 9))
    t.add(m.box(0.30, 0.47, 0.0, 0.09, -0.62, -0.50, "yellow", bevel=0.02))
    t.add(m.box(0.92, 1.28, 0.40, 0.45, -1.15, -0.79, "wood"))
    for x in (0.95, 1.20):
        for z in (-1.12, -0.87):
            t.add(m.box(x, x + 0.05, 0.0, 0.40, z, z + 0.05, "wood_dark"))
    for k, sw in enumerate(("sky", "orange", "sign_white")):
        t.add(m.box(0.97, 1.23, 0.45 + 0.045 * k, 0.495 + 0.045 * k, -1.10, -0.84, sw))
    t.add(m.bar((-1.42, 1.62, -1.42), (1.42, 1.62, -1.42), 0.010, "charcoal"))
    for x, sw in ((-0.95, "yellow"), (-0.42, "orange"), (0.10, "sky"), (0.66, "yellow")):
        t.add(m.prism([(x - 0.19, 1.16), (x + 0.02, 1.10), (x + 0.19, 1.17), (x + 0.18, 1.655), (x - 0.18, 1.655)], -1.452, -1.388, sw, axis="z"))

    # the board on the pavement: a car, drops and the words
    face = [("sign_red", r) for r in shopletters.word("CAR", 0.0, 0.86, 0.20, stroke=0.24)]
    face += [("sign_red", r) for r in shopletters.word("WASH", 0.0, 0.60, 0.19, stroke=0.24, gap=0.12, squeeze=0.88)]
    car = [(-0.24, 0.24), (0.24, 0.24), (0.24, 0.34), (0.13, 0.355), (0.06, 0.45), (-0.11, 0.45), (-0.17, 0.35), (-0.24, 0.33)]
    face += [("blue", [car]), ("black", [m.ngon(-0.13, 0.235, 0.05, 8)]), ("black", [m.ngon(0.13, 0.235, 0.05, 8)])]
    board = m.prism(m.rect(-0.36, 0.08, 0.36, 1.04), 0.0, 0.04, "sign_red", axis="z",
                    paint_hi=dict(regions=[("sign_white", [m.rect(-0.33, 0.11, 0.33, 1.01)])] + face))
    board += m.box(-0.36, -0.30, 0.0, 0.09, 0.0, 0.04, "sign_red") + m.box(0.30, 0.36, 0.0, 0.09, 0.0, 0.04, "sign_red")
    m.rotate(board, "x", -12, about=(0, 1.04, 0))
    prop = m.prism(m.rect(-0.33, 0.0, 0.33, 1.0), -0.05, -0.015, "wood", axis="z")
    m.rotate(prop, "x", 12, about=(0, 1.0, -0.03))
    for half in (board, prop):                       # both feet stand on the pavement
        m.move(half, 0, -min(p[1] for f in half for p in f.pts), 0)
    t.add(m.move(m.rotate(board + prop, "y", 10), 0.52, 0.0, 1.72))
    return t.settle()


# ---------------------------------------------------------------- petrol pumps
def _pump(sw):
    """One pump, the same on both sides, standing on y = 0 with its middle at the origin."""
    out = m.box(-0.38, 0.38, 0.0, 1.02, -0.24, 0.24, "sign_white", bevel=0.03)
    out += m.box(-0.38, 0.38, 1.02, 1.92, -0.20, 0.20, sw, bevel=0.03)
    for s in (1, -1):
        face = [("lime", [m.rect(-0.20, 1.55, 0.20, 1.70)]), ("lime", [m.rect(-0.20, 1.35, 0.20, 1.50)])]
        face += [("charcoal", [m.rect(-0.15 + 0.10 * i, y, -0.11 + 0.10 * i, y + 0.10)]) for y in (1.375, 1.575) for i in range(4)]
        panel = m.prism(m.rect(-0.27, 1.12, 0.27, 1.78), 0.19, 0.235, "black", axis="z", paint_hi=dict(regions=face))
        # the nozzles hang at the two ends, each with its loop of hose
        out += panel if s > 0 else m.rotate(panel, "y", 180)
    for s, grip in ((1, "tank_rib"), (-1, "charcoal")):
        end = m.box(0.37, 0.46, 0.86, 1.22, -0.09, 0.09, "charcoal")
        end += m.box(0.43, 0.54, 0.92, 1.16, -0.06, 0.06, grip)
        end += m.path_tube([(0.40, 1.74, 0.0), (0.56, 1.70, 0.02), (0.645, 1.10, 0.05), (0.645, 0.50, 0.05), (0.565, 0.40, 0.03), (0.490, 0.50, 0.01),
                            (0.485, 1.04, 0.0)],
                           0.028, "black", sides=4, up=(0, 0, 1))
        out += end if s > 0 else m.rotate(end, "y", 180)
    return out


def petrol():
    """Two pumps on a kerbed island under a wide flat canopy on two columns. Our own colours, no oil company's."""
    t = m.Thing("shop_petrol_pumps_a", smooth_angle=40, ao_reach=0.7, ao_strength=0.30)
    t.add(m.prism([(-3.1, -0.55), (3.1, -0.55), (3.4, -0.25), (3.4, 0.25), (3.1, 0.55), (-3.1, 0.55), (-3.4, 0.25), (-3.4, -0.25)],
                  0.0, 0.18, "concrete", axis="y"))
    for x in (-2.55, 2.55):
        t.add(m.box(x - 0.20, x + 0.20, 0.17, 4.29, -0.20, 0.20, "sign_white", bevel=0.03))
        t.add(m.box(x - 0.235, x + 0.235, 0.17, 1.15, -0.235, 0.235, "charcoal", bevel=0.02))
    for x in (-1.15, 1.15):
        pump = _pump("sand")
        for f in pump:                                   # a big modern one, 2.2 m
            f.pts = [(a * 1.15, b * 1.15, c * 1.15) for a, b, c in f.pts]
        t.add(m.move(pump, x, 0.179, 0.0))

    # the canopy: a deep edge in three bands, lamps underneath
    W, D, y0, y1 = 3.75, 2.6, 4.25, 4.98
    bands = lambda w: [("sand", [m.rect(0, 0.17, w, 0.62)]), ("charcoal", [m.rect(0, 0.10, w, 0.17)])]
    lamps = [("lamp_white", [m.rect(x, z, x + 0.9, z + 0.45)]) for x in (0.9, 3.30, 5.7) for z in (0.7, 4.05)]
    t.add(m.walls(-W, W, y0, y1, -D, D, "sign_white", top_sw="concrete_dark",
                  paint={"front": (bands(2 * W), ()), "back": (bands(2 * W), ()), "left": (bands(2 * D), ()),
                         "right": (bands(2 * D), ()), "bottom": (lamps, ())}))
    # bollards at the ends, a bin, a squeegee bucket and a watering can between the pumps
    for x in (-3.15, 3.15):
        t.add(m.tube((x, 0.17, 0.0), (x, 0.98, 0.0), 0.075, "reflect", segments=8))
        t.add(m.tube((x, 0.62, 0.0), (x, 0.78, 0.0), 0.097, "black", segments=8, smooth=False))
    t.add(m.box(-0.22, 0.22, 0.17, 0.92, -0.20, 0.20, "charcoal", bevel=0.03))
    t.add(m.box(-0.24, 0.24, 0.90, 0.99, -0.22, 0.22, "galv", bevel=0.02))
    for s in (1, -1):
        b = m.lathe([(0.0, 0.18), (0.11, 0.18), (0.14, 0.44), (0.0, 0.42)], 8, "blue", at=(1.95, 0.0, 0.18), smooth=False)
        b += m.tube((1.95, 0.40, 0.18), (2.03, 0.86, 0.24), 0.016, "wood", segments=4)
        b += m.box(1.93, 2.13, 0.84, 0.90, 0.21, 0.27, "black")
        t.add(b if s > 0 else m.rotate(b, "y", 180))
    return t.settle()


THINGS = {"shop_cafe_corner_a": cafe, "shop_dealer_general_a": dealer, "shop_unit_shutter_a": shop_unit,
          "shop_table_sweets_a": sweets_table, "shop_carwash_gazebo_a": car_wash, "shop_petrol_pumps_a": petrol}
