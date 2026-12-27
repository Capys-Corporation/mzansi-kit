"""Homes and walls that repeat must meet: wall pieces end to end, terrace houses side by side, and the
sliding gate has room behind the wall. Pieces that start at one end are checked as such. Broken on
purpose where that proves the check works. Needs a finished build."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check  # noqa: E402
from test_check import model  # noqa: E402

PIECES = [name for name, fact in check.THINGS.items() if fact.get("origin") == "end"]
RUNS = {"wall_precast_panel_a": "wall_precast_post_a", "wall_high_electric_a": "wall_high_pier_a",
        "wall_palisade_a": "wall_palisade_post_a"}
GATE, OPEN = "wall_gate_sliding_a", 4.1
TERRACE = ["home_terrace_flat_a", "home_terrace_flat_b", "home_terrace_flat_c"]


def load(name):
    _, tris = check.load_glb(model(name))
    return tris["pos"], check.swatch_names(tris["uv"]), tris["node"]


def cut(pos, x):
    """The corners of a thing that lie on the plane at x, as whole half millimetres of (y, z)."""
    pts = pos.reshape(-1, 3)
    return {tuple(int(v) for v in np.round(p[1:] * 2000)) for p in pts[np.abs(pts[:, 0] - x) < 0.0005]}


def reach(points):
    pts = np.array(sorted(points))
    return pts.min(axis=0), pts.max(axis=0)


class Walls(unittest.TestCase):
    def test_every_piece_is_exactly_its_length(self):
        self.assertEqual(len(PIECES), 56)               # walls, fences and gates 15, building parts 41
        for name in PIECES:
            with self.subTest(name):
                pos, sw, _ = load(name)
                if name == GATE:          # its track runs on behind the next piece: the posts end it
                    pos = pos[(sw == "mortar")]
                x = pos[:, :, 0]
                self.assertAlmostEqual(float(x.min()), 0.0, delta=0.0005)
                self.assertAlmostEqual(float(x.max()), check.THINGS[name]["length"], delta=0.0005)

    def test_the_next_post_covers_the_end_of_a_piece(self):
        for name, post in RUNS.items():
            with self.subTest(name):
                pos, _, _ = load(name)
                end = cut(pos, check.THINGS[name]["length"])
                self.assertGreater(len(end), 7)
                low, high = reach(end)
                for follower in (name, post):          # another piece, or the post that closes the run
                    first, last = reach(cut(load(follower)[0], 0.0))
                    self.assertTrue((first <= low + 40).all() and (last >= high - 40).all(), (first, low, last, high))

    def test_the_closing_post_is_the_post_of_the_run(self):
        for name, post in RUNS.items():
            with self.subTest(name):
                self.assertEqual(cut(load(name)[0], 0.0), cut(load(post)[0], 0.0))

    def test_live_wires_join(self):
        name = "wall_high_electric_a"
        wires = lambda which, x: cut(load(which)[0][load(which)[1] == "galv"], x)
        ends = wires(name, 3.0)
        self.assertEqual(len(ends), 12)                # four wires of three corners
        self.assertEqual(ends, wires(name, 0.0))
        self.assertEqual(ends, wires("wall_high_pier_a", 0.0))
        self.assertEqual(ends, wires("wall_high_pier_a", 0.35))

    def test_the_gate_opens_behind_every_wall(self):
        pos, _, node = load(GATE)
        leaf = pos[node == "leaf"].reshape(-1, 3) + (OPEN, 0, 0)
        self.assertGreater(leaf[:, 0].min(), 4.1)                                  # the drive is clear
        length = check.THINGS[GATE]["length"]
        track = pos[node == GATE].reshape(-1, 3)[:, 0].max()
        self.assertGreater(track, leaf[:, 0].max())                                # and it stays on its track
        for name in RUNS:
            with self.subTest(name):
                wall = load(name)[0].reshape(-1, 3) + (length, 0, 0)
                beside = wall[(wall[:, 1] < leaf[:, 1].max()) & (wall[:, 1] > leaf[:, 1].min())]
                self.assertLess(leaf[:, 2].max(), beside[:, 2].min() - 0.01)


class Origin(unittest.TestCase):
    """check.py holds a wall piece to its end, and everything else to its middle."""
    NAME = "wall_precast_panel_a"

    def problems(self, name, shift):
        pos, _, node = load(name)
        return check.check_size(name, pos + np.array(shift), node)

    def test_in_place(self):
        for name in PIECES:
            self.assertEqual(self.problems(name, (0, 0, 0)), [])

    def test_moved_along(self):
        for shift in (0.01, -0.01, -1.0):              # -1.0 is where a centred thing would stand
            with self.subTest(shift):
                self.assertTrue(any(p.startswith("origin: the piece starts") for p in
                                    self.problems(self.NAME, (shift, 0, 0))))

    def test_moved_off_its_line(self):
        for shift in (0.2, -0.2):
            with self.subTest(shift):
                self.assertTrue(any("line of the wall" in p for p in self.problems(self.NAME, (0, 0, shift))))

    def test_a_house_must_still_be_centred(self):
        problems = self.problems("home_state_extended_a", (3.4, 0, 0))
        self.assertTrue(any(p.startswith("centre:") for p in problems))


class Terrace(unittest.TestCase):
    def test_five_metres_wide_with_flat_sides(self):
        for name in TERRACE:
            with self.subTest(name):
                pos, _, _ = load(name)
                x = pos[:, :, 0]
                self.assertAlmostEqual(float(x.min()), -2.5, delta=0.0005)
                self.assertAlmostEqual(float(x.max()), 2.5, delta=0.0005)

    def test_party_walls_are_the_same(self):
        # what lies on the shared plane reaches equally far on both sides, in all three colours
        tops = set()
        for name in TERRACE:
            pos, _, _ = load(name)
            for side in (-2.5, 2.5):
                on = np.abs(pos[:, :, 0] - side).max(axis=1) < 0.0005
                area = np.linalg.norm(np.cross(pos[on, 1] - pos[on, 0], pos[on, 2] - pos[on, 0]), axis=1).sum() / 2
                self.assertGreater(area, 15.0)
                pts = pos[on].reshape(-1, 3)
                tops.add((round(float(pts[:, 2].min()), 3), round(float(pts[:, 1].min()), 3)))
        self.assertEqual(len(tops), 1, tops)


if __name__ == "__main__":
    unittest.main()
