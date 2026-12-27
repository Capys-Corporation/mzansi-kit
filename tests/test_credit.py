"""The credit travels inside the files, and the licence page, the guide and the street page say the same."""
import json
import os
import struct
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import check  # noqa: E402
from kit import draw  # noqa: E402
from kit.credit import CREDIT, LINK  # noqa: E402


def words(name):
    with open(os.path.join(ROOT, *name.split("/")), encoding="utf-8") as f:
        return f.read()


class Credit(unittest.TestCase):
    def test_a_file_without_the_credit_is_caught(self):
        with tempfile.TemporaryDirectory() as out:
            for folder in ("models/glb", "models/fbx", "models/obj", "drawings/svg"):
                os.makedirs(os.path.join(out, folder))
            for said, faults in ((CREDIT, 0), ("nobody", 5)):
                text = json.dumps({"asset": {"version": "2.0", "copyright": said}, "buffers": []}).encode()
                text += b" " * (-len(text) % 4)
                with open(os.path.join(out, "models/glb/x.glb"), "wb") as f:
                    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(text)) + struct.pack("<I4s", len(text), b"JSON") + text + struct.pack("<I4s", 0, b"BIN\0"))
                for path in ("models/fbx/x.fbx", "models/obj/x.obj", "models/obj/x.mtl", "drawings/svg/x.svg"):
                    with open(os.path.join(out, path), "w") as f:
                        f.write("# " + said)
                self.assertEqual(len(check.check_credit("x", out)), faults)

    def test_a_drawing_carries_it_and_is_still_a_right_drawing(self):
        with tempfile.TemporaryDirectory() as out:
            path = os.path.join(out, "a.svg")
            draw.to_svg([(draw.box(0, 0, 1, 1), sorted(draw.allowed_colours())[0], 1.0)], [], path)
            with open(path) as f:
                self.assertIn(CREDIT, f.read())
            self.assertEqual(check.check_svg(path), [])

    def test_the_pages_say_the_same(self):
        for name in ("LICENSE.md", "README.md", "GUIDE.md", "site/index.html"):
            self.assertIn(CREDIT, words(name))
            self.assertNotIn("CC0", words(name))
        self.assertIn(CREDIT.split(", " + LINK)[0], words("street/app.js"))
        self.assertIn("Attribution 4.0 International", words("LICENSE-CC-BY.txt"))


if __name__ == "__main__":
    unittest.main()
