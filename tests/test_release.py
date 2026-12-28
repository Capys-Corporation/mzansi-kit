"""The download holds exactly what the list says, and the same build gives the same file. No Blender needed;
only Build looks at a finished build."""
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import release  # noqa: E402
from facts import FACTS, SECTIONS  # noqa: E402


class Download(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = tmp.name
        for f in release.wanted():
            path = os.path.join(self.out, f)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as h:
                h.write(f)

    def test_a_whole_build_has_no_faults(self):
        self.assertEqual(release.faults(self.out), [])

    def test_missing_empty_and_extra_files_are_caught(self):
        one, two = release.wanted()[:2]
        os.remove(os.path.join(self.out, one))
        open(os.path.join(self.out, two), "w").close()
        open(os.path.join(self.out, "models", "glb", "notes.txt"), "w").close()
        self.assertEqual(sorted(f.split(":")[0] for f in release.faults(self.out)), ["empty", "missing", "not on the list"])

    def test_a_file_that_names_a_folder_of_the_maker_is_caught(self):
        for words in (b"x/home/me/kit/colormap.png", b"C:\\Users\\me\\colormap.png"):
            with open(os.path.join(self.out, release.wanted()[-1]), "wb") as f:
                f.write(b"\x00FileName" + words)
            self.assertEqual([f.split(":")[0] for f in release.faults(self.out)], ["names a folder on this computer"])

    def test_the_zip_holds_every_file_and_both_licences_and_is_always_the_same(self):
        a, b = os.path.join(self.out, "a.zip"), os.path.join(self.out, "b.zip")
        release.pack(self.out, "1.0.0", a)
        release.pack(self.out, "1.0.0", b)
        with open(a, "rb") as x, open(b, "rb") as y:
            self.assertEqual(x.read(), y.read())
        with zipfile.ZipFile(a) as z:
            names = {n.split("/", 1)[1] for n in z.namelist()}
            guide = z.read("mzansi-kit-1.0.0/README.md")
        with open(os.path.join(ROOT, "GUIDE.md"), "rb") as f:            # in the download the guide is what people should read first
            self.assertEqual(guide, f.read())
        self.assertEqual(names, set(release.wanted()) | set(release.TEXTS) - {"GUIDE.md"} | {"README.md"})
        self.assertLessEqual({"README.md", "LICENSE.md", "LICENSE-CC-BY.txt"}, names)
        self.assertEqual(sum(n.endswith(".glb") for n in names), len(FACTS))


class Build(unittest.TestCase):
    def test_no_finished_file_names_a_folder_of_the_maker(self):
        out = os.environ.get("OUT", os.path.join(ROOT, "out"))
        if not os.path.isdir(os.path.join(out, "models", "fbx")):
            self.skipTest("needs a finished build")
        self.assertEqual([f for f in release.faults(out) if f.startswith("names")], [])


class Guide(unittest.TestCase):
    def test_every_picture_in_the_guide_is_in_the_download(self):
        with open(os.path.join(ROOT, "GUIDE.md"), encoding="utf-8") as f:
            shown = set(re.findall(r"!\[[^]]*\]\(([^)]+)\)", f.read()))
        self.assertGreater(len(shown), 0)
        self.assertLessEqual(shown, set(release.TEXTS))

    def test_the_guide_lists_every_thing_by_its_title_and_file_name(self):
        with open(os.path.join(ROOT, "GUIDE.md"), encoding="utf-8") as f:
            text = f.read()
        for name, fact in FACTS.items():
            with self.subTest(name):
                self.assertIn("| %s | `%s` |" % (fact["title"], name), text)

    def test_the_front_page_shows_only_pictures_that_exist_and_is_short_enough_for_github(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            text = f.read()
        shown = set(re.findall(r'(?:src|srcset)="([^"]+)"', text)) | set(re.findall(r"!\[[^]]*\]\(([^)]+)\)", text))
        self.assertGreater(len(shown), 18)
        self.assertEqual([p for p in sorted(shown) if not os.path.exists(os.path.join(ROOT, p))], [])
        self.assertLess(len(text.encode()), 500 * 1024)          # GitHub cuts a longer page off

    def test_the_front_page_lists_the_pack_as_it_is_now(self):
        spec = importlib.util.spec_from_file_location("site_front", os.path.join(ROOT, "site", "front.py"))
        front = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(front)
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), front.readme(), "run: python site/front.py")

    def test_films_come_onto_the_page_whole_or_not_at_all(self):
        spec = importlib.util.spec_from_file_location("site_build", os.path.join(ROOT, "site", "build.py"))
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        with open(os.path.join(ROOT, "site", "page.json"), encoding="utf-8") as f:
            book = json.load(f)
        with tempfile.TemporaryDirectory() as have, tempfile.TemporaryDirectory() as to:
            names = [film[k] for film in book["films"] for k in ("file", "small")]
            for n in names:
                with open(os.path.join(have, os.path.basename(n)), "wb") as f:
                    f.write(b"film")
            build.films(book, have, to)
            for film in book["films"]:
                for k in ("file", "small", "poster"):
                    self.assertTrue(os.path.getsize(os.path.join(to, film[k])), film[k])
            os.remove(os.path.join(have, os.path.basename(names[-1])))
            with self.assertRaises(FileNotFoundError):
                build.films(book, have, to)
            build.films(book, None, to)
            self.assertNotIn("films", book)

    def test_the_number_of_models_is_never_part_of_the_message(self):
        """The pack keeps growing. A count may stand in a list, where it is made from the pack itself."""
        for name in ("README.md", "site/index.html"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                text = re.sub(r"(?s)<table>.*?</table>", "", f.read())
            self.assertNotRegex(text, r"\b%d\b" % len(FACTS), name)
            self.assertNotRegex(text, r"(?i)\b(\d{2,}|fifty|hundreds?)\s+(\w+\s+){0,3}(models|people|things)\b", name)

    def test_a_new_kind_of_model_shows_up_by_itself(self):
        spec = importlib.util.spec_from_file_location("site_front", os.path.join(ROOT, "site", "front.py"))
        front = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(front)
        front.FACTS = dict(FACTS, station_ticket_office_a=dict(title="Ticket office"), station_bench_a=dict(title="Platform bench"))
        front.SECTIONS = (*front.SECTIONS, ("Railway station", "station", ("station",)))
        self.assertEqual(front.shown("station"), ["station_ticket_office_a", "station_bench_a"])
        text = front.readme()
        self.assertIn("<b>Railway station</b>, 2<br>", text)
        self.assertIn("-station.zip", text)

    def test_every_kind_has_its_picture(self):
        for _, key, _ in SECTIONS:
            for name in ("docs/front/kind_%s.jpg", "docs/sheet_%s.jpg", "site/pictures/kind_%s.webp"):
                self.assertTrue(os.path.exists(os.path.join(ROOT, name % key)), name % key)

    def test_every_address_is_the_one_of_the_company(self):
        with open(os.path.join(ROOT, "site", "address.json"), encoding="utf-8") as f:
            at = json.load(f)
        self.assertRegex(at["repo"], r"^https://github\.com/Capys-Corporation/[\w-]+$")
        self.assertRegex(at["page"], r"^https://capys-corporation\.github\.io/[\w-]+/$")
        for name in ("README.md", "GUIDE.md", "LICENSE.md", "site/index.html", "site/app.js", "site/build.py", "site/front.py", "street/index.html", "street/app.js"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn("bseptember", text, name)
            for found in re.findall(r"https://github\.com/[\w-]+/[\w-]+|https://[\w-]+\.github\.io/[\w-]+/", text):
                self.assertIn(found, (at["repo"], at["page"]), name)

