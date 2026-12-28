"""Put the "Build a street" page together: the page, a list of the things, their files and small pictures.

    python street/build.py [--glb out/models/glb] [--png out/drawings/png] [--to out/street] [--only-page]

Plain files, no server program: any web host, or a folder on this computer behind a small file server, can show it.
"""
import io
import json
import os
import shutil
import struct
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from facts import FACTS, SECTIONS  # noqa: E402
from kit import palette  # noqa: E402

PAGE = ("index.html", "style.css", "app.js", "street.js", "archivo.woff2", "archivo-OFL.txt", "sets")
HEIGHTS = {"build_roof_sheet_a": 2.44, "build_roof_tile_a": 2.44, "build_roof_ridge_a": 4.0, "build_roof_flat_a": 2.7,
           "build_gable_a": 2.7, "build_gable_b": 2.7, "build_awning_a": 2.05, "build_signboard_a": 2.62}


def scenes():
    """The scenes of scenes.py, without the drawing program it asks for."""
    for name in ("bpy", "preview"):
        sys.modules.setdefault(name, types.ModuleType(name))
    with open(os.path.join(ROOT, "scenes.py"), encoding="utf-8") as f:
        source = f.read()
    assert source.rstrip().endswith("\nmain()")
    space = {"__file__": os.path.join(ROOT, "scenes.py"), "__name__": "scenes"}
    exec(compile(source.rstrip()[:-len("main()")], "scenes.py", "exec"), space)
    return space


SHORT = dict(people="People", homes="Homes", parts="Building parts", walls="Walls", shops="Shops", town="Town and farm", works="Mine and harbour", care="Clinic and rescue", vehicles="Vehicles", street="Street", road="Road",
             food="Food", household="Household", school="School", sport="Sport", celebrations="Parties", animals="Animals", plants="Plants", marks="Marks")


def spots(rows):
    """Rows of a scene as the page keeps them: name, x, z, turn, height, movement."""
    return [[r[0], round(r[1], 3), round(r[2], 3), round(r[3] % 360, 1), round(r[4], 3) if not isinstance(r[4], str) else 0]
            + ([r[4]] if isinstance(r[4], str) else []) for r in rows]


def catalogue():
    things = {}
    for name, fact in FACTS.items():
        where = next(i for i, s in enumerate(SECTIONS) if name.split("_")[0] in s[2])
        row = dict(t=fact["title"], s=where, z=fact["size"])
        if fact["kind"] == "tile":
            row["tile"] = 1
        if fact.get("origin") == "end":
            row["len"] = fact["length"]
        if name in HEIGHTS:
            row["y"] = HEIGHTS[name]
        if "clips" in fact:
            row["clips"] = 1
        things[name] = row
    space = scenes()
    titles = dict(pavement="Outside the spaza", school="School yard", savanna="Savanna", feast="Family feast", parts="Two houses from parts", coast="Beach", farm="Farm", rescue="Rescue street")     # a scene without a name here is not offered on the page
    dry = lambda v: [r for r in v["things"] if r[4] >= 0 or "sea" not in v]                  # the page has no sea: leave out what floats
    starts = {k: dict(t=titles[k], ground=v["ground"][0], look=list(v["look"][:2]), frame=v["frame"], items=spots(dry(v) + v.get("people", [])))
              for k, v in space["SCENES"].items() if k in titles}
    house = space["house"]
    sets = dict(
        house=dict(t="Plastered house, iron roof", items=spots(house(0, 0, "a", "a", "sheet", ("window", "door", "window")))),
        brick=dict(t="Brick house, tiled roof", items=spots(house(0, 0, "b", "b", "tile", ("window", "door", "window")))),
        shop=dict(t="Shop with a flat roof", items=spots(house(0, 0, "b", "b", "flat", ("shopfront", "door", "shutter")))),
        crossroads=dict(t="Crossroads", items=spots([("road_tile_cross_a", 0, 0, 0, 0)] + [("road_tile_straight_a", 12 * s, 0, 0, 0) for s in (1, -1)]
                                                    + [("road_tile_straight_a", 0, 12 * s, 90, 0) for s in (1, -1)])),
        road=dict(t="Road, 36 metres", items=spots([("road_tile_straight_a", 12 * i, 0, 0, 0) for i in (-1, 0, 1)])))
    used = {r[0] for group in list(starts.values()) + list(sets.values()) for r in group["items"]}
    assert used <= set(things), used - set(things)
    return dict(sections=[SHORT.get(k, title) for title, k, _ in SECTIONS], things=things, starts=starts, sets=sets,
                colours={k: "#" + v for k, v in palette.SWATCHES})


def slim(data):
    """A model file without its own copy of the colour picture: the page loads that once. Everything else stays."""
    size = struct.unpack("<I", data[12:16])[0]
    doc, blob = json.loads(data[20:20 + size]), data[28 + size:]
    skip = {i["bufferView"] for i in doc.get("images", [])}
    picture = None
    out, views, number = bytearray(), [], {}
    for i, view in enumerate(doc["bufferViews"]):
        piece = blob[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
        if i in skip:
            picture = piece
            continue
        while len(out) % 4:
            out.append(0)
        number[i] = len(views)
        views.append(dict(view, byteOffset=len(out)))
        out += piece
    while len(out) % 4:
        out.append(0)
    doc["bufferViews"], doc["buffers"] = views, [dict(byteLength=len(out))]
    for a in doc["accessors"]:
        if "bufferView" in a:
            a["bufferView"] = number[a["bufferView"]]
    for key in ("images", "textures", "samplers"):
        doc.pop(key, None)
    for m in doc["materials"]:
        m["pbrMetallicRoughness"].pop("baseColorTexture", None)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(out)) + struct.pack("<I4s", len(text), b"JSON") + text
            + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)), picture


def main(argv):
    get = lambda flag, usual: argv[argv.index(flag) + 1] if flag in argv else os.path.join(ROOT, usual)
    glb, png, to = get("--glb", "out/models/glb"), get("--png", "out/drawings/png"), get("--to", "out/street")
    os.makedirs(to, exist_ok=True)
    for name in PAGE:
        source = os.path.join(HERE, name)
        if os.path.isdir(source):
            shutil.copytree(source, os.path.join(to, name), dirs_exist_ok=True)
        elif os.path.exists(source):
            shutil.copy(source, to)
    shutil.copytree(os.path.join(HERE, "lib"), os.path.join(to, "lib"), dirs_exist_ok=True)
    with open(os.path.join(to, "things.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(catalogue(), f, separators=(",", ":"), ensure_ascii=False)
    if "--only-page" in argv:
        return
    from PIL import Image
    for folder in ("m", "i"):
        os.makedirs(os.path.join(to, folder), exist_ok=True)
    newest, total = b"", 0
    for name in FACTS:
        with open(os.path.join(glb, name + ".glb"), "rb") as f:
            data, picture = slim(f.read())
        newest = max(newest, picture, key=len)
        total += len(data)
        with open(os.path.join(to, "m", name + ".glb"), "wb") as f:
            f.write(data)
        source = os.path.join(png, name + ".png")
        if os.path.exists(source):
            image = Image.open(source).convert("RGBA")
            image = image.crop(image.getbbox())
            image.thumbnail((150, 150), Image.LANCZOS)
            image.save(os.path.join(to, "i", name + ".webp"), quality=82)
        elif not os.path.exists(os.path.join(to, "i", name + ".webp")):
            print("NO PICTURE", name)
    Image.open(io.BytesIO(newest)).save(os.path.join(to, "colours.png"))
    print("%d things, %.1f MB of models" % (len(FACTS), total / 1e6))


if __name__ == "__main__":
    main(sys.argv[1:])
