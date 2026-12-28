"""Inside the shop: counters, shelves, cold things, the till, bread, meat and gas. In centimetres. Every pack, tin and
bottle is invented: plain shapes in plain colours, no name, no price, no money."""
import math
import random

from kit import mesh as m
from things.common import cm, metres
from things.food import knife, loft, mound, on_ground, sheet, wors
from things.gear import cord, plug


# ---------------------------------------------------------------- pieces that come back
def pocket(x0, x1, y0, y1, z0, z1, holes, sw, inner="interior", tone=0.0):
    """A block with square hollows in its front (+z): holes = (x0, x1, y0, y1, deep[, colour]). One closed solid."""
    part, faces = m.new_part(), []
    line = m.rect(x0, y0, x1, y1)
    rings = [m.rect(h[0], h[2], h[1], h[3]) for h in holes]

    def put(pts, c):
        faces.append(m.Face(pts, c, tone if c == sw else 0.0, "main", False, part))
    for tri, c in m.paint_triangles(line, sw, [("#", [r]) for r in rings]):
        if c != "#":
            put([(x, y, z1) for x, y in tri], sw)
    put([(x, y, z0) for x, y in line[::-1]], sw)
    for a, b in zip(line, line[1:] + line[:1]):
        put([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], sw)
    for h, r in zip(holes, rings):
        c = h[5] if len(h) > 5 else inner
        put([(x, y, z1 - h[4]) for x, y in r], c)
        for a, b in zip(r, r[1:] + r[:1]):
            put([(*a, z1), (*b, z1), (*b, z1 - h[4]), (*a, z1 - h[4])], c)
    return faces


def glass(faces):
    for f in faces:
        f.sw, f.mat = "glass", "glass"
    return faces


def tin(x, y, z, r, h, sw, band, sides=10):
    """A food tin: bare rims, a coloured paper with a plain band."""
    return m.lathe([(0, 0), (r, 0), (r, h * .30), (r, h * .66), (r, h * .95), (r * .93, h), (0, h * .97)], sides, sw, at=(x, y, z), exact=True,
                   colours=["galv", sw, band, sw, "galv", "galv"])


def bottle(x, y, z, r, h, sw, label, cap, sides=8):
    return m.lathe([(0, 0), (r * .92, 0), (r, h * .24), (r, h * .55), (r * .90, h * .68), (r * .36, h * .86), (r * .46, h * .865), (r * .44, h), (0, h)], sides, sw,
                   at=(x, y, z), exact=True, colours=[sw, sw, label, sw, sw, cap, cap, cap])


def can(x, y, z, r, h, sw, band, sides=8):
    return m.lathe([(0, 0), (r * .8, 0), (r, h * .09), (r, h * .38), (r, h * .66), (r, h * .90), (r * .8, h), (0, h * .97)], sides, sw, at=(x, y, z), exact=True,
                   colours=["galv", "galv", sw, band, sw, "galv", "galv"])


def carton(x, y, z, w, h, d, sw, mark, kind=0, turn=0.0):
    """A cardboard box with a plain shape printed on its front and its back."""
    q = min(w, h) * .30
    shape = ([m.ngon(0, h * .52, q, 10)], [m.rect(-w / 2 + .01 * w, h * .30, w / 2 - .01 * w, h * .62)], [[(-q * 1.15, h * .30), (q * 1.15, h * .30), (0, h * .78)]],
             [[(-w / 2 + .02 * w, h * .05), (w / 2 - .02 * w, h * .05), (w / 2 - .02 * w, h * .62)]])[kind % 4]
    art = dict(regions=[(mark, shape)])
    return m.move(m.rotate(m.prism(m.rect(-w / 2, 0, w / 2, h), -d / 2, d / 2, sw, paint_lo=art, paint_hi=art), "y", turn), x, y, z)


def _round(y, w, d, n=12, p=3.2, turn=.5):
    """A soft-cornered outline lying flat."""
    out = []
    for i in range(n):
        a = math.tau * (i + turn) / n
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** p + abs(s) ** p) ** (-1 / p)
        out.append((w * q * c, y, d * q * s))
    return out


def pouch(x, y, z, w, h, d, sw, band, turn=0.0):
    """A blown-up packet, pinched flat at the top and the foot."""
    rows = [_round(v * h, w / 2 * k, max(.35, d / 2 * q), 8, 2.6) for v, k, q in ((0, .98, .1), (.07, 1, .22), (.29, .96, .95), (.70, .96, .95), (.92, 1, .22), (1, 1, .1))]
    return m.move(m.rotate(loft(rows, sw, colour=lambda i, k: band if i == 2 else None), "y", turn), x, y, z)


def meal(x, y, z, w, h, d, sw, band, turn=0.0):
    """A paper bag of meal or flour, its top folded over and stitched."""
    rows = [_round(v * h, w / 2 * k, d / 2 * q, 12) for v, k, q in ((0, .93, .88), (.03, .98, .98), (.28, 1, 1.06), (.62, 1, 1.06), (.80, 1, .86), (.92, 1.01, .22), (1, 1.01, .16))]
    return m.move(m.rotate(loft(rows, sw, colour=lambda i, k: band if i == 2 else ("cream" if i == 5 else None)), "y", turn), x, y, z)


def _angle_post(x, z, high, sx, sz, slots=9):
    """An upright of slotted steel angle; its corner looks out to sx, sz."""
    a, b = sorted((x, x - sx * 3.6))
    holes = [("black", [m.rect((a + b) / 2 - .45, high * (i + .5) / slots - 2.4, (a + b) / 2 + .45, high * (i + .5) / slots + 2.4)]) for i in range(slots)]
    art = dict(regions=holes)
    z0, z1 = sorted((z, z - sz * .5))
    out = m.prism(m.rect(a, 0, b, high), z0, z1, "steel", axis="z", **({"paint_hi": art} if sz > 0 else {"paint_lo": art}))
    z0, z1 = sorted((z - sz * .3, z - sz * 3.6))
    return out + m.box(*sorted((x, x - sx * .5)), 0, high - .02, z0, z1, "steel")


LEVELS = (10, 52, 90, 126, 160)


def _rack(t):
    """Four uprights of slotted steel, five shelves of three boards each, crossed ties behind."""
    X, Z = 60, 19.5
    for sx in (-1, 1):
        for sz in (-1, 1):
            t.add(_angle_post(sx * X, sz * Z, 200, sx, sz))
    for j, y in enumerate(LEVELS):
        for i in range(3):
            t.add(m.box(-59.3, 59.3, y - 1.9, y, -18.8 + 12.6 * i, -6.5 + 12.6 * i, "wood", tone=((.05, -.05, .01), (-.02, .04, -.06), (.03, -.01, .05))[j % 3][i]))
        for s in (-1, 1):
            t.add(m.box(-59.2, 59.2, y - 5.0, y - 1.7, *sorted((s * 18.95, s * 18.35)), "galv_dark"))
            t.add(m.box(*sorted((s * 59.2, s * 58.5)), y - 4.6, y - 1.8, -18.6, 18.6, "galv_dark"))
    for s in (-1, 1):                                         # flat steel ties across the back
        t.add(m.tube((s * 57.6, 14, -19.9 - .5 * (s > 0)), (-s * 57.6, 122, -19.9 - .5 * (s > 0)), .8, "steel", segments=4, exact=True, phase=45))


def shelf_empty():
    t = cm("shop_shelf_empty_a", 40, .4)
    _rack(t)
    return metres(t)


def shelf_stocked():
    t = cm("shop_shelf_stocked_a", 50, .3)
    _rack(t)
    rnd = random.Random(3)
    a, b, c, d, e = LEVELS
    for i, (x, sw, band) in enumerate(((-43, "sign_white", "jac"), (-15, "sign_white", "jac"), (14, "cream", "lime"), (42, "cream", "lime"))):
        t.add(meal(x, a - .1, .5 + (i % 2), 24.5, 36, 15, sw, band, rnd.uniform(-4, 4)))
    x = -56.5
    for w, h, sw, mark, kind, n in ((15, 24, "peach", "teal", 0, 3), (12, 19, "sky", "sign_white", 2, 3), (15.5, 27, "petal", "yellow", 3, 2)):
        for k in range(n):
            t.add(carton(x + w / 2, b - .1, 6 - w * .1, w, h, 9 + w * .3, sw, mark, kind, rnd.uniform(-3, 3)))
            x += w + .9
    for i in range(3):
        t.add(carton(-29 + 12.8 * i + 26, b + 18.8, 4.5, 12, 6, 11, "sign_white", "pink", 1, rnd.uniform(-5, 5)) if i < 2 else [])
    for k, (sw, band, n, x0) in enumerate((("orange", "cream", 5, -53), ("teal", "lime", 5, 5.5))):
        for i in range(n):
            t.add(tin(x0 + 10.8 * i, c - .1, 7.5 + rnd.uniform(-.6, .6), 5.1, 12.5, sw, band))
            if i < n - 1 - 2 * k:
                t.add(tin(x0 + 5.4 + 10.8 * i, c + 12.1, 7.0 + rnd.uniform(-.5, .5), 5.1, 12.5, sw, band))
    for i in range(9):
        what = (("yellow", "sign_white", "tank_green"), ("pink", "cream", "sign_white"), ("sky", "sign_white", "navy"))[i // 3]
        t.add(bottle(-51 + 12.7 * i, d - .1, 5 + rnd.uniform(-.8, .8), (4.6, 4.2, 4.9)[i // 3], (28.5, 25, 27)[i // 3], *what))
    for i in range(6):
        sw, band = (("lamp_amber", "maroon"), ("lime", "sign_white"), ("pink", "jac"))[i // 2]
        t.add(pouch(-48 + 19.2 * i, e - .1, 3 + rnd.uniform(-1, 1), 17.5, 24 + 2 * (i // 2 % 2), 9, sw, band, rnd.uniform(-9, 9)))
    return metres(t)


def fridge_drinks():
    """An upright cold cabinet with a glass door, lit inside; the way it is built at the back is there too."""
    t = cm("shop_fridge_drinks_a", 45, .35)
    X, Z = 34, 29
    # Paint the service panels directly into the two sides of the cabinet.
    cabinet = pocket(-X, X, 8, 196, -31, Z, [(-29, 29, 27, 163, 50, "sign_white")], "sign_white")
    for s in (-1, 1):
        side = next(f for f in cabinet if all(x == s * X for x, y, z in f.pts))
        cabinet.remove(side)
        vents = [("galv", [m.rect(-27, 12, 18, 40)])]
        vents += [("charcoal", [m.rect(-23, y, 14, y + 2)]) for y in range(16, 38, 4)]
        for tri, sw in m.paint_triangles(m.rect(-31, 8, Z, 196), "sign_white", vents):
            cabinet.append(m.Face([(s * X, y, z) for z, y in tri[::-s]], sw, 0, "main", False, side.part))
    t.add(cabinet)
    t.add(m.box(-X + 1.5, X - 1.5, 2.6, 8.4, -29, Z - 3, "charcoal"))
    for x in (-27, 27):
        for z in (-24, 20):
            t.add(m.tube((x, 0, z), (x, 3, z), 2.4, "black", segments=6, exact=True))
    # the lit board on top: blank, with a plain wave
    wave = [(-31.5, 171.5)] + [(-31.5 + 63 * i / 12, 176.5 + 2.6 * math.sin(i * math.tau / 12)) for i in range(13)] + [(31.5, 171.5)]
    t.add(m.prism(m.rect(-32.6, 169, 32.6, 194), Z - .5, Z + 5, "charcoal", bevel=.9), m.prism(m.rect(-31.6, 170.4, 31.6, 192.6), Z + 4, Z + 7.1, "lamp_white", paint_hi=dict(regions=[("teal", [wave])]), tone=.1))
    # Split grille below the door.
    t.add(m.box(-31, 31, 9, 25, Z - 1, Z + 2.5, "charcoal"))
    for i in range(6):
        t.add(m.box(-29, 29, 10.4 + 2.5 * i, 11.8 + 2.5 * i, Z + 1, Z + 4.6, "galv_dark"))
    for x in (-15, 15):
        t.add(m.box(x - 1, x + 1, 9, 25, Z + 2, Z + 5, "charcoal"))
    for s in (-1, 1):
        t.add(m.box(*sorted((s * 29.2, s * 26.6)), 29, 161, Z - 5.5, Z - 3, "lamp_white", tone=.2))
    rows = (27, 57, 84, 111, 137)
    for y in rows[1:]:
        t.add(m.box(-29.2, 29.2, y - 1.2, y, -21.2, Z - 7, "galv"), m.prism(m.rect(-26.4, y - 3, 26.4, y + .7), Z - 7.2, Z - 4.8, "teal",
                      paint_hi=dict(regions=[("cream", [m.rect(x - 4, y - 2.4, x + 4, y)]) for x in (-14, 14)])))
    rnd = random.Random(5)
    kinds = (("bottle", 4.7, 27.5, (("glass", "sign_white", "teal"), ("glass", "sign_white", "teal"), ("glass", "sign_white", "teal"), ("peach", "maroon", "sign_white"), ("peach", "maroon", "sign_white"))),
             ("bottle", 4.1, 23, (("pink", "sign_white", "jac"), ("pink", "sign_white", "jac"), ("pink", "sign_white", "jac"), ("yellow", "teal", "teal"), ("yellow", "teal", "teal"), ("yellow", "teal", "teal"))),
             ("can", 3.7, 13, (("jac", "yellow"),) * 3 + (("sand", "maroon"),) * 3),
             ("can", 3.7, 13, (("teal", "pink"),) * 3 + (("lamp_amber", "navy"),) * 3),
             ("bottle", 4.1, 21.5, (("jac_light", "cream", "purple"),) * 3 + (("sky", "sign_white", "blue"),) * 3))
    for y, (what, r, h, row) in zip(rows, kinds):
        n = len(row)
        for i, look in enumerate(row):
            x = -26.3 + r + (52.6 - 2 * r) * i / (n - 1)
            z = Z - 13 + rnd.uniform(-.5, .5)
            if what == "bottle":
                t.add(bottle(x, y - .1, z, r, h, *look))
            else:
                sw, band = look
                t.add(m.lathe([(0, 0), (r, 0), (r, 5), (r, 8), (r, 12), (.88 * r, h), (0, h)], 8, sw,
                              at=(x, y - .1, z), exact=True, colours=["galv", sw, band, sw, "galv"]))
    # the door, hinged on the right
    door = m.frame(-28.4, 28.4, 27.6, 162.4, Z + .6, Z + 4.6, 4.2, "charcoal")
    door += glass(m.box(-28.8, 28.8, 27.2, 162.8, Z + 1.8, Z + 3.0, "glass"))
    door += m.path_tube([(-30.6, 74, Z + 4.2), (-30.6, 76, Z + 8.8), (-30.6, 118, Z + 8.8), (-30.6, 120, Z + 4.2)], 1.1, "galv", sides=7, up=(1, 0, 0))
    for y in (76, 118):
        door += m.box(-32, -29, y - 2, y + 2, Z + 3, Z + 8, "galv")
    t.part("door", (32.6, 0, Z), door)
    for y in (24.5, 165.5):
        t.add(m.box(29.5, 33.5, y - 1.2, y + 1.2, Z - .5, Z + 4, "galv_dark"))
    # behind: the grid of the cooling pipe, the bay with the motor, the cord
    pipe = []
    for i in range(9):
        y = 172 - i * 13
        pipe += [(26 * (-1) ** i, y, -32.6), (-26 * (-1) ** i, y, -32.6)]
    t.add(m.path_tube([(26, 176, -30.4)] + pipe + [(-26, 52, -32.6), (-14, 40, -30)], .9, "black", sides=5, smooth=False, up=(0, 0, 1)))
    for i in range(6):
        x = -22 + 8.8 * i
        t.add(m.bar((x, 64, -32.2), (x, 176, -32.2), .5, "charcoal"))
    t.add(m.box(-28, 28, 11, 42, -32.4, -30.6, "charcoal"))
    motor = m.lathe([(0, -9.5), (6, -8), (8.6, -3), (8.6, 3), (6, 8), (0, 9.5)], 12, "black", exact=True)
    for f in motor:
        f.pts = [(p[0], p[1], p[2] * .5) for p in f.pts]
    t.add(m.move(motor, 10, 24, -32.4), m.box(-22, -9, 15, 27, -34.6, -31.6, "galv", bevel=.6))
    t.add(cord([(-15, 21, -34), (-19, 34, -35), (-29, 50, -33.6), (-29.4, 62, -31.8), (-29.6, 96, -31.4)], .6, "black", 3, 5))
    t.add(m.move(m.rotate(m.rotate(plug(), "x", 180), "y", 180), -29.6, 100, -33.2))
    return metres(t)


def stool(x, z, high, r, sw, legs="charcoal"):
    out = m.lathe([(0, -4), (r * .92, -4), (r, -3), (r, -1), (r * .92, 0), (0, 0)], 14, sw, at=(x, high, z))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        out += m.tube((x + r * .62 * math.cos(a), high - 3.6, z + r * .62 * math.sin(a)), (x + r * .98 * math.cos(a), 0, z + r * .98 * math.sin(a)), 1.2, legs, segments=5)
    return out


def sweets(x, y, z, r, h, colours, lid, seed=1):
    """A glass jar of sweets."""
    rnd = random.Random(seed)
    inside = m.lathe([(0, .8), (r * .86, .8), (r * .88, h * .2), (r * .88, h * .36), (r * .88, h * .52), (r * .84, h * .66), (0, h * .74)], 11, colours[0], at=(x, y, z), exact=True)
    for f in inside:
        f.sw, f.smooth = rnd.choice(colours), False
    out = inside + glass(m.lathe([(0, 0), (r * .94, 0), (r, h * .05), (r, h * .78), (r * .72, h * .9), (0, h * .9)], 12, "glass", at=(x, y, z), exact=True))
    return out + m.lathe([(0, h * .88), (r * .80, h * .88), (r * .82, h), (0, h * 1.02)], 12, lid, at=(x, y, z), exact=True)


def counter_grille():
    """The spaza counter: boards in front, bars from the top to the ceiling, a gap to pass things through."""
    t = cm("shop_counter_grille_a", 45, .4)
    X, H, Z = 100, 98, 6
    body = pocket(-X + .3, X - .3, 6, H - 4, -26, 24, [(-93, -35, 12, 48, 34), (-93, -35, 53, 88, 34), (-29, 29, 12, 88, 34), (35, 93, 12, 48, 34), (35, 93, 53, 88, 34)], "wood")
    t.add(m.rotate(body, "y", 180), m.box(-X + 1, X - 1, 0, 6.5, -22, 23, "charcoal"))
    n = 11
    for i in range(n):                                        # tongue-and-groove boards, painted, with a rail over them
        a = -X + 2 * X * i / n
        t.add(m.box(a + .35 * (i > 0), a + 2 * X / n - .35 * (i < n - 1), 9, H - 12, 25.6, 28.4, "teal", bevel=.5, tone=(.02, -.03, .04, -.01)[i % 4]))
    for y0, y1 in ((6, 13), (H - 14, H - 3)):
        t.add(m.box(-X, X, y0, y1, 25, 31, "tank_green"))
    t.add(m.box(-X, X, H - 4, H, -28, 40, "wood_dark", bevel=1.0))
    # the bars, in a frame that stands on the counter
    top = 220
    for x in (-97.5, 97.5):
        t.add(m.box(x - 2.5, x + 2.5, H - .3, top, Z - 2.5, Z + 2.5, "charcoal"))
    t.add(m.box(-95.2, 95.2, top - 5, top, Z - 2.5, Z + 2.5, "charcoal"), m.box(-95.2, 95.2, H - .2, H + 2.6, Z - 1.5, Z + 1.5, "charcoal"))
    gx, gy = 25, 134
    for i in range(1, 20):
        x = -95 + 9.5 * i
        t.add(m.tube((x, gy + .5 if abs(x) < gx else H + 2, Z), (x, top - 4.6, Z), .95, "charcoal", segments=5, exact=True))
    for y in (gy + 1, 177):
        t.add(m.box(-95.2, 95.2, y - 1.6, y + 1.6, Z - .5, Z + .5, "charcoal"))
    for x in (-28.5, 28.5):
        t.add(m.box(x - 1.4, x + 1.4, H + 2, gy + 1, Z - 1.6, Z + 1.6, "charcoal"))
    t.add(m.box(-28, 28, H - .3, H + 1.9, Z - 9, 45, "galv", bevel=.5), m.box(-28, 28, H - 6, H + .6, 40.5, 43, "galv"))
    # behind the bars, on the counter: jars of sweets, eggs, loaves
    for x, cols, lid, s in ((-84, ("pink", "sign_white", "pink", "jac_light"), "sign_white", 1), (-68, ("yellow", "lime", "orange", "pink"), "yellow", 2), (-52, ("teal", "sign_white", "sky"), "pink", 3)):
        t.add(sweets(x, H - .1, -12, 7, 21, cols, lid, s))
    for i in range(3):
        t.add(loaf(48 + 14.5 * i, H - .1, -12, 12.5, 13, 25, turn=(4, -3, 2)[i]))
    t.add(carton(14, H - .1, -18, 16, 12, 12, "peach", "purple", 0))
    # packets of chips on two strips, hung from the rail inside
    for x, looks in ((-60, (("lamp_amber", "teal"), ("pink", "sign_white"))), (62, (("lime", "purple"), ("sky", "yellow")))):
        for s in range(3):
            hx = x + 17 * (s - 1)
            t.add(m.box(hx - 1.0, hx + 1.0, 142, 217, Z - 5.6, Z - 5.0, "sign_white"), m.box(hx - 1.4, hx + 1.4, 213, 218, Z - 6, Z - 2, "charcoal"))
            for k in range(3):
                t.add(pouch(hx, 143 + 23 * k, Z - 8.5, 14.5, 20, 6.4, *looks[(s + k) % 2]))
    # on the shelves under it, to the shopkeeper's side
    rnd = random.Random(2)
    for x, y, kind in ((-64, 53, 0), (64, 53, 1), (-64, 12, 2), (64, 12, 2)):
        for i in range(4 if kind < 2 else 3):
            q = x + (i - (1.5 if kind < 2 else 1)) * (13.6 if kind < 2 else 18.5)
            if kind == 0:
                t.add(carton(q, y - .1, -14, 12.5, 24, 14, *(("jac", "yellow", 0), ("peach", "teal", 2))[i // 2]))
            elif kind == 1:
                t.add(tin(q, y - .1, -15, 5.6, 14, *(("orange", "cream"), ("teal", "lime"))[i // 2]))
            else:
                t.add(meal(q, y - .1, -13, 17.5, 28, 12, *(("cream", "purple"), ("sign_white", "teal"))[x > 0], rnd.uniform(-5, 5)))
    t.add(stool(0, -13, 50, 13, "red"))
    return t.scale(.01).settle(joins=True)


LOAF = ((-.42, 0), (.42, 0), (.5, .10), (.485, .60), (.56, .74), (.44, .94), (.18, 1.0), (-.18, 1.0), (-.44, .94), (-.56, .74), (-.485, .60), (-.5, .10))


def loaf(x, y, z, w, h, d, sw="bread", top="ochre", turn=0.0, bevel=1.1):
    """A tin loaf, lying front to back."""
    out = m.prism([(a * w * .93, b * h) for a, b in LOAF], -d / 2, d / 2, sw, axis="z", bevel=bevel)
    m.recolour(out, top, lambda f, n, c: c[1] > h * .66 and abs(n[2]) < .95)
    return m.move(m.rotate(out, "y", turn), x, y, z)


def _tub(rows, sw, colours=None, caps=(None, None), n=32, p=9.0):
    """An open box with round corners: outlines (height, half width, half depth) up the outside and down the inside."""
    return loft([_round(y, w, d, n, p) for y, w, d in rows], sw, colour=(lambda i, k: colours[min(i, len(colours) - 1)]) if colours else None, caps=caps)


def gas_bottle(x, z, r=15, h=44, sw="galv", y=0.0, sides=13):
    """A plain gas bottle: foot ring, round shoulders, a collar round the valve."""
    out = m.lathe([(0, 0), (r * .74, 0), (r * .74, h * .06), (r * .95, h * .11), (r, h * .20), (r, h * .72), (r * .88, h * .84), (r * .5, h * .93), (0, h * .95)], sides, sw, at=(x, y, z), exact=True)
    out += m.lathe([(r * .56, h * .84), (r * .60, h * .84), (r * .60, h * 1.10), (r * .52, h * 1.10), (r * .52, h * .84)], sides, "galv_dark", at=(x, y, z), exact=True)
    return out + m.lathe([(0, h * .92), (r * .15, h * .92), (r * .15, h * 1.0), (r * .27, h * 1.0), (r * .27, h * 1.07), (0, h * 1.08)], 8, "ochre", at=(x, y, z), exact=True, colours=["ochre", "ochre", "charcoal", "charcoal", "charcoal"])


def freezer_chest():
    t = cm("shop_freezer_chest_a", 45, .35)
    rows = [(9, 72, 32.6), (10.5, 74, 34.2), (60, 74, 34.2), (66, 74, 34.2), (80, 74, 34.2), (82, 73, 33.4), (82, 66, 27.5), (79, 65, 26.5), (65, 65, 26.5)]
    t.add(_tub(rows, "sign_white", ["sign_white", "sign_white", "teal", "sign_white", "sign_white", "galv", "galv", "white"], caps=("galv_dark", "white")))
    for x in (-60, 60):
        for z in (-24, 24):
            t.add(m.box(x - 3, x + 3, 6, 10, z - 3, z + 3, "charcoal"), m.lathe([(0, -1.8), (4, -1.8), (4, 1.8), (0, 1.8)], 12, "black", at=(x, 4, z), axis="x"))
    # two glass lids that slide over each other
    for x0, x1, y in ((-69, 5, 81.5), (-5, 69, 85.0)):
        lid = m.rotate(m.frame(x0 + 4, x1 - 4, -25, 25, 0, 3.4, 4, "galv"), "x", -90)
        t.add(m.move(lid, 0, y, 0), glass(m.box(x0 + 3, x1 - 3, y + .6, y + 1.6, -26, 26, "glass")))
    t.add(m.box(-65.6, -63.4, 84, 87.4, -9, 9, "charcoal"), m.box(63.4, 65.6, 87.6, 90.6, -9, 9, "charcoal"))
    for s in (-1, 1):                                         # the rails they run in
        t.add(m.box(-71, 71, 81.6, 88.8, *sorted((s * 29.2, s * 31.4)), "galv_dark"))
    # frozen things: packets of vegetables, tubs, boxes of ices; two wire dividers
    for x in (-22, 22):
        t.add(m.box(x - .5, x + .5, 64.5, 80.6, -26.2, 26.2, "galv"))
    rnd = random.Random(6)
    for i in range(10):
        sw, band = (("lime", "sign_white"), ("lamp_amber", "sign_white"))[(i // 2) % 2]
        p = pouch(0, -10, 0, 17, 22, 6, sw, band)
        t.add(m.move(m.rotate(m.rotate(p, "x", -90 + rnd.uniform(-14, 14)), "y", rnd.uniform(-16, 16)), -54 + 21 * (i % 2), 68.2 + 3.2 * (i // 4) + rnd.uniform(0, 1), -14 + 13.5 * ((i // 2) % 3)))
    for i in range(2):
        for j in range(3):
            sw = ("pink", "peach", "jac_light")[j]
            for k in range(1):
                t.add(m.lathe([(0, 0), (6.4, 0), (7.4, 11), (7.8, 11), (7.8, 13), (0, 13.4)], 12, sw, at=(-10.5 + 20 * i, 64.9 + 13.2 * k, -17 + 17 * j), exact=True, colours=[sw, sw, "sign_white", "sign_white", "sign_white"]))
    for i in range(6):
        c = carton(0, -12, 0, 18, 24, 6, *(("sky", "yellow", 0), ("pink", "sign_white", 3))[(i // 2) % 2])
        t.add(m.move(m.rotate(m.rotate(c, "x", -90 + 7 * (i // 2)), "y", 3 * (i % 2) - 1), 34 + 20 * (i % 2), 68.0 + 2.0 * (i // 2), -12 + 12 * (i // 2)))
    # the front: thermostat, lamp and grille; behind: the motor's vent, a cord
    for i in range(6):
        t.add(m.box(38, 64, 16 + 4 * i, 18 + 4 * i, 33, 35.8, "galv_dark"))
    t.add(m.lathe([(0, 0), (3, 0), (2.6, 2.4), (0, 2.4)], 12, "charcoal", at=(29, 32, 33.6), axis="z"), m.box(28.5, 29.5, 31, 34.6, 35, 37.8, "sign_white"), m.lathe([(0, 0), (1.2, 0), (0, 2.4)], 8, "lamp_green", at=(29, 22, 33.6), axis="z"))
    t.add(m.box(-6, 6, 74, 78, 33, 36.4, "galv", bevel=.6))   # the lock
    t.add(m.box(28, 66, 13, 45, -36.4, -33, "charcoal", bevel=.6))
    for i in range(6):
        t.add(m.box(31, 63, 17 + 4.4 * i, 19 + 4.4 * i, -38.4, -36, "galv_dark"))
    t.add(cord([(40, 14, -35), (38, 8, -38), (30, 1, -42), (10, .7, -44), (-12, .7, -41)], .7, "black", 4, 6))
    t.add(on_ground(m.move(m.rotate(m.rotate(plug(), "x", 90), "y", 80), -16, 4, -40.6), -.3))
    return metres(t)


def till():
    """A plain till seen from the seller's side: drawer shut, keys, two screens; the card machine next to it."""
    t = cm("shop_till_a", 45, .22)
    t.add(m.box(-24, 14, .6, 10.4, -19, 18.4, "charcoal", bevel=.6), m.box(-22.8, 12.8, 1.8, 8.6, 17, 19.6, "steering", bevel=.5))
    t.add(m.lathe([(0, 0), (1.3, 0), (1.2, 1.0), (0, 1.0)], 10, "steel", at=(-5, 6, 19.0), axis="z"), m.box(-5.25, -4.75, 5.3, 6.7, 19.6, 20.6, "black"))
    for x in (-21, 11):
        for z in (-16, 15):
            t.add(m.lathe([(0, 0), (1.5, 0), (1.5, .8), (0, .8)], 8, "black", at=(x, 0, z), exact=True))
    # the body: a wedge with rows of keys
    side = [(-17, 10), (16.5, 10), (16.5, 12.6), (3, 19.4), (-6, 21.4), (-16, 21.4), (-17, 20.2)]
    t.add(m.prism(side, -22.5, 12.5, "sign_white", axis="x", bevel=.7))
    keys, tilt = [], 26.7
    for i in range(7):
        for j in range(4):
            if i > 4 and j == 3:
                continue
            sw = "red" if (i, j) == (6, 0) else "lamp_amber" if (i, j) == (5, 0) else ("teal" if i > 4 else ("sky" if i < 1 else "cream"))
            keys += m.box(-20.6 + 4.55 * i, -17.0 + 4.55 * i, -.4, 1.1, -5.7 + 3.0 * j, -3.5 + 3.0 * j, sw, bevel=.25)
    keys += m.box(2.15, 10.3, -.4, 1.3, 3.3, 5.5, "lamp_green", bevel=.25)
    t.add(m.move(m.rotate(keys, "x", tilt), -.1, 16.1, 9.6))
    # the seller's screen: plain blocks for the things rung up
    art = [("sky", [m.rect(-11.2, .8, 11.2, 14.2)])] + [("sign_white", [m.rect(-10, 11.4 - 2.4 * k, -2 + 1.2 * (k % 2), 12.6 - 2.4 * k)]) for k in range(4)] + [("teal", [m.rect(4, 1.8, 10, 5)]), ("sign_white", [m.rect(4, 6.6, 10, 12.6)])]
    face = m.prism(m.rect(-12.6, -.8, 12.6, 15.6), -1.6, .8, "charcoal", bevel=.35, paint_hi=dict(regions=art))
    t.add(m.move(m.rotate(face, "x", -14), -8, 22.6, -7.4), m.box(-11, -5, 21, 27, -11.6, -9.0, "charcoal", bevel=.4))
    # the one for the buyer, on a post behind; the paper that waits, blank
    t.add(m.tube((7, 21, -12), (7, 34, -12), 1.1, "charcoal", segments=8))
    small = m.prism(m.rect(-7, 0, 7, 6.4), -1.2, 1.2, "charcoal", bevel=.35, paint_lo=dict(regions=[("lamp_green", [m.rect(-5.4, 1.4, 5.4, 5.0)])]))
    t.add(m.move(m.rotate(small, "x", 8), 7, 33, -12))
    t.add(m.box(4.4, 11.4, 21.0, 22.6, -8.6, -4.6, "charcoal", bevel=.3))
    t.add(sheet(lambda u, v: (5.2 + 5.4 * u, 21.8 + 7.0 * v, -6.6 + 2.6 * v * v), 1, 5, .25, "sign_white"))
    # the card machine in its cradle
    dev = m.box(-3.9, 3.9, 0, 2.6, -8.6, 8.6, "steering", bevel=.7) + m.box(-3.0, 3.0, 2.0, 3.2, -6.6, -1.2, "lamp_white", bevel=.2) + m.box(-3.4, 3.4, 1.6, 4.0, -9.4, -6.9, "charcoal", bevel=.5)
    for i in range(3):
        for j in range(3):
            dev += m.box(-2.8 + 2.0 * i, -1.2 + 2.0 * i, 2.2, 3.3, -.4 + 1.9 * j, 1.0 + 1.9 * j, "galv", bevel=.15)
    for i, sw in enumerate(("lamp_red", "lamp_amber", "lamp_green")):
        dev += m.box(-2.8 + 2.0 * i, -1.2 + 2.0 * i, 2.2, 3.4, 5.6, 7.2, sw, bevel=.15)
    dev += sheet(lambda u, v: (-2.4 + 4.8 * u, 3.4 + 3.2 * v, -8.4 - 1.6 * v * v), 1, 3, .22, "sign_white")
    t.add(m.move(m.rotate(m.rotate(dev, "x", 20), "y", -10), 21.6, 4.2, 6), m.prism([(-2, 0), (15.5, 0), (15.5, 1.4), (-2, 6.6)], 17.6, 25.6, "charcoal", axis="x", bevel=.4))
    t.add(cord([(21, 2, -1.6), (20.6, 1.4, -6), (18, .5, -11), (13.6, 1.6, -13)], .35, "black", 4, 5))
    return metres(t)


def scale_dial(sw="sign_white", r=11.0, turn=70.0):
    """A dial facing +z: a white face with strokes, a red needle, a steel rim."""
    strokes = []
    for i in range(20):
        a = math.tau * i / 20
        long, w = (.30, .035) if i % 5 == 0 else (.16, .022)
        c, s = math.sin(a), math.cos(a)
        strokes.append(("charcoal", [[(r * (q * c + u * s), r * (q * s - u * c)) for q, u in ((.86 - long, -w), (.86 - long, w), (.86, w), (.86, -w))]]))
    out = m.prism(m.ngon(0, 0, r * .95, 28), 0, 1.0, sw, axis="z", paint_hi=dict(regions=strokes))
    out += m.lathe([(r * .93, -.4), (r * 1.06, -.4), (r * 1.06, 1.6), (r * 1.0, 2.1), (r * .93, 1.6), (r * .93, -.4)], 28, "steel", axis="z", exact=True)
    needle = m.prism([(-.5, -2.6), (.5, -2.6), (.22, r * .78), (-.22, r * .78)], 1.4, 1.95, "red", axis="z")
    return out + m.rotate(needle, "z", -turn) + m.lathe([(0, .8), (1.3, .8), (1.1, 2.4), (0, 2.5)], 10, "charcoal", axis="z")


def scale():
    """The trader's scale: a pan of tomatoes on top, the dial to the buyer and to the seller."""
    t = cm("shop_scale_a", 62, .25)
    body = [_round(y, w, d, 20, 4.5) for y, w, d in ((1.2, 14.6, 10.6), (2.2, 15.4, 11.4), (5, 15.0, 11.0), (9, 11.8, 8.0), (13, 11.0, 6.6), (30, 11.0, 6.2), (35, 9.2, 5.6), (37.4, 5.6, 4.4))]
    t.add(loft(body, "teal", colour=lambda i, k: "tank_green" if i in (0, 1) else None))
    for x in (-11, 11):
        for z in (-7.6, 7.6):
            t.add(m.lathe([(0, 0), (1.8, 0), (1.5, 1.6), (0, 1.6)], 8, "black", at=(x, 0, z), exact=True))
    t.add(m.move(scale_dial(), 0, 21.6, 6.0), m.move(m.rotate(scale_dial(turn=70), "y", 180), 0, 21.6, -6.0))
    t.add(m.tube((0, 36, 0), (0, 43.4, 0), 2.0, "steel", segments=10), m.lathe([(0, 42.4), (6, 42.4), (6.6, 44.2), (0, 44.4)], 12, "steel"))
    pan = [_round(y, w, d, 28, 3.2) for y, w, d in ((44, 14, 9.6), (44.8, 16, 11.4), (48.6, 19.6, 14.4), (49.2, 20, 14.8), (49.4, 19.4, 14.2), (45.4, 15.2, 10.8))]
    t.add(loft(pan, "galv", tone=lambda i, k: .06))
    spots_ = ((-9, -3.6), (-2.6, -5.0), (4.4, -4.4), (10.2, -1.6), (-6.2, 3.4), (.9, 2.0), (7.2, 4.4), (-2.8, -.6), (3.2, -.8))
    for i, (x, z) in enumerate(spots_):
        y = 48.0 if i < 7 else 53.2
        t.add(m.lathe([(0, -2.9), (2.3, -2.4), (3.6, -.3), (3.2, 1.6), (1.4, 2.6), (0, 2.3)], 10, "red", at=(x, y, z), exact=True, tone=(.03, -.03, .0)[i % 3]))
        star = [(math.cos(math.tau * k / 10 + i) * (1.8 if k % 2 else .6), math.sin(math.tau * k / 10 + i) * (1.8 if k % 2 else .6)) for k in range(10)]
        t.add(m.move(m.prism(star, 0, .5, "leaf", axis="y"), x, y + 2.3, z))
    return metres(t)


def _sack(w, h, d, sw, band, seed=1, n=12):
    """A full woven sack lying along x: sewn flat at both ends, a printed band."""
    rnd = random.Random(seed)
    rows = []
    for v, k, q in ((0, .94, .10), (.025, .97, .12), (.09, .98, .72), (.22, 1, .98), (.36, 1.01, 1), (.64, 1.01, 1), (.78, 1, .97), (.91, .98, .72), (.975, .97, .12), (1, .94, .10)):
        row = []
        for i in range(n):
            a = math.tau * (i + .5) / n
            c, s = math.cos(a), math.sin(a)
            r = (abs(c) ** 3 + abs(s) ** 3) ** (-1 / 3) * (1 + rnd.uniform(-.018, .018) * (q > .5))
            row.append((w * (v - .5), h / 2 * r * s * q + h / 2 * (1 if q > .5 else .86), d / 2 * r * c * k))
        rows.append(row)
    return loft(rows, sw, colour=lambda i, k: band if i == 4 else ("sign_white" if i in (0, 8) else None), tone=lambda i, k: .03 * ((i + k) % 2))


def rack_sacks():
    t = cm("shop_rack_sacks_a", 60, .35)
    for x in (-54, 0, 54):                                    # the pallet, as in the yard but for half a load
        for z in (-34, 0, 34):
            t.add(m.box(x - 5, x + 5, 2, 12, z - 5, z + 5, "wood_dark"))
        t.add(m.box(x - 6, x + 6, 0, 2.4, -40, 40, "wood"), m.box(x - 5.6, x + 5.6, 9.8, 12.2, -40, 40, "wood_dark"))
    for i in range(6):
        t.add(m.box(-60, 60, 12, 14.4, -40 + 13.8 * i, -29 + 13.8 * i, "wood", tone=(.03, -.02, 0)[i % 3]))
    rnd = random.Random(4)
    for k in range(5):
        for i in (-1, 1):
            for j in (-1, 1):
                look = ("cream", "teal") if k < 3 else ("sand", "maroon")
                if k == 4 and (i, j) != (-1, -1) and (i, j) != (1, -1):
                    continue
                s = _sack(60, 15.4, 41, *look, seed=k * 4 + i + 2 * j)
                t.add(m.move(m.rotate(s, "y", rnd.uniform(-3, 3)), i * 29.6 + rnd.uniform(-1, 1), 13.9 + 14.3 * k, j * 20 + rnd.uniform(-1.2, 1.2)))
    # one stands open in front on the top layer, with a scoop in the samp
    x, z, y = 14, 19, 13.9 + 57.4
    rows = [_round(y + h, w, d, 18, 3) for h, w, d in ((0, 15, 11), (1, 17, 13), (9, 18, 14), (17, 17, 13), (17.6, 18.6, 14.6), (20, 19, 15), (21, 18, 14), (19.6, 16.6, 12.8), (17, 16, 12.4))]
    t.add(m.move(loft(rows, "sand", colour=lambda i, k: "maroon" if i == 2 else None, caps=("sand", "cream")), x, 0, z))
    t.add(m.move(mound(16, lambda a, b: 6 * max(0, 1 - (a * a + (b / .77) ** 2) / 262) ** .7, "sign_white", y=y + 17, rings=5, sides=18, rough=.3, squash=.77), x, 0, z))
    t.add(m.move(m.rotate(m.rotate(_scoop(), "z", 24), "y", 200), x - 3, y + 24, z))
    return metres(t)


def _scoop(sw="galv", grip="wood_dark"):
    """A shop scoop along x: the open lip at -7, a closed round back, the grip behind it."""
    rows = []
    for x, r, wide in ((-7, 4.3, 52), (-3, 4.5, 88), (2, 4.5, 120), (6, 4.4, 150), (7, 4.2, 168)):
        arc = [math.radians(270 + wide * (k / 4 - 1)) for k in range(9)]
        rows.append([(x, q * math.sin(a), q * math.cos(a)) for q, line in ((r, arc), (r - .5, arc[::-1])) for a in line])
    return loft(rows, sw) + m.lathe([(0, 0), (4.0, 0), (3.4, 1.2), (0, 1.6)], 12, sw, at=(6.6, 0, 0), axis="x", exact=True) + m.tube((7.6, 0, 0), (18, 0, 0), 1.2, grip, segments=8)


def rack_bread():
    """The bread trolley that comes in before it is light: steel, five trays, loaves and rolls."""
    t = cm("shop_rack_bread_a", 45, .3)
    X, Z = 43, 23
    for x in (-X, X):
        for z in (-Z, Z):
            t.add(m.tube((x, 9, z), (x, 157, z), 1.4, "galv_dark", segments=6), m.box(x - 1.6, x + 1.6, 6, 10, z - 1.6, z + 1.6, "charcoal"))
            t.add(m.lathe([(0, -1.4), (3.8, -1.4), (3.8, 1.4), (0, 1.4)], 12, "black", at=(x, 3.8, z), axis="x"))
        t.add(m.path_tube([(x, 156, -Z), (x, 160, -Z + 5), (x, 160, Z - 5), (x, 156, Z)], 1.4, "galv_dark", sides=6, up=(1, 0, 0)))
    for z in (-Z, Z):
        t.add(m.tube((-X, 157, z), (X, 157, z), 1.2, "galv_dark", segments=5))
    rnd = random.Random(3)
    for k in range(5):
        y = 14 + 28 * k
        t.add(m.move(m.rotate(m.frame(-X + 2.4, X - 2.4, -Z + 1.4, Z - 1.4, 0, 5, 1.2, "galv"), "x", -90), 0, y, 0), m.box(-X + 2, X - 2, y - .6, y + 1.4, -Z + 1, Z - 1, "galv"))
        if k == 2:                                            # a tray of rolls
            for i in range(5):
                for j in range(3):
                    r = 7.6
                    t.add(_scaled(m.lathe([(0, 0), (.78, 0), (1, .28), (.88, .62), (.45, .86), (0, .92)], 10, "bread", exact=True, colours=["cream", "bread", "bread", "ochre", "ochre"], tone=rnd.uniform(-.04, .05)), r, (-31 + 15.4 * i, y + 1.3, -14 + 14 * j)))
        else:
            for i in range(5):
                brown = k in (1, 4)
                t.add(loaf(-31.6 + 15.8 * i, y + 1.3, rnd.uniform(-2, 2), 13.5, 14.5, 36, "ochre" if brown else "bread", "wood" if brown else "ochre", rnd.uniform(-2.5, 2.5), 1.4))
    return metres(t)


def _scaled(faces, k, at):
    for f in faces:
        f.pts = [(p[0] * k + at[0], p[1] * k + at[1], p[2] * k + at[2]) for p in f.pts]
    return faces


def raw_chop(turn, seed=1, k=1.0):
    """A raw chop lying flat: red meat, a rim of white fat, the bone."""
    rnd = random.Random(seed)
    lean = [(-4.2, -.6), (-3.0, -2.6), (-.4, -3.4), (2.4, -2.9), (4.2, -1.0), (4.0, 1.3), (2.2, 2.7), (-.2, 2.6), (-2.2, 1.3)]
    lean = [(a * k * rnd.uniform(.95, 1.06), b * k * rnd.uniform(.95, 1.06)) for a, b in lean]
    fat = [(a * 1.17, b * 1.17) for a, b in lean]
    inner = lean
    vein = [[(-1.6 * k, -1.6 * k), (.4 * k, -.9 * k), (2.2 * k, -.7 * k), (.4 * k, -.5 * k)], [(-.6 * k, 1.2 * k), (1.0 * k, .5 * k), (2.4 * k, .8 * k), (1.0 * k, .9 * k)]]
    art = dict(regions=[("seat", [inner])] + [("peach", [v]) for v in vein])
    out = m.prism(fat, 0, 1.7 * k, "cream", axis="y", bevel=.3 * k, paint_hi=art)
    out += m.tube((-6.6 * k, .85 * k, .3 * k), (-3.2 * k, .9 * k, .2 * k), .72 * k, "sign_white", segments=7)
    return m.rotate(out, "y", turn)


def raw_steak(turn, seed=1, k=1.0):
    rnd = random.Random(seed)
    line = [(-6.0, -.4), (-4.4, -2.6), (-1.0, -3.2), (2.6, -2.8), (5.4, -1.2), (6.0, 1.0), (4.0, 2.6), (.6, 3.0), (-3.0, 2.6), (-5.4, 1.4)]
    line = [(a * k * rnd.uniform(.94, 1.06), b * k * rnd.uniform(.94, 1.06)) for a, b in line]
    veins = []
    for i in range(5):
        a, b, q = rnd.uniform(-3.4, 3.2) * k, rnd.uniform(-1.5, 1.2) * k, rnd.uniform(-.5, .5)
        l = rnd.uniform(.9, 1.5) * k
        veins.append([(a - l, b - l * q), (a, b + .16 * k), (a + l, b + l * q), (a, b - .16 * k)])
    rim = [("cream", [[(line[i][0] * u, line[i][1] * u) for i, u in ((1, .80), (2, .80), (3, .80), (4, .82), (4, .64), (3, .58), (2, .58), (1, .62))]])]
    return m.rotate(m.prism(line, 0, 2.0 * k, "maroon", axis="y", bevel=.4 * k, tone=.20, paint_hi=dict(regions=rim + [("peach", [v]) for v in veins])), "y", turn)


def parsley(x, y, z0, z1, seed=1):
    """The green strip between two trays."""
    rnd, n = random.Random(seed), 11
    line = [(z0, y)] + [(z0 + (z1 - z0) * (i + .5 * (j == 1)) / n, y + (rnd.uniform(4.0, 5.6) if j == 1 else rnd.uniform(1.8, 2.6))) for i in range(n) for j in (0, 1)] + [(z1, y + 2), (z1, y)]
    return m.prism(line, x - .7, x + .7, "leaf", axis="x")


def butcher_counter():
    t = cm("shop_butcher_counter_a", 45, .35)
    X, D0, D1 = 100, -38, 38
    t.add(m.prism(m.rect(-X, 9, X, 62), D0 + 2, D1 - 4, "sign_white", axis="z", paint_lo=dict(regions=[(c, [m.rect(a, 14, a + 44, 56)]) for a, c in ((-94, "galv"), (-46, "galv"), (2, "galv"), (50, "galv"))])))
    t.add(m.box(-X + 3, X - 3, 0, 9.4, D0 + 6, D1 - 9, "charcoal"))
    for a in (-94, -46, 2, 50):                               # cold-room doors on the butcher's side
        t.add(m.path_tube([(a + 38, 28, D0 + 3), (a + 38, 29, D0 - 1), (a + 38, 43, D0 - 1), (a + 38, 44, D0 + 3)], .9, "charcoal", sides=6, up=(1, 0, 0)))
    n = 10                                                    # tiles to the front, a steel rail against trolleys
    for i in range(n):
        for j in range(2):
            a = -X + 2 * X * i / n
            t.add(m.box(a + .5, a + 2 * X / n - .5, 13 + 18.6 * j, 30.6 + 18.6 * j, D1 - 5, D1 - 1.9, ("sign_white", "maroon")[(i + j) % 2], bevel=.4 * ((i + j) % 2)))
    t.add(m.box(-X, X, 50.4, 58, D1 - 5, D1 - .2, "steel", bevel=.8))
    # the deck, tilted to the buyer, and the glass over it
    t.add(m.box(-X, X, 58.5, 64.5, D0 + 2, D1 - 1, "galv", bevel=.6))
    arc = [(36.0, 64), (36.2, 78), (34.4, 92), (30.0, 104), (22.5, 113), (12.0, 118.4)]

    def curve(u, v):
        k = min(len(arc) - 2, int(v * (len(arc) - 1)))
        q = v * (len(arc) - 1) - k
        z, y = (a + (b - a) * q for a, b in zip(arc[k], arc[k + 1]))
        return (-X + 3 + (2 * X - 6) * u, y, z)
    t.add(glass(sheet(curve, 1, 10, .8, "glass")))
    for s in (-1, 1):
        t.add(glass(m.prism([(-20, 64)] + arc + [(-20, 118.4)], *sorted((s * (X - 1.6), s * (X - 2.6))), "glass", axis="x")))
        t.add(m.path_tube([(s * (X - 2), y, z) for z, y in arc], 1.2, "steel", sides=6, up=(1, 0, 0)), m.box(*sorted((s * X, s * (X - 4))), 64, 120, -23, -19, "steel"))
    t.add(m.box(-X, X, 118, 121.4, -34, 15, "sign_white", bevel=1.0), m.tube((-X + 2, 65, 36), (X - 2, 65, 36), 1.4, "steel", segments=6))
    t.add(m.box(-X + 8, X - 8, 115, 118.4, -6, -1, "lamp_white", tone=.25))
    t.add(m.frame(-X + 7, 3, 68, 114.6, -22.9, -21.1, 2.4, "steel"), glass(m.box(-X + 6.5, 3.5, 67.5, 115, -22.4, -21.6, "glass")))   # one pane slid open
    t.add(m.box(-X, X, 63.8, 66.6, -25, -17.6, "steel"), m.box(-X, X, 116.4, 118.6, -25, -17.6, "steel"))
    # five trays of meat, a green strip between
    y, w = 64.3, 37.2
    for i in range(5):
        x = -76.8 + 38.4 * i
        t.add(m.move(m.rotate(m.frame(-w / 2 + 1.2, w / 2 - 1.2, -21.5, 21.5, 0, 4.6, 1.1, "steel"), "x", -90), x, y, 8.4), m.box(x - w / 2 + 1, x + w / 2 - 1, y - .2, y + 2.4, -13.6, 30.4, "sign_white"))
        if i:
            t.add(parsley(x - 19.2, y + .1, -12, 29, i))
    base, z = y + 2.3, 8.4
    pts = []
    for i in range(36):                                       # wors
        a = i / 35 * math.tau * 3.2
        r = 2.4 + 12.4 * i / 35
        pts.append((-76.8 + r * math.cos(a), base + 1.9, z + 1.15 * r * math.sin(a)))
    t.add(wors(pts, 1.95, "seat", 7, 3))
    for i in range(6):                                        # chops, one lapping over the next
        t.add(m.move(m.rotate(m.rotate(raw_chop(0, i, 1.7), "x", 14), "y", 90), -38.4 + (-8.5 if i % 2 else 8.5), base + 1.6, z - 13 + 12.5 * (i // 2)))
    t.add(m.move(mound(16.5, lambda a, b: 9.5 * max(0, 1 - (a * a + (b / 1.18) ** 2) / 275) ** .55, "seat", y=base - .4, rings=6, sides=18, rough=.85, smooth=False, squash=1.18, seed=5, colour=lambda i, k: ("seat", "red", "seat", "pink", "red")[(i * 7 + k * 3) % 5], tone=lambda i, k: -.03), 0, 0, z))
    for i in range(8):                                        # chicken: drumsticks and thighs
        leg = raw_leg(i)
        t.add(m.move(m.rotate(leg, "y", 90 + (180 if i % 2 else 0) + (i * 7) % 9), 38.4 + (6.5 if i % 2 else -6.5), base + 2.6 + (.2 if i % 2 else 0), z - 16 + 5.0 * i * .92))
    for i in range(6):                                        # steaks
        t.add(m.move(m.rotate(m.rotate(raw_steak(0, i, 1.45), "x", 16), "y", 4 * (i % 3) - 4), 76.8 + (-1.5 if i % 2 else 1.5), base + 1.3, z - 15.5 + 6.2 * i))
    # on top: the roll of wrapping paper, a board with a knife
    t.add(m.tube((-72, 127.4, -12), (-30, 127.4, -12), 5.0, "sand", segments=12), m.tube((-76, 127.4, -12), (-26, 127.4, -12), 1.2, "steel", segments=6))
    for x in (-75, -27):
        t.add(m.prism([(-16, 121), (-8, 121), (-10.6, 129), (-13.4, 129)], x - .8, x + .8, "charcoal", axis="x"))
    t.add(sheet(lambda u, v: (-71 + 40 * u, 122.6 + .2 * v, -12 + 5.2 + 17 * v) if v > .01 else (-71 + 40 * u, 123.2, -7), 1, 4, 1.6, "sand"))
    t.add(m.box(24, 66, 121.2, 124, -28, 2, "wood", bevel=.7), m.move(m.rotate(knife(30.0, "galv", "charcoal"), "y", 14), 30, 123.9, -12))
    return metres(t)


def raw_leg(seed):
    out = m.lathe([(0, -7.0), (2.8, -6.0), (4.1, -3.2), (3.8, .4), (2.1, 5.0), (1.5, 6.8), (0, 7.2)], 8, "peach", axis="z", exact=True, tone=(.04, -.02, .0)[seed % 3])
    return out + m.lathe([(0, 6.0), (1.3, 6.4), (1.6, 7.8), (.9, 8.8), (0, 9.0)], 6, "sign_white", axis="z", exact=True)


THINGS = {
    "shop_counter_grille_a": counter_grille, "shop_shelf_stocked_a": shelf_stocked, "shop_shelf_empty_a": shelf_empty, "shop_fridge_drinks_a": fridge_drinks,
    "shop_freezer_chest_a": freezer_chest, "shop_till_a": till, "shop_scale_a": scale, "shop_rack_sacks_a": rack_sacks, "shop_rack_bread_a": rack_bread,
    "shop_butcher_counter_a": butcher_counter,
}
