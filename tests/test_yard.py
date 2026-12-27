"""Signs, the speed hump and the boom, on the real exported files: arrows point the way we drive (keep left),
the stripes on the hump point in to the middle of the road, and the boom clears the hut on its way up.

Needs a finished build. Run: ./make.sh tests
"""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check  # noqa: E402
from test_check import model  # noqa: E402


def load(name):
    _, tris = check.load_glb(model(name))
    return tris["pos"], check.swatch_names(tris["uv"]), tris["node"]


class Signs(unittest.TestCase):
    def test_keep_left_points_down_and_to_the_readers_left(self):
        pos, sw, _ = load("sign_keep_left_a")
        blue = pos[sw == "blue"].reshape(-1, 3)
        centre = (blue.min(axis=0) + blue.max(axis=0)) / 2
        white = pos[sw == "sign_white"]
        arrow = white[np.linalg.norm(white[:, :, :2] - centre[:2], axis=2).max(axis=1) < 0.38]
        pts = np.unique(np.round(arrow.reshape(-1, 3)[:, :2] - centre[:2], 4), axis=0)
        # the point of an arrow is one corner, its tail is two; the reader's left is -x
        along = pts @ np.array([-1.0, -1.0]) / np.sqrt(2)
        self.assertEqual(int((along > along.max() - 0.01).sum()), 1)
        self.assertEqual(int((along < along.min() + 0.01).sum()), 2)

    def test_warning_pictures_stay_off_the_red_border(self):
        out = np.array([[0.0, -1.0], [np.sqrt(3) / 2, 0.5], [-np.sqrt(3) / 2, 0.5]])     # square to the three sides
        for name in ("sign_warn_people_a", "sign_warn_cattle_a", "sign_warn_hump_a"):
            with self.subTest(name):
                pos, sw, _ = load(name)
                reach = lambda colour: (pos[sw == colour].reshape(-1, 3)[:, :2] @ out.T).max(axis=0)
                self.assertGreater((reach("sign_white") - reach("black")).min(), 0.01)

    def test_direction_board_has_no_words(self):
        pos, sw, _ = load("sign_direction_blank_a")
        self.assertEqual(set(sw) - {"galv", "galv_dark", "concrete", "sign_white", "tank_green"}, set())
        middle = pos[sw == "sign_white"].mean(axis=1)
        inside = middle[(np.abs(middle[:, 0] - 0.3) < 1.2) & (np.abs(middle[:, 1] - 3.1) < 0.7)]
        self.assertGreater(len(inside), 0)             # right of the arrows there is only the line across
        self.assertLess(np.abs(inside[:, 1] - 3.10).max(), 0.03)


class Silos(unittest.TestCase):
    def test_the_feed_pipe_joins_the_two_tops(self):
        pos, sw, _ = load("farm_silo_a")
        red = pos[sw == "red"]
        high = red[(red[:, :, 1].min(axis=1) > 10) & (red[:, :, 0].min(axis=1) < 0) & (red[:, :, 0].max(axis=1) > 0)]
        self.assertGreater(len(high), 0, "no red pipe half way between the silos")
        tall, deep = np.ptp(high.reshape(-1, 3), axis=0)[1:]
        self.assertGreater(tall, 0.5)
        self.assertGreater(deep, 0.3)


class Row(unittest.TestCase):
    def test_shop_units_stand_side_by_side(self):
        pos, _, _ = load("shop_unit_shutter_a")
        x = pos.reshape(-1, 3)[:, 0]
        self.assertAlmostEqual(float(x.min()), -2.5, delta=0.0005)
        self.assertAlmostEqual(float(x.max()), 2.5, delta=0.0005)


class Corners(unittest.TestCase):
    def test_nothing_of_one_colour_lies_in_itself(self):
        """Kerbs that cross at a corner leave a black patch in drawn light: these two did."""
        for name in ("shop_cafe_corner_a", "shop_dealer_general_a"):
            with self.subTest(name):
                _, tris = check.load_glb(model(name))
                walls = np.isin(check.swatch_names(tris["uv"]), ("cream", "sign_white", "concrete"))
                found = check.flicker_places(tris["pos"][walls], tris["uv"][walls], same_colour=True)
                self.assertEqual([(a, at.round(2).tolist()) for a, _, at in found], [])


class Hump(unittest.TestCase):
    def test_arrow_stripes_point_in_to_the_middle_of_the_road(self):
        """Marking WM10: away from the hump's middle line a stripe runs outwards, 30 degrees, in both lanes."""
        pos, sw, _ = load("road_hump_a")
        up = pos[:, :, 1].min(axis=1) > -1
        up &= np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])[:, 1] > 1e-6
        middle = pos.mean(axis=1)
        along = (np.abs(middle[:, 2]) - np.abs(middle[:, 0]) / np.tan(np.radians(30)) - 0.10) % 1.2
        white = sw == "sign_white"
        self.assertGreater((white & (middle[:, 2] > 0)).sum(), 8)
        self.assertEqual((white & (middle[:, 2] > 0)).sum(), (white & (middle[:, 2] < 0)).sum())
        self.assertTrue(np.all(along[white & up] < 0.4 + 1e-3))
        self.assertTrue(np.all(up[white]))


class Boom(unittest.TestCase):
    def test_boom_clears_the_hut_all_the_way_up(self):
        pos, sw, node = load("street_guardhut_boom_a")
        boom = pos[node == "boom"].reshape(-1, 3)
        self.assertGreater(len(boom), 0)
        wall = pos[(node != "boom") & np.isin(sw, ("cream", "maroon"))].reshape(-1, 3)
        low, high = wall.min(axis=0), wall.max(axis=0)
        pin = pos[(node == "boom") & (sw == "galv_dark")].reshape(-1, 3)
        pin = (pin.min(axis=0) + pin.max(axis=0)) / 2
        for step in range(0, 86, 5):
            a = np.radians(step)
            x, y = boom[:, 0] - pin[0], boom[:, 1] - pin[1]
            at = np.stack([pin[0] + x * np.cos(a) - y * np.sin(a), pin[1] + x * np.sin(a) + y * np.cos(a), boom[:, 2]], 1)
            self.assertFalse(((at > low + 0.005) & (at < high - 0.005)).all(axis=1).any(), step)
            self.assertGreater(at[:, 1].min(), 0.10)


if __name__ == "__main__":
    unittest.main()
