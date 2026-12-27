"""People: break the skeleton and the movements on purpose, and prove that nobody slides while walking."""
import json
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check  # noqa: E402
import test_check  # noqa: E402
from kit import glb  # noqa: E402

PEOPLE = [n for n, f in check.THINGS.items() if f["kind"] == "person"]
ONE = "people_taxi_driver_a"


class BrokenPeople(test_check.Broken):
    # only the helpers of the parent are wanted here, not its tests again
    for _name in [n for n in dir(test_check.Broken) if n.startswith("test_")]:
        locals()[_name] = None
    del _name

    def key(self, doc, blob, clip, bone, path):
        """The values of one bone in one movement, open for writing."""
        data = next(a for a in doc["animations"] if a["name"] == clip)
        channel = next(c for c in data["channels"] if c["target"]["path"] == path
                       and doc["nodes"][c["target"]["node"]]["name"] == bone)
        return glb.view(doc, blob, data["samplers"][channel["sampler"]]["output"])

    def test_unchanged_person_passes(self):
        self.assertEqual(self.broken(lambda *a: None, ONE), [])

    def test_missing_movement(self):
        def change(doc, blob, prims):
            doc["animations"] = [a for a in doc["animations"] if a["name"] != "sit"]
        self.assertCaught(self.broken(change, ONE), "movements are")

    def test_loop_that_jumps(self):
        def change(doc, blob, prims):
            turn = self.key(doc, blob, "idle", "Chest", "rotation")
            turn[-1] = (0.26, 0.0, 0.0, 0.966)
        self.assertCaught(self.broken(change, ONE), "does not end where it starts")

    def test_feet_in_the_ground(self):
        def change(doc, blob, prims):
            self.key(doc, blob, "walk", "Hips", "translation")[:, 1] -= 0.05
        self.assertCaught(self.broken(change, ONE), "into the ground")

    def test_floating(self):
        def change(doc, blob, prims):
            self.key(doc, blob, "wave", "Hips", "translation")[:, 1] += 0.05
        self.assertCaught(self.broken(change, ONE), "floats")

    def test_corner_without_a_bone(self):
        def change(doc, blob, prims):
            glb.view(doc, blob, prims[0]["attributes"]["WEIGHTS_0"])[5] = 0
        self.assertCaught(self.broken(change, ONE), "not held by the skeleton")

    def test_bone_with_another_name(self):
        def change(doc, blob, prims):
            next(n for n in doc["nodes"] if n["name"] == "LeftHand")["name"] = "Hand.L"
        self.assertCaught(self.broken(change, ONE), "names")

    def test_facing_backwards(self):
        def change(doc, blob, prims):
            root = next(n for n in doc["nodes"] if n["name"] == ONE)
            root["rotation"] = [0.0, 1.0, 0.0, 0.0]
        self.assertCaught(self.broken(change, ONE), "front")


class Walking(unittest.TestCase):
    def test_the_standing_foot_goes_back_at_the_stated_speed(self):
        with open(os.path.join(test_check.OUT, "stats.json")) as handle:
            stats = json.load(handle)
        for name in PEOPLE:
            with self.subTest(name):
                doc, blob = glb.read(test_check.model(name))
                clip = next(a for a in doc["animations"] if a["name"] == "walk")
                said = stats[name]["clips"]["walk"]
                steps = int(round(said["seconds"] * 30))
                shapes = [glb.triangles(doc, blob, glb.moved(doc, blob, clip, i / steps))[0].reshape(-1, 3)
                          for i in range(steps + 1)]
                speeds = []
                for a, b in zip(shapes, shapes[1:]):
                    down = (a[:, 1] < 0.008) & (b[:, 1] < 0.008)
                    self.assertTrue(down.any(), "both feet in the air")
                    speeds.append(-float(np.median(b[down, 2] - a[down, 2])) * 30)
                self.assertAlmostEqual(float(np.median(speeds)), said["speed"], delta=0.12 * said["speed"])
                self.assertLess(max(abs(s - said["speed"]) for s in speeds), 0.45 * said["speed"], speeds)


if __name__ == "__main__":
    unittest.main()
