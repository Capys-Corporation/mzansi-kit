"""Nothing hangs in the air: every piece of a thing touches another piece, down to the ground."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import check  # noqa: E402


def box(x, y, z, w, h, d):
    """12 triangles round a middle."""
    c = [(x + sx * w / 2, y + sy * h / 2, z + sz * d / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    quads = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
    return np.array([[c[i] for i in t] for a, b, e, f in quads for t in ((a, b, e), (a, e, f))], float)


class Loose(unittest.TestCase):
    TABLE = box(0, .5, 0, 1, 1, 1)

    def found(self, *more):
        return check.check_loose(np.concatenate([self.TABLE, *more]))

    def test_one_solid_is_whole(self):
        self.assertEqual(self.found(), [])

    def test_a_cup_on_the_table(self):
        self.assertEqual(self.found(box(0, 1.1, 0, .2, .2, .2)), [])

    def test_a_cup_above_the_table(self):
        self.assertIn("loose", self.found(box(0, 1.15, 0, .2, .2, .2))[0])

    def test_a_ball_beside_it_on_the_ground(self):
        self.assertEqual(self.found(box(2, .1, 0, .2, .2, .2)), [])

    def test_a_pole_through_the_table(self):
        """No corner of either lies in the other's face: only their edges cross."""
        self.assertEqual(self.found(box(0, .5, 0, 3, .1, .1)), [])

    def test_a_lid_on_a_cup_that_floats(self):
        """Two pieces that hold each other but nothing else."""
        self.assertIn("2 pieces", self.found(box(0, 1.5, 0, .2, .2, .2), box(0, 1.62, 0, .3, .06, .3))[0])

    def test_a_pea_in_a_closed_box(self):
        self.assertEqual(self.found(box(0, .5, 0, .1, .1, .1)), [])


if __name__ == "__main__":
    unittest.main()
