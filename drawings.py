"""Make the flat drawings from the finished GLB files.

    venv/bin/python drawings.py [--out out] [names...]
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from facts import FACTS  # noqa: E402
from kit import draw, share  # noqa: E402


def main():
    argv = sys.argv[1:]
    out = os.path.join(ROOT, "out")
    if "--out" in argv:
        i = argv.index("--out")
        out = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    glbs = os.path.join(out, "models", "glb")
    part = share.take(argv, sorted(f[:-4] for f in os.listdir(glbs) if f.endswith(".glb")))
    names = argv or part
    svg_dir, png_dir = os.path.join(out, "drawings", "svg"), os.path.join(out, "drawings", "png")
    os.makedirs(svg_dir, exist_ok=True)
    os.makedirs(png_dir, exist_ok=True)
    for name in names:
        start = time.time()
        view = FACTS.get(name, {}).get("side", "front")
        shapes, strokes = draw.draw(os.path.join(glbs, name + ".glb"), view)
        svg = os.path.join(svg_dir, name + ".svg")
        draw.to_svg(shapes, strokes, svg, ground=view != "top")      # a map has no ground under it
        draw.to_png(svg, os.path.join(png_dir, name + ".png"))
        print("DREW", name, "%.0f s" % (time.time() - start), os.path.getsize(svg) // 1024, "KB", flush=True)


main()
