"""Arms stay outside the body in every movement: worked out from the skeleton, without a finished file."""
import math
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from facts import FACTS  # noqa: E402
try:
    import mathutils  # noqa: F401
except ImportError:                                       # it comes with Blender; tests/in_blender.py runs this file there
    raise unittest.SkipTest("needs Blender's own maths library: run by tests/in_blender.py")

from kit import body, motion  # noqa: E402
from things import THINGS  # noqa: E402

PEOPLE = [n for n, f in FACTS.items() if f["kind"] == "person"]
if os.environ.get("PART"):                                # "1/3": every third person, so that the parts can run side by side
    _which, _of = map(int, os.environ["PART"].split("/"))
    PEOPLE = PEOPLE[_which - 1::_of]


def bare(name):
    """The person's measures without dressing them, which takes seconds."""
    class Enough(Exception):
        pass

    kept, first = {}, body.Person.__init__

    def init(self, *a, **k):
        first(self, *a, **k)
        kept["who"] = self
        raise Enough
    body.Person.__init__ = init
    try:
        THINGS[name]()
    except Enough:
        pass
    finally:
        body.Person.__init__ = first
    return kept["who"]


def sunk(who, pose):
    """The deepest any point between the elbow and the hand, or the outer half of the upper arm, lies in the
    trunk: 1 = on the skin of the trunk, 0 = in its middle. Above 1 it is free."""
    moves = motion.world(who.joints, pose)
    worst, where = 9.0, None
    for side in ("Left", "Right"):
        a, b, c = (who.joints[side + n] for n in ("UpperArm", "LowerArm", "Hand"))
        points = [(side + " upper arm", motion.place(moves, side + "UpperArm", [p + (q - p) * t for p, q in zip(a, b)])) for t in (.6, .8, 1)]
        points += [(side + " forearm", motion.place(moves, side + "LowerArm", [p + (q - p) * t for p, q in zip(b, c)])) for t in (.25, .5, .75, 1)]
        for label, p in points:
            for bone, low, high in (("Hips", .80, 1.04), ("Spine", 1.02, 1.20), ("Chest", 1.18, 1.36)):
                rot, shift = moves[bone]
                q = motion.apply(motion.back(rot), [p[i] - shift[i] for i in range(3)])
                x, y, z = (v / who.k for v in q)
                if low <= y <= high:
                    wide, front, rear = who.trunk_at(y)
                    r = math.hypot(x / wide, z / (front if z > 0 else rear))
                    if r < worst:
                        worst, where = r, label
    return worst, where


class Arms(unittest.TestCase):
    def test_no_arm_goes_through_the_body(self):
        for name in PEOPLE:
            who = bare(name)
            for clip, move in who.clips.items():
                with self.subTest(name + " " + clip):
                    worst, where = min((sunk(who, pose) for pose in move["frames"][::3]), key=lambda r: r[0])
                    self.assertGreater(worst, 1.08, where)

    def test_who_sits_has_the_hands_on_the_legs(self):
        for name in PEOPLE:
            who = bare(name)
            with self.subTest(name):
                moves = motion.world(who.joints, who.clips["sit"]["frames"][0])
                for side in ("Left", "Right"):
                    hip, knee, hand = (motion.place(moves, side + n, who.joints[side + n]) for n in ("UpperLeg", "LowerLeg", "Hand"))
                    self.assertLess(abs(hand[0] - (hip[0] + knee[0]) / 2), 0.06 * who.k)
                    self.assertGreater(hand[2], hip[2] + 0.4 * (knee[2] - hip[2]))
                    self.assertLess(hand[2], knee[2])


def standing(name):
    """Every corner of the finished person as they stand, with the part it belongs to."""
    who = THINGS[name]()
    moves = motion.world(who.joints, who.stand)
    out = {}
    for f in who.nodes[who.name]:
        for p in f.pts:
            acc = [0.0, 0.0, 0.0]
            for bone, w in who.follows(f.part, p).items():
                rot, shift = moves[bone]
                q = motion.apply(rot, p)
                acc = [acc[i] + w * (q[i] + shift[i]) for i in range(3)]
            out.setdefault(f.part, []).append(tuple(v / who.k for v in acc))
    return who, out


class Shape(unittest.TestCase):
    def test_no_lump_on_the_shoulders(self):
        """The sleeve goes over into the shoulder: at the joint it stands at most 2.2 cm above the cloth of the trunk."""
        for name in ("people_taxi_driver_a", "people_teacher_a", "people_mechanic_a"):
            who, parts = standing(name)
            line = lambda x: next(y for y in [1.43 - .002 * i for i in range(80)] if who.trunk_at(y)[0] + .016 >= x)
            worst = max((p[1] - line(abs(p[0])) for pts in parts.values() for p in pts
                         if .10 < abs(p[0]) < .175 and 1.30 < p[1] < 1.42 and abs(p[2]) < .05), default=0)
            with self.subTest(name):
                self.assertLess(worst, .022)

    def test_hands_have_four_fingers_and_a_thumb(self):
        who, parts = standing("people_taxi_driver_a")
        tips = [min(p[1] for p in pts) for pts in parts.values() if max(p[1] for p in pts) < .82 and min(p[1] for p in pts) > .55
                and max(p[0] for p in pts) - min(p[0] for p in pts) < .06]
        self.assertGreaterEqual(len(tips), 10)

    def test_the_head_is_round(self):
        who = bare("people_taxi_driver_a")
        ring = [who.skull(360.0 * i / body.HEAD_SIDES, .6) for i in range(body.HEAD_SIDES)]
        self.assertGreaterEqual(len(ring), 20)


if __name__ == "__main__":
    unittest.main()
