"""People, dressed. The body and the movements come from kit/body.py and kit/motion.py."""
import math

from kit import mesh as m, motion
from kit.body import Person, bow, table


def front(half, inside, outside):
    """Colour rule for a ring of the trunk: `inside` on the strips within `half` degrees of the front."""
    def rule(i, sides=14):
        a = 360.0 * (i + 0.5) / sides
        a = a - 360 if a > 180 else a
        return inside if abs(a) < half else outside
    return rule


def neckline(inner, outer):
    """The two front strips cut to a V."""
    return lambda i, sides=14: ("V", inner, outer) if i in (0, sides - 1) else outer


def cropped(who, sw="black", brow=.70, side=.52, nape=.26, thick=.010, tone=-0.10):
    """Short hair: brow, side and nape are the hairline heights."""
    def low(a):
        a = abs(a - 360 if a > 180 else a)
        return bow([(0, brow), (34, brow), (62, side + .09), (84, side), (100, side - .05), (118, nape + .10), (150, nape), (180, nape)], a)
    return who.shell(low, lambda t: (thick + .004) * min(1.0, 0.45 + (t - .25) * 1.6), sw, tone=tone, edge=.0035)


def tied_scarf(who, sw, roll=None):
    """A headscarf wrapped and tied at the back of the head."""
    def low(a):
        a = abs(a - 360 if a > 180 else a)
        return table([(0, .665), (40, .655), (70, .56), (95, .44), (130, .27), (180, .22)], a)
    who.shell(low, lambda t: 0.016 + 0.020 * max(0.0, t - .5), sw)
    # the folded edge
    pts = []
    for i in range(16):
        a = 360.0 * i / 16
        p = who.skull(a, low(a) + .028, 0.017)
        pts.append(p)
    who.on("Head", ring(pts, 0.013, roll or sw))
    k = who.head_high / 0.255
    back = who.skull(180, .30, 0.022)
    who.on("Head", m.blob(m.add(back, (0, .004, -.008)), (.030 * k, .024 * k, .020 * k), roll or sw, subdiv=0, smooth=True))
    for s in (1, -1):
        a = m.add(back, (s * .012, -.006, -.010))
        b = m.add(back, (s * .050, -.075, -.016))
        who.on("Head", m.tube(a, b, .010 * k, roll or sw, segments=5, r1=.022 * k))


def ring(points, r, sw, sides=5, tone=0.0):
    """A closed soft ring through the points."""
    n = len(points)
    part = m.new_part()
    mid = m.centroid(points)
    rows = []
    for i, p in enumerate(points):
        d = m.norm(m.sub(points[(i + 1) % n], points[i - 1]))
        u = m.norm(m.sub(p, mid))
        u = m.norm(m.sub(u, m.mul(d, m.dot(u, d))))
        v = m.cross(d, u)
        rows.append([m.add(p, m.add(m.mul(u, r * math.cos(2 * math.pi * k / sides)), m.mul(v, r * math.sin(2 * math.pi * k / sides))))
                     for k in range(sides)])
    faces = []
    for i in range(n):
        a, b = rows[i], rows[(i + 1) % n]
        for k in range(sides):
            faces.append(m.Face([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]], sw, tone, "main", True, part))
    return m.outward(faces)


def glasses(who, sw="charcoal"):
    k = who.head_high / 0.255
    for s in (1, -1):
        c = m.add(who.skull(s * 26, .475), (0, 0, .013 * k))
        out = m.norm((s * .30, 0, 1))
        u = m.norm(m.cross((0, 1, 0), out))
        pts = [m.add(c, m.add(m.mul(u, .023 * k * math.cos(q)), (0, .019 * k * math.sin(q), 0)))
               for q in (2 * math.pi * i / 10 for i in range(10))]
        who.on("Head", ring(pts, .0028 * k, sw, 4))
        hinge = m.add(c, m.mul(u, s * .023 * k))
        who.on("Head", m.tube(hinge, m.add(who.skull(s * 90, .50), (s * .004, 0, 0)), .0026 * k, sw, segments=4))
    a, b = (m.add(m.add(who.skull(s * 26, .475), (0, 0, .013 * k)), (-s * .021 * k, .004 * k, .006 * k)) for s in (1, -1))
    who.on("Head", m.tube(a, b, .0026 * k, sw, segments=4))


def brimmed(who, sw, band=None, brim=.062, dip=.02, high=.020, low_t=.70, base=.016):
    """A soft hat with a brim all round."""
    low = lambda a: low_t - 0.10 * (1 - math.cos(math.radians(a))) / 2
    out = lambda t: base + high * max(0.0, 1 - abs(t - .90) / .22) * (.25 if t > .97 else 1)
    who.shell(low, out, sw)
    k = who.head_high / 0.255
    inner, outer = [], []
    for i in range(16):
        a = 360.0 * i / 16
        inner.append(who.skull(a, low(a) + .02, (base - .006) * k))
        p = who.skull(a, low(a) + .02, (base - .004) * k)
        d = m.norm((p[0], 0, p[2]))
        outer.append(m.add(p, m.add(m.mul(d, brim * k), (0, -dip * k, 0))))
    who.on("Head", plate(inner, outer, .010 * k, sw))
    if band:
        who.on("Head", ring([who.skull(360.0 * i / 16, low(360.0 * i / 16) + .06, (base + .006) * k) for i in range(16)], .009 * k, band, 4))


def plate(inner, outer, thick, sw, tone=0.0):
    """A flat ring between two closed lines of points, `thick` high."""
    n = len(inner)
    part = m.new_part()
    up = (0, thick / 2, 0)
    down = (0, -thick / 2, 0)
    it, ib = [m.add(p, up) for p in inner], [m.add(p, down) for p in inner]
    ot, ob = [m.add(p, up) for p in outer], [m.add(p, down) for p in outer]
    fs = []
    for i in range(n):
        h = (i + 1) % n
        for q in ([it[i], ot[i], ot[h], it[h]], [ob[i], ib[i], ib[h], ob[h]], [ot[i], ob[i], ob[h], ot[h]], [ib[i], it[i], it[h], ib[h]]):
            fs.append(m.Face(q, sw, tone, "main", True, part))
    return m.outward(fs)


def collar(who, sw, y=1.404, r=.012, off=.0, gap=11, point=.034):
    """A folded collar: it stands against the neck, lies on the shirt and is open in front.
    y: its edge at the back; r: how thick; off: further out for a loose shirt; gap: degrees open to each side; point: how far the front tips hang."""
    angles = [gap, gap + 9, 38, 62, 90, 122, 152, 180, 208, 238, 270, 298, 322, 351 - gap, 360 - gap]
    rows = []
    for a in angles:
        side = abs(a - 360 if a > 180 else a)
        low = y - point * max(0.0, 1 - (side - gap) / 45.0) ** 1.4
        lies = who.cloth(low) + off
        rows.append([on_chest(who, a, 1.440, -.006), on_chest(who, a, 1.442, r * .30), on_chest(who, a, 1.428, r * .75 + off * .5),
                     on_chest(who, a, low, lies + r * .62), on_chest(who, a, low, lies - .006)])
    part, n, fs = m.new_part(), 5, []
    for a, b in zip(rows, rows[1:]):
        fs += [m.Face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], sw, 0.0, "main", True, part) for i in range(n)]
    fs += [m.Face(rows[0][::-1], sw, 0.0, "main", True, part), m.Face(rows[-1], sw, 0.0, "main", True, part)]
    who.on("Chest", m.outward(fs))


def on_chest(who, a, y, off=0.0):
    """A point on the front of the trunk (reference metres), `off` metres out."""
    from kit.body import around
    w, f, b = who.trunk_at(y)
    x, z = around(a, w + off, f + off, b + off, 2.35)
    return m.mul((x, y, z), who.k)


# ---------------------------------------------------------------- the people
def gogo():
    p = Person("people_gogo_a", height=1.58, wide=1.16, deep=1.20, belly=.020, bust=.030, hips=1.10, limb=1.06,
               shoulders=.98, skin="skin_dark", pace=.72)
    p.head(brows="ash", smile=1.2)
    tied_scarf(p, "maroon", "ochre")
    glasses(p)
    p.legs(p.skin, low=.08, ease=.004, high=.42)
    p.skirt("navy", low=.27, high=1.06, hem=.205, ease=.012, under=.845, bands={.27: None, .33: "blue", .40: None})
    p.shoes("wood_dark", "charcoal", high=.085)
    # the blouse shows between the two sides of the cardigan
    p.trunk("teal", low=.845, high=1.435, ease=.026,
            bands={.845: front(20, "cream", "teal"), 1.385: "cream"})
    p.arms("teal", to=.485, ease=.013, cuff="tank_green")
    collar(p, "cream", r=.011)
    for y in (.93, 1.03, 1.13):
        c = on_chest(p, 33, y, .018)
        p.on("Spine" if y > 1.0 else "Hips", m.blob(c, (.010, .010, .008), "tank_green", subdiv=0, smooth=True))
    return p


def learner():
    p = Person("people_learner_a", height=1.32, head=.236, wide=.88, deep=.92, limb=.84, shoulders=.90, hips=.92,
               skin="skin_mid")
    p.head(smile=1.3)
    cropped(p, thick=.012, brow=.72)
    k = p.head_high / .255
    for s in (1, -1):                                             # two puffs
        c = p.skull(s * 128, .84, .034 * k)
        p.on("Head", m.blob(c, (.046 * k,) * 3, "black", subdiv=1, jitter=.05, seed=4, smooth=True))
        p.on("Head", ring([m.add(p.skull(s * 128, .82, .004), m.mul(o, .022 * k)) for o in circle(m.norm(m.sub(c, (0, c[1] - .02, 0))), 8)],
                          .007 * k, "yellow", 4))
    p.legs(p.skin, low=.085, ease=.004, bands={.085: "sign_white", .41: None}, high=.62)
    p.shoes("black", "black", high=.095)
    p.skirt("charcoal", low=.50, high=1.03, hem=.222, ease=.018, wave=.035, under=.875)
    p.trunk("tank_green", low=.875, high=1.43, ease=.024,
            bands={.875: "yellow", .895: None, 1.225: neckline("sign_white", "tank_green"), 1.31: front(20, "sign_white", "tank_green"), 1.385: "sign_white"}, extra=(.895,))
    p.arms("tank_green", to=.485, ease=.011, cuff="yellow")
    collar(p, "sign_white", r=.012)
    tie = []
    for y, half in ((1.215, 1.5), (1.25, 7.5), (1.375, 5), (1.392, 7), (1.415, 6)):
        tie.append(([on_chest(p, half, y, .012), on_chest(p, half, y, .036), on_chest(p, -half, y, .036), on_chest(p, -half, y, .012)],
                    {"Chest": 1.0}, None))
    p.loft(tie, "maroon")
    # school bag
    kk = p.k
    bag = m.box(-.125, .125, 1.00, 1.33, -.235, -.118, "blue", bevel=.028)
    bag += m.box(-.095, .095, 1.02, 1.15, -.272, -.225, "navy", bevel=.018)
    for s in (1, -1):
        path = [(s * .085, 1.325, -.14), (s * .088, 1.405, -.05), (s * .090, 1.392, .055), (s * .098, 1.30, .125),
                (s * .112, 1.17, .115), (s * .140, 1.08, .02), (s * .118, 1.05, -.14)]
        bag += m.path_tube(path, .013, "navy", sides=4, up=(1, 0, 0))
    for f in bag:
        f.pts = [m.mul(q, kk) for q in f.pts]
    p.on("Chest", bag)
    return p


def circle(n, count):
    u = m.norm(m.cross((0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0), n))
    v = m.cross(n, u)
    return [m.add(m.mul(u, math.cos(2 * math.pi * i / count)), m.mul(v, math.sin(2 * math.pi * i / count))) for i in range(count)]


def taxi_driver():
    p = Person("people_taxi_driver_a", height=1.74, wide=1.08, deep=1.12, belly=.034, shoulders=1.05, limb=1.06, skin="skin_deep")
    p.head(smile=.8)
    cropped(p, thick=.007)
    flat_cap(p, "sand")
    p.legs("navy", low=.05, ease=.016)
    p.seat("navy", ease=.004, under=.90)
    p.shoes("sign_white", "red")
    p.trunk("red", low=.90, high=1.43, ease=.016, bands={1.35: neckline("skin_deep", "red"), 1.385: front(20, "skin_deep", "red")})
    p.arms("red", to=.215, ease=.017, flare=.012, cuff="sign_white")
    collar(p, "sign_white", r=.013)
    return p


def flat_cap(who, sw):
    def low(a):
        return .735 - .13 * (1 - math.cos(math.radians(a))) / 2
    who.shell(low, lambda t: .012 + .012 * max(0.0, 1 - abs(t - .86) / .14), sw)
    k = who.head_high / .255
    part = m.new_part()
    top, bot = [], []
    angles = [-58, -40, -20, 0, 20, 40, 58]
    for a in angles:
        p = who.skull(a, .75, .008 * k)
        reach = .056 * k * math.cos(math.radians(a * 1.35)) ** .6 if abs(a) < 66 else 0
        top.append((p, m.add(p, (p[0] * .10, -.016 * k, reach))))
    fs = []
    d = (0, -.011 * k, 0)
    for (a, b), (c, e) in zip(top, top[1:]):
        fs += [[a, b, e, c], [m.add(a, d), m.add(c, d), m.add(e, d), m.add(b, d)], [b, m.add(b, d), m.add(e, d), e],
               [a, c, m.add(c, d), m.add(a, d)]]
    for (a, b), rev in ((top[0], False), (top[-1], True)):
        q = [a, m.add(a, d), m.add(b, d), b]
        fs.append(q[::-1] if rev else q)
    who.on("Head", m.outward([m.Face(q, sw, 0.0, "main", True, part) for q in fs]))


def trader():
    p = Person("people_trader_a", height=1.70, wide=1.0, deep=1.02, skin="skin_warm", limb=1.0)
    p.head(brows="ash", smile=1.0)
    cropped(p, "ash", thick=.009)
    beard(p, "ash")
    brimmed(p, "sand", band="maroon", brim=.074, dip=.026)
    p.legs("ochre", low=.05, ease=.018)
    p.seat("ochre", ease=.004, under=.89)
    p.shoes("black", "sign_white")
    p.trunk("sky", low=.89, high=1.43, ease=.016)
    p.arms("sky", to=.225, ease=.017, flare=.014)
    collar(p, "blue", r=.010)
    apron(p, "leaf_dark", "yellow")
    return p


def beard(who, sw):
    k = who.head_high / .255
    part = m.new_part()
    angles = [-84, -62, -40, -20, 0, 20, 40, 62, 84]
    def top(a):
        return table([(0, .125), (20, .150), (40, .23), (62, .32), (84, .46)], abs(a))
    rows = []
    for j, share in enumerate((1.0, .5, 0.0, -.35)):
        row = []
        for a in angles:
            t = top(a) * share if share >= 0 else 0.0
            p = who.skull(a, max(t, 0.0), .008 * k if j else .001)
            if share < 0:
                p = (p[0] * .55, who.chin - .012 * k, p[2] * .55)
            row.append(p)
        rows.append(row)
    who.cover(lambda a, t: abs(a - 360 if a > 180 else a) < 70 and t < top(a - 360 if a > 180 else a) - .05, .016)
    core = [m.mul(m.add(r, (0, 0, 0)), 1.0) for r in ((0, who.chin + .25 * who.head_high, 0),)][0]
    fs = []
    n = len(angles)
    for a, b in zip(rows, rows[1:]):
        for i in range(n - 1):
            fs.append([a[i], b[i], b[i + 1], a[i + 1]])
    edge = rows[0] + [r[-1] for r in rows[1:]] + rows[-1][-2::-1] + [r[0] for r in rows[-2:0:-1]]
    for i in range(len(edge)):
        fs.append([edge[i], edge[(i + 1) % len(edge)], core])
    who.on("Head", m.outward([m.Face(q, sw, 0.0, "main", True, part) for q in fs]))


def apron(who, sw, pocket=None, low=.52, high=1.27):
    """A bib apron over the clothes: follows the hips and the chest."""
    rows = []
    for y, half in ((high, 24), (1.18, 33), (1.10, 58), (1.02, 66), (.94, 64), (.86, 58), (.80, 55), (.74, 52), (.62, 46), (low, 42)):
        line_out, line_in = [], []
        for i in range(7):
            a = -half + 2 * half * i / 6
            if y >= .86:
                q, r = on_chest(who, a, y, .042), on_chest(who, a, y, .012)
            else:
                f = (.86 - y) / .34
                q = on_chest(who, a, .86, .042 + .006 * f)
                r = on_chest(who, a, .86, .012 + .012 * f)
                near = f ** .5                           # it hangs in towards the legs, so it lies on the lap of who sits
                keep = q[2] / on_chest(who, 0, .86, .042)[2]
                q = (q[0], y * who.k, q[2] + (keep * .114 * who.k - q[2]) * near)
                r = (r[0], y * who.k, r[2] + (keep * .101 * who.k - r[2]) * near)
            line_out.append(q)
            line_in.append(r)
        rows.append((line_out + line_in[::-1], y))
    rings = []
    for pts, y in rows:
        rings.append((pts, who.trunk_follows(y) if y > .84 else {"Hips": .6, "LeftUpperLeg": .2, "RightUpperLeg": .2}, None))
    faces = who.loft(rings, sw)
    soft = who.soft[faces[0].part]
    from kit.body import _key
    for pts, y in rows:
        if y < .86:
            f = min(1.0, (.88 - y) / .12)                     # it bends where the legs bend
            for q in pts:
                left = .5 + .5 * max(-1, min(1, q[0] / (.055 * who.k)))
                soft[_key(q)] = {"Hips": 1 - f, "LeftUpperLeg": f * left, "RightUpperLeg": f * (1 - left)}
    who.lap = .022                                           # the hands of who sits lie on the apron
    who.clips["sit"] = motion.sit(who)
    if pocket:
        box = []
        for y in (.90, .985):
            box.append([on_chest(who, a, y, .066) for a in (-38, -19, 0, 19, 38)] + [on_chest(who, a, y, .036) for a in (38, 19, 0, -19, -38)])
        who.loft([(b, {"Hips": 1.0}, None) for b in box], pocket)
    k = who.k
    for s in (1, -1):
        a = on_chest(who, s * 22, high - .01, .030)
        path = [a, on_chest(who, s * 27, 1.34, .022), m.mul((s * .072, 1.408, .030), k), m.mul((s * .070, 1.432, -.045), k), m.mul((0, 1.425, -.088), k)]
        who.on("Chest", m.path_tube(path, .008 * k, sw, sides=4))


# ---- more hair, hats and clothes
def afro(who, sw="black", size=.045):
    """Full natural hair."""
    def low(a):
        a = abs(a - 360 if a > 180 else a)
        return table([(0, .72), (38, .72), (62, .58), (84, .50), (118, .34), (180, .26)], a)
    return who.shell(low, lambda t: size * min(1.0, .35 + (t - .25) * 1.6), sw, tops=7, tone=-.08, edge=size * .45, curls=.09)


def long_hair(who, sw, to=.02, part=.74, thick=.016):
    """Hair down to the shoulders; to: how low it hangs, as a share of the head (0 = the chin)."""
    def low(a):
        a = abs(a - 360 if a > 180 else a)
        return table([(0, part), (34, part), (58, .60), (74, .34), (92, .16), (125, to + .05), (180, to)], a)
    return who.shell(low, lambda t: thick * min(1.0, .8 + t * .4), sw, tops=7, tone=-.05, edge=.006)


def bun(who, sw, r=.040, a=180, t=.80):
    k = who.head_high / .255
    who.on("Head", m.blob(who.skull(a, t, .030 * k), (r * k,) * 3, sw, subdiv=1, jitter=.03, seed=2, smooth=True))


def braids(who, sw="black", bead=None):
    """Rows of braids that hang behind the shoulders."""
    k = who.head_high / .255
    cropped(who, sw, thick=.012, brow=.72)
    for i, a in enumerate((104, 124, 143, 162, 180, 198, 217, 236, 256)):
        p = who.skull(a, .42, .012 * k)
        q = who.skull(a, .16, .026 * k)
        e = m.add(q, (q[0] * .06, -.085 * k, -.012 * k))
        who.on("Head", m.path_tube([p, q, e], .0125 * k, sw, sides=5, up=(1, 0, 0)))
        if bead:
            who.on("Head", m.blob(m.add(e, (0, -.004 * k, 0)), (.0165 * k,) * 3, bead[i % len(bead)], subdiv=0))


def hard_hat(who, sw):
    k = who.head_high / .255
    low = lambda a: .70 - .08 * (1 - math.cos(math.radians(a))) / 2
    who.shell(low, lambda t: .020 + .012 * max(0.0, 1 - abs(t - .92) / .16), sw)
    inner = [who.skull(360.0 * i / 16, low(360.0 * i / 16) + .02, .012 * k) for i in range(16)]
    outer = []
    for i in range(16):
        a = 360.0 * i / 16
        p = who.skull(a, low(a) + .02, .014 * k)
        d = m.norm((p[0], 0, p[2]))
        reach = .020 + .030 * max(0.0, math.cos(math.radians(a))) ** 1.5
        outer.append(m.add(p, m.add(m.mul(d, reach * k), (0, -.008 * k, 0))))
    who.on("Head", plate(inner, outer, .010 * k, sw))
    thick = lambda t: .020 + .012 * max(0.0, 1 - abs(t - .92) / .16)
    for a, wide in ((0, .011), (28, .007), (-28, .007)):           # three ribs along the crown, half sunk in
        ridge = [who.skull(a, t, thick(t) + .001) for t in (.80, .86, .92, .975)] + [who.skull(180 - a, t, thick(t) + .001) for t in (.975, .92, .86, .78)]
        who.on("Head", m.path_tube(ridge, wide * k, sw, sides=6, up=(1, 0, 0)))


def beanie(who, sw, fold=None):
    def low(a):
        a = abs(a - 360 if a > 180 else a)
        return table([(0, .70), (50, .68), (90, .52), (130, .40), (180, .36)], a)
    who.shell(low, lambda t: .018 + .016 * max(0.0, t - .6), sw)
    who.on("Head", ring([who.skull(360.0 * i / 16, low(360.0 * i / 16) + .035, .017) for i in range(16)], .014 * who.head_high / .255, fold or sw))


def chef_hat(who, sw="sign_white"):
    k = who.head_high / .255
    low = lambda a: .74 - .10 * (1 - math.cos(math.radians(a))) / 2
    who.shell(low, lambda t: .018 + .010 * t, sw)
    top = who.skull(0, 1.0)[1]
    for i in range(7):
        a = math.tau * i / 7
        r = 0 if i == 6 else .052
        a = math.tau * i / 6
        who.on("Head", m.blob((r * k * math.sin(a), top + (.060 if i == 6 else .036) * k, (r * math.cos(a) - .012) * k), (.050 * k, .044 * k, .050 * k), sw, subdiv=1, smooth=True))


def reflect_vest(who, sw="lime", shirt="navy", sleeve=.235, low=.88, trouser=None):
    """A bright vest with two pale bands over a shirt."""
    bands = {low: sw, .985: "reflect", 1.035: sw, 1.15: "reflect", 1.20: sw, 1.35: neckline(shirt, sw), 1.385: front(20, shirt, sw)}
    who.trunk(sw, low=low, high=1.43, ease=.024, bands=bands, extra=(.985, 1.035, 1.15, 1.20))
    who.arms(shirt, to=sleeve, ease=.016, flare=.010 if sleeve < .4 else 0.0)
    collar(who, shirt, r=.012)


def lanyard(who, sw="blue"):
    for s in (1, -1):
        line = [on_chest(who, s * 30, 1.375, .026), on_chest(who, s * 14, 1.26, .032), on_chest(who, s * 1.5, 1.155, .032)]
        for a, b in zip(line, line[1:]):
            who.on("Chest", m.tube(a, b, .0055 * who.k, sw, segments=4))
    c = on_chest(who, 0, 1.115, .034)
    k = who.k
    who.on("Chest", m.box(c[0] - .030 * k, c[0] + .030 * k, c[1] - .042 * k, c[1] + .040 * k, c[2] - .006, c[2] + .016 * k, "sky"))


def shirt_tail(who, sw, low=.80):
    """A dress or a long shirt that ends over the hips is made with a short skirt of the same cloth."""
    who.skirt(sw, low=low, high=1.03, hem=.205, ease=.020, under=.90)


# ---- and more people
def nurse():
    p = Person("people_nurse_a", height=1.66, wide=.98, bust=.022, hips=1.04, limb=.96, skin="skin_warm", shoulders=.95)
    p.head(smile=1.2)
    cropped(p, "black", thick=.014, brow=.74)
    bun(p, "black", r=.036, t=.62)
    p.legs("navy", low=.05, ease=.018)
    p.seat("navy", ease=.004, under=.88)
    p.shoes("sign_white", "sign_white")
    p.trunk("teal", low=.88, high=1.43, ease=.020, bands={.88: "sign_white", .90: None, 1.35: neckline("skin_warm", "teal"), 1.385: front(20, "skin_warm", "teal")}, extra=(.90,))
    p.arms("teal", to=.215, ease=.017, flare=.012, cuff="sign_white")
    collar(p, "sign_white", r=.011)
    c = on_chest(p, 34, 1.24, .018)                               # a watch pinned on the chest
    p.on("Chest", m.blob(c, (.013, .013, .010), "lamp_amber", subdiv=0), m.box(c[0] - .012, c[0] + .012, c[1] + .010, c[1] + .030, c[2] - .012, c[2] + .010, "navy"))
    return p


def builder():
    p = Person("people_builder_a", height=1.68, wide=1.04, bust=.024, hips=1.06, limb=1.04, skin="skin_deep")
    p.head(smile=1.0)
    cropped(p, thick=.010)
    hard_hat(p, "yellow")
    p.legs("blue", low=.07, ease=.022, bands={.07: "blue", .42: "reflect", .47: None})
    p.seat("blue", ease=.004, under=.88)
    p.shoes("ochre", "rubber", high=.125)
    reflect_vest(p, "orange", "blue", sleeve=.485)
    return p


def office_worker():
    p = Person("people_office_worker_a", height=1.78, wide=.98, deep=.98, skin="skin_deep", shoulders=1.03)
    p.head(smile=.8)
    cropped(p, thick=.010)
    glasses(p)
    p.legs("charcoal", low=.05, ease=.015)
    p.seat("charcoal", ease=.004, under=.88)
    p.shoes("wood_dark", "black")
    p.trunk("sign_white", low=.88, high=1.43, ease=.020)
    p.arms("sign_white", to=.480, ease=.012, cuff="sky")
    collar(p, "sky", r=.013)
    lanyard(p, "blue")
    return p


def chef():
    p = Person("people_chef_a", height=1.72, wide=1.20, deep=1.24, belly=.050, limb=1.12, shoulders=1.03, skin="skin_mid")
    p.head(smile=1.3)
    cropped(p, thick=.008)
    beard(p, "black")
    chef_hat(p)
    p.legs("charcoal", low=.05, ease=.018)
    p.seat("charcoal", ease=.004, under=.88)
    p.shoes("black", "black")
    p.trunk("sign_white", low=.88, high=1.43, ease=.018)
    p.arms("sign_white", to=.40, ease=.015, flare=.006, cuff="red")
    collar(p, "red", r=.012)
    apron(p, "red", "sign_white")
    return p


def farm_worker():
    p = Person("people_farm_worker_a", height=1.63, wide=1.02, bust=.020, hips=1.08, skin="skin_dark", limb=1.0)
    p.head(smile=1.1)
    tied_scarf(p, "yellow", "orange")
    brimmed(p, "thatch", band="tank_green", brim=.080, dip=.020, high=.026, low_t=.74, base=.044)
    p.legs("brick", low=.06, ease=.022)
    p.seat("brick", ease=.004, under=.88)
    p.shoes("tank_green", "black")
    p.trunk("cream", low=.88, high=1.43, ease=.020)
    p.arms("cream", to=.470, ease=.013, cuff="ochre")
    collar(p, "ochre", r=.012)
    return p


def petrol_attendant():
    p = Person("people_petrol_attendant_a", height=1.76, wide=.96, deep=.96, skin="skin_light", limb=.98)
    p.head(brows="wood_dark", smile=1.2)
    cropped(p, "wood_dark", thick=.008)
    flat_cap(p, "teal")
    p.legs("charcoal", low=.05, ease=.022)
    p.seat("charcoal", ease=.004, under=.88)
    p.shoes("black", "charcoal")
    p.trunk("teal", low=.88, high=1.43, ease=.020, bands={.88: "teal", 1.17: "peach", 1.23: "teal", 1.35: neckline("sign_white", "teal"), 1.385: front(20, "sign_white", "teal")}, extra=(1.17, 1.23))
    p.arms("teal", to=.225, ease=.018, flare=.012, cuff="peach")
    collar(p, "peach", r=.012)
    return p


def car_guard():
    p = Person("people_car_guard_a", height=1.74, wide=.95, deep=.95, skin="skin_light", limb=.95)
    p.head(brows="ash", smile=.9)
    cropped(p, "ash", thick=.012, brow=.76)
    beard(p, "ash")
    p.legs("wood", low=.05, ease=.018)
    p.seat("wood", ease=.004, under=.88)
    p.shoes("blue", "sign_white")
    reflect_vest(p, "lime", "teal", sleeve=.225)
    return p


def grandfather():
    p = Person("people_grandfather_a", height=1.68, wide=1.0, deep=1.06, belly=.030, limb=.96, skin="skin_deep", pace=.70)
    p.head(brows="sign_white", smile=1.0)
    cropped(p, "sign_white", thick=.007)
    beard(p, "sign_white")
    glasses(p)
    p.legs("ash", low=.05, ease=.018)
    p.seat("ash", ease=.004, under=.88)
    p.shoes("wood_dark", "black")
    p.trunk("maroon", low=.88, high=1.43, ease=.024, bands={.88: "maroon", 1.225: neckline("sign_white", "maroon"), 1.31: front(20, "sign_white", "maroon"), 1.385: "sign_white"})
    p.arms("maroon", to=.480, ease=.014)
    collar(p, "sign_white", r=.013)
    return p


def toddler():
    p = Person("people_child_a", height=1.05, head=.215, wide=.90, deep=1.0, belly=.018, limb=.92, shoulders=.92, skin="skin_warm")
    p.head(smile=1.6)
    cropped(p, "black", thick=.012, brow=.74)
    p.legs(p.skin, low=.085, ease=.004, bands={.085: "sign_white", .22: None}, high=.465)
    p.shoes("red", "sign_white")
    p.legs("blue", low=.44, ease=.032)
    p.seat("blue", ease=.004, under=.88)
    p.trunk("yellow", low=.86, high=1.43, ease=.030, bands={.86: "yellow", 1.08: "orange", 1.20: "yellow"}, extra=(1.08, 1.20))
    p.arms("yellow", to=.215, ease=.018, flare=.012, cuff="orange")
    collar(p, "orange", r=.014, off=.022)
    return p


def teenager():
    p = Person("people_teenager_a", height=1.66, wide=.92, bust=.014, hips=.98, limb=.92, skin="skin_mid", shoulders=.94)
    p.head(smile=1.1)
    braids(p, "black", bead=("lamp_amber", "sign_white", "pink"))
    p.legs("sky", low=.10, ease=.014)
    p.seat("sky", ease=.004, under=.88)
    p.shoes("sign_white", "pink", high=.12)
    p.trunk("purple", low=.88, high=1.43, ease=.026, bands={.88: "purple"})
    p.arms("purple", to=.485, ease=.017)
    k = p.k                                                       # the hood lies on the back
    rows = [on_chest(p, 360.0 * i / 12, 1.412 + .012 * math.cos(math.tau * i / 12), .012 + .010 * (1 - math.cos(math.tau * i / 12))) for i in range(12)]
    p.on("Chest", ring(rows, .021 * k, "purple", 6))
    p.on("Chest", m.blob(m.mul((0, 1.375, -.128), k), (.085 * k, .060 * k, .036 * k), "purple", subdiv=1, smooth=True))
    for s in (1, -1):
        p.on("Chest", m.path_tube([on_chest(p, s * 14, 1.385, .029), on_chest(p, s * 13, 1.27, .027)], .0055 * k, "sign_white", sides=4))
    return p


def soccer_fan():
    p = Person("people_soccer_fan_a", height=1.72, wide=1.14, deep=1.12, bust=.030, belly=.022, hips=1.12, limb=1.08, skin="skin_dark")
    p.head(smile=1.8)
    cropped(p, thick=.010)
    hard_hat(p, "orange")
    k = p.head_high / .255
    for s in (1, -1):                                             # a home-made hat with horns of card
        a = p.skull(s * 62, .86, .030 * k)
        p.on("Head", m.path_tube([a, m.add(a, (s * .040 * k, .020 * k, 0)), m.add(a, (s * .058 * k, .075 * k, 0))], .012 * k, "purple", sides=6, up=(0, 0, 1)))
    p.legs("charcoal", low=.05, ease=.016)
    p.seat("charcoal", ease=.004, under=.87)
    p.shoes("purple", "sign_white")
    p.trunk("purple", low=.87, high=1.43, ease=.020, bands={.87: "orange", .90: "purple", 1.35: neckline("skin_dark", "purple"), 1.385: front(20, "skin_dark", "purple")}, extra=(.90,))
    p.arms("purple", to=.215, ease=.018, flare=.012, cuff="orange")
    collar(p, "orange", r=.013)
    return p


def commuter():
    p = Person("people_commuter_a", height=1.62, wide=1.0, bust=.026, hips=1.08, limb=.98, skin="skin_light", shoulders=.95)
    p.head(brows="brick_dark", smile=1.0)
    long_hair(p, "brick_dark")
    p.legs(p.skin, low=.08, ease=.004, high=.60)
    p.skirt("tank_green", low=.40, high=1.06, hem=.215, ease=.014, under=.88, wave=.025)
    p.shoes("black", "charcoal", high=.085)
    p.trunk("cream", low=.88, high=1.43, ease=.018, bands={.88: "cream", 1.35: neckline("skin_light", "cream"), 1.385: "skin_light"})
    p.arms("cream", to=.330, ease=.014, flare=.006)
    k = p.k                                                       # a bag worn across the chest
    path = [on_chest(p, -24, 1.405, .024), on_chest(p, 4, 1.25, .032), on_chest(p, 42, 1.06, .030), on_chest(p, 84, .965, .034)]
    p.on("Chest", m.path_tube(path, .009 * k, "wood", sides=4))
    p.on("Hips", m.move(m.box(-.030 * k, .030 * k, -.11 * k, .07 * k, -.105 * k, .085 * k, "wood", bevel=.012), .222 * k, .92 * k, .015 * k))
    return p


def mechanic():
    p = Person("people_mechanic_a", height=1.80, wide=1.06, deep=1.02, shoulders=1.06, limb=1.06, skin="skin_mid")
    p.head(smile=.7)
    afro(p, size=.040)
    beard(p, "black")
    p.legs("navy", low=.05, ease=.024)
    p.seat("navy", ease=.004, under=.88)
    p.shoes("charcoal", "rubber", high=.13)
    p.trunk("navy", low=.88, high=1.43, ease=.024, bands={.88: "navy", 1.02: "charcoal", 1.05: "navy", 1.35: neckline("orange", "navy"), 1.385: front(20, "orange", "navy")}, extra=(1.02, 1.05))
    p.arms("navy", to=.480, ease=.016, cuff="charcoal")
    collar(p, "navy", r=.015, off=.016)
    return p


THINGS = {
    "people_gogo_a": gogo, "people_learner_a": learner, "people_taxi_driver_a": taxi_driver, "people_trader_a": trader, "people_nurse_a": nurse,
    "people_builder_a": builder, "people_office_worker_a": office_worker, "people_chef_a": chef, "people_farm_worker_a": farm_worker,
    "people_petrol_attendant_a": petrol_attendant, "people_car_guard_a": car_guard, "people_grandfather_a": grandfather, "people_child_a": toddler,
    "people_teenager_a": teenager, "people_soccer_fan_a": soccer_fan, "people_commuter_a": commuter, "people_mechanic_a": mechanic,
}
