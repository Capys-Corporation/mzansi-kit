"""Build every model and write GLB, FBX and OBJ.

    blender -b --factory-startup -P build.py -- [--out out] [--share 0/3] [names...]
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from kit import export, light, motion, palette, share  # noqa: E402
from things import THINGS  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.join(ROOT, "out")
    if "--out" in argv:
        i = argv.index("--out")
        out = os.path.abspath(argv[i + 1])
        del argv[i:i + 2]
    part = share.take(argv, list(range(len(THINGS))))
    names = argv or [list(THINGS)[i] for i in part]
    for sub in ("models/glb", "models/fbx", "models/obj", "textures"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    texture = os.path.join(out, "textures", "colormap.png")
    palette.write_png(texture)
    # FBX and OBJ point at a picture lying beside them
    for sub in ("models/fbx", "models/obj"):
        shutil.copyfile(texture, os.path.join(out, sub, "colormap.png"))

    stats_path = os.path.join(out, "stats.json")
    stats = {}
    for name in names:
        export.clean_scene()
        mats = export.materials(os.path.join(out, "models", "fbx", "colormap.png"))
        thing = THINGS[name]()
        baked = light.bake(thing)
        export.write_all(thing, baked, mats, out)
        count = sum(len(v) for v in baked.values())
        stats[name] = {"triangles": count, "nodes": list(baked)}
        if hasattr(thing, "clips"):
            stats[name]["clips"] = {c: {"seconds": round((len(v["frames"]) - 1) / motion.FPS, 2),
                                        **{q: v[q] for q in ("speed", "seat") if q in v}} for c, v in thing.clips.items()}
        print("BUILT", name, "triangles", count, flush=True)
    share.add_to(stats_path, stats)


main()
