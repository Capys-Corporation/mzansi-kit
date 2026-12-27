"""Put a finished, checked build into one download: mzansi-kit-<version>.zip

    python3 release.py --out out --version 1.0.0

Every model and drawing named in facts/, the colour picture, the guide with its pictures (as README.md) and both licence texts. The same build
always gives the same file. Stops when anything is missing, empty, not on the list, or names a folder
on the computer it was made on.
"""
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from facts import FACTS, SECTIONS  # noqa: E402

TEXTS = ("GUIDE.md", "LICENSE.md", "LICENSE-CC-BY.txt", *("docs/%s.jpg" % n for n in ("pavement", "parts", "school", "savanna", "feast", "coast", "farm", "crossing", "homes", "room", "river", "rescue", "mine", "harbour")),
         *("docs/sheet_%s.jpg" % short for _, short, _ in SECTIONS))

FOLDER = re.compile(rb"/home/|/Users/|/root/|/tmp/|[A-Za-z]:[\\/]{1,2}(?:Users|Projects|work)", re.I)      # of the maker's computer


def wanted():
    """Every file of the download, as its place under out/."""
    files = ["models/%s/%s.%s" % (kind, name, end) for name in FACTS
             for kind, end in (("glb", "glb"), ("fbx", "fbx"), ("obj", "obj"), ("obj", "mtl"))]
    files += ["drawings/%s/%s.%s" % (kind, name, kind) for name in FACTS for kind in ("svg", "png")]
    return sorted(files + ["models/fbx/colormap.png", "models/obj/colormap.png"])


def private(path):
    """True when a file names a folder on the computer it was made on. Pictures are packed bytes, not text."""
    with open(path, "rb") as f:
        return not path.endswith(".png") and bool(FOLDER.search(f.read()))


def faults(out):
    """What is missing, empty, names a private folder, or lies there without being on the list."""
    want = set(wanted())
    have = {os.path.relpath(os.path.join(folder, f), out).replace(os.sep, "/")
            for top in ("models", "drawings") for folder, _, names in os.walk(os.path.join(out, top)) for f in names}
    return (["missing: " + f for f in sorted(want - have)] + ["not on the list: " + f for f in sorted(have - want)]
            + ["empty: " + f for f in sorted(want & have) if not os.path.getsize(os.path.join(out, f))]
            + ["names a folder on this computer: " + f for f in sorted(want & have) if private(os.path.join(out, f))])


def pack(out, version, target):
    top = "mzansi-kit-%s/" % version
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for source, place in [(os.path.join(ROOT, f), "README.md" if f == "GUIDE.md" else f) for f in TEXTS] + [(os.path.join(out, f), f) for f in wanted()]:
            info = zipfile.ZipInfo(top + place, (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            with open(source, "rb") as f:
                z.writestr(info, f.read())


def main():
    arg = lambda name, other: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else other
    out, version = os.path.abspath(arg("--out", os.path.join(ROOT, "out"))), arg("--version", "1.0.0")
    bad = faults(out)
    if bad:
        sys.exit("\n".join(bad + ["%d problems, nothing packed" % len(bad)]))
    target = os.path.join(out, "mzansi-kit-%s.zip" % version)
    pack(out, version, target)
    print("PACKED %s: %d things, %d files, %.1f MB" % (os.path.basename(target), len(FACTS), len(wanted()) + len(TEXTS),
                                                       os.path.getsize(target) / 1e6))


if __name__ == "__main__":
    main()
