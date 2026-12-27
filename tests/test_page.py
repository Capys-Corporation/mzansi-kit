"""The street page: its list of things is whole, its ready streets use real things, a model without its own colour
picture is still the same model, and the rules in street/street.js hold."""
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "street")]

import importlib.util  # noqa: E402

from facts import FACTS, SECTIONS  # noqa: E402

spec = importlib.util.spec_from_file_location("street_page", os.path.join(ROOT, "street", "build.py"))
page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(page)
OUT = os.environ.get("OUT", os.path.join(ROOT, "out"))


class Page(unittest.TestCase):
    def test_every_thing_is_in_the_list_under_a_group(self):
        book = page.catalogue()
        self.assertEqual(set(book["things"]), set(FACTS))
        self.assertEqual({t["s"] for t in book["things"].values()}, set(range(len(SECTIONS))))

    def test_every_ready_street_has_a_picture_on_its_button(self):
        with open(os.path.join(ROOT, "street", "app.js"), encoding="utf-8") as f:
            line = next(row for row in f if row.startswith("const START_PICTURES"))
        for key in page.catalogue()["starts"]:
            self.assertRegex(line, r"\b%s: '" % key)

    @unittest.skipUnless(shutil.which("node"), "no node")
    def test_the_rules_of_the_street(self):
        with tempfile.TemporaryDirectory() as to:
            page.main(["--to", to, "--only-page"])
            done = subprocess.run(["node", "--no-warnings", os.path.join(ROOT, "street", "test.mjs"), os.path.join(to, "things.json")],
                                  capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(done.returncode, 0, done.stderr[-2000:])

    @unittest.skipUnless(os.path.isdir(os.path.join(OUT, "models", "glb")), "no finished build")
    def test_a_slim_model_holds_the_same_numbers(self):
        for name in ("people_gogo_a", "veh_taxi_minibus_a", "road_cone_a"):
            with open(os.path.join(OUT, "models", "glb", name + ".glb"), "rb") as f:
                before = f.read()
            after, picture = page.slim(before)
            self.assertTrue(picture.startswith(b"\x89PNG"))
            self.assertEqual(struct.unpack("<I", after[8:12])[0], len(after))
            (a, x), (b, y) = parts(before), parts(after)
            self.assertNotIn("images", b)
            self.assertEqual(len(a["accessors"]), len(b["accessors"]))
            for one, two in zip(a["accessors"], b["accessors"]):
                self.assertEqual(raw(a, x, one), raw(b, y, two), name)


def parts(data):
    size = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + size]), data[28 + size:]


def raw(doc, blob, accessor):
    view = doc["bufferViews"][accessor["bufferView"]]
    start = view.get("byteOffset", 0)
    return accessor.get("byteOffset", 0), blob[start:start + view["byteLength"]]


if __name__ == "__main__":
    unittest.main()
