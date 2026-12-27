"""Closed shapes stay closed: no point on an edge gets lost, and a face that is lifted takes its whole edge along."""
import unittest

try:
    import mathutils  # noqa: F401
except ImportError:                                       # it comes with Blender; tests/in_blender.py runs this file there
    raise unittest.SkipTest("needs Blender's own maths library: run by tests/in_blender.py")

from kit import mesh as m
from kit.proud import proud


def open_edges(faces):
    """How many edges of these faces, cut into triangles, have no partner that runs the other way. A triangle without
    any area is left out, as it is when the thing is baked (kit/light.py)."""
    spot = lambda p: tuple(round(c, 5) for c in p)
    count = {}
    for f in faces:
        for t in m.triangulate(f):
            if m.length(m.cross(m.sub(t[1], t[0]), m.sub(t[2], t[0]))) < 5e-9:
                continue
            q = [spot(p) for p in t]
            for a, b in zip(q, q[1:] + q[:1]):
                count[(min(a, b), max(a, b))] = count.get((min(a, b), max(a, b)), 0) + (1 if a < b else -1)
    return sum(1 for n in count.values() if n)


class Closed(unittest.TestCase):
    def test_points_in_a_straight_line_are_kept(self):
        for n in (1, 2, 5, 9):                            # an edge with extra points on it, on one side and on two
            row = [(4 * i / n, 0) for i in range(n + 1)]
            for poly in (row + [(4, 3), (0, 3)], row + [(x, 3 + .2 * x) for x, _ in row[::-1]], row + [(2, 5)]):
                for way in (poly, poly[::-1]):
                    self.assertEqual(open_edges(m.prism(way, 0, 1, "red")), 0, (n, way))

    def test_two_faces_back_to_back_are_both_left_out(self):
        self.assertEqual(m.flaps([[0, 1, 2], [3, 4, 5], [1, 0, 2], [0, 1, 6]]), {0, 2})
        self.assertEqual(m.flaps([[0, 1, 2], [1, 2, 0], [2, 1, 0]]), {1, 2})      # one of three stays
        self.assertEqual(m.flaps([[0, 1, 2], [0, 2, 3], [0, 3, 1], [1, 3, 2]]), set())

    def test_a_lifted_face_takes_its_edge_along(self):
        wall = m.box(-1, 1, 0, 2, 0, 1, "sand")
        x = .1234565                                      # a hair to either side of this rounds differently
        for d in (0, 3e-8, -3e-8):
            sign = m.box(x, x + .5, .5, 1, .5, 1.002, "red")
            for f in sign:
                if m.newell(f.pts)[2] > 0:
                    f.pts = [(p[0] + (d if p[0] < .2 else 0), p[1], p[2]) for p in f.pts]
            thing = m.Thing("test").add(m.copy(wall), sign)
            proud(thing)
            self.assertGreater(max(p[2] for f in sign for p in f.pts), 1.015)
            self.assertEqual(open_edges(sign), 0, d)


if __name__ == "__main__":
    unittest.main()
