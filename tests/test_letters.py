"""Words painted on vehicles and signs, with the whole pack loaded: groups that add letters may not get in each other's way."""
import unittest

try:
    import mathutils  # noqa: F401
except ImportError:                                       # it comes with Blender; tests/in_blender.py runs this file there
    raise unittest.SkipTest("needs Blender's own maths library: run by tests/in_blender.py")

import things  # noqa: F401  (loads every group)
from things import veh


class Letters(unittest.TestCase):
    def test_words_on_vehicles_and_signs(self):
        for word in ("AMBULANCE", "TAXI"):
            self.assertEqual(len(veh.lettering(word, 0, 0, 1, "red")), len(word))
