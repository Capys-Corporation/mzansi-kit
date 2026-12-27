"""The skeleton and its movements, worked out in plain Python.

A pose is {bone: 3 x 3 turn} plus "at": how far the hips moved. Turns are about
the model's own axes at the bone's joint, on top of the parent's turn. The bone
names are the ones game engines look for in a human skeleton.
"""
import math

PARENT = {"Hips": None, "Spine": "Hips", "Chest": "Spine", "Neck": "Chest", "Head": "Neck"}
for _s in ("Left", "Right"):
    PARENT.update({_s + "Shoulder": "Chest", _s + "UpperArm": _s + "Shoulder", _s + "LowerArm": _s + "UpperArm",
                   _s + "Hand": _s + "LowerArm", _s + "UpperLeg": "Hips", _s + "LowerLeg": _s + "UpperLeg",
                   _s + "Foot": _s + "LowerLeg", _s + "Toes": _s + "Foot"})
BONES = list(PARENT)
FPS = 30
ONE = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def turn(axis, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    if axis == "x":
        return ((1, 0, 0), (0, c, -s), (0, s, c))
    if axis == "y":
        return ((c, 0, s), (0, 1, 0), (-s, 0, c))
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def times(a, b):
    return tuple(tuple(sum(a[i][q] * b[q][j] for q in range(3)) for j in range(3)) for i in range(3))


def back(a):
    return tuple(tuple(a[j][i] for j in range(3)) for i in range(3))


def apply(a, p):
    return tuple(a[i][0] * p[0] + a[i][1] * p[1] + a[i][2] * p[2] for i in range(3))


def euler(x=0.0, y=0.0, z=0.0):
    """First about x, then z, then y."""
    return times(turn("y", y), times(turn("z", z), turn("x", x)))


def world(joints, pose):
    """{bone: (turn, shift)}: a point p of the body as built goes to turn * p + shift."""
    out = {}
    for bone in BONES:
        r, j = pose.get(bone, ONE), joints[bone]
        moved = apply(r, j)
        local = tuple(j[i] - moved[i] for i in range(3))
        up = PARENT[bone]
        if up is None:
            at = pose.get("at", (0.0, 0.0, 0.0))
            out[bone] = (r, tuple(local[i] + at[i] for i in range(3)))
        else:
            pr, ps = out[up]
            rot = times(pr, r)
            sh = apply(pr, local)
            out[bone] = (rot, tuple(sh[i] + ps[i] for i in range(3)))
    return out


def place(moves, bone, p):
    r, s = moves[bone]
    q = apply(r, p)
    return tuple(q[i] + s[i] for i in range(3))


def leg(who, pose, side, ankle, pitch=0.0, toes=0.0, out=0.0):
    """Bend hip and knee so that the ankle lands on `ankle` (world), the foot pitched toe-up by `pitch`."""
    j = who.joints
    hip, knee, foot = (j[side + b] for b in ("UpperLeg", "LowerLeg", "Foot"))
    moves = world(j, pose)
    rot, shift = moves["Hips"]
    target = apply(back(rot), tuple(ankle[i] - shift[i] for i in range(3)))       # as the hips see it
    a = math.hypot(knee[1] - hip[1], knee[2] - hip[2])
    b = math.hypot(foot[1] - knee[1], foot[2] - knee[2])
    ty, tz = target[1] - hip[1], target[2] - hip[2]
    d = min(math.hypot(ty, tz), (a + b) * 0.9995)
    aim = math.atan2(tz, -ty)                                   # forward positive
    bend = math.acos(max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d))))
    thigh = aim + bend
    ky, kz = -a * math.cos(thigh), a * math.sin(thigh)
    dy, dz = -d * math.cos(aim) - ky, d * math.sin(aim) - kz
    shin = math.atan2(dz, -dy)
    rest_thigh = math.atan2(knee[2] - hip[2], hip[1] - knee[1])
    rest_shin = math.atan2(foot[2] - knee[2], knee[1] - foot[1])
    t = math.degrees(thigh - rest_thigh)
    q = math.degrees(shin - rest_shin)
    s = 1 if side == "Left" else -1
    pose[side + "UpperLeg"] = times(turn("z", s * out), turn("x", -t))
    pose[side + "LowerLeg"] = turn("x", t - q)
    now = world(j, pose)[side + "LowerLeg"][0]
    pose[side + "Foot"] = times(back(now), turn("x", -pitch))
    pose[side + "Toes"] = turn("x", -toes)
    return pose


def arm(pose, side, down=30.0, swing=0.0, elbow=12.0, twist=0.0, wrist=0.0, out=0.0):
    """down: how far the arm drops from the way it was built; swing: forward; elbow: bend."""
    s = 1 if side == "Left" else -1
    pose[side + "UpperArm"] = times(turn("x", -swing), times(turn("y", s * -twist), turn("z", -s * down)))
    lower = turn("x", -elbow)
    pose[side + "LowerArm"] = times(turn("z", -s * out), lower)
    pose[side + "Hand"] = turn("x", -wrist)
    return pose


def _smooth(s):
    return s * s * (3 - 2 * s)


def _table(rows, t):
    for (t0, a), (t1, b) in zip(rows, rows[1:]):
        if t <= t1:
            return a + (b - a) * _smooth((t - t0) / (t1 - t0))
    return rows[-1][1]


def about(axis, degrees):
    """A turn about any axis."""
    n = math.sqrt(sum(c * c for c in axis))
    x, y, z = (c / n for c in axis)
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    q = 1 - c
    return ((c + x * x * q, x * y * q - z * s, x * z * q + y * s), (y * x * q + z * s, c + y * y * q, y * z * q - x * s),
            (z * x * q - y * s, z * y * q + x * s, c + z * z * q))


def _reach(who):
    j = who.joints
    a, b, c = j["LeftUpperLeg"], j["LeftLowerLeg"], j["LeftFoot"]
    return math.dist(a, b) + math.dist(b, c)


def _hip_drop(who, feet, slack=0.997):
    """How far the hips sink in every frame so that both feet can reach where they must. feet: one list of
    (left ankle, right ankle) for each frame; None where a foot is in the air."""
    full = _reach(who) * slack
    hip = who.joints["LeftUpperLeg"][1]
    n = len(feet)
    can = []
    for pair in feet:
        room = [at[1] + math.sqrt(max(1e-6, full * full - at[2] * at[2])) - hip for at in pair if at]
        can.append(min(room + [0.0]))
    low = [min(can[(i + d) % n] for d in range(-2, 3)) for i in range(n)]
    soft = [1, 4, 6, 4, 1]
    return [sum(w * low[(i + d - 2) % n] for d, w in enumerate(soft)) / 16 for i in range(n)]


def _stand_foot(who, side):
    return who.joints[side + "Foot"]


def idle(who, seconds=4.0):
    """Breathing, and the weight going slowly from one leg to the other."""
    n = int(seconds * FPS)
    frames = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        k = who.k
        sway, breath = math.sin(a), math.sin(2 * a)
        pose = {"at": (0.012 * k * sway, (-0.002 + 0.001 * breath) * k, 0.0)}
        pose["Hips"] = euler(z=1.0 * sway)
        pose["Spine"] = euler(x=0.4 * breath, z=-1.4 * sway)
        pose["Chest"] = euler(x=-0.9 * breath, z=-0.4 * sway)
        pose["Head"] = euler(x=0.5 * breath, y=4.0 * math.sin(a + 0.8), z=0.6 * sway)
        for side in ("Left", "Right"):
            foot = _stand_foot(who, side)
            leg(who, pose, side, foot)
            s = 1 if side == "Left" else -1
            arm(pose, side, down=who_down(who), swing=2.0 + 1.0 * breath, elbow=14 + 1.5 * breath, wrist=2)
            pose[side + "Shoulder"] = euler(z=s * (0.6 * breath))
        frames.append(pose)
    return dict(frames=frames, loop=True)


def who_down(who):
    """Arms hang free of the hips: a broad person holds them a little further out."""
    return 29.0 - 34.0 * max(0.0, max(who.wide, who.hips) - 1.0)


def _roll(who, x, z, pitch):
    """Where the ankle is when a foot that would stand flat at z rolls over its heel (toe-up) or over the ball."""
    ankle, ball = who.joints["LeftFoot"], who.joints["LeftToes"]
    arm = (0.0, -ankle[1], -0.066 * who.k) if pitch > 0 else (0.0, ball[1] - ankle[1], ball[2] - ankle[2])
    off = apply(turn("x", -pitch), arm)
    return (x, ankle[1] + arm[1] - off[1], z + arm[2] - off[2])


def walk(who, seconds=1.0):
    """The foot on the ground goes back at an even speed, so a figure moved forward at that speed
    (`speed`, in metres a second) does not slide."""
    k = who.k
    seconds /= who.pace ** 0.5
    n = int(round(seconds * FPS / 2)) * 2
    step = 1.12 * k * who.pace ** 0.5                     # metres in one whole cycle
    stance = 0.60

    def foot(phase, side):
        x = who.joints[side + "Foot"][0] * 0.72
        rest_z = who.joints[side + "Foot"][2] + 0.012 * k

        def grounded(p):
            z = rest_z + step * (0.31 - p)
            pitch = _table([(0, 20), (0.10, 0), (0.34, 0), (stance, -46)], p)
            return _roll(who, x, z, pitch), pitch

        if phase <= stance:
            at, pitch = grounded(phase)
            toes = max(0.0, -pitch)
            return at, pitch, toes
        s = (phase - stance) / (1 - stance)
        (a, pa), (b, pb) = grounded(stance), grounded(0.0)
        # leaves and lands at the speed of the ground, so nothing jerks
        e = _smooth(s) * 1.0
        z = a[2] + (b[2] - a[2]) * e
        y = a[1] + (b[1] - a[1]) * e + 0.030 * k * math.sin(math.pi * s) + 0.012 * k * math.sin(math.pi * s) ** 2
        pitch = _table([(0, pa), (0.55, 4), (1, pb)], s)
        toes = max(0.0, -pa) * max(0.0, 1 - s / 0.4)
        return (x, y, z), pitch, toes

    frames = []
    drop = _hip_drop(who, [[foot(q, s)[0] if q <= stance + .02 or q > .97 else None
                            for s, q in (("Left", i / n), ("Right", (i / n + 0.5) % 1.0))] for i in range(n)])
    for i in range(n + 1):
        p = (i % n) / n
        a = 2 * math.pi * p
        pose = {"at": (0.014 * k * math.sin(a), drop[i % n], 0.0)}
        yaw = 6.0 * math.cos(a)                             # the left hip is ahead when the left heel lands
        pose["Hips"] = euler(x=2.0, y=-yaw, z=2.2 * math.sin(a))
        pose["Spine"] = euler(y=yaw * 0.9, z=-2.0 * math.sin(a))
        pose["Chest"] = euler(x=1.0, y=yaw * 0.9, z=-0.8 * math.sin(a))
        pose["Neck"] = euler(x=-1.0, y=-yaw * 0.4)
        pose["Head"] = euler(x=-2.0, y=-yaw * 0.4)
        for side, q in (("Left", p), ("Right", (p + 0.5) % 1.0)):
            at, pitch, toes = foot(q, side)
            leg(who, pose, side, at, pitch, toes)
            swing = -20.0 * who.pace * math.cos(2 * math.pi * q - 0.25)
            arm(pose, side, down=who_down(who) + 1, swing=swing + 2, elbow=20 + 0.45 * max(0, swing + 14), wrist=3)
        frames.append(pose)
    return dict(frames=frames, loop=True, speed=round(step / (n / FPS), 2))


def run(who, seconds=0.66):
    """A jog: a moment in the air between the steps."""
    k = who.k
    n = int(round(seconds * FPS / 2)) * 2
    step = 1.75 * k
    stance = 0.36

    def foot(phase, side):
        x = who.joints[side + "Foot"][0] * 0.55
        rest_z = who.joints[side + "Foot"][2]

        def grounded(p):
            z = rest_z + step * (0.17 - p)
            pitch = _table([(0, 6), (0.08, 0), (0.18, 0), (stance, -44)], p)
            return _roll(who, x, z, pitch), pitch

        if phase <= stance:
            at, pitch = grounded(phase)
            return at, pitch, max(0.0, -pitch)
        s = (phase - stance) / (1 - stance)
        (a, pa), (b, pb) = grounded(stance), grounded(0.0)
        e = _smooth(s)
        z = a[2] + (b[2] - a[2]) * e
        y = a[1] + (b[1] - a[1]) * e + 0.26 * k * math.sin(math.pi * min(1.0, s * 1.02)) ** 1.5 * (1 - 0.35 * s)
        return (x, y, z), _table([(0, pa), (0.35, -58), (0.75, 8), (1, pb)], s), max(0.0, -pa) * max(0.0, 1 - s / 0.3)

    frames = []
    for i in range(n + 1):
        p = (i % n) / n
        a = 2 * math.pi * p
        pose = {"at": (0.0, (-0.045 - 0.035 * math.cos(2 * (a - 0.9))) * k, 0.0)}
        yaw = 9.0 * math.cos(a)
        pose["Hips"] = euler(x=9.0, y=-yaw, z=2.0 * math.sin(a))
        pose["Spine"] = euler(x=3.0, y=yaw * 1.0, z=-1.6 * math.sin(a))
        pose["Chest"] = euler(x=2.0, y=yaw * 1.1)
        pose["Neck"] = euler(x=-5.0, y=-yaw * 0.5)
        pose["Head"] = euler(x=-5.0, y=-yaw * 0.5)
        for side, q in (("Left", p), ("Right", (p + 0.5) % 1.0)):
            at, pitch, toes = foot(q, side)
            leg(who, pose, side, at, pitch, toes)
            swing = -38.0 * math.cos(2 * math.pi * q - 0.2)
            arm(pose, side, down=who_down(who) - 2, swing=swing - 6, elbow=78 + 0.25 * swing, wrist=0, out=8)
        frames.append(pose)
    return dict(frames=frames, loop=True, speed=round(step / (n / FPS), 2))


def seat_height(who):
    """A kitchen chair for a grown person, a school chair for a child."""
    return 0.45 if who.height > 1.5 else 0.36


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _from_to(a, b):
    """The shortest turn that takes direction a to direction b."""
    a, b = _unit(a), _unit(b)
    axis = _cross(a, b)
    if _dot(axis, axis) < 1e-12:
        return ONE
    return about(axis, math.degrees(math.acos(max(-1.0, min(1.0, _dot(a, b))))))


def reach(who, pose, side, wrist, elbow, fingers, palm):
    """Lay a hand somewhere. wrist: where it goes; elbow: the way the elbow points; fingers and palm: the way
    these two look (all in the world). Half of the hand's twist is taken by the forearm, as in a real arm."""
    j, s = who.joints, 1 if side == "Left" else -1
    top, mid, end = (j[side + n] for n in ("UpperArm", "LowerArm", "Hand"))
    moves = world(j, pose)
    at, over = place(moves, side + "Shoulder", top), moves[side + "Shoulder"][0]
    a, b = math.dist(top, mid), math.dist(mid, end)
    line = [w - p for w, p in zip(wrist, at)]
    d = min(math.sqrt(_dot(line, line)), (a + b) * 0.999)
    line = _unit(line)
    aside = _unit([e - _dot(elbow, line) * q for e, q in zip(elbow, line)])
    along = (a * a + d * d - b * b) / (2 * d)
    off = math.sqrt(max(0.0, a * a - along * along))
    bent = [line[i] * along + aside[i] * off for i in range(3)]
    upper = times(_from_to(apply(over, [q - p for p, q in zip(top, mid)]), bent), over)
    arm_way = [q - p for p, q in zip(mid, end)]
    lower = times(_from_to(apply(upper, arm_way), [line[i] * d - bent[i] for i in range(3)]), upper)
    # the hand as built: fingers along the arm, palm to the body, thumb to the front
    f0 = _unit(arm_way)
    p0 = _unit(_cross((0, 0, s), f0))
    p0 = p0 if p0[0] * s < 0 else tuple(-c for c in p0)
    f1 = _unit(fingers)
    p1 = _unit([c - _dot(palm, f1) * q for c, q in zip(palm, f1)])
    rest, want = (f0, p0, _cross(f0, p0)), (f1, p1, _cross(f1, p1))
    hand = tuple(tuple(sum(want[q][i] * rest[q][k] for q in range(3)) for k in range(3)) for i in range(3))
    inside = times(back(lower), hand)
    turned = apply(inside, p0)
    twist = math.degrees(math.atan2(_dot(_cross(p0, turned), f0), _dot(p0, turned)))
    lower = times(lower, about(f0, twist / 2))
    pose[side + "UpperArm"] = times(back(over), upper)
    pose[side + "LowerArm"] = times(back(upper), lower)
    pose[side + "Hand"] = times(back(lower), hand)
    return pose


def sit(who, seconds=4.0):
    """On a seat: the hips stay above the origin, the feet stand in front."""
    k = who.k
    n = int(seconds * FPS)
    seat = seat_height(who)
    hip = who.joints["LeftUpperLeg"][1]
    drop = seat + 0.098 * k * who.limb - hip
    thigh = who.joints["LeftUpperLeg"][1] - who.joints["LeftLowerLeg"][1]
    frames = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        breath = math.sin(2 * a)
        pose = {"at": (0.0, drop, 0.0), "Hips": euler(x=-4)}
        pose["Spine"] = euler(x=3 + 0.5 * breath)
        pose["Chest"] = euler(x=2 - 0.9 * breath)
        pose["Neck"] = euler(x=-1)
        pose["Head"] = euler(x=0.5 * breath, y=7 * math.sin(a), z=1.0 * math.sin(a))
        for side in ("Left", "Right"):
            foot = _stand_foot(who, side)
            leg(who, pose, side, (foot[0] * 1.12, foot[1], thigh * 0.99), out=1.0)
        for side in ("Left", "Right"):                       # elbows at the sides, palms down on the legs
            w = 1 if side == "Left" else -1
            wrist = (w * 0.118 * k * max(1.0, who.hips), seat + (0.176 * who.limb + 0.036 + who.lap) * k, 0.235 * k)
            reach(who, pose, side, wrist, (w * 0.72, -0.10, -0.66), (w * -0.10, -0.20, 1.0), (0, -1, 0))
        frames.append(pose)
    return dict(frames=frames, loop=True, seat=seat)


def wave(who, seconds=2.4):
    """Right hand up, side to side; the other arm and the body stay easy."""
    n = int(seconds * FPS)
    frames = []
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * t
        beat = math.sin(3 * a)
        k = who.k
        pose = {"at": (0.010 * k, (-0.002 + 0.001 * math.sin(a)) * k, 0.0), "Hips": euler(z=0.8)}
        pose["Spine"] = euler(z=-1.0 + 0.6 * beat)
        pose["Chest"] = euler(z=-1.5)
        pose["Head"] = euler(x=-1.5, z=2.5 + 1.0 * beat, y=-4)
        for side in ("Left", "Right"):
            leg(who, pose, side, _stand_foot(who, side))
        arm(pose, "Left", down=who_down(who), swing=2, elbow=14, wrist=2)
        pose["RightShoulder"] = euler(z=-9)
        # as built the arm hangs 38 degrees out; -36 more brings it to 74, then the forearm goes up
        pose["RightUpperArm"] = times(turn("y", 26), turn("z", -40))
        pose["RightLowerArm"] = turn("z", -84 + 16 * beat)
        along = tuple(b - c for b, c in zip(who.joints["RightHand"], who.joints["RightLowerArm"]))
        pose["RightHand"] = times(turn("z", 8 * math.sin(3 * a - 0.7)), about(along, 80))
        frames.append(pose)
    return dict(frames=frames, loop=True)


CLIPS = {"idle": idle, "walk": walk, "run": run, "sit": sit, "wave": wave}


def clips(who):
    return {name: make(who) for name, make in CLIPS.items()}
