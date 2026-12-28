"""Public buildings and big things of a town, a farm and the coast, in centimetres. Signs carry plain words, no names."""
import math
import random

from kit import mesh as m
from kit import shopletters
from things.animals import tube
from things.build import brick_box, courses, solid
from things.common import cm, metres
from things.housing import _beam, _ring, block, disc
from things.plants import _puff
from things.store import _pump


def _y(w, s):
    a, b, k = w / 2 - s / 2, w / 2 + s / 2, s * 1.18
    return [[(a, 0), (b, 0), (b, .42), (w, 1), (w - k, 1), (w / 2, .64), (k, 1), (0, 1), (a, .42)]]


def _u(w, s):
    c, i = .22, .07
    return [[(c, 0), (w - c, 0), (w, c), (w, 1), (w - s, 1), (w - s, s + i), (w - s - i, s), (s + i, s), (s, s + i), (s, 1), (0, 1), (0, c)]]


shopletters.MORE.setdefault("Y", (_y, .74))                  # two letters the shops never needed
shopletters.MORE.setdefault("U", (_u, .70))


def board(x0, x1, y0, y1, z0, z1, text, high, sw="sign_white", ink="blue", back=False, **kw):
    """A name board on a wall that looks to +z, or with the word on both sides."""
    lines = [(ink, r) for r in shopletters.word(text, (x0 + x1) / 2, (y0 + y1) / 2, high, **kw)]
    out = m.prism(m.rect(x0, y0, x1, y1), z0, z1, sw, paint_hi=dict(regions=lines))
    if back:                                                  # two boards, back to back
        half = (z0 + z1) / 2
        out = m.prism(m.rect(x0, y0, x1, y1), half, z1, sw, paint_hi=dict(regions=lines))
        out += m.rotate(m.copy(out), "y", 180, ((x0 + x1) / 2, 0, half))
    return out


def behind(faces):
    """What was made for the front wall, on the back wall: left stays left as you stand before it."""
    return m.rotate(faces, "y", 180)


def downpipe(x, eave, wall, top, foot=14, sw="sign_white", r=5, along="z"):
    """From the gutter back to the wall and down it. eave / wall: how far out the gutter and the pipe hang."""
    s = 1 if wall > 0 else -1
    pts = [(x, top, eave), (x, top - 16, eave), (x, top - 46, wall), (x, foot + 14, wall), (x, foot + 3, wall + s * 12)]
    if along == "x":
        pts = [(c, b, a) for a, b, c in pts]
    out = m.path_tube(pts, r, sw, sides=6)
    for y in (foot + 60, (foot + top) / 2):                   # the straps
        a, b = x - r - 4, x + r + 4
        q = sorted((wall - s * (r + 5), wall + s * (r + 2.4)))
        out += m.box(a, b, y, y + 5, *q, "steel") if along == "z" else m.box(*q, y, y + 5, a, b, "steel")
    return out


def aircon(x, y, z, back=False):
    """The outside half of an air conditioner on its two brackets."""
    out = m.box(x - 42, x + 42, y, y + 56, z + 6, z + 36, "sign_white", bevel=2) + disc(x - 10, y + 28, z + 34, 22, 4.4, "galv_dark", "z", 16) + disc(x - 10, y + 28, z + 38, 6, 3, "charcoal", "z", 10)
    for q in (-28, 28):
        out += m.box(x + q - 2, x + q + 2, y - 5, y + 1, z - 2, z + 36, "charcoal")
    return behind(out) if back else out


def pair(faces):
    return faces + m.mirror_x(faces)


def pane(x0, x1, y0, y1, z, frame="sign_white", glass="sky", bars=1, back=False, deep=7):
    """A window on a wall that looks to +z (or -z): frame, glass, bars, a sill."""
    s = -1 if back else 1
    q = lambda a, b: sorted((z + s * a, z + s * b))
    out = m.box(x0 - 6, x1 + 6, y0 - 6, y1 + 6, *q(-4, deep - 3), frame) + m.box(x0, x1, y0, y1, *q(-2, deep), glass)
    for i in range(1, bars + 1):
        x = x0 + (x1 - x0) * i / (bars + 1)
        out += m.box(x - 2, x + 2, y0, y1, *q(0, deep + 2.4), frame)
    return out + m.box(x0 - 12, x1 + 12, y0 - 13, y0 - 6, *q(-2, deep + 7), "concrete")


def sidewin(z0, z1, y0, y1, x, frame="sign_white", glass="sky", bars=1):
    """The same on a wall that looks to +x (x > 0) or -x."""
    f = pane(z0, z1, y0, y1, abs(x), frame, glass, bars)
    m.rotate(f, "y", 90)                                      # +z becomes +x
    for q in f:
        q.pts = [(p[0], p[1], -p[2]) for p in q.pts][::-1]
    return f if x > 0 else m.mirror_x(f)


def door(x0, x1, y1, z, sw="wood", frame="sign_white", y0=0, leaves=1, glass=None):
    out = m.box(x0 - 7, x1 + 7, y0, y1 + 7, z - 4, z + 4, frame) + m.box(x0, x1, y0, y1, z - 2, z + 7, sw)
    for i in range(leaves):
        a, b = x0 + (x1 - x0) * i / leaves, x0 + (x1 - x0) * (i + 1) / leaves
        if i:
            out += m.box(a - 1.6, a + 1.6, y0, y1, z, z + 9.4, frame)
        if glass:
            out += m.box(a + 14, b - 14, y0 + (y1 - y0) * .45, y1 - 16, z, z + 9.6, glass)
        out += m.box((b - 14 if i == 0 else a + 6), (b - 6 if i == 0 else a + 14), y0 + 96, y0 + 102, z, z + 13, "steel")
    return out


def gable(x0, x1, z0, z1, y, high, sw, over=40, thick=9, wall=None):
    """A pitched roof along x, with the end walls filled in."""
    zm = (z0 + z1) / 2
    a, h = (z1 - z0) / 2, high
    drop = over * h / a
    out = m.prism([(z0 - over, y - drop), (zm, y + h), (z1 + over, y - drop), (z1 + over, y - drop + thick), (zm, y + h + thick * 1.3), (z0 - over, y - drop + thick)], x0 - over * .6, x1 + over * .6, sw, axis="x")
    if wall:
        out += m.prism([(z0, y - 2), (z1, y - 2), (zm, y + h - .5)], x0, x1, wall, axis="x")
    return out


def ribs(x0, x1, z0, z1, y, high, sw, over=40, thick=9, step=60, r=3):
    """Lines down a sheet roof."""
    zm, a = (z0 + z1) / 2, (z1 - z0) / 2
    drop, out, n = over * high / a, [], int((x1 - x0) / step)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        for z in (z0 - over, z1 + over):
            out += _beam((x, y - drop + thick + 1.4, z), (x, y + high + thick * 1.3 + 1.4, zm), r, r * 2, sw)
    return out


def clinic():
    t = cm("town_clinic_a", 40, 1.0)
    t.add(m.box(-620, 620, 0, 14, -400, 480, "concrete"), m.box(-600, 600, 13, 300, -360, 300, "sign_white"), m.box(-603, 603, 13, 90, -363, 303, "teal"))
    t.add(gable(-600, 600, -360, 300, 300, 130, "tile", 50, 12, "sign_white"), ribs(-600, 600, -360, 300, 300, 130, "tile_dark", 50, 12, 100, 4))
    t.add(m.box(-170, 170, 286, 304, 270, 480, "teal", bevel=2), m.box(-162, 162, 303, 374, 438, 450, "teal", bevel=1.6))
    t.add(board(-150, 150, 308, 368, 448, 453, "CLINIC", 40, "sign_white", "teal", gap=.2), pair(m.tube((150, 304, 440), (150, 352, 372), 2.6, "charcoal", segments=6)))
    for x in (-155, 155):
        t.add(m.tube((x, 14, 462), (x, 290, 462), 8, "sign_white", segments=10), m.box(x - 14, x + 14, 13, 30, 448, 476, "teal"))
    t.add(door(-90, 90, 224, 303, "sky", y0=14, leaves=2, glass="lamp_white"))
    for x in (-500, -340, 240, 400):
        t.add(pane(x, x + 100, 130, 230, 300, bars=1))
    t.add(sidewin(-200, -60, 130, 230, 600), sidewin(60, 200, 130, 230, -600), sidewin(-240, -120, 130, 230, -600))
    # the back: a staff door under its own little roof, high wash room windows, an air conditioner, a tank for when the taps run dry
    t.add(behind(door(-60, 40, 224, 363, "teal", y0=14, glass="lamp_white")), m.box(-80, 100, 252, 262, -430, -356, "teal", bevel=2), pair(m.box(46, 52, 228, 253, -400, -362, "teal")))
    t.add(m.box(-60, 80, 13, 26, -399.4, -362, "concrete_dark"))
    for x, w, y in ((-520, 100, 130), (-340, 100, 130), (180, 50, 176), (270, 50, 176)):
        t.add(pane(x, x + w, y, 230, -360, bars=1 if w > 60 else 0, back=True))
    t.add(aircon(130, 176, 360, back=True), m.box(376, 560, 13, 30, -398, -362 - 1, "concrete_dark"))
    for z in (354, -414):                                     # gutters, and a pipe at every corner
        t.add(m.box(-628, 628, 270, 286, z - 8, z + 8, "sign_white", bevel=2))
        for x in (-570, 570):
            t.add(downpipe(x, z, 311 if z > 0 else -371, 276))
    t.add(m.prism([(480, 0), (900, 0), (480, 14)], -90, 90, "concrete", axis="x"), pair(m.tube((84, 0, 860), (84, 92, 860), 3, "steel", segments=8) + m.tube((84, 12, 500), (84, 104, 500), 3, "steel", segments=8) + m.tube((84, 4, 680), (84, 98, 680), 3, "steel", segments=8) + m.tube((84, 92, 866), (84, 104, 494), 3.4, "steel", segments=8) + m.tube((84, 52, 860), (84, 62, 500), 2.4, "steel", segments=6)))
    for x in (-430, 330):                                     # benches where people wait
        t.add(m.box(x - 90, x + 90, 52, 58, 386, 432, "blue", bevel=1), m.box(x - 90, x + 90, 72, 104, 384, 390, "blue", bevel=1), *[m.box(x + s * 74 - 4, x + s * 74 + 4, 13, 53, 390, 428, "steel") + m.box(x + s * 74 - 4, x + s * 74 + 4, 13, 100, 388, 394, "steel") for s in (-1, 1)])
    return metres(t)


def hall():
    t = cm("town_hall_community_a", 40, 1.0)
    edge = lambda y: max(0.0, (y - 440) / 200 * 500)
    look = dict(course=30, long=84, joint=3.2, inset=.4, share=.13)
    face = lambda seed, holes=(): courses(1000, 640, holes=holes, left=edge, right=lambda y: 1000 - edge(y), seed=seed, **look)
    body = solid([(0, 0), (1000, 0), (1000, 440), (500, 640), (0, 440)], "brick", paint=face(3, [(500, 502, 70), (240, 760, 300, 420)]), behind=face(9), z0=-740, z1=480, inside="brick", ends=courses(1220, 440, seed=6, **look))
    t.add(m.box(-520, 520, 0, 20, -760, 640, "concrete"), m.move(body, -500, 19, 0))
    for s in (1, -1):
        t.add(m.prism([(0, 676), (s * 560, 450), (s * 560, 436), (0, 657)][::s], -780, 520, "galv", axis="z"))
        for i in range(14):
            z = -760 + 98 * i
            t.add(_beam((0, 678, z), (s * 560, 452, z), 5, 6, "steel"))
        for i in range(5):
            t.add(sidewin(-660 + 210 * i, -560 + 210 * i, 190, 370, s * 500, bars=2), m.box(*sorted((s * 499, s * 530)), 19, 420, -510 + 210 * i - 24, -510 + 210 * i + 24, "brick_dark") if i < 4 else [])
        t.add(m.box(*sorted((s * 552, s * 568)), 424, 441, -778, 518, "sign_white", bevel=2))
        for z in (-712, 452):
            t.add(downpipe(z, s * 556, s * 511, 428, 20, along="x"))
    t.add(m.box(-260, 260, 330, 352, 470, 640, "cream", bevel=3), m.box(-256, 256, 351, 424, 600, 616, "cream", bevel=2), board(-240, 240, 360, 416, 614, 619, "COMMUNITY HALL", 31, "tank_green", "lamp_white", gap=.17))
    for x in (-230, -80, 80, 230):
        t.add(m.tube((x, 20, 612), (x, 332, 612), 14, "cream", segments=12), m.box(x - 20, x + 20, 19, 40, 592, 632, "cream"), m.box(x - 19, x + 19, 316, 332, 593, 631, "cream"))
    t.add(door(-110, 110, 250, 480, "tank_green", "cream", 20, 2, "sky"), pair(pane(180, 300, 150, 270, 480, bars=2)), disc(0, 520, 476, 60, 12, "cream", "z", 20), disc(0, 520, 480, 48, 14, "sky", "z", 20), m.box(-3, 3, 470, 570, 490, 497, "cream"), m.box(-50, 50, 517, 523, 490, 497.4, "cream"))
    for i in range(2):
        t.add(m.box(-300, 300, 0, 14 - 7 * i, 630, 680 + 40 * i, "concrete_dark"))
    # the back: the stage door on its steps, high windows over the stage, a vent in the gable, the hose reel
    t.add(behind(door(-80, 80, 260, 740, "tank_green", "cream", 60, 2)), m.box(-130, 130, 19, 61, -757, -738, "concrete_dark"), m.box(-110, 110, 288, 300, -776, -736, "cream", bevel=2))
    for x in (-400, 280):
        t.add(pane(x, x + 120, 290, 390, -740, bars=2, back=True))
    t.add(m.box(-60, 60, 470, 550, -746, -736, "cream"), *[m.prism([(-740, 484 + 16 * i), (-752, 476 + 16 * i), (-752, 480 + 16 * i), (-740, 488 + 16 * i)], -50, 50, "galv_dark", axis="x") for i in range(4)])
    t.add(m.box(-250, -180, 110, 180, -756, -738, "red", bevel=2), behind(disc(215, 145, 754, 24, 4.4, "sign_white", "z", 16)), aircon(-250, 200, 740, back=True))
    return metres(t)


def library():
    t = cm("town_library_a", 40, 1.0)
    t.add(m.box(-600, 600, 0, 12, -400, 460, "concrete"), m.box(-560, 560, 11, 380, -360, 300, "ochre"), m.box(-580, 580, 376, 404, -380, 440, "sign_white", bevel=3), m.box(-300, 300, 403, 500, -260, 180, "ochre"), m.box(-316, 316, 498, 520, -276, 196, "sign_white", bevel=3))
    t.add(m.box(-540, 540, 60, 350, 296, 306, "interior"), m.box(-540, 540, 60, 350, 300, 309, "sky"))
    for i in range(10):
        x = -540 + 120 * i
        t.add(m.box(x - 5, x + 5, 54, 356, 296, 322, "sign_white"))
    for i, sw in enumerate(("red", "yellow", "teal", "purple", "orange", "blue", "pink")):       # tall coloured posts like the backs of books
        for s in (-1, 1):
            t.add(m.box(s * (250 + 44 * i) - 17, s * (250 + 44 * i) + 17, 11, 378, 392, 424, sw, bevel=2))
    t.add(m.box(-130, 130, 11, 300, 300, 334, "charcoal"), m.box(-110, -4, 14, 284, 330, 344, "sky"), m.box(4, 110, 14, 284, 330, 344, "sky"), pair(m.box(12, 18, 110, 180, 340, 354, "steel")))
    t.add(board(-190, 190, 418, 486, 178, 190, "LIBRARY", 44, "sign_white", "navy", gap=.22), pair(sidewin(-300, 200, 130, 330, 560, bars=4)), pane(-440, -200, 130, 330, -360, bars=2, back=True), pane(200, 440, 130, 330, -360, bars=2, back=True))
    for z in (-160, 60):                                      # skylights
        t.add(m.box(-120, 120, 518, 540, z - 60, z + 60, "galv", bevel=3), m.prism([(z - 50, 538), (z + 50, 538), (z + 50, 546), (z - 50, 560)], -110, 110, "sky", axis="x"))
    # the back: a door for the staff and the book crates, a flap to bring books back, pipes, two air conditioners
    t.add(behind(door(-60, 40, 226, 360, "charcoal", y0=12, glass="sky")), m.box(-90, 110, 250, 262, -396, -356, "sign_white", bevel=2), m.box(-70, 90, 11, 24, -398, -358, "concrete_dark"))
    t.add(behind(m.box(80, 150, 110, 160, 356, 366, "teal", bevel=1) + m.box(88, 142, 136, 150, 362, 368.4, "black") + m.box(92, 138, 132, 137, 364, 374, "steel")), aircon(500, 250, 360, back=True), aircon(-500, 250, 360, back=True))
    for x in (-540, 540):
        t.add(m.tube((x, 14, -367), (x, 380, -367), 6, "sign_white", segments=7), m.box(x - 16, x + 16, 346, 378, -380, -356, "sign_white", bevel=2))
    return metres(t)


def flats():
    t = cm("home_flats_a", 40, 1.0)
    floor, n = 280, 4
    t.add(m.box(-820, 820, 0, 14, -420, 540, "concrete"), m.box(-800, 800, 13, floor * n + 14, -400, 260, "cream"), m.box(-820, 820, floor * n + 10, floor * n + 60, -420, 280, "brick_light", bevel=3))
    for k in range(n):
        y = 14 + floor * k
        if k:
            t.add(m.box(-800, 802, y - 12, y + 8, 256, 400, "concrete"), m.box(-800, 802, y + 80, y + 88, 390, 398, "teal"), m.box(-800, 802, y + 8, y + 16, 390, 398, "teal"), m.box(-798, -790, y + 80, y + 88, 258, 392, "teal"))
            for i in range(25):
                t.add(m.box(-797 + 66.4 * i, -791 + 66.4 * i, y + 8, y + 84, 391, 397, "teal"))
            for i in range(3):
                t.add(m.box(-797, -791, y + 8, y + 84, 285 + 36 * i, 291 + 36 * i, "teal"))
        for i in range(4):
            x = -780 + 400 * i
            t.add(door(x + 30, x + 116, y + 204, 262, ("brick", "blue", "tank_green", "ochre")[(i + k) % 4], y0=y))
            t.add(pane(x + 180, x + 310, y + 90, y + 200, 260, bars=1))
            t.add(pane(x + 90, x + 230, y + 90, y + 200, -400, bars=1, back=True), pane(x + 300, x + 350, y + 140, y + 200, -400, bars=0, back=True))
        for z in (-300, 0):                                   # the end wall, and the back wall of the gallery at its far end
            t.add(sidewin(z, z + 110, y + 90, y + 200, -800, bars=1))
    for x in (-790, -400, 0, 400, 790):
        t.add(m.box(x - 12, x + 12, 13, floor * n + 12, 378, 402, "cream"))
    for i in range(4):                                        # the waste pipes of the bathrooms run down the back
        x = -780 + 400 * i + 272
        t.add(m.tube((x, 10, -411), (x, floor * n + 90, -411), 7, "sign_white", segments=6), *[m.box(x - 4, x + 32, 14 + floor * k + 118, 14 + floor * k + 125, -416, -398, "sign_white") for k in range(n)])
    for z in (-370, 200):
        t.add(m.tube((-812, 10, z), (-812, floor * n + 20, z), 7, "sign_white", segments=6))
    # the stairs: a brick tower at the end, open to the front on every half landing
    top = floor * n + 80
    x0, x1, z0, z1 = 800, 1076, -240, 402
    t.add(brick_box(x0, x1, 0, top, z0, z1, seed=70, course=62, long=160, joint=4, inset=.4, share=.12, sides="front back left"), m.box(x0 - 8, x1 + 14, top - 2, top + 18, z0 - 12, z1 + 14, "brick_light", bevel=3))
    for k in range(n):
        y = 14 + floor * k
        a, b = x0 + 44, x1 - 44
        t.add(m.box(a - 10, b + 10, y + (0 if not k else 72), y + 224, z1 - 4, z1 + 3, "sign_white"), m.box(a, b, y + (0 if not k else 80), y + 216, z1 - 2, z1 + 6, "interior"))
        if k:                                                 # the flight behind it, a rail in front
            t.add(m.box(a, b, y + 134, y + 142, z1, z1 + 14, "teal"), *[m.box(a + 12 + 40.9 * i, a + 18 + 40.9 * i, y + 78, y + 136, z1 + 3, z1 + 12, "teal") for i in range(5)], m.box(a - 10, b + 10, y + 66, y + 80, z1 - 2, z1 + 16, "concrete"))
        for i in range(6):
            q = (a + 24 * i, b - 24 * i)[k % 2]
            t.add(m.box(*sorted((q, q + (30, -30)[k % 2])), y + 84 + 21 * i, y + 105 + 21 * i, z1 + 1, z1 + 8.4, "concrete") if k else [])
        t.add(sidewin(-120, -40, y + 80, y + 200, x1, bars=1), sidewin(200, 280, y + 80, y + 200, x1, bars=1), pane(x0 + 88, x1 - 88, y + 80, y + 200, z0, bars=1, back=True))
    for x in (-500, 200):                                     # things on the roof
        t.add(m.lathe([(0, 0), (70, 0), (74, 20), (74, 120), (50, 146), (0, 150)], 16, "tank_green", at=(x, floor * n + 58, -160), exact=True))
    t.add(m.tube((500, floor * n + 40, 0), (500, floor * n + 260, 0), 3, "steel", segments=7), *[m.tube((440, floor * n + 170 + 28 * i, 0), (560, floor * n + 170 + 28 * i, 0), 2, "steel", segments=6) for i in range(3)])
    return metres(t)


def canopy():
    t = cm("town_petrol_canopy_a", 40, 1.0)
    t.add(m.box(-760, 760, 520, 600, -420, 420, "sign_white", bevel=4), m.box(-770, 770, 536, 566, -430, 430, "sand", bevel=2), m.box(-750, 750, 512, 522, -410, 410, "galv"))
    word = board(-150, 150, 526, 594, 426, 434, "PETROL", 40, "charcoal", "yellow", gap=.2)
    t.add(word, behind(m.copy(word)))
    pump = _pump("sand")
    for f in pump:
        f.pts = [(100 * a, 100 * b, 100 * c) for a, b, c in f.pts]
    m.rotate(pump, "y", 90)                                   # the cars stop on either side of the island
    for x in (-420, 420):
        t.add(m.box(x - 34, x + 34, 0, 514, -34, 34, "sign_white", bevel=4), m.box(x - 90, x + 90, 0, 18, -270, 270, "concrete", bevel=3), m.box(x - 40, x + 40, 17, 110, -40, 40, "charcoal", bevel=2), m.box(x - 60, x + 60, 494, 514, -60, 60, "galv", bevel=3))
        for z in (-150, 150):
            t.add(m.move(m.copy(pump), x, 17.8, z))
        for z in (-248, 248):
            for q in (-66, 66):
                t.add(m.tube((x + q, 10, z), (x + q, 104, z), 7, "yellow", segments=10), m.tube((x + q, 66, z), (x + q, 82, z), 9.2, "black", segments=10))
        t.add(m.lathe([(0, 17), (17, 17), (20, 84), (0, 84)], 12, "tank_green", at=(x + 62, 0, 0)), m.lathe([(0, 83), (21, 83), (19, 92), (0, 96)], 12, "charcoal", at=(x + 62, 0, 0)), m.box(x - 78, x - 48, 17, 46, -14, 14, "blue", bevel=2))
        for z in (-240, 240):
            t.add(m.box(x - 60, x + 60, 502, 514, z - 26, z + 26, "lamp_white"))
    for z in (-240, 240):
        t.add(m.box(-60, 60, 502, 514, z - 26, z + 26, "lamp_white"))
    return metres(t)


def _sheet(ring, z0, z1, sw):
    """A flat wall of sheet iron."""
    return m.prism(ring, z0, z1, sw)


def barn():
    """A farm shed as they stand all over the platteland: a steel frame on a low brick wall, sheet iron, a red iron roof with
    two wind turners, a sliding door in the end and two open bays down one side."""
    t = cm("farm_barn_a", 40, 1.2)
    W, E, slope, Z0, Z1 = 420, 545, .235, -600, 560
    roof = lambda x: E + slope * (W - abs(x))
    skin, frame_ = "cream", "charcoal"
    look = dict(course=20, long=62, joint=2.6, inset=.4, share=.16)
    t.add(m.box(-436, 436, 0, 14, Z0 - 20, Z1 + 20, "concrete"), m.prism([(Z1 + 20, 0), (Z1 + 98, 0), (Z1 + 20, 14)], -230, 230, "concrete_dark", axis="x"))
    # brick to waist height, sheet iron above it
    t.add(brick_box(-428, -404, 13, 133, Z0 - 8, Z1 + 8, seed=80, **look), brick_box(404, 428, 13, 133, -6, Z1 + 8, seed=84, **look), brick_box(-405, 405, 13, 133, Z0 - 8, Z0 + 16, seed=88, sides="front back", **look))
    for x0, x1 in ((-405, -206), (206, 405)):
        t.add(brick_box(x0, x1, 13, 133, Z1 - 16, Z1 + 8, seed=int(92 + x0), sides="front back " + ("left" if x0 < 0 else "right"), **look))
    t.add(m.box(-W, -W + 8, 130, E + 2, Z0, Z1, skin), m.box(W - 8, W, 130, E + 2, 0, Z1, skin))
    t.add(m.prism([(-W + 7, 130), (W - 7, 130), (W - 7, roof(W - 7)), (0, roof(0)), (-W + 7, roof(W - 7))], Z0, Z0 + 8, skin))
    t.add(m.prism([(-W + 7, 130), (-206, 130), (-206, 404), (206, 404), (206, 130), (W - 7, 130), (W - 7, roof(W - 7)), (0, roof(0)), (-W + 7, roof(W - 7))], Z1 - 8, Z1, skin))
    for i in range(1, 18):                                    # the ribs of the sheets
        z = Z0 + (Z1 - Z0) * i / 18
        t.add(m.box(-W - 2.6, -W + 1, 132, E - 8, z - 3, z + 3, skin))
        if z > 10:
            t.add(m.box(W - 1, W + 2.6, 132, E - 8, z - 3, z + 3, skin))
    for i in range(-6, 7):
        x = 64 * i
        t.add(m.box(x - 3, x + 3, 132, roof(x) - 6, Z0 - 2.6, Z0 + 1, skin), m.box(x - 3, x + 3, 420 if abs(x) < 210 else 132, roof(x) - 6, Z1 - 1, Z1 + 2.6, skin))
    # the frame: seen in the open bays and through the door
    for z in (Z0 + 14, -300, -8, 280):
        t.add(m.box(-W + 7, -W + 25, 13, E, z - 9, z + 9, frame_), _beam((-W + 8, E - 14, z), (0, roof(0) - 16, z), 16, 24, frame_), _beam((W - 8, E - 14, z), (0, roof(0) - 16, z), 16, 24, frame_))
        t.add(m.box(W - 20, W, 13, E + 2, z - 9, z + 9, frame_) if z < 0 else m.box(W - 25, W - 7, 13, E, z - 9, z + 9, frame_))
    t.add(m.box(W - 16, W - 2, E - 34, E, Z0 + 4, 2, frame_))
    for x in (-280, -140, 140, 280):                          # purlins
        t.add(m.box(x - 5, x + 5, roof(x) - 13, roof(x) + 2, Z0 + 4, Z1 - 4, "galv_dark"))
    # the roof
    for s in (1, -1):
        t.add(m.prism([(0, roof(0) - 1), (0, roof(0) + 7), (s * 458, roof(458) + 7), (s * 458, roof(458) - 1)][::-s], Z0 - 40, Z1 + 40, "maroon"))
        for i in range(29):
            z = Z0 - 36 + 44 * i
            t.add(_beam((0, roof(0) + 7.6, z), (s * 458, roof(458) + 7.6, z), 5, 6, "maroon"))
        t.add(m.box(*sorted((s * 455, s * 468)), roof(458) - 14, roof(458) + 1, Z0 - 38, Z1 + 38, "galv", bevel=2))
        for z in ((Z0 + 30, Z1 - 30) if s < 0 else (Z1 - 30,)):
            t.add(downpipe(z, s * 461, s * 436, roof(458) - 8, 14, "galv", along="x"))
    t.add(m.prism([(-30, roof(30) + 9), (0, roof(0) + 13), (30, roof(30) + 9), (30, roof(30) + 13), (0, roof(0) + 19), (-30, roof(30) + 13)], Z0 - 41, Z1 + 41, "maroon"))
    for z in (-330, 260):                                     # wind turners let the heat out
        t.add(m.lathe([(0, 654), (17, 654), (17, 668), (0, 668)], 12, "galv_dark", at=(0, 0, z)), m.lathe([(0, 666), (14, 667), (25, 674), (27, 682), (22, 691), (10, 696), (0, 697)], 14, "galv", at=(0, 0, z), smooth=False, exact=True))
    # two doors on a rail, one pushed open
    t.add(m.box(-222, 424, 404, 418, Z1 - 2, Z1 + 30, "galv_dark"))
    for x0, x1 in ((-212, 4), (200, 416)):
        z = Z1 + (12 if x0 < 0 else 13)
        t.add(m.box(x0, x1, 20, 402, z, z + 7, "tank_green"), *[m.box(x0 + 27 * k - 3, x0 + 27 * k + 3, 32, 392, z + 6, z + 10, "tank_green") for k in range(1, 8)])
        t.add(m.frame(x0 + 7, x1 - 7, 27, 395, z - 2, z + 12, 7, "tank_rib"), m.box(x0 + 2, x1 - 2, 196, 208, z - 1.6, z + 11.6, "tank_rib"))
        for x in (x0 + 40, x1 - 40):
            t.add(m.box(x - 5, x + 5, 396, 426, z + 2, z + 21.6, "charcoal"))
        t.add(m.box(*((x1 - 22, x1 - 16) if x0 < 0 else (x0 + 16, x0 + 22)), 150, 190, z + 5, z + 20, "charcoal"))
    # what a shed is for: bales, a drum, feed bags
    bale = lambda x, y, z, turn=0: m.move(m.rotate(m.box(-55, 55, 0, 44, -26, 26, "ochre", bevel=5) + m.box(-28, -24, -.0 + 1, 46, -28, 28, "thatch") + m.box(24, 28, 1, 46, -28, 28, "thatch"), "y", turn), x, y, z)
    for k, (x, y, z, turn) in enumerate(((300, 13, -90, 90), (300, 13, -205, 90), (244, 13, -90, 90), (244, 13, -205, 90), (272, 56, -92, 90), (272, 56, -206, 90), (188, 13, -150, 90), (272, 99, -150, 90), (-60, 13, 300, 0), (60, 13, 300, 0), (0, 56, 300, 0))):
        t.add(bale(x, y, z, turn))
    for x, z, sw in ((330, -400, "blue"), (268, -420, "red"), (310, -470, "blue")):
        t.add(m.lathe([(0, 13), (29, 13), (29, 40), (30.4, 42), (29, 44), (29, 70), (30.4, 72), (29, 74), (29, 100), (0, 100)], 12, sw, at=(x, 0, z)))
    # the back: a small door and two windows; two more down the long side
    t.add(behind(door(90, 180, 220, 600, "tank_green", "sign_white", 14)), m.box(-196, -74, 13, 24, -619, -600, "concrete_dark"))
    for x in (60, 240):
        t.add(pane(x, x + 110, 190, 290, Z0, "sign_white", "interior", 1, back=True))
    t.add(sidewin(-420, -300, 190, 290, -W, "sign_white", "interior"), sidewin(140, 260, 190, 290, -W, "sign_white", "interior"), sidewin(220, 340, 190, 290, W, "sign_white", "interior"))
    return metres(t)


def silo():
    t = cm("farm_silo_a", 40, 1.0)
    rod = lambda a, b, r, sw: m.tube(a, b, r, sw, segments=4, smooth=False, exact=True)
    for x, r, h in ((-260, 230, 900), (250, 230, 900)):
        t.add(m.lathe([(0, 0), (r + 16, 0), (r + 16, 24), (0, 24)], 24, "concrete", at=(x, 0, 0)), m.lathe([(0, 20), (r, 20), (r, h), (r + 10, h), (r + 10, h + 14), (60, h + 160), (0, h + 160)], 24, "galv", at=(x, 0, 0), colours=["galv", "galv", "steel", "steel", "steel", "steel"]))
        for i in range(8):
            t.add(m.lathe([(r - 2, 0), (r + 4, 5), (r - 2, 10)], 24, "steel", at=(x, 120 + 100 * i, 0)))
        for i in range(12):                                   # the seams of the cone
            a = math.tau * (i + .5) / 12
            c, q = math.sin(a), math.cos(a)
            t.add(rod((x + (r + 6) * c, h + 16, (r + 6) * q), (x + 58 * c, h + 161, 58 * q), 3.4, "steel"))
        t.add(m.lathe([(0, h + 150), (56, h + 150), (50, h + 184), (0, h + 190)], 14, "red", at=(x, 0, 0)), m.box(x - 42, x + 42, 24, 210, r - 20, r + 12, "steel", bevel=2), m.box(x - 34, x + 34, 34, 200, r + 4, r + 17, "galv_dark"), m.box(x + 18, x + 26, 100, 130, r + 14, r + 24, "charcoal"))
        for q in (-15, 15):                                   # a ladder with feet against the wall
            t.add(rod((x + q - 100, 22, r + 2), (x + q - 100, h + 60, r + 2), 2.6, "yellow"), *[rod((x + q - 100, y, r - 40), (x + q - 100, y, r + 2), 2, "yellow") for y in (160, 460, 760)])
        for i in range(24):
            t.add(rod((x - 116, 50 + 37 * i, r + 2), (x - 84, 50 + 37 * i, r + 2), 2, "yellow"))
        # behind: the fan that blows air through the grain, and the pipe it comes out of
        t.add(m.box(x - 60, x - 4, 24, 84, -r - 36, -r + 12, "steel", bevel=3), m.lathe([(0, -9), (32, -9), (32, 9), (0, 9)], 14, "red", at=(x - 32, 62, -r - 14), axis="x"), m.lathe([(0, 8), (22, 8), (22, 12), (0, 12)], 12, "charcoal", at=(x - 32, 62, -r - 14), axis="x"))
        t.add(m.tube((x + 90, 330, -r + 50), (x + 90, 90, -r - 16), 11, "steel", segments=8), m.box(x + 72, x + 108, 60, 96, -r - 34, -r + 4, "galv_dark", bevel=2), m.box(x + 84, x + 96, 0, 62, -r - 22, -r - 10, "steel"))
    # the lift: grain goes in at the hopper, up the tall leg and over to the caps
    X = 560
    t.add(_beam((-260, 1100, 0), (250, 1100, 0), 60, 40, "red"), m.box(X - 26, X + 26, 20, 1120, -34, 34, "red"), m.box(X - 36, X + 40, 1084, 1150, -44, 44, "steel", bevel=6), m.box(X - 44, X + 44, 0, 74, -48, 48, "steel", bevel=4))
    t.add(m.box(X + 30, X + 62, 1100, 1134, -16, 16, "blue", bevel=3), _beam((X - 20, 1112, 0), (262, 1088, 0), 36, 36, "red"))
    for y in (330, 700):                                      # stays to the silo wall
        t.add(m.box(470, X - 20, y, y + 10, -30, -20, "steel"), m.box(470, X - 20, y, y + 10, 20, 30, "steel"))
    for q in (-13, 13):
        t.add(rod((X + 34, 74, q), (X + 34, 1090, q), 2.4, "yellow"), *[rod((X + 20, y, q), (X + 34, y, q), 2, "yellow") for y in (300, 600, 900)])
    for i in range(24):
        t.add(rod((X + 34, 100 + 41 * i, -14), (X + 34, 100 + 41 * i, 14), 1.8, "yellow"))
    part, rows = m.new_part(), []                             # an open hopper, wide at the top
    ring = lambda w, y, dx=0: [(X + 100 + dx - w, y, -w), (X + 100 + dx + w, y, -w), (X + 100 + dx + w, y, w), (X + 100 + dx - w, y, w)]
    rows = [ring(20, 44), ring(58, 104), ring(58, 116), ring(52, 116), ring(16, 58)]
    fs = [rows[0][::-1], rows[-1]] + [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for a, b in zip(rows, rows[1:]) for k in range(4)]
    hop = m.outward([m.Face(f, "steel", 0, "main", False, part) for f in fs])
    t.add(hop, m.box(X + 86, X + 114, 57, 80, -14, 14, "ochre"), m.box(X + 30, X + 84, 40, 58, -14, 14, "steel"), *[m.box(X + 100 + a * 44 - 4, X + 100 + a * 44 + 4, 0, 100, b * 44 - 4, b * 44 + 4, "charcoal") for a in (-1, 1) for b in (-1, 1)])
    return metres(t)


def greenhouse():
    t = cm("farm_greenhouse_a", 50, 1.0)
    arch = lambda r, h: [(r * math.cos(math.pi * i / 12), h * math.sin(math.pi * i / 12) ** .8) for i in range(13)]
    for i in range(8):
        z = -490 + 140 * i
        t.add(m.path_tube([(x, y, z) for x, y in arch(250, 260)], 4, "galv", sides=7, up=(0, 0, 1)))
    a, b = arch(250, 260), arch(246, 256)
    for i in range(12):
        q = [a[i], a[i + 1], b[i + 1], b[i]]
        t.add(m.prism(q[::-1] if m._area2(q) < 0 else q, -486, 486, "glass", axis="z", mat="glass"))
    rnd = random.Random(12)
    for x in (-128, 0, 128):                                  # tomatoes on their stakes, in three beds
        t.add(m.box(x - 40, x + 40, 0, 16, -460, 460, "bark", bevel=3))
        for i in range(9):
            z, turn, big = -420 + 105 * i + rnd.uniform(-7, 7), rnd.uniform(0, 6), rnd.uniform(.88, 1.08)
            t.add(m.tube((x + 3, 12, z), (x + 3, 134, z), 2.2, "wood", segments=5))
            for k, (h, rx, ry) in enumerate(((48, 32, 36), (84, 27, 36))):
                t.add(_puff(x, h * big, z, rx * big, ry * big, ("leaf", "leaf_dark")[(i + k) % 2], i + 40 * k + int(x) + 300, 1))
            for k in range(4):
                c, h, r = turn + 1.9 * k, (40, 58, 84, 96)[k], (31, 29, 27, 25)[k]
                t.add(m.blob((x + r * .93 * big * math.cos(c), h * big, z + r * .93 * big * math.sin(c)), (6.4, 6.4, 6.4), "red" if (i + k) % 5 else "lime", subdiv=0, jitter=.02, smooth=True))
    for z in (-490, 490):
        t.add(m.box(-54, 54, 0, 6, z - 4, z + 4, "wood"), m.box(-54, 54, 196, 204, z - 4, z + 4, "wood"), pair(m.box(48, 56, 0, 204, z - 4, z + 4, "wood")), m.tube((-234, 120, z), (-50, 120, z), 3, "galv", segments=6), m.tube((50, 120, z), (234, 120, z), 3, "galv", segments=6))
    return metres(t)


def coop():
    """A hen house on legs with a wire run: the hens go down their little ladder into the run."""
    t = cm("farm_chicken_coop_a", 40, .5)
    under = lambda z: 150 + 39 * (z + 116) / 232              # the iron slopes to the back
    t.add(m.prism([(-96, 50), (96, 50), (96, under(96) + 2), (-96, under(-96) + 2)], -90, 60, "wood", axis="x"))
    t.add(m.prism([(-116, 150), (116, 189), (116, 194), (-116, 155)], -104, 74, "galv", axis="x"))
    for i in range(8):
        t.add(m.prism([(-116, 153), (116, 192), (116, 197), (-116, 158)], -101 + 24 * i, -96 + 24 * i, "galv", axis="x"))
    for i in range(9):                                        # strips over the joints of the boards
        x = -86 + 17.75 * i
        t.add(m.box(x - 2.4, x + 2.4, 48, under(-96) - 1, -98.4, -94, "wood"), m.box(x - 2.4, x + 2.4, 48, under(96) - 1, 94, 98.4, "wood"))
        z = -90 + 22.5 * i
        t.add(m.box(-92.4, -88, 48, under(z) - 1, z - 2.4, z + 2.4, "wood"), m.box(58, 62.4, 48, under(z) - 1, z - 2.4, z + 2.4, "wood") if abs(z) > 24 else [])
    for x in (-84, 54):
        for z in (-90, 90):
            t.add(m.box(x - 5, x + 5, 0, 52, z - 5, z + 5, "wood_dark"))
    # the hole and the ladder, inside the run
    t.add(m.box(55, 63, 52, 104, -17, 17, "interior"), m.box(58, 66, 50, 110, -23, -16, "wood_dark"), m.box(58, 66, 50, 110, 16, 23, "wood_dark"), m.box(58, 66, 103, 111, -23, 23, "wood_dark"), _beam((62, 52, 0), (152, 3, 0), 32, 4, "wood_dark"))
    for i in range(6):
        q = (i + .6) / 6.4
        x, y = 62 + 90 * q, 52 - 49 * q
        t.add(_beam((x, y + 2.6, -14), (x, y + 2.6, 14), 4, 3, "wood"))
    # a hatch to clean it, a vent under the eave, the nest box with its own lid
    t.add(m.frame(-46, 34, 66, 146, 94, 101.4, 6, "wood_dark"), m.box(-41, 29, 71, 141, 94, 99.4, "sand"), m.box(18, 25, 100, 112, 98, 104, "charcoal"), *[m.box(-50, -38, y, y + 6, 98, 103.6, "charcoal") for y in (78, 128)])
    t.add(m.box(-60, 30, 118, 140, -101, -94, "wood_dark"), *[m.box(-56 + 13.2 * i, -52 + 13.2 * i, 121, 137, -103, -99, "galv") for i in range(7)])
    t.add(m.box(-126, -88, 66, 104, -66, 66, "wood_dark"), m.prism([(-130, 102), (-86, 114), (-86, 119), (-130, 107)], -72, 72, "galv", axis="z"))
    for x in (66, 160, 260):                                  # the run
        for z in (-96, 96):
            t.add(m.box(x - 3, x + 3, 0, 124, z - 3, z + 3, "wood_dark"))
    for z in (-96, 96):
        t.add(m.box(66, 263, 120, 126, z - 3, z + 3, "wood_dark"), m.box(66, 263, 2, 8, z - 3, z + 3, "wood_dark"))
    for y in (2, 120):
        t.add(m.box(257, 263, y, y + 6, -96, 96, "wood_dark"))
    t.add(m.box(63, 69, 120, 126, -96, 96, "wood_dark"), m.box(257, 263, 0, 124, -3, 3, "wood_dark"))
    wire = lambda a, b: m.tube(a, b, .9, "galv", segments=4)
    for i in range(1, 13):                                    # wire netting on every side, and over the top against hawks
        x = 66 + 14.9 * i
        t.add(wire((x, 6, -96), (x, 122, -96)), wire((x, 6, 96), (x, 122, 96)))
        z = -96 + 14.8 * i
        t.add(wire((260, 6, z), (260, 122, z)))
        if i % 2:
            t.add(wire((x, 124, -96), (x, 124, 96)), wire((66, 124, z), (260, 124, z)))
    for i in range(6):
        y = 22 + 17 * i
        t.add(wire((66, y, -96), (260, y, -96)), wire((66, y, 96), (260, y, 96)), wire((260, y, -96), (260, y, 96)))
    t.add(m.lathe([(0, 0), (18, 0), (21, 7), (18, 7), (16, 3), (0, 3)], 14, "red", at=(206, 0, 46)), m.lathe([(0, 0), (17, 0), (17, 5), (12, 5), (12, 26), (4, 33), (0, 33)], 14, "blue", at=(212, 0, -40)))
    return metres(t)


def lighthouse():
    t = cm("town_lighthouse_a", 40, 1.2)
    rows = [(0, 0), (330, 0), (330, 60), (260, 64)]
    bands = 6
    for i in range(bands + 1):
        rows.append((256 - 96 * i / bands, 66 + 1500 * i / bands))
    t.add(m.lathe(rows + [(0, 1566)], 20, "sign_white", colours=["concrete", "concrete", "concrete", "sign_white"] + [("red", "sign_white")[i % 2] for i in range(bands)] + ["sign_white"]))
    t.add(m.lathe([(0, 1560), (220, 1580), (224, 1604), (0, 1604)], 20, "charcoal"), m.lathe([(0, 1600), (116, 1600), (116, 1660), (0, 1660)], 16, "sign_white"), m.lathe([(0, 1658), (100, 1658), (100, 1800), (0, 1800)], 12, "glass", mat="glass"), m.lathe([(0, 1658), (34, 1658), (50, 1700), (50, 1740), (30, 1780), (0, 1784)], 12, "lamp_white"), m.lathe([(0, 1796), (130, 1796), (126, 1812), (60, 1880), (14, 1900), (0, 1900)], 16, "red"), m.blob((0, 1914, 0), (20, 20, 20), "charcoal", smooth=True), m.tube((0, 1920, 0), (0, 2010, 0), 4, "charcoal", segments=7))
    for i in range(12):
        a = math.tau * i / 12
        t.add(m.tube((101 * math.sin(a), 1658, 101 * math.cos(a)), (101 * math.sin(a), 1800, 101 * math.cos(a)), 4, "charcoal", segments=6))
    for i in range(16):
        a = math.tau * i / 16
        t.add(m.tube((212 * math.sin(a), 1600, 212 * math.cos(a)), (212 * math.sin(a), 1700, 212 * math.cos(a)), 4, "sign_white", segments=6))
    for y in (1650, 1700):
        t.add(_ring(0, y, 0, 212, 4, "sign_white", "y", 24))
    t.add(m.box(-60, 60, 60, 260, 200, 268, "sign_white", bevel=4), m.box(-44, 44, 62, 236, 260, 274, "tank_green"), m.box(-80, 80, 0, 62, 300, 380, "concrete"), m.box(-80, 80, 0, 32, 378, 440, "concrete"))
    for y, r in ((560, 222), (960, 197), (1330, 173)):
        t.add(m.box(-24, 24, y, y + 70, r - 26, r + 6, "sign_white"), m.box(-16, 16, y + 8, y + 62, r - 10, r + 12, "interior"))
    return metres(t)


def water_tower():
    t = cm("town_water_tower_a", 40, 1.2)
    t.add(m.lathe([(0, 0), (260, 0), (260, 40), (0, 40)], 20, "concrete_dark"), m.lathe([(0, 30), (150, 30), (110, 300), (100, 900), (130, 1160), (0, 1160)], 20, "concrete"), m.lathe([(0, 1140), (130, 1150), (420, 1400), (470, 1540), (470, 1680), (440, 1720), (0, 1800)], 24, "concrete"), m.lathe([(464, 1552), (478, 1552), (478, 1652), (464, 1652)], 24, "sky"))
    for i in range(16):
        a = math.tau * i / 16
        t.add(_beam((134 * math.sin(a), 1156, 134 * math.cos(a)), (424 * math.sin(a), 1398, 424 * math.cos(a)), 14, 24, "concrete_dark"))
    t.add(m.box(-44, 44, 36, 240, 90, 150, "concrete"), m.box(-36, 36, 40, 226, 144, 156, "blue"), m.lathe([(0, 1780), (50, 1780), (50, 1820), (0, 1830)], 12, "galv"), m.tube((0, 1820, 0), (0, 1960, 0), 4, "steel", segments=7), m.blob((0, 1966, 0), (10, 10, 10), "lamp_red", smooth=True))
    # Handrails round the inspection walk, with a hatch on the high side.
    t.add(m.lathe([(362, 1716), (451, 1716), (451, 1736), (362, 1736)], 24, "concrete_dark"),
          m.box(-70, 70, 1740, 1820, -320, -200, "concrete"),
          m.box(-78, 78, 1815, 1830, -328, -192, "blue", bevel=4))
    for i in range(20):
        a = math.tau * i / 20
        x, z = 433 * math.sin(a), 433 * math.cos(a)
        t.add(m.tube((x, 1730, z), (x, 1840, z), 4, "charcoal", segments=4))
    for y in (1785, 1840):
        t.add(_ring(0, y, 0, 433, 4, "charcoal", "y", 40, 4))
    # External riser and overflow, tied back to the stem.
    for x, r, sw in ((-48, 12, "galv_dark"), (48, 18, "blue")):
        t.add(m.tube((x, 30, -158), (x, 1204, -158), r, sw, segments=10))
        for y in (265, 595, 925):
            t.add(m.box(x - 9, x + 9, y, y + 14, -160, -70, "concrete_dark"),
                  m.tube((x, y - 3, -158), (x, y + 17, -158), r + 5, "charcoal", segments=8))
    for i in range(3):
        t.add(m.box(-75 - i * 4, 75 + i * 4, 0, 40 - 13 * i, 230 + 34 * i, 265 + 34 * i, "concrete", bevel=2))
    t.add(m.box(-70, 70, 230, 247, 113, 192, "concrete_dark", bevel=3))
    return metres(t)


def cell_mast():
    t = cm("town_cell_mast_a", 40, 1.0)
    t.add(m.box(-92, 231, 0, 8, -92, 92, "concrete_dark"), m.lathe([(0, 0), (70, 0), (70, 30), (0, 30)], 12, "concrete"), m.tube((0, 28, 0), (0, 2400, 0), 26, "galv", segments=14, r1=13))
    for i in range(8):                                        # the bolts of the foot plate
        a = math.tau * i / 8
        t.add(m.tube((46 * math.sin(a), 28, 46 * math.cos(a)), (46 * math.sin(a), 40, 46 * math.cos(a)), 4, "steel", segments=6))
    t.add(m.lathe([(0, 28), (56, 28), (56, 34), (0, 34)], 14, "galv"))
    for y in (2080, 2300):
        t.add(m.lathe([(8, 0), (70, 0), (70, 8), (8, 8)], 14, "steel", at=(0, y - 60, 0)))
        for i in range(3):
            a = math.tau * i / 3 + (.5 if y > 2200 else 0)
            for d in (-.34, .34):
                x, z = 84 * math.sin(a + d), 84 * math.cos(a + d)
                t.add(m.move(m.rotate(m.box(-12, 12, -80, 80, -6, 6, "sign_white", bevel=2), "y", math.degrees(a)), x, y, z), *[m.tube((x, y + h, z), (x * .1, y + h, z * .1), 3, "steel", segments=6) for h in (-50, 50)])
                t.add(m.path_tube([(x * .97, y - 78, z * .97), (x * .8, y - 100, z * .8), (x * .2, y - 116, z * .2)], 2, "black", sides=5))
    for y, a in ((1900, .4), (1790, 2.6)):                    # the round drums that talk to the next mast
        d = m.lathe([(0, 0), (14, 0), (14, 14), (40, 18), (40, 40), (0, 44)], 18, "sign_white", axis="z", at=(0, 0, 8), colours=["charcoal", "charcoal", "charcoal", "charcoal", "sign_white"])
        t.add(m.move(m.rotate(d, "y", math.degrees(a)), 0, y, 0))
    t.add(m.tube((0, 2396, 0), (0, 2520, 0), 3, "steel", segments=6), m.blob((0, 2526, 0), (8, 10, 8), "lamp_red", smooth=True))
    for i in range(22):                                       # climbing irons, from above a man's reach
        t.add(m.tube((-20, 300 + 72 * i, 24.4 - i * .36), (20, 300 + 72 * i, 24.4 - i * .36), 2, "steel", segments=5))
    t.add(m.path_tube([(33, 34, 0), (29, 60, 0), (12, 2030, 0)], 4, "black", sides=6, up=(0, 0, 1)))
    # the cabinets on their slab, a cable tray to the mast
    t.add(m.box(90, 222, 7, 20, -60, 50, "concrete"), m.box(96, 156, 19, 190, -50, 40, "sign_white", bevel=3), m.box(168, 216, 19, 150, -50, 40, "sign_white", bevel=3), m.box(104, 148, 34, 176, 38, 44, "galv"), m.box(174, 210, 34, 136, 38, 44, "galv"), m.box(20, 100, 60, 68, -10, 10, "steel"))
    for x, y0, y1 in ((104, 150, 170), (174, 110, 130)):
        t.add(*[m.box(x + 6, x + 30, y0 + 7 * i, y0 + 3 + 7 * i, 42, 46.4, "charcoal") for i in range(3)])
    t.add(m.box(140, 145, 96, 110, 42, 48, "charcoal"), m.box(202, 207, 78, 92, 42, 48, "charcoal"))
    # a palisade fence all round, its gate in front of the cabinets
    x0, x1, z1 = -88, 227, 88
    pale = lambda x, z, side: m.prism([(-4, 9), (4, 9), (4, 196), (0, 206), (-4, 196)], -1.5, 1.5, "charcoal") if side else m.prism([(-4, 9), (4, 9), (4, 196), (0, 206), (-4, 196)], -1.5, 1.5, "charcoal", axis="x")
    for s in (-1, 1):
        for y in (40, 170):
            t.add(m.box(x0, x1, y - 3, y + 3, *sorted((s * z1, s * (z1 - 5))), "charcoal"))
        for i in range(17):
            t.add(m.move(pale(0, 0, 1), x0 + 8 + 18.7 * i, 0, s * z1))
        for x in (x0, 70, x1) + ((158,) if s > 0 else ()):
            t.add(m.box(x - 4, x + 4, 0, 200, s * (z1 - 4) - 4, s * (z1 - 4) + 4, "charcoal"))
    for x in (x0, x1):
        for y in (40, 170):
            t.add(m.box(x - 2.5, x + 2.5, y - 3, y + 3, -z1, z1, "charcoal"))
        for i in range(9):
            t.add(m.move(pale(0, 0, 0), x + (2 if x > 0 else -2), 0, -76 + 19 * i))
    t.add(m.box(146, 156, 96, 112, z1 - 2, z1 + 5, "steel"), m.box(86, 122, 120, 152, z1 + 1, z1 + 4, "yellow"))
    return metres(t)


def wind_turbine():
    t = cm("town_wind_turbine_a", 50, 1.4)                    # a small one, for a game's scale: the big ones stand 100 m tall
    t.add(m.lathe([(0, 0), (190, 0), (190, 40), (0, 40)], 18, "concrete"), m.tube((0, 36, 0), (0, 3000, 0), 100, "sign_white", segments=18, r1=56), m.box(-28, 28, 40, 240, 84, 104, "galv", bevel=2))
    t.add(m.prism([(-260, 2990), (120, 2990), (140, 3030), (140, 3110), (110, 3150), (-240, 3140), (-270, 3100)], -66, 66, "sign_white", axis="x", bevel=14), m.lathe([(0, 0), (62, 0), (58, 60), (30, 116), (0, 130)], 16, "sign_white", at=(0, 3070, 146), axis="z"), m.tube((0, 3070, 130), (0, 3070, 160), 40, "charcoal", segments=12))
    for i in range(3):
        blade = tube([(0, 30, 0), (0, 160, 0), (6, 360, 4), (4, 900, 10), (0, 1480, 26)], [(22, 22), (30, 20), (62, 13), (36, 7), (8, 2)], "sign_white", 12, 3, helper=(.24, 0, 1))
        t.add(m.move(m.rotate(blade, "z", 20 + 120 * i), 0, 3070, 186))
    t.add(m.blob((0, 3164, -200), (16, 18, 16), "lamp_red", smooth=True))
    return metres(t)


def footbridge():
    """A town footbridge: planks on two steel beams, railings with a brace in every bay, concrete steps at both ends."""
    t = cm("town_footbridge_a", 40, 1.0)
    Y, E, steel = 112, 500, "tank_green"
    n = 32
    for i in range(n):
        z = -E + 2 * E * i / n
        t.add(m.box(-108, 108, Y - 7, Y, z + .8, z + 2 * E / n - .8, "wood", tone=(-.05, .04, 0, -.08, .02)[i * 3 % 5]))
    for x in (-86, 86):                                       # the two beams, as steel I sections
        t.add(m.prism([(x - 9, Y - 44), (x + 9, Y - 44), (x + 9, Y - 40), (x + 2.4, Y - 39), (x + 2.4, Y - 11), (x + 9, Y - 10), (x + 9, Y - 5), (x - 9, Y - 5), (x - 9, Y - 10), (x - 2.4, Y - 11), (x - 2.4, Y - 39), (x - 9, Y - 40)], -E - 24, E + 24, steel))
    bays = 8
    for i in range(bays + 1):
        z = -E + 6 + (2 * E - 12) * i / bays
        t.add(pair(m.box(98, 106, Y - 30, 230, z - 4, z + 4, steel)), m.box(-104, 104, Y - 30, Y - 20, z - 5, z + 5, steel) if i % 2 == 0 else pair(m.box(84, 104, Y - 30, Y - 20, z - 5, z + 5, steel)))
        if i < bays:
            z2 = z + (2 * E - 12) / bays
            lo, hi = (Y + 16, 192) if i % 2 else (192, Y + 16)
            t.add(pair(_beam((102, lo, z), (102, hi, z2), 5, 4, steel)))
    for y, h in ((226, 8), (190, 5), (Y + 12, 6)):
        t.add(pair(m.box(98 if y < 220 else 95, 106 if y < 220 else 109, y, y + h, -E + 2, E - 2, steel)))
    for z in (-190, 190):                                     # two legs with a cross beam
        t.add(pair(m.tube((80, 10, z), (80, Y - 42, z), 9, steel, segments=10)), m.box(-112, 112, Y - 56, Y - 43, z - 9, z + 9, steel), pair(m.box(58, 102, 0, 14, z - 22, z + 22, "concrete")), _beam((-80, 20, z), (80, Y - 58, z), 6, 6, steel), _beam((80, 20, z), (-80, Y - 58, z), 6, 5, steel))
    for s in (-1, 1):
        t.add(m.box(-124, 124, 0, Y - 43, *sorted((s * (E - 8), s * (E + 34))), "concrete"), m.box(-124, 124, Y - 44, Y - 2, *sorted((s * (E + 6), s * (E + 34))), "concrete"))
        steps, deep = 6, 27
        prof = [(s * (E + 33), 0), (s * (E + 33), Y - 2)]
        for i in range(steps):
            y, z = (Y - 2) * (steps - i) / steps, s * (E + 34 + deep * i)
            prof += [(z, y), (z + s * deep, y)]
        prof = [prof[0]] + prof[2:] + [(s * (E + 34 + deep * steps), 0)]
        t.add(m.prism(prof if m._area2(prof) > 0 else prof[::-1], -110, 110, "concrete", axis="x"))
        end = E + 34 + deep * steps
        t.add(pair(m.prism([(s * (E + 33), 0), (s * end, 0), (s * end, 26), (s * (E + 33), Y + 8)][::s], 106, 124, "concrete_dark", axis="x")))
        t.add(pair(m.path_tube([(102, 230, s * (E - 6)), (112, 226, s * (E + 34)), (112, 134, s * (end - 26)), (112, 134, s * (end - 8))], 4, steel, sides=7)))
        for q in (E + 40, (E + 40 + end - 22) / 2, end - 22):
            k = (q - E - 34) / (end - 26 - E - 34)
            t.add(pair(m.box(109, 115, 20, 226 - 92 * min(k, 1), s * q - 3, s * q + 3, steel)))
    return metres(t)


def platform():
    t = cm("town_station_platform_a", 40, 1.0)
    t.add(m.box(-900, 900, 0, 100, -260, 260, "concrete"), m.box(-900, 900, 98, 108, -260, 200, "concrete_dark"), m.box(-900, 900, 98, 109, 199, 230, "yellow"), m.box(-900, 900, 98, 108, 229, 264, "concrete"))
    for x in (-600, 0, 600):
        t.add(m.box(x - 12, x + 12, 106, 420, -72, -48, "teal"), _beam((x, 404, -60), (x, 440, 170), 14, 14, "teal"), _beam((x, 404, -60), (x, 440, -220), 14, 14, "teal"))
    t.add(m.prism([(-240, 446), (-60, 414), (190, 446), (190, 456), (-60, 424), (-240, 456)], -760, 760, "galv", axis="x"))
    for i in range(16):
        x = -750 + 100 * i
        t.add(_beam((x, 459, -240), (x, 427, -60), 5, 5, "steel"), _beam((x, 427, -60), (x, 459, 190), 5, 5, "steel"))
    for x in (-300, 300):
        t.add(m.box(x - 120, x + 120, 146, 154, -40, 10, "wood", bevel=1), m.box(x - 120, x + 120, 176, 206, -46, -38, "wood", bevel=1), *[m.box(x + s * 96 - 5, x + s * 96 + 5, 106, 180, -44, 6, "charcoal") for s in (-1, 1)])
    t.add(board(-160, 160, 330, 390, -12, 0, "STATION", 38, "sign_white", "navy", back=True, gap=.2), pair(m.tube((120, 386, -6), (120, 432, -6), 3, "charcoal", segments=6)))
    # behind: palisades on a brick wall with piers, and the pipes of the roof
    t.add(brick_box(-896, 896, 0, 96, -270, -258, unit=100, course=24, long=66, joint=3, share=.14, sides="back", seed=31))
    for i in range(12):
        x = -888 + 161.4 * i
        t.add(m.box(x - 12, x + 12, 0, 112, -276, -262, "concrete"), m.box(x - 5, x + 5, 106, 290, -254, -244, "charcoal"))
    for a, b in ((-888, 0), (0, 888)):
        for y in (140, 256):
            t.add(m.box(a, b, y, y + 7, -252, -247, "charcoal"))
        for i in range(31):
            x = a + 14 + (b - a - 28) * i / 30
            t.add(m.prism([(x - 4.5, 112), (x + 4.5, 112), (x + 4.5, 280), (x, 292), (x - 4.5, 280)], -255, -251, "charcoal"))
    for x in (-600, 600):
        t.add(m.path_tube([(x + 60, 452, -236), (x + 60, 440, -236), (x + 16, 390, -76), (x + 16, 116, -76)], 5, "sign_white", sides=6))
    t.add(m.box(-764, 764, 444, 460, -250, -236, "sign_white", bevel=2))
    t.add(m.prism([(900, 0), (1500, 0), (900, 100)], -260, 260, "concrete", axis="z"), m.box(-6, 6, 384, 396, -8, -4, "charcoal"))
    t.add(m.lathe([(0, 106), (24, 106), (28, 170), (30, 172), (0, 172)], 14, "tank_green", at=(60, 0, -20)))
    return metres(t)


def _rail(points, high=16):
    """One steel rail along a line on the ground: rusty, with a bright head."""
    prof = [(-6, 0), (6, 0), (6, 2), (1.6, 4), (1.6, 11), (3.6, 13), (3.6, high), (-3.6, high), (-3.6, 13), (-1.6, 11), (-1.6, 4), (-6, 2)]
    part, rows = m.new_part(), []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        d = m.norm((b[0] - a[0], 0, b[2] - a[2]))
        rows.append([(p[0] + q * d[2], p[1] + y, p[2] - q * d[0]) for q, y in prof])
    n = len(prof)
    fs = [(rows[0][::-1], "bark"), (rows[-1], "bark")] + [([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], "galv" if k == 6 else "bark") for a, b in zip(rows, rows[1:]) for k in range(n)]
    return m.outward([m.Face(f, sw, 0.0, "main", False, part) for f, sw in fs])


def _bed(points, wide=170, high=22, seed=5, step=36):
    """The ballast: broken stone, so its top is rough. The two ends are smooth, and pieces laid end to end fit."""
    line = [points[0]]
    for a, b in zip(points, points[1:]):
        k = max(1, round(math.dist(a, b) / step))
        line += [tuple(a[c] + (b[c] - a[c]) * i / k for c in range(3)) for i in range(1, k + 1)]
    rnd, part, rows = random.Random(seed), m.new_part(), []
    across = [(-1, 0), (-.88, .52), (-.76, 1), (-.52, 1), (-.27, 1), (0, 1), (.27, 1), (.52, 1), (.76, 1), (.88, .52), (1, 0)]
    for i, p in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d, rough = m.norm((b[0] - a[0], 0, b[2] - a[2])), 0 < i < len(line) - 1
        row = []
        for q, y in across:
            inner = rough and 0 < y
            x, h, g = q * wide + (rnd.uniform(-9, 9) if inner else 0), y * high + (rnd.uniform(-4.5, 1.6) if inner else 0), rnd.uniform(-9, 9) if inner else 0
            row.append((p[0] + x * d[2] + g * d[0], h, p[2] - x * d[0] + g * d[2]))
        rows.append(row)
    n, fs = len(across), []
    for a, b in zip(rows, rows[1:]):
        for k in range(n - 1):
            q = [a[k], a[k + 1], b[k + 1], b[k]]
            c = rnd.random() < .5
            fs += [m.Face(f, "concrete_dark", rnd.uniform(-.26, .02), "main", False, part) for f in (([q[0], q[1], q[2]], [q[0], q[2], q[3]]) if c else ([q[0], q[1], q[3]], [q[1], q[2], q[3]]))]
        fs.append(m.Face([a[-1], a[0], b[0], b[-1]], "concrete_dark", 0, "main", False, part))
    return m.outward(fs + [m.Face(rows[0][::-1], "concrete_dark", -.1, "main", False, part), m.Face(rows[-1], "concrete_dark", -.1, "main", False, part)])


def _sleeper():
    """A concrete sleeper with the clips that hold the rails, lying across the middle."""
    out = m.prism([(-105, 12), (105, 12), (105, 28), (40, 28), (30, 26), (-30, 26), (-40, 28), (-105, 28)], -12, 12, "concrete")
    for s in (-1, 1):
        for q in (-9.4, 9.4):
            out += m.box(s * (GAUGE + 3.6) + q - 5, s * (GAUGE + 3.6) + q + 5, 26, 32.4, -4.5, 4.5, "charcoal")
    return out


GAUGE = 53.4                                                  # half of 1.067 m: the Cape gauge of South African railways


def rail_straight():
    t = cm("road_rail_straight_a", 40, .8)
    t.add(_bed([(0, 0, -400), (0, 0, 400)]), *[_rail([(s * (GAUGE + 3.6), 27, -400), (s * (GAUGE + 3.6), 27, 400)]) for s in (-1, 1)])
    for i in range(12):
        t.add(m.move(_sleeper(), 0, 0, -366.7 + 66.67 * i))
    return metres(t)


def rail_curve():
    t = cm("road_rail_curve_a", 40, .8)
    R = 1500                                                  # 30 degrees; two of them turn a train by 60
    line = lambda r, y: [(R - r * math.cos(math.radians(30 * i / 10)), y, r * math.sin(math.radians(30 * i / 10))) for i in range(11)]
    t.add(_bed(line(R, 0)), *[_rail(line(R + s * (GAUGE + 3.6), 27)) for s in (-1, 1)])
    for i in range(11):
        a = 30 * (i + .5) / 11
        q = m.rotate(_sleeper(), "y", a)
        t.add(m.move(q, R - R * math.cos(math.radians(a)), 0, R * math.sin(math.radians(a))))
    lo = [min(p[i] for fs in t.nodes.values() for f in fs for p in f.pts) for i in (0, 2)]
    hi = [max(p[i] for fs in t.nodes.values() for f in fs for p in f.pts) for i in (0, 2)]
    for fs in t.nodes.values():
        m.move(fs, -(lo[0] + hi[0]) / 2, 0, -(lo[1] + hi[1]) / 2)
    return metres(t)


def level_crossing():
    t = cm("road_rail_crossing_a", 40, .8)
    t.add(_bed([(0, 0, -400), (0, 0, -346)]), _bed([(0, 0, 346), (0, 0, 400)], seed=6), *[_rail([(s * (GAUGE + 3.6), 27, -400), (s * (GAUGE + 3.6), 27, 400)]) for s in (-1, 1)])
    t.add(m.box(-76, 76, 0, 27.6, -348, 348, "charcoal"))         # under the rails, from side to side
    W, D = 330, 350
    for s in (-1, 1):
        # the ramp of tar, painted flat and then bent up to the rails: yellow at the edges, white between the lanes, a stop line
        top = lambda x: 4 + 35 * (400 - abs(x)) / (400 - 70)
        q = lambda x0, x1, z0, z1: m.rect(x0, z0, x1, z1) if s > 0 else m.rect(-x1, -z1, -x0, -z0)
        lines = [("yellow", [q(90, 398, -338, -328)]), ("yellow", [q(90, 398, 328, 338)]), ("sign_white", [q(92, 312, -5, 5)]), ("sign_white", [q(330, 356, 6, 320)]), ("sign_white", [q(366, 398, -5, 5)])]
        a, b = sorted((s * 70, s * 400))
        ramp = m.prism(m.rect(a, -D, b, D), 0, 1, "charcoal", axis="y", paint_hi=dict(regions=lines))
        for f in ramp:
            f.pts = [(x, y * top(x), z) for x, y, z in f.pts]
        t.add(ramp)
        # a boom over the left lane as you come, and two red lamps on a post
        x, z = s * 260, s * 420
        t.add(m.box(x - 22, x + 22, 0, 12, z - 22, z + 22, "concrete"), m.tube((x, 10, z), (x, 330, z), 7, "sign_white", segments=10), m.box(x - 18, x + 18, 80, 126, z - 16, z + 16, "charcoal", bevel=2))
        lamp = m.box(-46, 46, 222, 260, -5, 5, "black", bevel=2) + disc(-26, 241, 4, 14, 5, "lamp_red", "z", 14) + disc(26, 241, 4, 14, 5, "lamp_red", "z", 14)
        cross = m.rotate(m.box(-60, 60, -9, 9, 4, 11, "sign_white"), "z", 32) + m.rotate(m.box(-60, 60, -9, 9, 9, 15, "sign_white"), "z", -32) + m.rotate(m.box(-52, -44, -9, 9, 14, 17.6, "red") + m.box(44, 52, -9, 9, 14, 17.6, "red"), "z", -32)
        g = lamp + m.move(cross, 0, 300, 0)
        t.add(m.move(m.rotate(g, "y", 90 * s), x, 0, z))
        L = 380
        for i in range(8):
            a, b = -30 + L * i / 8, -30 + L * (i + 1) / 8
            t.add(m.box(x + s * 26 - 4, x + s * 26 + 4, 100, 110, *sorted((z - s * a, z - s * b)), ("red", "sign_white")[i % 2]))
        t.add(m.tube((x + s * 14, 105, z), (x + s * 34, 105, z), 9, "steel", segments=10))
    for s in (-1, 1):
        t.add(m.move(_sleeper(), 0, 0, s * 378))
    t.add(m.prism([(-46, 20), (46, 20), (44, 39), (-44, 39)], -350, 350, "charcoal", axis="z"))
    return metres(t)


def jetty():
    t = cm("town_jetty_a", 40, .8)
    for i in range(30):
        t.add(m.box(-120, 120, 130, 138, -600 + 40 * i, -563 + 40 * i, ("wood", "wood", "wood_dark")[i % 3]))
    t.add(pair(m.box(84, 100, 112, 131, -598, 598, "wood_dark")))
    for i in range(6):
        z = -560 + 224 * i
        t.add(pair(m.tube((104, 0, z), (104, 178, z), 12, "bark", segments=10) + m.lathe([(0, 176), (13, 176), (11, 184), (0, 186)], 10, "sign_white", at=(104, 0, z))), m.box(-104, 104, 96, 112, z - 8, z + 8, "wood_dark"))
        if i < 5:
            t.add(pair(m.path_tube([(104, 160, z + 224 * k / 6) if k in (0, 6) else (104, 160 - 26 * math.sin(math.pi * k / 6), z + 224 * k / 6) for k in range(7)], 2.4, "cream", sides=6)))
    t.add(pair(m.box(22, 30, 131, 137, 580, 605, "steel") + m.box(22, 30, 114, 120, 594, 605, "steel")), pair(m.tube((26, 20, 604), (26, 200, 604), 3, "steel", segments=8)), *[m.tube((-26, 34 + 24 * i, 604), (26, 34 + 24 * i, 604), 2.4, "steel", segments=7) for i in range(6)], _ring(-60, 146, 520, 28, 7, "orange", "y", 18, 8))
    return metres(t)


def beach_huts():
    """A row of four wooden huts to change in, each in its own plain colour."""
    t = cm("town_beach_huts_a", 40, .9)
    for i, (sw, trim) in enumerate((("red", "yellow"), ("teal", "sign_white"), ("yellow", "blue"), ("purple", "pink"))):
        x = -330 + 220 * i
        t.add(m.box(x - 90, x + 90, 40, 230, -100, 80, sw), m.prism([(x - 90, 229), (x + 90, 229), (x + 90, 234), (x, 310), (x - 90, 234)], -100, 80, sw, axis="z"))
        # strips over the joints of the boards, all round; a shutter and a vent at the back
        for k in range(8):
            q = -82 + 23.4 * k
            t.add(m.box(x + q - 2.4, x + q + 2.4, 42, 230 + .8 * (82 - abs(q)), -102.4, -98, sw), m.box(x + q - 2.4, x + q + 2.4, 42, 230 + .8 * (82 - abs(q)), 78, 82.4, sw) if abs(q) > 44 else [])
        for k in range(6):
            for s in (-1, 1):
                t.add(m.box(*sorted((x + s * 88, x + s * 92.4)), 42, 228, -94 + 33 * k - 2.4, -94 + 33 * k + 2.4, sw))
        t.add(m.frame(x - 34, x + 34, 128, 190, -107, -98, 6, trim), m.box(x - 29, x + 29, 133, 185, -105, -98, sw), m.box(x - 31, x + 31, 156, 162, -108, -99, trim), m.box(x - 16, x + 16, 226, 244, -106, -98, trim))
        for s in (-1, 1):
            t.add(m.prism([(x, 322), (x + s * 112, 226), (x + s * 112, 214), (x, 308)][::s], -120, 110, trim, axis="z"), m.box(x + s * 80 - 6, x + s * 80 + 6, 0, 42, -92, -80, "wood_dark"), m.box(x + s * 80 - 6, x + s * 80 + 6, 0, 42, 120, 132, "wood_dark"), m.box(x + s * 80 - 6, x + s * 80 + 6, 0, 42, 60, 72, "wood_dark"))
        t.add(m.box(x - 96, x + 96, 32, 42, -104, 136, "wood"), m.box(x - 40, x + 40, 42, 206, 78, 84, trim), m.box(x - 33, x + 33, 42, 199, 81, 88, sw), m.box(x + 20, x + 26, 116, 122, 86, 92, "charcoal"))
        for k in range(3):
            t.add(m.box(x - 44, x + 44, 26 - 13 * k, 31 - 13 * k, 134 + 24 * k, 160 + 24 * k, "wood"), *[m.box(x + s * 40 - 3, x + s * 40 + 3, 0, 27 - 13 * k, 140 + 24 * k, 152 + 24 * k, "wood_dark") for s in (-1, 1)])
    return metres(t)


def lifeguard():
    t = cm("town_lifeguard_tower_a", 40, .8)
    for x in (-90, 90):
        for z in (-80, 80):
            t.add(_beam((x * 1.3, 0, z * 1.3), (x, 220, z), 12, 12, "wood"))
    for z in (-1, 1):
        t.add(_beam((-112, 40, z * 100), (96, 190, z * 84), 8, 6, "wood_dark"), _beam((112, 40, z * 100), (-96, 190, z * 84), 8, 6, "wood_dark"))
    t.add(m.box(-130, 130, 218, 230, -110, 170, "wood"), m.box(-90, 90, 230, 300, -96, 60, "yellow"), m.box(-92, 92, 296, 306, -98, 62, "sign_white"), m.box(-90, 90, 304, 420, -96, -86, "yellow"))
    for x in (-86, 86):
        for z in (-92, 56):
            t.add(m.box(x - 5, x + 5, 300, 424, z - 5, z + 5, "sign_white"))
    t.add(m.prism([(-130, 414), (110, 446), (110, 456), (-130, 424)], -120, 120, "red", axis="x"))
    for i in range(8):                                        # rails
        t.add(m.box(-126 + 34 * i, -121 + 34 * i, 229, 300, 160, 165, "sign_white") if i not in (3, 4) else [])
    t.add(m.box(-128, -22, 296, 303, 158, 167, "sign_white"), m.box(16, 128, 296, 303, 158, 167, "sign_white"), pair(m.box(121, 128, 296, 303, -100, 162, "sign_white")))
    t.add(_beam((-22, 228, 166), (-22, 0, 330), 12, 6, "wood"), _beam((22, 228, 166), (22, 0, 330), 12, 6, "wood"))
    for i in range(8):
        q = (i + .5) / 8
        t.add(m.box(-21, 21, 226 - 226 * q - 3, 226 - 226 * q + 2, 168 + 163 * q - 9, 168 + 163 * q + 9, "wood_dark"))
    t.add(m.tube((112, 228, -80), (112, 640, -80), 4, "sign_white", segments=8), m.box(113, 190, 560, 620, -81.5, -78.5, "red"), m.box(113, 190, 500, 562, -81.5, -78.5, "yellow"), _ring(0, 262, 66, 24, 6, "orange", "z", 18, 8))
    return metres(t)


def bandstand():
    t = cm("town_gazebo_park_a", 45, .9)
    oct_ = lambda r: [(r * math.sin(math.tau * (i + .5) / 8), r * math.cos(math.tau * (i + .5) / 8)) for i in range(8)]
    ring = lambda r, y0, y1, sw: m.prism(oct_(r)[::-1], y0, y1, sw, axis="y")
    t.add(ring(270, 0, 20, "concrete"), ring(236, 19, 48, "concrete"), ring(226, 47, 54, "wood"))
    p = oct_(210)
    for i, (x, z) in enumerate(p):
        t.add(m.tube((x, 50, z), (x, 330, z), 8, "sign_white", segments=10))
        q = p[(i + 1) % 8]
        if i != 7:
            for y in (84, 140):
                t.add(_beam((x, y, z), (q[0], y, q[1]), 6, 8, "sign_white"))
            for k in range(1, 6):
                a = k / 6
                t.add(m.tube((x + (q[0] - x) * a, 84, z + (q[1] - z) * a), (x + (q[0] - x) * a, 140, z + (q[1] - z) * a), 2, "sign_white", segments=5))
        t.add(_beam((x, 330, z), (q[0], 330, q[1]), 10, 16, "sign_white"))
    t.add(m.lathe([(0, 330), (260, 326), (264, 340), (120, 430), (40, 500), (0, 504)], 8, "tank_green", exact=True, phase=22.5), m.lathe([(0, 500), (30, 500), (34, 530), (12, 552), (0, 576)], 12, "sign_white"))
    t.add(m.box(-70, 70, 0, 34, 240, 286, "concrete"), m.box(-70, 70, 0, 18, 284, 326, "concrete"))
    return metres(t)


THINGS = {
    "town_clinic_a": clinic, "town_hall_community_a": hall, "town_library_a": library, "home_flats_a": flats, "town_petrol_canopy_a": canopy,
    "farm_barn_a": barn, "farm_silo_a": silo, "farm_greenhouse_a": greenhouse, "farm_chicken_coop_a": coop, "town_lighthouse_a": lighthouse,
    "town_water_tower_a": water_tower, "town_cell_mast_a": cell_mast, "town_wind_turbine_a": wind_turbine, "town_footbridge_a": footbridge,
    "town_station_platform_a": platform, "road_rail_straight_a": rail_straight, "road_rail_curve_a": rail_curve, "road_rail_crossing_a": level_crossing,
    "town_jetty_a": jetty, "town_beach_huts_a": beach_huts, "town_lifeguard_tower_a": lifeguard, "town_gazebo_park_a": bandstand,
}
