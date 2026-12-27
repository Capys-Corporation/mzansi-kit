"""A person: a soft body on a skeleton.

The body is built from lofts (rings joined into a closed solid). Every ring says
which bones it follows, so elbows, knees and skirts bend softly. Rigid pieces
(a hat, a bag) follow one bone.

Coordinates as everywhere: x = the person's left, y = up, z = front. The body is
built standing with the arms held a little out; `stand` gives the relaxed pose
that the drawings, the pictures and the OBJ file show.
"""
import math

from . import mesh as m
from . import motion

ARM = 38.0                    # degrees between a hanging arm and the arm as built
SIDES = 14                    # of the trunk
HEAD_SIDES = 20               # of the head, the hair and the hats


def _key(p):
    return (round(p[0] * 20000), round(p[1] * 20000), round(p[2] * 20000))


def lerp(a, b, k):
    return a + (b - a) * k


def table(rows, t):
    """Read a small table [(t, value), ...] with a soft curve between the rows."""
    if t <= rows[0][0]:
        return rows[0][1]
    for (t0, a), (t1, b) in zip(rows, rows[1:]):
        if t <= t1:
            return lerp(a, b, (t - t0) / (t1 - t0))
    return rows[-1][1]


def bow(rows, t):
    """The same table read as one flowing line through all the rows, without corners; never above or below its rows."""
    if t <= rows[0][0]:
        return rows[0][1]
    if t >= rows[-1][0]:
        return rows[-1][1]
    i = next(i for i in range(len(rows) - 1) if t <= rows[i + 1][0])
    grade = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:])]
    lean = lambda j: grade[0] if j == 0 else grade[-1] if j == len(rows) - 1 else (
        0.0 if grade[j - 1] * grade[j] <= 0 else 2 * grade[j - 1] * grade[j] / (grade[j - 1] + grade[j]))
    (t0, a), (t1, b) = rows[i], rows[i + 1]
    h, u = t1 - t0, (t - t0) / (t1 - t0)
    return (a * (1 + 2 * u) * (1 - u) ** 2 + h * lean(i) * u * (1 - u) ** 2 + b * u * u * (3 - 2 * u) + h * lean(i + 1) * u * u * (u - 1))


def around(a, wide, front, back, power=2.0):
    """A point on a rounded outline. a = 0 is the front, 90 degrees the left."""
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    e = 2.0 / power
    x = math.copysign(abs(s) ** e, s) * wide
    z = math.copysign(abs(c) ** e, c) * (front if c > 0 else back)
    return x, z


class Person(m.Thing):
    """height in metres; head = how tall the head is; wide / deep thicken the trunk; belly pushes the
    front of the waist out; shoulders and hips change those two alone; limb thickens arms and legs."""

    def __init__(self, name, height=1.70, head=0.265, wide=1.0, deep=1.0, belly=0.0, bust=0.0, shoulders=1.0,
                 hips=1.0, limb=1.0, skin="skin_dark", pace=1.0):
        super().__init__(name, smooth_angle=62, ao_reach=0.16, ao_strength=0.30)
        self.skin, self.height, self.head_high = skin, height, head
        self.wide, self.deep, self.belly, self.bust = wide, deep, belly, bust
        self.shoulders, self.hips, self.limb, self.pace = shoulders, hips, limb, pace
        self.k = k = (height - head) / (1.70 - 0.255)        # everything below the chin
        self.soft, self.rigid, self.layers = {}, {}, []
        self.lap = 0.0                                      # how thick the cloth on the legs is where hands rest
        j = {}
        j["Hips"] = (0, 0.93, 0)
        j["Spine"] = (0, 1.03, 0)
        j["Chest"] = (0, 1.19, -0.005)
        j["Neck"] = (0, 1.405, -0.012)
        j["Head"] = (0, 1.475, 0.0)
        out = 0.168 * shoulders
        sx, cx = math.sin(math.radians(ARM)), math.cos(math.radians(ARM))
        for side, s in (("Left", 1), ("Right", -1)):
            top = (s * out, 1.326, -0.008)
            j[side + "Shoulder"] = (s * 0.035, 1.365, -0.008)
            j[side + "UpperArm"] = top
            j[side + "LowerArm"] = (top[0] + s * sx * 0.272, top[1] - cx * 0.272, top[2])
            j[side + "Hand"] = (top[0] + s * sx * 0.515, top[1] - cx * 0.515, top[2])
            j[side + "UpperLeg"] = (s * 0.090 * hips, 0.905, 0.0)
            j[side + "LowerLeg"] = (s * 0.094 * hips, 0.490, 0.004)
            j[side + "Foot"] = (s * 0.096 * hips, 0.085, -0.018)
            j[side + "Toes"] = (s * 0.100 * hips, 0.022, 0.092)
        self.joints = {b: m.mul(p, k) for b, p in j.items()}
        self.chin = height - head
        self.clips = motion.clips(self)
        self.stand = self.clips["idle"]["frames"][0]

    # ------------------------------------------------------------ building
    def on(self, bone, *groups):
        """Rigid pieces that follow one bone."""
        for g in groups:
            for f in g:
                self.rigid[f.part] = bone
            self.add(g)
        return self

    def loft(self, rings, sw, sides=10, smooth=True):
        """rings: (points, {bone: weight}, band) from one end to the other; band colours the strip up to the
        next ring: a swatch, or a function of the segment number."""
        part = m.new_part()
        soft = self.soft.setdefault(part, {})
        faces = []
        for pts, follow, _ in rings:
            for p in pts:
                soft[_key(p)] = follow
        n = len(rings[0][0])
        for (a, _, band), (b, _, _) in zip(rings, rings[1:]):
            for i in range(n):
                h = (i + 1) % n
                c = band(i) if callable(band) else (band or sw)
                if isinstance(c, tuple) and c[0] == "V":       # a neckline: two colours, cut corner to corner
                    _, inner, outer = c
                    cut = ((a[i], b[h], b[i]), (a[i], a[h], b[h])) if i < n / 2 else ((a[h], b[h], b[i]), (a[i], a[h], b[i]))
                    faces += [m.Face(t, own, 0.0, "main", smooth, part) for t, own in zip(cut, (inner, outer))]
                    continue
                c, tone = c if isinstance(c, tuple) else (c, 0.0)
                faces.append(m.Face([a[i], a[h], b[h], b[i]], c, tone, "main", smooth, part))
        first, last = rings[0][2], rings[-1][2]
        end = lambda band: sw if (band is None or callable(band)) else band
        faces.append(m.Face(rings[0][0][::-1], end(first), 0.0, "main", smooth, part))
        faces.append(m.Face(rings[-1][0], end(last), 0.0, "main", smooth, part))
        m.outward(faces)
        self.add(faces)
        return faces

    def flat_ring(self, y, wide, front, back, x=0.0, z=0.0, power=2.35, sides=SIDES, drop=None):
        """A level ring in reference metres (a 1.70 m person)."""
        out = []
        for i in range(sides):
            a = 360.0 * i / sides
            px, pz = around(a, wide, front, back, power)
            out.append(m.mul((x + px, y - (drop(a) if drop else 0.0), z + pz), self.k))
        return out

    # ------------------------------------------------------------ trunk
    def trunk_at(self, y):
        """Half width, front and back of the trunk at a height (reference metres)."""
        wide = table([(0.80, .148), (0.88, .166), (0.95, .165), (1.04, .150), (1.12, .150), (1.22, .168),
                      (1.31, .181), (1.350, .168), (1.385, .120), (1.408, .082), (1.43, .057)], y)
        front = table([(0.80, .098), (0.88, .112), (0.95, .114), (1.04, .108), (1.12, .110), (1.22, .118),
                       (1.31, .108), (1.365, .086), (1.40, .064), (1.43, .055)], y)
        back = table([(0.80, .112), (0.88, .128), (0.95, .122), (1.04, .100), (1.12, .100), (1.22, .110),
                      (1.31, .112), (1.365, .098), (1.40, .076), (1.43, .064)], y)
        body = max(0.0, min(1.0, (1.42 - y) / 0.07))                    # the neck does not thicken
        wide *= 1 + (self.wide - 1) * body
        front *= 1 + (self.deep - 1) * body
        back *= 1 + (self.deep - 1) * body
        if y > 1.15:
            wide *= 1 + (self.shoulders - 1) * body
        if y < 1.0:
            wide *= 1 + (self.hips - 1) * min(1.0, (1.0 - y) / 0.08)
            back *= 1 + (self.hips - 1) * min(1.0, (1.0 - y) / 0.08)
        front += self.belly * max(0.0, 1 - abs(y - 1.04) / 0.19) + self.bust * max(0.0, 1 - abs(y - 1.225) / 0.095)
        return wide, front, back

    @staticmethod
    def trunk_follows(y):
        if y < 0.98:
            return {"Hips": 1.0}
        if y < 1.08:
            return {"Hips": 0.5, "Spine": 0.5}
        if y < 1.17:
            return {"Spine": 1.0}
        if y < 1.24:
            return {"Spine": 0.4, "Chest": 0.6}
        return {"Chest": 1.0}

    def trunk(self, sw, low=0.885, high=1.43, ease=0.0, bands=None, extra=()):
        """A shirt: the trunk from `low` to `high`, `ease` metres looser. bands: {from height: colour rule}."""
        self.cloth = lambda y: ease * min(1.0, max(0.25, (1.42 - y) / 0.05))
        ys = sorted({low, *(y for y in (0.885, 0.95, 1.03, 1.10, 1.165, 1.225, 1.31, 1.35, 1.385, 1.408, 1.43)
                            if low + 0.02 < y < high - 0.008), high, *extra})
        rings = []
        for y in ys:
            w, f, b = self.trunk_at(y)
            rule = None
            for start in sorted(bands or {}):
                if y >= start - 1e-6:
                    rule = bands[start]
            e = ease * min(1.0, max(0.25, (1.42 - y) / 0.05)) + 0.010 * max(0.0, 1 - (y - low) / 0.10)
            rings.append((self.flat_ring(y, w + e, f + e, b + e), self.trunk_follows(y), rule))
        faces = self.loft(rings, sw)
        inside = rule(0) if callable(rule) else rule
        if isinstance(inside, str):
            faces[-1].sw = inside                           # the lid under the chin has the colour of what lies in front
        return faces

    def seat(self, sw, top=1.03, ease=0.0, belt=None, under=None):
        """The part of a pair of trousers above the legs."""
        rings = []
        for y in (0.795, 0.835, 0.885, 0.95, top - 0.035, top):
            w, f, b = self.trunk_at(max(0.80, y))
            shrink = 0.60 if y < 0.80 else (0.93 if y < 0.84 else 1.0)
            rule = belt if belt and y >= top - 0.036 else None
            if under and y > under + 0.02:                 # beneath a shirt: well inside it
                shrink -= 0.09
            rings.append((self.flat_ring(y, w * shrink + ease, f * shrink + ease, b * shrink + ease),
                          self.trunk_follows(min(y, 1.0)), rule))
        return self.loft(rings, sw)

    # ------------------------------------------------------------ legs
    def leg_line(self, y, s):
        """Centre of the leg at a height in reference metres."""
        rows = [(0.0, .100, -.012), (0.085, .097, -.014), (0.30, .096, -.012), (0.49, .094, .004), (0.905, .090, 0.0)]
        x = table([(r[0], r[1]) for r in rows], y) * self.hips
        z = table([(r[0], r[2]) for r in rows], y)
        return s * x, z

    def leg_follows(self, y, side):
        up, low, foot = side + "UpperLeg", side + "LowerLeg", side + "Foot"
        if y > 0.89:
            return {"Hips": 0.55, up: 0.45}
        if y > 0.80:
            return {"Hips": 0.15, up: 0.85}
        if y > 0.535:
            return {up: 1.0}
        if y > 0.51:
            return {up: 0.8, low: 0.2}
        if y > 0.47:
            return {up: 0.5, low: 0.5}
        if y > 0.44:
            return {up: 0.2, low: 0.8}
        if y > 0.12:
            return {low: 1.0}
        return {low: 0.6, foot: 0.4}

    def leg_thick(self, y):
        return self.limb * table([(0.05, .040), (0.12, .041), (0.20, .049), (0.31, .057), (0.42, .052), (0.49, .055),
                                  (0.56, .060), (0.70, .074), (0.82, .086), (0.93, .088)], y)

    def legs(self, sw, low=0.075, ease=0.012, flare=0.0, bands=None, sides=10, high=0.925):
        """Trousers (loose), or bare legs with ease 0. low: height of the hem. flare widens the lower leg."""
        for side, s in (("Left", 1), ("Right", -1)):
            rings = []
            ys = [y for y in (0.13, 0.22, 0.31, 0.41, 0.455, 0.49, 0.525, 0.57, 0.68, 0.79, 0.86)
                  if low + 0.03 < y < high - 0.02]
            for y in [low] + ys + [high]:
                x, z = self.leg_line(y, s)
                r = self.leg_thick(y) + ease * (1 - 0.7 * max(0.0, min(1.0, (y - 0.70) / 0.20))) + flare * max(0.0, 1 - y / 0.45)
                rule = None
                for start in sorted(bands or {}):
                    if y >= start - 1e-6:
                        rule = bands[start]
                ring = self.flat_ring(y, r, r * 1.04, r * 1.06, x, z, 2.1, sides)
                if y == low < .10 and ease > .010:             # the hem of trousers: up over the instep, down to the heel
                    mid = z * self.k
                    ring = [(q[0], q[1] + (.050 * max(0.0, (q[2] - mid) / (r * self.k)) ** .7 - .006) * self.k, q[2] + .006 * self.k * (q[2] > mid)) for q in ring]
                rings.append((ring, self.leg_follows(y, side), rule))
            self.loft(rings, sw)
        return self

    def skirt(self, sw, low=0.35, high=1.04, hem=0.21, ease=0.012, bands=None, sides=16, wave=0.0, under=None):
        """One soft tube; each side goes with its own leg."""
        rings = []
        ys = [y for y in (0.10, 0.17, 0.25, 0.33, 0.40, 0.455, 0.49, 0.525, 0.60, 0.70, 0.80, 0.88, 0.95, 1.00)
              if low + 0.03 < y < high - 0.02]
        for y in [low] + ys + [high]:
            w, f, b = self.trunk_at(max(y, 0.88))
            k = max(0.0, min(1.0, (0.90 - y) / (0.90 - low)))
            w, f, b = lerp(w, hem, k) + ease, lerp(f, hem * 0.80, k) + ease, lerp(b, hem * 0.82, k) + ease
            rule = None
            for start in sorted(bands or {}):
                if y >= start - 1e-6:
                    rule = bands[start]
            if under and y > under + 0.01:                 # beneath a shirt: well inside it
                tuck = 0.030 * min(1.0, (y - under) / 0.03)
                w, f, b = w - tuck, f - tuck, b - tuck
            pts = self.flat_ring(y, w, f, b, 0.0, -0.004, 2.15, sides)
            if wave and k > 0.15:
                pts = [(p[0] * (1 + wave * k * (1 if i % 2 else -1)), p[1], p[2] * (1 + wave * k * (1 if i % 2 else -1)))
                       for i, p in enumerate(pts)]
            rings.append((pts, y, rule))
        part_rings = []
        for pts, y, rule in rings:                 # the weight changes across the ring: left leg to right leg
            part_rings.append((pts, None, rule))
        faces = self._skirt_loft(part_rings, [y for _, y, _ in rings], sw)
        return faces

    def _skirt_loft(self, rings, ys, sw):
        first = [(pts, {"Hips": 1.0}, rule) for pts, _, rule in rings]
        faces = self.loft(first, sw)
        soft = self.soft[faces[0].part]
        for (pts, _, _), y in zip(rings, ys):
            half = max(abs(p[0]) for p in pts)
            for p in pts:
                left = 0.5 + 0.5 * max(-1.0, min(1.0, p[0] / (half * 0.55)))
                out = {}
                for side, share in (("Left", left), ("Right", 1 - left)):
                    if share <= 0.001:
                        continue
                    follows = self.leg_follows(max(y, 0.13), side) if y < 0.94 else {"Hips": 1.0}
                    if 0.62 < y < 0.94:
                        hip = (y - 0.62) / 0.32
                        follows = {"Hips": hip, side + "UpperLeg": 1 - hip}
                    for bone, w in follows.items():
                        out[bone] = out.get(bone, 0.0) + w * share
                soft[_key(p)] = out
        return faces

    def shoes(self, sw, sole="sign_white", high=0.115, long=1.0, wide=1.0, bands=None):
        """Laced through rings from the heel to the toe; the lowest strip is the sole."""
        k, boot = self.k, high if high > .15 else None
        high = min(high, .125) if boot else high
        for side, s in (("Left", 1), ("Right", -1)):
            if boot:                                        # a shaft that stands round the trouser leg
                rows = []
                for y, more in ((.040, .010), (.095, .034), (boot, .037), (boot, .024), (boot - .02, .012)):
                    x, z = self.leg_line(y, s)
                    r = self.leg_thick(y) + more
                    rows.append((self.flat_ring(y, r, r * 1.04, r * 1.06, x, z, 2.1, 12), self.leg_follows(max(y, .10), side), None))
                self.loft(rows, sw)
            cx = self.joints[side + "Foot"][0] / k
            rings = []
            for z, w, top in ((-.090, .016, .0235), (-.084, .027, .056), (-.066, .037, high * .94), (-.030, .041, high), (.014, .041, high * .93),
                              (.048, .044, .082), (.085, .048, .064), (.122, .047, .054), (.150, .040, .047), (.166, .029, .039), (.177, .016, .0235)):
                w *= wide
                turn = 0.10 * max(0.0, z)                   # toes a little outward
                shape = [(-w * .90, 0.0), (-w * 1.05, .006), (-w * 1.05, .022)]
                shape += [(-w * math.cos(math.radians(q)), .022 + (top - .022) * math.sin(math.radians(q)) ** .8) for q in (24, 54, 90, 126, 156)]
                shape += [(w * 1.05, .022), (w * 1.05, .006), (w * .90, 0.0)]
                pts = [m.mul((cx + s * turn + x, y, z * long - 0.004), k) for x, y in shape]
                follow = {side + "Foot": 1.0} if z < .08 else (
                    {side + "Foot": 0.4, side + "Toes": 0.6} if z < .12 else {side + "Toes": 1.0})
                paint = lambda i, own=sw, under=sole: under if i in (0, 1, 8, 9, 10) else own
                rings.append((pts, follow, paint))
            faces = self.loft(rings, sw)
            for f in faces[-2:]:                            # the sole goes round the heel and the toe
                f.sw = sole

    # ------------------------------------------------------------ arms
    def _arm_ring(self, side, t, thick_z, thick_x, sides, power=2.0, bend=0.0, fwd=0.0):
        """A ring across the arm, t metres (reference) below the shoulder."""
        s = 1 if side == "Left" else -1
        a = math.radians(ARM)
        top = m.mul(self.joints[side + "UpperArm"], 1 / self.k)
        along = (s * math.sin(a), -math.cos(a), 0.0)
        across = (s * math.cos(a), math.sin(a), 0.0)        # away from the body
        c = m.add(top, m.add(m.mul(along, t), m.add(m.mul(across, bend), (0, 0, fwd))))
        out = []
        for i in range(sides):
            x, z = around(360.0 * i / sides, thick_x, thick_z, thick_z, power)
            p = m.add(c, m.add(m.mul(across, x), (0, 0, z)))
            out.append(m.mul(p, self.k))
        return out

    @staticmethod
    def arm_follows(t, side):
        """The top of the arm is a ball round the joint, held by the upper arm alone: it looks the same however the arm turns."""
        up, low, hand = side + "UpperArm", side + "LowerArm", side + "Hand"
        for limit, follow in ((0.235, {up: 1.0}), (0.262, {up: 0.75, low: 0.25}), (0.285, {up: 0.5, low: 0.5}),
                              (0.315, {up: 0.2, low: 0.8}), (0.50, {low: 1.0}), (0.53, {low: 0.5, hand: 0.5})):
            if t <= limit:
                return follow
        return {hand: 1.0}

    def arm_thick(self, t):
        return self.limb * table([(-0.046, .006), (-0.036, .029), (-0.018, .042), (0.0, .046), (0.03, .049), (0.07, .052), (0.14, .050), (0.24, .043), (0.272, .042),
                                  (0.31, .043), (0.38, .040), (0.50, .029), (0.53, .029)], t)

    def arms(self, sleeve=None, to=0.49, ease=0.010, cuff=None, flare=0.0, bands=None, sides=8):
        """Bare arms, with a sleeve over them that ends `to` metres below the shoulder (reference)."""
        steps = (-0.046, -0.036, -0.018, 0.0, 0.03, 0.07, 0.14, 0.225, 0.25, 0.272, 0.295, 0.33, 0.40, 0.49, 0.525)
        for side in ("Left", "Right"):
            start = -0.046 if not sleeve else to - 0.006
            ts = [start] + [t for t in steps if t > start + (0.02 if sleeve else 0.004)]
            self.loft([(self._arm_ring(side, t, self.arm_thick(t), self.arm_thick(t), sides),
                        self.arm_follows(t, side), None) for t in ts], self.skin)
            if sleeve:
                ts = [t for t in steps if t < to - 0.018] + ([to - 0.03] if cuff else []) + [to]
                rings = []
                for t in sorted(set(ts)):
                    r = self.arm_thick(t) + ease * lerp(.35, 1.0, min(1.0, max(0.0, t / .09))) + flare * max(0.0, t / to) ** 2
                    rule = cuff if cuff and t >= to - 0.031 else None
                    for b in sorted(bands or {}):
                        if t >= b - 1e-6:
                            rule = bands[b]
                    rings.append((self._arm_ring(side, t, r, r, sides), self.arm_follows(t, side), rule))
                self.loft(rings, sleeve)
            self.hand(side)
        return self

    def hand(self, side):
        """The palm looks at the body, the thumb to the front; the fingers curl a little."""
        s = 1 if side == "Left" else -1
        follow = {side + "Hand": 1.0}
        big = 1.06
        at = lambda t: 0.505 + (t - 0.505) * big
        rows = ((0.505, .024, .020, 0.0), (0.528, .031, .019, -.001), (0.556, .041, .0195, -.003), (0.590, .043, .0185, -.006),
                (0.612, .040, .015, -.010))
        self.loft([(self._arm_ring(side, at(t), z * big, x * big, 8, 2.5, bend), follow, None) for t, z, x, bend in rows], self.skin)
        # four fingers side by side: where across the palm, how long, how thick
        for z, long, r in ((.0300, .072, .0102), (.0100, .084, .0108), (-.0105, .078, .0106), (-.0300, .060, .0094)):
            rows = ((-.010, 1.0, 0.0), (.30, 1.03, .10), (.66, .96, .42), (.90, .80, .80), (1.0, .42, 1.0))
            self.loft([(self._arm_ring(side, at(.604 + max(0.0, k) * long) - (.012 if k < 0 else 0), r * f * big, r * f * big, 6, 2.0,
                                       -.009 - .030 * curl * long / .084, (z * (1 - .10 * max(0.0, k))) * big), follow, None)
                       for k, f, curl in rows], self.skin)
        rows = ((0.532, .012, .011, .018), (0.556, .0135, .012, .037), (0.584, .0115, .0105, .050), (0.606, .0095, .009, .054), (0.616, .004, .004, .054))
        self.loft([(self._arm_ring(side, at(t), z * big, x * big, 7, 2.0, -.006, fwd * big), follow, None)
                   for t, z, x, fwd in rows], self.skin)

    # ------------------------------------------------------------ head
    WIDE = [(0, .026), (.05, .043), (.13, .058), (.27, .073), (.42, .081), (.58, .086), (.72, .085), (.84, .073),
            (.93, .050), (.98, .027), (1, 0.0)]
    FRONT = [(0, .054), (.05, .072), (.13, .080), (.27, .083), (.42, .084), (.55, .089), (.72, .086), (.84, .071),
             (.93, .047), (.98, .024), (1, 0.0)]
    BACK = [(0, .004), (.05, .018), (.13, .042), (.27, .074), (.42, .098), (.58, .110), (.72, .108), (.84, .091),
            (.93, .062), (.98, .032), (1, 0.0)]

    def skull(self, a, t, out=0.0):
        """A point on the head: a = angle (0 front, 90 left), t = 0 chin .. 1 crown, `out` metres off it."""
        k = self.head_high / 0.255
        x, z = around(a, bow(self.WIDE, t), bow(self.FRONT, t), bow(self.BACK, t), 2.2)
        p = (x * k, self.chin + t * self.head_high, z * k + 0.004)
        if out:
            mid = (0.0, self.chin + self.head_high * (0.50 if t > 0.5 else t), 0.0)
            d = m.sub(p, mid)
            p = m.add(p, m.mul(m.norm(d), out))
        return p

    def facing(self, a, t):
        e = 0.02
        u = m.sub(self.skull(a + 3, t), self.skull(a - 3, t))
        v = m.sub(self.skull(a, min(1, t + e)), self.skull(a, max(0, t - e)))
        return m.norm(m.cross(u, v))

    def head(self, eyes="black", brows="black", lips=-0.34, ears=True, nose=1.0, smile=0.6, old=False):
        """Skull, neck, ears, nose, small eyes, brows and a quiet mouth."""
        skin, k = self.skin, self.head_high / 0.255
        neck = self.k * (1.0 if self.k > 0.9 else 0.92)
        rings = []
        for y, r, follow in ((1.375, .056, {"Chest": 1.0}), (1.415, .051, {"Neck": 1.0}), (1.46, .049, {"Neck": 0.5, "Head": 0.5}),
                             (1.505, .050, {"Head": 1.0})):
            pts = [(p[0] * self.limb ** 0.5, p[1], p[2]) for p in self.flat_ring(y, r, r, r * 1.05, 0, -0.012, 2.0, 10)]
            rings.append((pts, follow, None))
        self.loft(rings, skin)
        part = m.new_part()
        ts = (0.0, .04, .10, .19, .31, .44, .57, .70, .82, .91, .97)
        rows = [[self.skull(360.0 * i / HEAD_SIDES, t) for i in range(HEAD_SIDES)] for t in ts]
        faces = []
        for a, b in zip(rows, rows[1:]):
            for i in range(HEAD_SIDES):
                h = (i + 1) % HEAD_SIDES
                faces.append(m.Face([a[i], a[h], b[h], b[i]], skin, 0.0, "main", True, part))
        faces.append(m.Face(rows[0][::-1], skin, 0.0, "main", True, part))
        faces.append(m.Face(rows[-1], skin, 0.0, "main", True, part))
        self.on("Head", m.outward(faces))
        self.layers.append((faces, {row[i]: (360.0 * i / HEAD_SIDES, t) for row, t in zip(rows, ts) for i in range(HEAD_SIDES)}))

        def patch(a, t, half_w, half_h, sw, tone=0.0, sides=8, proud=0.0035, turn=0.0):
            """A small dome lying on the face."""
            c, n = self.skull(a, t), self.facing(a, t)
            u = m.norm(m.cross((0, 1, 0), n))
            v = m.cross(n, u)
            ct, st = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            u, v = m.add(m.mul(u, ct), m.mul(v, st)), m.add(m.mul(v, ct), m.mul(u, -st))
            piece = m.new_part()
            ring = lambda f, lift: [m.add(c, m.add(m.mul(n, lift * k), m.add(
                m.mul(u, half_w * k * f * math.cos(2 * math.pi * i / sides)),
                m.mul(v, half_h * k * f * math.sin(2 * math.pi * i / sides))))) for i in range(sides)]
            lo, hi = ring(1.0, -0.006), ring(0.86, proud)
            fs = [m.Face([lo[i], lo[(i + 1) % sides], hi[(i + 1) % sides], hi[i]], sw, tone, "main", True, piece)
                  for i in range(sides)]
            fs += [m.Face(lo[::-1], sw, tone, "main", True, piece), m.Face(hi, sw, tone, "main", True, piece)]
            self.on("Head", m.outward(fs))

        for s in (1, -1):
            patch(s * 25, .475, .0092, .0122, eyes)
            patch(s * 25 - 2.6, .492, .0026, .0030, "sign_white", 0.2, 4, 0.0056)
            patch(s * 26, .572, .0165, .0036, brows, 0.0, 6, 0.004, turn=s * -7)
            if ears:
                e = [self.skull(s * 97, t) for t in (.36, .50)]
                c = m.add(m.mul(m.add(*e), 0.5), (s * 0.006 * k, 0, 0))
                self.on("Head", m.blob(c, (0.011 * k, 0.028 * k, 0.017 * k), skin, subdiv=0, smooth=True))
        # nose: from between the eyes to a round tip, then in under it to the lip
        rows = []
        for t, wide, deep, sink in ((.500, .0040, .0010, .006), (.455, .0052, .0052, .007), (.405, .0074, .0105, .008), (.362, .0122, .0165, .008),
                                    (.335, .0148, .0172, .008), (.312, .0120, .0120, .008), (.300, .0060, .0030, .008)):
            c = self.skull(0, t)
            w = wide * k * nose
            rows.append([m.add(c, (w * math.sin(math.radians(q)), 0, (deep * max(0.0, math.cos(math.radians(q))) ** .8 - (sink if abs(q) > 91 else 0)) * k))
                         for q in (0, 34, 68, 90, 125, 235, 270, 292, 326)])
        piece, n, fs = m.new_part(), len(rows[0]), []
        for a, b in zip(rows, rows[1:]):
            fs += [m.Face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], skin, 0.02, "main", True, piece) for i in range(n)]
        fs += [m.Face(rows[0][::-1], skin, 0.02, "main", True, piece), m.Face(rows[-1], skin, 0.02, "main", True, piece)]
        self.on("Head", m.outward(fs))
        # mouth: one gentle line in a deeper tone of the same skin, fine at the corners
        rows = []
        for ang in (-21, -16, -9, 0, 9, 16, 21):
            t = .180 + 0.034 * smile * (abs(ang) / 21.0) ** 2
            p, out = self.skull(ang, t), self.facing(ang, t)
            h = 0.0050 * k * (1.02 - (abs(ang) / 21.0) ** 2)
            rows.append([m.add(p, m.add((0, y * h, 0), m.mul(out, z * k))) for y, z in ((-1, -.005), (-1, .0010), (-.35, .0034), (.45, .0030), (1, .0008), (1, -.005))])
        piece, n = m.new_part(), 6
        fs = [m.Face([a[q], a[(q + 1) % n], b[(q + 1) % n], b[q]], skin, lips, "main", True, piece) for a, b in zip(rows, rows[1:]) for q in range(n)]
        fs += [m.Face(rows[0][::-1], skin, lips, "main", True, piece), m.Face(rows[-1], skin, lips, "main", True, piece)]
        self.on("Head", m.outward(fs))
        return self

    def cover(self, hides, deeper=0.024):
        """What lies under hair or a hat is drawn in, so two colours never lie close together: hides(angle, t)."""
        for faces, where in self.layers:
            new = {}
            for p, (a, t) in where.items():
                if hides(a, t):
                    mid = (0.0, self.chin + self.head_high * 0.5, 0.0)
                    new[p] = m.add(p, m.mul(m.norm(m.sub(mid, p)), deeper * self.head_high / 0.255))
            for f in faces:
                f.pts = [new.get(p, p) for p in f.pts]
            for p, q in new.items():
                where[q] = where.pop(p)

    def shell(self, low, out, sw, tops=6, sides=HEAD_SIDES, high=1.0, tone=0.0, bone="Head", edge=None, curls=0.0):
        """A cap that follows the skull: low(a) = where it ends at each angle (t), out(t) = its thickness.
        edge: hair starts this thin at the hairline; curls: how much the surface goes in and out."""
        self.cover(lambda a, t: t > low(a) + (.035 if edge is None else .02))
        part = m.new_part()
        cols, where = [], {}
        for i in range(sides):
            a = 360.0 * i / sides
            t0 = low(a)
            ts = [t0 + (0.965 - t0) * (j / (tops - 1)) ** 0.85 for j in range(tops)]
            thick = [out(t) for t in ts]
            if edge is not None:
                thick = [lerp(edge, o, min(1.0, (t - t0) / .13) ** .7) for t, o in zip(ts, thick)]
            if curls:
                thick = [o * (1 + curls * math.sin(i * 2.51 + j * 2.1) * (.4 if j == 0 else 1)) for j, o in enumerate(thick)]
            cols.append([self.skull(a, t, o) for t, o in zip(ts, thick)])
            where.update(zip(cols[-1], ((a, t) for t in ts)))
        top = self.skull(0, 1.0, out(1.0))
        floor = (0.0, sum(c[0][1] for c in cols) / sides, 0.0)
        faces = []
        for i in range(sides):
            h = (i + 1) % sides
            for j in range(tops - 1):
                faces.append(m.Face([cols[i][j], cols[h][j], cols[h][j + 1], cols[i][j + 1]], sw, tone, "main", True, part))
            faces.append(m.Face([cols[i][-1], cols[h][-1], top], sw, tone, "main", True, part))
            faces.append(m.Face([cols[h][0], cols[i][0], floor], sw, tone, "main", True, part))
        self.on(bone, m.outward(faces))
        self.layers.append((faces, where))
        return faces

    # ------------------------------------------------------------ posing
    def follows(self, part, p):
        """Which bones a corner of the finished model goes with."""
        if part in self.rigid:
            return {self.rigid[part]: 1.0}
        return self.soft[part][_key(p)]

    def posed(self, baked, pose):
        """The triangles in one pose (for the OBJ file and for pictures without Blender)."""
        turn = motion.world(self.joints, pose)
        out = {}
        for node, tris in baked.items():
            fresh = []
            for t in tris:
                pts, normals = [], []
                for p, n in zip(t["pts"], t["normals"]):
                    acc, nor = (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
                    for bone, w in self.follows(t["part"], p).items():
                        rot, shift = turn[bone]
                        acc = m.add(acc, m.mul(m.add(motion.apply(rot, p), shift), w))
                        nor = m.add(nor, m.mul(motion.apply(rot, n), w))
                    pts.append(acc)
                    normals.append(m.norm(nor))
                fresh.append({**t, "pts": pts, "normals": normals})
            out[node] = fresh
        return out
