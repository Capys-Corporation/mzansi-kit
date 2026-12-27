"""The sheets of the guide: no empty picture goes on one, and every name stays inside its own cell."""
import os
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import sheets  # noqa: E402
from facts import FACTS  # noqa: E402

OUT = os.environ.get("OUT", os.path.join(ROOT, "out"))
RAW = os.path.join(OUT, "previews", "raw")


class Sheets(unittest.TestCase):
    def test_an_empty_picture_is_refused_and_a_good_one_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.png")
            picture = Image.new("RGBA", (90, 75), (0, 0, 0, 20))
            picture.save(path)
            with self.assertRaises(ValueError):
                sheets.cut_out(path)
            ImageDraw.Draw(picture).rectangle((30, 30, 60, 60), fill=(200, 80, 40, 255))
            picture.save(path)
            sheets.cut_out(path)

    def test_every_name_fits_its_cell(self):
        pen, font = ImageDraw.Draw(Image.new("RGB", (10, 10))), ImageFont.load_default(size=17)
        for name, fact in FACTS.items():
            self.assertLessEqual(sheets.fitting(pen, fact["title"], font, 318)[1], 318, name)

    @unittest.skipUnless(os.path.isdir(RAW), "no pictures yet")
    def test_no_finished_picture_is_empty(self):
        for f in sorted(os.listdir(RAW)):
            if f[:-4] in FACTS:
                with self.subTest(f):
                    self.assertGreater(Image.open(os.path.join(RAW, f)).convert("RGBA").getchannel("A").getextrema()[1], 189)


if __name__ == "__main__":
    unittest.main()
