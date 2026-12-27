"""The drawing maker on shapes that are awkward to cut."""
import os
import sys
import unittest

import shapely
from shapely.geometry import Polygon, box

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from kit import draw  # noqa: E402

# a piece of the shadow on the Cape Dutch farmhouse: a sliver folds onto itself in one point
FOLDED = Polygon([(4.7, 1.9), (4.7, 1.9664), (4.876, 1.9664), (4.874849, 1.942427), (4.874658, 1.942437), (4.876, 1.9664),
                  (4.880682, 2.05), (4.9424, 2.05), (4.9424, 1.9664), (5.05, 1.9664), (5.05, 1.9)])


class Draw(unittest.TestCase):
    def test_a_folded_shadow_is_mended_and_can_be_cut(self):
        self.assertFalse(FOLDED.is_valid)
        mended = draw._sound(FOLDED)
        self.assertTrue(mended.is_valid)
        self.assertAlmostEqual(mended.area, FOLDED.area, delta=1e-4)
        self.assertGreater(shapely.intersection(box(4.6, 1.8, 5.1, 2.0), mended, grid_size=draw.GRID).area, 0)

    def test_a_good_shape_is_left_alone(self):
        good = box(0, 0, 1, 1)
        self.assertIs(draw._sound(good), good)


if __name__ == "__main__":
    unittest.main()
