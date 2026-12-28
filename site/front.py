"""The pictures of the front page on GitHub, made from finished pictures.

    python site/front.py                         after new models: the list in README.md
    python site/front.py --thumbs <folder> [--family photo.png] [--street site folder] [--walk folder] --to docs/front

groups: one card for every kind of model. family: the photo. street.gif: the moving street. walk.gif: people walking. share.jpg and icon.png: for links and tabs.
"""
import importlib.util
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
from facts import FACTS, SECTIONS  # noqa: E402

_spec = importlib.util.spec_from_file_location("site_build", os.path.join(HERE, "build.py"))
_build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_build)
SHORT, VERSION = _build.SHORT, "1.1.0"

SHOW = dict(
    people=("people_nurse_a", "people_gogo_a", "people_builder_a", "people_learner_a", "people_chef_a"), homes=("home_rondavel_thatch_a", "home_terrace_flat_b", "home_capedutch_farm_a"),
    parts=("build_wall_window_b", "build_roof_tile_a", "build_awning_a", "build_stairs_straight_a"), walls=("wall_stone_kraal_a", "wall_palisade_a", "wall_gate_sliding_a"),
    shops=("shop_salon_container_a", "shop_spaza_house_a", "shop_stall_fruit_a"), town=("town_lighthouse_a", "town_hospital_a", "town_water_tower_a"), works=("harbour_container_a", "mine_headframe_a", "mine_cart_a"),
    care=("rescue_fire_station_a", "care_stretcher_a", "care_scale_baby_a"), vehicles=("veh_taxi_minibus_a", "veh_tuktuk_a", "veh_fire_engine_a"), street=("street_robot_a", "yard_trampoline_a", "street_postbox_a", "yard_braai_halfdrum_a"),
    road=("sign_warn_antelope_a", "road_tile_roundabout_a", "road_cone_a"), food=("food_bunnychow_a", "food_potjie_a", "food_koeksister_a", "food_pineapple_a"), household=("gear_sofa_a", "gear_kettle_a", "gear_radio_a", "gear_wardrobe_a"),
    school=("school_desk_double_a", "school_swings_a", "school_chalkboard_a"), sport=("sport_wirecar_a", "sport_soccer_ball_a", "sport_table_soccer_a", "sport_surfboard_a"), celebrations=("party_marimba_a", "party_cake_balloons_a", "party_drum_a"),
    marks=("mark_tick_a", "mark_heart_a", "mark_bubble_a", "mark_pin_a"),
    animals=("animal_elephant_a", "animal_hadeda_a", "animal_lion_a", "animal_penguin_a"), plants=("nature_jacaranda_a", "nature_protea_king_a", "nature_baobab_a"), all=("animal_giraffe_a", "veh_taxi_minibus_a", "nature_jacaranda_a", "people_gogo_a", "shop_spaza_house_a", "food_pineapple_a", "animal_penguin_a", "party_drum_a"))
GROUND = dict(people="cfe5ee", homes="f3d9cf", parts="eadfce", walls="e2e4cf", shops="f7e3b5", town="d6e6cf", works="d5dcec", care="cbe8e2", vehicles="cfe0f2", street="d0e9e6", road="d9dcea", food="f8dcc4",
              household="e8daee", school="d2e3f6", sport="d3ebd6", celebrations="f5d5e2", animals="eee0c2", plants="dceacb", marks="f3e1ea", all="f7c65a")


def arg(name, usual=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else usual


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def shown(key):
    """What stands on the card of a kind. A new kind shows its first things until somebody chooses better ones."""
    if key in SHOW:
        return [n for n in SHOW[key] if n in FACTS]
    starts = next(s for _, k, s in SECTIONS if k == key)
    return [n for n in FACTS if n.split("_")[0] in starts][:4]


def cards(thumbs, to):
    """One card for every kind: a few of its things on a coloured ground."""
    for key in [k for _, k, _ in SECTIONS] + ["all"]:
        W, H = (1800 if key == "all" else 800), 400
        card = Image.new("RGBA", (W, H), rgb(GROUND.get(key, "e3e6ea")) + (255,))
        names = shown(key)
        step = W / len(names)
        size = min(1.14, 1.16 if len(names) < 4 else .98)
        for i, n in enumerate(names):
            t = Image.open(os.path.join(thumbs, n + ".webp")).convert("RGBA")
            t = t.resize((round(450 * size), round(375 * size)), Image.LANCZOS)
            solid = t.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()
            room = step * .93
            k = min(1.0, room / (solid[2] - solid[0]), 340 / (solid[3] - solid[1]))
            if k < 1:
                t = t.resize((round(t.width * k), round(t.height * k)), Image.LANCZOS)
                solid = t.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()
            x = round(step * (i + .5) - (solid[0] + solid[2]) / 2)
            y = round(H - 34 - solid[3])
            layer = Image.new("RGBA", (W, H))
            layer.paste(t, (x, y))
            card.alpha_composite(layer)
        card.convert("RGB").save(os.path.join(to, "kind_%s.jpg" % key), quality=86, optimize=True, progressive=True)
        if arg("--site"):                                          # and small ones for the website
            card.convert("RGB").resize((W // 2, 200), Image.LANCZOS).save(os.path.join(arg("--site"), "pictures", "kind_%s.webp" % key), quality=80, method=6)


def readme():
    """README.md with the list of kinds as the pack is now, three to a row, and with the addresses of address.json."""
    with open(os.path.join(HERE, "address.json"), encoding="utf-8") as f:
        at = json.load(f)
    base = at["repo"] + "/releases/download/v%s/mzansi-kit-%s-%%s.zip" % (VERSION, VERSION)
    cells = []
    for title, key, starts in SECTIONS:
        count = sum(n.split("_")[0] in starts for n in FACTS)
        cells.append('<td width="33%%" align="center"><a href="%s"><img src="docs/front/kind_%s.jpg" width="100%%" alt="%s"></a><br><b>%s</b>, %d<br><a href="%s">Download</a></td>'
                     % (base % key, key, "Some of the models: " + ", ".join(FACTS[n]["title"].lower() for n in shown(key)), SHORT.get(key, title), count, base % key))
    rows = ["<tr>\n" + "\n".join(cells[i:i + 3]) + "\n</tr>" for i in range(0, len(cells), 3)]
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        text = f.read()
    new = re.sub(r"(?s)(<!-- groups -->\n).*?(<!-- /groups -->)", lambda m: m[1] + "<table>\n" + "\n".join(rows) + "\n</table>\n" + m[2], text)
    new = re.sub(r"https://github\.com/[\w-]+/mzansi-kit(?![\w-])", at["repo"], new)
    return re.sub(r"https://[\w-]+\.github\.io/[\w-]+/", at["page"], new)


def sky(w, h):
    stops = [(0, (93, 159, 214)), (.48, (169, 208, 233)), (.82, (241, 227, 204)), (1, (241, 227, 204))]
    strip = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / h
        for (a, c), (b, d) in zip(stops, stops[1:]):
            if a <= k <= b:
                strip.putpixel((0, y), tuple(round(c[i] + (d[i] - c[i]) * (k - a) / (b - a)) for i in range(3)))
                break
    return strip.resize((w, h)).convert("RGBA")


def moving(site, to, wide=960, seconds=8.0, rate=12):
    """The street for a while, as the page shows it, cut to the lively part."""
    about = json.load(open(os.path.join(site, "street.json")))
    v, pics = about["views"]["wide"], os.path.join(site, "pictures")
    load = lambda f: Image.open(os.path.join(pics, f)).convert("RGBA")
    back, near = load("wide-back-day.webp"), load("wide-near-day.webp")
    behind = sky(v["w"], v["h"])
    behind.alpha_composite(back)
    cut = (0, 390, 2400, 1200)
    size = (wide, round(wide * (cut[3] - cut[1]) / (cut[2] - cut[0])))
    dots = lambda z: v["lens"] / 36 * v["w"] / (v["eye"][2] - z)
    movers = sorted(about["movers"], key=lambda m: m["z"])
    sheets = {m["key"]: load("s/%s-day.webp" % m["key"]) for m in movers}
    n = int(seconds * rate)
    frames = []
    for f in range(n):
        t = f / rate
        now, covered = behind.copy(), False
        for m in movers:
            if not covered and m["z"] > 4.9:
                now.alpha_composite(near); covered = True
            k = int((t + 5) / m["seconds"] * m["count"]) % m["count"] if m["count"] > 1 else 0
            one = sheets[m["key"]].crop((k % m["across"] * m["w"], k // m["across"] * m["h"], (k % m["across"] + 1) * m["w"], (k // m["across"] + 1) * m["h"]))
            span = v["w"] / dots(m["z"]) + 2 * m["w"] / dots(m["z"])         # off one side and on again at the other
            start = {"taxi": 13.0, "bakkie": -20.0, "bus": -60.0, "tuktuk": 60.0}.get(m["key"], m["start"])
            x = start + m["speed"] * t
            px, py = round(v["w"] / 2 + (x - v["eye"][0]) * dots(m["z"]) + m["left"]), v["h"] - m["bottom"] - m["h"]
            if px > v["w"] or px + m["w"] < 0:
                continue
            layer = Image.new("RGBA", now.size); layer.paste(one, (px, py)); now.alpha_composite(layer)
        if not covered:
            now.alpha_composite(near)
        frames.append(now.crop(cut).resize(size, Image.LANCZOS).convert("RGB"))
    save_gif(frames, os.path.join(to, "street.gif"), rate)


def walking(site, to, seconds=4.0, rate=15):
    """The people of the street in a row, each in their own step, on the yellow of the family photo. Goes round without a jump."""
    about = json.load(open(os.path.join(site, "street.json")))
    v, W, H, ground = about["views"]["wide"], 1200, 330, 268
    row = ["learner", "student", "driver", "parent", "wheels", "fan", "boy", "runner"]
    movers = {m["key"]: m for m in about["movers"]}
    n, frames = int(seconds * rate), []
    sheets = {k: Image.open(os.path.join(site, "pictures", "s", k + "-day.webp")).convert("RGBA") for k in row}
    for f in range(n):
        now = Image.new("RGBA", (W, H), (255, 192, 46, 255))
        for i, key in enumerate(row):
            m = movers[key]
            turns = max(1, round(seconds / m["seconds"]))
            k = int(f / n * turns * m["count"]) % m["count"]
            one = sheets[key].crop((k % m["across"] * m["w"], k // m["across"] * m["h"], (k % m["across"] + 1) * m["w"], (k // m["across"] + 1) * m["h"]))
            z = 122 / (v["lens"] / 36 * v["w"] / (v["eye"][2] - m["z"]))              # everybody at the same number of dots for a metre
            one = one.resize((round(m["w"] * z), round(m["h"] * z)), Image.LANCZOS)
            layer = Image.new("RGBA", now.size)
            layer.paste(one, (round(W * (i + .5) / len(row) - (m["body"][0] + m["body"][2]) / 2 * z), round(ground - m["body"][3] * z)))
            now.alpha_composite(layer)
        frames.append(now.convert("RGB"))
    save_gif(frames, os.path.join(to, "walk.gif"), rate)


def save_gif(frames, path, rate):
    """One palette for all pictures and no grain: small, and nothing shimmers."""
    probe = Image.new("RGB", (frames[0].width, frames[0].height * 3))
    for i in range(3):
        probe.paste(frames[len(frames) * i // 3], (0, i * frames[0].height))
    pal = probe.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out[0].save(path, save_all=True, append_images=out[1:], duration=round(1000 / rate), loop=0, optimize=False, disposal=1)
    print("%s %d pictures %.1f MB" % (os.path.basename(path), len(out), os.path.getsize(path) / 1e6))


if __name__ == "__main__":
    to = os.path.abspath(arg("--to", os.path.join(ROOT, "docs", "front")))
    os.makedirs(to, exist_ok=True)
    if arg("--thumbs"):
        cards(arg("--thumbs"), to)
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        old = f.read()
    text = readme()                                                    # always: the list and the counts come from the pack itself
    if text != old:
        with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("README.md is up to date again")
    if arg("--family"):
        im = Image.open(arg("--family")).convert("RGB")
        im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS).save(os.path.join(to, "family.jpg"), quality=88, optimize=True, progressive=True)
        k = max(1280 / im.width, 640 / im.height)                      # for links to the page, and GitHub's own small picture of the project
        big = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, y = (big.width - 1280) // 2, big.height - 640
        big.crop((x, y, x + 1280, y + 640)).save(os.path.join(to, "share.jpg"), quality=88, optimize=True)
        if arg("--site"):
            big.crop((x, y, x + 1280, y + 640)).save(os.path.join(arg("--site"), "pictures", "share.jpg"), quality=86, optimize=True)
    if arg("--site") and arg("--thumbs"):
        taxi = Image.open(os.path.join(arg("--thumbs"), "veh_taxi_minibus_a.webp")).convert("RGBA")
        taxi = taxi.crop(taxi.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox())
        icon = Image.new("RGBA", (128, 128), (247, 181, 44, 255))
        taxi.thumbnail((116, 116), Image.LANCZOS)
        icon.alpha_composite(taxi, ((128 - taxi.width) // 2, (128 - taxi.height) // 2))
        icon.save(os.path.join(arg("--site"), "pictures", "icon.png"), optimize=True)
    if arg("--street"):
        walking(arg("--street"), to)
        moving(arg("--street"), to)
    print("FRONT", sorted(os.listdir(to)))
