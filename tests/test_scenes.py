"""The pictures of the guide, checked on paper: every thing in a scene exists, traffic keeps left as it does in South
Africa, and a boat lies in the water, not on it. Needs neither Blender nor a build."""
import ast
import math
import os
import sys
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from facts import FACTS  # noqa: E402

BLOCKS = 1.54                  # the tops of the blocks that hold the fishing boat up on land, above its lowest point


def scenes(path=os.path.join(ROOT, "scenes.py")):
    """SCENES from scenes.py, read without Blender and without drawing anything."""
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    tree.body = [n for n in tree.body if not isinstance(n, ast.Expr) or isinstance(n.value, ast.Constant)]      # not main()
    kept = {n: sys.modules.get(n) for n in ("bpy", "preview")}
    sys.modules.update({n: types.ModuleType(n) for n in kept})
    try:
        space = {"__file__": path, "__name__": "scenes"}
        exec(compile(tree, path, "exec"), space)
    finally:
        for n, old in kept.items():
            if old is None:
                del sys.modules[n]
            else:
                sys.modules[n] = old
    return space["SCENES"]


def wrong_side(scene):
    """The vehicles that stand in the lane of the traffic coming towards them, on a road that runs along x."""
    if not any(t[0].startswith("road_tile") for t in scene["things"]):
        return []
    bad = []
    for name, x, z, turn, y in scene["things"]:
        ahead = math.sin(math.radians(turn))                      # turn 90 drives towards +x, and its left is -z
        if name.startswith("veh_") and abs(z) < 3.5 and abs(ahead) > .7 and z * ahead > 0:
            bad.append(name)
    return bad


def on_the_water(scene):
    return [t[0] for t in scene["things"] if t[0] == "veh_boat_fishing_a" and scene.get("tide", .004) - t[4] < BLOCKS]


class Scenes(unittest.TestCase):
    def test_every_thing_exists(self):
        for which, scene in scenes().items():
            for thing in scene["things"] + scene.get("people", []):
                self.assertIn(thing[0], FACTS, which)

    def test_traffic_keeps_left(self):
        for which, scene in scenes().items():
            self.assertEqual(wrong_side(scene), [], which)

    def test_boats_lie_in_the_water(self):
        for which, scene in scenes().items():
            self.assertEqual(on_the_water(scene), [], which)

    def test_the_check_catches_a_wrong_lane(self):
        tile = ("road_tile_straight_a", 0, 0, 0, 0)
        self.assertEqual(wrong_side(dict(things=[tile, ("veh_taxi_minibus_a", 0, 1.62, 90, 0)])), ["veh_taxi_minibus_a"])
        self.assertEqual(wrong_side(dict(things=[tile, ("veh_taxi_minibus_a", 0, -1.62, 90, 0), ("veh_taxi_minibus_a", 9, 1.62, -90, 0)])), [])


if __name__ == "__main__":
    unittest.main()
