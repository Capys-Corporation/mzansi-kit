"""Put the preview renders on a warm background and make the contact sheets.

    venv/bin/python sheets.py [--out out] [--only name,name]

--only also makes chosen.jpg: just those things, two across, with their plain names.
"""
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from facts import FACTS, SECTIONS, section  # noqa: E402
from kit import palette  # noqa: E402

PAPER = (239, 226, 203)
PAPER_TOP = (246, 238, 222)
INK = (74, 52, 46)
SKY_TOP, SKY_LOW = (150, 196, 226), (247, 232, 208)
ORDER = list(FACTS)


def gradient(size, top, bottom):
    w, h = size
    strip = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / max(1, h - 1)
        strip.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * k) for i in range(3)))
    return strip.resize((w, h))


HAZE = 26            # the ground catches a trace of sky everywhere, which shows as a grey box


def cut_out(path):
    """A render with a clear background: the faintest haze removed, shadows kept."""
    picture = Image.open(path).convert("RGBA")
    if picture.getchannel("A").getextrema()[1] < 190:
        raise ValueError("nothing to see in " + os.path.basename(path))
    alpha = picture.getchannel("A").point(lambda a: max(0, a - HAZE) * 255 // (255 - HAZE))
    # a long shadow that runs out of the frame fades away; the thing itself (solid) is left alone
    w, h = picture.size
    fade = 70
    across = Image.new("L", (w, 1))
    across.putdata([min(255, min(x, w - 1 - x) * 255 // fade) for x in range(w)])
    down = Image.new("L", (1, h))
    down.putdata([min(255, min(y, h - 1 - y) * 255 // fade) for y in range(h)])
    edge = ImageChops.darker(across.resize((w, h)), down.resize((w, h)))
    soft = alpha.point(lambda a: 255 if a < 190 else 0)
    alpha.paste(ImageChops.multiply(alpha, edge), (0, 0), soft)
    picture.putalpha(alpha)
    return picture


def on_paper(path, top=PAPER_TOP, bottom=PAPER):
    cut = cut_out(path)
    back = gradient(cut.size, top, bottom).convert("RGBA")
    back.alpha_composite(cut)
    return back.convert("RGB")


def save_jpg(image, path, limit=390_000):
    for quality in (92, 88, 84, 80, 75, 70, 62, 55):
        image.save(path, quality=quality, optimize=True, progressive=True)
        if os.path.getsize(path) <= limit:
            return
    smaller = image.resize((int(image.width * 0.85), int(image.height * 0.85)), Image.LANCZOS)
    save_jpg(smaller, path, limit)


def sheet(pictures, path, columns=5, cell=(440, 380), background=PAPER):
    rows = (len(pictures) + columns - 1) // columns
    out = Image.new("RGB", (columns * cell[0], rows * cell[1]), background)
    pen = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=min(19, cell[0] // 19))
    for i, (label, picture) in enumerate(pictures):
        x, y = (i % columns) * cell[0], (i // columns) * cell[1]
        room = (cell[0] - 16, cell[1] - 44)
        scale = min(room[0] / picture.width, room[1] / picture.height)
        small = picture.resize((max(1, int(picture.width * scale)), max(1, int(picture.height * scale))),
                               Image.LANCZOS)
        spot = (x + (cell[0] - small.width) // 2, y + 8 + (room[1] - small.height) // 2)
        out.paste(small, spot, small if small.mode == "RGBA" else None)
        small_font, width = fitting(pen, label, font, cell[0] - 12)
        pen.text((x + (cell[0] - width) / 2, y + cell[1] - 30), label, fill=INK, font=small_font)
    save_jpg(out, path)


def fitting(pen, label, font, room):
    """The letters a label needs to stay inside its own cell, and how wide it then is."""
    width = pen.textlength(label, font=font)
    while width > room and font.size > 6:
        font = ImageFont.load_default(size=font.size - 1)
        width = pen.textlength(label, font=font)
    return font, width


def phone_sheet(renders, path, cell=(700, 610)):
    """One tall picture for a phone: two across, large pictures, plain names. Only for a choice of things: a JPG cannot
    be taller than 65 500 dots, which is 214 things."""
    out = gradient((2 * cell[0], (len(renders) + 1) // 2 * cell[1]), PAPER_TOP, PAPER).convert("RGBA")
    pen = ImageDraw.Draw(out)
    font = ImageFont.load_default(size=52)
    for i, (name, picture) in enumerate(renders):
        x, y = (i % 2) * cell[0], (i // 2) * cell[1]
        box = picture.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
        cut = picture.crop(box) if box else picture
        room = (cell[0] - 30, cell[1] - 100)
        scale = min(room[0] / cut.width, room[1] / cut.height)
        cut = cut.resize((max(1, int(cut.width * scale)), max(1, int(cut.height * scale))), Image.LANCZOS)
        out.alpha_composite(cut, (x + (cell[0] - cut.width) // 2, y + 14 + (room[1] - cut.height) // 2))
        width = pen.textlength(FACTS[name]["title"], font=font)
        pen.text((x + (cell[0] - width) / 2, y + cell[1] - 76), FACTS[name]["title"], fill=INK, font=font)
    save_jpg(out.convert("RGB"), path, 950_000)


def main():
    argv = sys.argv[1:]
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(ROOT, "out")
    raw, done = os.path.join(out, "previews", "raw"), os.path.join(out, "previews")
    palette.write_png(os.path.join(out, "textures", "colormap.png"))
    models, drawings = [], []
    for name in ORDER:
        render = os.path.join(raw, name + ".png")
        if os.path.exists(render):
            cut = cut_out(render)
            save_jpg(on_paper(render), os.path.join(done, name + ".jpg"))
            models.append((name, cut))
        drawing = os.path.join(out, "drawings", "png", name + ".png")
        if os.path.exists(drawing):
            drawings.append((name, Image.open(drawing).convert("RGBA")))
    if models:
        sheet(models, os.path.join(done, "contact_models.jpg"), columns=12, cell=(300, 260))
    if len(models) == len(ORDER):
        pictures = dict(models)
        for _, short, _ in SECTIONS:
            sheet([(FACTS[n]["title"], pictures[n]) for n in section(short)], os.path.join(done, "sheet_%s.jpg" % short), cell=(330, 290))
    if "--only" in argv:
        chosen = argv[argv.index("--only") + 1].split(",")
        phone_sheet([pair for pair in models if pair[0] in chosen], os.path.join(done, "chosen.jpg"))
    if drawings:
        sheet(drawings, os.path.join(done, "contact_drawings.jpg"), columns=12, cell=(300, 260))
    eye = os.path.join(raw, "scene_eye.png")
    if os.path.exists(eye):
        save_jpg(on_paper(eye, SKY_TOP, SKY_LOW), os.path.join(done, "scene_eye.jpg"))
    above = os.path.join(raw, "scene_above.png")
    if os.path.exists(above):
        save_jpg(Image.open(above).convert("RGB"), os.path.join(done, "scene_above.jpg"))
    print("SHEETS", len(models), "models", len(drawings), "drawings")


if __name__ == "__main__":
    main()
