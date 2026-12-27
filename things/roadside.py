"""More road tiles, on tar and on gravel, and what stands beside a road, in metres.

A tile is one closed solid, made like the tar tiles in road.py: its top is cut into cells and every marking is a cell, so
nothing lies on top of anything else. Here a cell may also slope, for ruts, banks and ramps. What the sides of a gravel
tile look like is in facts/roadside.py.
"""
import math
import random

from facts import road as R
from facts import roadside as G
from kit import mesh as m
from things.housing import loft, ribbon
from things.road import ASPHALT, GRATE, HALF, KERBING, PAVING, ROAD, PAVE, WHITE, YELLOW, _cell, _conform, _cut


# ---------------------------------------------------------------- ground that may slope
def _solid(cells, under="concrete_dark"):
    """Cells to a closed solid on y = 0. A cell is (ring, (swatch, height, tone[, swatch and tone of its upright side])),
    and its height is a number or a function of (x, z)."""
    cells = _conform(cells)
    part, faces = m.new_part(), []
    level = lambda kind, p: round(kind[1](*p) if callable(kind[1]) else kind[1], 5)
    edges, tall = {}, {}
    for ring, kind in cells:
        for i, a in enumerate(ring):
            edges[(a, ring[(i + 1) % len(ring)])] = kind
            tall.setdefault(a, {0.0}).add(level(kind, a))

    def face(pts, sw, tone):
        faces.append(m.Face(pts, sw, tone, "main", False, part))

    def wall(a, b, low, high, sw, tone):
        """An upright side from a to b. It keeps every corner that other cells have on its two ends."""
        one, two = ([p + (y,) for y in sorted(tall[p]) if lo - 1e-6 <= y <= hi + 1e-6] for p, lo, hi in ((a, low[0], high[0]), (b, low[1], high[1])))
        i = j = 0
        spot = lambda p: (p[0], p[2], p[1])
        while i < len(one) - 1 or j < len(two) - 1:
            if j == len(two) - 1 or (i < len(one) - 1 and one[i + 1][2] - one[0][2] <= two[j + 1][2] - two[0][2]):
                face([spot(one[i]), spot(two[j]), spot(one[i + 1])], sw, tone)
                i += 1
            else:
                face([spot(one[i]), spot(two[j]), spot(two[j + 1])], sw, tone)
                j += 1

    for ring, kind in cells:
        for tri in _cut(ring):
            face([(p[0], level(kind, p), p[1]) for p in tri], kind[0], kind[2])
    rim = []
    for (a, b), kind in edges.items():
        other, high = edges.get((b, a)), (level(kind, a), level(kind, b))
        side = kind[3:] or (kind[0], kind[2])
        if other is None:
            rim.append(a)
            wall(a, b, (0.0, 0.0), high, *side)
        else:
            low = (level(other, a), level(other, b))
            if low[0] < high[0] - 1e-6 or low[1] < high[1] - 1e-6:
                wall(a, b, low, high, *side)
    rim.sort(key=lambda p: math.atan2(p[1], p[0]))
    for i, a in enumerate(rim):
        b = rim[(i + 1) % len(rim)]
        low = [(0.0, 0.0, 0.0), (a[0], 0.0, a[1]), (b[0], 0.0, b[1])]
        face(low[::-1] if m.newell(low)[1] > 0 else low, under, 0.0)
    return faces


def _painted(regions, kinds, base, sides=()):
    """The square of a tile with painted regions, later ones on top: [(key, [ring, hole ...])]. sides: the places along a
    side, as (side, [metres from its middle]), where something reaches the edge."""
    marks = {s: sorted({v for v in at if abs(v) < HALF}) for s, at in sides}
    ring = []
    for s, put, way in (("+z", lambda v: (v, HALF), 1), ("+x", lambda v: (HALF, v), -1), ("-z", lambda v: (v, -HALF), -1), ("-x", lambda v: (-HALF, v), 1)):
        ring.append(put(-HALF * way))
        ring += [put(v) for v in marks.get(s, [])[::way]]
    return [_cell(tri, kinds[key]) for tri, key in m.paint_triangles(ring, base, regions)]


def _finish(name, *groups):
    t = m.Thing(name, smooth_angle=30, ao_reach=.05, ao_strength=0.0)      # even colour, so no seams show
    t.add(*groups)
    low = min(p[1] for faces in t.nodes.values() for f in faces for p in f.pts)
    if low < -1e-6:
        raise ValueError("%s: something reaches %.3f m under the tile and would lift it" % (name, -low))
    return t.settle()


def _meets(faces, sides):
    """Stop the build when a side is not cut as the table says. sides: {side: half of its profile}; the others are level
    with the pavement from end to end."""
    for s in ("+x", "-x", "+z", "-z"):
        axis, sign, table = (0 if s[1] == "x" else 2), (1 if s[0] == "+" else -1), sides.get(s, ((0.0, HALF, PAVE, PAVE, None),))
        for f in faces:
            if m.norm(m.newell(f.pts))[1] < .5:
                continue
            on = [p for p in f.pts if abs(p[axis] - sign * HALF) < 1e-6]
            if len(on) < 2:
                continue
            mid = abs(sum(p[2 - axis] for p in on)) / len(on)
            a, b, ya, yb, sw = next(r for r in table if r[0] <= mid <= r[1])
            for p in on:
                d = abs(p[2 - axis])
                if not a - 1e-4 <= d <= b + 1e-4 or abs(p[1] - ya - (yb - ya) * (d - a) / (b - a)) > 2e-4 or sw not in (None, f.sw):
                    raise ValueError("side %s does not meet at %.3f: %.4f %s" % (s, d, p[1], f.sw))


def _dist(p, line):
    """How far p lies from a bent line."""
    best = 1e9
    for a, b in zip(line, line[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        k = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz)))
        best = min(best, math.hypot(p[0] - a[0] - k * dx, p[1] - a[1] - k * dz))
    return best


def _band(line, half, more=(0.0, 0.0)):
    """A bent line as wide as twice `half`; more: how far it runs on, to a point, past its two ends."""
    left, right = [], []
    for i, p in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = (-(b[1] - a[1]) / d * half, (b[0] - a[0]) / d * half)
        left.append((p[0] + n[0], p[1] + n[1]))
        right.append((p[0] - n[0], p[1] - n[1]))
    out = []
    for (p, q), by in (((line[0], line[1]), more[0]), ((line[-1], line[-2]), more[1])):
        d = math.dist(p, q)
        out.append([(p[0] + (p[0] - q[0]) / d * by, p[1] + (p[1] - q[1]) / d * by)] if by else [])
    return left + out[1] + right[::-1] + out[0]


# ---------------------------------------------------------------- gravel
GRAVEL = {"verge": ("thatch", PAVE, -.10), "dry": ("thatch", PAVE, -.03), "bare": ("thatch", PAVE, -.18), "bank": ("brick_light", None, -.31),
          "road": ("brick_light", None, -.19), "loose": ("brick_light", None, -.12), "rim": ("brick_light", None, -.25), "rut": ("brick_light", None, -.30)}
CUTS = sorted({s * v for s in (1, -1) for r in G.RUTS for v in (r - G.RIM, r - G.RUT, r + G.RUT, r + G.RIM)} | {s * v for s in (1, -1) for v in (G.GRAVEL_HALF, G.GRAVEL_HALF + G.BANK)})


def _gravel(name, edges, ruts, sides, spots=(), verge=(), extra=(), fade=(), keep=lambda p: 1.0):
    """edges: rings of the road and of its bank; ruts: bent lines; spots, verge: patches as rings.
    fade: the ruts that end inside the tile; keep(point): how much of the relief is left there."""
    road, bank = edges

    def high(x, z):
        p = (x, z)
        if not (m._inside(p, [bank]) or _dist(p, bank + bank[:1]) < 2e-4):
            return PAVE
        out = _dist(p, road + road[:1])
        far = min(_dist(p, line) for line in ruts)
        y = ROAD + (G.LOOSE_Y - ROAD) * min(1.0, max(0.0, (far - G.RUT) / (G.RIM - G.RUT))) * keep(p)
        if out < 2e-4 or m._inside(p, [road]):
            return y
        return y + (PAVE - y) * out / (out + _dist(p, bank + bank[:1]))

    kinds = {k: (sw, y if y is not None else high, tone) for k, (sw, y, tone) in GRAVEL.items()}
    regions = [(k, [r]) for k, r in verge] + [("bank", [bank]), ("road", [road])] + [("loose", [r]) for r in spots]
    more = lambda i, by: (by + .5, by + .5) if i in fade else (0.0, 0.0)
    regions += [("rim", [_band(line, G.RIM, more(i, G.RIM + .30))]) for i, line in enumerate(ruts)]
    regions += [("rut", [_band(line, G.RUT, more(i, G.RUT))]) for i, line in enumerate(ruts)]
    body = _solid(_painted(regions, kinds, "verge", [(s, CUTS) for s in sides]), "wood_dark")
    _meets(body, {s: G.GRAVEL_SIDE for s in sides})
    return _finish(name, body, *extra)


def _lead(line, by=.22):
    """A line that leaves the tile square to its side, so that its ends are cut where the next tile takes over."""
    def inward(p):
        return (p[0] - math.copysign(by, p[0]), p[1]) if abs(abs(p[0]) - HALF) < 1e-6 else (p[0], p[1] - math.copysign(by, p[1]))
    return [line[0], inward(line[0])] + line[1:-1] + [inward(line[-1]), line[-1]]


def _patch(at, u, d, long, wide, rnd, n=9):
    """An uneven patch round (u, d), long along the road. at(u, d) places a point."""
    turn = rnd.uniform(0, 1)
    out = []
    for i in range(n):
        a, k = math.tau * (i + turn) / n, rnd.uniform(.72, 1.0)
        out.append(at(u + long * k * math.cos(a), d + wide * k * math.sin(a)))
    return out


def _tuft(x, z, seed, k=1.0, y=PAVE):
    """A tuft of dry veld grass: spikes that lean outwards."""
    rnd, out = random.Random(seed), []
    for i in range(9):
        a, lean = i * 2.4 + rnd.uniform(-.3, .3), (.05 + .016 * i) * k
        h, w = rnd.uniform(.20, .30) * k * (1 - .04 * i), .026 * k
        c, s = math.cos(a), math.sin(a)
        foot = [(x + .30 * lean * c + w * math.cos(a + q), y - .01, z + .30 * lean * s + w * math.sin(a + q)) for q in (0, 2.1, 4.2)]
        top, part = (x + 2.1 * lean * c, y + h, z + 2.1 * lean * s), m.new_part()
        sw = ("sand", "thatch", "leaf", "sand", "lime")[i % 5]
        out += m.outward([m.Face(f, sw, -.04, "main", False, part) for f in (foot[::-1], [foot[0], foot[1], top], [foot[1], foot[2], top], [foot[2], foot[0], top])])
    return out


def _stones(places, seed=1, y=PAVE, sws=("ash", "brick_light", "concrete_dark", "wood")):
    rnd, out = random.Random(seed), []
    for i, (x, z, r) in enumerate(places):
        r *= 1.35
        out += m.blob((x, y + r * .28, z), (r, r * rnd.uniform(.55, .75), r * rnd.uniform(.75, 1.0)), sws[i % len(sws)], subdiv=0, jitter=.16, seed=seed * 50 + i)
    return out


def _wander(u, by, k, shift=0.0):
    """Nothing in a road is dead straight. By the edge of a tile it is, so that the next tile joins on."""
    free = min(1.0, max(0.0, (HALF - .7 - abs(u)) / 2.6))
    return by * free * free * (3 - 2 * free) * math.sin(k * u + shift)


ALONG = (-6, -5.3, -4.4, -3.4, -2.3, -1.2, 0, 1.2, 2.3, 3.4, 4.4, 5.3, 6)
RUT_AT = [s * r for s in (1, -1) for r in G.RUTS]


def gravel_straight():
    rnd = random.Random(5)
    rows = lambda half, by, k: [[(u, s * (half + _wander(u, by, k, s))) for u in ALONG[::s]] for s in (1, -1)]
    road, bank = (a + b for a, b in (rows(G.GRAVEL_HALF, .10, 1.7), rows(G.GRAVEL_HALF + G.BANK, .16, 1.15)))
    ruts = [[(u, d + _wander(u, .07, .9, d)) for u in ALONG] for d in RUT_AT]
    at = lambda u, d: (u, d)
    spots = [_patch(at, u, d, rnd.uniform(.5, .95), w, rnd) for u, d, w in ((-3.9, 0, .28), (.4, .05, .30), (3.8, -.04, .26), (-1.9, 1.66, .20), (2.6, 1.64, .20), (-3.4, -1.66, .20), (1.5, -1.66, .22), (-.6, 3.05, .16), (3.9, 3.08, .16), (-4.2, -3.06, .15), (.2, -3.1, .16))]
    verge = [(k, _patch(at, u, d, a, b, rnd, 8)) for k, u, d, a, b in (("dry", -3.6, 5.0, 1.3, .5), ("bare", .6, 5.05, .9, .42), ("dry", 3.9, 5.1, 1.1, .45), ("bare", -4.3, -5.0, .8, .40), ("dry", -.9, -5.1, 1.4, .45), ("bare", 3.6, -5.0, 1.0, .42))]
    extra = [_tuft(x, z, i, k) for i, (x, z, k) in enumerate(((-4.6, 5.0, 1.0), (-2.6, 4.7, .8), (2.7, 5.3, 1.05), (4.9, 4.8, .8), (-2.2, -5.3, 1.05), (-.2, -4.75, .8), (4.9, -5.3, .9)))]
    extra.append(_stones(((-1.0, 4.75, .11), (-.72, 4.95, .07), (.9, 5.2, .09), (1.7, 4.6, .07), (-3.6, -4.8, .12), (-3.9, -5.25, .08), (3.1, -4.75, .10), (3.9, -5.2, .07), (-5.2, 4.7, .06), (1.6, -4.9, .06)), 3))
    extra.append(_stones(((-2.6, 3.22, .05), (1.2, 3.2, .045), (2.2, -3.2, .05), (-1.7, -3.15, .04), (-4.9, 0.05, .04), (2.1, .06, .035)), 4, G.LOOSE_Y))
    return _gravel("road_tile_gravel_straight_a", (road, bank), ruts, ("+x", "-x"), spots, verge, extra)


def gravel_corner():
    """The bend joins the side at -x to the side at +z, like the tar one."""
    rnd = random.Random(8)

    def at(u, d):                                             # u: 0 to 90 degrees round the corner, d: outwards from the middle of the road
        a = math.radians(u)
        return (-HALF + (HALF + d) * math.sin(a), HALF - (HALF + d) * math.cos(a))

    turn = [0, 7.5, 15, 22.5, 30, 37.5, 45, 52.5, 60, 67.5, 75, 82.5, 90]
    wave = lambda u, by, k, shift=0.0: _wander((u - 45) / 7.5, by, k, shift)
    ring = lambda half, by, k: [at(u, half + wave(u, by, k)) for u in turn] + [at(u, -half - wave(u, by * .5, k, 1)) for u in turn[::-1]]
    ruts = [_lead([at(u, d + wave(u, .06, .9, d)) for u in turn]) for d in RUT_AT]
    spots = [_patch(lambda u, d: at(u / (HALF + d) * 57.3, d), math.radians(u) * (HALF + d), d, rnd.uniform(.45, .8), w, rnd) for u, d, w in ((22, 0, .27), (62, .03, .28), (15, 1.66, .20), (44, 1.66, .20), (72, 1.65, .20), (32, 3.05, .16), (60, 3.08, .16), (35, -1.66, .20), (68, -1.66, .20))]
    verge = [(k, _patch(lambda x, z: (x, z), x, z, a, b, rnd, 8)) for k, x, z, a, b in (("dry", 4.2, -4.3, 1.1, .8), ("bare", 2.4, -5.0, .7, .45), ("bare", 5.1, -1.7, .4, .8), ("dry", -5.3, 5.3, .4, .35))]
    extra = [_tuft(x, z, 20 + i, k) for i, (x, z, k) in enumerate(((3.1, -4.4, 1.05), (4.9, -3.1, 1.0), (5.1, -5.2, .9), (1.3, -5.4, .8), (-5.5, 5.2, .75)))]
    extra.append(_stones(((3.6, -3.2, .13), (3.95, -3.45, .09), (2.2, -4.7, .09), (4.6, -4.6, .15), (4.85, -4.3, .08), (5.3, -1.2, .07), (-4.9, 5.4, .06)), 6))
    extra.append(_stones([(*at(u, d), r) for u, d, r in ((25, 3.2, .05), (48, 3.22, .045), (70, 3.2, .05), (45, .05, .04), (80, -3.2, .04))], 7, G.LOOSE_Y))
    return _gravel("road_tile_gravel_corner_a", (ring(G.GRAVEL_HALF, .08, 1.0), ring(G.GRAVEL_HALF + G.BANK, .12, .8)), ruts, ("-x", "+z"), spots, verge, extra)


def _arc(cx, cz, r, a, b, n):
    return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cz + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def gravel_tee():
    """The through road runs along x, the side road leaves towards +z. Its ruts part to the left and to the right."""
    rnd = random.Random(12)
    C, turn = 5.3, C_TURN
    def ring(out, by):
        r = C - G.GRAVEL_HALF - out                           # the banks round the two corners bend about the same points
        w = G.GRAVEL_HALF + out
        far = [(u, -w - _wander(u, by, 1.4)) for u in ALONG]
        return far + [(6, w)] + _arc(C, C, r, 270, 180, turn) + [(w, 6), (-w, 6)] + _arc(-C, C, r, 0, -90, turn) + [(-6, w)]
    ruts = [[(u, -d + _wander(u, .06, .9, d)) for u in ALONG] for d in G.RUTS]
    for d in G.RUTS:                                          # off the side road, round the corner
        ruts += [[(s * d, 6)] + [(s * x, z) for x, z in _arc(C, C, C - d, 180, 270, 9)] + [(s * 6, d)] for s in (1, -1)]
    ruts += [[(u, G.RUTS[0] + .03 * math.sin(2 * u)) for u in (-2.75, -1.4, 0, 1.4, 2.75)], [(u, G.RUTS[1]) for u in (-1.15, 0, 1.15)]]     # straight on
    ident = lambda u, d: (u, d)
    spots = [_patch(ident, x, z, a, b, rnd) for x, z, a, b in ((0, 3.5, .55, .32), (0, 4.75, .30, .5), (-3.9, 0, .7, .26), (.3, 0, .8, .27), (3.9, 0, .7, .27), (-1.9, -1.66, .8, .20), (2.7, -1.66, .7, .20), (.6, -3.05, .8, .16), (-3.6, -3.05, .6, .16), (0, 1.66, 1.0, .19))]
    verge = [(k, _patch(ident, x, z, a, b, rnd, 8)) for k, x, z, a, b in (("dry", -2.4, -5.0, 1.4, .45), ("bare", 1.3, -5.0, .8, .40), ("dry", 4.2, -5.1, 1.0, .42), ("dry", 5.15, 5.2, .45, .40), ("bare", -5.2, 5.1, .40, .42))]
    extra = [_tuft(x, z, 40 + i, k) for i, (x, z, k) in enumerate(((-3.3, -4.8, 1.0), (-.6, -5.3, .9), (3.2, -4.75, 1.0), (5.1, -5.3, .8), (5.4, 4.8, .9), (4.8, 5.45, .75), (-5.4, 5.4, 1.0)))]
    extra.append(_stones(((-1.4, -4.8, .11), (-1.1, -5.1, .07), (2.1, -5.3, .09), (.4, -4.7, .06), (-4.6, -5.2, .08), (-4.9, 4.7, .10), (-5.3, 4.65, .06), (5.0, 4.9, .07)), 9))
    extra.append(_stones(((.3, 3.9, .05), (-.25, 3.2, .04), (1.6, -3.2, .05), (-2.0, -.05, .04), (.1, 5.1, .045)), 10, G.LOOSE_Y))
    return _gravel("road_tile_gravel_tee_a", (ring(0, .10), ring(G.BANK, .16)), ruts, ("+x", "-x", "+z"), spots, verge, extra, fade=(6, 7))


C_TURN = 8
TAR = {"pave": PAVING, "kerb": KERBING, "tar": ASPHALT, "yellow": YELLOW, "white": WHITE, "grate": GRATE}
OPEN_CUTS = [s * v for s in (1, -1) for v in (*R.EDGE_LINE, R.ROAD_HALF, R.ROAD_HALF + R.KERB)]


def join():
    """Tar from the side at +x, with its kerbs, breaks off into gravel that runs on to the side at -x."""
    rnd = random.Random(21)
    start = 1.9                                               # where the kerbs begin
    calm = lambda u: 0.0 if u > -.4 else 1.0
    rows = lambda half, by, k, end: [[(u, s * (half + calm(u) * _wander(u, by, k, s))) for u in [v for v in ALONG if v < end] + [end]][::s] for s in (1, -1)]
    road, bank = (a + b for a, b in (rows(G.GRAVEL_HALF, .10, 1.7, 6), rows(G.GRAVEL_HALF + G.BANK, .16, 1.15, start)))
    ruts = [[(u, d + _wander(u, .06, .9, d)) for u in (-6, -5.3, -4.4, -3.4, -2.3, -1.2, -.35)] for d in RUT_AT]
    ident = lambda u, d: (u, d)
    edge = [(.80, -3.5), (1.0, -3.1), (.86, -2.75), (1.28, -2.4), (1.34, -2.0), (.95, -1.72), (1.02, -1.3), (.55, -1.05), (.34, -.6), (.58, -.3), (.50, .15), (.98, .45), (1.16, .95), (.86, 1.25), (.40, 1.45), (.24, 1.95), (.58, 2.3), (.70, 2.75), (1.2, 3.05), (1.1, 3.5)]
    spots = [("loose", _patch(ident, u, d, a, b, rnd)) for u, d, a, b in ((-4.2, 0, .7, .26), (-1.6, .04, .6, .28), (-3.0, 1.66, .7, .2), (-3.6, -1.66, .6, .2), (-1.0, -1.66, .5, .2), (-2.2, 3.05, .7, .16), (-4.4, -3.06, .6, .16))]
    verge = [(k, _patch(ident, u, d, a, b, rnd, 8)) for k, u, d, a, b in (("dry", -3.9, 5.05, 1.2, .5), ("bare", -.9, 5.1, .9, .42), ("dry", -1.6, -5.05, 1.3, .48), ("bare", -4.5, -5.0, .8, .4))]
    dust = [("dust", _patch(ident, u, d, a, b, rnd, 8)) for u, d, a, b in ((2.1, .92, .42, .13), (2.3, -.9, .55, .14), (2.0, 2.4, .32, .13), (1.95, -2.4, .40, .12), (3.3, -.95, .28, .08), (3.1, .9, .25, .07))]

    def high(x, z):
        p = (x, z)
        out = _dist(p, road + road[:1])
        inside = m._inside(p, [road]) or out < 2e-4
        far = min(_dist(p, line) for line in ruts)
        y = ROAD + (G.LOOSE_Y - ROAD) * min(1.0, max(0.0, (far - G.RUT) / (G.RIM - G.RUT))) * min(1.0, max(0.0, (.1 - x) / 2.2))
        return y if inside else y + (PAVE - y) * out / (out + min(_dist(p, bank[:len(bank) // 2]), _dist(p, bank[len(bank) // 2:])))

    kinds = {k: (sw, y if y is not None else high, tone) for k, (sw, y, tone) in GRAVEL.items()}
    kinds.update(TAR, dust=("brick_light", ROAD, -.26))
    rect = lambda a, b, c, d: [m.rect(a, c, b, d)]
    regions = [(k, [r]) for k, r in verge] + [("bank", [bank]), ("road", [road])] + [(k, [r]) for k, r in spots]
    regions += [("rim", [_band(line, G.RIM, (0, .30))]) for line in ruts] + [("rut", [_band(line, G.RUT, (0, G.RUT))]) for line in ruts]
    regions += [("tar", [edge + [(6, 3.5), (6, -3.5)]])]
    for s in (1, -1):
        band = lambda a, b, x0: rect(x0, 6, *sorted((s * a, s * b)))
        regions += [("pave", band(3.7, 6, start)), ("kerb", band(3.5, 3.7, start)), ("yellow", band(*R.EDGE_LINE, 2.3 + .4 * s)), ("grate", rect(3.7, 4.3, *sorted((s * 3.25, s * 3.5))))]
    regions += [("white", rect(3.0, 5.0, -R.LINE_HALF, R.LINE_HALF))] + [(k, [r]) for k, r in dust]
    body = _solid(_painted(regions, kinds, "verge", [("-x", CUTS), ("+x", OPEN_CUTS), ("+z", [start]), ("-z", [start])]), "wood_dark")
    tar = tuple((a, b, y, y, sw) for a, b, y, sw in R.OPEN_SIDE if b > 0)
    _meets(body, {"-x": G.GRAVEL_SIDE, "+x": tuple((max(a, 0.0), b, ya, yb, sw) for a, b, ya, yb, sw in tar)})
    extra = [_tuft(x, z, 60 + i, k) for i, (x, z, k) in enumerate(((-4.8, 5.0, 1.0), (-2.4, 4.75, .9), (.9, 5.2, 1.0), (1.4, -4.9, .9), (-2.9, -5.2, 1.0), (.2, -5.3, .8)))]
    extra.append(_stones(((-1.5, 4.8, .10), (-1.2, 5.1, .06), (.3, 4.7, .07), (-4.2, -4.8, .09), (-.6, -4.75, .08)), 11))
    extra.append(_stones(((.35, -3.0, .09), (.15, -2.65, .06), (.1, -1.1, .07), (.3, .3, .06), (-.05, .55, .05), (.35, 1.75, .08), (.1, 2.25, .06), (.55, 2.95, .07), (.6, -.75, .05)), 12, ROAD + .025, ("charcoal", "black", "charcoal", "brick_light")))
    return _finish("road_tile_join_a", body, *extra)


# ---------------------------------------------------------------- squares on tar's level
def pavement():
    """Concrete slabs with bands of red-brown pavers. The outermost strip is plain, as on every pavement of the road tiles."""
    rnd = random.Random(2)
    n, gap, rim = 9, .035, .12
    step = (R.TILE - 2 * rim) / n
    at = lambda i: -HALF + rim + step * i
    joint, cells = ("concrete", PAVE, -.36), []
    rect = lambda x0, x1, z0, z1, kind: cells.append(_cell([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], kind))
    for x0, x1, z0, z1 in ((-HALF, HALF, -HALF, at(0)), (-HALF, HALF, at(n), HALF), (-HALF, at(0), at(0), at(n)), (at(n), HALF, at(0), at(n))):
        rect(x0, x1, z0, z1, PAVING)
    for i in range(n):
        for k in range(n):
            x0, x1, z0, z1, g = at(i), at(i + 1), at(k), at(k + 1), gap / 2
            band = [i in (2, 6), k in (2, 6)]
            parts = 1 if not any(band) else 3
            flip = band[1] and not band[0]                    # pavers lie across their band
            u0, u1, v0, v1 = (x0, x1, z0, z1) if flip else (z0, z1, x0, x1)
            put = (lambda a, b, c, d, kind: rect(a, b, c, d, kind)) if flip else (lambda a, b, c, d, kind: rect(c, d, a, b, kind))
            put(u0, u1, v0, v0 + g, joint)
            put(u0, u1, v1 - g, v1, joint)
            for q in range(parts):
                a, b = u0 + (u1 - u0) * q / parts, u0 + (u1 - u0) * (q + 1) / parts
                kind = ("brick", PAVE, -.13 + rnd.uniform(-.06, .06)) if parts > 1 else ("concrete", PAVE, -.14 + rnd.uniform(-.05, .05))
                put(a, a + g, v0 + g, v1 - g, joint)
                put(b - g, b, v0 + g, v1 - g, joint)
                put(a + g, b - g, v0 + g, v1 - g, kind)
    return _finish("road_tile_pavement_a", _solid(cells))


def dirt():
    """Swept earth of a yard, a little uneven, level with the pavement at its edges."""
    rnd = random.Random(31)
    ident = lambda u, d: (u, d)
    soft = ((-3.3, -2.9, 1.7, 1.3, .05), (2.7, -3.3, 1.9, 1.2, -.045), (3.5, 2.3, 1.4, 1.7, .055), (-2.6, 2.8, 2.0, 1.4, -.05), (.2, -.3, 1.3, .9, .035))
    regions, tops = [], []
    for i, (x, z, a, b, up) in enumerate(soft):
        ring = _patch(ident, x, z, a, b, rnd, 13)
        inner = [(x + (px - x) * .55, z + (pz - z) * .55) for px, pz in ring]
        regions += [("low" if up < 0 else "high", [ring]), ("lower" if up < 0 else "higher", [inner])]
        tops.append((inner, PAVE + up))

    def high(x, z):
        return next((y for ring, y in tops if _dist((x, z), ring + ring[:1]) < 2e-4 or m._inside((x, z), [ring])), PAVE)

    for x, z, a, b, k in ((-5.0, .3, .5, .7, "low"), (.1, -4.9, .9, .4, "high"), (5.1, -.7, .4, .7, "high"), (.5, 4.9, .9, .4, "low"), (-5.0, 5.0, .5, .4, "high"), (.6, 2.2, .5, .4, "low"), (-1.0, -2.4, .4, .5, "low")):
        regions.append((k, [_patch(ident, x, z, a, b, rnd, 9)]))
    kinds = {"earth": ("wood", PAVE, -.12), "low": ("wood", high, -.18), "lower": ("wood", high, -.23), "high": ("wood", high, -.07), "higher": ("wood", high, -.03)}
    body = _solid(_painted(regions, kinds, "earth"), "wood_dark")
    _meets(body, {})
    extra = [_tuft(x, z, 80 + i, k) for i, (x, z, k) in enumerate(((-5.3, -5.2, 1.0), (-4.8, -5.4, .7), (5.2, 4.9, 1.0), (-5.4, 2.3, .8), (1.3, 5.4, .7), (5.4, -5.0, .8)))]
    extra.append(_stones(((-1.3, 1.1, .11), (-.95, 1.35, .07), (1.7, .9, .08), (4.7, -1.8, .13), (4.95, -1.45, .08), (-4.9, -.9, .10), (-.4, -4.0, .07), (2.1, 4.6, .09), (-3.2, 5.0, .06), (.9, -1.9, .06), (-5.2, 4.1, .07)), 13, PAVE - .005, ("ash", "wood", "concrete_dark", "brick_light")))
    return _finish("road_tile_dirt_a", body, *extra)


# ---------------------------------------------------------------- more tar
def _area(path, out, turn=15):
    """The ring of `path` moved outwards by `out`. path: (x, z, radius of the corner there, whether the line that leaves it
    moves along: 0 for the edge of the tile). So kerb, gutter and yellow line follow one another round every corner."""
    n = len(path)
    way = 1 if sum(path[i][0] * path[(i + 1) % n][1] - path[(i + 1) % n][0] * path[i][1] for i in range(n)) > 0 else -1
    lines = []
    for i, (x, z, _, moves) in enumerate(path):
        q = path[(i + 1) % n]
        d = math.hypot(q[0] - x, q[1] - z)
        ux, uz = (q[0] - x) / d, (q[1] - z) / d
        lines.append((x + uz * way * out * moves, z - ux * way * out * moves, ux, uz))
    ring = []
    for i in range(n):
        (ax, az, ux, uz), (bx, bz, vx, vz) = lines[i - 1], lines[i]
        bend = ux * vz - uz * vx
        k = ((bx - ax) * vz - (bz - az) * vx) / bend
        x, z = ax + ux * k, az + uz * k
        r = path[i][2]
        r = r + (out if bend * way > 0 else -out) if r else 0
        if r <= .02:
            ring.append((x, z))
            continue
        angle = math.atan2(bend, ux * vx + uz * vz)
        cut, side = r * abs(math.tan(angle / 2)), math.copysign(1, bend)
        cx, cz = x - ux * cut - uz * side * r, z - uz * cut + ux * side * r
        first, steps = math.atan2(z - uz * cut - cz, x - ux * cut - cx), max(2, round(abs(math.degrees(angle)) / turn))
        ring += [(cx + r * math.cos(first + angle * j / steps), cz + r * math.sin(first + angle * j / steps)) for j in range(steps + 1)]
    return ring


def _bend(shape):
    """Kerb, tar and yellow line of a road whose kerb face is the ring shape(0)."""
    lo, hi = (R.ROAD_HALF - v for v in R.EDGE_LINE)
    return [("kerb", [shape(R.KERB)]), ("tar", [shape(0.0)]), ("yellow", [shape(-hi)]), ("tar", [shape(-lo)])]


def _box(x0, x1, z0, z1):
    return [m.rect(x0, z0, x1, z1)]


def _arrow(x, z, turn, long=2.2, wide=.62):
    """A white arrow on the road, pointing to +x before it is turned."""
    h, w = long / 2, .075
    ring = [(-h, -w), (h - .75, -w), (h - .75, -wide / 2), (h, 0), (h - .75, wide / 2), (h - .75, w), (-h, w)]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return ("white", [[(x + a * c - b * s, z + a * s + b * c) for a, b in ring]])


def _tar_tile(name, regions, sides, *extra, more={}):
    body = _solid(_painted(regions, dict(TAR, **more), "pave", [(s, OPEN_CUTS) for s in sides]))
    half = [(max(0.0, x0), x1, y, y, sw) for x0, x1, y, sw in R.OPEN_SIDE if x1 > 0]
    _meets(body, {s: half if s in sides else ((0.0, HALF, PAVE, PAVE, "concrete"),) for s in ("+x", "-x", "+z", "-z")})
    return _finish(name, body, *extra)


def _lid(x, z, r=.33):
    """A manhole lid let into the tar."""
    return [("lid", [m.ngon(x, z, r, 16)]), ("ring", [m.ngon(x, z, r * .80, 16)]), ("lid", [m.ngon(x, z, r * .66, 16)])]


LID = {"lid": ("galv_dark", ROAD, -.22), "ring": ("black", ROAD, -.10), "lawn": ("leaf", PAVE, -.10), "lawn2": ("leaf", PAVE, -.17)}


def parking():
    """A small car park: in from the side at +z, four bays of 2.5 x 5 m with a wheel stop at the head of each."""
    path = [(-3.5, 6, 0, 0), (3.5, 6, 0, 1), (3.5, 4.6, .9, 1), (5.2, 4.6, .6, 1), (5.2, -5.4, .3, 1), (-5.2, -5.4, .3, 1), (-5.2, 4.6, .6, 1), (-3.5, 4.6, .9, 1)]
    regions = _bend(lambda out: _area(path, out)) + [("tar", _box(-5.02, 5.02, -5.22, 2.9))]
    regions += [("white", _box(x - .05, x + .05, -5.1, -.35)) for x in (-4.95, -2.5, 0, 2.5, 4.95)]
    regions += [("white", _box(-R.LINE_HALF, R.LINE_HALF, 3.0, 5.0)), _arrow(-1.6, 3.6, -90), _arrow(1.6, 3.6, 90)]
    regions += _lid(3.6, 1.6)
    stops = []
    for x in (-3.72, -1.25, 1.25, 3.72):
        stops.append(m.prism([(-.10, .015), (.10, .015), (.065, .135), (-.065, .135)], x - .85, x + .85, "concrete", axis="x", bevel=.02, tone=-.04))
        m.move(stops[-1], 0, 0, -4.85)
        for s in (-1, 1):
            stops.append(m.move(m.prism([(-.104, .03), (.104, .03), (.078, .137), (-.078, .137)], x + s * .55 - .12, x + s * .55 + .12, "yellow", axis="x"), 0, 0, -4.85))
    return _tar_tile("road_tile_parking_a", regions, ("+z",), *stops, more=LID)


def rank():
    """Where the taxis load: three bays at an angle beside their own lane, an island to wait on, a lane past it."""
    path = [(-6, -3.5, 0, 1), (-4.45, -3.5, .5, 1), (-3.3, -5.5, .3, 1), (5.62, -5.5, .15, 1), (4.47, -3.5, .4, 1), (6, -3.5, 0, 0), (6, 3.5, 0, 1), (5.0, 3.5, 1.2, 1), (3.3, 5.4, 1.2, 1),
            (-3.3, 5.4, 1.2, 1), (-5.0, 3.5, 1.2, 1), (-6, 3.5, 0, 0)]
    regions = _bend(lambda out: _area(path, out)) + [("tar", [[(-5.3, -2.9), (-5.3, -3.4), (-4.36, -3.4), (-3.22, -5.38), (5.34, -5.38), (4.2, -3.4), (4.2, -2.9)]])]
    k, w = math.tan(math.radians(30)), .058                   # the bays lie 60 degrees to the kerb
    slant = lambda x, a, b, h=w: [[(x - h + (a - z0) * k, z0) for z0 in (a,)] + [(x - h + (a - b) * k, b), (x + h + (a - b) * k, b), (x + h, a)]]
    for x in (-5.62, -2.75, .12, 2.99):
        regions.append(("white", slant(x, -1.2, -5.3)))
    island = lambda r: _arc(-2.3, 2.0, r, 90, 270, 8) + _arc(2.3, 2.0, r, -90, 90, 8)
    regions += [("kerb", [island(.72)]), ("pave", [island(.52)])]
    regions += [_arrow(-3.7, .04, 0, 1.9), _arrow(.9, 4.05, 180)]
    # TAXI, drawn long as road letters are, so that a driver reads it at a flat angle
    slant = lambda a, b, y=1.6: [(a - .07, 0), (a + .07, 0), (b + .07, y), (b - .07, y)]
    word = [[(0, 1.36), (.46, 1.36), (.46, 1.6), (0, 1.6)], slant(.23, .23, 1.40), slant(.66, .85), slant(1.04, .85), [(.70, .36), (1.0, .36), (.97, .58), (.73, .58)],
            slant(1.23, 1.55), slant(1.55, 1.23), slant(1.81, 1.81)]
    regions += [("white", [[(-1.2 + v, -.98 + u) for u, v in ring]]) for ring in word]
    regions += [("grate", _box(-1.0, -.4, 5.15, 5.4)), ("grate", _box(1.4, 2.0, 5.15, 5.4))]
    return _tar_tile("road_tile_rank_a", regions, ("+x", "-x"))


def road_end():
    """The road in from +z ends in a round place to turn, with lawn in the corners."""
    cz, big, small = -.5, 4.9, 1.5
    fz = cz + math.sqrt((big + small) ** 2 - (R.ROAD_HALF + small) ** 2)
    meet = math.degrees(math.atan2(fz - cz, R.ROAD_HALF + small))

    def shape(out):
        right = [(R.ROAD_HALF + out, 6)] + _arc(R.ROAD_HALF + small, fz, small - out, 180, 180 + meet, 4)
        bulb = _arc(0, cz, big + out, meet, meet - (180 + 2 * meet), 40)
        return right + bulb[1:-1] + [(-x, z) for x, z in right[::-1]]

    regions = _bend(shape) + [("white", _box(-R.LINE_HALF, R.LINE_HALF, 3.0, 5.0))]
    for sx, sz in ((1, -1), (-1, -1)):                        # what is left in the corners behind the pavement is grass
        corner = [(sx * 5.65, sz * 5.65), (sx * 5.65, sz * 3.9)] + [(sx * 6.05 * math.cos(math.radians(a)), cz + sz * 6.05 * math.sin(math.radians(a))) for a in (38, 45, 52)] + [(sx * 3.4, sz * 5.65)]
        regions.append(("lawn", [corner]))
    regions += _lid(-1.3, -.9)
    for a in (-35, 215):                                      # drains in the gutter
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        regions.append(("grate", [[(r * c - w * s, cz + r * s + w * c) for r, w in ((4.63, -.3), (4.87, -.3), (4.87, .3), (4.63, .3))]]))
    return _tar_tile("road_tile_end_a", regions, ("+z",), more=LID)


def roundabout():
    """A small traffic circle. Traffic keeps left, so it goes round with the clock; whoever comes in must yield."""
    path = [(-3.5, 6, 0, 0), (3.5, 6, 0, 1), (3.5, 3.5, 1.2, 1), (6, 3.5, 0, 0), (6, -3.5, 0, 1), (3.5, -3.5, 1.2, 1), (3.5, -6, 0, 0), (-3.5, -6, 0, 1), (-3.5, -3.5, 1.2, 1), (-6, -3.5, 0, 0), (-6, 3.5, 0, 1), (-3.5, 3.5, 1.2, 1)]
    regions, spin = _bend(lambda out: _area(path, out)), lambda ring, k: [((x, z), (-z, x), (-x, -z), (z, -x))[k] for x, z in ring]
    for k in range(4):
        for i in range(5):                                    # yield: two broken lines across the lane that comes in
            for z in (4.72, 5.02):
                regions.append(("white", [spin(_box(-3.02 + .60 * i, -2.62 + .60 * i, z, z + .16)[0], k)]))
        regions.append(("white", [spin(_box(-R.LINE_HALF, R.LINE_HALF, 4.72, 5.75)[0], k)]))
        a = [math.radians(v + 90 * k) for v in (31, 39, 47)]   # and an arrow that bends round the island
        at = lambda r, q: (r * math.cos(q), r * math.sin(q))
        head = math.radians(58 + 90 * k)
        regions.append(("white", [[at(3.62, q) for q in a] + [at(3.92, a[-1]), at(3.55, head), at(3.18, a[-1])] + [at(3.48, q) for q in a[::-1]]]))
    n, rim = 24, 1.95
    disc = lambda r: [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    outer, inner = disc(rim), disc(rim - .24)
    regions.append(("kerb", [outer]))
    regions += [("dark", [[outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i]]]) for i in range(0, n, 2)]
    levels = ((rim - .24, PAVE), (1.25, .30), (.75, .39), (.30, .42))

    def dome(x, z):
        r = math.hypot(x, z)
        for (a, ya), (b, yb) in zip(levels, levels[1:]):
            if r >= b:
                return ya + (yb - ya) * min(1.0, max(0.0, (a - r) / (a - b)))
        return levels[-1][1]

    regions += [(("lawn", "bed", "bed", "bed")[i], [disc(r)]) for i, (r, _) in enumerate(levels)]
    more = dict(lawn=("leaf", dome, -.12), bed=("bark", dome, -.16), dark=("charcoal", PAVE, -.12))
    rnd, extra = random.Random(3), []
    extra.append(_stones([(1.02 * math.cos(q) * rnd.uniform(.85, 1.1), 1.02 * math.sin(q) * rnd.uniform(.85, 1.1), rnd.uniform(.12, .20)) for q in [math.tau * i / 9 + .3 for i in range(9)]], 15, .33, ("ash", "concrete", "concrete_dark")))
    for x, z, k in ((0, 0, 1.0), (.55, .25, .62), (-.42, .45, .66), (-.15, -.58, .6)):
        extra.append(_agave(x, z, dome(x, z) - .02, k))
    return _tar_tile("road_tile_roundabout_a", regions, ("+x", "-x", "+z", "-z"), *extra, more=more)


def _agave(x, z, y, k):
    """A rosette of thick pointed leaves."""
    out = []
    for i in range(15):
        a, q = i * 2.39996, i / 14                            # from the flat outer leaves to the upright ones in the heart
        far, up, w = (.44 - .30 * q) * k, (.16 + .26 * q) * k, (.062 - .02 * q) * k
        c, s = math.cos(a), math.sin(a)
        ring = lambda r, h, wide, thick: [(x + r * c - wide * s, y + h, z + r * s + wide * c), (x + r * c + wide * s, y + h, z + r * s - wide * c), (x + r * c, y + h - thick, z + r * s)]
        rows, part = [ring(.02 * k, .02 * k, .55 * w, .02 * k), ring(far * .5, up * .62, w, .035 * k)], m.new_part()
        tip = (x + far * c, y + up, z + far * s)
        fs = [rows[0]] + [[rows[0][j], rows[1][j], rows[1][(j + 1) % 3], rows[0][(j + 1) % 3]] for j in range(3)] + [[rows[1][j], tip, rows[1][(j + 1) % 3]] for j in range(3)]
        out += m.outward([m.Face(f, ("tank_rib", "leaf", "tank_rib", "leaf_dark")[i % 4], .02, "main", False, part) for f in fs])
    return out


# ---------------------------------------------------------------- the low bridge
def low_bridge():
    """A concrete slab over pipes. The gravel road climbs onto it; when the river is full, the water runs over the top and
    only the white blocks and the striped pole show where the road is."""
    rnd = random.Random(41)
    D, W, wet, top = 2.9, 2.3, .06, .55                       # half the slab, half the river, height of the water and of the slab
    lift = lambda x: (top - ROAD) * min(1.0, max(0.0, (5.7 - abs(x)) / (5.7 - D)))
    xs = (6, 5.3, 4.6, 3.8, D)
    ruts = [[(s * x, d) for x in xs] for s in (1, -1) for d in RUT_AT]
    roads = [[(s * x, -3.5) for x in xs] + [(s * x, 3.5) for x in xs[::-1]] for s in (1, -1)]
    foot = lambda x: 3.5 + G.BANK + .72 * lift(x) / (top - ROAD)
    banks = [[(s * x, -foot(x)) for x in xs] + [(s * x, foot(x)) for x in xs[::-1]] for s in (1, -1)]

    def high(x, z):
        far = min(_dist((x, z), line) for line in ruts)
        level = ROAD + lift(x) + (G.LOOSE_Y - ROAD) * min(1.0, max(0.0, (far - G.RUT) / (G.RIM - G.RUT))) * min(1.0, max(0.0, (abs(x) - D) / 1.7))
        out = max(0.0, abs(z) - 3.5)
        return level + (PAVE - level) * min(1.0, out / (foot(x) - 3.5))

    shore = lambda x, z: wet + (PAVE - wet) * min(1.0, max(0.0, (abs(x) - inner(x, z)) / (D - inner(x, z))))
    zs = (3.5, 4.1, 4.8, 5.4, 6)
    line = {(sx, sz, z): W + (0 if z in (3.5, 6) else rnd.uniform(-.22, .12)) for sx in (1, -1) for sz in (1, -1) for z in zs}

    def inner(x, z):                                          # where the water ends beside this point
        sx, sz, q = (1 if x > 0 else -1), (1 if z > 0 else -1), min(6, max(3.5, abs(z)))
        a, b = next((a, b) for a, b in zip(zs, zs[1:]) if a <= q <= b)
        return line[sx, sz, a] + (line[sx, sz, b] - line[sx, sz, a]) * (q - a) / (b - a)

    ident = lambda u, d: (u, d)
    regions = [(k, [_patch(ident, u, d, a, b, rnd, 8)]) for k, u, d, a, b in (("dry", 4.6, 5.2, .9, .42), ("bare", -4.6, 5.25, .8, .4), ("dry", -4.5, -5.25, 1.0, .4), ("bare", 4.9, -5.2, .7, .4))]
    for sz in (1, -1):
        regions.append(("shore", [[(-D, sz * 3.5), (D, sz * 3.5), (D, sz * 6), (-D, sz * 6)]]))
        regions.append(("water", [[(-line[-1, sz, z], sz * z) for z in zs] + [(line[1, sz, z], sz * z) for z in zs[::-1]]]))
        for u, d, a, b in ((-1.3, 5.3, .13, .42), (.2, 4.95, .12, .45), (1.35, 5.2, .11, .38)):
            regions.append(("ripple", [_patch(ident, u, sz * d, a, b, rnd, 8)]))
    pipes = [-1.72, -.86, 0, .86, 1.72]
    for x in pipes:                                           # the water comes out white and runs off in a streak
        tail = 4.55 + rnd.uniform(-.12, .25)
        regions.append(("foam", [[(x - .15, 3.64), (x - .19, 3.86), (x - .10, 3.98), (x - .13, 4.16), (x - .03, 4.22), (x + .01, tail), (x + .07, 4.14), (x + .15, 4.05), (x + .12, 3.9), (x + .18, 3.8), (x + .15, 3.64)]]))
    regions += [("bank", [r]) for r in banks] + [("road", [r]) for r in roads]
    regions += [("rim", [_band(r, G.RIM)]) for r in ruts] + [("rut", [_band(r, G.RUT)]) for r in ruts]
    regions.append(("deck", _box(-D, D, -3.5, 3.5)))
    for d in RUT_AT:                                          # dust that the wheels carried on
        regions.append(("dust", [[(-D + .02, d - .16), (-1.9, d - .13), (0, d - .10), (1.9, d - .13), (D - .02, d - .16), (D - .02, d + .16), (1.9, d + .13), (0, d + .10), (-1.9, d + .13), (-D + .02, d + .16)]]))
    regions += [("seam", _box(x - .02, x + .02, -3.46, 3.46)) for x in (-1.0, 1.0)]
    kinds = {k: (sw, y if y is not None else high, tone) for k, (sw, y, tone) in GRAVEL.items()}
    kinds.update(shore=("wood", shore, -.20), water=("sky", wet, -.20), ripple=("sky", wet, -.08), foam=("sign_white", wet, -.10), deck=("concrete", top, -.10, "concrete", -.10),
                 dust=("mortar", top, -.13), seam=("concrete_dark", top, -.22))
    marks = [(s, CUTS) for s in ("+x", "-x")] + [(s, (-D, -W, W, D)) for s in ("+z", "-z")]
    body = _solid(_painted(regions, kinds, "verge", marks), "wood_dark")
    river = ((0.0, W, wet, wet, "sky"), (W, D, wet, PAVE, "wood"), (D, HALF, PAVE, PAVE, "thatch"))
    _meets(body, {"+x": G.GRAVEL_SIDE, "-x": G.GRAVEL_SIDE, "+z": river, "-z": river})
    extra = []
    for s in (1, -1):
        for x in pipes:
            pipe = m.lathe([(0, 3.44), (.200, 3.44), (.200, 3.63), (.158, 3.63), (.150, 3.535), (0, 3.535)], 16, "concrete_dark", at=(x, .262, 0), axis="z", exact=True, colours=["concrete_dark"] * 3 + ["black"] * 2)
            extra.append(pipe if s > 0 else m.rotate(pipe, "y", 180, (x, 0, 0)))
        for x in (-2.2, -1.1, 0, 1.1, 2.2):                   # guide blocks along the edge
            extra.append(m.box(x - .24, x + .24, top - .01, top + .20, *sorted((s * 3.12, s * 3.36)), "sign_white", bevel=.03, tone=-.06))
        for x in (D - .02, -D - .13):                         # wing walls hold the bank
            extra.append(m.prism([(s * z, y) for z, y in ((3.40, .02), (3.40, .62), (3.66, .62), (4.86, .24), (4.86, .02))], x, x + .15, "concrete", axis="x", tone=-.05))
    for i in range(10):                                       # the pole that shows how deep it is
        extra.append(m.box(2.02, 2.14, .04 + .15 * i, .04 + .15 * (i + 1), 3.74, 3.86, "sign_white" if i % 2 else "sign_red"))
    extra.append(m.box(1.95, 2.21, 0.02, .16, 3.67, 3.93, "concrete", bevel=.02))
    extra += [_tuft(x, z, 100 + i, k, y) for i, (x, z, k, y) in enumerate(((2.62, 5.2, 1.7, .10), (2.7, 4.95, 1.3, .11), (-2.62, 4.7, 1.6, .10), (-2.7, -5.1, 1.8, .11), (-2.6, -4.8, 1.3, .10), (2.66, -4.5, 1.6, .10), (4.4, 5.3, 1.0, PAVE), (-5.2, -5.0, 1.0, PAVE), (-4.0, 5.4, .9, PAVE)))]
    extra.append(_stones(((-2.35, 5.4, .13), (-2.2, 5.0, .09), (2.3, -5.3, .14), (2.15, -4.95, .08), (-1.75, -5.5, .10), (1.5, 5.6, .11), (2.5, 4.3, .09)), 17, wet, ("ash", "concrete_dark", "concrete")))
    return _finish("road_tile_bridge_low_a", body, *extra)


# ---------------------------------------------------------------- small things on the road
def pothole():
    """A hole in the tar with rain in it: lay it on any tar road. The broken edge stands up a little, crumbs lie round it."""
    t = m.Thing("road_pothole_a", smooth_angle=20, ao_reach=.1, ao_strength=.15)
    rnd, n = random.Random(6), 26
    wild = [rnd.uniform(-1, 1) for _ in range(n)]
    hole = [.70 * (1 + .11 * math.sin(2 * math.tau * i / n + 1.1) + .07 * math.sin(5 * math.tau * i / n + 2) + .08 * wild[(i * 7 + 3) % n]) for i in range(n)]
    edge = [min(1.0, h + .25 + .07 * wild[i]) for i, h in enumerate(hole)]
    mid = [(h + e) / 2 for h, e in zip(hole, edge)]
    pool = [.42 * (1 + .12 * math.sin(2 * math.tau * i / n + 1.4) + .05 * wild[(i * 5 + 1) % n]) for i in range(n)]
    row = lambda k, y, w: [(.58 * k * w[i] * math.cos(math.tau * i / n), y, .48 * k * w[i] * math.sin(math.tau * i / n)) for i in range(n)]
    rows = [row(1.0, 0, edge), row(1.0, .006, edge), row(1.0, .022, mid), row(1.0, .034, hole), row(.965, .033, hole), row(.91, .010, hole), row(1.0, .007, pool)]
    cracks = {2, 9, 13, 20, 24}
    look = {0: "charcoal", 1: "charcoal", 2: "charcoal", 3: "charcoal", 4: "black", 5: "wood"}
    top = loft(rows, "charcoal", lambda i, k, half: "black" if (i in (1, 2) and k in cracks and half == i - 1) else look[i], low="charcoal", high="sky", smooth=False)
    tone = {"charcoal": -.20, "black": -.10, "wood": -.22, "sky": -.32}
    for f in top:
        f.tone = tone[f.sw]
    t.add(top)
    for i in range(17):                                       # crumbs of tar, and stones out of the layer below
        a, k = i * 2.39996, rnd.uniform(.56, .86) if i % 3 else rnd.uniform(.28, .40)
        x, z, r = .58 * k * math.cos(a), .48 * k * math.sin(a), rnd.uniform(.014, .034)
        t.add(m.blob((x, (.012 if k > .45 else .003) + r * .40, z), (r, r * .8, r), ("charcoal", "black", "wood", "ash")[i % 4], subdiv=0, jitter=.2, seed=i))
    return t.settle()


def marker_post():
    """The white post along the edge of a road, with a dark slanted band: red shines towards the traffic, white away from it."""
    t = m.Thing("road_marker_post_a", smooth_angle=40, ao_reach=.15, ao_strength=.28)
    plan = [(-.058, -.014), (-.045, .012), (-.022, .024), (0, .027), (.022, .024), (.045, .012), (.058, -.014), (.045, -.024), (.018, -.016), (-.018, -.016), (-.045, -.024)]
    rows = [[(x, y + .55 * x * k, z) for x, z in plan[::-1]] for y, k in ((0, 0), (.62, 1), (.84, 1), (.99, 1))]
    t.add(loft(rows, "sign_white", lambda i, k, half: "black" if i == 1 else "sign_white", smooth=True))
    t.add(m.box(-.024, .024, .675, .785, .012, .040, "lamp_red", bevel=.004), m.box(-.024, .024, .675, .785, -.036, -.012, "lamp_white", bevel=.004))
    t.add(m.lathe([(0, 0), (.095, 0), (.088, .030), (.07, .042), (0, .042)], 16, "concrete"))
    return t.settle()


# ---------------------------------------------------------------- barriers
def _run(rings, sw, smooth=True):
    """A skin over rings of corners, as in `loft`, that may also step up or down in one place: sides without any area are left out."""
    part, out, n = m.new_part(), [], len(rings[0])
    put = lambda q: out.append(m.Face(q, sw, 0.0, "main", smooth, part)) if m.length(m.newell(q)) > 1e-7 else None
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            put([a[k], a[j], b[j]])
            put([a[k], b[j], b[k]])
    for ring, turn in ((rings[0], 1), (rings[-1], -1)):
        mid = m.centroid(ring)
        for k in range(n):
            put([mid, ring[k - 1], ring[k]][::-turn])
    return m.outward(out)


def concrete_barrier():
    """Three metres of concrete barrier: a foot, a sloped side that lifts a wheel, a steep upper side. Set them end to end."""
    t = m.Thing("road_barrier_concrete_a", smooth_angle=30, ao_reach=.25, ao_strength=.30)
    half = [(.305, 0), (.305, .085), (.285, .105), (.140, .32), (.120, .37), (.082, .775), (.062, .81)]
    raised = [(.298, .078)] + half[1:]
    ring = lambda x, side, k=1.0, drop=0.0: [(x, y - (drop if y > .1 else 0), z * k) for z, y in side] + [(x, y - (drop if y > .1 else 0), -z * k) for z, y in side[::-1]]
    rows = [ring(-1.5, half, .93, .014), ring(-1.478, half)]
    for a, b in ((-.9, -.58), (.58, .9)):                     # two slots for the forks that lift it
        rows += [ring(a, half), ring(a, raised), ring(b, raised), ring(b, half)]
    t.add(_run(rows + [ring(1.478, half), ring(1.5, half, .93, .014)], "concrete"))
    for x in (-1.1, 0, 1.1):                                  # reflectors, sunk into the steep side
        for s in (1, -1):
            g = m.box(x - .05, x + .05, .56, .64, .085, .122, "reflect" if s > 0 else "sign_red", bevel=.006)
            t.add(g if s > 0 else m.rotate(g, "y", 180, (x, 0, 0)))
    return t.settle(joins=True)


def guardrail():
    """Four metres of ribbed steel rail on two timber posts, with the lap where the next length is bolted on."""
    t = m.Thing("road_guardrail_a", smooth_angle=40, ao_reach=.2, ao_strength=.30)
    wave = [(-.156, .004), (-.146, .022), (-.112, .080), (-.070, .083), (-.022, .004), (.022, .004), (.070, .083), (.112, .080), (.146, .022), (.156, .004)]
    mid, back = .595, .105
    t.add(ribbon(wave, .012, -2.0, 2.0, "galv", lambda s, h, x: (x, mid + s, back + h), smooth=True))
    t.add(ribbon([(s, h + .010) for s, h in wave], .014, 1.68, 2.0, "galv", lambda s, h, x: (x, mid + s, back + h), smooth=True))
    for x in (1.76, 1.92):
        for y in (-.115, .115):
            t.add(m.tube((x, mid + y, back + .06), (x, mid + y, back + .122), .017, "galv_dark", segments=6))
    for x in (-1.0, 1.0):
        t.add(m.tube((x, 0, -.10), (x, .80, -.10), .085, "wood", segments=10), m.lathe([(0, .79), (.085, .79), (.070, .825), (0, .84)], 12, "wood_dark", at=(x, 0, -.10)))
        t.add(m.box(x - .07, x + .07, .43, .77, -.06, back + .006, "wood_dark", bevel=.012))
        t.add(m.tube((x, mid, back - .02), (x, mid, back + .034), .024, "galv_dark", segments=8))
        t.add(m.box(x - .05, x + .05, .775, .79, -.03, .16, "galv_dark"), m.box(x - .045, x + .045, .705, .785, .195, .213, "galv_dark"))
    return t.settle(joins=True)


THINGS = {"road_tile_gravel_straight_a": gravel_straight, "road_tile_gravel_corner_a": gravel_corner, "road_tile_gravel_tee_a": gravel_tee, "road_tile_join_a": join,
          "road_tile_pavement_a": pavement, "road_tile_dirt_a": dirt, "road_tile_parking_a": parking, "road_tile_rank_a": rank, "road_tile_end_a": road_end, "road_tile_roundabout_a": roundabout,
          "road_tile_bridge_low_a": low_bridge, "road_pothole_a": pothole, "road_marker_post_a": marker_post,
          "road_barrier_concrete_a": concrete_barrier, "road_guardrail_a": guardrail}
