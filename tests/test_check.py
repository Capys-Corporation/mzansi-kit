"""Break copies of good files on purpose and prove that check.py catches each.

Needs a finished build (./make.sh models drawings). Run: ./make.sh tests
"""
import concurrent.futures
import os
import sys
import tempfile
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import check  # noqa: E402
from kit import glb, palette  # noqa: E402

OUT = os.environ.get("OUT", os.path.join(ROOT, "out"))
CHAIR = "yard_chair_white_a"


def model(name):
    return os.path.join(OUT, "models", "glb", name + ".glb")


class Broken(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def broken(self, change, name=CHAIR, as_name=None):
        """Copy a good GLB, apply `change(doc, blob, prims)`, return its problems."""
        doc, blob = glb.read(model(name))
        prims = [p for mesh in doc["meshes"] for p in mesh["primitives"]]
        blob = change(doc, blob, prims) or blob
        path = os.path.join(self.tmp.name, (as_name or name) + ".glb")
        glb.write(path, doc, blob)
        return check.check_glb(path)

    def assertCaught(self, problems, words):
        self.assertTrue(any(words in p for p in problems), "expected %r in %s" % (words, problems))

    @staticmethod
    def each(prims, doc, blob, key):
        seen = set()
        for p in prims:
            index = p["attributes"][key]
            if index not in seen:
                seen.add(index)
                yield glb.view(doc, blob, index)

    # the good files pass, so a failure below is caused by the damage alone
    def test_good_files_pass(self):
        names = list(check.THINGS)
        with concurrent.futures.ProcessPoolExecutor(max(1, int(os.environ.get("JOBS", "1")))) as pool:
            for name, found in zip(names, pool.map(check.check_glb, map(model, names))):
                with self.subTest(name):
                    self.assertEqual(found, [])

    def test_unchanged_copy_passes(self):
        self.assertEqual(self.broken(lambda *a: None), [])

    def test_flipped_face(self):
        def change(doc, blob, prims):
            index = glb.view(doc, blob, prims[0]["indices"])
            index[1], index[2] = index[2].copy(), index[1].copy()
        self.assertCaught(self.broken(change), "flipped face")

    def test_hole(self):
        def change(doc, blob, prims):
            index = glb.view(doc, blob, prims[0]["indices"])
            index[30:33] = index[30].copy()
        self.assertCaught(self.broken(change), "hole")

    def test_inside_out_after_mirroring(self):
        def change(doc, blob, prims):
            for key in ("POSITION", "NORMAL"):
                for data in self.each(prims, doc, blob, key):
                    data[:, 0] *= -1
        self.assertCaught(self.broken(change), "inside out")

    def test_wrong_scale(self):
        def change(doc, blob, prims):
            for data in self.each(prims, doc, blob, "POSITION"):
                data *= 1.3
        self.assertCaught(self.broken(change), "size:")

    def test_negative_scale(self):
        def change(doc, blob, prims):
            doc["nodes"][0]["scale"] = [-1, 1, 1]
        self.assertCaught(self.broken(change), "negative scale")

    def test_wrong_front(self):
        def change(doc, blob, prims):
            for key in ("POSITION", "NORMAL"):
                for data in self.each(prims, doc, blob, key):
                    data[:, 0] *= -1
                    data[:, 2] *= -1
        for name in (CHAIR, "veh_taxi_minibus_a", "street_sign_stop_a", "home_state_small_a"):
            with self.subTest(name):
                self.assertCaught(self.broken(change, name=name), "front:")

    def test_second_texture(self):
        def change(doc, blob, prims):
            doc["images"].append(dict(doc["images"][0]))
            doc["textures"].append(dict(doc["textures"][0], source=1))
        self.assertCaught(self.broken(change), "exactly one is allowed")

    def test_uv_outside_its_swatch(self):
        def change(doc, blob, prims):
            uv = glb.view(doc, blob, prims[0]["attributes"]["TEXCOORD_0"])
            uv[glb.view(doc, blob, prims[0]["indices"])[0, 0], 0] += 1.0 / 16
        self.assertCaught(self.broken(change), "uv:")

    def test_corners_on_a_rounding_boundary_are_one_corner(self):
        # a closed solid whose corners sit half way between two 0.2 mm steps, each copy a hair off
        corners = np.array(((0.0001, 0.0001, -3.0375), (1.0001, 0.0001, -3.0375), (0.0001, 1.0001, -3.0375),
                            (0.0001, 0.0001, -2.0375)))
        pos = np.array([corners[list(face)] for face in ((0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3))])
        hair = np.random.default_rng(1).uniform(-1e-7, 1e-7, pos.shape)
        self.assertEqual(check.check_surface(pos + hair), [])
        self.assertCaught(check.check_surface((pos + hair)[1:]), "hole")

    def test_two_colours_in_one_plane(self):
        _, tris = check.load_glb(model(CHAIR))
        pos, uv = tris["pos"], tris["uv"]
        self.assertEqual(check.check_flicker(pos, uv), [])
        area = np.linalg.norm(np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0]), axis=1)
        up = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])[:, 1] / area
        i = int(np.argmax(area * (up > 0.9)))          # a big face of the seat
        normal = np.cross(pos[i, 1] - pos[i, 0], pos[i, 2] - pos[i, 0])
        normal /= np.linalg.norm(normal)
        red = np.tile(palette.uv("red", 0.6), (1, 3, 1))
        for gap, caught in ((0.0, True), (0.005, True), (0.015, True), (0.03, False)):
            with self.subTest(gap=gap):
                patch = pos[i:i + 1] + normal * gap
                problems = check.check_flicker(np.concatenate([pos, patch]), np.concatenate([uv, red]))
                if caught:
                    self.assertCaught(problems, "flicker:")
                else:
                    self.assertEqual(problems, [])

    def test_not_standing_on_the_ground(self):
        def change(doc, blob, prims):
            for data in self.each(prims, doc, blob, "POSITION"):
                data[:, 1] += 0.1
        self.assertCaught(self.broken(change), "ground:")

    def test_not_centred(self):
        def change(doc, blob, prims):
            for data in self.each(prims, doc, blob, "POSITION"):
                data[:, 0] += 0.2
        self.assertCaught(self.broken(change), "centre:")

    def test_too_many_triangles(self):
        def change(doc, blob, prims):
            accessor = doc["accessors"][prims[0]["indices"]]
            limit = check.THINGS[CHAIR].get("most", check.TRIANGLES[check.THINGS[CHAIR]["kind"]][1])
            times = 2 + 3 * limit // doc["accessors"][prims[0]["indices"]]["count"]      # more than it may ever have
            index = np.tile(glb.view(doc, blob, prims[0]["indices"]).astype("<u4"), (times, 1))
            blob.extend(b"\0" * (-len(blob) % 4))
            doc["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=index.nbytes))
            accessor.update(bufferView=len(doc["bufferViews"]) - 1, byteOffset=0, componentType=5125,
                            count=len(index))
            blob = blob + bytearray(index.tobytes())
            doc["buffers"][0]["byteLength"] = len(blob)
            return blob
        self.assertCaught(self.broken(change), "triangles:")

    def test_wrong_node_name(self):
        def change(doc, blob, prims):
            doc["nodes"][0]["name"] = "Cube.001"
        self.assertCaught(self.broken(change), "names:")

    def test_name_not_on_the_list(self):
        self.assertCaught(self.broken(lambda *a: None, as_name="yard_chair_new"), "names:")

    def test_svg_picture_text_and_colour(self):
        good = os.path.join(OUT, "drawings", "svg", CHAIR + ".svg")
        self.assertEqual(check.check_svg(good), [])
        text = open(good).read()
        for extra, words in (('<image href="x.png"/>', "<image>"), ('<text>SPAZA</text>', "<text>"),
                             ('<path fill="#ff00ff" d="M0 0L1 1L1 0Z"/>', "not in the palette")):
            with self.subTest(words):
                path = os.path.join(self.tmp.name, "bad.svg")
                open(path, "w").write(text.replace("</svg>", extra + "</svg>"))
                self.assertCaught(check.check_svg(path), words)

    def test_obj_written_in_centimetres(self):
        source = os.path.join(OUT, "models", "obj", CHAIR + ".obj")
        _, tris = check.load_glb(model(CHAIR))
        self.assertEqual(check.check_obj_text(source, tris["pos"]), [])
        path = os.path.join(self.tmp.name, CHAIR + ".obj")
        with open(path, "w") as out:
            for line in open(source):
                if line.startswith("v "):
                    line = "v " + " ".join(str(float(v) * 100) for v in line.split()[1:4]) + "\n"
                out.write(line)
        self.assertCaught(check.check_obj_text(path, tris["pos"]), "differs from the GLB")

    def test_read_back_that_arrives_too_big_or_not_at_all(self):
        _, tris = check.load_glb(model(CHAIR))
        report = os.path.join(self.tmp.name, "report.npz")
        self.assertCaught(check.check_readback(CHAIR, report, tris, "fbx"), "could not open")
        np.savez(report, pos=tris["pos"] * 100, uv=tris["uv"], node=tris["node"],
                 scales=np.ones((1, 4)), images=np.array([(512, 512, 1)]))
        self.assertCaught(check.check_readback(CHAIR, report, tris, "fbx"), "size")


if __name__ == "__main__":
    unittest.main()
