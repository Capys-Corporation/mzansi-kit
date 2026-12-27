"""Road tiles, the traffic cone and the barrier board.

A tile is one closed solid. Its top is cut into flat cells, each with a colour and a height;
markings are cells in the road's own surface, so nothing lies on top of anything else. The sides
of every tile are cut the same way (facts/road.py), so any two sides of a kind meet exactly.
"""
import math

from kit import mesh as m
from facts import road as R

HALF = R.TILE / 2
ROAD, PAVE = R.ROAD_Y, R.PAVE_Y
FACE_AT = R.ROAD_HALF                       # the kerb face
BACK_AT = R.ROAD_HALF + R.KERB              # where the pavement starts
ROUND = 1.2                                 # radius of the kerb round a junction corner
C = FACE_AT + ROUND                         # centre of that rounding, both ways
STOP_AT = (C + 0.06, C + 0.36)              # the stop line, measured from the tile's middle

# what a cell is: swatch, height, painted lighter (+) or darker (-)
ASPHALT = ("charcoal", ROAD, -0.20)
YELLOW = ("yellow", ROAD, -0.10)
WHITE = ("sign_white", ROAD, -0.06)
GRATE = ("galv_dark", ROAD, -0.14)
PAVING = ("concrete", PAVE, -0.14)
KERBING = ("white", PAVE, -0.10)


# ---------------------------------------------------------------- the tile builder
def _cell(ring, kind):
    return ([(round(x, 5), round(z, 5)) for x, z in ring], kind)


def _rect(x0, x1, z0, z1, kind):
    return _cell([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], kind)


def _upward(ring):
    """Order a ring (x, z) so that its face looks up."""
    turn = sum((ring[i][1] - ring[(i + 1) % len(ring)][1]) * (ring[i][0] + ring[(i + 1) % len(ring)][0])
               for i in range(len(ring)))
    return ring if turn > 0 else ring[::-1]


def _conform(cells):
    """Give every cell the corners its neighbours have on its sides, so no edge ends in mid side."""
    corners = sorted({p for ring, _ in cells for p in ring})
    out = []
    for ring, kind in cells:
        ring = _upward(ring)
        full = []
        for i, a in enumerate(ring):
            b = ring[(i + 1) % len(ring)]
            dx, dz = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dz)
            if length < 1e-9:
                continue
            between = []
            for p in corners:
                along = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / length
                if 1e-4 < along < length - 1e-4 and abs((p[0] - a[0]) * dz - (p[1] - a[1]) * dx) / length < 2e-5:
                    between.append((along, p))
            full.append(a)
            full.extend(p for _, p in sorted(between))
        out.append((full, kind))
    return out


def _cut(ring):
    """Triangles of a simple ring, also when several corners lie on one straight side."""
    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    sign = 1.0 if sum(ring[i][0] * ring[(i + 1) % len(ring)][1] - ring[(i + 1) % len(ring)][0] * ring[i][1]
                      for i in range(len(ring))) > 0 else -1.0
    left, out = list(ring), []
    while len(left) > 3:
        best, score = None, 0.0
        for k in range(len(left)):
            a, b, c = left[k - 1], left[k], left[(k + 1) % len(left)]
            twice = sign * area(a, b, c)
            if twice <= 1e-7:
                continue
            if any(all(sign * area(u, v, p) >= -1e-7 for u, v in ((a, b), (b, c), (c, a)))
                   for p in left if p not in (a, b, c)):
                continue
            longest = max(math.dist(a, b), math.dist(b, c), math.dist(c, a))
            if twice / longest ** 2 > score:                    # the plumpest ear first: no slivers
                best, score = k, twice / longest ** 2
        if best is None:
            raise ValueError("cannot cut this cell into triangles: %s" % (ring,))
        out.append((left[best - 1], left[best], left[(best + 1) % len(left)]))
        left.pop(best)
    out.append(tuple(left))
    return out


def _solid(cells):
    """Cells to a closed solid standing on y = 0."""
    cells = _conform(cells)
    part = m.new_part()
    faces = []

    def face(pts, sw, tone):
        faces.append(m.Face(pts, sw, tone, "main", False, part))

    edges = {}
    for ring, kind in cells:
        for i, a in enumerate(ring):
            edges[(a, ring[(i + 1) % len(ring)])] = kind
    for ring, (sw, y, tone) in cells:
        for tri in _cut(ring):
            face([(x, y, z) for x, z in tri], sw, tone)
    rim = []
    for (a, b), (sw, y, tone) in edges.items():
        other = edges.get((b, a))

        def wall(low, high, sw=sw, tone=tone):
            face([(a[0], low, a[1]), (b[0], low, b[1]), (b[0], high, b[1]), (a[0], high, a[1])], sw, tone)

        if other is None:                                       # the side of the tile
            rim.append(a)
            wall(0.0, ROAD)
            if y > ROAD:
                wall(ROAD, y)
        elif other[1] < y:                                      # the kerb face
            wall(other[1], y, KERBING[0], KERBING[2])
    rim.sort(key=lambda p: math.atan2(p[1], p[0]))
    for i, a in enumerate(rim):
        b = rim[(i + 1) % len(rim)]
        under = [(0.0, 0.0, 0.0), (a[0], 0.0, a[1]), (b[0], 0.0, b[1])]
        if m.newell(under)[1] > 0:
            under.reverse()
        face(under, "concrete_dark", 0.0)
    return faces


def _tile(name, cells):
    t = m.Thing(name, smooth_angle=30, ao_reach=0.05, ao_strength=0.0)   # even colour, so no seams show
    t.add(_solid(cells))
    return t.settle()


# ---------------------------------------------------------------- pieces of road
def _split(a, b, marks, on, off):
    """[a, b] cut at the ends of `marks`: (from, to, on inside a mark, off outside)."""
    cuts = sorted({a, b} | {v for pair in marks for v in pair if a < v < b})
    return [(p, q, on if any(lo <= (p + q) / 2 <= hi for lo, hi in marks) else off) for p, q in zip(cuts, cuts[1:])]


def _bands(sign):
    """The bands of one half of a straight road, from the centre line out to the tile's edge."""
    lo, hi = R.EDGE_LINE
    return [(sign * z0, sign * z1, kind) for z0, z1, kind in
            ((R.LINE_HALF, lo, ASPHALT), (lo, hi, YELLOW), (hi, FACE_AT, ASPHALT), (FACE_AT, BACK_AT, KERBING),
             (BACK_AT, HALF, PAVING))]


def _half_straight(sign, centre, stops=(), drains=()):
    """The half of a straight road along x on the +z (sign 1) or -z (sign -1) side.
    centre: where the centre line is painted. stops: stop lines on this half, as (x0, x1)."""
    cells = []
    for x0, x1, kind in _split(-HALF, HALF, centre, WHITE, ASPHALT):
        cells.append(_rect(x0, x1, 0.0, sign * R.LINE_HALF, kind))
    for z0, z1, kind in _bands(sign):
        if kind == ASPHALT and abs(z1) == FACE_AT:                        # the gutter: storm water drains
            for x0, x1, k in _split(-HALF, HALF, drains, GRATE, ASPHALT):
                cells.append(_rect(x0, x1, z0, z1, k))
        elif kind == ASPHALT and abs(z0) == R.LINE_HALF:                  # the lane: stop lines cross it
            for x0, x1, k in _split(-HALF, HALF, stops, WHITE, ASPHALT):
                cells.append(_rect(x0, x1, z0, z1, k))
        else:
            cells.append(_rect(-HALF, HALF, z0, z1, kind))
    return cells


DASHES = ((-5.0, -3.0), (-1.0, 1.0), (3.0, 5.0))       # 2 m and 2 m; 1 m of gap at each end of a tile


DRAINS = ((-2.3, -1.7), (1.7, 2.3))


def straight():
    return _tile("road_tile_straight_a", _half_straight(1, DASHES, drains=DRAINS) +
                 _half_straight(-1, DASHES, drains=DRAINS))


def crossing():
    """A straight tile with a zebra crossing and a stop line on each side of it."""
    cells = []
    bars = [(c - 0.3, c + 0.3) for c in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5)]
    xs = (-HALF, -5.75, -2.6, -2.3, -1.6, 1.6, 2.3, 2.6, 5.75, HALF)
    zs = sorted({s * v for s in (1, -1) for v in (0.0, R.LINE_HALF, R.EDGE_LINE[0], R.EDGE_LINE[1], FACE_AT, BACK_AT,
                                                  HALF)} | {v for pair in bars for v in pair})
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            x, z = (x0 + x1) / 2, (z0 + z1) / 2
            d = abs(z)
            if d > BACK_AT:
                kind = PAVING
            elif d > FACE_AT:
                kind = KERBING
            elif R.EDGE_LINE[0] < d < R.EDGE_LINE[1]:
                kind = YELLOW
            elif abs(x) < 1.6 and any(a < z < b for a, b in bars):
                kind = WHITE
            elif d < R.LINE_HALF and 2.6 < abs(x) < 5.75:
                kind = WHITE                                      # solid centre line up to the crossing
            elif 2.3 < abs(x) < 2.6 and d < R.EDGE_LINE[0] and (z < 0) == (x < 0):
                kind = WHITE                                      # stop line on the left of each approach
            else:
                kind = ASPHALT
            cells.append(_rect(x0, x1, z0, z1, kind))
    return _tile("road_tile_crossing_a", cells)


def _arc(cx, cz, r, degrees):
    return [(cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))) for a in degrees]


def _quadrant(sx, sz, x_arm, z_arm):
    """One corner of a junction. x_arm / z_arm: what the road leaving along x / z carries.
    Built for the corner at +x +z, then mirrored by sx and sz."""
    lo, hi = R.EDGE_LINE
    cells = []
    quarter = [180 + 15 * i for i in range(7)]                    # from the z arm round to the x arm
    radii = (ROUND - R.KERB, ROUND, C - hi, C - lo)
    inner, face, y0, y1 = (_arc(C, C, r, quarter) for r in radii)
    for i in range(6):
        for low, high, kind in ((inner, face, KERBING), (face, y0, ASPHALT), (y0, y1, YELLOW)):
            cells.append(_cell([low[i], low[i + 1], high[i + 1], high[i]], kind))
    cells.append(_cell(inner + [(HALF, BACK_AT), (HALF, HALF), (BACK_AT, HALF)], PAVING))
    # the middle of the junction, inside the yellow line
    h = R.LINE_HALF
    stops = (STOP_AT[0], STOP_AT[1])
    middle = WHITE if any(lo0 <= h / 2 <= hi0 for lo0, hi0 in x_arm["centre"]) else ASPHALT
    cells.append(_rect(0.0, h, 0.0, h, middle))
    body = [(h, h), (C, h), (C, lo)] + y1[::-1][1:-1] + [(lo, C), (h, C)]
    cells.append(_cell(body, ASPHALT))
    for a, b, kind in _split(h, C, x_arm["centre"], WHITE, ASPHALT):
        cells.append(_rect(a, b, 0.0, h, kind))
    for a, b, kind in _split(h, C, z_arm["centre"], WHITE, ASPHALT):
        cells.append(_rect(0.0, h, a, b, kind))
    # the two arms beyond the rounding
    for arm, turn in ((z_arm, False), (x_arm, True)):
        def rect(a0, a1, b0, b1, kind, turn=turn):                # a: across the arm, b: along it
            return _rect(b0, b1, a0, a1, kind) if turn else _rect(a0, a1, b0, b1, kind)

        for a0, a1, kind in ((0.0, h, None), (h, lo, "lane"), (lo, hi, YELLOW), (hi, FACE_AT, ASPHALT),
                             (FACE_AT, BACK_AT, KERBING)):
            if kind is None:
                for b0, b1, k in _split(C, HALF, arm["centre"], WHITE, ASPHALT):
                    cells.append(rect(a0, a1, b0, b1, k))
            elif kind == "lane":
                for b0, b1, k in _split(C, HALF, [stops] if arm.get("stop") else [], WHITE, ASPHALT):
                    cells.append(rect(a0, a1, b0, b1, k))
            else:
                cells.append(rect(a0, a1, C, HALF, kind))
    return [_cell([(sx * x, sz * z) for x, z in ring], kind) for ring, kind in cells]


def _stops_here(sx, sz, along):
    """Traffic keeps left: which corner holds the stop line of each approach."""
    return (sx != sz) if along == "z" else (sx == sz)


SOLID = ((STOP_AT[1], 5.75),)           # the solid centre line that runs up to a stop line


def cross():
    cells = []
    for sx in (1, -1):
        for sz in (1, -1):
            cells += _quadrant(sx, sz, dict(centre=SOLID, stop=_stops_here(sx, sz, "x")),
                               dict(centre=SOLID, stop=_stops_here(sx, sz, "z")))
    return _tile("road_tile_cross_a", cells)


def tee():
    """The through road runs along x; the side road leaves towards +z and must stop."""
    cells = []
    for sx in (1, -1):
        through = dict(centre=((0.0, 1.0), (3.0, 5.0)))
        cells += _quadrant(sx, 1, through, dict(centre=SOLID, stop=_stops_here(sx, 1, "z")))
    cells += _half_straight(-1, DASHES)
    return _tile("road_tile_tee_a", cells)


def corner():
    """A bend that joins the side at -x to the side at +z, round the corner (-6, +6)."""
    lo, hi = R.EDGE_LINE
    mid = HALF                                                    # the centre of the road bends on this radius
    breaks = [0.0, 6.75, 13.5, 24.0, 34.5, 45.0, 55.5, 66.0, 76.5, 83.25, 90.0]
    dashed = ((13.5, 34.5), (55.5, 76.5))

    def at(r, a):
        return (-HALF + r * math.sin(math.radians(a)), HALF - r * math.cos(math.radians(a)))

    radii = [0.0, mid - BACK_AT, mid - FACE_AT, mid - hi, mid - lo, mid - R.LINE_HALF, mid + R.LINE_HALF, mid + lo,
             mid + hi, mid + FACE_AT, mid + BACK_AT]
    kinds = [PAVING, KERBING, ASPHALT, YELLOW, ASPHALT, None, ASPHALT, YELLOW, ASPHALT, KERBING]
    cells = []
    for a0, a1 in zip(breaks, breaks[1:]):
        for r0, r1, kind in zip(radii, radii[1:], kinds):
            if kind is None:
                kind = WHITE if any(p <= a0 and a1 <= q for p, q in dashed) else ASPHALT
            ring = [at(r0, a0), at(r1, a0), at(r1, a1), at(r0, a1)] if r0 else [at(0.0, 0.0), at(r1, a0), at(r1, a1)]
            cells.append(_cell(ring, kind))
        cells.append(_cell([(HALF, -HALF), at(radii[-1], a1), at(radii[-1], a0)], PAVING))
    far = radii[-1]
    cells.append(_cell([(HALF, -HALF), (-HALF, -HALF), at(far, 0.0)], PAVING))
    cells.append(_cell([(HALF, -HALF), at(far, 90.0), (HALF, HALF)], PAVING))
    return _tile("road_tile_corner_a", cells)


# ---------------------------------------------------------------- cone and barrier
def cone():
    t = m.Thing("road_cone_a", smooth_angle=50, ao_reach=0.15, ao_strength=0.28)
    t.add(m.box(-0.20, 0.20, 0.0, 0.055, -0.20, 0.20, "black", bevel=0.018))
    heights = (0.05, 0.11, 0.30, 0.44, 0.52, 0.62, 0.74)
    radius = lambda y: 0.150 + (0.034 - 0.150) * (y - 0.05) / 0.69
    colours = ("orange", "orange", "sign_white", "orange", "sign_white", "orange")
    profile = [(radius(y), y) for y in heights]
    profile = [(0.0, 0.05)] + profile + [(0.0, 0.75)]
    t.add(m.lathe(profile, 12, "orange", colours=("orange",) + colours + ("orange",), smooth=True))
    return t.settle()


def _clip(poly, x0, y0, x1, y1):
    """The part of a polygon inside a rectangle."""
    for axis, limit, keep in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for i, p in enumerate(poly):
            q = poly[i - 1]
            here, last = keep * (p[axis] - limit) >= 0, keep * (q[axis] - limit) >= 0
            if here != last:
                k = (limit - q[axis]) / (p[axis] - q[axis])
                out.append((q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k))
            if here:
                out.append(p)
        poly = out
        if not poly:
            break
    return poly


def _striped(x0, y0, x1, y1, z0, z1, lean):
    """A board with red and white slanted stripes on its front and its back."""
    inner = (x0 + 0.015, y0 + 0.015, x1 - 0.015, y1 - 0.015)
    paint = [("sign_white", [m.rect(*inner)])]
    step, tall = 0.36, y1 - y0
    x = x0 - tall
    while x < x1 + tall:
        stripe = [(x, y0), (x + step / 2, y0), (x + step / 2 + lean * tall, y1), (x + lean * tall, y1)]
        cut = _clip(stripe, *inner)
        if len(cut) >= 3 and abs(sum(cut[i][0] * cut[(i + 1) % len(cut)][1] - cut[(i + 1) % len(cut)][0] * cut[i][1]
                                     for i in range(len(cut)))) > 0.004:
            paint.append(("sign_red", [cut]))
        x += step
    return m.prism(m.rect(x0, y0, x1, y1), z0, z1, "sign_white", axis="z", paint_hi=dict(regions=paint), paint_lo=dict(regions=paint))


def barrier():
    t = m.Thing("road_barrier_a", smooth_angle=45, ao_reach=0.2, ao_strength=0.28)
    t.add(_striped(-1.0, 0.76, 1.0, 1.04, -0.02, 0.02, 0.9))
    t.add(_striped(-1.0, 0.38, 1.0, 0.56, -0.02, 0.02, 0.9))
    for x in (-0.78, 0.78):
        t.add(m.box(x - 0.035, x + 0.035, 0.04, 1.02, -0.060, -0.015, "galv_dark"))
        t.add(m.bar((x, 0.70, -0.05), (x, 0.06, -0.24), 0.022, "galv_dark"))
        t.add(m.box(x - 0.09, x + 0.09, 0.0, 0.07, -0.30, 0.25, "black", bevel=0.02))
    return t.settle()


THINGS = {"road_tile_straight_a": straight, "road_tile_corner_a": corner, "road_tile_tee_a": tee,
          "road_tile_cross_a": cross, "road_tile_crossing_a": crossing, "road_cone_a": cone,
          "road_barrier_a": barrier}
