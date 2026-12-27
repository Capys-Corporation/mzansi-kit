"""Mesh helpers. All coordinates are glTF style: x = the thing's left,
y = up, z = front. Every shape is a closed solid with faces pointing out.
"""
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

_part = [0]


def new_part():
    _part[0] += 1
    return _part[0]


class Face:
    """tone: lighter or darker than the swatch; a triangle may have three, one for each corner."""
    __slots__ = ("pts", "sw", "tone", "mat", "smooth", "part")

    def __init__(self, pts, sw, tone=0.0, mat="main", smooth=False, part=0):
        self.pts = [tuple(float(c) for c in p) for p in pts]
        self.sw, self.tone, self.mat, self.smooth, self.part = sw, tone, mat, smooth, part


# ---------------------------------------------------------------- vectors
def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def length(a):
    return math.sqrt(dot(a, a))


def norm(a):
    n = length(a) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def centroid(pts):
    n = len(pts)
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def newell(pts):
    """Normal times twice the area of a flat polygon."""
    x = y = z = 0.0
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        x += (a[1] - b[1]) * (a[2] + b[2])
        y += (a[2] - b[2]) * (a[0] + b[0])
        z += (a[0] - b[0]) * (a[1] + b[1])
    return (x, y, z)


def volume(faces):
    total = 0.0
    for f in faces:
        a = f.pts[0]
        for i in range(1, len(f.pts) - 1):
            total += dot(a, cross(f.pts[i], f.pts[i + 1]))
    return total / 6.0


def flip(faces):
    for f in faces:
        f.pts.reverse()
        f.tone = f.tone[::-1] if isinstance(f.tone, tuple) else f.tone
    return faces


def outward(faces):
    """A closed, consistently wound shape: turn it right side out."""
    if volume(faces) < 0:
        flip(faces)
    return faces


# ---------------------------------------------------------------- transforms
def move(faces, dx=0.0, dy=0.0, dz=0.0):
    for f in faces:
        f.pts = [(p[0] + dx, p[1] + dy, p[2] + dz) for p in f.pts]
    return faces


def rotate(faces, axis, degrees, about=(0, 0, 0)):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))

    def turn(p):
        x, y, z = sub(p, about)
        if axis == "x":
            y, z = y * c - z * s, y * s + z * c
        elif axis == "y":
            x, z = x * c + z * s, -x * s + z * c
        else:
            x, y = x * c - y * s, x * s + y * c
        return add((x, y, z), about)

    for f in faces:
        f.pts = [turn(p) for p in f.pts]
    return faces


def copy(faces):
    parts = {}
    out = []
    for f in faces:
        if f.part not in parts:
            parts[f.part] = new_part()
        out.append(Face(list(f.pts), f.sw, f.tone, f.mat, f.smooth, parts[f.part]))
    return out


def mirror_x(faces):
    """A mirrored copy that is not inside out."""
    out = copy(faces)
    for f in out:
        f.pts = [(-p[0], p[1], p[2]) for p in f.pts]
        f.pts.reverse()
        f.tone = f.tone[::-1] if isinstance(f.tone, tuple) else f.tone
    return out


def both_sides(faces):
    return faces + mirror_x(faces)


def recolour(faces, sw, test):
    for f in faces:
        if test(f, norm(newell(f.pts)), centroid(f.pts)):
            f.sw = sw
    return faces


# ---------------------------------------------------------------- solids
def box(x0, x1, y0, y1, z0, z1, sw, bevel=0.0, tone=0.0, mat="main"):
    """A box by its bounds, with an optional chamfer that catches the light."""
    part = new_part()
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    faces = []
    if bevel <= 0:
        p = lambda i, j, k: (hi[0] if i else lo[0], hi[1] if j else lo[1], hi[2] if k else lo[2])
        quads = [
            [p(0, 0, 0), p(0, 0, 1), p(0, 1, 1), p(0, 1, 0)], [p(1, 0, 0), p(1, 1, 0), p(1, 1, 1), p(1, 0, 1)],
            [p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)], [p(0, 1, 0), p(0, 1, 1), p(1, 1, 1), p(1, 1, 0)],
            [p(0, 0, 0), p(0, 1, 0), p(1, 1, 0), p(1, 0, 0)], [p(0, 0, 1), p(1, 0, 1), p(1, 1, 1), p(0, 1, 1)],
        ]
        faces = [Face(q, sw, tone, mat, False, part) for q in quads]
    else:
        b = min(bevel, (x1 - x0) * 0.45, (y1 - y0) * 0.45, (z1 - z0) * 0.45)

        def vert(sx, sy, sz, on):
            s = (sx, sy, sz)
            return tuple(
                (hi[a] if s[a] else lo[a]) if a == on else ((hi[a] - b) if s[a] else (lo[a] + b))
                for a in range(3))

        cycle = [(0, 0), (1, 0), (1, 1), (0, 1)]
        polys = []
        for axis in range(3):
            others = [a for a in range(3) if a != axis]
            for side in (0, 1):
                quad = []
                for u, v in cycle:
                    s = [0, 0, 0]
                    s[axis], s[others[0]], s[others[1]] = side, u, v
                    quad.append(vert(*s, on=axis))
                polys.append(quad)
        for axis in range(3):  # the 12 edge strips run along `axis`
            a1, a2 = [a for a in range(3) if a != axis]
            for u, v in cycle:
                s = [0, 0, 0]
                s[a1], s[a2] = u, v
                s[axis] = 0
                p, q = vert(*s, on=a1), vert(*s, on=a2)
                s[axis] = 1
                r, t = vert(*s, on=a2), vert(*s, on=a1)
                polys.append([p, q, r, t])
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    polys.append([vert(sx, sy, sz, 0), vert(sx, sy, sz, 1), vert(sx, sy, sz, 2)])
        middle = tuple((lo[a] + hi[a]) / 2 for a in range(3))
        for q in polys:
            if dot(newell(q), sub(centroid(q), middle)) < 0:
                q = q[::-1]
            faces.append(Face(q, sw, tone, mat, True, part))
    return faces


def frame(x0, x1, y0, y1, z0, z1, t, sw, tone=0.0):
    """A rectangular frame of width t around an opening, as one solid ring."""
    part = new_part()
    inner = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    outer = [(x0 - t, y0 - t), (x1 + t, y0 - t), (x1 + t, y1 + t), (x0 - t, y1 + t)]
    faces = []

    def quad(a, b, c, d):
        faces.append(Face([a, b, c, d], sw, tone, "main", False, part))

    for i in range(4):
        j = (i + 1) % 4
        quad((*outer[i], z1), (*outer[j], z1), (*inner[j], z1), (*inner[i], z1))
        quad((*outer[j], z0), (*outer[i], z0), (*inner[i], z0), (*inner[j], z0))
        quad((*outer[i], z0), (*outer[j], z0), (*outer[j], z1), (*outer[i], z1))
        quad((*inner[j], z0), (*inner[i], z0), (*inner[i], z1), (*inner[j], z1))
    return outward(faces)


def bar(p0, p1, r, sw):
    """A thin three-sided rod: burglar bars and gates, cheap on triangles."""
    return tube(p0, p1, r, sw, segments=3, smooth=False, phase=30)


def _inset(poly, b):
    """Move a 2D polygon (counter clockwise) inwards by b."""
    out = []
    n = len(poly)
    for i in range(n):
        a, v, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (v - a).normalized(), (c - v).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        k = 1.0 + n1.dot(n2)
        m = (n1 + n2) / max(k, 0.35)
        out.append((v.x + m.x * b, v.y + m.y * b))
    return out


def _area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
               for i in range(len(poly)))


def _inside(pt, rings):
    """Even-odd test against one or more rings."""
    x, y = pt
    hit = False
    for ring in rings:
        for i in range(len(ring)):
            (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % len(ring)]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                hit = not hit
    return hit


def paint_triangles(outline, base, regions=(), cuts=()):
    """Triangulate a 2D outline with painted areas in the same plane.

    regions: (swatch, [ring, hole, ...]); later ones win. Regions and cuts must
    stay inside the outline, so the outline keeps only its own corners.
    Returns (triangle of 2D points, swatch).
    """
    verts, edges = [], []

    def loop(ring, closed=True):
        start = len(verts)
        verts.extend(Vector(p) for p in ring)
        for i in range(len(ring) - (0 if closed else 1)):
            edges.append((start + i, start + (i + 1) % len(ring)))

    loop(outline)
    for _, rings in regions:
        for ring in rings:
            loop(ring)
    for a, b in cuts:
        loop([a, b], closed=False)
    out_v, _, out_f, *_ = delaunay_2d_cdt(verts, edges, [], 0, 1e-6)
    result = []
    for tri in out_f:
        pts = [(out_v[i].x, out_v[i].y) for i in tri]
        if _area2(pts) < 0:
            pts.reverse()
        if _area2(pts) < 1e-9:
            continue
        mid = (sum(p[0] for p in pts) / 3, sum(p[1] for p in pts) / 3)
        if not _inside(mid, [outline]):
            continue
        sw = base
        for name, rings in regions:
            if _inside(mid, rings):
                sw = name
        result.append((pts, sw))
    return result


_PLANES = {
    "x": lambda u, v, t: (t, v, u),   # profile is (z, y), thickness along x
    "y": lambda u, v, t: (u, t, v),   # profile is (x, z), thickness along y
    "z": lambda u, v, t: (u, v, t),   # profile is (x, y), thickness along z
}


def prism(poly, lo, hi, sw, axis="z", bevel=0.0, tone=0.0, mat="main",
          paint_lo=None, paint_hi=None, smooth=None):
    """Push a 2D outline through from lo to hi. paint_lo / paint_hi paint the
    end faces: dict(regions=[...], cuts=[...]) in profile coordinates."""
    part = new_part()
    at = _PLANES[axis]
    poly = [(float(a), float(b)) for a, b in poly]
    if _area2(poly) < 0:
        poly = poly[::-1]
    n = len(poly)
    soft = bevel > 0 if smooth is None else smooth
    if bevel > 0:
        small = _inset(poly, bevel)
        rings = [(small, lo), (poly, lo + bevel), (poly, hi - bevel), (small, hi)]
    else:
        rings = [(poly, lo), (poly, hi)]
    faces = []
    for (p0, t0), (p1, t1) in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(Face([at(*p0[i], t0), at(*p0[j], t0), at(*p1[j], t1), at(*p1[i], t1)],
                              sw, tone, mat, soft, part))
    for (ring, t), paint, reverse in ((rings[0], paint_lo, True), (rings[-1], paint_hi, False)):
        if paint:
            for tri, name in paint_triangles(ring, sw, paint.get("regions", ()), paint.get("cuts", ())):
                pts = [at(*p, t) for p in tri]
                if reverse:
                    pts.reverse()
                faces.append(Face(pts, name, tone, mat, soft, part))
        else:
            pts = [at(*p, t) for p in ring]
            if reverse:
                pts.reverse()
            faces.append(Face(pts, sw, tone, mat, soft, part))
    return outward(faces)


def strip(profile, thickness, lo, hi, sw, at, tone=0.0, smooth=False):
    """A bent sheet: corrugated iron, tile courses, a curved drum wall.
    profile: (s, h) points; `at(s, h, t)` places them; t runs from lo to hi."""
    part = new_part()
    top = profile
    bot = [(s, h - thickness) for s, h in profile]
    n = len(profile) - 1
    f = []

    def quad(a, b, c, d):
        f.append(Face([a, b, c, d], sw, tone, "main", smooth, part))

    for i in range(n):
        t0, t1, b0, b1 = top[i], top[i + 1], bot[i], bot[i + 1]
        quad(at(*t0, lo), at(*t1, lo), at(*t1, hi), at(*t0, hi))
        quad(at(*b0, lo), at(*b0, hi), at(*b1, hi), at(*b1, lo))
        quad(at(*t0, lo), at(*b0, lo), at(*b1, lo), at(*t1, lo))
        quad(at(*t0, hi), at(*t1, hi), at(*b1, hi), at(*b0, hi))
    quad(at(*top[0], lo), at(*top[0], hi), at(*bot[0], hi), at(*bot[0], lo))
    quad(at(*top[n], lo), at(*bot[n], lo), at(*bot[n], hi), at(*top[n], hi))
    return outward(f)


def lathe(profile, segments, sw, at=(0, 0, 0), axis="y", tone=0.0, smooth=True, colours=None, phase=0.0, exact=False, mat="main"):
    """Turn a (radius, height) profile. `colours` gives a swatch per step of the profile. Anything with 7 to 14 sides is
    meant to be round and gets twice as many, softly shaded (15 to 20 sides: 28); exact=True keeps the sides as they are."""
    if 7 <= segments <= 14 and not exact:
        segments, smooth = segments * 2, True
    elif 15 <= segments <= 20 and smooth and not exact:
        segments = 28
    if profile[0][0] > 1e-6 and profile[-1][0] > 1e-6 and tuple(profile[0]) != tuple(profile[-1]):
        profile = list(profile) + [profile[0]]                # a ring that never reaches the middle: close it
    part = new_part()
    faces = []
    ang = [math.radians(phase) + 2 * math.pi * i / segments for i in range(segments)]

    def pt(r, h, a):
        if axis == "y":
            p = (r * math.sin(a), h, r * math.cos(a))
        elif axis == "x":
            p = (h, r * math.cos(a), r * math.sin(a))
        else:
            p = (r * math.cos(a), r * math.sin(a), h)
        return add(p, at)

    for k in range(len(profile) - 1):
        (r0, h0), (r1, h1) = profile[k], profile[k + 1]
        colour = colours[min(k, len(colours) - 1)] if colours else sw
        for i in range(segments):
            a, b = ang[i], ang[(i + 1) % segments]
            if r0 <= 1e-6 and r1 <= 1e-6:
                continue
            if r0 <= 1e-6:
                pts = [pt(0, h0, a), pt(r1, h1, b), pt(r1, h1, a)]
            elif r1 <= 1e-6:
                pts = [pt(r0, h0, a), pt(r0, h0, b), pt(0, h1, a)]
            else:
                pts = [pt(r0, h0, a), pt(r0, h0, b), pt(r1, h1, b), pt(r1, h1, a)]
            faces.append(Face(pts, colour, tone, mat, smooth, part))
    return outward(faces)


ROUND = {5: 7, 6: 8, 7: 10, 8: 12, 9: 14, 10: 16, 12: 20, 14: 22, 16: 24}


def tube(p0, p1, r, sw, segments=6, r1=None, tone=0.0, smooth=True, phase=0.0, exact=False):
    """A capped round bar between two points, optionally tapering. It gets a few more sides than asked, unless exact."""
    segments = segments if exact else ROUND.get(segments, segments)
    part = new_part()
    r1 = r if r1 is None else r1
    d = norm(sub(p1, p0))
    helper = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
    u = norm(cross(helper, d))
    v = cross(d, u)

    def ring(centre, radius):
        return [add(centre, add(mul(u, radius * math.cos(a)), mul(v, radius * math.sin(a))))
                for a in (math.radians(phase) + 2 * math.pi * i / segments for i in range(segments))]

    a, b = ring(p0, r), ring(p1, r1)
    faces = [Face([a[i], a[(i + 1) % segments], b[(i + 1) % segments], b[i]], sw, tone, "main", smooth, part)
             for i in range(segments)]
    faces.append(Face(a[::-1], sw, tone, "main", smooth, part))
    faces.append(Face(b, sw, tone, "main", smooth, part))
    return outward(faces)


def _bent(points, r):
    """The path with its corners rounded, as a bent rod or a cable has them. Paths that are sampled curves stay."""
    if not 3 <= len(points) <= 14:
        return points
    out = [points[0]]
    for a, p, b in zip(points, points[1:], points[2:]):
        u, v = sub(p, a), sub(b, p)
        lu, lv = length(u), length(v)
        turn = dot(u, v) / max(lu * lv, 1e-12)
        cut = min(3.5 * r, .32 * lu, .32 * lv)
        if turn > .94 or turn < -.6 or cut < .4 * r:
            out.append(p)
            continue
        s, e = sub(p, mul(u, cut / lu)), add(p, mul(v, cut / lv))
        out += [s, tuple((x + 2 * y + z) / 4 for x, y, z in zip(s, p, e)), e]
    return out + [points[-1]]


def path_tube(points, r, sw, sides=4, tone=0.0, smooth=True, up=None):
    """One closed bar following several points (a coil of boerewors, a frame). Five sides or more: a round rod, with
    eight sides at least and its corners bent instead of folded.
    up: for a path that bends in one plane and also climbs, the direction across that plane; the bar then
    never twists where it turns steep."""
    if sides >= 5 and smooth:
        points, sides = _bent([tuple(p) for p in points], r), max(sides, 8)
    part = new_part()
    rings = []
    for i, p in enumerate(points):
        d = norm(sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        if rings and not up and sides >= 5:
            u = norm(sub(u, mul(d, dot(u, d))))              # carried along, so a round rod never twists
        else:
            helper = up or ((0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))
            u = norm(cross(helper, d))
        v = cross(d, u)
        rings.append([add(p, add(mul(u, r * math.cos(a)), mul(v, r * math.sin(a))))
                      for a in (math.pi / sides + 2 * math.pi * k / sides for k in range(sides))])
    faces = []
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            faces.append(Face([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], sw, tone, "main", smooth, part))
    faces.append(Face(rings[0][::-1], sw, tone, "main", smooth, part))
    faces.append(Face(rings[-1], sw, tone, "main", smooth, part))
    return outward(faces)


def blob(centre, radii, sw, subdiv=1, jitter=0.0, seed=1, top_sw=None, low_sw=None, smooth=False):
    """A lumpy ball (leaf clumps, stones, coals)."""
    import random
    if subdiv == 0 and jitter == 0.0:
        subdiv = 1                                           # a clean ball is round; stones and coals stay rough
    rnd = random.Random(seed)
    part = new_part()
    g = (1 + 5 ** 0.5) / 2
    verts = [norm(v) for v in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g),
                               (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    tris = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
            (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
            (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(subdiv):
        mids, fresh = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                mids[key] = len(verts)
                verts.append(norm(add(verts[a], verts[b])))
            return mids[key]

        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            fresh += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        tris = fresh
    placed = []
    for v in verts:
        k = 1.0 + rnd.uniform(-jitter, jitter)
        placed.append((centre[0] + v[0] * radii[0] * k, centre[1] + v[1] * radii[1] * k,
                       centre[2] + v[2] * radii[2] * k))
    faces = []
    for t in tris:
        pts = [placed[i] for i in t]
        n = norm(newell(pts))
        colour = sw
        if top_sw and n[1] > 0.45:
            colour = top_sw
        if low_sw and n[1] < -0.2:
            colour = low_sw
        faces.append(Face(pts, colour, rnd.uniform(-0.04, 0.04), "main", smooth, part))
    return outward(faces)


def painted_wall(origin, u, v, width, height, sw, regions=(), cuts=(), tone=0.0, inset=0.015):
    """One flat rectangle with areas painted in its own plane. u x v points out.
    Regions and cuts are clipped to stay `inset` inside the edges."""
    part = new_part()

    def clamp(p):
        return (min(width - inset, max(inset, p[0])), min(height - inset, max(inset, p[1])))

    regions = [(name, [[clamp(p) for p in ring] for ring in rings]) for name, rings in regions]
    cuts = [(clamp(a), clamp(b)) for a, b in cuts]
    outline = [(0, 0), (width, 0), (width, height), (0, height)]
    faces = []
    for tri, name in paint_triangles(outline, sw, regions, cuts):
        pts = [add(origin, add(mul(u, a), mul(v, b))) for a, b in tri]
        faces.append(Face(pts, name, tone, "main", False, part))
    return faces


def walls(x0, x1, y0, y1, z0, z1, sw, paint=None, levels=(), tone=0.0, top_sw=None, skip=()):
    """A building block: six painted faces. paint[side] = (regions, cuts) in
    the side's own (across, up) coordinates, seen from outside. `levels` are
    heights where the light should be able to change."""
    paint = paint or {}
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    sides = {
        "front": ((x0, y0, z1), (1, 0, 0), (0, 1, 0), w, h),
        "back": ((x1, y0, z0), (-1, 0, 0), (0, 1, 0), w, h),
        "left": ((x1, y0, z1), (0, 0, -1), (0, 1, 0), d, h),
        "right": ((x0, y0, z0), (0, 0, 1), (0, 1, 0), d, h),
        "top": ((x0, y1, z1), (1, 0, 0), (0, 0, -1), w, d),
        "bottom": ((x0, y0, z0), (1, 0, 0), (0, 0, 1), w, d),
    }
    faces = []
    for name, (origin, u, v, a, b) in sides.items():
        if name in skip:
            continue
        regions, cuts = paint.get(name, ((), ()))
        cuts = list(cuts)
        if name not in ("top", "bottom"):
            cuts += [((0.0, lv), (a, lv)) for lv in levels]
        faces += painted_wall(origin, u, v, a, b, top_sw if (name == "top" and top_sw) else sw,
                              regions, cuts, tone)
    return faces


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ngon(cx, cy, r, n, phase=0.0, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(phase) + 2 * math.pi * i / n),
             cy + ry * math.sin(math.radians(phase) + 2 * math.pi * i / n)) for i in range(n)]


def flaps(faces):
    """Which of these faces (lists of corner numbers) lie back to back on the same corners. They enclose nothing, and
    Blender would throw away only one of the two, which leaves a hole: leave out both."""
    seen, out = {}, set()
    for i, f in enumerate(faces):
        k = f.index(min(f))
        turned = tuple(f[k:] + f[:k])
        other = seen.get((turned[0],) + turned[:0:-1])
        if other:
            out |= {i, other.pop()}
        else:
            seen.setdefault(turned, []).append(i)
    return out


def triangulate(face):
    """Triangles of one flat face, keeping its winding and every point on its edge."""
    if len(face.pts) == 3:
        return [face.pts]
    n = newell(face.pts)
    turned = lambda t: dot(cross(sub(face.pts[t[1]], face.pts[t[0]]), sub(face.pts[t[2]], face.pts[t[0]])), n)
    tris = [list(t) if turned(t) >= 0 else list(t)[::-1] for t in tessellate_polygon([[Vector(p) for p in face.pts]])]
    return [[face.pts[i] for i in t] for t in _open_out(tris, face.pts)]


def _open_out(tris, pts):
    """Three points in a straight line can come back as a triangle without any area. Thrown away later, it would leave a
    slit, so its middle point goes to the triangle on the other side of its long edge."""
    def thin(t):
        a, b, c = (pts[i] for i in t)
        long2 = max(dot(e, e) for e in (sub(b, a), sub(c, b), sub(a, c)))
        return length(cross(sub(b, a), sub(c, a))) < max(5e-9, 1e-4 * long2)

    flat = [thin(t) for t in tris]
    for _ in range(4 * len(tris)):
        if not any(flat):
            break
        for i in [i for i, f in enumerate(flat) if f]:
            t = tris[i]
            k = max(range(3), key=lambda k: length(sub(pts[t[k]], pts[t[k - 1]])))
            p, q, r = t[k - 1], t[k], t[k - 2]
            j = next((j for j, o in enumerate(tris) if j != i and not flat[j] and p in o and q in o), None)
            if j is None:
                continue
            o = tris[j]
            while o[2] in (p, q):
                o = o[1:] + o[:1]
            a, b, s = o                                       # the long edge runs from a to b in its neighbour
            tris[i], tris[j] = [a, r, s], [r, b, s]
            flat[i], flat[j] = thin(tris[i]), thin(tris[j])
            break
        else:
            break
    return tris


# ---------------------------------------------------------------- a thing
class Thing:
    """A finished model: named nodes, each a list of faces. The first node is
    the body; the others are loose parts with their own origin."""

    def __init__(self, name, smooth_angle=55.0, ao_reach=0.5, ao_strength=0.34):
        self.name = name
        self.nodes = {name: []}
        self.origins = {name: (0.0, 0.0, 0.0)}
        self.smooth_angle = smooth_angle
        self.ao_reach = ao_reach
        self.ao_strength = ao_strength

    def add(self, *groups, node=None):
        node = node or self.name
        self.nodes.setdefault(node, [])
        self.origins.setdefault(node, (0.0, 0.0, 0.0))
        for g in groups:
            self.nodes[node].extend(g)
        return self

    def part(self, node, origin, faces):
        self.nodes[node] = list(faces)
        self.origins[node] = origin
        return self

    def scale(self, k):
        """The whole thing k times as big, loose parts and their origins too."""
        for node, faces in self.nodes.items():
            for f in faces:
                f.pts = [tuple(k * c for c in p) for p in f.pts]
            self.origins[node] = tuple(k * c for c in self.origins[node])
        return self

    def settle(self, joins=False):
        """Lift what lies almost flush (see proud.py), then stand the thing on y = 0, centred in x and z.
        joins: the thing repeats along x, so its two ends stay exactly where they are."""
        from .proud import proud
        self._stand()
        return proud(self, joins)._stand()

    def _stand(self):
        pts = [p for faces in self.nodes.values() for f in faces for p in f.pts]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        dx, dy, dz = -(lo[0] + hi[0]) / 2, -lo[1], -(lo[2] + hi[2]) / 2
        for node, faces in self.nodes.items():
            move(faces, dx, dy, dz)
            if node != self.name:
                o = self.origins[node]
                self.origins[node] = (o[0] + dx, o[1] + dy, o[2] + dz)
        return self
