"""The tool that melts soft parts into one skin: its shortcuts must not change the shape."""
import math
import unittest

import numpy as np

try:
    import mathutils  # noqa: F401
except ImportError:                                       # it comes with Blender; tests/in_blender.py runs this file there
    raise unittest.SkipTest("needs Blender's own maths library: run by tests/in_blender.py")

from kit import light, mesh as m
from kit.flesh import Flesh, _egg


def plain(flesh, p):
    """The same field with no shortcuts at all."""
    out = np.full(len(p), 1e6)
    for part in flesh.parts:
        kind, pts, rad, k, extra = part
        if kind == "ball":
            d = flesh._one(part, p, np.full(len(p), 1e6))
        else:
            d = np.full(len(p), 1e6)
            for a, b, ra, rb in zip(pts, pts[1:], rad, rad[1:]):
                axis = (b - a) / np.linalg.norm(b - a)
                t = np.clip((p - a) @ axis / np.linalg.norm(b - a), 0, 1)
                away = p - a - ((t * np.linalg.norm(b - a))[:, None] * axis)
                u = np.cross(extra, axis)
                u = u / np.linalg.norm(u) if np.linalg.norm(u) > .2 else np.array([1.0, 0, 0])
                u = u - axis * (u @ axis)
                u /= np.linalg.norm(u)
                r = ra * (1 - t)[:, None] + rb * t[:, None]
                d = np.minimum(d, _egg(np.stack([away @ u, away @ np.cross(axis, u), away @ axis], 1), np.stack([r[:, 0], r[:, 1], r.min(1)], 1)))
        h = np.maximum(k - np.abs(out - d), 0) / k
        out = np.minimum(out, d) - h * h * k * .25
    return out


class FleshTest(unittest.TestCase):
    def body(self):
        f = Flesh()
        f.tube([(0, 40, -30), (0, 42, 0), (0, 40, 30)], [(9, 10), (14, 16), (8, 10)], 4)
        f.ball((8, 40, 22), (5, 12, 8), 4, turn=-12, both=True)
        f.tube([(8, 30, 20), (9, 15, 22), (9, 3, 20)], [(5, 6), 3, 3], 3, both=True)
        return f

    def test_the_shortcuts_change_nothing_near_the_skin(self):
        f = self.body()
        p = np.random.default_rng(1).uniform((-30, -5, -50), (30, 65, 50), (6000, 3))
        fast, slow = f.field(p), plain(f, p)
        near = np.abs(slow) < 3
        self.assertGreater(near.sum(), 300)
        self.assertLess(np.abs(fast - slow)[near].max(), .05)
        self.assertTrue(((fast < 0) == (slow < 0)).all())

    def test_no_part_goes_missing(self):
        f = self.body()
        pts = np.array([p for face in f.skin("ash", [], cell=1.5, faces=1200) for p in face.pts])
        self.assertLess(pts[:, 1].min(), 1.0)                # the feet
        self.assertGreater(pts[:, 1].max(), 56)              # the back
        self.assertAlmostEqual(pts[:, 0].min(), -pts[:, 0].max(), delta=.5)
        size = np.linalg.norm(np.cross(pts[1::3] - pts[0::3], pts[2::3] - pts[0::3]), axis=1).sum() / 2
        self.assertGreater(size, 2 * math.pi * 12 * 50)

    def test_shading_follows_the_corner(self):
        """A coat may be darker on the back than on the belly: each corner keeps its own tone, also in a mirrored copy."""
        faces = self.body().skin("ash", [], cell=1.8, faces=700, shade=lambda x, y, z: y * .001 + x * .002)
        for f in faces + m.mirror_x(faces):
            for p, tone in zip(f.pts, f.tone):
                self.assertAlmostEqual(abs(tone - p[1] * .001), abs(p[0]) * .002, places=6)
        thing = m.Thing("one")
        thing.add(faces)
        dark = [q for t in light.bake(thing)["one"] for p, q in zip(t["pts"], t["tones"]) if p[1] > 50]
        plain = m.Thing("one")
        plain.add([m.Face(f.pts, f.sw, 0.0, f.mat, f.smooth, f.part) for f in faces])
        same = [q for t in light.bake(plain)["one"] for p, q in zip(t["pts"], t["tones"]) if p[1] > 50]
        self.assertGreater(np.mean(dark) - np.mean(same), .02)

    def test_a_place_on_the_skin_from_far_away(self):
        f = self.body()
        rnd = np.random.default_rng(2)
        p, n = f.onto(rnd.uniform((-60, 0, -80), (60, 110, 80), (300, 3)))
        self.assertTrue(np.isfinite(n).all())
        self.assertLess(np.abs(plain(f, p)).max(), .1)

    def test_a_flat_floor(self):
        f = Flesh()
        f.ball((0, 4, 0), (10, 9, 12), 2)
        f.floor = 1.0
        pts = np.array([p for face in f.skin("ash", [], cell=1.0, faces=900) for p in face.pts])
        self.assertAlmostEqual(pts[:, 1].min(), 1.0, delta=.25)


if __name__ == "__main__":
    unittest.main()
