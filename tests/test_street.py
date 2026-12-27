"""Things that repeat must meet: the power pole's lines and the bays of the rank shelter. And every
new thing with a front is turned round on purpose to show that the front mark catches it."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check  # noqa: E402
from test_check import model  # noqa: E402

NEW_GROUPS = ("street_", "sign_", "road_")


def ends(name, spacing):
    """The corners on the two ends of a thing that repeats every `spacing` metres along x."""
    _, tris = check.load_glb(model(name))
    pts = tris["pos"].reshape(-1, 3)
    out = []
    for side in (-1, 1):
        at = pts[np.abs(pts[:, 0] - side * spacing / 2) < 0.0005]
        out.append({tuple(int(v) for v in np.round(p[1:] * 500)) for p in at})       # to 2 mm
    return out, pts


class Repeats(unittest.TestCase):
    def assertMeets(self, name, spacing, at_least):
        (left, right), pts = ends(name, spacing)
        self.assertGreaterEqual(len(left), at_least)
        self.assertEqual(left, right)
        self.assertAlmostEqual(float(pts[:, 0].max() - pts[:, 0].min()), spacing, delta=0.001)

    def test_power_lines_join_every_12_m(self):
        self.assertMeets("street_pole_wood_a", 12.0, 24)          # eight lines of three corners

    def test_rank_shelter_bays_join_every_6_m(self):
        self.assertMeets("street_shelter_taxi_a", 6.0, 40)


class Fronts(unittest.TestCase):
    def test_turned_round_is_caught(self):
        names = [n for n, f in check.THINGS.items() if n.startswith(NEW_GROUPS) and f["front"] is not None]
        self.assertGreaterEqual(len(names), 17)
        for name in names:
            _, tris = check.load_glb(model(name))
            with self.subTest(name):
                self.assertEqual(check.check_front(name, tris["pos"], tris["uv"]), [])
                turned = tris["pos"] * (-1, 1, -1)
                self.assertTrue(check.check_front(name, turned, tris["uv"]))


if __name__ == "__main__":
    unittest.main()
