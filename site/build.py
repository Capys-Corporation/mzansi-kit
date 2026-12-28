"""Put the website for the models together: plain files for GitHub Pages, or for any other web host.

    python site/build.py --from <finished build> --to <folder> [--thumbs folder] [--release address/] [--packs folder] [--films folder] [--skip names]

`--from` holds models/, drawings/, previews/raw and stats.json. `--packs` also makes the big downloads (one zip for every kind of
model and one with everything); they belong with a version on GitHub, not on the page itself.
`--films` holds the films named in page.json (mp4, too big for the project itself); without it the page is made without films.
"""
import json
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

from facts import FACTS, SECTIONS  # noqa: E402

with open(os.path.join(HERE, "address.json"), encoding="utf-8") as f:            # the one place for both addresses
    ADDRESS = json.load(f)
REPO = ADDRESS["repo"]
PAGE = ("index.html", "style.css", "app.js", "find.js", "viewer.js", "light.js", "alive.js", "street.json")
SHARED = ("archivo.woff2", "archivo-OFL.txt")                    # these and lib/ are the street page's own
SHORT = dict(people="People", homes="Homes", parts="Building parts", walls="Walls and gates", shops="Shops", town="Town and farm", works="Mine and harbour", care="Clinic and rescue",
             vehicles="Vehicles", street="Street and yard", road="Roads and signs", food="Food", household="Household", school="School", sport="Sport", celebrations="Celebrations",
             animals="Animals", plants="Plants and land", marks="Marks for adverts")
HUE = dict(people=75, homes=20, parts=45, walls=100, shops=60, town=125, works=255, care=195, vehicles=235, street=175, road=265, food=35, household=300, school=215, sport=145,
           celebrations=340, animals=85, plants=135, marks=5)
FIRST = ["veh_taxi_minibus_a", "people_gogo_a", "shop_spaza_house_a", "food_bunnychow_a", "animal_elephant_a", "nature_jacaranda_a", "party_marimba_a", "home_rondavel_thatch_a", "yard_braai_halfdrum_a",
         "people_taxi_driver_a", "animal_hadeda_a", "veh_bakkie_loaded_a", "food_koeksister_a", "street_robot_a", "nature_protea_king_a", "home_terrace_flat_b", "animal_penguin_a", "sport_wirecar_a",
         "shop_salon_container_a", "people_nurse_a", "food_potjie_a", "nature_baobab_a", "veh_tuktuk_a", "animal_cow_nguni_a"]
# other words people may type; the first part is found in a title or a file name
WORDS = {
    "phone": "mobile cellphone smartphone", "laptop": "computer notebook", "gear_tv_": "television screen", "monitor": "computer screen", "mark_": "icon symbol sign advert", "tick": "check yes done", "cross_a": "no wrong x", "pin_a": "map location", "bubble": "speech chat talk message",
    "vacuum": "hoover", "decks_dj": "turntables music", "mower": "grass cutter", "phone_public": "call box telephone",
    "taxi": "kombi van minivan public transport commuter", "bakkie": "pickup pick-up truck ute", "robot": "traffic light stoplight signal", "spaza": "tuckshop corner store convenience shop kiosk",
    "braai": "barbecue bbq grill", "veh_": "vehicle transport", "veh_car": "automobile", "takkies": "sneakers trainers shoes", "mealie": "corn maize", "hadeda": "bird", "koppie": "hill rock", "gogo": "grandmother granny old woman",
    "grandfather": "old man grandpa mkhulu", "stoep": "porch veranda", "jacaranda": "purple tree", "rondavel": "hut round house thatched", "boerewors": "sausage", "biltong": "dried meat jerky", "potjie": "pot stew cast iron",
    "pap_": "porridge maize", "vetkoek": "fried dough amagwinya magwinya", "kota": "sandwich sphatlo", "bunnychow": "curry bread", "slapchips": "fries french", "cooldrink": "soda", "naartjie": "orange", "yard_": "garden outside",
    "people_": "person human character", "learner": "pupil student child kid", "child": "kid", "toddler": "kid baby", "petrol": "gas station fuel garage", "refuse": "garbage trash rubbish waste", "bin_": "garbage trash rubbish", "bags_refuse": "garbage trash",
    "gumboots": "wellington rain boots", "fire_engine": "fire truck", "street_light": "lamp post", "standpipe": "water tap", "tap": "faucet water", "truck": "lorry", "soccer": "football", "home_": "house building", "town_": "building", "animal_": "wildlife",
    "vygie": "succulent flower", "nature_": "tree plant nature", "gear_": "furniture household", "geyser": "water heater boiler", "sosaties": "kebab skewer", "samoosas": "samosa", "melktert": "milk tart", "koeksister": "sweet braided doughnut",
    "mopane": "caterpillar worms", "morogo": "spinach greens", "flats": "apartment block", "clinic": "medical health", "hospital": "medical health", "ambulance": "emergency medical", "cash_machine": "atm bank", "tuktuk": "rickshaw auto",
    "digger": "backhoe jcb-type", "sedan": "saloon", "wall_": "fence", "palisade": "fence", "washing_line": "laundry clothesline", "suitcase": "luggage", "learners": "school", "party_": "party music celebration", "drum_a": "djembe", "wheelie": "trash can",
    "skip": "dumpster", "farm_": "agriculture", "dealer_general": "store", "flag": "", "baobab": "tree of life", "protea": "flower national", "springbok": "antelope buck", "impala": "antelope buck", "kudu": "antelope buck", "gemsbok": "oryx antelope buck",
    "wildebeest": "gnu antelope", "mast_high": "floodlight", "cell_mast": "phone tower antenna", "torch": "flashlight", "generator": "power load shedding", "inverter": "power load shedding battery", "solar": "power energy panel", "candles": "power load shedding light",
    "wirecar": "wire toy", "threetins": "game cans", "sweets": "candy", "lift": "elevator", "digger_loader": "excavator construction", "sign_": "road traffic", "road_": "street tar asphalt",
}
WORDS.update({k: "bird" for k in ("animal_hadeda", "animal_ostrich", "animal_guineafowl", "animal_penguin", "animal_chicken", "animal_hen", "animal_duck", "animal_vulture", "animal_flamingo", "animal_blue_crane",
                                  "animal_secretarybird", "animal_fish_eagle", "animal_kelp_gull", "animal_pigeon", "animal_weaver")})
WORDS["digger"] = "backhoe loader construction"
NOTE = """mzansi-kit by Capys Corporation

This model is free to use for anything, also in paid work. Please put this line in your credits:

Models: mzansi-kit by Capys Corporation, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/

If you changed the model, add "changed".
All models: %s
""" % REPO


def words(name, title):
    text = " ".join(v for k, v in WORDS.items() if k in name or k in title.lower())
    seen = set()
    return " ".join(w for w in text.split() if not (w in seen or seen.add(w)))


def pack(target, files):
    """A zip that is the same every time. `files`: (source or text, place inside)."""
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with zipfile.ZipFile(target + ".new", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for source, place in files:
            info = zipfile.ZipInfo(place, (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            if isinstance(source, bytes):
                z.writestr(info, source)
            else:
                with open(source, "rb") as f:
                    z.writestr(info, f.read())
    os.replace(target + ".new", target)
    return os.path.getsize(target)


def single(out, name):
    """What is inside the zip of one model, without the GLB that has its own button."""
    m = lambda kind, end: (os.path.join(out, "models", kind, name + "." + end), "%s.%s" % (name, end))
    return [m("fbx", "fbx"), m("obj", "obj"), m("obj", "mtl"), (os.path.join(out, "models", "fbx", "colormap.png"), "colormap.png"),
            (os.path.join(out, "drawings", "svg", name + ".svg"), name + ".svg"), (os.path.join(out, "drawings", "png", name + ".png"), name + ".png"), (NOTE.encode(), "LICENCE.txt")]


def many(out, names, top):
    """What is inside a big download: folders for every kind of file, as in the version on GitHub."""
    files = [(os.path.join(out, "models", k, n + "." + e), "%s/models/%s/%s.%s" % (top, k, n, e)) for n in names for k, e in (("glb", "glb"), ("fbx", "fbx"), ("obj", "obj"), ("obj", "mtl"))]
    files += [(os.path.join(out, "drawings", e, n + "." + e), "%s/drawings/%s/%s.%s" % (top, e, n, e)) for n in names for e in ("svg", "png")]
    files += [(os.path.join(out, "models", k, "colormap.png"), "%s/models/%s/colormap.png" % (top, k)) for k in ("fbx", "obj")]
    return files + [(NOTE.encode(), top + "/LICENCE.txt"), (os.path.join(ROOT, "LICENSE-CC-BY.txt"), top + "/LICENSE-CC-BY.txt")]


def films(book, folder, to):
    """The films of page.json onto the page. Without a folder the page has none; a film that is missing or too big stops the work."""
    if not folder:
        if book.pop("films", None):
            print("NO FILMS on this page: say where they are with --films")
        return
    os.makedirs(os.path.join(to, "films"), exist_ok=True)
    for film in book.get("films", []):
        for key, most in (("file", 25e6), ("small", 9.5e6), ("poster", 3e5), ("words", 1e5)):                    # words only for a film that has none in its picture
            if key not in film and key == "words":
                continue
            source = os.path.join(folder if key in ("file", "small") else os.path.join(HERE, "films"), os.path.basename(film[key]))
            if not 0 < os.path.getsize(source) <= most:
                raise SystemExit("%s is empty or larger than %d MB" % (source, most / 1e6))
            shutil.copy(source, os.path.join(to, film[key]))


def main(argv):
    get = lambda flag, usual=None: argv[argv.index(flag) + 1] if flag in argv else usual
    out, to = os.path.abspath(get("--from", os.path.join(ROOT, "out"))), os.path.abspath(get("--to", os.path.join(ROOT, "out", "site")))
    thumbs, packs, version = get("--thumbs"), get("--packs"), get("--version", "1.1.0")
    skip = set(filter(None, get("--skip", "").split(",")))
    names = [n for n in FACTS if n not in skip]
    stats = json.load(open(os.path.join(out, "stats.json")))
    for folder in ("m", "z", "t", "lib", "pictures"):
        os.makedirs(os.path.join(to, folder), exist_ok=True)
    for f in PAGE:
        if f != "street.json" or os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), to)
    shutil.copytree(os.path.join(HERE, "made"), os.path.join(to, "made"), dirs_exist_ok=True)
    with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
        page = f.read().replace("{{repo}}", ADDRESS["repo"]).replace("{{page}}", ADDRESS["page"])
    with open(os.path.join(to, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    for f in SHARED:
        shutil.copy(os.path.join(ROOT, "street", f), to)
    shutil.copytree(os.path.join(ROOT, "street", "lib"), os.path.join(to, "lib"), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(HERE, "pictures")):
        shutil.copytree(os.path.join(HERE, "pictures"), os.path.join(to, "pictures"), dirs_exist_ok=True)

    where = {n: next(i for i, s in enumerate(SECTIONS) if n.split("_")[0] in s[2]) for n in names}
    old = os.path.join(to, "models.json")
    before = json.load(open(old, encoding="utf-8")) if os.path.exists(old) else {}
    weigh = {m["n"]: m["c"] for m in before.get("models", [])}
    models = []
    for n in names:
        glb, box = os.path.join(out, "models", "glb", n + ".glb"), os.path.join(to, "z", n + ".zip")
        shutil.copy(glb, os.path.join(to, "m"))
        size = weigh.get(n) if os.path.exists(box) and "--fresh" not in argv else None
        size = size or pack(box, single(out, n))
        if thumbs:
            shutil.copy(os.path.join(thumbs, n + ".webp"), os.path.join(to, "t"))
        elif not os.path.exists(os.path.join(to, "t", n + ".webp")):
            from PIL import Image
            Image.open(os.path.join(out, "previews", "raw", n + ".png")).convert("RGBA").save(os.path.join(to, "t", n + ".webp"), quality=80, method=4)
        fact = FACTS[n]
        row = dict(n=n, t=fact["title"], g=where[n], z=[round(v, 3) for v in fact["size"]], k=stats[n]["triangles"], b=os.path.getsize(glb), c=size, w=words(n, fact["title"]))
        if "clips" in fact:
            row["m"] = 1
        models.append(row)

    groups, whole = [], dict(file="mzansi-kit-%s.zip" % version, bytes=before.get("all", {}).get("bytes", 0))
    for i, (title, key, _) in enumerate(SECTIONS):
        mine = [n for n in names if where[n] == i]
        file = "mzansi-kit-%s-%s.zip" % (version, key)
        size = next((g["bytes"] for g in before.get("groups", []) if g["file"] == file), 0)
        if packs:
            size = pack(os.path.join(packs, file), many(out, mine, "mzansi-kit-" + key))
        groups.append(dict(key=key, title=title, short=SHORT.get(key, title), hue=HUE.get(key, 37 * i % 360), count=len(mine), file=file, bytes=size))
    if packs:
        import release                                             # everything together is the pack's own checked download, with the guide
        target, late = os.path.join(packs, whole["file"]), [f for f in release.TEXTS if not os.path.exists(os.path.join(ROOT, f))]
        if late or skip:
            print("NOT THE REAL DOWNLOAD YET, still missing: " + ", ".join(late or sorted(skip)))
            whole["bytes"] = pack(target, many(out, names, "mzansi-kit-" + version))
        else:
            release.pack(out, version, target)
            whole["bytes"] = os.path.getsize(target)
    extra = os.path.join(HERE, "page.json")                        # the street's things, a film, examples
    book = dict(repo=REPO, release=get("--release", REPO + "/releases/download/v%s/" % version), all=whole, groups=groups, first=[n for n in FIRST if n in where], models=models,
                **(json.load(open(extra, encoding="utf-8")) if os.path.exists(extra) else dict(street={})))
    films(book, get("--films"), to)
    known = set(names)
    book["street"]["strip"] = [n for n in book["street"].get("strip", []) if n in known]
    with open(old, "w", encoding="utf-8", newline="\n") as f:
        json.dump(book, f, separators=(",", ":"), ensure_ascii=False)
    total = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(to) for f in fs)
    print("SITE %d models, %d files, %.1f MB" % (len(models), sum(len(fs) for _, _, fs in os.walk(to)), total / 1e6))


if __name__ == "__main__":
    main(sys.argv[1:])
