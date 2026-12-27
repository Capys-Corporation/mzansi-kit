"""More people, invented: how somebody holds and carries things, and four people with their own way of getting about.

Everybody has the body, the skeleton and the five movements of kit/body.py. Who carries something carries it in the left
hand, so the right hand is free to wave. What is held follows the bone of that hand; `grab` puts the hand where it must be."""
import math
import types

from kit import mesh as m, motion
from kit.body import ARM, Person, _key, table
from things.people import beard, braids, bun, collar, cropped, front, neckline, ring

GRIP = (.617, -.030)            # the middle of a closed hand: metres below the shoulder, metres away from the body
OPEN = (.592, -.026)            # the same for an open hand that lies against something


# ---------------------------------------------------------------- hands that hold
def side_of(side):
    return 1 if side == "Left" else -1


def arm_at(p, side, t, a, z):
    """A place on the arm as built: t below the shoulder, a away from the body, z to the front (reference metres)."""
    s, q = side_of(side), math.radians(ARM)
    top = p.joints[side + "UpperArm"]
    return m.add(top, m.mul((s * (math.sin(q) * t + math.cos(q) * a), -math.cos(q) * t + math.sin(q) * a, z), p.k))


def fist(p, side, r=.012, palm=None, finger=None):
    """A hand closed round a bar of radius r that lies from front to back; palm and finger: the colours of a glove."""
    palm, finger = palm or p.skin, finger or palm or p.skin
    follow, big = {side + "Hand": 1.0}, 1.06
    at = lambda t: .505 + (t - .505) * big
    rows = ((.505, .024, .020, 0.0), (.528, .031, .019, -.001), (.556, .041, .0195, -.003), (.590, .043, .0185, -.006), (.606, .040, .014, -.008))
    if palm != p.skin:                                        # a glove has a loose cuff over the wrist
        rows = ((.462, .042, .039, 0.0), (.498, .037, .033, 0.0)) + rows[1:]
    p.loft([(p._arm_ring(side, at(t), z * big, x * big, 8, 2.5, bend), follow, None) for t, z, x, bend in rows], palm)
    for z, f in ((.0305, .0108), (.0100, .0114), (-.0108, .0112), (-.0308, .0100)):
        rings = []
        for turn, thick in ((-38, .95), (12, 1.05), (62, 1.0), (112, .98), (165, .92), (212, .80), (228, .42)):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            w = r + f * .92
            mid = (GRIP[0] + w * s, GRIP[1] + w * c)
            rings.append(([arm_at(p, side, mid[0] + s * f * thick * math.cos(q), mid[1] + c * f * thick * math.cos(q), z * 1.03 + f * thick * math.sin(q))
                           for q in (math.tau * i / 6 for i in range(6))], follow, None))
        p.loft(rings, finger)
    line = ((.534, -.004, .016, .013), (.560, -.012, .036, .0145), (.588, -.030, .047, .0125), (.606, -.047 - r * .3, .044, .0115), (.616, -.056 - r * .3, .034, .009), (.619, -.058 - r * .3, .029, .004))
    rings = []
    for i, (t, a, z, f) in enumerate(line):
        q0, q1 = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d = m.norm(m.sub(q1[:3], q0[:3]))
        u = m.norm(m.cross((1.0, .2, 0), d))
        v = m.cross(d, u)
        rings.append(([arm_at(p, side, *m.add((t, a, z), m.add(m.mul(u, f * math.cos(q)), m.mul(v, f * math.sin(q))))) for q in (math.tau * j / 7 for j in range(7))], follow, None))
    p.loft(rings, finger if finger != palm else palm)


def hands(p, **kinds):
    """Left= / Right= dict(r=, palm=, finger=): that hand is closed round something. Say it before p.arms()."""
    plain = Person.hand
    p.hand = lambda side: fist(p, side, **kinds[side]) if side in kinds else plain(p, side)


def held(p, side, faces, bone="Hand"):
    """Put a piece in a closed hand. The piece is made round 0, 0, 0 with the arm hanging down: x to the person's left, y up,
    z to the front; the bar in the hand lies along z."""
    s, q = side_of(side), math.radians(ARM)
    o, ex, ey = arm_at(p, side, *GRIP, 0), (math.cos(q), s * math.sin(q), 0), (-s * math.sin(q), math.cos(q), 0)
    for f in faces:
        f.pts = [m.add(o, m.mul(m.add(m.mul(ex, v[0]), m.add(m.mul(ey, v[1]), (0, 0, v[2]))), p.k)) for v in f.pts]
    p.on(side + bone, faces)
    return p


def soft_elbows(p):
    """For who stands with an arm bent far: the bend is spread over more of the arm, so the sleeve does not fold into itself.
    Say it before p.arms()."""
    share = ((.10, 0), (.15, .08), (.20, .16), (.235, .28), (.262, .42), (.285, .56), (.315, .70), (.36, .84), (.42, .94))
    plain = p.arm_follows

    def follows(t, side):
        for limit, low in share:
            if t <= limit:
                return {side + "UpperArm": 1.0 - low, side + "LowerArm": low} if low else {side + "UpperArm": 1.0}
        return plain(t, side)
    p.arm_follows = follows


def grab(p, pose, side, at, way=motion.ONE, elbow=None, grip=GRIP):
    """Bring the middle of the closed hand to `at` (metres in the world). way: how the hand is turned; not turned, the
    fingers point down, the palm looks at the body and the thumb to the front."""
    s, q = side_of(side), math.radians(ARM)
    r = motion.times(way, motion.turn("z", -s * ARM))
    inside = motion.apply(r, m.sub(arm_at(p, side, *grip, 0), p.joints[side + "Hand"]))
    motion.reach(p, pose, side, m.sub(at, inside), elbow or (s * .5, -.2, -.8), motion.apply(r, (s * math.sin(q), -math.cos(q), 0)), motion.apply(r, (-s * math.cos(q), -math.sin(q), 0)))


def frame(rest, want):
    """The turn that takes direction rest[0] to want[0], and rest[1] as near as it can to want[1]."""
    def axes(a, b):
        a = m.norm(a)
        b = m.norm(m.sub(b, m.mul(a, m.dot(a, b))))
        return a, b, m.cross(a, b)
    f, t = axes(*rest), axes(*want)
    return tuple(tuple(sum(t[i][r] * f[i][c] for i in range(3)) for c in range(3)) for r in range(3))


def shoulder(p, pose, side):
    return motion.place(motion.world(p.joints, pose), side + "Shoulder", p.joints[side + "UpperArm"])


def carried(p, side="Left", out=.045, ahead=.02, high=None, sway=.055, rest=None, seated=None, clips=("idle", "walk", "run", "wave")):
    """The arm that carries something hangs down, hardly swings, and what it holds stays upright.
    out: how far the hand hangs outside the shoulder; seated: where the hand is when the person sits (reference metres)."""
    s, k = side_of(side), p.k
    for name in clips:
        frames = p.clips[name]["frames"]
        n = len(frames) - 1
        for i, pose in enumerate(frames):
            top = shoulder(p, pose, side)
            swing = -sway * math.cos(math.tau * i / n - .25 + (0 if side == "Left" else math.pi)) if name in ("walk", "run") else 0.0
            y = (high if high is not None else 1.326 - .592) * k + pose["at"][1]
            grab(p, pose, side, (top[0] + s * out * k, y + abs(swing) * .25 * k, (ahead + swing) * k), elbow=(s * .25, -.1, -1))
    for pose in p.clips["sit"]["frames"] if seated else ():
        grab(p, pose, side, m.mul(seated, k), elbow=(s * .5, -.1, -1))
    p.stand = p.clips["idle"]["frames"][0]


def spread(p, deg, side="Right", clips=("idle",)):
    """The free arm hangs a little further out: it balances what the other hand carries."""
    for name in clips:
        for pose in p.clips[name]["frames"]:
            pose[side + "UpperArm"] = motion.times(motion.turn("z", side_of(side) * deg), pose[side + "UpperArm"])
    p.stand = p.clips["idle"]["frames"][0]


def one_side(p, side, make):
    """Do something that is made for both sides, and keep only this side of it."""
    old = {f.part for f in p.nodes[p.name]}
    make()
    mid = {}
    for f in p.nodes[p.name]:
        if f.part not in old:
            mid.setdefault(f.part, []).extend(v[0] for v in f.pts)
    gone = {q for q, xs in mid.items() if sum(xs) * side_of(side) < 0}
    p.nodes[p.name] = [f for f in p.nodes[p.name] if f.part not in gone]


def oval(p, y, off, n=20, a0=0, a1=360, power=2.35):
    """Points round the trunk at a height, `off` metres out of it."""
    from kit.body import around
    w, f, b = p.trunk_at(y)
    return [m.mul((q[0], y, q[1]), p.k) for q in (around(a0 + (a1 - a0) * i / n, w + off, f + off, b + off, power) for i in range(n + (a1 - a0 < 360)))]


# ---------------------------------------------------------------- in a chair with wheels
def rebind(p, pose):
    """Build the person again in this pose: the skeleton rests in it, and every movement stays what it was. Who always sits is
    built sitting, so the soft shade between the legs and the seat is right."""
    was = motion.world(p.joints, pose)
    fresh, moved = {}, {}
    for f in p.nodes[p.name]:
        pts = []
        for v in f.pts:
            key = (f.part, _key(v))
            if key not in moved:
                to, follow = (0.0, 0.0, 0.0), p.follows(f.part, v)
                for bone, w in follow.items():
                    to = m.add(to, m.mul(motion.place(was, bone, v), w))
                moved[key] = to
                if f.part in p.soft:
                    fresh.setdefault(f.part, {})[_key(to)] = follow
            pts.append(moved[key])
        f.pts = pts
    p.soft = fresh
    old = p.joints
    p.joints = {b: motion.place(was, b, j) for b, j in old.items()}
    start = pose.get("at", (0.0, 0.0, 0.0))
    done = set()
    for clip in p.clips.values():
        for fr in clip["frames"]:
            if id(fr) in done:
                continue
            done.add(id(fr))
            at = m.sub(fr.get("at", (0.0, 0.0, 0.0)), start)
            for b in motion.BONES:
                up = motion.PARENT[b]
                turned = motion.times(fr.get(b, motion.ONE), motion.back(was[b][0]))
                fr[b] = motion.times(was[up][0], turned) if up else turned
            fr["at"] = at
    p.stand = p.clips["idle"]["frames"][0]


HUB, WHEEL, RIM = (.287, .300, -.045), .300, (.340, .262)       # the big wheel: its middle, its radius; the push rim: x and radius


def wheel(s):
    """One big wheel round its middle, the push rim outside it."""
    x, n = s * (RIM[0] - HUB[0]), 36
    circle = lambda r, n, at=0.0: [(at, r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    g = ring(circle(WHEEL - .013, n), .013, "rubber", 6) + ring(circle(WHEEL - .030, 24), .009, "galv", 5) + ring(circle(RIM[1], 24, x), .0095, "steel", 6)
    g += m.tube((-s * .022, 0, 0), (s * .026, 0, 0), .024, "charcoal", segments=8)
    for i in range(12):
        a = math.tau * i / 12
        g += m.tube((s * (.016 if i % 2 else -.012), .010 * math.cos(a), .010 * math.sin(a)), (0, (WHEEL - .032) * math.cos(a), (WHEEL - .032) * math.sin(a)), .0036, "galv", segments=4, exact=True)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        g += m.tube((0, (WHEEL - .031) * math.cos(a), (WHEEL - .031) * math.sin(a)), (x, RIM[1] * math.cos(a), RIM[1] * math.sin(a)), .0055, "steel", segments=5)
    return g


def active_chair(sw):
    """A light chair for somebody who drives it: a low back, one foot bar, no handles behind. The seat is at 45 cm."""
    g = m.box(-.192, .192, .398, .452, -.185, .235, "charcoal", bevel=.016)
    for s in (1, -1):
        x = s * .204
        g += m.path_tube([(x, .770, -.268), (x, .425, -.196), (x, .405, -.120), (x, .405, .190), (s * .196, .372, .262), (s * .150, .150, .400), (s * .140, .112, .452)], .0145, sw, sides=8)
        g += m.path_tube([(x, .405, -.050), (x, .300, HUB[2]), (x, .285, .060), (x, .292, .222)], .0125, sw, sides=8)
        g += m.tube((x, .386, .222), (x, .150, .222), .0135, sw, segments=7)
        g += m.path_tube([(x, .160, .222), (x - s * .026, .150, .216), (x - s * .026, .066, .196)], .008, "steel", sides=6, up=(1, 0, 0))      # the fork of the small wheel
        g += m.tube((x - s * .030, .064, .196), (x + s * .018, .064, .196), .008, "steel", segments=6)
        g += m.lathe([(0, -.012), (.031, -.012), (.050, -.012), (.0555, -.006), (.0555, .006), (.050, .012), (.031, .012), (0, .012)], 10, "rubber", at=(x, .064, .196), axis="x", colours=["steel"] + ["rubber"] * 5 + ["steel"])
        guard = [(-.110, .415), (.120, .415), (.115, .455), (.070, .505), (-.010, .528), (-.080, .515), (-.108, .480)]
        g += m.prism(guard, min(x - .005, x + .005), max(x - .005, x + .005), "charcoal", axis="x")
    g += m.tube((-HUB[0] + .012, .300, HUB[2]), (HUB[0] - .012, .300, HUB[2]), .015, "steel", segments=8) + m.tube((-.2, .715, -.2565), (.2, .715, -.2565), .010, sw, segments=6)
    rows = []                                                 # the back: cloth between two posts, a little hollow
    for y in (.470, .560, .660, .755):
        z = -.196 - (y - .425) * .2087
        line = [(.204 * q, y, z - .016 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)]
        rows.append([m.add(v, (0, 0, .011)) for v in line] + [m.add(v, (0, 0, -.017)) for v in line[::-1]])
    part, n = m.new_part(), 10
    fs = [m.Face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], "black", 0.0, "main", True, part) for a, b in zip(rows, rows[1:]) for i in range(n)]
    fs += [m.Face(rows[0][::-1], "black", 0.0, "main", True, part), m.Face(rows[-1], "black", 0.0, "main", True, part)]
    g += m.outward(fs)
    g += m.box(-.142, .142, .100, .117, .400, .520, "charcoal", bevel=.005)
    return g


def seated(p, seconds, look=0.0, breath=0.0, lean=0.0):
    """One pose on the wheels: the hips and the legs never move, so the chair does not either."""
    k = p.k
    pose = {"at": (0.0, .452 + .096 * k * p.limb - p.joints["LeftUpperLeg"][1], -.055), "Hips": motion.euler(x=-5)}
    pose["Spine"] = motion.euler(x=4 + lean * .6 + .4 * breath)
    pose["Chest"] = motion.euler(x=2 + lean * .4 - .9 * breath)
    pose["Neck"] = motion.euler(x=-1 - lean * .4)
    pose["Head"] = motion.euler(x=-lean * .5 + .4 * breath, y=look)
    for side in ("Left", "Right"):
        motion.leg(p, pose, side, (side_of(side) * .078, .117 + p.joints["LeftFoot"][1], .372), out=1.0)
    return pose


def rolling(p, seconds, push, lean, reach_, more=0.0):
    """Once round for the wheels in every round of the movement. The hands hold the rims for the share `push` of the time,
    from the angle reach_[0] behind the top to reach_[1] before it, let go, and come back low."""
    n = int(round(seconds * motion.FPS))
    frames = []
    a0, a1 = reach_
    for i in range(n + 1):
        t = (i % n) / n if i < n else 0.0
        bend = math.sin(math.tau * (t - push * .25 + .02))
        pose = seated(p, 0, breath=0.0, lean=lean * (.55 + .45 * bend))
        for side in ("Left", "Right"):
            s = side_of(side)
            if t <= push:
                q, off, high = a0 + (a1 - a0) * t / push, 0.0, 0.0
            else:
                e = (t - push) / (1 - push)
                back = e * e * (3 - 2 * e)
                q = a1 + (a0 - a1) * back
                off, high = .035 * math.sin(math.pi * e), .055 * math.sin(math.pi * e) * (1 - 1.6 * math.sin(math.pi * e) * (e < .5))
            r = math.radians(q)
            at = (s * (RIM[0] + off), HUB[1] + (RIM[1] + high) * math.cos(r), HUB[2] + (RIM[1] + high) * math.sin(r))
            grab(p, pose, side, at, motion.turn("x", .42 * q - 6), (s * .30, .1, -1), OPEN)
        pose["roll"] = 360.0 * i / n
        frames.append(pose)
    return dict(frames=frames, loop=True, speed=round(math.tau * WHEEL / (n / motion.FPS), 2))


def on_wheels(p, sw):
    """Put the person in the chair, give the movements that go with it, and hang the wheels on the two bones of the toes."""
    k, two = p.k, ("Left", "Right")
    n = 120
    idle, sit, wave = [], [], []
    on_rim = lambda pose, side, q=6.0: grab(p, pose, side, (side_of(side) * RIM[0], HUB[1] + RIM[1] * math.cos(math.radians(q)), HUB[2] + RIM[1] * math.sin(math.radians(q))), motion.turn("x", -4), (side_of(side) * .30, .1, -1), OPEN)
    for i in range(n + 1):
        a = math.tau * i / n
        pose = seated(p, 0, look=7 * math.sin(a), breath=math.sin(2 * a))
        for side in two:
            on_rim(pose, side)
        idle.append(pose)
        pose = seated(p, 0, look=9 * math.sin(a), breath=math.sin(2 * a), lean=-3)
        for side in two:                                      # hands easy on the legs
            s = side_of(side)
            motion.reach(p, pose, side, (s * .118 * k, .452 + (.176 * p.limb + .034) * k, .165 * k), (s * .72, -.10, -.66), (s * -.10, -.16, 1.0), (0, -1, 0))
        sit.append(pose)
    for i in range(73):
        a = math.tau * i / 72
        beat = math.sin(3 * a)
        pose = seated(p, 0, look=-4)
        on_rim(pose, "Left")
        pose["RightShoulder"] = motion.euler(z=-9)
        pose["RightUpperArm"] = motion.times(motion.turn("y", 26), motion.turn("z", -40))
        pose["RightLowerArm"] = motion.turn("z", -84 + 16 * beat)
        along = m.sub(p.joints["RightHand"], p.joints["RightLowerArm"])
        pose["RightHand"] = motion.times(motion.turn("z", 8 * math.sin(3 * a - .7)), motion.about(along, 80))
        wave.append(pose)
    p.clips = dict(idle=dict(frames=idle, loop=True), walk=rolling(p, 1.34, .27, 9, (-34, 58)), run=rolling(p, .87, .36, 17, (-42, 74)),
                   sit=dict(frames=sit, loop=True, seat=.45), wave=dict(frames=wave, loop=True))
    still = {key: v for key, v in idle[0].items() if not any(w in key for w in ("Arm", "Hand", "Spine", "Chest", "Neck", "Head"))}
    was = motion.world(p.joints, still)
    chair = active_chair(sw)
    rot, shift = was["Hips"]
    for f in chair:
        f.pts = [motion.apply(motion.back(rot), m.sub(v, shift)) for v in f.pts]
    p.on("Hips", chair)
    for side in two:
        s = side_of(side)
        rot, shift = was[side + "Foot"]
        there = lambda v: motion.apply(motion.back(rot), m.sub(v, shift))
        hub = (s * HUB[0], HUB[1], HUB[2])
        g = wheel(s)
        for f in g:
            f.pts = [there(m.add(v, hub)) for v in f.pts]
        p.on(side + "Toes", g)
        p.joints[side + "Toes"] = there(hub)
        for f in {id(fr): fr for c in p.clips.values() for fr in c["frames"]}.values():
            f[side + "Toes"] = motion.times(motion.back(rot), motion.times(motion.turn("x", f.get("roll", 0.0)), rot))
    rebind(p, still)
    return p


def stiff_shoes(p):
    """The whole shoe follows the foot, none of it the toes."""
    for part, soft in p.soft.items():
        for key, follow in soft.items():
            for side in ("Left", "Right"):
                if side + "Toes" in follow:
                    soft[key] = {side + "Foot": 1.0}


def wheelchair_user():
    p = Person("people_wheelchair_user_a", height=1.72, wide=1.02, deep=1.0, shoulders=1.05, limb=1.0, skin="skin_dark")
    p.head(smile=1.2)
    cropped(p, thick=.010)
    beard(p, "black")
    p.legs("navy", low=.05, ease=.016)
    p.seat("navy", ease=.004, under=.89)
    p.shoes("sign_white", "orange")
    stiff_shoes(p)
    p.trunk("ochre", low=.89, high=1.43, ease=.017, bands={.89: "ochre", 1.35: neckline("sign_white", "ochre"), 1.385: front(20, "sign_white", "ochre")})
    soft_elbows(p)
    p.arms("ochre", to=.300, ease=.020, cuff="wood")
    collar(p, "ochre", r=.013)
    return on_wheels(p, "red")


# ---------------------------------------------------------------- on crutches
CRUTCH = .762                   # from the hand grip to the foot of the crutch, on a person of 1.70 m


def crutch(p, side, sw):
    """An elbow crutch in a closed hand: the grip, a cuff round the forearm, a tube to the ground. Gives back where its foot is."""
    s = side_of(side)
    d = m.norm((s * .045, -.970, -.235))
    top = (0, .010, -.064)
    at = lambda q: m.add(top, m.mul(d, q))
    g = m.tube((0, 0, -.066), (0, 0, .068), .0125, "black", segments=8)
    g += m.path_tube([at(.253), at(0), (s * .012, .110, -.066), (s * .022, .250, -.068)], .0115, "galv", sides=8)
    g += m.tube(at(.25), at(CRUTCH - .02), .0145, "charcoal", segments=8) + m.tube(at(CRUTCH - .045), at(CRUTCH), .0190, "rubber", segments=8, r1=.0225)
    arc = lambda r, turns: [(s * .032 + r * math.sin(math.radians(q)), r * math.cos(math.radians(q))) for q in turns]
    turns = [40 + 280 * i / 14 for i in range(15)]            # open in front
    cuff = m.new_part()
    line = arc(.0655, turns) + arc(.0595, turns[::-1])
    fs, n = [], len(line)
    for y0, y1, lift in ((.212, .262, .012),):
        low, high = [(x, y0, z) for x, z in line], [(x, y1 + lift * (z < 0), z) for x, z in line]
        fs += [m.Face([low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]], sw, 0.0, "main", True, cuff) for i in range(n)]
        for row, turned in ((low, True), (high, False)):
            for j in range(len(turns) - 1):
                a, b, c, e = row[j], row[j + 1], row[n - 2 - j], row[n - 1 - j]
                fs += [m.Face(q[::-1] if turned else q, sw, 0.0, "main", True, cuff) for q in ([a, b, c], [a, c, e])]
    held(p, side, g + m.outward(fs))
    foot = [m.Face([at(CRUTCH)] * 3, sw)]
    s_, q = side_of(side), math.radians(ARM)
    o, ex, ey = arm_at(p, side, *GRIP, 0), (math.cos(q), s_ * math.sin(q), 0), (-s_ * math.sin(q), math.cos(q), 0)
    v = foot[0].pts[0]
    return m.add(o, m.mul(m.add(m.mul(ex, v[0]), m.add(m.mul(ey, v[1]), (0, 0, v[2]))), p.k))


def plant(p, pose, side, foot, tip, elbow=None):
    """The arm and its crutch, stiff from the elbow down, put the foot of the crutch on `tip`."""
    s, q, j = side_of(side), math.radians(ARM), p.joints
    top, mid = j[side + "UpperArm"], j[side + "LowerArm"]
    moves = motion.world(j, pose)
    at, over = motion.place(moves, side + "Shoulder", top), moves[side + "Shoulder"][0]
    a, b = math.dist(top, mid), math.dist(mid, foot)
    line = m.sub(tip, at)
    d = min(m.length(line), (a + b) * .9995)
    line = m.norm(line)
    pole = elbow or (s * .35, 0, -1)
    aside = m.norm(m.sub(pole, m.mul(line, m.dot(pole, line))))
    along = (a * a + d * d - b * b) / (2 * d)
    bent = m.add(m.mul(line, along), m.mul(aside, math.sqrt(max(0.0, a * a - along * along))))
    upper = motion.times(motion._from_to(motion.apply(over, m.sub(mid, top)), bent), over)
    lower = frame((m.sub(foot, mid), (math.cos(q), s * math.sin(q), 0)), (m.sub(m.mul(line, d), bent), (1, 0, 0)))
    pose[side + "UpperArm"] = motion.times(motion.back(over), upper)
    pose[side + "LowerArm"] = motion.times(motion.back(upper), lower)
    pose[side + "Hand"] = motion.ONE


def on_crutches(p, sw):
    """Two crutches and the movements that go with them: the left crutch goes with the right foot, and the other way round."""
    k, two = p.k, ("Left", "Right")
    foot = {side: crutch(p, side, sw) for side in two}
    wide = lambda side, x=.285: side_of(side) * x * k
    slow = p.pace
    p.pace = .60
    p.clips["walk"] = motion.walk(p, 1.0)
    p.pace = .74
    p.clips["run"] = motion.walk(p, .82)
    p.pace = slow
    for name in ("walk", "run"):
        frames, seconds = p.clips[name]["frames"], (len(p.clips[name]["frames"]) - 1) / motion.FPS
        n, step, stance = len(frames) - 1, p.clips[name]["speed"] * seconds, .62
        for i, pose in enumerate(frames):
            for side in two:
                q = (i % n / n + (.5 if side == "Left" else 0) + .02) % 1.0
                z0, z1 = .075 * k + step * .30, .075 * k + step * (.30 - stance)
                if q <= stance:
                    tip = (wide(side), .003, z0 - step * q)
                else:
                    e = (q - stance) / (1 - stance)
                    tip = (wide(side) + side_of(side) * .02 * math.sin(math.pi * e), .003 + .055 * k * math.sin(math.pi * e), z1 + (z0 - z1) * e * e * (3 - 2 * e))
                plant(p, pose, side, foot[side], tip)
    for pose in p.clips["idle"]["frames"]:
        for side in two:
            plant(p, pose, side, foot[side], (wide(side), .003, .120 * k))
    for pose in p.clips["sit"]["frames"]:                     # the crutches stand before the seat, the hands stay on the grips
        for side in two:
            plant(p, pose, side, foot[side], (wide(side, .33), .003, .700 * k), (side_of(side) * .55, -.3, -1))
    frames = p.clips["wave"]["frames"]                        # a greeting: he leans on the left one and lifts the other
    for i, pose in enumerate(frames):
        a = math.tau * i / (len(frames) - 1)
        up = .5 - .5 * math.cos(a)
        up = min(1.0, up * 1.6)
        pose["RightShoulder"] = motion.ONE
        pose["Head"] = motion.euler(x=-3 + 5 * math.sin(3 * a) * up, z=3 * up, y=-5 * up)
        plant(p, pose, "Left", foot["Left"], (wide("Left"), .003, .120 * k))
        plant(p, pose, "Right", foot["Right"], (wide("Right") - .16 * up + .07 * up * math.sin(3 * a), .003 + .16 * up, (.120 + .36 * up) * k), (-.6, 0, -1))
    p.stand = p.clips["idle"]["frames"][0]
    return p


def locs(p, sw="black", low=.02, thick=.0135, seed=3):
    """Locs down to the collar, tied back from the face."""
    k = p.head_high / .255
    cropped(p, sw, thick=.016, brow=.73)
    for i in range(15):
        a = 74 + 212 * i / 14
        t0 = .60 if i % 2 else .50
        long = low + (.035 if i % 3 == 1 else -.02 if i % 3 == 2 else 0)
        rim = p.skull(a, .22, .034 * k)
        end = (rim[0] * 1.06, p.chin + (long - .02) * k * .8, rim[2] * 1.05 - .012 * k)
        p.on("Head", m.path_tube([p.skull(a, t0, .010 * k), p.skull(a, .36, .030 * k), rim, end], thick * k, sw, sides=6, up=(1, 0, 0)))


def crutches_user():
    p = Person("people_crutches_a", height=1.75, wide=.98, deep=.98, limb=.97, shoulders=1.04, skin="skin_deep")
    p.head(smile=1.4)
    locs(p)
    beard(p, "black")
    p.legs("blue", low=.05, ease=.017)
    p.seat("blue", ease=.004, under=.88)
    p.shoes("sign_white", "teal", high=.12)
    p.trunk("teal", low=.88, high=1.43, ease=.022, bands={.88: "navy", .91: "teal", 1.385: "sign_white"}, extra=(.91,))
    hands(p, Left=dict(r=.0125), Right=dict(r=.0125))
    p.arms("teal", to=.485, ease=.013, cuff="navy")
    return on_crutches(p, "charcoal")


# ---------------------------------------------------------------- with a white cane
def pointing(p, side):
    """A hand that holds a thin stick between the thumb and the first finger, which lies along it; the others are closed."""
    follow, big = {side + "Hand": 1.0}, 1.06
    at = lambda t: .505 + (t - .505) * big
    rows = ((.505, .024, .020, 0.0), (.528, .031, .019, -.001), (.556, .041, .0195, -.003), (.590, .043, .0185, -.006), (.606, .040, .014, -.008))
    p.loft([(p._arm_ring(side, at(t), z * big, x * big, 8, 2.5, bend), follow, None) for t, z, x, bend in rows], p.skin)
    for z, f in ((.0085, .0112), (-.0115, .0110), (-.0310, .0098)):
        rings = []
        for turn, thick in ((-38, .95), (12, 1.05), (62, 1.0), (112, .98), (165, .92), (212, .80), (228, .42)):
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            w = .009 + f * .92
            mid = (GRIP[0] + w * s, GRIP[1] + w * c)
            rings.append(([arm_at(p, side, mid[0] + s * f * thick * math.cos(q), mid[1] + c * f * thick * math.cos(q), z + f * thick * math.sin(q)) for q in (math.tau * i / 6 for i in range(6))], follow, None))
        p.loft(rings, p.skin)
    for line, sides in ((((.596, -.006, .031, .0105), (.630, -.004, .033, .0112), (.664, -.006, .033, .0106), (.690, -.010, .033, .0092), (.698, -.012, .033, .0045)), 6),
                        (((.534, -.006, .014, .013), (.560, -.022, .030, .0140), (.590, -.040, .034, .0120), (.616, -.043, .033, .0105), (.628, -.042, .033, .0045)), 7)):
        rings = []
        for i, (t, a, z, f) in enumerate(line):
            q0, q1 = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
            d = m.norm(m.sub(q1[:3], q0[:3]))
            u = m.norm(m.cross((0, .2, 1), d))
            v = m.cross(d, u)
            rings.append(([arm_at(p, side, *m.add((t, a, z), m.add(m.mul(u, f * math.cos(q)), m.mul(v, f * math.sin(q))))) for q in (math.tau * j / sides for j in range(sides))], follow, None))
        p.loft(rings, p.skin)


CANE = 1.10                     # from the hand to the tip


def with_cane(p, side="Left"):
    """The long white cane, held low in the middle, its tip going from side to side one step ahead."""
    s, k = side_of(side), p.k
    x, z = -side_of(side) * GRIP[1] - s * .021, .033
    x = s * (-.022 - GRIP[1])
    stick = lambda y0, y1, r, sw, r1=None: m.tube((x, y0, z), (x, y1, z), r, sw, segments=8, r1=r1)
    g = stick(.120, -.130, .0135, "black") + stick(-.120, -CANE + .030, .0085, "sign_white", .0070) + m.lathe([(0, .010), (.010, .008), (.0165, -.004), (.0165, -.018), (.009, -.029), (0, -.030)], 10, "charcoal", at=(x, -CANE + .030, z))
    for y in (-.36, -.59, -.82):                              # it folds up: three joints
        g += stick(y + .016, y - .016, .0112, "ash")
    held(p, side, g)
    p.nodes[p.name] = p.nodes[p.name]
    offset = (x, 0, z)

    def point(pose, hand, tip, elbow=None):
        """The hand at `hand`; the stick points at `tip`, as near as its length allows."""
        d = m.norm(m.sub(tip, hand))
        way = frame(((0, -1, 0), (1, 0, 0)), (d, (1, 0, 0)))
        grab(p, pose, side, m.sub(hand, m.mul(motion.apply(way, offset), k)), way, elbow or (s * .32, -.55, -.75))

    def down(hand, x1, y):
        """Where the tip is when it touches the ground at x1."""
        h = hand[1] - y
        return (x1, y, hand[2] + math.sqrt(max(.01, (CANE * k) ** 2 - h * h - (x1 - hand[0]) ** 2)))

    p.clips["run"] = motion.walk(p, .80)
    for name in ("idle", "walk", "run", "wave"):
        frames = p.clips[name]["frames"]
        n = len(frames) - 1
        for i, pose in enumerate(frames):
            a = math.tau * (i % n) / n
            if name in ("walk", "run"):                       # the tip is where the next foot will come down
                x1, y = -.235 * k * math.cos(a), .008 + .018 * abs(math.sin(a))
                hand = (s * .075 * k - .02 * math.cos(a), .925 * k + pose["at"][1], .335 * k)
            else:
                x1, y, hand = s * .030, .006, (s * .175 * k, .945 * k, .235 * k)
            point(pose, hand, down(hand, x1, y))
    for pose in p.clips["sit"]["frames"]:
        hand = (s * .165 * k, .735 * k, .270 * k)
        point(pose, hand, down(hand, s * .235, .006))
    p.stand = p.clips["idle"]["frames"][0]
    return p


def earrings(p, sw="lamp_amber"):
    k = p.head_high / .255
    for s in (1, -1):
        p.on("Head", m.blob(p.skull(s * 95, .335, .012 * k), (.0085 * k, .0105 * k, .0085 * k), sw, subdiv=1, smooth=True))


def cane_user():
    p = Person("people_cane_white_a", height=1.66, wide=.98, bust=.024, hips=1.05, limb=.96, shoulders=.95, skin="skin_warm")
    p.head(smile=1.1)
    cropped(p, "black", thick=.014, brow=.75)
    bun(p, "black", r=.044, t=.44)
    p.legs("cream", low=.05, ease=.018)
    p.seat("cream", ease=.004, under=.86)
    p.shoes("wood_dark", "black")
    p.trunk("jac_deep", low=.86, high=1.43, ease=.024, bands={.86: front(17, "sky", "jac_deep"), 1.35: neckline("skin_warm", "sky"), 1.385: "skin_warm"})
    p.hand = lambda side: pointing(p, side) if side == "Left" else Person.hand(p, side)
    soft_elbows(p)
    p.arms("jac_deep", to=.440, ease=.014)
    earrings(p)
    return with_cane(p)


# ---------------------------------------------------------------- with a running blade
def blade(p, side, sw):
    """A socket below the knee and a sprung foot of carbon: a flat strip, bent like a J."""
    s, k = side_of(side), p.k
    up, low, foot, toes = (side + b for b in ("UpperLeg", "LowerLeg", "Foot", "Toes"))
    rings = []
    for y, more, colour in ((.462, .006, "charcoal"), (.448, .013, "charcoal"), (.425, .014, sw), (.36, .012, sw), (.29, .004, sw), (.235, -.010, sw), (.205, -.026, sw)):
        x, z = p.leg_line(y, s)
        r = p.leg_thick(y) + more
        rings.append((p.flat_ring(y, r, r * 1.02, r * 1.05, x, z - .004, 2.1, 12), {low: 1.0} if y < .44 else {up: .2, low: .8}, colour))
    p.loft(rings, sw)
    x0 = p.leg_line(.2, s)[0]
    line = [(.365, -.070, .027, .010, 0), (.270, -.073, .028, .011, 0), (.205, -.083, .029, .012, 0), (.150, -.092, .030, .012, .35), (.100, -.088, .031, .012, .8), (.060, -.064, .032, .0115, 1), (.030, -.024, .033, .011, 1),
            (.0190, .004, .0335, .0105, 1), (.0135, .030, .034, .010, 1), (.0108, .055, .0345, .0095, 1), (.0100, .080, .035, .009, 1), (.0092, .102, .035, .0085, 1), (.0100, .125, .034, .008, 1), (.0135, .143, .032, .0075, 1), (.0190, .158, .029, .007, 1), (.030, .174, .018, .006, 1)]
    def strip(rows, sw, tone=0.0):
        rings = []
        for i, (y, z, w, h, f) in enumerate(rows):
            a, b = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
            d = m.norm((0, b[0] - a[0], b[1] - a[1]))
            n = (0, d[2], -d[1])
            q = max(0.0, min(1.0, (z - .085) / .04)) if f == 1 else 0.0
            follow = {key: v for key, v in ((low, 1 - f), (foot, f * (1 - q)), (toes, f * q)) if v > 0}
            pts = [(x0 + s * .10 * max(0.0, z) * .8 + a_ * w, y + n[1] * b_ * h, z + n[2] * b_ * h) for a_, b_ in ((-1, -.6), (-.8, -1), (.8, -1), (1, -.6), (1, .6), (.8, 1), (-.8, 1), (-1, .6))]
            rings.append(([m.mul(v, k) for v in pts], follow, None))
        p.loft(rings, sw)
    strip(line, "charcoal")
    for y in (.335, .285):                                    # two bolts hold the strip to the socket
        p.on(low, m.tube(m.mul((x0, y, -.060), k), m.mul((x0, y, -.0905), k), .0075 * k, "galv", segments=6))


def lands_flat(p, side):
    """A blade has no heel: the walk puts it down on its sole instead of on the heel."""
    own = dict(vars(motion))
    own["_table"] = lambda rows, at: min(0.0, motion._table(rows, at))
    flat = types.FunctionType(motion.walk.__code__, own, "walk", motion.walk.__defaults__)(p)["frames"]
    for pose, other in zip(p.clips["walk"]["frames"], flat):
        moves = motion.world(p.joints, other)
        ankle = motion.place(moves, side + "Foot", p.joints[side + "Foot"])
        ahead = motion.apply(moves[side + "Foot"][0], (0, 0, 1))
        toes = other[side + "Toes"]
        motion.leg(p, pose, side, ankle, math.degrees(math.atan2(ahead[1], ahead[2])))
        pose[side + "Toes"] = toes


def prosthetic_runner():
    p = Person("people_runner_prosthetic_a", height=1.70, wide=.93, deep=.93, bust=.016, limb=.95, shoulders=1.0, skin="skin_mid")
    p.head(smile=1.2)
    braids(p, "black")
    p.arms()
    one_side(p, "Left", lambda: p.legs(p.skin, low=.085, ease=0, bands={.085: "sign_white", .15: None}, high=.70))
    one_side(p, "Right", lambda: p.legs(p.skin, low=.420, ease=0, high=.70))
    p.legs("navy", low=.64, ease=.021, bands={.64: "sky", .665: "navy"})
    p.seat("navy", ease=.004, under=.86)
    one_side(p, "Left", lambda: p.shoes("orange", "sign_white", high=.095))
    blade(p, "Right", "orange")
    p.trunk("sky", low=.87, high=1.43, ease=.025, bands={.87: "sky", 1.10: "sign_white", 1.14: "sky", 1.35: neckline(p.skin, "sky"), 1.385: p.skin}, extra=(1.10, 1.14))
    lands_flat(p, "Right")
    return p


THINGS = {"people_wheelchair_user_a": wheelchair_user, "people_crutches_a": crutches_user, "people_cane_white_a": cane_user, "people_runner_prosthetic_a": prosthetic_runner}
