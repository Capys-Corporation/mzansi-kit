"""Rules of the road for the vehicles, on the real exported files: the driver on the right, the sliding
door on the left, loose wheels named for where they are, and a trailer that hitches to its taxi.

Needs a finished build. Run: ./make.sh tests
"""
import os
import sys
import unittest


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import check  # noqa: E402
from facts import FACTS  # noqa: E402

OUT = os.environ.get("OUT", os.path.join(ROOT, "out"))
DRIVEN = ("veh_minibus_older_a", "veh_taxi_minibus_b", "veh_bakkie_singlecab_a", "veh_bakkie_doublecab_a",
          "veh_car_hatch_a", "veh_car_suv_a", "veh_bus_city_a")
TRAILER, TAXI = "veh_trailer_luggage_a", "veh_taxi_minibus_b"


def load(name):
    _, tris = check.load_glb(os.path.join(OUT, "models", "glb", name + ".glb"))
    return tris["pos"], check.swatch_names(tris["uv"]), tris["node"]


class Road(unittest.TestCase):
    def test_driver_sits_on_the_right(self):
        for name in DRIVEN:
            with self.subTest(name):
                pos, sw, _ = load(name)
                self.assertLess(pos[sw == "steering"].mean(axis=(0, 1))[0], -0.2)    # +x is the left

    def test_bus_doors_are_on_the_left(self):
        # the lower door panes are glass on one flank only
        pos, sw, _ = load("veh_bus_city_a")
        middle = pos.mean(axis=1)
        low = middle[(sw == "glass") & (middle[:, 1] < 1.15)]
        self.assertGreater(len(low), 0)
        self.assertTrue((low[:, 0] > 1.1).all())

    def test_minibus_door_is_on_the_left(self):
        # the sliding door's rail: a charcoal strip on one flank only, at about the height of the hand
        pos, sw, node = load("veh_minibus_older_a")
        middle = pos.mean(axis=1)
        rail = (sw == "charcoal") & (node == "veh_minibus_older_a") & (middle[:, 1] > 1.075) \
            & (middle[:, 1] < 1.115) & (middle[:, 2] < -0.3)
        self.assertTrue((middle[rail, 0] > 0.8).any())
        self.assertFalse((middle[rail, 0] < -0.8).any())

    def test_loose_wheels_are_where_their_names_say(self):
        for name, fact in FACTS.items():
            wheels = [part for part in fact.get("parts", ()) if part.startswith("wheel_")]
            if not wheels:
                continue
            pos, _, node = load(name)
            for wheel in wheels:
                with self.subTest(name + " " + wheel):
                    corners = pos[node == wheel].reshape(-1, 3)
                    low, high = corners.min(axis=0), corners.max(axis=0)
                    x, _, z = (low + high) / 2
                    self.assertLess(abs(low[1]), 0.01)                  # it stands on the road
                    if wheel.endswith("left"):
                        self.assertGreater(x, 0.25)                 # a wheelchair is 0.68 m wide
                    if wheel.endswith("right"):
                        self.assertLess(x, -0.25)
                    if "front" in wheel:
                        self.assertGreater(z, 0.2)
                    if "rear" in wheel:
                        self.assertLess(z, -0.2)

    def test_trailer_hitches_behind_the_taxi(self):
        taxi, taxi_sw, taxi_node = load(TAXI)
        cart, cart_sw, _ = load(TRAILER)
        points = taxi[(taxi_sw == "galv") & (taxi_node == TAXI)].reshape(-1, 3)
        ball = points[points[:, 2] < taxi[:, :, 2].min() + 0.15]          # the only bright steel back there
        points = cart[cart_sw == "black"].reshape(-1, 3)
        coupler = points[points[:, 2] > cart[:, :, 2].max() - 0.10]
        self.assertGreater(len(ball), 0)
        self.assertGreater(len(coupler), 0)
        self.assertGreater(ball[:, 1].max(), coupler[:, 1].min())        # the ball reaches up into the cup
        self.assertLess(ball[:, 1].max(), coupler[:, 1].max())
        width = lambda pos: pos[:, :, 0].max() - pos[:, :, 0].min()
        self.assertLess(width(cart), width(taxi))


if __name__ == "__main__":
    unittest.main()
