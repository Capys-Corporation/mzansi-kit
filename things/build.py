"""Loose building parts: put them together to make your own house or shop, in metres.

Walls are 2 m long, 2.7 m high and 20 cm thick; the middle of the wall runs along z = 0 from x = 0 to x = 2, its outside
looks to +z. At a corner the next wall starts at the outside face of the last one, so runs of whole walls close up.
An end post finishes a wall that stops in the open. Roof slopes and gables fit a house whose front and back walls stand
4 m apart, middle to middle: two slopes lean together on the ridge, and a gable closes each end.
"""
import math
import random

from kit import mesh as m
from kit import shopletters
from things.wall import _stand

L, H, T = 2.0, 2.7, 0.10            # one wall: long, high, half as thick
SLOPE = 0.6                          # the roof climbs 60 cm for every metre
OUT = {"a": "cream", "b": "brick"}
COURSE, LONG = .135, .40             # one row of bricks and one brick, drawn a little larger than life; 20 rows make a wall


# ---------------------------------------------------------------- face brick
def courses(w, h, course=COURSE, long=LONG, joint=.016, holes=(), inset=.004, share=.24, seed=1, left=None, right=None):
    """Paint for one flat face of brick, w wide and h high: a joint of mortar between the rows, and here and there a brick
    that came lighter or darker out of the kiln. It is painted in the face itself, so nothing can flicker.
    holes: (x0, x1, y0, y1), or (x, y, radius), that stay free; left / right: the edges at a height, for a gable."""
    left, right = left or (lambda y: 0.0), right or (lambda y: w)
    rnd = random.Random(seed)

    def free(y0, y1):
        spans = [(max(left(y0), left(y1)) + inset, min(right(y0), right(y1)) - inset)]
        for hole in holes:
            if len(hole) == 3:                                # a round one: as wide as it is at this height
                near = min(max(hole[1], y0), y1) - hole[1]
                half = math.sqrt(max(0.0, hole[2] ** 2 - near ** 2))
                a, b, c, d = hole[0] - half, hole[0] + half, hole[1] - hole[2], hole[1] + hole[2]
            else:
                a, b, c, d = hole
            if y1 > c - inset and y0 < d + inset:
                spans = [q for s in spans for q in ((s[0], min(s[1], a - inset)), (max(s[0], b + inset), s[1]))]
        return [s for s in spans if s[1] - s[0] > 2 * inset]

    out, rows, half = [], int(round(h / course)), joint / 2
    for r in range(rows):
        y0, y1 = r * course, (r + 1) * course
        if y1 < h - half - inset:
            out += [("mortar", [m.rect(a, y1 - half, b, y1 + half)]) for a, b in free(y1 - half, y1 + half)]
        lo, hi = (y0 + half if r else inset), min(y1 - half, h - inset)
        if hi - lo < .4 * course:
            continue
        spans, x, last = free(lo, hi), -(r % 2) * long / 2, False
        while x < w:
            a, b = x + half, x + long - half
            pick = not last and rnd.random() < share * 1.3
            if pick and any(a >= s[0] and b <= s[1] for s in spans):
                out.append((("brick_light", "brick_dark")[rnd.random() < .45], [m.rect(a, lo, b, hi)]))
            last, x = pick, x + long
    return out


def soldiers(x0, x1, y0, y1, n, joint=.014):
    """The row of bricks on end that carries the wall over an opening."""
    out = [("mortar", [m.rect(x0, y0, x1, y1)])]
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        out.append((("brick_light", "brick", "brick_dark", "brick")[i % 4], [m.rect(a + joint / 2, y0 + joint / 2, b - joint / 2, y1 - joint / 2)]))
    return out


def brick_box(x0, x1, y0, y1, z0, z1, seed=1, unit=1.0, sides="front back left right", **kw):
    """A closed block with its upright sides in face brick. unit: 100 for a thing in centimetres."""
    kw = dict(dict(course=COURSE * unit, long=LONG * unit, joint=.016 * unit, inset=.004 * unit), **kw)
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    part, fs = m.new_part(), []
    for i, (name, at, u, v, a, b) in enumerate((
            ("front", (x0, y0, z1), (1, 0, 0), (0, 1, 0), w, h), ("back", (x1, y0, z0), (-1, 0, 0), (0, 1, 0), w, h),
            ("left", (x1, y0, z1), (0, 0, -1), (0, 1, 0), d, h), ("right", (x0, y0, z0), (0, 0, 1), (0, 1, 0), d, h),
            ("top", (x0, y1, z1), (1, 0, 0), (0, 0, -1), w, d), ("bottom", (x0, y0, z0), (1, 0, 0), (0, 0, 1), w, d))):
        fs += m.painted_wall(at, u, v, a, b, "brick", courses(a, b, seed=seed + i, **kw) if name in sides.split() else (), inset=kw["inset"])
    for f in fs:
        f.part = part
    return fs


def solid(outline, sw, holes=(), paint=(), z0=-T, z1=T, inside="sign_white", ends=None, reveal=None, behind=()):
    """An upright slab with openings through it, one closed piece, so no seam shows over a door or a window.
    outline and holes: rings of (x, y); paint / behind: regions on its front and
    back; ends: paint for the upright edges at both ends."""
    part, fs = m.new_part(), []
    outline = outline if m._area2(outline) > 0 else outline[::-1]
    holes = [h if m._area2(h) > 0 else h[::-1] for h in holes]
    cut = [("HOLE", [h]) for h in holes]
    for tri, name in m.paint_triangles(outline, sw, list(paint) + cut):
        if name != "HOLE":
            fs.append(m.Face([(x, y, z1) for x, y in tri], name, 0, "main", False, part))
    for tri, name in m.paint_triangles(outline, inside, list(behind) + cut):
        if name != "HOLE":
            fs.append(m.Face([(x, y, z0) for x, y in tri][::-1], name, 0, "main", False, part))
    xs, top = [p[0] for p in outline], max(p[1] for p in outline)
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        if ends and a[0] == b[0] and a[0] in (min(xs), max(xs)) and abs(a[1] - b[1]) > .5 * top:
            far, low, hy = a[0] == max(xs), min(a[1], b[1]), abs(a[1] - b[1])
            q = m.painted_wall((a[0], low, z1 if far else z0), (0, 0, -1 if far else 1), (0, 1, 0), z1 - z0, hy, sw, ends, inset=.004)
            for f in q:
                f.part = part
            fs += q
        else:
            fs.append(m.Face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], sw, 0, "main", False, part))
    mid = z0 + .45 * (z1 - z0)
    for h in holes:                                           # the sides of the opening: plaster inside, the wall's own colour outside
        for i, a in enumerate(h):
            b = h[(i + 1) % len(h)]
            fs += [m.Face([(*b, p), (*a, p), (*a, q), (*b, q)], c, 0, "main", False, part) for p, q, c in ((z0, mid, inside), (mid, z1, reveal or sw))]
    return fs


# ---------------------------------------------------------------- walls
def _foot(*spans):
    """The plinth outside and the skirting inside."""
    out = []
    for a, b in spans:
        out += m.box(a, b, 0, .12, T, T + .025, "concrete") + m.box(a, b, 0, .10, -T - .0215, -T, "wood")
    return out


def _wall(name, kind, hole=None, lintel=False, seed=1):
    """One wall piece; hole: (x0, x1, y0, y1), standing on the ground when y0 is 0."""
    t = m.Thing(name, smooth_angle=40, ao_reach=.5, ao_strength=.26)
    sw, paint, ends, ring, holes = OUT[kind], [], None, m.rect(0, 0, L, H), []
    if hole:
        x0, x1, y0, y1 = hole
        if y0 > 0:
            holes = [m.rect(x0, y0, x1, y1)]
        else:
            ring = [(0, 0), (x0, 0), (x0, y1), (x1, y1), (x1, 0), (L, 0), (L, H), (0, H)]
    if kind == "b":
        gaps = [hole] if hole else []
        if lintel:
            over = (x0 - .12, x1 + .12, y1 + .012, y1 + .012 + 1.6 * COURSE)
            gaps.append(over)
            paint += soldiers(*over, n=int(round((over[1] - over[0]) / .115)))
        paint += courses(L, H, holes=gaps, seed=seed)
        ends = courses(2 * T, H, long=.2, share=.1, seed=seed + 7)
    t.add(solid(ring, sw, holes, paint, ends=ends))
    return t


def _plain(kind):
    def make():
        t = _wall("build_wall_plain_" + kind, kind, seed=3)
        t.add(_foot((0, L)))
        return _stand(t)
    return make


def _surround(x0, x1, y0, y1, wide=.10):
    """The raised plaster band up both sides of an opening and over the top."""
    return m.prism([(x0 - wide, y0), (x0, y0), (x0, y1), (x1, y1), (x1, y0), (x1 + wide, y0), (x1 + wide, y1 + wide), (x0 - wide, y1 + wide)], T, T + .024, "sign_white")


def _window(kind):
    def make():
        x0, x1, y0, y1 = hole = (.45, 1.55, .95, 2.1)
        t = _wall("build_wall_window_" + kind, kind, hole, lintel=True, seed=5)
        t.add(_foot((0, L)))
        if kind == "a":
            t.add(_surround(x0, x1, y0 - .02, y1))
        t.add(m.frame(.503, 1.497, 1.003, 2.047, -.05, .05, .055, "sign_white"))
        for x in (.817, 1.183):
            t.add(m.box(x - .022, x + .022, .99, 2.06, -.017, .038, "sign_white"))
        t.add(m.box(.49, 1.51, 1.70, 1.74, -.0165, .0375, "sign_white"))
        t.add(m.box(.50, 1.50, 1.0, 2.05, .004, .016, "glass", mat="glass"))
        for x in (.80, 1.20):                                 # the catches, inside
            t.add(m.box(x - .012, x + .012, 1.34, 1.46, -.042, -.016, "steel"))
        t.add(m.box(.33, 1.67, .85, .976, T - .02, T + .10, "concrete", bevel=.012), m.box(.38, 1.62, .90, .976, -T - .025, -T + .06, "sign_white"))
        return _stand(t)
    return make


def _door(kind):
    leaf, deep = (("teal", "teal"), ("wood", "wood_dark"))[kind == "b"]

    def make():
        hole = (.55, 1.45, 0, 2.1)
        t = _wall("build_wall_door_" + kind, kind, hole, lintel=True, seed=8)
        t.add(_foot((0, .45 if kind == "a" else .55), (1.55 if kind == "a" else 1.45, L)))
        if kind == "a":
            t.add(_surround(*hole))
        t.add(m.prism([(.545, 0), (.60, 0), (.60, 2.05), (1.40, 2.05), (1.40, 0), (1.455, 0), (1.455, 2.105), (.545, 2.105)], -.06, .06, "sign_white"))
        t.add(m.box(.552, 1.448, 0, .034, -T + .004, T + .024, "concrete_dark"))
        door = m.box(0, .79, .04, 2.045, -.022, .022, leaf)
        for y0, y1 in ((.20, .86), (1.08, 1.88)):
            for x0 in (.10, .43):
                door += m.box(x0, x0 + .26, y0, y1, -.044, .044, deep, bevel=.014)
        for s in (-1, 1):                                     # a plate, a lever and a key hole on either side
            q = lambda a, b: sorted((s * a, s * b))
            door += m.box(.700, .750, .91, 1.07, *q(.020, .046), "steel", bevel=.006) + m.tube((.725, 1.02, s * .04), (.725, 1.02, s * .085), .012, "steel", segments=6)
            door += m.box(.605, .740, 1.009, 1.031, *q(.072, .090), "steel", bevel=.006)
        for y in (.28, 1.04, 1.82):                           # hinges
            door += m.tube((-.004, y - .05, .024), (-.004, y + .05, .024), .013, "steel", segments=6)
        t.part("door", (.605, 0, 0), m.move(door, .605, 0, 0))
        return _stand(t)
    return make


def shopfront():
    t = _wall("build_wall_shopfront_a", "a", (.12, 1.88, .45, 2.3))
    n = 10                                                    # a tiled foot under the glass
    tiles = [("navy" if (i + k) % 2 else "sky", [m.rect(.2 * i + .006, .2 * k + .006, .2 * i + .194, .2 * k + .194)]) for i in range(n) for k in range(2)]
    t.add(m.prism(m.rect(0, 0, L, .40), T, T + .025, "blue", paint_hi=dict(regions=tiles)), m.box(0, L, 0, .10, -T - .0215, -T, "wood"))
    t.add(m.box(.06, 1.94, .40, .475, T - .02, T + .025, "sign_white", bevel=.008), m.box(.09, 1.91, .42, .475, -T - .02, -T + .06, "sign_white"))
    t.add(m.frame(.18, 1.82, .51, 2.24, -.075, .06, .06, "charcoal"), m.box(.98, 1.02, .5, 2.25, -.018, .05, "charcoal"), m.box(.17, 1.83, 1.90, 1.94, -.0175, .048, "charcoal"))
    t.add(m.box(.17, 1.83, .50, 2.25, .004, .016, "glass", mat="glass"))
    board = [("sign_white", r) for r in shopletters.word("OPEN", 1.40, 1.25, .13, stroke=.21, gap=.16)]
    t.add(m.prism(m.rect(1.14, 1.14, 1.66, 1.36), -.035, -.012, "red", paint_hi=dict(regions=board)))
    for x in (1.2, 1.6):                                      # it hangs behind the glass on two strings
        t.add(m.tube((x, 1.35, -.022), (x, 1.93, -.010), .005, "charcoal", segments=4))
    return _stand(t)


def shutter():
    t = _wall("build_wall_shutter_a", "a", (.1, 1.9, 0, 2.3))
    t.add(_foot((0, .1), (1.9, L)))
    n = 13
    step = (2.33 - .055) / n
    for i in range(n):                                        # slats, round on both sides; the top one runs up into the box
        y = .055 + step * i
        k = .001 if i % 2 else 0
        t.add(m.prism([(-.014, y), (.014, y), (.030, y + .25 * step), (.034, y + .5 * step), (.030, y + .75 * step), (.014, y + step + k), (-.014, y + step + k), (-.030, y + .75 * step), (-.034, y + .5 * step), (-.030, y + .25 * step)], .13, 1.87, "galv", axis="x", smooth=True))
    t.add(m.box(.12, 1.88, 0, .06, -.045, .055, "charcoal"))
    for s in (-1, 1):                                         # a handle and a lock on either side
        z = sorted((s * .028, s * .062))
        t.add(m.box(.90, 1.10, .13, .19, *z, "charcoal", bevel=.008), m.box(.955, 1.045, .02, .10, *sorted((s * .045, s * .085)), "ochre", bevel=.01))
    for x in (.095, 1.835):
        t.add(m.box(x, x + .07, 0, 2.305, -.065, .08, "charcoal"))
    t.add(m.box(.05, 1.95, 2.27, 2.62, T, T + .16, "galv_dark", bevel=.03))
    for x in (.03, 1.92):
        t.add(m.box(x, x + .05, 2.25, 2.64, T, T + .172, "charcoal"))
    return _stand(t)


def _end_post(kind):
    def make():
        t = m.Thing("build_post_" + kind, smooth_angle=40, ao_reach=.5, ao_strength=.26)
        t.add(brick_box(0, .2, 0, H, -T, T, seed=31, long=.2, share=.12) if kind == "b" else m.box(0, .2, 0, H, -T, T, OUT[kind]))
        t.add(m.box(0, .2, 0, .12, T, T + .025, "concrete"), m.box(0, .2, 0, .12, -T - .0215, -T, "concrete"))      # its end stays flush: that is its length
        return _stand(t)
    return make


def floor():
    t = m.Thing("build_floor_a", smooth_angle=40, ao_reach=.4, ao_strength=.2)
    t.add(m.box(0, L, 0, .10, -1, 1, "concrete_dark"))
    for i in range(4):
        for k in range(4):
            x, z = i * .5, -1 + k * .5
            t.add(m.box(x + .006, x + .494, .10, .125, z + .006, z + .494, ("cream", "brick_light")[(i + k) % 2]))
    return _stand(t)


def _roof(name, sheet):
    """One slope: 2 m of roof from the ridge down over the front wall. z = 0 is the middle of the front wall."""
    t = m.Thing(name, smooth_angle=35, ao_reach=.5, ao_strength=.24)
    ridge, eave = -2.0, .48
    drop = lambda z: -SLOPE * (z - eave)
    sheet(t, ridge, eave, drop)
    return t


def _slope(z0, z1, low, high, drop, sw, x0=.03, x1=L - .03, tone=0.0):
    """A board or a beam that lies in the slope of the roof, `low` to `high` over the line of the walls."""
    return m.prism([(z0, drop(z0) + low), (z1, drop(z1) + low), (z1, drop(z1) + high), (z0, drop(z0) + high)], x0, x1, sw, axis="x", tone=tone)


def _rafters(ridge, eave, drop, high):
    out = []
    for x in (.5, 1.5):
        out += _slope(ridge, 0.0, high - .115, high, drop, "wood", x - .025, x + .025)
    return out


def roof_sheet():
    def sheet(t, ridge, eave, drop):
        n, waves = 60, 10                                     # round waves, as corrugated iron has them
        wave = [(L * i / n, .0225 - .0225 * math.cos(math.tau * waves * i / n)) for i in range(n + 1)]
        t.add(m.strip(wave, .02, 0, 1, "maroon", lambda x, h, k: (x, .10 + drop(ridge + k * (eave - ridge)) + h, ridge + k * (eave - ridge)), smooth=True))
        t.add(_slope(ridge + .02, eave - .083, .066, .090, drop, "galv"))          # foil under the iron keeps the light and the heat out
        for z in (-1.75, -.95, -.15):
            t.add(_slope(z - .03, z + .03, .016, .066, drop, "wood", .05, L - .05))
            for i in range(0, waves, 2):                      # screws on the crests over every batten
                x = L * (i + .5) / waves
                t.add(m.box(x - .016, x + .016, .138 + drop(z), .158 + drop(z), z - .016, z + .016, "charcoal"))
        t.add(_rafters(ridge + .03, eave, drop, .03))
        t.add(m.box(.03, L - .03, .0, .118, eave - .062, eave - .034, "sign_white"))
    t = _roof("build_roof_sheet_a", sheet)
    t.smooth_angle = 55
    return _stand(t)


def roof_tile():
    def sheet(t, ridge, eave, drop):
        n, wide = 8, L / 6
        rnd = random.Random(12)
        bump = [(0, .030), (.09, .030), (.17, .052), (.30, .064), (.43, .052), (.51, .030)]       # a round roll and a flat pan
        top = [((i + u) * wide, h) for i in range(6) for u, h in bump] + [(L, .030)]
        for r in range(n):                                    # every row lies on the one below it and reaches up under the next
            z1 = ridge + (eave - ridge) * (r + 1) / n
            z0 = ridge + (eave - ridge) * r / n
            up = z0 - (.05 if r else 0)
            row = m.prism([(0, 0), (L, 0)] + top[::-1], up, z1, "tile", axis="z", smooth=True)
            shade = [rnd.uniform(-.05, .05) for _ in range(6)]
            for f in row:
                f.tone = shade[min(5, max(0, int(m.centroid(f.pts)[0] / wide)))] if len(f.pts) == 4 else -.06
                f.pts = [(x, y + .055 + drop(z) + .032 * (z - z0) / (z1 - z0), z) for x, y, z in f.pts]
            t.add(row)
            t.add(_slope(z0 + .12, z0 + .17, .015, .068, drop, "wood"))
        t.add(_rafters(ridge + .03, eave, drop, .03))
        t.add(m.box(.03, L - .03, .0, .100, eave - .062, eave - .034, "sign_white"))
    t = _roof("build_roof_tile_a", sheet)
    t.smooth_angle = 50
    return _stand(t)


def ridge():
    """A rolled ridge cap: a wing down each slope and a round roll on top."""
    t = m.Thing("build_roof_ridge_a", smooth_angle=50, ao_reach=.3, ao_strength=.2)

    def cap(x0, x1, by):
        roll = [(.052 * math.cos(math.radians(a)), .073 + .050 * math.sin(math.radians(a))) for a in range(200, -21, -20)]
        top = [(-.17 - by, .010)] + [(x * (1 + by * 12), y + by) for x, y in roll] + [(.17 + by, .010)]
        return m.prism(top + [(.165, 0), (0, .066), (-.165, 0)], x0, x1, "maroon", axis="x", smooth=True)

    t.add(cap(0, L, 0), cap(.96, 1.04, .004))
    for x in (.18, .55, 1.45, 1.82):
        for s in (-1, 1):
            t.add(m.box(x - .013, x + .013, .022, .052, min(s * .115, s * .141), max(s * .115, s * .141), "charcoal"))
    return _stand(t)


def _gable(kind):
    def make():
        t = m.Thing("build_gable_" + kind, smooth_angle=40, ao_reach=.5, ao_strength=.24)
        ring = [(0, 0), (4.2, 0), (4.2, .02), (2.1, 1.28), (0, .02)]
        vent, r = (2.1, .56), .19
        paint = []
        if kind == "b":
            edge = lambda y: max(0.0, (y - .02) / 1.26 * 2.1)
            paint = courses(4.2, 1.28, holes=[(*vent, r + .05)], left=edge, right=lambda y: 4.2 - edge(y), seed=21)
        t.add(solid(ring, OUT[kind], [m.ngon(*vent, r, 16, 11.25)], paint, reveal="sign_white"))
        for z0, z1 in ((T, T + .022), (-T - .022, -T)):                               # a ring round the hole on both sides
            t.add(m.lathe([(r - .003, z0), (r + .035, z0), (r + .035, z1), (r - .003, z1)], 24, "sign_white", at=(*vent, 0), axis="z"))
        for i in range(4):                                    # sloping slats let the air out and keep the rain off
            y = vent[1] - .125 + .083 * i
            w = math.sqrt(max(.0001, (r + .004) ** 2 - (y - vent[1]) ** 2))
            t.add(m.prism([(-.05, y + .038), (.05, y - .038), (.05, y - .020), (-.05, y + .056)], vent[0] - w, vent[0] + w, "galv_dark", axis="x"))
        return _stand(t)
    return make


def roof_flat():
    """A concrete roof with its waterproofing: silver felt in sheets, turned up against the parapet, and a spout through it."""
    t = m.Thing("build_roof_flat_a", smooth_angle=40, ao_reach=.5, ao_strength=.24)
    t.add(m.box(0, L, 0, .22, -2.0, .22, "concrete"))
    laps = [("galv_dark", [m.rect(.004, z - .02, L - .004, z + .02)]) for z in (.62, 1.22)] + [("galv_dark", [m.rect(x - .02, a, x + .02, b)]) for x, a, b in ((.7, .004, .60), (1.3, .64, 1.20), (.5, 1.24, 1.976))]
    felt = m.painted_wall((0, .242, 0), (1, 0, 0), (0, 0, -1), L, 2.0, "galv", laps, inset=.004)
    base = m.box(0, L, .22, .242, -2.0, 0, "galv")
    keep = [f for f in base if m.norm(m.newell(f.pts))[1] < .9]
    for f in felt:
        f.part = keep[0].part
    t.add(keep + felt)
    t.add(m.box(0, L, .22, .52, 0.0, .22, "cream"), m.box(0, L, .52, .58, -.04, .26, "concrete"))
    t.add(m.prism([(0, .242), (-.10, .242), (-.024, .33), (-.024, .44), (0, .44)], 0, L, "galv", axis="x"))
    t.add(m.box(.90, 1.10, .242, .36, -.095, -.03, "interior"), m.frame(.90, 1.10, .264, .36, -.125, -.02, .022, "galv_dark"))
    t.add(m.box(.90, 1.10, .245, .275, .19, .37, "galv_dark"), m.box(.90, .92, .245, .34, .19, .35, "galv_dark"), m.box(1.08, 1.10, .245, .34, .19, .35, "galv_dark"), m.box(.92, 1.08, .27, .335, .19, .241, "interior"))
    return _stand(t)


def stoep():
    """A red polished stoep in a brick edge, the kind that gets a coat of polish on a Saturday."""
    t = m.Thing("build_stoep_a", smooth_angle=40, ao_reach=.4, ao_strength=.24)
    t.add(brick_box(0, L, 0, .28, 0, 1.6, seed=14, course=.095, long=.29, share=.2, sides="front left right"))
    lines = [("red", [m.rect(.4 * i + .008, .02 + .355 * k + .008, .4 * i + .392, .02 + .355 * k + .347)]) for i in range(5) for k in range(4)]
    t.add(m.prism(m.rect(0, 0, L, 1.445), .28, .345, "maroon", axis="y", paint_hi=dict(regions=lines)))
    n = 16
    for i in range(n):                                        # bricks on edge along the front
        a, b = L * i / n, L * (i + 1) / n
        t.add(m.box(a + (.004 if i else 0), b - (.004 if i < n - 1 else 0), .28, .35, 1.445, 1.64, ("brick_light", "brick", "brick", "brick_light", "brick_dark")[(i * 3) % 5], bevel=.007))
    t.add(m.box(.03, L - .03, .301, .328, 1.466, 1.60, "mortar"))
    return _stand(t)


def steps():
    t = m.Thing("build_steps_a", smooth_angle=40, ao_reach=.4, ao_strength=.24)
    rise, go, edge = .35 / 3, .3, .055
    ring, strip = [(0, 0)], []
    for i in range(3):                                        # one block, a darker strip at the edge of every tread
        y, z = .35 - rise * i, go * (i + 1)
        ring += [(z - go, y), (z - edge, y), (z, y), (z, y - .035)]
        strip.append((z, y))
    ring.append((.9, 0))
    near = lambda c: any((abs(c[1] - y) < .002 and z - edge < c[2] < z) or (abs(c[2] - z) < .002 and y - .035 < c[1] < y) for z, y in strip)
    t.add(m.recolour(m.prism(ring, 0, 1.2, "concrete", axis="x", paint_lo=dict(cuts=()), paint_hi=dict(cuts=())), "charcoal", lambda f, n, c: abs(n[0]) < .5 and near(c)))
    line = lambda z, up: .35 + up - rise / go * (z - .10)     # the rails climb exactly as the steps do
    for x in (.06, 1.14):
        for z, floor_ in ((.10, .35), (.80, .35 - 2 * rise)):
            t.add(m.tube((x, floor_ - .02, z), (x, line(z, .86), z), .021, "charcoal", segments=6), m.box(x - .045, x + .045, floor_ - .01, floor_ + .021, z - .045, z + .045, "charcoal"))
        t.add(m.tube((x, line(.10, .44), .10), (x, line(.80, .44), .80), .014, "charcoal", segments=6))
        t.add(m.path_tube([(x, line(.10, .86), .025), (x, line(.10, .86), .10), (x, line(.80, .86), .80), (x, line(.80, .86), .885)], .024, "charcoal", sides=6, up=(1, 0, 0)))
    return _stand(t)


def pillar():
    t = m.Thing("build_pillar_a", smooth_angle=50, ao_reach=.4, ao_strength=.24)
    t.add(m.box(-.17, .17, 0, .22, -.17, .17, "concrete", bevel=.02), m.lathe([(0, .22), (.13, .22), (.115, 1.4), (.10, 2.52), (0, 2.52)], 14, "sign_white"))
    t.add(m.box(-.15, .15, 2.52, 2.7, -.15, .15, "sign_white", bevel=.02), m.lathe([(0, .22), (.155, .22), (.155, .28), (.13, .31), (0, .31)], 14, "sign_white"), m.lathe([(0, 2.42), (.13, 2.44), (.13, 2.5), (0, 2.52)], 14, "sign_white"))
    return t.settle()


def awning():
    t = m.Thing("build_awning_a", smooth_angle=40, ao_reach=.4, ao_strength=.24)
    n = 8
    for i in range(n):
        x0, x1 = L * i / n, L * (i + 1) / n
        sw = ("red", "sign_white")[i % 2]
        t.add(m.prism([(0, .62), (0, .58), (.98, .20), (.98, 0), (1.01, 0), (1.01, .235)], x0, x1, sw, axis="x"))
    for x in (.06, L - .06):
        t.add(m.path_tube([(x, .10, 0), (x, .17, .99)], .018, "charcoal", sides=5), m.box(x - .04, x + .04, 0.02, .18, 0, .02, "charcoal"))
    return _stand(t)


def signboard():
    t = m.Thing("build_signboard_a", smooth_angle=40, ao_reach=.3, ao_strength=.2)
    t.add(m.box(.04, L - .04, .04, .56, .027, .055, "sign_white"), m.frame(.05, L - .05, .05, .55, .0, .09, .05, "blue"))
    for x in (.3, L - .3):
        t.add(m.path_tube([(x, .58, .04), (x, .78, .04), (x, .80, .34)], .015, "charcoal", sides=5, up=(1, 0, 0)), m.lathe([(0, .02), (.09, -.05), (.07, -.05), (0, 0)], 9, "charcoal", at=(x, .80, .36)))
    return _stand(t)


def chimney():
    """A brick stack that steps out towards its top, two clay pots, and a lead tray where it comes through the roof."""
    t = m.Thing("build_chimney_a", smooth_angle=40, ao_reach=.3, ao_strength=.24)
    row = .105
    t.add(brick_box(-.26, .26, 0, 12 * row, -.20, .20, seed=40, course=row, long=.26, share=.3))
    t.add(brick_box(-.29, .29, 12 * row - .002, 13 * row, -.23, .23, seed=50, course=row, long=.29, share=.5), brick_box(-.32, .32, 13 * row - .002, 14 * row, -.26, .26, seed=60, course=row, long=.32, share=.5))
    t.add(m.prism([(-.33, 14 * row - .003), (.33, 14 * row - .003), (.33, 14 * row + .035), (.25, 14 * row + .085), (-.25, 14 * row + .085), (-.33, 14 * row + .035)], -.27, .27, "concrete"))
    top = 14 * row + .08
    for x in (-.13, .13):
        t.add(m.lathe([(0, top - .01), (.088, top - .01), (.088, top + .02), (.074, top + .03), (.066, top + .24), (.084, top + .25), (.084, top + .285), (.056, top + .285), (.050, top + .16), (0, top + .16)], 12, "tile", at=(x, 0, 0), colours=["tile"] * 7 + ["black"] * 2))
    t.add(m.box(-.33, .33, 0, .035, -.27, .27, "galv"), m.box(-.285, .285, .03, .15, -.225, .225, "galv"))
    return t.settle()


THINGS = {
    "build_wall_plain_a": _plain("a"), "build_wall_plain_b": _plain("b"), "build_wall_window_a": _window("a"), "build_wall_window_b": _window("b"),
    "build_wall_door_a": _door("a"), "build_wall_door_b": _door("b"), "build_wall_shopfront_a": shopfront, "build_wall_shutter_a": shutter,
    "build_post_a": _end_post("a"), "build_post_b": _end_post("b"), "build_floor_a": floor, "build_roof_sheet_a": roof_sheet, "build_roof_tile_a": roof_tile,
    "build_roof_ridge_a": ridge, "build_roof_flat_a": roof_flat, "build_gable_a": _gable("a"), "build_gable_b": _gable("b"), "build_stoep_a": stoep,
    "build_steps_a": steps, "build_pillar_a": pillar, "build_awning_a": awning, "build_signboard_a": signboard, "build_chimney_a": chimney,
}
