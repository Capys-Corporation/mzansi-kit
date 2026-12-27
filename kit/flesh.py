"""One smooth skin around many soft parts, for animals.

    f = Flesh()
    f.tube(points, radii, k)       a bent tube; radii: r or (across, up) at every point; k: how softly it melts in
    f.ball(centre, (rx, ry, rz), k, turn=degrees about x)
    faces = f.skin("ash", paint=[("cream", g), ...], cell=1.8, faces=2600)

The parts are melted together into one distance field, the skin is read off that field on a fine grid, coats are cut
in along clean lines (`g(x, y, z)` above 0 = painted, the last one wins), and then the skin is made light: triangles
are taken out where they change the shape least. Plain Python and numpy, the same result every time.
"""
import heapq
import math

import numpy as np

from . import mesh as m

NEAR = 0.30             # a corner this close to a coat's edge (part of a triangle side) moves onto it


def curve(points, radii, steps=4):
    """A soft line through all the points (Catmull-Rom), with the thickness going along."""
    pts = [np.array(p, float) for p in points]
    rad = [np.array(r if isinstance(r, tuple) else (r, r), float) for r in radii]
    row = [np.concatenate(v) for v in zip(pts, rad)]
    row = [2 * row[0] - row[1]] + row + [2 * row[-1] - row[-2]]
    out = []
    for i in range(1, len(row) - 2):
        a, b, c, d = row[i - 1:i + 3]
        low, high = np.minimum(b, c)[3:], np.maximum(b, c)[3:]
        for s in range(steps):
            t = s / steps
            v = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            v[3:] = np.clip(v[3:], low, high)               # never thicker or thinner than it was told
            out.append(v)
    out.append(row[-2])
    return [tuple(v[:3]) for v in out], [tuple(v[3:]) for v in out]


class Flesh:
    def __init__(self):
        self.parts = []
        self.floor = None               # nothing below this height: a shell or a foot that stands flat

    def tube(self, points, radii, k=2.0, steps=4, both=False, helper=(0.0, 1.0, 0.0)):
        """helper: which way `up` is for the second radius."""
        pts, rad = curve(points, radii, steps)
        for s in ((1, -1) if both else (1,)):
            self.parts.append(("tube", np.array([(s * p[0], p[1], p[2]) for p in pts]), np.array(rad), k, np.array(helper, float)))
        return self

    def ball(self, centre, radii, k=2.0, turn=0.0, both=False):
        for s in ((1, -1) if both else (1,)):
            self.parts.append(("ball", np.array([(s * centre[0], centre[1], centre[2])], float), np.array([radii], float), k, turn))
        return self

    # ------------------------------------------------------------ the field
    def _one(self, part, p, limit):
        """The distance to one part; where it is above `limit` only a number above it."""
        kind, pts, rad, _, extra = part
        if kind == "ball":
            q = p - pts[0]
            c, s = math.cos(math.radians(extra)), math.sin(math.radians(extra))
            q = np.stack([q[:, 0], c * q[:, 1] + s * q[:, 2], -s * q[:, 1] + c * q[:, 2]], 1)
            return _egg(q, rad[0][None, :])
        best = limit + 1.0
        thick = rad.max(1)
        every = p
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            d = b - a
            long = float(np.linalg.norm(d))
            if long < 1e-6:
                continue
            d = d / long
            q = every - a
            t = np.clip(q @ d / long, 0.0, 1.0)
            off = q - (t * long)[:, None] * d                # the ball around the thicker end is always nearer
            mine = np.sqrt((off * off).sum(1)) - max(thick[i], thick[i + 1]) < np.minimum(best, limit)
            if not mine.any():
                continue
            t, away = t[mine], off[mine]
            u = np.cross(extra, d)
            u = u / np.linalg.norm(u) if np.linalg.norm(u) > 0.2 else np.array([1.0, 0.0, 0.0])
            u = u - d * (u @ d)
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            r = rad[i][None, :] * (1 - t)[:, None] + rad[i + 1][None, :] * t[:, None]
            local = np.stack([away @ u, away @ v, away @ d], 1)
            e = _egg(local, np.stack([r[:, 0], r[:, 1], np.minimum(r[:, 0], r[:, 1])], 1))
            best[mine] = np.minimum(best[mine], e)
        return best

    def field(self, p, whole=False):
        """whole: right far from the skin too, not only near it (slower)."""
        out = np.full(len(p), 1e6)
        for part in self.parts:
            k = part[3]
            wide = np.max(part[2], axis=1, keepdims=True)
            low, high = (part[1] - wide).min(0), (part[1] + wide).max(0)
            box = np.maximum(np.maximum(low - p, p - high), 0.0)
            d = np.sqrt((box * box).sum(1))                  # at least this far: enough where the part plays no role
            limit = np.minimum(1e6 if whole else 3 * k + 6.0, out + k)
            close = d < limit
            if close.any():
                d[close] = self._one(part, p[close], limit[close])
            h = np.maximum(k - np.abs(out - d), 0.0) / k
            out = np.minimum(out, d) - h * h * k * 0.25
        return out if self.floor is None else np.maximum(out, self.floor - p[:, 1])

    def slope(self, p, e, whole=False):
        g = np.stack([self.field(p + np.eye(3)[i] * e, whole) - self.field(p - np.eye(3)[i] * e, whole) for i in range(3)], 1) / (2 * e)
        return g

    def settle(self, p, e, times=2):
        """Move corners onto the skin."""
        for _ in range(times):
            d, g = self.field(p), self.slope(p, e)
            p = p - np.clip(d / np.maximum((g * g).sum(1), 0.05), -2 * e, 2 * e)[:, None] * g
        return p

    def onto(self, points, e=0.2):
        """The points of the skin nearest to these places, and which way the skin looks there (two lists of rows)."""
        p = np.array(points, float).reshape(-1, 3)
        todo = np.arange(len(p))
        for _ in range(40):                                  # walk to the skin, however far it is
            d = self.field(p[todo], True)
            far = np.abs(d) >= 0.02 * e
            todo, d = todo[far], d[far]
            if not len(todo):
                break
            g = self.slope(p[todo], e, True)
            size = np.linalg.norm(g, axis=1, keepdims=True)
            way = np.where(size > 1e-6, g / np.maximum(size, 1e-6), np.array([0.0, 1.0, 0.0]))
            p[todo] -= np.clip(d, -20 * e, 20 * e)[:, None] * way
        g = self.slope(p, e)
        return p, g / np.linalg.norm(g, axis=1, keepdims=True)

    def side(self, points, axis=0, way=-1):
        """Where a straight line from these places meets the skin (axis 0, way -1: from far on the left side inwards)."""
        p = np.array(points, float).reshape(-1, 3)
        for _ in range(60):
            d = self.field(p, True)
            if np.abs(d).max() < .05:
                break
            p[:, axis] += way * np.clip(d * .8, -8, 40)
            if axis == 0:
                p[:, 0] = np.maximum(p[:, 0], 0.0)
        return self.onto(p)

    def on(self, x, y, z, e=0.2):
        """The same for one place."""
        p, n = self.onto([(x, y, z)], e)
        return tuple(p[0]), tuple(n[0])

    # ------------------------------------------------------------ the skin
    def skin(self, sw, paint=(), cell=1.0, faces=2600, tone=0.0, shade=None):
        """shade(x, y, z): how much lighter (+) or darker (-) the coat is there, soft from corner to corner."""
        low = np.min([(p[1] - np.max(p[2], axis=1, keepdims=True)).min(0) for p in self.parts], 0) - 2.3 * cell
        high = np.max([(p[1] + np.max(p[2], axis=1, keepdims=True)).max(0) for p in self.parts], 0) + 2.3 * cell
        n = np.ceil((high - low) / cell).astype(int) + 1
        axes = [low[i] + cell * np.arange(n[i]) for i in range(3)]
        grid = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        spine = np.concatenate([part[1] for part in self.parts])
        assert (self.field(spine) < 0).all(), "the middle of a part lies outside the skin"
        value = np.concatenate([self.field(part) for part in np.array_split(grid, max(1, len(grid) // 60000))]).reshape(n)
        verts, tris = _crumbs(*_nets(value, low, cell))
        verts = self.settle(verts, cell * 0.25)
        kind = np.zeros(len(tris), int)
        for i, (_, g) in enumerate(paint):
            verts, tris, kind = _cut(verts, tris, kind, g, i + 1)
            verts = self.settle(verts, cell * 0.25, 1)
        verts, tris, kind = _lighten(verts, tris, kind, faces)
        _closed(tris)
        names = [sw] + [name for name, _ in paint]
        part = m.new_part()
        if shade is None:
            return [m.Face([verts[i] for i in t], names[c], tone, "main", True, part) for t, c in zip(tris, kind)]
        tones = tone + np.asarray(shade(*np.array(verts).T), float) * np.ones(len(verts))
        return [m.Face([verts[i] for i in t], names[c], tuple(float(tones[i]) for i in t), "main", True, part) for t, c in zip(tris, kind)]


def _egg(q, r):
    """How far a point is from an egg shape (near the skin this is the true distance)."""
    a = np.sqrt(((q / r) ** 2).sum(1))
    b = np.sqrt(((q / (r * r)) ** 2).sum(1))
    return np.where(b > 1e-9, a * (a - 1.0) / np.maximum(b, 1e-9), -r.min(1))


def _whole(name):
    """Do the inside corners of a box hang together along its edges, and the outside ones too?"""
    for want in (1, 0):
        own = [c for c in range(8) if (name >> c & 1) == want]
        if not own:
            continue
        seen, todo = {own[0]}, [own[0]]
        while todo:
            c = todo.pop()
            for bit in (1, 2, 4):
                if (c ^ bit) in own and (c ^ bit) not in seen:
                    seen.add(c ^ bit)
                    todo.append(c ^ bit)
        if len(seen) != len(own):
            return False
    return True


WHOLE = np.array([_whole(i) for i in range(256)])


def _clear(f, cell):
    """Where two bits of skin meet in one box of the grid, push the corner nearest to the skin to the other side."""
    n = f.shape
    at = lambda a, c: a[(c & 1):n[0] - 1 + (c & 1), (c >> 1 & 1):n[1] - 1 + (c >> 1 & 1), (c >> 2):n[2] - 1 + (c >> 2)]
    for _ in range(60):
        name = sum((at(f, c) < 0).astype(int) << c for c in range(8))
        bad = np.argwhere(~WHOLE[name])
        if not len(bad):
            return f
        f = f.copy()
        for x, y, z in bad:
            spots = [(x + (c & 1), y + (c >> 1 & 1), z + (c >> 2)) for c in range(8)]
            if _ > 8:                                        # it will not settle: take flesh away, that always ends
                spots = [q for q in spots if f[q] < 0] or spots
            i = min(spots, key=lambda q: (abs(f[q]), q))
            f[i] = -0.02 * cell if f[i] >= 0 else 0.02 * cell
    raise AssertionError("the skin touches itself: try another cell size")


def _nets(f, low, cell):
    """The skin where the field is 0: one corner in every box of the grid that the skin runs through."""
    f = _clear(f, cell)
    inside = f < 0
    n = np.array(f.shape)
    box = np.zeros(n - 1, int)
    total, count = np.zeros(tuple(n - 1) + (3,)), np.zeros(tuple(n - 1))
    corner = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    cutout = lambda a, c: a[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]]
    for a in corner:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(c + (i == axis) for i, c in enumerate(a))
            fa, fb = cutout(f, a), cutout(f, b)
            hit = (fa < 0) != (fb < 0)
            t = np.where(hit, fa / np.where(hit, fa - fb, 1.0), 0.0)
            for i in range(3):
                total[..., i] += np.where(hit, a[i] + (t if i == axis else 0.0), 0.0)
            count += hit
    used = count > 0
    box[used] = np.arange(used.sum())
    where = np.argwhere(used)
    verts = low + cell * (where + total[used] / count[used][:, None])
    tris = []
    for axis in range(3):
        step = np.eye(3, dtype=int)
        end = [n[i] - (i == axis) for i in range(3)]
        a = inside[:end[0], :end[1], :end[2]]
        b = inside[step[axis][0]:, step[axis][1]:, step[axis][2]:]
        u, v = step[(axis + 1) % 3], step[(axis + 2) % 3]
        for x, y, z in np.argwhere(a != b):
            p = np.array((x, y, z))
            four = [box[tuple(p - u - v)], box[tuple(p - v)], box[tuple(p)], box[tuple(p - u)]]
            if not inside[x, y, z]:
                four = four[::-1]
            d0 = ((verts[four[0]] - verts[four[2]]) ** 2).sum()
            d1 = ((verts[four[1]] - verts[four[3]]) ** 2).sum()
            tris += [(four[0], four[1], four[2]), (four[0], four[2], four[3])] if d0 <= d1 else [(four[1], four[2], four[3]), (four[1], four[3], four[0])]
    return verts, np.array(tris)


def _crumbs(verts, tris, least=0.015):
    """Leave out loose bits: the tip of something thinner than the grid."""
    own = np.arange(len(verts))
    while True:                                              # every corner takes the lowest name around it
        low = own[tris].min(1)
        new = own.copy()
        for i in range(3):
            np.minimum.at(new, tris[:, i], low)
        new = new[new]
        if (new == own).all():
            break
        own = new
    name = own[tris[:, 0]]
    count = np.bincount(name, minlength=len(verts))
    tris = tris[count[name] >= least * len(tris)]
    used = np.unique(tris)
    back = np.zeros(len(verts), int)
    back[used] = np.arange(len(used))
    return verts[used], back[tris]


def _cut(verts, tris, kind, g, name):
    """Cut the skin along g = 0 and give everything above it the coat `name`."""
    at = lambda p: np.asarray(g(p[:, 0], p[:, 1], p[:, 2]), float) * np.ones(len(p))
    value = at(verts)
    edges = np.unique(np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1), axis=0)
    a, b = value[edges[:, 0]], value[edges[:, 1]]
    hit = (a > 0) != (b > 0)
    edges, t = edges[hit], (a[hit] / (a[hit] - b[hit]))
    move = {}
    for (i, j), q in zip(edges, t):                          # corners near the line go onto it
        for v, far, other in ((i, q, j), (j, 1 - q, i)):
            if far < NEAR and (v not in move or far < move[v][0]):
                move[v] = (far, other)
    verts = verts.copy()
    old = verts.copy()
    for v, (far, other) in move.items():
        verts[v] = old[v] + (old[other] - old[v]) * far
        value[v] = 0.0
    fresh, made, out, coats = [], {}, [], []

    def middle(i, j):
        key = (min(i, j), max(i, j))
        if key not in made:
            q = value[i] / (value[i] - value[j])
            made[key] = len(verts) + len(fresh)
            fresh.append(verts[i] + (verts[j] - verts[i]) * q)
        return made[key]

    for tri, old_coat in zip(tris.tolist(), kind.tolist()):
        side = [0 if value[v] == 0 else (1 if value[v] > 0 else -1) for v in tri]
        if max(side) <= 0 or min(side) >= 0:
            out.append(tri)
            coats.append(name if max(side) > 0 else old_coat)
            continue
        while not (side[0] == 0 or (side[0] != side[1] and side[0] != side[2] and 0 not in side)):
            tri, side = tri[1:] + tri[:1], side[1:] + side[:1]
        i, j, k = tri
        if side[0] == 0:
            c = middle(j, k)
            out += [[i, j, c], [i, c, k]]
            coats += [name if side[1] > 0 else old_coat, name if side[2] > 0 else old_coat]
        else:
            p, q = middle(i, j), middle(i, k)
            out += [[i, p, q], [p, j, k], [p, k, q]]
            one, two = (name, old_coat) if side[0] > 0 else (old_coat, name)
            coats += [one, two, two]
    if fresh:
        verts = np.concatenate([verts, np.array(fresh)])
    return verts, np.array(out), np.array(coats)


def _lighten(verts, tris, kind, wanted):
    """Take out edges, cheapest first (quadric error), until `wanted` triangles are left. Coats keep their edges."""
    P = [tuple(v) for v in verts.tolist()]
    T = [list(t) for t in tris.tolist()]
    C = kind.tolist()
    alive = [True] * len(T)
    round_v = [set() for _ in P]
    for i, t in enumerate(T):
        for v in t:
            round_v[v].add(i)
    Q = [[0.0] * 10 for _ in P]

    def plane(v, a, b, c, d, w):
        q = Q[v]
        for i, x in enumerate((a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d)):
            q[i] += w * x

    def normal(p0, p1, p2):
        n = m.cross(m.sub(p1, p0), m.sub(p2, p0))
        l = m.length(n)
        return ((n[0] / l, n[1] / l, n[2] / l), l / 2) if l > 1e-12 else ((0.0, 0.0, 0.0), 0.0)

    for t in T:
        n, area = normal(*(P[v] for v in t))
        for v in t:
            plane(v, *n, -m.dot(n, P[t[0]]), area)
    coat_of, edge = {}, set()
    for t, c in zip(T, C):
        for i in range(3):
            coat_of.setdefault((min(t[i], t[i - 1]), max(t[i], t[i - 1])), []).append((c, t))
    border = [False] * len(P)
    for (a, b), two in coat_of.items():
        if len(two) == 2 and two[0][0] != two[1][0]:
            edge.add((a, b))
            border[a] = border[b] = True
            along = m.sub(P[b], P[a])
            for _, t in two:                                 # a wall through the coat's edge
                n, _ = normal(*(P[v] for v in t))
                w = m.cross(along, n)
                l = m.length(w) or 1.0
                w = (w[0] / l, w[1] / l, w[2] / l)
                for v in (a, b):
                    plane(v, *w, -m.dot(w, P[a]), 1.5 * m.dot(along, along))

    def worth(q, p):
        x, y, z = p
        return (q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y
                + q[7] * z * z + 2 * q[8] * z + q[9])

    def spot(a, b):
        q = [x + y for x, y in zip(Q[a], Q[b])]
        pa, pb = P[a], P[b]
        size = m.dot(m.sub(pa, pb), m.sub(pa, pb))
        if border[a] != border[b]:
            choice = [pa if border[a] else pb]
        else:
            mid = tuple((x + y) / 2 for x, y in zip(pa, pb))
            choice = [mid, pa, pb]
            a00, a01, a02, b0, a11, a12, b1, a22, b2, _ = q
            det = a00 * (a11 * a22 - a12 * a12) - a01 * (a01 * a22 - a12 * a02) + a02 * (a01 * a12 - a11 * a02)
            if abs(det) > 1e-7 * (a00 + a11 + a22) ** 3:
                x = -(b0 * (a11 * a22 - a12 * a12) - a01 * (b1 * a22 - a12 * b2) + a02 * (b1 * a12 - a11 * b2)) / det
                y = -(a00 * (b1 * a22 - a12 * b2) - b0 * (a01 * a22 - a12 * a02) + a02 * (a01 * b2 - b1 * a02)) / det
                z = -(a00 * (a11 * b2 - b1 * a12) - a01 * (a01 * b2 - b1 * a02) + b0 * (a01 * a12 - a11 * a02)) / det
                if m.dot(m.sub((x, y, z), mid), m.sub((x, y, z), mid)) < size:
                    choice.append((x, y, z))
        cost, best = min((worth(q, p), i) for i, p in enumerate(choice))
        return max(cost, 0.0) + 2e-4 * size * size, choice[best]

    stamp = [0] * len(P)
    heap = []

    def offer(a, b):
        a, b = (a, b) if a < b else (b, a)
        if border[a] and border[b] and (a, b) not in edge:
            return
        cost, p = spot(a, b)
        heapq.heappush(heap, (cost, a, b, stamp[a], stamp[b], p))

    for a, b in coat_of:
        offer(a, b)
    left = len(T)
    while left > wanted and heap:
        cost, a, b, sa, sb, p = heapq.heappop(heap)
        if stamp[a] != sa or stamp[b] != sb or not round_v[a] or not round_v[b]:
            continue
        both = round_v[a] & round_v[b]
        if len(both) != 2:
            continue
        near_a = {v for i in round_v[a] for v in T[i]} - {a, b}
        near_b = {v for i in round_v[b] for v in T[i]} - {a, b}
        if len(near_a & near_b) != 2 or len(near_a | near_b) < 4:   # it would pinch the skin
            continue
        good = True
        for v, other in ((a, b), (b, a)):
            for i in round_v[v] - both:
                now = [P[x] for x in T[i]]
                new = [p if x == v else P[x] for x in T[i]]
                n0, s0 = normal(*now)
                n1, s1 = normal(*new)
                if s1 < 1e-9 or m.dot(n0, n1) < 0.35:
                    good = False
                    break
                longest = max(m.dot(m.sub(new[x], new[x - 1]), m.sub(new[x], new[x - 1])) for x in range(3))
                if s1 / longest < 0.055 and s1 / longest < 0.9 * s0 / max(m.dot(m.sub(now[x], now[x - 1]), m.sub(now[x], now[x - 1])) for x in range(3)):
                    good = False                             # no needles
                    break
            if not good:
                break
        if not good:
            continue
        for i in both:
            alive[i] = False
            for v in T[i]:
                round_v[v].discard(i)
        left -= 2
        for i in round_v[b]:
            T[i][T[i].index(b)] = a
            round_v[a].add(i)
        round_v[b] = set()
        P[a] = p
        Q[a] = [x + y for x, y in zip(Q[a], Q[b])]
        stamp[a] += 1
        stamp[b] += 1
        for v in near_b:
            key = (min(b, v), max(b, v))
            if key in edge:
                edge.discard(key)
                edge.add((min(a, v), max(a, v)))
        edge.discard((min(a, b), max(a, b)))
        border[a] = border[a] or border[b]
        for v in {v for i in round_v[a] for v in T[i]} - {a}:
            offer(a, v)
    keep = [i for i in range(len(T)) if alive[i]]
    return P, [tuple(T[i]) for i in keep], [C[i] for i in keep]


def _closed(tris):
    seen = {}
    for t in tris:
        for i in range(3):
            key = (t[i], t[(i + 1) % 3])
            assert key not in seen, "the skin touches itself: try another cell size"
            seen[key] = True
    assert all((b, a) in seen for a, b in seen), "the skin has a hole"
