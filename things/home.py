"""Homes. From a corrugated-iron home to a farmhouse, all made with the same
care: clean, looked after, with the small things people add. Each one should be
known by its outline first and its colour second."""
import math

from kit import mesh as m
from things.common import corrugations, pot_plant


def _patch(x0, x1, y0, y1, sw, pitch=0.24):
    """A sheet of another colour screwed over a wall at z = 0, with its own ridges."""
    return m.strip([(s, h + 0.022) for s, h in corrugations(x0, x1, pitch, 0.036)], 0.03, y0, y1, sw, lambda s, h, y: (s, y, h))


def hang(faces, side, wall, along=0.0):
    """Pieces made for a front wall at z = 0 go onto any wall of a building. wall: where that wall stands; along: where
    the middle (x = 0) of the pieces comes, in x for the front and the back, in z for the sides."""
    if side != "front":
        m.rotate(faces, "y", {"back": 180, "left": 90, "right": -90}[side])
    return m.move(faces, along, 0, wall) if side in ("front", "back") else m.move(faces, wall, 0, along)


def sash(x0, y0, x1, y1, panes=2, curtain=None, frame="sign_white", sill="concrete", bars=0, up=1, net=None, glass=True, bar_sw="sign_white", f=0.055):
    """A whole window for a wall at z = 0: the dark room, straight curtains beside it (or a half net), frame and glass."""
    w, look = x1 - x0, []
    if curtain:
        k = 0.23 * w
        look = [(curtain, [m.rect(x0 + 0.02, y0 + 0.02, x0 + k, y1 - 0.02)]), (curtain, [m.rect(x1 - k, y0 + 0.02, x1 - 0.02, y1 - 0.02)])]
    if net:
        look = [(net, [m.rect(x0 + 0.02, y0 + 0.02, x1 - 0.02, y0 + 0.52 * (y1 - y0))])]
    out = m.prism(m.rect(x0 - 0.015, y0 - 0.015, x1 + 0.015, y1 + 0.015), -0.02, 0.022, "interior", axis="z", paint_hi=dict(regions=look))
    out += m.frame(x0, x1, y0, y1, -0.01, 0.09, f, frame)
    for i in range(1, panes):
        x = x0 + w * i / panes
        out += m.box(x - 0.022, x + 0.022, y0 - 0.01, y1 + 0.01, 0.0, 0.075, frame)
    for i in range(1, up):
        y = y0 + (y1 - y0) * i / up
        out += m.box(x0 - 0.01, x1 + 0.01, y - 0.018, y + 0.018, 0.0, 0.07, frame)
    if glass:
        out += m.box(x0, x1, y0, y1, 0.042, 0.054, "glass", mat="glass")
    if sill:
        out += m.box(x0 - 0.12, x1 + 0.12, y0 - f - 0.07, y0 - f + 0.005, -0.01, 0.13, sill)
    for i in range(bars):
        x = x0 + w * (i + 0.5) / bars
        out += m.bar((x, y0 - 0.03, 0.105), (x, y1 + 0.03, 0.105), 0.016, bar_sw)
    if bars:
        y = (y0 + y1) / 2
        out += m.bar((x0 - 0.03, y, 0.095), (x1 + 0.03, y, 0.095), 0.016, bar_sw)
    return out


def back_door(x=0.0, sw="wood", panel="wood_dark", w=0.82, h=2.03, step=0.12, frame="sign_white", lamp=True, gate=None):
    """A kitchen door for a back wall at z = 0: glass above, a panel below, a step, a lamp; gate = the colour of its bars."""
    a, b, top = x - w / 2, x + w / 2, step + h
    out = m.box(a - 0.07, b + 0.07, top, top + 0.07, -0.01, 0.085, frame) + m.box(a - 0.07, a, 0.0, top, -0.01, 0.085, frame) + m.box(b, b + 0.07, 0.0, top, -0.01, 0.085, frame)
    out += m.prism(m.rect(a - 0.01, step - 0.02, b + 0.01, top + 0.01), -0.02, 0.035, sw, axis="z",
                   paint_hi=dict(regions=[("interior", [m.rect(a + 0.12, step + 1.12, x - 0.03, top - 0.13)]), ("interior", [m.rect(x + 0.03, step + 1.12, b - 0.12, top - 0.13)])]))
    out += m.box(a + 0.12, b - 0.12, step + 0.14, step + 0.88, 0.025, 0.062, panel)
    out += m.box(b - 0.10, b - 0.04, step + 0.96, step + 1.06, 0.03, 0.09, "ochre")
    out += m.box(a - 0.16, b + 0.16, 0.0, step, -0.01, 0.52, "concrete")
    if lamp:
        out += m.box(x - 0.09, x + 0.09, top + 0.16, top + 0.30, -0.01, 0.12, "lamp_white")
    if gate:
        for i in range(5):
            q = a + 0.02 + (w - 0.04) * i / 4
            out += m.bar((q, step, 0.115), (q, top, 0.115), 0.016, gate)
        for y in (step + 0.06, step + 1.0, top - 0.05):
            out += m.box(a - 0.03, b + 0.03, y - 0.02, y + 0.02, 0.08, 0.105, gate)
    return out


def drain(x, out=0.24):
    """The small cemented bowl with a grating that waste and rain pipes end in."""
    return m.box(x - 0.17, x + 0.17, 0.0, 0.10, out - 0.21, out + 0.15, "concrete_dark") + m.box(x - 0.10, x + 0.10, 0.09, 0.125, out - 0.09, out + 0.09, "charcoal")


def downpipe(x, top, out=0.40, sw="sign_white", low=0.18, bowl=True):
    """A square rain pipe: from the gutter, `out` in front of the wall, back to the wall, down it and out at the foot."""
    path = [(x, top, out), (x, top - 0.10, out), (x, top - 0.12 - 0.7 * (out - 0.07), 0.075), (x, low + 0.16, 0.075), (x, low, 0.20)]
    path = path if out > 0.12 else path[2:] if out < 0 else [(x, top, 0.075)] + path[3:]
    pipe_ = m.path_tube(path, 0.058, sw, sides=4, smooth=False, up=(1, 0, 0))
    for y in (0.75, top - 0.75):
        pipe_ += m.box(x - 0.07, x + 0.07, y, y + 0.045, -0.01, 0.125, "galv_dark")
    return pipe_ + (drain(x) if bowl else [])


def waste(x, y=0.62, sw="concrete_dark", bowl=True):
    """The pipe of a sink or a bath: out through the wall and down into the drain."""
    return m.path_tube([(x, y, -0.02), (x, y, 0.09), (x, y - 0.05, 0.13), (x, 0.09, 0.17)], 0.045, sw, sides=4, smooth=False, up=(1, 0, 0)) + (drain(x) if bowl else [])


def vent(x, y, sw="concrete_dark"):
    """An air brick."""
    return m.box(x - 0.13, x + 0.13, y, y + 0.15, -0.01, 0.022, sw)


def gas_bottles(x, taps=1.75):
    """Two tall gas bottles on a slab against the wall, their hoses going in above them."""
    out = m.box(x - 0.46, x + 0.46, 0.0, 0.08, 0.02, 0.52, "concrete")
    shape = [(0.0, 0.0), (0.17, 0.0), (0.185, 0.05), (0.185, 1.02), (0.15, 1.15), (0.06, 1.20), (0.055, 1.32), (0.0, 1.32)]
    for s in (-1, 1):
        q = x + 0.205 * s
        out += m.lathe(shape, 10, "galv", at=(q, 0.075, 0.27), exact=True, colours=["galv"] * 5 + ["charcoal"] * 2)
        out += m.path_tube([(q, 1.37, 0.27), (q, 1.62, 0.20), (x + 0.05 * s, taps, 0.05)], 0.022, "orange", sides=4, up=(1, 0, 0))
    out += m.box(x - 0.13, x + 0.13, taps - 0.08, taps + 0.10, -0.01, 0.085, "galv_dark")
    return out + m.bar((x - 0.44, 0.92, 0.475), (x + 0.44, 0.92, 0.475), 0.014, "charcoal") + m.bar((x - 0.43, 0.92, -0.01), (x - 0.43, 0.92, 0.48), 0.014, "charcoal") + m.bar((x + 0.43, 0.92, -0.01), (x + 0.43, 0.92, 0.48), 0.014, "charcoal")


def bricks(x0, x1, y0, y1, keep=(), inside=None, share=0.17, lay=0.36, course=0.125, seed=7):
    """The look of face brick for little: a plain wall on which about every seventh brick is a shade lighter or darker,
    all on one bond with staggered joints, so that wall, gable and garage belong together. keep: openings (x0, y0, x1, y1)."""
    out, last = [], set()
    for r in range(int(math.ceil(y0 / course)), int(y1 / course) + 1):
        now = set()
        for i in range(int(x0 / lay) - 1, int(x1 / lay) + 2):
            a = i * lay + (lay / 2 if r % 2 else 0.0)
            q = (a + 0.012, r * course + 0.012, a + lay - 0.012, (r + 1) * course - 0.012)
            n = ((i + 91) * 7919 + r * 104729 + seed * 611953) * 48271 % 2147483647 % 1000 / 1000
            if n > share * 1.6 or i - 1 in now or i in last or i + (1 if r % 2 else -1) in last:
                continue
            now.add(i)
            if q[0] < x0 + 0.03 or q[2] > x1 - 0.03 or q[1] < y0 + 0.01 or q[3] > y1 - 0.02:
                continue
            if any(q[0] < c + 0.03 and q[2] > b - 0.03 and q[1] < e + 0.03 and q[3] > d - 0.03 for b, d, c, e in keep):
                continue
            if inside and not all(inside(q[k], q[p]) for k in (0, 2) for p in (1, 3)):
                continue
            out.append(("brick_light" if n < share * 0.95 else "brick_dark", [m.rect(*q)]))
        last = now
    return out


def _bush(x, z, r, seed, high=0.9):
    """A clipped shrub that stands on the ground, not in it."""
    out = m.blob((x, r, z), (r, r * high, r * 0.92), "leaf", subdiv=1, jitter=0.12, smooth=True, seed=seed, low_sw="leaf_dark")
    return m.move(out, 0, -min(p[1] for f in out for p in f.pts), 0)


def _gable(z, h, ridge, lift=0.03):
    """The outline of a gable that reaches up into the roof sheet: no daylight between the two."""
    return [(-z, h), (z, h), (z, h + lift), (0.0, ridge + lift), (-z, h + lift)]


def state_small():
    t = m.Thing("home_state_small_a", smooth_angle=45, ao_reach=0.55, ao_strength=0.34)
    X, Z, H, RIDGE = 3.1, 2.55, 2.50, 3.33
    ox = -X

    def plinth(width):
        return [("brick_light", [m.rect(0, 0, width, 0.30)])]

    front = plinth(2 * X) + [("wood_dark", [m.rect(-0.55 - ox, 0.0, 0.40 - ox, 2.12)])]
    paint = {"front": (front, ()), "left": (plinth(2 * Z), ()), "right": (plinth(2 * Z), ()),
             "back": (plinth(2 * X), ())}
    t.add(m.walls(-X, X, 0.0, H, -Z, Z, "peach", paint=paint, levels=(0.55, 2.2), skip=("bottom",)))
    t.add(m.painted_wall((-X, 0.0, -Z), (1, 0, 0), (0, 0, 1), 2 * X, 2 * Z, "concrete"))
    t.add(m.prism(_gable(Z, H, RIDGE), -X, X, "peach", axis="x"))

    # roof sheets front and back, ridge cap, barge boards
    slope = (RIDGE - H) / Z
    eave_y = RIDGE - (Z + 0.36) * slope
    for sign in (1, -1):
        t.add(_sheet(-X - 0.26, X + 0.26, (0.0, RIDGE + 0.035), (sign * (Z + 0.36), eave_y + 0.035), "galv"))
    cap = [(-0.20, RIDGE - 0.02), (0.0, RIDGE + 0.115), (0.20, RIDGE - 0.02)]
    t.add(m.strip(cap, 0.03, -X - 0.26, X + 0.26, "galv_dark", lambda s, h, k: (k, h, s)))
    barge = [(-Z - 0.36, eave_y + 0.07), (0.0, RIDGE + 0.10), (Z + 0.36, eave_y + 0.07)]
    for x in (-X - 0.29, X + 0.23):
        t.add(m.strip(barge, 0.17, x, x + 0.06, "wood_dark", lambda s, h, k: (k, h, s)))
    for z in (Z + 0.31, -Z - 0.36):
        t.add(m.box(-X - 0.27, X + 0.27, eave_y - 0.11, eave_y + 0.03, z, z + 0.05, "wood_dark"))

    # windows
    t.add(hang(sash(-2.45, 0.98, -1.05, 2.02, panes=3, curtain="sky") + sash(1.15, 1.20, 2.15, 2.02, curtain="yellow"), "front", Z))
    for side, x in (("left", X), ("right", -X)):
        t.add(hang(sash(-0.55, 1.15, 0.55, 2.0, curtain="cream") + vent(-1.2, 2.2) + vent(1.2, 2.2), side, x, -0.2))

    # front door with its frame, handle, lamp and step
    for x0, x1, y0, y1 in ((-0.63, 0.48, 2.12, 2.20), (-0.63, -0.55, 0.0, 2.12), (0.40, 0.48, 0.0, 2.12)):
        t.add(m.box(x0, x1, y0, y1, Z - 0.01, Z + 0.08, "sign_white"))
    t.add(m.box(-0.50, 0.35, 0.10, 2.07, Z - 0.01, Z + 0.04, "tank_rib", bevel=0.015))
    for y0, y1 in ((0.28, 0.92), (1.12, 1.86)):
        t.add(m.box(-0.37, 0.22, y0, y1, Z + 0.03, Z + 0.064, "tank_green", bevel=0.012))
    t.add(m.box(0.22, 0.30, 0.98, 1.08, Z + 0.04, Z + 0.09, "ochre"))
    t.add(m.box(-0.16, 0.01, 2.27, 2.40, Z - 0.01, Z + 0.12, "lamp_white", bevel=0.04))
    t.add(m.box(-0.75, 0.62, 0.0, 0.14, Z - 0.01, Z + 0.55, "concrete", bevel=0.025))

    # prepaid meter box, a tap on the wall with a bucket, a yard chair's worth of plants
    t.add(m.box(0.66, 0.94, 1.38, 1.76, Z - 0.01, Z + 0.11, "sign_white", bevel=0.02))
    t.add(m.box(0.72, 0.88, 1.60, 1.70, Z + 0.10, Z + 0.133, "charcoal"))
    t.add(m.box(0.73, 0.87, 1.45, 1.55, Z + 0.10, Z + 0.133, "galv_dark"))
    t.add(m.tube((2.40, 0.0, Z + 0.05), (2.40, 0.84, Z + 0.05), 0.022, "galv_dark", segments=5))
    t.add(m.path_tube([(2.40, 0.80, Z + 0.03), (2.40, 0.81, Z + 0.20), (2.40, 0.72, Z + 0.22)], 0.024, "ochre", sides=5), m.box(2.35, 2.45, 0.86, 0.885, Z + 0.09, Z + 0.13, "red"), m.box(2.39, 2.41, 0.82, 0.87, Z + 0.10, Z + 0.12, "ochre"))
    t.add(m.lathe([(0.0, 0.0), (0.14, 0.0), (0.18, 0.30), (0.0, 0.28)], 8, "teal", at=(2.40, 0, Z + 0.26)))
    t.add(pot_plant(-2.75, Z + 0.28, seed=2))
    t.add(pot_plant(-2.38, Z + 0.34, seed=9, pot="sky", r=0.12))
    t.add(pot_plant(0.95, Z + 0.30, seed=7, pot="yellow", r=0.12))

    # gutter, its pipe back to the wall and down into a drum that catches the rain
    x = X - 0.14
    t.add(m.box(-X - 0.26, X + 0.26, eave_y - 0.077, eave_y - 0.012, Z + 0.355, Z + 0.43, "galv_dark"))
    t.add(m.path_tube([(x, eave_y - 0.03, Z + 0.39), (x, eave_y - 0.16, Z + 0.39), (x, eave_y - 0.42, Z + 0.07), (x, 1.28, Z + 0.07), (x, 1.10, Z + 0.20), (x, 0.88, Z + 0.24)], 0.058, "galv_dark", sides=4, smooth=False, up=(1, 0, 0)))
    t.add(m.box(x - 0.07, x + 0.07, 1.55, 1.60, Z - 0.01, Z + 0.12, "galv"))
    drum = [(0.0, 0.0), (0.25, 0.0), (0.27, 0.22), (0.295, 0.25), (0.27, 0.28), (0.27, 0.62), (0.295, 0.65),
            (0.27, 0.68), (0.27, 0.90), (0.24, 0.90), (0.24, 0.80), (0.0, 0.80)]
    t.add(m.lathe(drum, 8, "blue", at=(x, 0, Z + 0.33), colours=["blue"] * 10 + ["glass"]))

    # behind: the kitchen door and window, the small high window of the bathroom, and the pipes into the drain
    back = back_door(-0.35) + sash(0.55, 1.12, 1.65, 2.02, net="sign_white") + sash(-2.35, 1.62, -1.75, 2.05, panes=1) + waste(1.10, 0.72) + waste(-2.05, 0.45) + vent(2.4, 2.2)
    t.add(hang(back, "back", -Z))
    return t.settle()


def _tiles(x0, x1, z_eave, y_eave, z_ridge, y_ridge, courses, back=False):
    """A tiled slope: every course sits proud of the one below it."""
    pts = []
    run = abs(z_eave - z_ridge)
    rise = y_ridge - y_eave
    for i in range(courses):
        a, b = run * i / courses, run * (i + 1) / courses
        pts.append((a + (0.012 if i else 0.0), y_eave + rise * a / run + 0.065))
        pts.append((b, y_eave + rise * b / run + 0.012))
    sign = -1 if back else 1
    faces = m.strip(pts, 0.07, x0, x1, "tile", lambda s, h, k: (k, h, z_eave - sign * s))
    m.recolour(faces, "tile_dark", lambda f, n, c: n[2] * sign > 0.6)
    return faces


def facebrick():
    t = m.Thing("home_facebrick_a", smooth_angle=45, ao_reach=0.6, ao_strength=0.34)
    X0, X1, Z, H = -4.6, 2.1, 2.9, 2.62         # the house
    GX1, GZ0, GZ1, GH = 5.3, -2.3, 2.55, 2.50   # the garage beside it
    W = X1 - X0
    ox = X0

    def wall(width, height, holes, extra=()):   # holes in wall coordinates; a dark foot and a soldier course over each
        out = [("brick_dark", [m.rect(0, 0, width, 0.25)])]
        over = [(a - 0.06, d + 0.06, c + 0.06, d + 0.26) for a, b, c, d in holes if b > 0.3 and d + 0.3 < height]
        out += [("brick_dark", [m.rect(*q)]) for q in over]
        return out + bricks(0, width, 0.25, height, list(holes) + over + list(extra))

    front = wall(W, H, [(-3.95 - ox, 0.92, -2.15 - ox, 2.12), (-0.05 - ox, 0.92, 1.35 - ox, 2.12)], [(-1.98 - ox, 0.0, -0.16 - ox, 2.62)])
    front += [("wood_dark", [m.rect(-1.57 - ox, 0.0, -0.57 - ox, 2.18)])]
    # seen from behind: the kitchen door, the kitchen window, a bathroom window high up, a bedroom window
    behind = [(X1 - 1.75, 1.10, X1 - 0.55, 2.05), (X1 + 2.00, 1.60, X1 + 2.55, 2.05), (X1 + 3.00, 0.95, X1 + 4.10, 2.05)]
    paint = {"front": (front, ()), "back": (wall(W, H, behind, [(1.90, 0.0, 3.00, 2.60), (3.00, 0.0, 3.95, 1.90)]), ()), "left": (wall(2 * Z, H, ()), ()),
             "right": (wall(2 * Z, H, [(Z + 0.3 - 0.7, 1.0, Z + 0.3 + 0.7, 2.05)]), ())}
    t.add(m.walls(X0, X1, 0.0, H, -Z, Z, "brick", paint=paint))

    ridge = H + 1.45
    slope = (ridge - H) / Z
    under = lambda z, y: y < ridge - abs(z) * slope - 0.03 and (abs(z) > 0.24 or not H + 0.40 < y + 0.06 < H + 0.86)
    end = dict(regions=bricks(-Z, Z, H, ridge, inside=under) + [("charcoal", [m.ngon(0.0, H + 0.60, 0.16, 8, 22.5)])])
    t.add(m.prism(_gable(Z, H, ridge, 0.04), X0, X1, "brick", axis="x", paint_lo=end, paint_hi=end))

    over = 0.45
    y_eave = H - over * slope + 0.04
    t.add(_tiles(X0 - 0.28, X1 + 0.28, Z + over, y_eave, 0.0, ridge + 0.04, 6))
    t.add(_tiles(X0 - 0.28, X1 + 0.28, -Z - over, y_eave, 0.0, ridge + 0.04, 6, back=True))
    t.add(m.tube((X0 - 0.255, ridge + 0.09, 0), (X1 + 0.255, ridge + 0.09, 0), 0.12, "tile_dark", segments=6,
                 smooth=False, phase=30))
    for z in (Z + over - 0.045, -Z - over - 0.025):
        t.add(m.box(X0 - 0.31, X1 + 0.31, y_eave - 0.13, y_eave + 0.03, z, z + 0.07, "sign_white"))
    barge = [(-Z - over, y_eave + 0.06), (0.0, ridge + 0.13), (Z + over, y_eave + 0.06)]
    for x in (X0 - 0.31, X1 + 0.25):
        t.add(m.strip(barge, 0.22, x, x + 0.06, "sign_white", lambda s, h, k: (k, h, s)))

    # chimney: brick like the house, a cap and a clay pot
    cx, cz = -3.40, -0.85
    side = dict(regions=bricks(-0.35, 0.35, H + 0.9, H + 1.83, share=0.3))
    t.add(m.move(m.prism(m.rect(-0.35, H + 0.55, 0.35, H + 1.85), cz - 0.30, cz + 0.30, "brick", axis="z", paint_lo=side, paint_hi=side), cx, 0, 0))
    t.add(m.box(cx - 0.42, cx + 0.42, H + 1.83, H + 1.97, cz - 0.37, cz + 0.37, "brick_dark"))
    t.add(m.lathe([(0.0, 0.0), (0.14, 0.0), (0.12, 0.24), (0.15, 0.27), (0.0, 0.27)], 8, "tile", at=(cx, H + 1.95, cz), exact=True))

    # windows with burglar bars
    t.add(hang(sash(-3.95, 0.92, -2.15, 2.12, panes=3, bars=5, curtain="cream") + sash(-0.05, 0.92, 1.35, 2.12, bars=4, curtain="cream"), "front", Z))
    t.add(hang(sash(-0.7, 1.0, 0.7, 2.05, bars=3, curtain="cream"), "right", X0, 0.3))

    # front door, security gate, little tiled canopy, step
    for x0, x1, y0, y1 in ((-1.65, -0.49, 2.18, 2.26), (-1.65, -1.57, 0.0, 2.18), (-0.57, -0.49, 0.0, 2.18)):
        t.add(m.box(x0, x1, y0, y1, Z - 0.01, Z + 0.08, "sign_white"))
    t.add(m.box(-1.53, -0.61, 0.08, 2.14, Z - 0.01, Z + 0.035, "wood"))
    for y0, y1 in ((0.28, 0.95), (1.12, 1.95)):
        t.add(m.box(-1.40, -0.74, y0, y1, Z + 0.025, Z + 0.058, "wood_dark"))
    for x in (-1.38, -1.07, -0.76):
        t.add(m.bar((x, 0.10, Z + 0.102), (x, 2.14, Z + 0.102), 0.017, "charcoal"))
    for y in (0.45, 1.05, 1.75):
        t.add(m.bar((-1.57, y, Z + 0.082), (-0.57, y, Z + 0.082), 0.022, "charcoal"))
    t.add(m.box(-0.74, -0.66, 1.00, 1.10, Z + 0.10, Z + 0.14, "ochre"))
    t.add(_tiles(-1.98, -0.16, Z + 0.72, 2.34, Z - 0.02, 2.58, 2))
    for x in (-1.90, -0.30):
        t.add(m.prism([(Z - 0.01, 1.98), (Z + 0.55, 2.34), (Z - 0.01, 2.44)], x - 0.04, x + 0.04, "sign_white", axis="x"))
    t.add(m.box(-1.95, -0.20, 0.0, 0.13, Z - 0.01, Z + 0.75, "concrete"))

    # garage with a panelled tip-up door and a flat roof behind a white board
    gw, gd = GX1 - X1, GZ1 - GZ0
    gpaint = bricks(0, gw, 0.0, GH, [(0.24, 0.0, gw - 0.24, 2.18)]) + [("charcoal", [m.rect(0.30, 0.0, gw - 0.30, 2.14)])]
    gside = wall(gd, GH, [(gd / 2 - 0.55, 1.35, gd / 2 + 0.55, 1.95)])
    gback = wall(gw, GH, (), [(0.75, 0.0, 1.85, 2.45)])
    t.add(m.walls(X1, GX1, 0.0, GH, GZ0, GZ1, "brick", paint={"front": (gpaint, ()), "left": (gside, ()), "back": (gback, ())}))
    door = [("galv", [m.rect(X1 + 0.40, y, GX1 - 0.40, y + 0.028)]) for y in (0.53, 1.03, 1.53)]
    t.add(m.prism(m.rect(X1 + 0.34, 0.02, GX1 - 0.34, 2.10), GZ1 - 0.01, GZ1 + 0.045, "sign_white", axis="z",
                  paint_hi=dict(regions=door)))
    t.add(m.box((X1 + GX1) / 2 - 0.10, (X1 + GX1) / 2 + 0.10, 0.82, 0.87, GZ1 + 0.035, GZ1 + 0.07, "charcoal"))
    t.add(m.box(X1, GX1 + 0.14, GH, GH + 0.20, GZ0 - 0.12, GZ1 + 0.16, "sign_white"))
    t.add(m.box(X1, GX1 + 0.06, GH + 0.19, GH + 0.23, GZ0 - 0.04, GZ1 + 0.08, "galv_dark"))
    t.add(hang(sash(-0.55, 1.35, 0.55, 1.95), "left", GX1, (GZ0 + GZ1) / 2))
    t.add(hang(back_door(0.0, "sign_white", "mortar", lamp=False) + downpipe(-1.20, GH + 0.05, 0.02), "back", GZ0, GX1 - 1.30))

    # the back of the house: kitchen, bathroom, bedroom, gas for the stove
    t.add(hang(back_door(0.35, "maroon", "tile_dark", gate="sign_white"), "back", -Z))
    t.add(hang(sash(-1.75, 1.10, -0.55, 2.05, net="sign_white", bars=4) + sash(2.00, 1.60, 2.55, 2.05, panes=1) + sash(3.00, 0.95, 4.10, 2.05, curtain="cream", bars=4), "back", -Z))
    t.add(hang(waste(-1.15, 0.70) + waste(2.27, 0.45) + gas_bottles(1.38) + downpipe(4.42, y_eave - 0.06, over), "back", -Z))

    # outside light, downpipe, plants
    t.add(m.box(1.72, 1.92, 1.98, 2.22, Z - 0.01, Z + 0.13, "lamp_white"))
    t.add(hang(downpipe(X0 + 0.16, y_eave - 0.06, over), "front", Z))
    for x, seed in ((-3.35, 3), (-2.7, 8), (0.65, 12)):
        t.add(_bush(x, Z + 0.40, 0.30, seed))
    return t.settle()


# ---------------------------------------------------------------- shared by the newer homes
def _sheet(a0, a1, start, end, sw, along="x", thickness=0.018, pitch=0.40, depth=0.042):
    """A corrugated roof sheet. The ridges run from the high edge `start` down to
    the low edge `end`, each given as (across, height). a0 to a1 is the width,
    measured along x (ridges run along z) or along z (ridges run along x)."""
    wave = corrugations(a0, a1, pitch, depth)

    def place(s, h, k):
        run = start[0] + (end[0] - start[0]) * k
        y = start[1] + (end[1] - start[1]) * k + h
        return (s, y, run) if along == "x" else (run, y, s)

    return m.strip(wave, thickness, 0.0, 1.0, sw, place)


def _door(x0, x1, y0, y1, z, sw, panel, frame="sign_white", knob="ochre"):
    """A front door with its frame, two panels and a handle, on a wall facing +z."""
    out = []
    for a, b, c, d in ((x0 - 0.08, x1 + 0.08, y1, y1 + 0.08), (x0 - 0.08, x0, y0, y1), (x1, x1 + 0.08, y0, y1)):
        out += m.box(a, b, c, d, z - 0.01, z + 0.08, frame)
    out += m.box(x0, x1, y0, y1, z - 0.01, z + 0.035, sw)
    w, h = x1 - x0, y1 - y0
    for low, high in ((0.12, 0.44), (0.54, 0.90)):
        out += m.box(x0 + 0.14 * w, x1 - 0.14 * w, y0 + low * h, y0 + high * h, z + 0.025, z + 0.062, panel)
    out += m.box(x1 - 0.13, x1 - 0.06, y0 + 0.48 * h, y0 + 0.53 * h, z + 0.04, z + 0.09, knob)
    return out


def _disc(x, y, z, r, n, sw, depth=0.05, phase=0.0):
    """A round plate facing +z."""
    return m.prism(m.ngon(x, y, r, n, phase), z, z + depth, sw, axis="z")


def _dish(x, y, z, turn):
    """A plain television dish on a short arm, looking up and to the front."""
    face = m.lathe([(0.0, 0.0), (0.20, 0.015), (0.33, 0.085), (0.30, 0.10), (0.0, 0.05)], 10, "sign_white",
                   axis="z", smooth=False)
    face += m.bar((0.0, -0.26, 0.09), (0.0, -0.02, 0.34), 0.016, "galv_dark")
    face += m.box(-0.04, 0.04, -0.06, 0.02, 0.32, 0.40, "charcoal")
    m.rotate(face, "x", -24)
    m.rotate(face, "y", turn)
    m.move(face, x, y, z)
    return face + m.tube((x - 0.30, y - 0.34, z - 0.04), (x, y - 0.03, z + 0.01), 0.028, "galv_dark", segments=4)


# ---------------------------------------------------------------- the state house, a few years on
def state_extended():
    """The same small state-built house after its owner has been at it: painted,
    a front room with its own gable, a covered stoep and a television dish."""
    t = m.Thing("home_state_extended_a", smooth_angle=45, ao_reach=0.55, ao_strength=0.34)
    X, Z, H, RIDGE = 3.1, 2.55, 2.50, 3.33
    EX, EZ, ER = 0.20, 4.70, 3.30          # front room: right edge, front face, ridge
    ox = -X

    def plinth(width):
        return [("navy", [m.rect(0, 0, width, 0.42)])]

    front = plinth(2 * X) + [("wood_dark", [m.rect(0.55 - ox, 0.0, 1.45 - ox, 2.05)])]
    paint = {"front": (front, ()), "left": (plinth(2 * Z), ()), "right": (plinth(2 * Z), ()),
             "back": (plinth(2 * X), ())}
    t.add(m.walls(-X, X, 0.0, H, -Z, Z, "sky", paint=paint, levels=(0.62, 2.2)))
    t.add(m.prism(_gable(Z, H, RIDGE), -X, X, "sky", axis="x"))

    # the front room, whose gable looks at the street
    width = EX + X
    paint = {"front": (plinth(width), ()), "left": (plinth(EZ - Z), ()), "right": (plinth(EZ - Z), ())}
    t.add(m.walls(-X, EX, 0.0, H, Z, EZ, "sky", paint=paint, levels=(0.62, 2.2)))
    mid = (EX - X) / 2
    air = dict(regions=[("sign_white", [m.ngon(mid, H + 0.34, 0.17, 8, 22.5)]), ("charcoal", [m.rect(mid - 0.09, H + 0.31, mid + 0.09, H + 0.37)])][:1])
    t.add(m.prism([(-X, H), (EX, H), (EX, H + 0.03), (mid, ER + 0.03), (-X, H + 0.03)], 0.9, EZ, "sky", axis="z", paint_hi=air))

    # roofs: the owner has painted the iron. The new roof runs into the old one and stops there, along the valley
    slope = (RIDGE - H) / Z
    over = 0.34
    eave_y = RIDGE - (Z + over) * slope
    pitch = (ER - H) / (width / 2)
    half = width / 2 + 0.22
    for sign in (1, -1):
        t.add(_sheet(-X - 0.24, X + 0.24, (0.0, RIDGE + 0.035), (sign * (Z + over), eave_y + 0.035), "maroon",
                     pitch=0.56))

        def new(s, h, k):
            old = RIDGE + 0.035 - s * slope - 0.03 if s < Z + over + 0.02 else 0.0
            run = min(half, max(0.02, (ER + 0.04 - old) / pitch)) * k
            return (mid + sign * run, ER + 0.04 - run * pitch + h, s)

        t.add(m.strip(corrugations(0.10, EZ + 0.24, 0.52, 0.042), 0.018, 0.0, 1.0, "maroon", new))
    cap = [(-0.20, RIDGE - 0.02), (0.0, RIDGE + 0.115), (0.20, RIDGE - 0.02)]
    t.add(m.strip(cap, 0.03, -X - 0.30, X + 0.30, "tile_dark", lambda s, h, k: (k, h, s)))
    small = [(mid - 0.18, ER - 0.01), (mid, ER + 0.11), (mid + 0.18, ER - 0.01)]
    t.add(m.strip(small, 0.03, 0.10, EZ + 0.245, "tile_dark", lambda s, h, k: (s, h, k)))
    barge = [(-Z - over - 0.03, eave_y + 0.06), (0.0, RIDGE + 0.10), (Z + over + 0.03, eave_y + 0.06)]
    for x in (-X - 0.27, X + 0.21):
        t.add(m.strip(barge, 0.18, x, x + 0.06, "sign_white", lambda s, h, k: (k, h, s)))
    low = ER + 0.04 - (half + 0.03) * pitch
    face = [(mid - half - 0.03, low + 0.03), (mid, ER + 0.12), (mid + half + 0.03, low + 0.03)]
    t.add(m.strip(face, 0.19, EZ + 0.21, EZ + 0.27, "sign_white", lambda s, h, k: (s, h, k)))
    # white boards under every eave
    t.add(m.box(EX + 0.26, X + 0.24, eave_y - 0.11, eave_y + 0.03, Z + over - 0.06, Z + over - 0.005, "sign_white"))
    t.add(m.box(-X - 0.25, X + 0.25, eave_y - 0.11, eave_y + 0.03, -Z - over + 0.005, -Z - over + 0.06, "sign_white"))
    for x, z0 in ((mid - half, Z + over - 0.10), (mid + half - 0.05, Z + over - 0.06)):
        t.add(m.box(x, x + 0.05, low - 0.09, low + 0.03, z0, EZ + 0.22, "sign_white"))

    # windows, the big one in the front room barred
    t.add(hang(sash(-2.40, 0.90, -0.50, 2.08, panes=3, bars=5, curtain="cream"), "front", EZ), hang(sash(1.75, 0.95, 2.80, 2.02, curtain="yellow"), "front", Z))
    t.add(hang(sash(-0.55, 1.10, 0.55, 1.98, curtain="yellow") + vent(1.5, 2.2), "right", -X, -0.6), hang(sash(-0.55, 1.10, 0.55, 1.98, curtain="cream") + vent(1.5, 2.2), "left", X, -0.3))
    t.add(hang(sash(-0.45, 1.10, 0.45, 1.98, curtain="cream"), "right", -X, 3.75))

    # covered stoep and the front door under it
    t.add(m.box(EX - 0.01, X, 0.0, 0.16, Z - 0.01, 4.30, "concrete", bevel=0.025))
    t.add(m.box(0.50, 1.55, 0.0, 0.08, 4.28, 4.62, "concrete_dark", bevel=0.02))
    t.add(_door(0.55, 1.45, 0.16, 2.02, Z, "wood", "wood_dark"))
    t.add(_sheet(EX - 0.02, X + 0.20, (Z - 0.02, 2.36), (4.22, 2.19), "maroon", pitch=0.56))
    t.add(m.box(EX - 0.02, X + 0.16, 2.07, 2.19, 4.06, 4.15, "sign_white"), m.box(EX - 0.02, X + 0.21, 2.16, 2.24, 4.19, 4.24, "sign_white"))
    for x in (EX + 0.20, X - 0.10):
        t.add(m.box(x - 0.055, x + 0.055, 0.14, 2.12, 4.05, 4.16, "sign_white", bevel=0.012))

    t.add(_dish(X + 0.28, 2.32, 1.55, 8), m.box(X - 0.01, X + 0.04, 1.86, 2.10, 1.40, 1.62, "galv"))
    t.add(pot_plant(2.60, Z + 0.45, seed=4, pot="yellow", r=0.16))
    for x, seed in ((-2.75, 6),):
        t.add(pot_plant(x, EZ + 0.26, seed=seed, pot="sign_white", r=0.15))

    # behind: kitchen door and window, bathroom window, pipes, and the gutter's own pipe
    back = back_door(-0.95, "maroon", "tile_dark", gate="sign_white") + sash(0.05, 1.12, 1.15, 2.0, net="sign_white") + sash(1.90, 1.62, 2.45, 2.02, panes=1) + waste(0.60, 0.72) + waste(2.17, 0.45) + vent(-2.4, 2.2)
    back += downpipe(-2.75, eave_y - 0.06, over - 0.02) + m.box(-X - 0.24, X + 0.24, eave_y - 0.09, eave_y - 0.01, over - 0.01, over + 0.07, "galv_dark")
    t.add(hang(back, "back", -Z))
    return t.settle()


# ---------------------------------------------------------------- a room behind the house
def room_backyard():
    """One plastered room with a lean-to roof, a washing line and a basin."""
    t = m.Thing("home_room_backyard_a", smooth_angle=45, ao_reach=0.55, ao_strength=0.34)
    X, Z, H0, H1 = 1.8, 1.5, 2.20, 2.55

    def plinth(width):
        return [("tile_dark", [m.rect(0, 0, width, 0.30)])]

    paint = {"front": (plinth(2 * X), ()), "left": (plinth(2 * Z), ()), "right": (plinth(2 * Z), ()),
             "back": (plinth(2 * X), ())}
    t.add(m.walls(-X, X, 0.0, H0, -Z, Z, "ochre", paint=paint, levels=(0.55,)))
    t.add(m.prism([(-Z, H0), (Z, H0), (Z, H1 + 0.03), (-Z, H0 + 0.03)], -X, X, "ochre", axis="x"))

    rise = (H1 - H0) / (2 * Z)
    front_z, back_z = Z + 0.34, -Z - 0.20
    high, low = H1 + 0.34 * rise + 0.035, H0 - 0.20 * rise + 0.035
    t.add(_sheet(-X - 0.18, X + 0.18, (front_z, high), (back_z, low), "galv", pitch=0.36))
    t.add(m.box(-X - 0.22, X + 0.22, high - 0.14, high + 0.002, front_z - 0.07, front_z + 0.035, "sign_white"))
    for x in (-X - 0.22, X + 0.17):                             # boards along both ends of the roof
        t.add(m.prism([(back_z, low - 0.12), (front_z - 0.05, high - 0.13), (front_z - 0.05, high + 0.05), (back_z, low + 0.05)], x, x + 0.05, "sign_white", axis="x"))

    t.add(_door(-1.35, -0.45, 0.0, 2.04, Z, "blue", "navy"))
    t.add(hang(sash(0.20, 1.02, 1.42, 1.98, bars=4, curtain="pink"), "front", Z))
    t.add(m.box(-1.55, -0.25, 0.0, 0.11, Z - 0.01, Z + 0.55, "concrete", bevel=0.025))
    t.add(m.box(-0.20, -0.02, 1.66, 1.82, Z - 0.01, Z + 0.10, "lamp_white", bevel=0.03))
    t.add(hang(sash(-0.45, 1.10, 0.45, 1.90, curtain="pink"), "right", -X, -0.2))

    # behind: the high window of the shower corner, its pipe, a gutter with a pipe into a blue drum
    back = sash(0.35, 1.52, 1.05, 1.94) + waste(0.70, 0.40) + vent(-0.6, 1.80) + vent(-0.6, 0.45)
    back += m.box(-X - 0.18, X + 0.18, low - 0.12, low - 0.03, 0.18, 0.28, "galv_dark") + downpipe(-1.45, low - 0.08, 0.23, "galv_dark", low=0.95, bowl=False)
    back += m.lathe([(0.0, 0.0), (0.22, 0.0), (0.235, 0.22), (0.255, 0.25), (0.235, 0.28), (0.235, 0.62), (0.255, 0.65), (0.235, 0.68), (0.235, 0.88), (0.205, 0.88), (0.205, 0.78), (0.0, 0.78)], 8, "teal", at=(-1.45, 0, 0.27), colours=["teal"] * 10 + ["glass"])
    t.add(hang(back, "back", -Z))

    # the side with the washing line: a tap over a drain, an outside plug with its pipe, an air brick
    side = m.tube((0.95, 0.0, 0.05), (0.95, 0.90, 0.05), 0.022, "galv_dark", segments=5) + m.path_tube([(0.95, 0.86, 0.03), (0.95, 0.87, 0.19), (0.95, 0.78, 0.21)], 0.024, "ochre", sides=5) + drain(0.95)
    side += m.box(0.90, 1.00, 0.91, 0.935, 0.09, 0.13, "red") + m.box(0.94, 0.96, 0.87, 0.92, 0.10, 0.12, "ochre")
    side += m.box(0.02, 0.26, 1.24, 1.42, -0.01, 0.09, "sign_white") + m.box(0.05, 0.23, 1.28, 1.38, 0.08, 0.115, "mortar") + m.box(0.12, 0.16, 1.41, 2.28, -0.01, 0.045, "sign_white") + vent(-0.2, 1.96) + vent(0.55, 1.96)
    t.add(hang(side, "left", X))

    # washing line from the wall to a pole
    px, lz = X + 1.55, 0.75
    t.add(m.tube((px, 0.0, lz), (px, 2.14, lz), 0.055, "wood", segments=6))
    t.add(m.bar((X - 0.01, 2.02, lz), (px, 2.07, lz), 0.014, "charcoal"))
    for x, w, drop, sw in ((X + 0.14, 0.52, 0.80, "sign_red"), (X + 0.74, 0.30, 0.55, "sign_white"),
                           (X + 1.10, 0.33, 0.95, "teal")):
        top = 2.02 + 0.05 * (x - X) / 1.55
        t.add(m.box(x, x + w, top - drop, top + 0.012, lz - 0.035, lz + 0.035, sw))
        for q in (x + 0.05, x + w - 0.09):                      # pegs
            t.add(m.box(q, q + 0.035, top - 0.05, top + 0.06, lz - 0.05, lz + 0.05, "wood"))
    basin = [(0.0, 0.0), (0.26, 0.0), (0.36, 0.24), (0.33, 0.26), (0.25, 0.07), (0.0, 0.07)]
    t.add(m.lathe(basin, 10, "galv", at=(X + 0.75, 0, Z - 0.05)))
    t.add(pot_plant(1.55, Z + 0.28, seed=5, pot="sign_white", r=0.14))
    return t.settle()


# ---------------------------------------------------------------- corrugated iron, looked after
def _ribs(face, edge, spots, top, keep=(), depth=0.032, sw="teal", tone=0.0, wide=0.055):
    """Raised ridges on a wall of iron sheets. face: "front", "back", "right" or
    "left"; edge is where the wall stands; spots are places along the wall; top(s)
    the height there; keep are openings (s0, y0, s1, y1) the ridges stop at."""
    out = []
    for s in spots:
        spans = [(0.02, top(s) - 0.05)]
        for a, b, c, d in keep:
            if a - 0.09 < s < c + 0.09:
                cut = []
                for low, high in spans:
                    if b - 0.07 > low:
                        cut.append((low, min(high, b - 0.07)))
                    if d + 0.11 < high:
                        cut.append((max(low, d + 0.11), high))
                spans = cut
        for low, high in spans:
            if high - low < 0.08:
                continue
            if face in ("front", "back"):
                way = 1 if face == "front" else -1
                poly = [(s - wide, edge - way * 0.004), (s + wide, edge - way * 0.004), (s, edge + way * depth)]
            else:
                way = 1 if face == "right" else -1
                poly = [(edge - way * 0.004, s - wide), (edge - way * 0.004, s + wide), (edge + way * depth, s)]
            out += m.prism(poly, low, high, sw, axis="y", tone=tone)
    return out


def iron_neat():
    """A tidy home of painted iron sheets: gable to the street, a lean-to room,
    white window frames, a bright door and flowers in painted tins."""
    t = m.Thing("home_iron_a", smooth_angle=45, ao_reach=0.55, ao_strength=0.32)
    W, D, H, R = 2.30, 2.40, 2.25, 2.95
    LX, LF, LH0, LH1 = 4.05, 1.40, 2.20, 2.02     # lean-to: outer wall, front, inner and outer height

    t.add(m.prism([(-W, 0.0), (W, 0.0), (W, H + 0.03), (0.0, R + 0.03), (-W, H + 0.03)], -D, D, "teal", axis="z"))

    def gable(x):
        return H + (R - H) * (1 - abs(x) / W)

    deep = dict(depth=0.045, tone=0.06, wide=0.06)
    front_holes = [(-1.85, 0.95, -0.95, 1.80), (0.95, 0.95, 1.85, 1.80), (-0.55, 0.0, 0.55, 2.02),
                   (-0.22, 2.22, 0.22, 2.50)]
    t.add(_ribs("front", D, [-2.12 + 0.265 * i for i in range(17)], gable, front_holes, **deep))
    # behind and on the far side: windows, the kitchen door, sheets of other colours where one was replaced (world x, z)
    t.add(_ribs("back", -D, [-2.12 + 0.265 * i for i in range(17)], gable, [(0.55, 0.0, 1.65, 2.25), (-0.95, 1.0, 0.05, 1.8), (-2.18, 0.0, -1.42, 2.35)], **deep))
    sides = [-2.20 + 0.275 * i for i in range(17)]
    t.add(_ribs("left", -W, sides, lambda s: H, [(-0.45, 1.05, 0.45, 1.8), (1.15, 0.0, 1.95, 2.3)], **deep))

    # the lean-to room beside it
    t.add(m.walls(W, LX, 0.0, LH1, -D, LF, "teal"))
    t.add(m.prism([(W - 0.01, LH1), (LX, LH1), (LX, LH1 + 0.02), (W - 0.01, LH0 + 0.02)], -D, LF, "teal", axis="z"))
    t.add(_ribs("front", LF, [2.46 + 0.29 * i for i in range(6)], lambda x: LH1, [(2.75, 1.0, 3.60, 1.75)], **deep))
    t.add(_ribs("back", -D, [2.46 + 0.29 * i for i in range(6)], lambda x: LH1, [(2.85, 1.25, 3.55, 1.72)], **deep))
    t.add(_ribs("right", LX, [-2.25 + 0.275 * i for i in range(13)], lambda s: LH1, [(-1.75, 1.05, -0.85, 1.72), (0.05, 0.0, 0.85, 2.2)], **deep))

    # roofs
    over = 0.24
    eave = H - over * (R - H) / W
    for sign in (1, -1):
        t.add(_sheet(-D - 0.22, D + 0.30, (0.0, R + 0.045), (sign * (W + over), eave + 0.045), "galv", along="z",
                     pitch=0.50))
    cap = [(-0.20, R + 0.02), (0.0, R + 0.135), (0.20, R + 0.02)]
    t.add(m.strip(cap, 0.03, -D - 0.22, D + 0.30, "galv_dark", lambda s, h, k: (s, h, k)))
    fall = (LH0 - LH1) / (LX - W)
    t.add(_sheet(-D - 0.14, LF + 0.22, (W - 0.02, LH0 + 0.02), (LX + 0.16, LH1 + 0.02 - 0.16 * fall), "galv",
                 along="z", pitch=0.50))
    face = [(-W - over - 0.02, eave + 0.07), (0.0, R + 0.13), (W + over + 0.02, eave + 0.07)]
    for z in (D + 0.26, -D - 0.24):
        t.add(m.strip(face, 0.18, z, z + 0.06, "sign_white", lambda s, h, k: (s, h, k)))
    for x in (-1.6, 0.9, 1.7):                              # stones that keep the sheets down in the wind
        y = R + 0.045 - abs(x) * (R - H) / W
        t.add(m.blob((x, y + 0.09, -0.9 + x * 0.35), (0.15, 0.10, 0.13), "concrete_dark", subdiv=1, jitter=0.10, seed=int(x * 10) + 40))

    # door, windows, vent
    t.add(_door(-0.45, 0.45, 0.04, 2.00, D, "yellow", "ochre", knob="charcoal"))
    t.add(hang(sash(-1.85, 0.95, -0.95, 1.80, curtain="yellow") + sash(0.95, 0.95, 1.85, 1.80, curtain="pink"), "front", D))
    t.add(hang(sash(2.75, 1.00, 3.60, 1.75, curtain="yellow"), "front", LF))
    t.add(m.box(-0.20, 0.20, 2.27, 2.47, D - 0.01, D + 0.06, "sign_white", bevel=0.02))
    t.add(m.box(-0.13, 0.13, 2.32, 2.42, D + 0.05, D + 0.085, "charcoal"))
    t.add(hang(sash(-0.45, 1.05, 0.45, 1.75, curtain="pink") + _patch(1.17, 1.93, 0.05, 2.18, "sky"), "right", -W))
    t.add(hang(sash(-0.45, 1.05, 0.45, 1.72, curtain="yellow") + _patch(-2.10, -1.40, 0.05, 1.98, "galv"), "left", LX, -1.30))
    t.add(hang(back_door(-1.10, "sign_white", "mortar", step=0.08, h=1.98, lamp=False) + sash(-0.05, 1.02, 0.95, 1.78, net="sign_white") + _patch(1.44, 2.16, 0.05, 2.30, "sky") + sash(-3.52, 1.28, -2.88, 1.70, panes=1) + waste(0.45, 0.60), "back", -D))

    # a paved step, a bench and a row of painted tins with flowers
    t.add(m.box(-0.85, 0.85, 0.0, 0.07, D - 0.01, D + 0.85, "brick_light", bevel=0.02))
    t.add(m.box(1.00, 1.95, 0.42, 0.49, D + 0.14, D + 0.50, "wood", bevel=0.015))
    for x in (1.08, 1.87):
        t.add(m.box(x - 0.04, x + 0.04, 0.0, 0.43, D + 0.18, D + 0.46, "wood_dark"))
    for x, sw, flower, seed in ((-1.85, "sign_red", "pink", 2), (-1.45, "sign_white", "yellow", 7),
                                (2.60, "blue", "orange", 4)):
        z = D + 0.34 if x < 2 else LF + 0.32
        t.add(m.lathe([(0.0, 0.0), (0.11, 0.0), (0.135, 0.25), (0.0, 0.24)], 8, sw, at=(x, 0, z)))
        t.add(m.blob((x, 0.33, z), (0.15, 0.11, 0.15), "leaf", subdiv=1, jitter=0.12, smooth=True, seed=seed, low_sw="leaf_dark"))
        t.add(m.blob((x + 0.02, 0.45, z + 0.02), (0.07, 0.06, 0.07), flower, subdiv=1, jitter=0.1, smooth=True, seed=seed + 1))
    return t.settle()


# ---------------------------------------------------------------- a modern plastered house
def _aloe(x, y, z, seed, size=0.40, leaves=8):
    """A low aloe: a rosette of fat pointed leaves and two flower spikes."""
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(leaves):
        a = math.radians(360 * i / leaves + rnd.uniform(-10, 10))
        up = 0.95 if i % 2 else 0.45
        tip = (x + math.sin(a) * size, y + size * up, z + math.cos(a) * size * 0.8)
        out += m.tube((x + math.sin(a) * 0.03, y, z + math.cos(a) * 0.03), tip, 0.060, "leaf" if i % 2 else "leaf_dark",
                      segments=3, r1=0.006, smooth=False)
    for dx, h in ((-0.06, 0.78), (0.08, 0.92)):
        out += m.tube((x + dx * 0.4, y, z), (x + dx, y + h * 0.62, z), 0.012, "leaf_dark", segments=3, smooth=False)
        out += m.lathe([(0.0, 0.0), (0.050, 0.06), (0.036, h * 0.30), (0.0, h * 0.42)], 5, "orange",
                       at=(x + dx, y + h * 0.58, z), smooth=False)
    return out


def modern_flat():
    """Flat roofs, a tall dark entrance, wide glass doors and a double garage; behind, a covered patio with a built-in braai."""
    t = m.Thing("home_modern_flat_a", smooth_angle=45, ao_reach=0.7, ao_strength=0.32)
    X0, Z, H = -7.1, 3.3, 3.20                    # the living side
    TX0, TX1, TZ, TH = -1.55, 1.10, 3.75, 3.75    # the tall entrance
    GX1, GZ0, GZ1, GH = 7.1, -3.1, 2.75, 2.80     # the double garage
    PX, PZ = -5.15, -1.35                         # the patio cut out of the back: its far side and its inner wall

    foot = lambda *widths: {side: ([("mortar", [m.rect(0, 0, w, 0.32)])], ()) for side, w in zip(("front", "back", "left", "right"), widths)}
    t.add(m.walls(X0, TX0, 0.0, H, PZ, Z, "white", paint=foot(TX0 - X0, TX0 - X0, Z - PZ, Z - PZ), top_sw="concrete_dark"))
    t.add(m.walls(X0, PX, 0.0, H, -Z, PZ, "white", paint=foot(PX - X0, PX - X0, PZ + Z, PZ + Z), top_sw="concrete_dark"))
    t.add(m.box(PX - 0.01, TX0 + 0.01, H - 0.20, H - 0.02, -Z, PZ + 0.01, "sign_white"), m.box(PX, TX0, H - 0.005, H + 0.012, -Z + 0.1, PZ + 0.03, "concrete_dark"))
    t.add(m.walls(TX0, TX1, 0.0, TH, -0.4, TZ, "charcoal"))
    t.add(m.walls(TX0, TX1, 0.0, H, -Z, -0.4, "white", paint=foot(TX1 - TX0, TX1 - TX0, Z - 0.4, Z - 0.4), top_sw="concrete_dark"))
    t.add(m.walls(TX1, GX1, 0.0, GH, GZ0, GZ1, "white", paint=foot(GX1 - TX1, GX1 - TX1, GZ1 - GZ0, GZ1 - GZ0), top_sw="concrete_dark"))

    # crisp edges round the flat roofs
    for x0, x1, z0, z1, y in ((X0, TX0, -Z, Z, H), (TX0, TX1, -0.4, TZ, TH), (TX1, GX1, GZ0, GZ1, GH), (TX0 + 0.24, TX1 - 0.24, -Z, -0.56, H)):
        for a, b, c, d in ((x0 - 0.08, x1 + 0.08, z1 - 0.14, z1 + 0.08), (x0 - 0.08, x1 + 0.08, z0 - 0.08, z0 + 0.14),
                           (x0 - 0.08, x0 + 0.14, z0 + 0.14, z1 - 0.14), (x1 - 0.14, x1 + 0.08, z0 + 0.14, z1 - 0.14)):
            t.add(m.box(a, b, y, y + 0.12, c, d, "charcoal"))

    # sliding glass doors the width of the lounge, under a thin shade
    t.add(hang(sash(-6.45, 0.12, -2.35, 2.55, panes=4, curtain="cream", frame="charcoal", sill=None, f=0.09), "front", Z))
    t.add(m.box(-6.90, -1.90, 2.80, 2.92, Z - 0.02, Z + 0.85, "sign_white"))
    t.add(m.box(-6.75, -2.05, 0.0, 0.085, Z - 0.02, Z + 0.95, "concrete", bevel=0.02))

    # entrance: a tall wooden door, a slot window, a canopy and timber slats
    t.add(m.box(-0.62, 0.62, 0.10, 2.62, TZ - 0.01, TZ + 0.05, "wood"))
    for y in (0.72, 1.34, 1.96):
        t.add(m.box(-0.57, 0.57, y, y + 0.035, TZ + 0.04, TZ + 0.072, "wood_dark"))
    t.add(m.box(0.36, 0.44, 0.85, 1.75, TZ + 0.05, TZ + 0.13, "galv"))
    t.add(m.box(-1.19, 1.19, 2.72, 2.90, TZ - 0.02, TZ + 0.75, "sign_white"))
    for x in (-1.40, -1.14, -0.88, 0.72, 0.93):
        t.add(m.box(x, x + 0.11, 0.0, 2.72, TZ - 0.01, TZ + 0.09, "wood"))
    t.add(m.box(-0.95, 0.95, 0.0, 0.14, TZ - 0.02, TZ + 0.85, "concrete", bevel=0.025))

    # double garage door and the paving in front of it
    door = [("wood_dark", [m.rect(1.72, y, 6.48, y + 0.035)]) for y in (0.42, 0.80, 1.18, 1.56, 1.94)]
    t.add(m.prism(m.rect(1.65, 0.05, 6.55, 2.35), GZ1 - 0.01, GZ1 + 0.05, "wood", axis="z",
                  paint_hi=dict(regions=door)))
    t.add(m.box(1.55, 1.65, 0.0, 2.45, GZ1 - 0.01, GZ1 + 0.09, "charcoal"))
    t.add(m.box(6.55, 6.65, 0.0, 2.45, GZ1 - 0.01, GZ1 + 0.09, "charcoal"))
    t.add(m.box(1.55, 6.65, 2.35, 2.45, GZ1 - 0.01, GZ1 + 0.09, "charcoal"))
    for i in range(4):
        z = GZ1 + 0.10 + i * 0.50
        t.add(m.box(1.55, 6.65, 0.0, 0.05, z, z + 0.46, "concrete", bevel=0.012))

    # windows on the side walls
    dark = dict(frame="charcoal")
    t.add(hang(sash(-0.90, 1.05, 0.90, 2.35, curtain="cream", **dark), "right", X0, 1.3), hang(sash(-0.55, 1.05, 0.55, 2.35, curtain="cream", **dark), "right", X0, -2.2))
    t.add(hang(sash(-0.60, 1.65, 0.60, 2.25, **dark), "left", GX1, 1.0), hang(sash(-0.60, 1.65, 0.60, 2.25, **dark), "left", GX1, -1.5))

    # the patio: glass doors into the lounge, a braai built against the kitchen wall, a table with two benches
    t.add(m.box(PX - 0.25, TX0 + 0.05, 0.0, 0.11, -Z - 0.45, PZ + 0.01, "concrete"))
    t.add(hang(sash(-1.62, 0.13, 1.62, 2.62, panes=4, curtain="cream", frame="charcoal", sill=None, f=0.09), "back", PZ, (PX + TX0) / 2))
    fire = m.box(-0.62, 0.62, 0.10, 1.00, -0.01, 0.70, "mortar") + m.box(-0.66, 0.66, 0.99, 1.06, -0.01, 0.76, "charcoal") + m.box(-0.50, 0.50, 1.05, 1.72, -0.01, 0.06, "black")
    for x0, x1 in ((-0.62, -0.48), (0.48, 0.62)):
        fire += m.box(x0, x1, 1.05, 1.72, -0.01, 0.68, "mortar")
    fire += m.box(-0.62, 0.62, 1.71, 2.02, -0.01, 0.70, "mortar") + m.box(-0.26, 0.26, 2.01, H - 0.19, -0.01, 0.46, "mortar") + m.box(-0.49, 0.49, 1.24, 1.27, 0.05, 0.64, "galv_dark") + m.box(-0.36, 0.36, 1.05, 1.13, 0.14, 0.54, "ember") + m.box(-0.42, 0.42, 0.16, 0.72, 0.68, 0.725, "wood_dark")
    t.add(hang(fire, "right", TX0, -2.35))
    t.add(m.box(-4.75, -3.05, 0.80, 0.86, -2.85, -2.05, "wood", bevel=0.012))
    for x in (-4.55, -3.25):
        t.add(m.box(x - 0.05, x + 0.05, 0.10, 0.81, -2.70, -2.20, "wood_dark"))
    for z in (-3.15, -1.75):
        t.add(m.box(-4.65, -3.15, 0.50, 0.55, z - 0.14, z + 0.14, "wood", bevel=0.012), *[m.box(x - 0.04, x + 0.04, 0.10, 0.51, z - 0.11, z + 0.11, "wood_dark") for x in (-4.45, -3.35)])

    # the rest of the back: bedroom, kitchen with its own door, garage, rain pipes from the roof edge
    t.add(hang(sash(-0.55, 1.05, 0.55, 2.35, curtain="cream", **dark), "back", -Z, (X0 + PX) / 2))
    t.add(hang(back_door(-0.52, "charcoal", "steel", frame="charcoal") + sash(0.28, 1.15, 1.28, 2.25, **dark) + waste(0.78, 0.72), "back", -Z))
    t.add(hang(back_door(1.55, "charcoal", "steel", frame="charcoal") + sash(-1.35, 1.65, 0.25, 2.25, panes=3, **dark) + downpipe(-2.70, GH + 0.05, 0.03, "charcoal"), "back", GZ0, (TX1 + GX1) / 2))
    t.add(hang(downpipe(-0.06, H + 0.05, 0.03, "charcoal"), "back", -Z, X0 + 0.20))

    # wall lamps and clipped shrubs
    for x in (-1.72, 1.24):
        z = Z if x < TX0 else GZ1
        t.add(m.box(x, x + 0.12, 1.75, 2.15, z - 0.01, z + 0.11, "lamp_white"))
    # aloes in flower in a long planter beside the garage, and one at the corner of the lounge
    t.add(m.box(-6.62, -3.90, 0.0, 0.36, Z + 1.06, Z + 1.50, "charcoal", bevel=0.03))
    for x, seed in ((-6.22, 1), (-5.26, 5), (-4.30, 3)):
        t.add(_aloe(x, 0.33, Z + 1.28, seed))
    for x, seed in ((-1.95, 8),):
        t.add(m.box(x - 0.22, x + 0.22, 0.0, 0.38, Z + 0.55, Z + 0.99, "charcoal", bevel=0.03))
        t.add(m.blob((x, 0.66, Z + 0.77), (0.28, 0.34, 0.28), "leaf", subdiv=1, jitter=0.06, seed=seed,
                     low_sw="leaf_dark"))
    return t.settle()


# ---------------------------------------------------------------- thatch
def _thatch(a0, a1, half, y_eave, y_ridge, thick=0.30, along="x", seed=5, wide=0.42):
    """A thatched roof as it really is: one thick soft coat of grass, combed down from the ridge, its eave cut off
    round. a0 to a1 along the ridge; half = how far the eave lies from it. The combing is a play of shades only."""
    import random
    rnd = random.Random(seed)
    rise = y_ridge - y_eave
    up = lambda k, h: (half * (1 - k), y_eave + rise * k + h)     # k: the way up the slope, h: above its underside
    front = [(half - 0.42, y_eave + rise * 0.42 / half - 0.02), (half - 0.10, y_eave - 0.05), (half + 0.03, y_eave - 0.02), (half + 0.09, y_eave + 0.10), (half + 0.03, y_eave + 0.24)]
    front += [up(0.10, thick + 0.02), up(0.45, thick - 0.01), up(0.85, thick), (0.16, y_ridge + thick - 0.02)]
    line = front + [(-z, y) for z, y in front[::-1]] + [(0.0, y_ridge - 0.10)]
    n, k0 = len(line), len(front)
    steps = max(4, int(round((a1 - a0) / wide)))
    cuts = [a0 + (a1 - a0) * (i + (rnd.uniform(-0.28, 0.28) if 0 < i < steps else 0)) / steps for i in range(steps + 1)]
    rows = []
    for i, a in enumerate(cuts):
        dip = rnd.uniform(-0.025, 0.02) if 0 < i < steps else 0.0
        row = [(z, y + (dip if y < y_eave + 0.35 else dip * 0.4)) for z, y in line]
        rows.append([(a, y, z) if along == "x" else (z, y, a) for z, y in row])
    part, faces, last = m.new_part(), [], 0.0
    for i in range(steps):
        tone = rnd.uniform(-0.055, 0.055)
        tone, last = (tone if abs(tone - last) > 0.03 else -last), tone
        for k in range(n):
            j = (k + 1) % n
            edge = min(k, 2 * k0 - 2 - k) if k < 2 * k0 - 1 else 0
            sw = "bark" if k >= 2 * k0 - 1 or edge < 3 else "thatch"
            faces.append(m.Face([rows[i][k], rows[i + 1][k], rows[i + 1][j], rows[i][j]], sw, tone if edge >= 3 else 0.0, "main", True, part))
    for row, turn in ((rows[0], False), (rows[-1], True)):       # both ends, cut into strips so that they stay flat and whole
        top = k0 * 2 - 1
        ends = [[row[0], row[1], row[2], row[3], row[4], row[5]], [row[top], row[top - 1], row[top - 2], row[top - 3], row[top - 4], row[top - 5]][::-1]]
        ends += [[row[0], row[5], row[6], row[7], row[8], row[-1]], [row[top], row[top - 5], row[top - 6], row[top - 7], row[top - 8], row[-1]][::-1], [row[8], row[9], row[-1]]]
        for e in ends:
            faces.append(m.Face(e[::-1] if turn else e, "thatch", -0.05, "main", False, part))
    return m.outward(faces)


def _shutter(x0, x1, y0, y1, z, sw):
    """A wooden shutter standing open beside a window, with two cross pieces."""
    out = m.box(x0, x1, y0, y1, z - 0.01, z + 0.045, sw)
    for y in (y0 + 0.18 * (y1 - y0), y0 + 0.76 * (y1 - y0)):
        out += m.box(x0 + 0.04, x1 - 0.04, y, y + 0.075, z + 0.035, z + 0.075, "tank_rib")
    return out


# ---------------------------------------------------------------- a Cape farmhouse
# our own front gable, the right half from the eaves up: square shoulder, hollow neck,
# two small ears and a round head
GABLE = ((2.05, 3.00), (2.05, 3.52), (1.62, 3.55), (1.27, 3.76), (1.08, 4.14), (1.02, 4.56), (1.24, 4.60),
         (1.24, 4.82), (0.78, 4.86), (0.72, 5.18), (0.46, 5.44), (0.0, 5.56))
END_GABLE = ((2.98, 3.02), (2.98, 3.66), (2.40, 3.74), (1.98, 4.34), (1.40, 4.66), (0.98, 5.30), (0.70, 5.66),
             (0.30, 5.78), (0.0, 5.80))


def capedutch_farm():
    """A long white farmhouse under thatch: a gable over the door, gables at both
    ends, green shutters and a raised stoep with a seat at each end."""
    t = m.Thing("home_capedutch_farm_a", smooth_angle=40, ao_reach=0.7, ao_strength=0.32)
    X, Z, H, RIDGE = 6.6, 2.8, 3.10, 5.05
    FLOOR = 0.36

    ox = -X
    foot = lambda w: [("concrete_dark", [m.rect(0, 0, w, 0.42)])]
    holes = [("wood_dark", [m.rect(-0.60 - ox, FLOOR, 0.60 - ox, 2.50)])] + foot(2 * X)
    paint = {"front": (holes, ()), "back": (foot(2 * X), ()), "left": (foot(2 * Z), ()), "right": (foot(2 * Z), ())}
    t.add(m.walls(-X, X, 0.0, H, -Z, Z, "sign_white", paint=paint))

    # the thatch and its ridge of cement
    over = 0.42
    y_eave = H - over * (RIDGE - H) / Z - 0.04
    t.add(m.prism([(-Z, H - 0.01), (Z, H - 0.01), (0.0, RIDGE - 0.06)], -X, X, "thatch", axis="x"))
    t.add(_thatch(-X, X, Z + over, y_eave, RIDGE))
    t.add(m.strip([(-0.52, RIDGE + 0.09), (-0.30, RIDGE + 0.23), (0.0, RIDGE + 0.36), (0.30, RIDGE + 0.23), (0.52, RIDGE + 0.09)], 0.12, -X, X, "mortar", lambda s, h, k: (k, h, s), smooth=True))

    # the gable at each end rises above the thatch: a moulding along its edge, two windows and a small one in the loft
    end = [(z, y) for z, y in END_GABLE] + [(-z, y) for z, y in reversed(END_GABLE[:-1])]
    for x0, x1 in ((-X - 0.34, -X + 0.04), (X - 0.04, X + 0.34)):
        t.add(m.prism([(-2.98, 0.0), (2.98, 0.0)] + end, x0, x1, "sign_white", axis="x",
                      paint_hi=dict(regions=[("concrete_dark", [m.rect(-2.9, 0.02, 2.9, 0.42)])]),
                      paint_lo=dict(regions=[("concrete_dark", [m.rect(-2.9, 0.02, 2.9, 0.42)])])))
        far = x0 if x0 < 0 else x1
        t.add(m.path_tube([(far, y, z) for z, y in end[1:-1]], 0.075, "sign_white", sides=4, smooth=False, up=(1, 0, 0)))
        side = "right" if x0 < 0 else "left"
        for z in (-1.35, 1.35):
            t.add(hang(sash(-0.42, 1.10, 0.42, 2.40, up=3, sill="sign_white", f=0.08), side, far, z))
        t.add(hang(sash(-0.28, 3.72, 0.28, 4.40, up=2, sill="sign_white", f=0.08), side, far))

    # the gable over the front door, with its own bit of roof behind it
    wide, tall = 1.20, 1.08          # the gable is what the house is known by
    crest = [(x * wide, H - 0.10 + (y - (H - 0.10)) * tall) for x, y in GABLE]
    front = crest + [(-x, y) for x, y in reversed(crest[:-1])]
    t.add(m.prism(front, Z - 0.30, Z + 0.10, "sign_white", axis="z"))
    t.add(_thatch(0.25, Z - 0.26, 2.02, H + 0.05, 4.74, along="z", seed=8), m.prism([(-1.80, H - 0.01), (1.80, H - 0.01), (0.0, 4.66)], 0.3, Z - 0.27, "thatch", axis="z"))
    edge = [(x, y, Z + 0.10) for x, y in ([(-x, y) for x, y in crest[1:]] + [(x, y) for x, y in
                                                                             reversed(crest[1:-1])])]
    t.add(m.path_tube(edge, 0.075, "sign_white", sides=4, smooth=False, up=(0, 0, 1)))
    t.add(hang(sash(-0.40, 3.45, 0.40, 4.40, up=3, sill="sign_white"), "front", Z + 0.10))
    for side in (-1, 1):
        t.add(_shutter(side * 0.66 - 0.18, side * 0.66 + 0.18, 3.47, 4.38, Z + 0.10, "tank_green"))

    # windows with shutters open, in front and behind
    def shuttered(x):
        out = sash(x - 0.48, 1.05, x + 0.48, 2.50, up=3)
        for side in (-1, 1):
            a = x + side * 0.56
            out += _shutter(min(a, a + side * 0.42), max(a, a + side * 0.42), 1.02, 2.53, 0.0, "tank_green")
        return out

    for x in (-4.85, -2.75, 2.75, 4.85):
        t.add(hang(shuttered(x), "front", Z))
    for x in (-5.0, -2.6, 3.0):
        t.add(hang(shuttered(x), "back", -Z))
    # behind: the kitchen's half door with steps, a small window, pipes
    back = back_door(0.55, "wood", "wood_dark", w=0.95, h=2.1, step=0.36) + m.box(-0.10, 1.20, 0.0, 0.18, 0.51, 0.85, "concrete") + sash(-1.10, 1.55, -0.50, 2.10, up=2) + waste(-0.80, 0.80) + vent(5.0, 0.55) + vent(-3.8, 0.55)
    back += m.box(5.15, 6.25, 0.0, 0.62, 0.0, 0.50, "sign_white") + m.box(5.10, 6.30, 0.60, 0.68, 0.0, 0.55, "concrete")
    t.add(hang(back, "back", -Z))

    # the front door, split in two, with a light above it
    for a, b, c, d in ((-0.70, 0.70, 2.50, 2.60), (-0.70, -0.60, FLOOR, 2.50), (0.60, 0.70, FLOOR, 2.50)):
        t.add(m.box(a, b, c, d, Z - 0.01, Z + 0.09, "sign_white"))
    for y0, y1 in ((FLOOR, 1.32), (1.36, 2.12)):
        for x0, x1 in ((-0.60, -0.015), (0.015, 0.60)):
            t.add(m.box(x0, x1, y0, y1, Z - 0.01, Z + 0.045, "tank_green"))
    t.add(m.box(-0.60, 0.60, 2.14, 2.50, Z + 0.01, Z + 0.035, "glass", mat="glass"))
    t.add(m.bar((0.0, 2.14, Z + 0.052), (0.0, 2.50, Z + 0.052), 0.022, "sign_white"))
    t.add(m.box(-0.14, -0.06, 1.18, 1.26, Z + 0.035, Z + 0.09, "ochre"))

    # raised stoep, steps and a built seat at each end
    t.add(m.box(-X - 0.30, X + 0.30, 0.0, FLOOR, Z - 0.01, Z + 1.35, "brick_light"))
    t.add(m.box(-1.00, 1.00, 0.0, 0.24, Z + 1.34, Z + 1.66, "concrete", bevel=0.02))
    t.add(m.box(-1.15, 1.15, 0.0, 0.12, Z + 1.64, Z + 1.96, "concrete", bevel=0.02))
    for side in (-1, 1):
        a, b = sorted((side * (X + 0.30), side * (X - 0.30)))
        t.add(m.box(a, b, FLOOR, FLOOR + 0.48, Z + 0.02, Z + 1.20, "sign_white"))
        c, d = sorted((side * (X + 0.30), side * (X + 0.08)))
        t.add(m.prism([(Z + 0.02, FLOOR + 0.47), (Z + 1.20, FLOOR + 0.47), (Z + 1.12, FLOOR + 0.72),
                       (Z + 0.55, FLOOR + 0.82), (Z + 0.30, FLOOR + 1.22), (Z + 0.02, FLOOR + 1.26)],
                      c, d, "sign_white", axis="x"))

    # chimney
    t.add(m.box(-4.55, -3.85, 4.20, 5.62, -0.95, -0.35, "sign_white"))
    t.add(m.box(-4.63, -3.77, 5.58, 5.72, -1.03, -0.27, "sign_white"), m.box(-4.48, -3.92, 5.70, 5.80, -0.88, -0.42, "concrete_dark"))

    for x in (-1.25, 1.25):
        t.add(m.move(pot_plant(x, Z + 0.55, seed=4 if x < 0 else 9, pot="brick", r=0.19), 0.0, FLOOR, 0.0))
    return t.settle()


# ---------------------------------------------------------------- a Karoo town house
def _lace(x0, x1, top, z, sw="sign_white"):
    """The cast-iron trimming between two verandah posts, called broekie lace: a frieze and a bracket at each post."""
    out = m.box(x0, x1, top - 0.29, top - 0.255, z - 0.025, z + 0.025, sw)
    n = max(3, int(round((x1 - x0) / 0.21)))
    for i in range(n):                                          # a row of rings would cost too much: crossed bars
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        out += m.bar((a, top - 0.27, z), (b, top - 0.01, z), 0.018, sw) + m.bar((b, top - 0.27, z + 0.004), (a, top - 0.01, z + 0.004), 0.018, sw)
        q = (a + b) / 2                                         # and a scalloped lower edge
        out += m.prism([(a + 0.01, top - 0.28), (q, top - 0.37), (b - 0.01, top - 0.28)], z - 0.014, z + 0.014, sw, axis="z")
    for x, s in ((x0, 1), (x1, -1)):
        arc = [(x + s * (0.42 - 0.42 * math.sin(math.radians(q))), top - 0.28 - 0.42 * (1 - math.cos(math.radians(q)))) for q in (0, 22, 45, 67, 90)]
        out += m.prism([(x, top - 0.28)] + arc, z - 0.018, z + 0.018, sw, axis="z")
    return out


def _striped_sheet(profile, xs, colours, thickness=0.05):
    """A curved verandah roof in two colours: one closed shell, painted in strips.
    profile: (z, y) from the wall outwards."""
    part = m.new_part()
    faces = []
    low = [(z, y - thickness) for z, y in profile]
    n = len(profile) - 1

    def quad(a, b, c, d, sw):
        faces.append(m.Face([a, b, c, d], sw, 0.0, "main", False, part))

    for k in range(len(xs) - 1):
        x0, x1, sw = xs[k], xs[k + 1], colours[k % len(colours)]
        for i in range(n):
            (za, ya), (zb, yb) = profile[i], profile[i + 1]
            (zc, yc), (zd, yd) = low[i], low[i + 1]
            quad((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za), sw)
            quad((x0, yc, zc), (x1, yc, zc), (x1, yd, zd), (x0, yd, zd), sw)
        for i, p, q in ((0, profile[0], low[0]), (n, profile[n], low[n])):
            face = [(x0, p[1], p[0]), (x1, p[1], p[0]), (x1, q[1], q[0]), (x0, q[1], q[0])]
            quad(*(face if i == 0 else face[::-1]), sw)
    for x, sw, turn in ((xs[0], colours[0], False), (xs[-1], colours[(len(xs) - 2) % len(colours)], True)):
        for i in range(n):
            face = [(x, profile[i][1], profile[i][0]), (x, low[i][1], low[i][0]), (x, low[i + 1][1], low[i + 1][0]),
                    (x, profile[i + 1][1], profile[i + 1][0])]
            quad(*(face[::-1] if turn else face), sw)
    return m.outward(faces)


def karoo_verandah():
    """A flat-fronted town house of the dry interior: a parapet, and a curved
    striped roof over the stoep on posts with broekie lace."""
    t = m.Thing("home_karoo_verandah_a", smooth_angle=40, ao_reach=0.7, ao_strength=0.32)
    X, Z, H = 4.5, 2.8, 3.85
    foot = lambda w: [("tile_dark", [m.rect(0, 0, w, 0.36)])]
    paint = {"back": (foot(2 * X), ()), "left": (foot(2 * Z), ()), "right": (foot(2 * Z), ())}
    t.add(m.walls(-X, X, 0.0, H, -Z, Z, "sand", paint=paint, top_sw="concrete_dark"))

    # parapet: a moulding, a coping and a raised middle
    for y0, y1, out in ((3.30, 3.45, 0.13), (3.84, 3.98, 0.10)):
        t.add(m.box(-X - out, X + out, y0, y1, Z - 0.20, Z + out, "sign_white"))
        for side in (-1, 1):
            a, b = sorted((side * (X - 0.20), side * (X + out)))
            t.add(m.box(a, b, y0, y1, -Z - out, Z - 0.20, "sign_white"))
        t.add(m.box(-X + 0.20, X - 0.20, y0, y1, -Z - out, -Z + 0.20, "sign_white"))
    step = [(-1.45, 3.97), (1.45, 3.97), (1.45, 4.14), (0.85, 4.14), (0.55, 4.38), (-0.55, 4.38), (-0.85, 4.14),
            (-1.45, 4.14)]
    t.add(m.prism(step, Z - 0.20, Z + 0.06, "sign_white", axis="z"))
    for x in (-X + 0.02, X - 0.02):
        t.add(m.box(x - 0.14, x + 0.14, 3.97, 4.24, Z - 0.20, Z + 0.08, "sign_white", bevel=0.04))
    # the iron roof lies behind the parapet and falls to the back
    t.add(_sheet(-X + 0.18, X - 0.18, (Z - 0.18, 4.02), (-Z + 0.17, 3.875), "galv", pitch=0.60, depth=0.05))

    # the curved roof, red and white, and the stoep under it
    curve = [(Z - 0.02, 3.16), (Z + 0.55, 3.12), (Z + 1.05, 3.01), (Z + 1.48, 2.83), (Z + 1.80, 2.58),
             (Z + 1.98, 2.36)]
    xs = [-X - 0.10 + (2 * X + 0.20) * i / 14 for i in range(15)]
    t.add(_striped_sheet(curve, xs, ("maroon", "sign_white")))
    pz = Z + 1.84
    t.add(m.box(-X - 0.10, X + 0.10, 2.40, 2.52, pz - 0.05, pz + 0.05, "sign_white"))
    posts = (-X + 0.02, -2.0, -0.80, 0.80, 2.0, X - 0.02)
    for x in posts:
        t.add(m.tube((x, 0.20, pz), (x, 2.42, pz), 0.062, "sign_white", segments=6), m.box(x - 0.10, x + 0.10, 0.20, 0.46, pz - 0.10, pz + 0.10, "sign_white", bevel=0.02), m.box(x - 0.09, x + 0.09, 1.86, 1.93, pz - 0.09, pz + 0.09, "sign_white"))
    for x0, x1 in zip(posts, posts[1:]):
        t.add(_lace(x0, x1, 2.42, pz))
    for x0, x1 in ((posts[0], posts[1]), (posts[-2], posts[-1])):
        t.add(m.box(x0, x1, 1.00, 1.06, pz - 0.04, pz + 0.04, "sign_white"), m.box(x0, x1, 0.36, 0.41, pz - 0.025, pz + 0.025, "sign_white"))
        for i in range(9):
            x = x0 + (x1 - x0) * (i + 1) / 10
            t.add(m.bar((x, 0.38, pz), (x, 1.02, pz), 0.024, "sign_white"))
    t.add(m.box(-X - 0.12, X + 0.12, 0.0, 0.22, Z - 0.01, Z + 2.02, "concrete", bevel=0.025))
    t.add(m.box(-0.85, 0.85, 0.0, 0.11, Z + 2.00, Z + 2.38, "concrete_dark", bevel=0.02))

    # panelled door with a fanlight, tall sash windows with shutters
    t.add(_door(-0.48, 0.48, 0.22, 2.20, Z, "maroon", "tile_dark"))
    t.add(hang(sash(-0.55, 2.28, 0.55, 2.60, sill=None, f=0.06), "front", Z))
    for x in (-2.65, 2.65):
        t.add(hang(sash(x - 0.55, 0.90, x + 0.55, 2.55, up=2, curtain="cream"), "front", Z))
        for side in (-1, 1):
            a = x + side * 0.63
            t.add(_shutter(min(a, a + side * 0.48), max(a, a + side * 0.48), 0.87, 2.58, Z, "tank_green"))
    for side in (("left", X), ("right", -X)):
        for z in (-1.35, 1.35):
            t.add(hang(sash(-0.45, 1.00, 0.45, 2.40, up=2, curtain="cream"), side[0], side[1], z))

    # behind: the kitchen door, two sash windows, the bathroom's small one, a zinc bath on its nail, the gutter spout
    back = back_door(0.40, "tank_green", "tank_rib", h=2.1) + sash(-1.75, 1.05, -0.75, 2.40, up=2, net="sign_white") + sash(2.60, 1.05, 3.60, 2.40, up=2, curtain="cream") + sash(-3.35, 1.75, -2.80, 2.35, panes=1) + waste(-1.25, 0.72) + waste(-3.07, 0.50) + vent(3.1, 0.52) + vent(-2.3, 2.9)
    bath = m.lathe([(0.0, 0.0), (0.28, 0.0), (0.36, 0.16), (0.40, 0.17), (0.40, 0.21), (0.33, 0.20), (0.26, 0.05), (0.0, 0.05)], 10, "galv", axis="z")
    for f in bath:
        f.pts = [(x * 0.72, y * 1.45, z) for x, y, z in f.pts]
    back += m.move(m.rotate(bath, "y", 180), 1.62, 1.42, 0.20) + m.box(1.58, 1.66, 1.98, 2.06, -0.01, 0.24, "charcoal")
    back += m.box(4.05, 4.35, 3.52, 3.76, -0.01, 0.20, "galv_dark") + downpipe(4.20, 3.56, 0.03, "galv_dark")
    t.add(hang(back, "back", -Z))

    # two chimneys: brick, a stepped cap, a clay pot
    for x, z in ((3.15, -1.60), (-3.3, -1.60)):
        t.add(m.box(x - 0.32, x + 0.32, 3.84, 4.16, z - 0.27, z + 0.27, "brick"), m.box(x - 0.38, x + 0.38, 4.14, 4.22, z - 0.33, z + 0.33, "brick_dark"))
        t.add(m.lathe([(0.0, 0.0), (0.12, 0.0), (0.09, 0.14), (0.12, 0.17), (0.0, 0.17)], 8, "tile", at=(x, 4.21, z), exact=True))
    for x, seed in ((-1.25, 3), (1.25, 8)):
        t.add(m.move(pot_plant(x, Z + 0.35, seed=seed, pot="brick", r=0.18), 0, 0.22, 0))
    return t.settle()


# ---------------------------------------------------------------- a row of bright terrace houses
def _terrace(letter, wall, door, crown):
    """One house of a row, 5 m wide with flat sides so the next one stands against
    it: tall parapet, sash windows with white surrounds, a raised stoep."""
    t = m.Thing("home_terrace_flat_" + letter, smooth_angle=40, ao_reach=0.55, ao_strength=0.32)
    X, Z, H = 2.5, 3.0, 4.15
    FLOOR = 0.48
    foot = lambda width: [("concrete_dark", [m.rect(0, 0, width, 0.30)])]
    # the sides are painted only: they must stay flat for the next house of the row
    side = foot(2 * Z) + [("sign_white", [m.rect(0, 3.48, 2 * Z, 3.62)])]
    for a in (1.05, 3.55):
        side += [("sign_white", [m.rect(a - 0.12, 1.33, a + 0.97, 2.87)]), ("interior", [m.rect(a, 1.47, a + 0.40, 2.08)]), ("interior", [m.rect(a + 0.45, 1.47, a + 0.85, 2.08)]),
                 ("interior", [m.rect(a, 2.13, a + 0.40, 2.75)]), ("interior", [m.rect(a + 0.45, 2.13, a + 0.85, 2.75)]), ("concrete_dark", [m.rect(a + 0.30, 0.62, a + 0.55, 0.76)])]
    t.add(m.walls(-X, X, 0.0, H, -Z, Z, wall, paint={"front": (foot(2 * X), ()), "back": (foot(2 * X), ()), "left": (side, ()), "right": (side, ())}, top_sw="concrete_dark"))

    # cornice and the shaped top that tells one house of the row from the next
    t.add(m.box(-X, X, 3.48, 3.62, Z, Z + 0.20, "sign_white"))
    t.add(m.box(-X, X, 3.62, 3.70, Z, Z + 0.11, "sign_white"))
    for x0, x1, y0, y1 in crown["blocks"]:
        t.add(m.box(x0, x1, y0, y1, Z - 0.30, Z, wall))
        t.add(m.box(x0, x1, y1, y1 + 0.11, Z - 0.34, Z + 0.07, "sign_white"))
    if crown.get("arch"):
        arch = [(-1.35, 4.25), (-1.0, 4.55), (-0.55, 4.76), (0.0, 4.83), (0.55, 4.76), (1.0, 4.55), (1.35, 4.25)]
        t.add(m.prism([(-1.35, 4.14)] + [(1.35, 4.14)] + list(reversed(arch)), Z - 0.30, Z, wall, axis="z"))
        t.add(m.strip([(x, y + 0.09) for x, y in arch], 0.11, Z - 0.34, Z + 0.07, "sign_white",
                      lambda s, h, k: (s, h, k)))
        t.add(_disc(0.0, 4.42, Z - 0.012, 0.17, 8, "sign_white", phase=22.5))
    for x0, x1 in ((-X, -X + 0.20), (X - 0.20, X)):
        t.add(m.box(x0, x1, 4.14, 4.34, -Z, Z - 0.29, wall))

    # window with a moulded surround, two sashes of small panes
    t.add(hang(sash(0.20, 1.25, 1.90, 2.95, panes=4, up=3, curtain="cream", sill=None, f=0.13), "front", Z))
    t.add(m.box(1.01, 1.09, 1.24, 2.96, Z, Z + 0.095, "sign_white"))
    t.add(m.box(0.02, 2.08, 0.98, 1.12, Z - 0.01, Z + 0.20, "sign_white"))

    # door with a fanlight, a small hood above
    t.add(_door(-1.72, -0.78, FLOOR, 2.62, Z, door, door, knob="ochre"))
    t.add(hang(sash(-1.72, 2.70, -0.78, 3.10, sill=None, f=0.08), "front", Z))
    t.add(m.box(-1.93, -0.57, 3.19, 3.29, Z - 0.01, Z + 0.24, "sign_white"))

    # the stoep, raised, with low end walls and steps down from the door
    t.add(m.box(-X, X, 0.0, FLOOR, Z, Z + 0.95, "concrete"))
    t.add(m.box(-X, -X + 0.20, FLOOR, FLOOR + 0.42, Z, Z + 0.95, wall))
    t.add(m.box(X - 0.20, X, FLOOR, FLOOR + 0.42, Z, Z + 0.95, wall))
    for x0, x1 in ((-X, -X + 0.22), (X - 0.22, X)):
        t.add(m.box(x0, x1, FLOOR + 0.42, FLOOR + 0.50, Z, Z + 0.98, "sign_white"))
    for i, (y, z) in enumerate(((0.32, 0.27), (0.16, 0.54))):
        t.add(m.box(-1.90, -0.60, 0.0, y, Z + 0.94 + (z - 0.27), Z + 0.94 + z, "brick_light"))
    t.add(m.box(-X + 0.22, X - 0.22, 0.0, FLOOR - 0.06, Z + 0.93, Z + 0.975, wall))
    t.add(m.move(pot_plant(1.55, Z + 0.55, seed=ord(letter), pot="sign_white", r=0.17), 0.0, FLOOR, 0.0))

    # behind: three steps down from the kitchen, a sash window, the bathroom's high window, gutter and pipes
    back = m.move(back_door(-1.10, "wood", "wood_dark", step=0.02), 0, FLOOR - 0.02, 0) + sash(0.05, 1.45, 1.05, 2.65, up=2, net="sign_white") + sash(1.60, 2.10, 2.10, 2.65, panes=1)
    back += m.box(-1.72, -0.48, 0.0, FLOOR + 0.004, -0.01, 0.56, "concrete") + m.box(-0.49, -0.21, 0.0, 0.32, -0.01, 0.54, "concrete") + m.box(-0.22, 0.06, 0.0, 0.16, -0.01, 0.54, "concrete")
    back += m.box(-X + 0.04, X - 0.04, 4.02, 4.14, -0.01, 0.13, "galv_dark") + downpipe(2.30, 4.08, 0.05, "galv_dark") + waste(0.55, 1.05) + waste(1.70, 0.95) + vent(-1.95, 3.3) + vent(0.55, 3.3)
    t.add(hang(back, "back", -Z))
    return t.settle()


def terrace_a():
    return _terrace("a", "pink", "teal", dict(blocks=((-2.5, -1.0, 4.14, 4.34), (-1.0, 1.0, 4.14, 4.62),
                                                      (1.0, 2.5, 4.14, 4.34))))


def terrace_b():
    return _terrace("b", "sky", "yellow", dict(blocks=((-2.5, -1.35, 4.14, 4.36), (1.35, 2.5, 4.14, 4.36)),
                                               arch=True))


def terrace_c():
    return _terrace("c", "lime", "red", dict(blocks=((-2.5, -1.45, 4.14, 4.72), (-1.45, -0.7, 4.14, 4.46),
                                                     (-0.7, 0.7, 4.14, 4.28), (0.7, 1.45, 4.14, 4.46),
                                                     (1.45, 2.5, 4.14, 4.72))))


# ---------------------------------------------------------------- rondavel
def rondavel():
    """A round house under a thick thatch cone: plain earth colours, a plank
    door, two small windows and a seat by the door. No painted patterns."""
    t = m.Thing("home_rondavel_thatch_a", smooth_angle=40, ao_reach=0.6, ao_strength=0.32)
    R, H, SIDES = 2.30, 2.30, 24
    face = R * math.cos(math.radians(180 / SIDES))
    t.add(m.lathe([(0.0, 0.0), (R + 0.05, 0.0), (R + 0.05, 0.36), (R, 0.36), (R, H), (0.0, H)], SIDES, "peach",
                  phase=-180 / SIDES, exact=True, colours=["brick_dark", "brick_dark", "brick_dark", "peach", "peach"]))

    # thatch in three layers over a thick fringe
    N = 20
    profile = [(0.0, 2.30), (2.80, 2.04), (2.90, 2.24), (2.02, 2.98), (2.14, 3.02), (1.20, 3.74), (1.31, 3.80),
               (0.40, 4.34), (0.44, 4.42), (0.0, 4.58)]
    colours = ["bark", "bark", "thatch", "bark", "thatch", "bark", "thatch", "bark", "bark"]
    roof = m.lathe(profile, N, "thatch", smooth=False, colours=colours, phase=9)
    step = 2 * math.pi / N
    for f in roof:
        pts = []
        for x, y, z in f.pts:
            r = math.hypot(x, z)
            if 2.75 < r and y < 2.30:
                i = int(round((math.atan2(x, z) - math.radians(9)) / step)) % N
                y -= (0.09 if i % 2 else 0.0) if y < 2.10 else (0.05 if i % 2 else 0.0)
            pts.append((x, y, z))
        f.pts = pts
        c = m.centroid(f.pts)
        f.tone = 0.05 if int(math.floor((math.atan2(c[0], c[2]) % (2 * math.pi)) / step)) % 2 else -0.04
    t.add(roof)

    # plank door facing the front, its frame let into the round wall, a stone step
    z = face - 0.02
    for a, b, c, d in ((-0.53, 0.53, 1.90, 2.00), (-0.53, -0.45, 0.0, 1.90), (0.45, 0.53, 0.0, 1.90)):
        t.add(m.box(a, b, c, d, z - 0.14, z + 0.12, "sign_white"))
    for i in range(4):
        t.add(m.box(-0.45 + 0.225 * i, -0.45 + 0.225 * (i + 1) - 0.012, 0.06, 1.90, z - 0.10, z + 0.085, "wood",
                    bevel=0.012, tone=0.03 if i % 2 else -0.04))
    for y in (0.45, 1.45):
        t.add(m.box(-0.45, 0.45, y, y + 0.09, z + 0.07, z + 0.11, "wood_dark"))
    t.add(m.box(0.24, 0.33, 1.00, 1.09, z + 0.075, z + 0.14, "charcoal"))
    t.add(m.prism([(-0.95, z - 0.05), (0.95, z - 0.05), (0.75, z + 0.55), (0.30, z + 0.76), (-0.35, z + 0.74),
                   (-0.80, z + 0.52)], 0.0, 0.11, "concrete", axis="y"))

    # small square windows to either side and one behind, each in a deep frame
    for angle in (-60, 60, 180):
        w = m.frame(-0.30, 0.30, 0.95, 1.55, -0.10, 0.08, 0.09, "sign_white")
        w += m.box(-0.31, 0.31, 0.94, 1.56, -0.05, 0.030, "interior")
        w += m.box(-0.30, 0.30, 0.95, 1.55, 0.050, 0.062, "glass", mat="glass")
        w += m.box(-0.02, 0.02, 0.94, 1.56, 0.0, 0.076, "sign_white") + m.box(-0.31, 0.31, 1.23, 1.27, 0.0, 0.072, "sign_white")
        w += m.box(-0.45, 0.45, 0.78, 0.86, -0.10, 0.14, "concrete")
        m.rotate(w, "y", angle)
        a = math.radians(angle)
        t.add(m.move(w, face * math.sin(a), 0.0, face * math.cos(a)))

    # a bench, a clay pot and a grass broom by the door
    t.add(m.box(-1.65, -0.80, 0.40, 0.48, z + 0.22, z + 0.56, "wood", bevel=0.015))
    for x in (-1.56, -0.89):
        t.add(m.box(x - 0.045, x + 0.045, 0.0, 0.41, z + 0.25, z + 0.53, "wood_dark"))
    pot = [(0.0, 0.0), (0.14, 0.0), (0.27, 0.20), (0.25, 0.36), (0.13, 0.46), (0.17, 0.54), (0.0, 0.52)]
    t.add(m.lathe(pot, 10, "brick", at=(1.05, 0.0, z + 0.30)))
    t.add(m.tube((1.60, 0.40, z + 0.17), (1.47, 1.38, z - 0.40), 0.026, "wood_dark", segments=5))
    t.add(m.tube((1.645, 0.03, z + 0.36), (1.59, 0.52, z + 0.115), 0.17, "thatch", segments=7, r1=0.045), m.tube((1.603, 0.40, z + 0.175), (1.596, 0.46, z + 0.145), 0.085, "bark", segments=7))
    # stones against the wall behind, and the wood pile for the fire
    for i, (a, b) in enumerate(((0, 0), (1, 0), (2, 0), (0.5, 1), (1.5, 1), (1, 2))):
        t.add(m.tube((0.75 + a * 0.19 - 0.05 * b, 0.095 + b * 0.165, -face - 0.55), (0.75 + a * 0.19 + 0.03 * b, 0.095 + b * 0.165, -face - 0.02 + 0.03 * i), 0.095, "bark" if i % 2 else "wood_dark", segments=7))
    return t.settle()


THINGS = {"home_state_small_a": state_small, "home_state_extended_a": state_extended,
          "home_room_backyard_a": room_backyard, "home_iron_a": iron_neat, "home_facebrick_a": facebrick,
          "home_modern_flat_a": modern_flat, "home_capedutch_farm_a": capedutch_farm,
          "home_karoo_verandah_a": karoo_verandah, "home_terrace_flat_a": terrace_a,
          "home_terrace_flat_b": terrace_b, "home_terrace_flat_c": terrace_c, "home_rondavel_thatch_a": rondavel}
