"""Sport and play, in centimetres. No team colours or emblems."""
import math
import random

from kit import mesh as m
from kit.flesh import curve
from things.common import cm, metres


# ---------------------------------------------------------------- shapes the school, sport and party files share
def soft(points, steps=3):
    """More points along a soft line through the given ones."""
    k = len(points[0])
    return [p[:k] for p in curve([tuple(p) + (0,) * (3 - k) for p in points], [1.0] * len(points), steps)[0]]


def loft(rings, sw, colour=None, ends=(None, None), smooth=True, ring=False, edge=False):
    """A closed skin over rows of points, all of one length. colour(row, side) paints single faces; ends: the two caps;
    ring: the last row joins the first and there are no caps."""
    part, n, out = m.new_part(), len(rings[0]), []
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if ring else [])
    for i, (a, b) in enumerate(pairs):
        for k in range(n):
            j = (k + 1) % n
            c = colour(i, k) if colour else sw
            q = [a[k], a[j], b[j], b[k]]
            u = m.newell(q)
            flat = abs(m.dot(m.sub(q[2], q[0]), u)) < 1e-6 * m.length(u) and abs(m.dot(m.sub(q[3], q[0]), u)) < 1e-6 * m.length(u)
            out += [m.Face(t, c, 0.0, "main", smooth, part) for t in ([q] if flat else [[q[0], q[1], q[2]], [q[0], q[2], q[3]]])]
    if edge:                                                  # a sheet: its two ends are strips that may curve
        for row, sw_, turn in ((rings[0], ends[0] or sw, True), (rings[-1], ends[1] or sw, False)):
            for j in range(n // 2 - 1):
                a, b, c, d = row[j], row[j + 1], row[n - 2 - j], row[n - 1 - j]
                out += [m.Face(q[::-1] if turn else q, sw_, 0.0, "main", smooth, part) for q in ([a, b, c], [a, c, d])]
    elif not ring:
        out += [m.Face(rings[0][::-1], ends[0] or sw, 0.0, "main", smooth, part), m.Face(rings[-1], ends[1] or sw, 0.0, "main", smooth, part)]
    return m.outward(out)


def sheet(grid, thick, sw, colour=None):
    """Cloth, a net or a page: rows of points with a little thickness. colour(row, column) paints both sides."""
    n, k = len(grid), len(grid[0])
    rows = []
    for i in range(n):
        up, low = [], []
        for j in range(k):
            a = m.sub(grid[min(i + 1, n - 1)][j], grid[max(i - 1, 0)][j])
            b = m.sub(grid[i][min(j + 1, k - 1)], grid[i][max(j - 1, 0)])
            d = m.mul(m.norm(m.cross(a, b)), thick / 2)
            up.append(m.add(grid[i][j], d))
            low.append(m.sub(grid[i][j], d))
        rows.append(up + low[::-1])
    pick = (lambda i, q: colour(i, min(q if q < k else 2 * k - 2 - q, k - 2) if q not in (k - 1, 2 * k - 1) else (k - 2 if q == k - 1 else 0))) if colour else None
    return loft(rows, sw, pick, ends=(colour(0, 0), colour(n - 2, 0)) if colour else (None, None), edge=True)


def ribbon(points, wide, thick, sw, across, steps=0, colour=None):
    """A flat band along the points. across: which way it is wide, one direction for all or one for every point."""
    many = isinstance(across, list)
    if steps:
        both = curve(points, [1.0] * len(points), steps)[0]
        across, points = (curve(across, [1.0] * len(points), steps)[0] if many else across), both
    rows = []
    for i, p in enumerate(points):
        d = m.norm(m.sub(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        n = m.norm(m.cross(d, across[i] if many else across))
        a, n = m.mul(m.cross(n, d), wide / 2), m.mul(n, thick / 2)
        rows.append([m.add(p, m.add(m.mul(a, x), m.mul(n, y))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return loft(rows, sw, colour)


def cells(xs, ys, zs, paint):
    """A box whose faces are cut along the given lines, so stripes and windows lie in the face itself.
    paint(side, x, y, z) gives the colour of the piece around that point; side is front, back, left, right, top or bottom."""
    part, out = m.new_part(), []
    lines = (xs, ys, zs)
    for axis, (low, high) in enumerate((("right", "left"), ("bottom", "top"), ("back", "front"))):
        u, v = [a for a in range(3) if a != axis]
        for at, side in ((lines[axis][0], low), (lines[axis][-1], high)):
            for a0, a1 in zip(lines[u], lines[u][1:]):
                for b0, b1 in zip(lines[v], lines[v][1:]):
                    q = []
                    for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                        p = [0, 0, 0]
                        p[axis], p[u], p[v] = at, a, b
                        q.append(tuple(p))
                    want = 1 if side in ("left", "top", "front") else -1
                    if m.newell(q)[axis] * want < 0:
                        q.reverse()
                    out.append(m.Face(q, paint(side, *m.centroid(q)), 0.0, "main", False, part))
    return out


def stroke(points, wide):
    """The outline of a chalk line through the points, to paint with."""
    left, right, n = [], [], len(points)
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, n - 1)]
        d = [m.norm((q[0] - r[0], q[1] - r[1], 0)) for q, r in ((p, a), (b, p)) if q != r]
        x, y = -sum(q[1] for q in d), sum(q[0] for q in d)
        size = max(x * -d[0][1] + y * d[0][0], .5)
        x, y = x / size * wide / 2, y / size * wide / 2
        left.append((p[0] + x, p[1] + y))
        right.append((p[0] - x, p[1] - y))
    return left + right[::-1]


def grounded(faces, y=0.0):
    """Set a loose piece down: its lowest point on the height y."""
    return m.move(faces, 0, y - min(p[1] for f in faces for p in f.pts), 0)


def flat_book(w, d, h, sw):
    """A book that is one of the small things on a desk: a plain block, the pages painted on three sides."""
    b = min(.4, h * .26)
    return cells([-w / 2, w / 2], [0, b, h - b, h], [-d / 2, d / 2], lambda side, x, y, z: "sign_white" if side in ("left", "front", "back") and b < y < h - b else sw)


def book(w, d, h, sw, board=.35, back=True):
    """Lies flat, its spine to -x: two boards, the pages a little inside them. Its middle over 0, 0."""
    x0, x1, z0, z1 = -w / 2, w / 2, -d / 2, d / 2
    g = m.box(x0 + .1, x1 - .7, board * .7, h - board * .7, z0 + .6, z1 - .6, "sign_white")
    line = [(x0, 0), (x1, 0), (x1, board), (x0 + board, board), (x0 + board, h - board), (x1, h - board), (x1, h), (x0, h)]
    return g + m.prism(line, z0, z1, sw)


def _ball(r, at=(0, 0, 0), pieces=1, dark="black", light="sign_white", seam="ash"):
    """A soccer ball as it is sewn: twelve dark panels, twenty light ones, and the seams between them a little sunk."""
    g = (1 + 5 ** .5) / 2
    corners = [m.norm(v) for v in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g),
                                   (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    near = lambda a: [b for b in range(12) if b != a and m.dot(corners[a], corners[b]) > .4]
    third = lambda a, b: m.add(m.mul(corners[a], 2 / 3), m.mul(corners[b], 1 / 3))

    def around(points):
        """In order round their middle, seen from outside."""
        c = m.norm(m.centroid(points))
        u = m.norm(m.sub(points[0], m.mul(c, m.dot(points[0], c))))
        v = m.cross(c, u)
        return sorted(points, key=lambda p: math.atan2(m.dot(p, v), m.dot(p, u)))

    panels = [(around([third(a, b) for b in near(a)]), dark) for a in range(12)]
    for a in range(12):
        for b in near(a):
            for c in near(a):
                if a < b < c and c in near(b):
                    panels.append((around([third(*q) for q in ((a, b), (b, a), (b, c), (c, b), (c, a), (a, c))]), light))
    part, out = m.new_part(), []
    for ring, sw in panels:
        c = m.norm(m.centroid(ring))
        edge = [m.norm(m.add(m.mul(p, 1 - k / pieces), m.mul(q, k / pieces))) for p, q in zip(ring, ring[1:] + ring[:1]) for k in range(pieces)]
        at_ = lambda t, high: [m.mul(m.norm(m.add(m.mul(p, 1 - t), m.mul(c, t))), high) for p in edge]
        rows = [at_(0, r * .985), at_(.055 if sw == light else .07, r), at_(.5, r)]
        for i, name in ((0, seam), (1, sw)):
            for k in range(len(edge)):
                j = (k + 1) % len(edge)
                p, q, s, t = rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]
                out += [m.Face([p, q, s], name, 0.0, "main", True, part), m.Face([p, s, t], name, 0.0, "main", True, part)]
        top = m.mul(c, r)
        out += [m.Face([rows[2][k], rows[2][(k + 1) % len(edge)], top], sw, 0.0, "main", True, part) for k in range(len(edge))]
    return m.move(m.outward(out), *at)


def soccer_ball():
    t = cm("sport_soccer_ball_a", 60)
    return metres(t.add(grounded(m.rotate(m.rotate(_ball(11, pieces=2), "x", 24), "z", 9))))


def goal_pipe():
    t = cm("sport_goal_pipe_a", 60, .5)
    t.add(m.path_tube([(-250, 0, 0), (-250, 188, 0), (-238, 200, 0), (238, 200, 0), (250, 188, 0), (250, 0, 0)], 4.5, "sign_white", sides=7, up=(0, 0, 1)))
    for s in (-1, 1):
        t.add(m.path_tube([(s * 249, 193, 0), (s * 249, 193, -45), (s * 249, 12, -119), (s * 249, 2.6, -110), (s * 249, 2.6, -4)], 2.6, "sign_white", sides=5, up=(1, 0, 0)))
    t.add(m.tube((-250, 2.6, -118), (250, 2.6, -118), 2.6, "sign_white", segments=5))
    slope = lambda y: -45 - 74 * (193 - y) / 189                                                          # how deep the net is at a height
    for i in range(1, 16):                                    # the net
        x = -250 + 500 * i / 16
        t.add(m.path_tube([(x, 198, -3), (x, 193, -45), (x, 3, -119)], .8, "galv", sides=3))
    for k in range(1, 7):
        y = 193 - 27 * k
        t.add(m.tube((-249, y, slope(y)), (249, y, slope(y)), .8, "galv", segments=3))
    t.add(m.tube((-249, 195, -23), (249, 195, -23), .8, "galv", segments=3))
    for s in (-1, 1):                                         # and its two sides
        for k in range(1, 7):
            y = 193 - 27 * k
            t.add(m.tube((s * 249, y, -1), (s * 249, y, slope(y)), .8, "galv", segments=3))
        for z in (-28, -56, -84):
            t.add(m.tube((s * 249, 2, z), (s * 249, 193 if z > -45 else 193 + (z + 45) * 189 / 74, z), .8, "galv", segments=3))
    t.add(_ball(11, (-120, 10.9, 60)))
    return metres(t)


def _slop(sole, band):
    """A left slip-slop, toe to +z, standing on y = 0: 27 cm long."""
    line = soft([(-2.6, -13.2), (1.8, -13.2), (3.4, -9), (3.2, -2), (4.6, 5), (4.4, 10.4), (1.8, 13.4), (-2.6, 13.2), (-5, 9.4), (-5, 3), (-3.6, -3), (-3.8, -9.6), (-2.6, -13.2)], 2)[:-1]
    g = m.prism(line, 0, 2.2, sole, axis="y", bevel=.45)
    for x, dx in ((3.3, .6), (-3.6, -.6)):
        g += ribbon([(-1.4, 1.6, 7.6), (-1.3, 4.2, 6.2), (x * .72, 5.4, 1.6), (x + dx * .3, 3.6, -2.6), (x - dx * .2, 1.4, -4.2)], 1.7, .5, band, (.85 if x > 0 else -.85, 0, .5), steps=2)
    return g


def goal_stones():
    t = cm("sport_goal_stones_a")
    for x, seed in ((-110, 3), (110, 8)):
        low = grounded(m.blob((x, 11, 0), (17, 12, 15), "concrete", subdiv=1, jitter=.09, seed=seed))
        t.add(low, m.blob((x + 3, 26, 1), (11, 7, 10), "concrete_dark", subdiv=1, jitter=.07, seed=seed + 1))
        t.add(grounded(m.blob((x - 14 if x > 0 else x + 17, 4, 9), (6, 5, 5), "concrete_dark", subdiv=0, jitter=.1, seed=seed + 2)))
    t.add(_ball(11, (28, 10.9, 62)))
    t.add(m.move(m.rotate(_slop("blue", "sky"), "y", 14), -122, 0, 33))                                    # slip-slops left at the post
    t.add(m.move(m.rotate(m.mirror_x(_slop("blue", "sky")), "y", -24), -101, 0, 38))
    return metres(t)


def rugby_posts():
    t = cm("sport_rugby_posts_a", 60, .5)
    for x in (-280, 280):
        t.add(m.tube((x, 0, 0), (x, 1050, 0), 5.5, "sign_white", segments=8, r1=4))
        t.add(m.tube((x, 0, 0), (x, 170, 0), 22, "blue", segments=9), m.tube((x, 70, 0), (x, 100, 0), 24.5, "yellow", segments=9))
    t.add(m.tube((-280, 300, 0), (280, 300, 0), 5, "sign_white", segments=8))
    return metres(t)


def rugby_ball():
    """Four panels sewn along its length, no laces: those belong to another game."""
    t = cm("sport_rugby_ball_a", 60)
    angles = [math.radians(45 + 90 * q + a) for q in range(4) for a in (-1.5, 1.5, 19, 36, 54, 71)]
    wave = [abs(((math.degrees(a) - 45) / 90 + .5) % 1 - .5) * 2 for a in angles]                          # 0 on a seam, 1 in the middle of a panel
    half = [(14.45, 0), (13.9, .1), (12.6, .7), (10.6, 1.8), (8.4, 2.2), (6.6, 2.2), (3.4, 1.0)]
    stations = [(-x, -k) for x, k in half] + [(0, 0)] + half[::-1]
    rows = []
    for x, k in stations:
        row = []
        for a, w in zip(angles, wave):
            q = x + k * (w - .5)
            r = 9.4 * max(1 - (abs(q) / 14.56) ** 2.15, 0) ** .60
            if (round(math.degrees(a)) - 45) % 90 not in (1, 2, 88, 89):
                r *= 1.004
            row.append((q, r * math.cos(a), r * math.sin(a)))
        rows.append(row)
    names = ["teal"] * 3 + ["sign_white", "orange"] + ["sign_white"] * 4 + ["orange", "sign_white"] + ["teal"] * 3
    ball = loft(rows, "teal", lambda i, k: "charcoal" if k % 6 == 0 else names[i])
    t.add(m.move(ball, 0, 12.2, 0))
    t.add(m.lathe([(3.9, 0), (6.4, 0), (6.7, .7), (5.4, 2.6), (5.2, 4.3), (4.5, 4.4), (4.0, 3.2)], 12, "orange"))        # the kicking tee, a ring
    return metres(t)


def cricket():
    t = cm("sport_cricket_set_a")
    for x in (-9, 0, 9):
        t.add(m.lathe([(0, 2.5), (1.8, 2.5), (1.8, 68), (1.6, 69.4), (1.8, 70), (1.7, 71), (0, 71)], 7, "bread", at=(x, 0, 0)))
    for x in (-4.6, 4.6):                                     # two turned bails, end to end
        t.add(m.lathe([(0, -4.4), (.55, -4.4), (.55, -3), (1.05, -2.6), (1.05, 2.6), (.55, 3), (.55, 4.4), (0, 4.4)], 7, "wood_dark", at=(x, 71.6, 0), axis="x"))
    t.add(m.box(-26, 26, 0, 3.4, -5, 5, "wood_dark", bevel=.5))
    rows = []                                                 # the bat: a flat face, a ridge down the back, round shoulders
    for y, w, d, e in ((0, 4.4, 1.5, .8), (.8, 5.2, 2.2, 1.2), (12, 5.4, 4.2, 1.5), (26, 5.4, 4.6, 1.5), (42, 5.3, 3.2, 1.3), (50, 5.1, 2.4, 1.1), (54, 3.8, 2.2, 1.2), (57, 1.9, 2.0, 1.5)):
        rows.append([(-w, y, -e), (-w * .9, y, 0), (w * .9, y, 0), (w, y, -e), (w * .3, y, -d), (-w * .3, y, -d)])
    bat = loft(rows, "cream", lambda i, k: "teal" if i == 5 and k == 1 else "cream")
    grip = [(0, 54.5), (1.4, 54.5), (1.75, 58)]
    for i in range(6):
        grip += [(1.8, 59 + 4 * i), (1.55, 61 + 4 * i)]
    bat += m.lathe(grip + [(1.8, 83), (2.1, 84), (1.7, 85), (0, 85)], 8, "blue", at=(0, 0, -1.2), colours=["bread", "bread"] + ["blue"] * 30)
    bat = m.rotate(m.rotate(bat, "x", -11), "z", 5)
    t.add(grounded(m.move(bat, 13.6, 0, 17.2)))
    line = [math.radians(q) for q in (-90, -62, -34, -5, 5, 34, 62, 90)]
    ball = m.lathe([(max(3.7 * math.cos(q), 0), 3.7 * math.sin(q)) for q in line], 10, "red", colours=["red"] * 3 + ["cream"] + ["red"] * 3)
    t.add(m.move(m.rotate(ball, "x", 38), -34.4, 3.65, 9))
    return metres(t)


def netball():
    t = cm("sport_netball_hoop_a", 60, .4)
    t.add(m.lathe([(0, 0), (38, 0), (38, 4), (36.6, 5.6), (10, 9), (7, 14), (0, 14)], 12, "charcoal", smooth=False))
    t.add(m.tube((0, 6, 0), (0, 306, 0), 4.0, "sign_white", segments=8), m.lathe([(0, 0), (4.4, 0), (4.4, 1.4), (0, 2.6)], 8, "red", at=(0, 305.4, 0)))
    n = 14
    ring = [(19 * math.sin(math.tau * i / 20), 303, 34 - 19 * math.cos(math.tau * i / 20)) for i in range(20)]
    t.add(_hoop(ring, 1.3, "red"))
    t.add(m.box(-5, 5, 288, 306, -4.8, 4.9, "red", bevel=.6))                                             # the bracket round the pole, two arms and a stay
    for s in (-1, 1):
        t.add(m.tube((s * 3.4, 303, 3), (s * 7, 303, 17.4), 1.3, "red", segments=6))
    t.add(m.tube((0, 290.5, 3), (0, 302.4, 15.6), 1.1, "red", segments=6))
    rows = ((18.7, 302.4), (17.2, 290), (15, 278), (13, 266), (11.6, 255))                                  # the net, knotted in diamonds
    at = lambda i, k: (rows[k][0] * math.sin(math.tau * (i + .5 * (k % 2)) / n), rows[k][1], 34 - rows[k][0] * math.cos(math.tau * (i + .5 * (k % 2)) / n))
    for k in range(4):
        for i in range(n):
            for j in ((i, i - 1) if k % 2 == 0 else (i, i + 1)):
                t.add(m.tube(at(i, k), at(j, k + 1), .5, "sign_white", segments=3, exact=True))
    return metres(t)


def _hoop(points, r, sw, sides=5):
    """A closed ring through the points."""
    n, part, rows = len(points), m.new_part(), []
    mid = m.centroid(points)
    for i, p in enumerate(points):
        d = m.norm(m.sub(points[(i + 1) % n], points[i - 1]))
        u = m.norm(m.sub(p, mid))
        v = m.cross(d, u)
        rows.append([m.add(p, m.add(m.mul(u, r * math.cos(math.tau * k / sides)), m.mul(v, r * math.sin(math.tau * k / sides)))) for k in range(sides)])
    fs = []
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        fs += [m.Face([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], sw, 0.0, "main", True, part) for k in range(sides)]
    return m.outward(fs)


def vuvuzela():
    t = cm("sport_vuvuzela_a", 60)
    rows = [(0, -29.4), (1.0, -30.2), (1.5, -31), (1.9, -30.6), (1.9, -29.6), (1.0, -27), (1.3, -10), (1.8, 6), (2.5, 16), (3.6, 23), (4.9, 28), (6.2, 30.6), (5.9, 30.95),
            (4.4, 27.6), (3.1, 22.6), (2.0, 15), (1.3, 5), (0, 4)]                                         # open at the wide end, dark inside
    t.add(m.lathe(rows, 14, "yellow", axis="x", colours=["ochre"] * 2 + ["yellow"] * 10 + ["ochre", "interior", "black", "black", "black"]))
    return metres(t)


def _disc(x, z, y, r, h, sw):
    return m.lathe([(0, 0), (r, 0), (r, h * .7), (r * .8, h), (0, h)], 9, sw, at=(x, y, z))


def morabaraba():
    t = cm("sport_morabaraba_a")
    lines = []
    w = .55
    for s in (19, 12.5, 6):                                   # three squares, joined at the middles and the corners
        lines += [("sign_white", [m.rect(-s - w, -s - w, s + w, -s + w)]), ("sign_white", [m.rect(-s - w, s - w, s + w, s + w)]),
                  ("sign_white", [m.rect(-s - w, -s + w, -s + w, s - w)]), ("sign_white", [m.rect(s - w, -s + w, s + w, s - w)])]
    for a, b in ((-19, -6), (6, 19)):
        lines += [("sign_white", [m.rect(a + w, -w, a + 6.5 - w, w)]), ("sign_white", [m.rect(a + 6.5 + w, -w, b - w, w)]),
                  ("sign_white", [m.rect(-w, a + w, w, a + 6.5 - w)]), ("sign_white", [m.rect(-w, a + 6.5 + w, w, b - w)])]
    h = .40
    for sx in (-1, 1):
        for sz in (-1, 1):
            for a, b in ((6, 12.5), (12.5, 19)):
                a2, b2 = a + w * 1.02, b - w * 1.02
                p, q = (sx * a2, sz * a2), (sx * b2, sz * b2)
                lines.append(("sign_white", [[(p[0] - sx * 0, p[1]), (p[0] + sx * h, p[1]), (q[0], q[1] - sz * h), (q[0], q[1]), (q[0] - sx * h, q[1]), (p[0], p[1] + sz * h)]]))
    t.add(m.prism(m.rect(-22.5, -22.5, 22.5, 22.5), 0, 2.4, "wood", axis="y", paint_hi=dict(regions=lines)))
    for x, z, sw in ((-19, -19, "red"), (0, -12.5, "red"), (12.5, 12.5, "red"), (-6, 0, "red"), (19, 0, "red"), (0, 19, "blue"), (6, -6, "blue"),
                     (-12.5, 12.5, "blue"), (19, -19, "blue"), (-12.5, 0, "blue")):
        t.add(_disc(x, z, 2.4, 2.3, 1.7, sw))
    return metres(t)


def diketo():
    t = cm("sport_diketo_stones_a")
    ground = m.lathe([(0, 0), (20.4, 0), (18.7, .7), (16.6, 1.2), (15.9, 1.2), (4.4, 1.2), (3.5, .3), (0, .2)], 20, "sand",
                     colours=["sand", "sand", "sand", "sign_white", "sand", "wood_dark", "wood_dark"])               # swept ground, a chalk ring, the little hole
    lump = lambda a: .05 * math.sin(3 * a + 1) + .035 * math.sin(5 * a + 2.2)
    for f in ground:
        f.pts = [(x * k, y, z * .88 * k) for x, y, z in f.pts for k in [1 + lump(math.atan2(z, x)) * (math.hypot(x, z) > 18)]]
    t.add(ground)
    rnd, put = random.Random(12), []
    for i in range(11):                                       # each stone finds a free place
        s = rnd.uniform(1.2, 1.75)
        for _ in range(4000):
            a, r = rnd.uniform(0, math.tau), 7 + 6.6 * rnd.random()
            x, z = r * math.cos(a), r * math.sin(a) * .88
            if all(math.hypot(x - u, z - v) > 1.25 * (s + w) for u, v, w in put):
                break
        put.append((x, z, s))
        stone = m.blob((0, 0, 0), (s, s * .72, s * .86), ("concrete", "concrete_dark", "brick_light")[i % 3], subdiv=1, jitter=.07, seed=i, smooth=True)
        t.add(m.move(grounded(m.rotate(stone, "y", 40 * i), 1.1), x, 0, z))
    t.add(m.move(grounded(m.blob((0, 0, 0), (2.5, 2.1, 2.3), "charcoal", subdiv=1, jitter=.05, seed=6, smooth=True), .5), 17.0, 0, 7.6))      # the one that is thrown
    return metres(t)


def rope():
    t = cm("sport_skipping_rope_a", 60)
    pts = [(-27, .8, 3), (-26, .5, -7), (-17, .5, -12.6), (-4, .5, -12), (8, .5, -6), (12, .5, 4), (5, .5, 11), (-7, .5, 10.4), (-13, .5, 2), (-9, 1.0, -6.4), (0, 1.5, -10.4), (12, .6, -12.6),
           (20, .5, -5), (18.6, .5, 5), (9, 1.4, 8.6), (-2, .5, 5), (-4, .5, -2), (4, 1.0, -7), (13, 1.5, -5.4), (20, 1.3, -1), (26, .8, 5)]
    t.add(m.path_tube(soft(pts, 4), .48, "sky", sides=6))
    for a, b in ((pts[1], pts[0]), (pts[-2], pts[-1])):
        d = m.norm((b[0] - a[0], 0, b[2] - a[2]))
        start = m.sub((b[0], 1.64, b[2]), m.mul(d, 1))
        grip = m.lathe([(0, 0), (.8, 0), (1.05, .8), (1.05, 2), (1.35, 3), (1.2, 7), (1.4, 10.6), (1.66, 11), (1.66, 12.6), (1.2, 13.2), (0, 13.2)], 9, "wood", axis="z",
                       colours=["red", "red", "red", "wood", "wood", "wood", "red", "red", "red", "red"])
        t.add(m.move(m.rotate(grip, "y", math.degrees(math.atan2(d[0], d[2]))), *start))
    t.scale(1.14)
    return metres(t)


def jukskei():
    t = cm("sport_jukskei_a", 60)
    for s in (-1, 1):                                         # a pit of loose sand between four planks
        t.add(m.box(-60, 60, 0, 8, *sorted((s * 34, s * 30.4)), "wood", bevel=.5), m.box(*sorted((s * 60, s * 56.4)), 0, 7.4, -31, 31, "wood", bevel=.5))
    grid = []
    for i in range(13):
        x = -57 + 114 * i / 12
        grid.append([(x, 4.4 + .7 * math.sin(.21 * x + .5 * j) * math.cos(.13 * x - .8 * j) - 1.2 * math.exp(-((x + 24) ** 2 + (z - 10) ** 2) / 90), z) for j, z in enumerate([-31 + 62 * k / 6 for k in range(7)])])
    sand = [[(x, y, z) for x, y, z in row] + [(row[-1][0], .2, 31), (row[0][0], .2, -31)] for row in grid]
    t.add(loft(sand, "sand"))
    t.add(m.lathe([(0, 2), (1.4, 2), (1.4, 32.6), (1.0, 34), (0, 34)], 8, "sign_white", at=(8, 0, 0), colours=["sign_white", "wood", "sign_white", "sign_white"]))       # the pin
    skei = [(0, -19), (1.7, -18.8), (2.2, -17.6), (1.6, -16), (1.5, -9), (1.9, -5), (2.9, -1), (3.1, 1), (3.1, 3.4), (3.1, 6), (3.1, 8.4), (3.1, 14), (2.6, 18.6), (2.0, 19), (0, 19)]
    for x, z, turn, tip, band in ((-28, 12, 24, 0, "red"), (31, -14, -38, 0, "red"), (12.6, 10, 72, 0, "yellow")):        # thrown pegs: a long grip, a heavy flat-ended head with rubber on it
        g = m.lathe(skei, 9, "wood_dark", axis="x", colours=["wood_dark"] * 7 + [band, "wood_dark", band] + ["black", "wood_dark", "wood_dark", "wood_dark"])
        t.add(m.move(m.rotate(m.rotate(g, "z", 2.6), "y", turn), x, 7.3, z))
    return metres(t)


def surfboard():
    t = cm("sport_surfboard_a", 60)
    half = [(0, 0), (9, 6), (17, 24), (23, 60), (25.5, 100), (24, 135), (17, 165), (8, 183), (0, 190)]
    line = [(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]]
    band = lambda a, b: [(x * .84, y) for x, y in _between(half, a, b)] + [(-x * .84, y) for x, y in reversed(_between(half, a, b))]
    paint = dict(regions=[("teal", [band(28, 62)]), ("orange", [band(70, 82)])])
    board = m.prism(line, -3.2, 3.2, "sign_white", bevel=1.4, paint_hi=paint)
    board += m.box(-1.0, 1.0, 14, 26, -13, -2, "charcoal")
    t.add(m.rotate(board, "x", -9))
    t.add(m.blob((0, 1, 2), (42, 9, 26), "sand", subdiv=1, jitter=.04, seed=2, smooth=True))
    return metres(t)


def _between(half, a, b):
    """The outline between two heights."""
    def at(y):
        for (x0, y0), (x1, y1) in zip(half, half[1:]):
            if y0 <= y <= y1:
                return (x0 + (x1 - x0) * (y - y0) / (y1 - y0), y)
    return [at(a)] + [p for p in half if a < p[1] < b] + [at(b)]


def punchbag():
    t = cm("sport_punchbag_a", 60, .4)
    t.add(m.box(-60, 60, 0, 6, -45, 45, "charcoal", bevel=2))
    t.add(m.path_tube([(0, 5, -36), (0, 205, -36), (0, 214, -28), (0, 214, 10)], 4.4, "steel", sides=7))
    t.add(m.tube((0, 160, -36), (0, 212, -8), 2.6, "steel", segments=6))
    bag = [(0, 70), (15, 70), (17, 74), (17, 160), (15, 165), (0, 165)]
    t.add(m.lathe(bag, 12, "red", at=(0, 0, 8)), m.lathe([(0, 100), (19.4, 100), (19.4, 112), (0, 112)], 12, "sign_white", at=(0, 0, 8)))
    for i in range(4):
        a = math.tau * (i + .5) / 4
        t.add(m.tube((13 * math.cos(a), 164, 8 + 13 * math.sin(a)), (0, 196, 8), .9, "galv", segments=4))
    t.add(m.tube((0, 194, 8), (0, 212, 8), 1.6, "galv", segments=5))
    for s in (-1, 1):                                         # a pair of gloves on the foot
        g = m.blob((s * 26, 13, 28), (8, 7, 11), "blue", subdiv=1, smooth=True) + m.blob((s * 19, 14, 25), (3.4, 3.4, 6), "blue", subdiv=0, smooth=True)
        t.add(g, m.tube((s * 26, 12, 19), (s * 26, 12, 9), 5.4, "sign_white", segments=8))
    return metres(t)


THINGS = {
    "sport_soccer_ball_a": soccer_ball, "sport_goal_pipe_a": goal_pipe, "sport_goal_stones_a": goal_stones, "sport_rugby_posts_a": rugby_posts,
    "sport_rugby_ball_a": rugby_ball, "sport_cricket_set_a": cricket, "sport_netball_hoop_a": netball, "sport_vuvuzela_a": vuvuzela,
    "sport_morabaraba_a": morabaraba, "sport_diketo_stones_a": diketo, "sport_skipping_rope_a": rope, "sport_jukskei_a": jukskei,
    "sport_surfboard_a": surfboard, "sport_punchbag_a": punchbag,
}
