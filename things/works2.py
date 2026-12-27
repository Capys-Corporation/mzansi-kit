"""Machines, farm, mine and harbour, in centimetres. No maker's colours or badges, no company's name on a container, and no
real mine: the headgear and the tunnel are what they all have in common."""
import math
import random

from kit import mesh as m
from things import plants
from things.common import cm, metres
from things.fleet import pair, side, wheel
from things.housing import _beam, _holed, _ring, disc, egg, loft
from things.outside import _mound, _tyre
from things.plants import foliage, limb, stone
from things.town import _rail
from things.veh import lip, steering
from things.works import bent, ladder, ram, roll


# ---------------------------------------------------------------- machines
def _track(x0, x1, half, r, y, pads=26, sw="charcoal"):
    """An endless track lying along z: a ring with a raised bar on every pad. half: from the middle to the centre of the end wheels."""
    long, turn = 2 * half, math.pi * r
    whole = 2 * (long + turn)

    def at(s, q):
        s %= whole
        if s < long:
            return -half + s, y - q
        s -= long
        if s < turn:
            a = s / r
            return half + q * math.sin(a), y - q * math.cos(a)
        s -= turn
        if s < long:
            return half - s, y + q
        a = (s - long) / r
        return -half - q * math.sin(a), y + q * math.cos(a)

    out, inn = [], []
    for i in range(pads):
        for k, q in ((.10, 3.2), (.24, 3.2), (.34, 0), (.98, 0)):
            out.append(at(whole * (i + k) / pads, r + q))
            inn.append(at(whole * (i + k) / pads, r - 5))
    n, part = len(out), m.new_part()
    fs = []
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = out[i], out[j], inn[j], inn[i]
        fs += [([(x0, a[1], a[0]), (x0, b[1], b[0]), (x1, b[1], b[0]), (x1, a[1], a[0])], sw), ([(x0, d[1], d[0]), (x1, d[1], d[0]), (x1, c[1], c[0]), (x0, c[1], c[0])], "black"),
               ([(x0, a[1], a[0]), (x0, d[1], d[0]), (x0, c[1], c[0]), (x0, b[1], b[0])], sw), ([(x1, a[1], a[0]), (x1, b[1], b[0]), (x1, c[1], c[0]), (x1, d[1], d[0])], sw)]
    return m.outward([m.Face(q, c, 0.0, "main", False, part) for q, c in fs])


def _louvres(x0, x1, y0, y1, z0, z1, n, face, sw="black", bar="charcoal"):
    """A dark opening with slats. face: which way it looks, "x" or "z", and the side of the box that shows is the second bound."""
    out = m.box(x0, x1, y0, y1, z0, z1, sw)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .5) / n
        h = (y1 - y0) / n * .28
        if face == "x":
            s = 2 if x1 > 0 else -2
            out += m.box(min(x0, x0 + s), max(x1, x1 + s), y - h, y + h, z0 + 1.5, z1 - 1.5, bar)
        else:
            out += m.box(x0 + 1.5, x1 - 1.5, y - h, y + h, z0 - 2, z1 + .5, bar)
    return out


def excavator():
    """On tracks, the arm reaching forward with the bucket on the ground. Everything above the tracks is one loose part that swings."""
    t = cm("veh_excavator_a", 45, .6)
    body, dark = "yellow", "charcoal"
    for s in (1, -1):
        x0, x1 = sorted((s * 80, s * 140))
        t.add(_track(x0, x1, 158, 43, 47))
        a, b = sorted((s * 88, s * 131))
        t.add(side([(-150, 34), (150, 34), (158, 47), (150, 60), (-150, 60), (-158, 47)], a, b, dark, bevel=2))
        for z, r in ((158, 37), (-158, 37)):
            t.add(disc(a, 47, z, r, b - a, dark, "x", 16), disc(s * 128 if s > 0 else -135, 47, z, 17, 7, "steel", "x", 12))
        for i in range(7):
            t.add(disc(a + 2, 19, -120 + 40 * i, 11, b - a - 2, "galv_dark", "x", 10))
        for z in (-60, 60):
            t.add(disc(a + 6, 78, z, 9, b - a - 12, "galv_dark", "x", 10))
        t.add(m.box(*sorted((s * 129, s * 143)), 52, 58, -52, 52, dark, bevel=1))                       # the step
    t.add(m.box(-92, 92, 44, 78, -70, 70, dark, bevel=6), disc(0, 76, 0, 66, 18, "black", "y", 18))

    h = []
    h += m.box(-134, 134, 92, 110, -190, 118, dark, bevel=4)
    # the counterweight: round behind, as it clears the tracks when it swings
    arc = [(136 * math.sin(math.radians(q)) / math.sin(math.radians(32)), -14 - 256 * math.cos(math.radians(q))) for q in range(-32, 33, 8)]
    h += m.prism([(-136, -188)] + arc + [(136, -188)], 100, 196, dark, axis="y", bevel=7)
    h += m.box(-133, 133, 106, 188, -194, -70, body, bevel=6) + m.box(-60, 60, 184, 200, -180, -86, body, bevel=5)
    for s in (1, -1):
        h += _louvres(*sorted((s * 130, s * 134.6)), 122, 168, -172, -100, 6, "x")
    h += _louvres(-52, 52, 126, 160, -272.6, -262, 4, "z") + pair(m.box(92, 118, 128, 140, -262, -250, "lamp_red", bevel=1.5))
    h += m.tube((-84, 186, -118), (-84, 214, -118), 5, "steel", segments=9) + m.tube((-84, 213, -118), (-84, 222, -126), 5, "steel", segments=9)
    # tank and tools on the right, steps and a rail up to the engine
    h += m.box(-133, -34, 106, 168, -72, 112, body, bevel=6) + m.box(-126, -96, 88, 98, 108, 122, dark, bevel=1) + m.box(-126, -96, 130, 137, 108, 120, dark, bevel=1)
    h += m.path_tube([(-126, 150, 104), (-126, 214, 92), (-126, 214, -60), (-126, 182, -84)], 2, dark, sides=6, up=(1, 0, 0)) + m.tube((-126, 160, 20), (-126, 214, 20), 1.8, dark, segments=6)
    h += disc(-100, 167, 20, 9, 5, "black", "y", 12) + m.box(-134.8, -132, 122, 128, 10, 40, dark)
    # the cab on the left
    x0, x1, z0, z1, y0, y1 = 40, 134, -64, 108, 106, 296
    h += m.box(x0, x1, y0, 166, z0, z1 - 4, body, bevel=4) + m.box(x0 - 1, x1 + 1, 284, 300, z0 - 1, z1 - 16, body, bevel=5)
    front = lambda y: z1 - 4 - max(0, y - 166) * .16
    for x in (x0 + 4, x1 - 4):
        h += m.prism([(front(164) - 8, 164), (front(164), 164), (front(288), 288), (front(288) - 8, 288)], x - 4, x + 4, dark, axis="x") + m.box(x - 4, x + 4, 164, 288, z0, z0 + 9, dark) + m.box(x - 4, x + 4, 164, 288, 14, 21, dark)
        h += m.prism([(z0 + 8, 165), (front(165) - 7, 165), (front(287) - 7, 287), (z0 + 8, 287)], x - 1, x + 1, "glass", axis="x", mat="glass")
    h += m.prism([(front(165) - 3, 165), (front(287) - 3, 287), (front(287) - 5, 287), (front(165) - 5, 165)], x0 + 7, x1 - 7, "glass", axis="x", mat="glass") + m.box(x0 + 7, x1 - 7, 165, 287, z0 + 3, z0 + 5, "glass", mat="glass")
    h += m.box(x0 + 2, x1 - 2, 160, 170, front(166) - 11, front(166) + 1, dark) + m.box(x1 - 1, x1 + 2.4, 118, 122, 24, 44, dark) + m.box(x1 - .6, x1 + 1.6, 112, 162, 16, 19, dark)
    h += side([(-40, 166), (6, 166), (4, 184), (-34, 184)], 66, 108, "black", bevel=3) + side([(-40, 182), (-26, 182), (-36, 244), (-48, 244)], 66, 108, "black", bevel=3)
    for x in (58, 116):                                         # two levers, not a steering wheel
        h += m.tube((x, 164, 26), (x, 200, 34), 1.8, "steering", segments=6) + m.blob((x, 202, 34.4), (4, 5, 4), "steering", smooth=True) + m.box(x - 6, x + 6, 165, 180, -22, 26, dark, bevel=2)
    for x in (78, 96):
        h += m.tube((x, 164, 66), (x, 196, 60), 1.5, "steering", segments=6)
    h += m.box(66, 84, 298, 312, -40, -22, "lamp_amber", bevel=3) + m.box(50, 64, 288, 298, 86, 96, "lamp_white", bevel=1.4) + m.box(108, 122, 288, 298, 86, 96, "lamp_white", bevel=1.4)
    h += m.tube((130, 220, 90), (148, 224, 106), 1.6, dark, segments=6) + m.box(140, 156, 204, 240, 104, 110, dark, bevel=2) + m.box(142, 154, 206, 238, 101.4, 105, "galv")
    # boom, stick and bucket with their cylinders
    h += pair(side([(74, 104), (134, 104), (122, 152), (96, 156)], 20, 28, body, bevel=1))
    h += bent([(104, 136), (176, 252), (262, 338), (330, 366), (420, 352), (530, 306)], [13, 27, 33, 32, 25, 14], -19, 19, body, 2)
    h += bent([(494, 384), (530, 306), (566, 200), (584, 112)], [9, 25, 19, 11], -14, 14, body, 2)
    for p, r, w in (((0, 136, 104), 9, 31), ((0, 306, 530), 9, 24), ((0, 112, 584), 7, 21)):
        h += m.tube((-w, p[1], p[2]), (w, p[1], p[2]), r, dark, segments=10)
    for s in (1, -1):
        h += ram((s * 27, 116, 132), (s * 27, 306, 258), 8, .42) + m.box(*sorted((s * 18, s * 23)), 297, 315, 249, 267, dark)
        h += _beam((s * 17, 176, 582), (s * 17, 128, 622), 7, 4, dark) + _beam((s * 17, 128, 622), (s * 17, 92, 608), 7, 4, dark)
    h += ram((0, 398, 318), (0, 380, 494), 7.5, .35) + pair(m.box(6, 12, 380, 410, 308, 328, body)) + ram((0, 330, 566), (0, 170, 588), 6.5, .35) + pair(m.box(5, 10, 316, 338, 540, 574, body)) + m.tube((-21, 172, 585), (21, 172, 585), 4, dark, segments=8) + m.tube((-21, 128, 622), (21, 128, 622), 4, dark, segments=8)
    for x in (-7, 0, 7):                                        # hoses over the back of the boom
        h += m.path_tube([(x, 160, 92), (x, 274, 148), (x, 366, 236), (x, 402, 318), (x, 390, 400)], 1.7, "black", sides=5)
    shell = [(566, 122), (606, 118), (638, 92), (652, 52), (636, 16), (596, 2), (540, 4)]
    skin = shell + [(541, 9), (595, 8), (631, 21), (645, 53), (632, 88), (603, 112), (567, 115)]
    h += m.prism(skin, -46, 46, dark, axis="x", smooth=False)
    cheek = [(567, 121), (606, 117), (637, 91), (651, 52), (635, 17), (596, 3), (548, 5), (572, 60)]
    h += pair(m.prism(cheek, 44, 49, dark, axis="x", bevel=.8)) + m.box(-21, 21, 100, 124, 576, 604, dark, bevel=2)
    for i in range(5):
        x = -39 + 19.5 * i
        h += m.prism([(544, 1), (544, 11), (522, 5), (522, 2)], x - 5, x + 5, "steel", axis="x")
    t.part("house", (0, 92, 0), h)
    return metres(t)


# ---------------------------------------------------------------- harbour
def _pressed(length, pitch, deep, thick, flat=.30):
    """The outline of a pressed steel wall seen from above, from 0 to `length`: deep is the outer line, 0 the inner."""
    n = max(1, round(length / pitch))
    p = length / n
    line = [(0.0, deep)]
    for i in range(n):
        a = p * i
        line += [(a + p * flat, deep), (a + p * .5, 0.0), (a + p * (.5 + flat), 0.0)]
    line.append((length, deep))
    return line + [(x, y - thick) for x, y in line[::-1]]


def container():
    """The 20-foot steel box: 6.058 x 2.591 x 2.438 m. It is hollow, with a wooden floor; both doors are loose parts on their hinges."""
    t = cm("harbour_container_a", 40, .6)
    sw, L, H, D = "brick", 302.9, 259.1, 121.9
    frame, tone = sw, -.10
    # corner posts and the eight corner blocks with their holes
    for sx in (1, -1):
        for sz in (1, -1):
            t.add(m.box(*sorted((sx * (L - 1), sx * (L - 17))), 10, H - 10, *sorted((sz * (D - 1), sz * (D - 16))), frame, tone=tone))
            for y0, y1 in ((0, 11.8), (H - 11.8, H)):
                x0, x1 = sorted((sx * L, sx * (L - 17.8)))
                z0, z1 = sorted((sz * D, sz * (D - 16.2)))
                hole = dict(regions=[("black", [m.ngon(sx * (L - 8.8), (y0 + y1) / 2, 5.0, 10, ry=2.9)])])
                t.add(m.prism(m.rect(x0, y0, x1, y1), z0, z1, "charcoal", axis="z", bevel=.8, **{"paint_hi" if sz > 0 else "paint_lo": hole}))
    # rails along the bottom and the top; the bottom one has the two pockets for a forklift
    for s in (1, -1):
        z0, z1 = sorted((s * (D - 1.6), s * (D - 12)))
        for a, b in ((-L + 16, -132), (-96, 96), (132, L - 16)):
            t.add(m.box(a, b, 3, 17, z0, z1, frame, tone=tone))
        t.add(m.box(-L + 16, L - 16, 13.4, 17, z0, z1, frame, tone=tone), m.box(-L + 16, L - 16, H - 9, H - 1.6, *sorted((s * (D - 1.6), s * (D - 8))), frame, tone=tone))
        for x in (-114, 114):
            t.add(m.box(x - 20, x + 20, 2, 4.4, z0, z1, frame, tone=tone))
    for x in range(-270, 271, 54):
        t.add(m.box(x - 2.4, x + 2.4, 4, 15, -D + 10, D - 10, "charcoal"))
    # the pressed walls and roof
    line = _pressed(2 * L - 30, 41, 3.6, 1.6)
    for s in (1, -1):
        wall = [(-L + 15 + x, s * (D - 7.4 + z)) for x, z in line]
        t.add(m.prism(wall, 16, H - 8, sw, axis="y"))
    end = [(-L + 6.2 - z, -D + 14 + x) for x, z in _pressed(2 * D - 28, 36, 3.6, 1.6)]
    t.add(m.prism(end, 16, H - 8, sw, axis="y"), m.box(-L + 1.6, -L + 12, 3, 17, -D + 14, D - 14, frame, tone=tone), m.box(-L + 1.6, -L + 9, H - 9, H - 1.6, -D + 14, D - 14, frame, tone=tone))
    top = [(-L + 6 + x, H - 6 + y) for x, y in _pressed(2 * L - 12, 46, 2.4, 1.6, .38)]
    t.add(m.prism(top, -D + 7, D - 7, sw, axis="z"))
    t.add(m.box(-L + 8, L - 9, 14.6, 18.4, -D + 10.5, D - 10.5, "wood"))
    for z in range(-96, 97, 24):                                # the joints of the floor boards
        t.add(m.box(-L + 14, L - 12, 17.6, 18.8, z - .5, z + .5, "wood_dark"))
    # the door frame, and the doors: ribs, two bars each with keepers and a handle
    t.add(m.box(L - 11, L - 1.6, 3, 17, -D + 14, D - 14, frame, tone=tone), m.box(L - 11, L - 1.6, H - 13, H - 1.6, -D + 14, D - 14, frame, tone=tone))
    for s, node in ((1, "door_left"), (-1, "door_right")):
        g = m.box(L - 8, L - 4, 19, H - 15, .8, D - 16.6, sw)
        for y0, y1 in ((21, 58), (66, 121), (129, 184), (192, H - 17)):
            g += m.box(L - 5, L - 2.0, y0, y1, 7, D - 24, sw, bevel=1.2)
        for z in (24, 76):
            g += m.tube((L - .8, 8, z), (L - .8, H - 7, z), 1.7, "galv", segments=8)
            for y in (10, H - 9):
                g += m.box(L - 2.6, L + .6, y - 4, y + 4, z - 4.6, z + 4.6, "galv", bevel=.6)
            for y in (40, 94, 156, 214):
                g += m.box(L - 5, L + .4, y - 2, y + 2, z - 3.6, z + 3.6, "galv")
            g += m.box(L - .6, L + .9, 104, 107.6, z - 1, z + 30 if z < 50 else z + 1, "galv") if z < 50 else m.box(L - .6, L + .9, 112, 115.6, z - 30, z + 1, "galv")
        for y in (34, 98, 162, 226):
            g += m.box(L - 9, L - 1.2, y - 5, y + 5, D - 20, D - 14, "charcoal")
        g += m.box(L - 8.6, L - 3.4, 19, H - 15, -.4, 1.6, "black")
        m.move(g, -2.6)
        t.part(node, (L - 8.6, 18, s * (D - 16)), g if s > 0 else _mirror_z(g))
    # a blank data plate and a blank panel where the number would be
    t.add(m.box(-L + 40, -L + 110, 206, 228, D - 6, D - 1.7, "sign_white"), m.box(L - 120, L - 50, 206, 228, -D + 1.7, -D + 6, "sign_white"))
    return t.scale(.01).settle(joins=True)


def _mirror_z(faces):
    out = m.copy(faces)
    for f in out:
        f.pts = [(p[0], p[1], -p[2]) for p in f.pts][::-1]
        f.tone = f.tone[::-1] if isinstance(f.tone, tuple) else f.tone
    return out


def dolos():
    """The concrete block that breaks the waves, invented in East London: two short beams at right angles on a thick bar, like an H that was
    twisted. It rests as they do on the wall, on one end of the upright beam and on the whole of the other."""
    t = m.Thing("harbour_dolos_a", smooth_angle=30, ao_reach=.9, ao_strength=.34)
    C = 3.0                                                  # length of each beam, in metres

    def beam(stations, at, tone=lambda i: 0.0):
        """An eight-sided bar with wide faces and narrow corners. at(along, across, up)."""
        part, rings = m.new_part(), []
        for s, w in stations:
            k = w * .56
            rings.append([at(s, u, v) for u, v in ((w, -k), (w, k), (k, w), (-k, w), (-w, k), (-w, -k), (-k, -w), (k, -w))])
        fs = [m.Face([a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]], "concrete", tone(n), "main", True, part) for n, (a, b) in enumerate(zip(rings, rings[1:])) for i in range(8)]
        return m.outward(fs + [m.Face(rings[0][::-1], "concrete", tone(0), "main", True, part), m.Face(rings[-1], "concrete", tone(len(rings)), "main", True, part)])

    end, mid, h = .285, .50, C / 2
    fluke = [(-h, end - .06), (-h + .06, end), (-.50, mid - .03), (-.36, mid), (.36, mid), (.50, mid - .03), (h - .06, end), (h, end - .06)]
    reach = h - .47                                             # from the middle of the bar to the middle of each beam
    bar = [(-reach, .60), (-reach + .46, .56), (-reach + .72, .47), (reach - .72, .47), (reach - .46, .56), (reach, .60)]
    shade = lambda i: (0, 0, .02, .03, .02, 0, 0, 0, 0)[min(i, 8)]
    g = beam(fluke, lambda s, u, v: (-reach + u, s, v), shade) + beam(fluke, lambda s, u, v: (reach + u, v, s), shade) + beam(bar, lambda s, u, v: (s, u * .82, v * .82))
    for x, y, z in ((-reach, h, 0), ):                          # the eye it is lifted by
        g += m.path_tube([(x - .10, y - .05, z), (x - .10, y + .10, z), (x + .10, y + .10, z), (x + .10, y - .05, z)], .022, "bark", sides=6)
    lo, hi = -50.0, 0.0                                         # tip it over until both beams touch the ground
    for _ in range(24):
        a = (lo + hi) / 2
        c, k = math.cos(math.radians(a)), math.sin(math.radians(a))
        left, right = (min(k * p[0] + c * p[1] for f in g for p in f.pts if s * p[0] > .3) for s in (-1, 1))
        lo, hi = (a, hi) if left > right else (lo, a)
    m.rotate(g, "z", lo)
    t.add(g)
    return t.settle()


# ---------------------------------------------------------------- big yellow and orange
def big_wheel(x, z, r, w, hub, lugs=16, sw="rubber", segs=20):
    """A wheel for soft ground: deep blocks across the tread, a dished rim with a ring of nuts. x is its middle."""
    out = m.lathe([(0, -w * .30), (r * .50, -w * .30), (r * .54, -w * .46), (r * .82, -w * .5), (r * .93, -w * .42), (r * .93, w * .42), (r * .82, w * .5), (r * .54, w * .46), (r * .50, w * .34), (r * .44, w * .16), (r * .20, w * .16), (r * .18, w * .34), (0, w * .34)], segs, sw,
                  colours=[hub, hub] + [sw] * 6 + [hub, hub, "charcoal", "charcoal"], axis="x", exact=True)
    for i in range(lugs):
        a = math.tau * i / lugs
        for s in (1, -1):
            b = a + (math.pi / lugs if s < 0 else 0)
            c, d = math.cos(b), math.sin(b)
            lug = m.box(*sorted((s * w * .02, s * w * .47)), r * .90, r * math.cos(.5 * 3.0 / lugs), -r * 1.5 / lugs, r * 1.5 / lugs, sw)
            for f in lug:
                f.pts = [(px, py * c - pz * d, py * d + pz * c) for px, py, pz in f.pts]
            out += lug
    if x < 0:
        m.rotate(out, "y", 180)
    return m.move(out, x, r, z)


def big_pair(t, name, x, z, r, w, hub, body, lugs=16):
    for s, hand in ((1, "left"), (-1, "right")):
        t.part("wheel_%s_%s" % (name, hand), (s * x, r, z), big_wheel(s * x, z, r, w, hub, lugs))
    t.add(m.tube((-x, r, z), (x, r, z), body, "black", segments=8))


def _rail_round(points, high, sw="reflect", r=2.0, posts=None, mid=True, sides=6):
    """A hand rail along a line of floor points: posts, a top bar, a middle bar."""
    out = m.path_tube([(x, y + high, z) for x, y, z in points], r, sw, sides=sides)
    if mid:
        out += m.path_tube([(x, y + high * .52, z) for x, y, z in points], r * .75, sw, sides=min(5, sides))
    for x, y, z in posts or points:
        out += m.tube((x, y - 1, z), (x, y + high, z), r, sw, segments=sides)
    return out


def grader():
    """The machine that keeps gravel roads flat: a long arched frame, the blade under it on a ring, four driven wheels behind. The blade with
    its ring is one loose part that turns."""
    t = cm("veh_grader_a", 45, .7)
    body, dark, r = "orange", "charcoal", 66
    for name, z in (("front", 340), ("rear", -168), ("rear2", -308)):
        big_pair(t, name, 100, z, r, 40, "sign_white", 8, 16)
    # the two boxes that hold the rear wheels, and the front axle under its pivot
    t.add(pair(m.box(64, 78, 48, 86, -342, -134, body, bevel=6)), m.box(-70, 70, 58, 88, -262, -214, dark, bevel=4))
    t.add(m.prism([(-82, 52), (82, 52), (82, 80), (30, 104), (-30, 104), (-82, 80)], 330, 350, body, bevel=2), m.box(-16, 16, 86, 138, 322, 358, dark, bevel=3), pair(m.box(74, 82, 46, 86, 326, 354, dark, bevel=1)))
    # the frame: from the nose over the blade to the cab
    t.add(bent([(364, 128), (300, 148), (190, 190), (60, 204), (-60, 186), (-120, 150)], [17, 19, 20, 21, 26, 34], -15, 15, body, 2.5))
    # engine house with louvres, exhaust, a grille behind
    t.add(m.box(-60, 60, 96, 128, -416, -100, dark, bevel=3), m.prism([(-420, 124), (-108, 124), (-108, 214), (-380, 206), (-420, 190)], -56, 56, body, axis="x", bevel=5))
    for s in (1, -1):
        t.add(_louvres(*sorted((s * 50, s * 58)), 140, 188, -360, -258, 6, "x"), m.box(*sorted((s * 54, s * 57.6)), 162, 167, -228, -210, dark), m.box(*sorted((s * 54, s * 57.6)), 162, 167, -170, -152, dark))
        t.add(m.box(*sorted((s * 58, s * 82)), 96, 101, -404, -112, dark, bevel=1), _rail_round([(s * 78, 100, -396), (s * 78, 100, -290), (s * 78, 100, -190)], 84, "reflect", 1.8))
    t.add(_louvres(-44, 44, 132, 182, -422, -410, 5, "z"), pair(m.box(46, 54, 130, 146, -423, -412, "lamp_red", bevel=1)), m.tube((28, 204, -300), (28, 262, -300), 5, "steel", segments=10), m.tube((28, 260, -300), (28, 272, -308), 5, "steel", segments=10), disc(-24, 206, -330, 11, 8, dark, "y", 14))
    # the cab: glass down to the floor, so the driver sees the blade
    x1, z0, z1, y0, y1 = 70, -112, 12, 134, 328
    t.add(m.box(-x1, x1, y0, 150, z0, z1, dark, bevel=2), m.box(-x1 - 5, x1 + 5, y1 - 8, y1 + 8, z0 - 6, z1 + 10, body, bevel=5))
    for s in (1, -1):
        for a, b in ((z0, z0 + 9), (-38, -31), (z1 - 9, z1)):
            t.add(m.box(*sorted((s * x1, s * (x1 - 9))), 148, y1 - 6, a, b, dark))
        t.add(m.box(*sorted((s * (x1 - 3), s * (x1 - 5))), 149, y1 - 7, z0 + 8, z1 - 8, "glass", mat="glass"), m.box(*sorted((s * (x1 - 8), s * (x1 + 1.4))), 206, 212, z0 + 4, z1 - 4, dark), m.box(*sorted((s * x1, s * (x1 + 3))), 196, 201, -36, -18, dark))
        t.add(m.tube((s * (x1 - 4), 290, z1 - 4), (s * (x1 + 18), 294, z1 + 14), 1.8, dark, segments=6), m.box(*sorted((s * (x1 + 8), s * (x1 + 28))), 258, 298, z1 + 11, z1 + 18, dark, bevel=2), m.box(*sorted((s * (x1 + 10), s * (x1 + 26))), 261, 295, z1 + 9, z1 + 12, "galv"))
        # steps up to the door
        for y in (62, 92, 120):
            t.add(m.box(*sorted((s * 64, s * 84)), y, y + 4, -70, -34, dark, bevel=.8))
        t.add(m.box(*sorted((s * 62, s * 68)), 60, 142, -72, -68, dark), m.box(*sorted((s * 62, s * 68)), 60, 142, -36, -32, dark))
    t.add(m.box(-x1 + 8, x1 - 8, 149, y1 - 7, z1 - 5, z1 - 3, "glass", mat="glass"), m.box(-x1 + 8, x1 - 8, 149, y1 - 7, z0 + 3, z0 + 5, "glass", mat="glass"), m.box(-3, 3, 148, y1 - 7, z1 - 8, z1 - 1, dark))
    t.add(side([(-84, 149), (-34, 149), (-36, 184), (-80, 184)], -20, 20, "black", bevel=3), side([(-82, 182), (-68, 182), (-78, 250), (-90, 250)], -20, 20, "black", bevel=3))
    t.add(m.box(-8, 8, 149, 196, -16, -6, dark, bevel=2), m.move(steering(0, 0, 0, 17, 18), 0, 206, -20), *[m.tube((x, 150, -16), (x * 1.15, 204, -22), 1.4, "steering", segments=5) for x in (-32, -26, 26, 32)])
    t.add(m.box(-12, 12, y1 + 6, y1 + 11, -60, -36, dark), m.lathe([(0, 0), (9, 0), (9, 12), (6, 17), (0, 18)], 12, "lamp_amber", at=(0, y1 + 10, -48), exact=True), pair(m.box(34, 54, y1 - 4, y1 + 8, z1 + 8, z1 + 15, "lamp_white", bevel=1.6)), pair(m.box(86, 100, 128, 142, 322, 332, "lamp_white", bevel=1.6)), pair(m.box(14, 94, 118, 124, 324, 330, dark)))
    # the bracket the blade's rams hang on
    t.add(pair(m.box(12, 46, 196, 210, 92, 108, dark, bevel=2)))
    # everything the blade carries
    g = [f for s in (1, -1) for f in _beam((s * 6, 104, 322), (s * 50, 80, 120), 14, 12, body)] + m.tube((0, 108, 316), (0, 108, 340), 9, dark, segments=10)
    g += m.lathe([(52, 0), (70, 0), (70, 10), (52, 10)], 28, dark, at=(0, 70, 84), exact=True) + m.box(-60, 60, 74, 84, 76, 92, dark)
    for i in range(24):
        a = math.tau * i / 24
        g += m.move(m.rotate(m.box(-2.6, 2.6, 71, 79, 69, 73, dark), "y", math.degrees(a)), 0, 0, 84)
    curve = [(18, 2), (8, 12), (3, 26), (3, 42), (9, 56), (17, 64)]
    blade = m.prism([(z, y) for z, y in curve] + [(z - 4, y + (1 if y > 50 else 0)) for z, y in curve[::-1]], -186, 186, "steel", axis="x", smooth=False)
    blade += m.box(-187, 187, 0, 12, 14, 19, "galv_dark") + m.box(-186, 186, 60, 67, 11, 18, body, bevel=1)
    for s in (1, -1):
        blade += m.prism([(-4, 30), (6, 30), (6, 72), (-26, 74), (-26, 66), (-10, 62)], *sorted((s * 38, s * 48)), dark, axis="x") + m.box(*sorted((s * 185, s * 188)), 0, 62, -1, 18, "galv_dark")
    blade += ram((-150, 48, -4), (-12, 58, -10), 5, .3)
    g += m.move(m.rotate(blade, "y", 24), 0, 0, 78)
    for s in (1, -1):
        g += ram((s * 40, 206, 98), (s * 58, 82, 98), 6, .4)
    t.part("blade", (0, 75, 84), g)
    return metres(t)


def mine_truck():
    """The truck of an open pit, six metres high: a man reaches the middle of its wheel. A ladder crosses the front to the deck. The cab sits on
    the left, over the wheel, as on every one of them. The tipper is a loose part that lifts on its hinge behind."""
    t = cm("veh_truck_mine_a", 45, 1.4)
    body, dark, r = "yellow", "charcoal", 138
    big_pair(t, "front", 232, 300, r, 84, body, 14, 16)
    for s, hand in ((1, "left"), (-1, "right")):
        two = big_wheel(s * 252, -250, r, 76, body, 16) + big_wheel(s * 168, -250, r, 76, dark, 0, segs=14)
        t.part("wheel_rear_%s" % hand, (s * 210, r, -250), two)
    t.add(m.tube((-250, r, -250), (250, r, -250), 26, dark, segments=12), m.lathe([(0, -62), (40, -62), (66, -30), (66, 30), (40, 62), (0, 62)], 16, dark, at=(0, r, -250), axis="x", exact=True))
    # the frame
    t.add(pair(m.prism([(-420, 196), (-380, 176), (420, 150), (420, 200), (60, 226), (-420, 232)], 58, 96, dark, axis="x", bevel=3)), *[m.box(-62, 62, 168, 206, z - 16, z + 16, dark, bevel=2) for z in (-380, -120, 80, 240)])
    t.add(pair(m.tube((80, 190, 300), (190, r, 300), 20, dark, segments=10)), pair(m.tube((128, 160, 300), (128, 300, 296), 15, "steel", segments=12)), pair(m.tube((128, 230, 298), (128, 330, 296), 21, dark, segments=12)))
    t.add(pair(ram((90, 200, -110), (90, 176, -238), 14, .4)))
    # nose: radiator, bumper, lamps
    t.add(m.box(-124, 124, 150, 344, 336, 452, body, bevel=8), m.box(-104, 104, 176, 326, 440, 455, "black", bevel=2))
    for i in range(6):
        t.add(m.box(-100, 100, 184 + 24 * i, 194 + 24 * i, 450, 460, "steel"))
    t.add(m.box(-10, 10, 172, 330, 448, 463, body, bevel=2), m.box(-290, 290, 112, 160, 420, 476, dark, bevel=8), m.box(-120, 120, 60, 116, 424, 460, dark, bevel=6))
    for x in (-236, -190, 190, 236):
        t.add(m.box(x - 19, x + 19, 122, 150, 472, 481, "lamp_white"))
    t.add(pair(m.box(262, 288, 122, 150, 470, 480, "lamp_amber", bevel=2)))
    # the deck over the front wheels, on brackets
    t.add(m.box(-316, 316, 344, 358, 176, 470, dark, bevel=3), pair(m.box(120, 316, 322, 346, 440, 470, body, bevel=4)), pair(m.box(300, 317, 300, 346, 180, 470, body, bevel=4)))
    t.add(pair(side([(430, 158), (452, 158), (452, 326), (430, 326)], 268, 284, dark)), pair(m.box(100, 140, 200, 346, 176, 200, dark)))
    rail = [(-312, 357, 184), (-312, 357, 330), (-312, 357, 466), (-150, 357, 466), (40, 357, 466)]
    t.add(_rail_round(rail, 96, "sign_white", 3, sides=4), _rail_round([(120, 357, 466), (220, 357, 466), (312, 357, 466), (312, 357, 440)], 96, "sign_white", 3, sides=4))
    # the stair across the front, from the left bumper up to the gap in the rail
    a, b = (-262, 44, 494), (80, 352, 494)
    for z in (478, 512):
        t.add(_beam((a[0], a[1], z), (b[0], b[1], z), 20, 4, body))
        t.add(m.path_tube([(a[0] + 8, a[1] + 14, z), (a[0] - 6, a[1] + 92, z), (b[0] - 26, b[1] + 96, z), (b[0] - 6, b[1] + 98, z), (b[0] - 4, b[1] + 2, z)], 2.6, "sign_white", sides=4, up=(0, 0, 1)))
    for i in range(10):
        k = (i + .5) / 10
        x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        t.add(m.box(x - 14, x + 14, y - 2, y + 2, 478, 512, "galv"))
    t.add(m.box(40, 124, 346, 357, 466, 516, dark, bevel=2), m.box(-200, -176, 130, 150, 470, 482, dark), m.box(-6, 18, 280, 300, 454, 482, dark), m.box(-282, -238, 30, 38, 476, 514, "galv", bevel=1), m.box(-276, -270, 34, 120, 474, 480, dark))
    # the cab
    x0, x1, z0, z1, y0, y1 = 138, 300, 232, 408, 356, 530
    t.add(m.box(x0, x1, y0, 428, z0, z1, body, bevel=5), m.box(x0 - 8, x1 + 6, y1 - 6, y1 + 12, z0 - 6, z1 + 22, body, bevel=6))
    for x in (x0 + 7, x1 - 7):
        for z in (z0 + 7, 330, z1 - 7):
            t.add(m.box(x - 7, x + 7, 424, y1, z - 7, z + 7, body))
        t.add(m.box(x - 1.4, x + 1.4, 426, y1 - 2, z0 + 12, z1 - 12, "glass", mat="glass"))
    t.add(m.box(x0 + 12, x1 - 12, 426, y1 - 2, z1 - 8, z1 - 5, "glass", mat="glass"), m.box(x0 + 12, x1 - 12, 426, y1 - 2, z0 + 5, z0 + 8, "glass", mat="glass"), m.box(x0 + 4, x1 - 4, 424, 434, z1 - 12, z1 + 1, dark), m.box(x1 - 6, x1 + 4, 420, 430, z0 + 6, z1 - 6, dark), m.box(x0 - 4, x0 + 6, 420, 430, z0 + 6, z1 - 6, dark))
    t.add(side([(262, 427), (318, 427), (314, 454), (266, 454)], 196, 246, "black", bevel=3), side([(262, 452), (280, 452), (268, 512), (254, 512)], 196, 246, "black", bevel=3), m.box(160, 280, 426, 446, 368, 400, dark, bevel=3), m.move(steering(0, 0, 0, 20, 24), 221, 457, 363))
    t.add(m.tube((x1 - 4, 500, z1 - 4), (x1 + 20, 506, z1 + 30), 3, dark, segments=6), m.box(x1 + 4, x1 + 36, 440, 506, z1 + 26, z1 + 36, dark, bevel=3), m.box(x1 + 8, x1 + 32, 444, 502, z1 + 23, z1 + 28, "galv"))
    # what stands on the other half of the deck: air cleaners, a cabinet, the exhaust
    t.add(m.box(-250, -110, 356, 440, 200, 300, "sign_white", bevel=5), *[m.lathe([(0, 0), (30, 0), (30, 62), (22, 70), (22, 80), (32, 82), (32, 90), (0, 96)], 16, "sign_white", at=(x, 356, 392), exact=True) for x in (-240, -160)])
    for z in (222, 252, 278):
        t.add(m.box(-253, -247, 370, 428, z - 9, z + 9, dark))
    t.add(m.tube((20, 356, 220), (20, 460, 220), 12, "steel", segments=12), m.tube((20, 458, 220), (20, 478, 204), 12, "steel", segments=12), m.box(300, 312, 356, 372, 190, 214, "lamp_amber", bevel=3))
    # fuel tank on the right, the box of the hydraulics on the left
    t.add(m.lathe([(0, -90), (44, -90), (50, -80), (50, 80), (44, 90), (0, 90)], 18, body, at=(-150, 178, 46), axis="z", exact=True), m.box(104, 196, 134, 226, -44, 130, body, bevel=6), m.box(196, 200, 150, 210, -26, 112, dark, bevel=2), m.box(-110, -90, 160, 196, 10, 80, dark))
    tail = m.box(-150, 150, 178, 214, -432, -414, dark, bevel=3)
    t.add(tail, pair(m.box(104, 140, 186, 206, -440, -428, "lamp_red", bevel=2)))

    # the tipper: thick walls, ribs outside, a roof that reaches over the cab, a load of broken rock
    g, W, n = [], 318, 14
    floor = [(-520, 372), (-300, 292), (118, 300)]
    out = [(-520, 372), (-300, 272), (120, 280), (182, 560), (500, 588), (500, 606), (168, 606), (120, 560), (-470, 480), (-528, 392)]
    wall = [(-526, 372), (-300, 270), (128, 280), (178, 566), (120, 570), (-480, 486)]
    for s in (1, -1):
        g += m.prism(wall, *sorted((s * (W - n), s * W)), body, axis="x", bevel=2)
        for z, y0, y1 in ((-430, 326, 492), (-320, 278, 506), (-210, 270, 520), (-100, 272, 536), (10, 276, 552)):
            g += m.box(*sorted((s * (W - 4), s * (W + 11))), y0 + 6, y1, z - 11, z + 11, body)
        top = [(-486, 482), (130, 566), (130, 584), (-486, 500)]
        g += m.prism(top, *sorted((s * (W - 18), s * (W + 13))), body, axis="x", bevel=3)
        g += m.prism([(134, 560), (500, 586), (500, 604), (134, 604)], *sorted((s * (W - 14), s * (W + 6))), body, axis="x", bevel=3)
    g += m.prism([(-528, 374), (-300, 274), (124, 282), (124, 302), (-296, 294), (-520, 392)], -W + 4, W - 4, dark, axis="x")
    g += m.prism([(112, 284), (130, 284), (190, 584), (496, 588), (496, 602), (174, 602)], -W + 4, W - 4, body, axis="x")
    for x in (-210, -105, 0, 105, 210):
        g += m.prism([(200, 598), (494, 600), (494, 612), (200, 612)], x - 9, x + 9, body, axis="x") + m.prism([(128, 290), (144, 300), (190, 560), (176, 566)], x - 9, x + 9, body, axis="x")
    g += pair(m.prism([(-420, 214), (-380, 214), (-330, 300), (-440, 340)], 62, 92, dark, axis="x", bevel=2)) + m.tube((-100, 226, -400), (100, 226, -400), 13, "steel", segments=12)
    g += pair(m.box(66, 90, 224, 296, -20, 60, dark, bevel=2)) + pair(ram((112, 206, 120), (112, 300, 30), 15, .3))
    heap = _mound(0, 0, 0, lambda a: 1, lambda a, q: 1, "ash", 5, 24)
    peak = lambda q: 1 - q ** 1.8
    for f in heap:
        pts = []
        for x, y, z in f.pts:
            q = math.hypot(x, z)
            a = math.atan2(x, z)
            k = 1 / max(abs(math.sin(a)), abs(math.cos(a))) if q > 1e-6 else 1
            k = 1 + (k - 1) * .75
            px, pz = x * k * 300, -160 + z * k * (262 if z > 0 else 300)
            low = 300 + max(0, -300 - pz) * .40
            pts.append((px, max(low - 6, 300 + 8) if q > .99 and y == 0 else 478 + 104 * peak(min(q, 1)) - (40 if q > .7 else 0) + 7 * math.sin(px * .05 + pz * .04), pz))
        f.pts = pts
    g += heap
    for i, (x, z, k) in enumerate(((-120, -60, 62), (70, -180, 74), (190, -40, 50), (-30, -300, 48), (-200, -220, 52), (60, 20, 46), (-60, -160, 40), (170, -280, 42))):
        q = min(1, math.hypot(x / 300, (z + 160) / 270))
        y = 478 + 104 * peak(q) - (40 if q > .7 else 0)
        g += stone((x, y + k * .16, z), (k, k * .72, k * .88), ("ash", "concrete_dark", "ash", "charcoal"), 12, 40 + i, .2, turn=33 * i)
    t.part("tipper", (0, 226, -400), g)
    return metres(t)


# ---------------------------------------------------------------- the farm
def reservoir():
    """The round dam every wind pump fills: a ring of concrete panels held by steel bands, water nearly to the rim, a pipe that brings it over."""
    t = cm("farm_reservoir_a", 40, .8)
    R, H, w, n = 292, 146, 13, 20
    t.add(m.lathe([(0, 0), (R + 31, 0), (R + 27, 4.6), (0, 4.6)], 40, "sand", exact=True), m.lathe([(0, 2.6), (R + 8, 2.6), (R + 8, 9), (0, 9)], 40, "concrete_dark", exact=True))
    t.add(m.lathe([(R - w, 6), (R, 6), (R, H - 8), (R + 3, H - 7), (R + 3, H), (R - w - 2, H), (R - w - 2, H - 7), (R - w, H - 8)], 40, "concrete", exact=True))
    t.add(m.lathe([(0, 20), (R - w + 2, 20), (R - w + 2, 121), (0, 121)], 40, "teal", exact=True))
    t.add(m.lathe([(R - w - 1.2, 116), (R - w + 3, 116), (R - w + 3, 131), (R - w - 1.2, 131)], 40, "leaf_dark", exact=True))      # weed at the water's edge
    for i in range(n):                                          # the joints between the panels
        a = 360 * (i + .5) / n
        t.add(m.rotate(m.box(-4, 4, 8, H - 7, R - 3, R + 3.6, "concrete"), "y", a))
    for y in (34, 74, 112):
        t.add(m.lathe([(R - 2, -2.2), (R + 5.4, -2.2), (R + 5.4, 2.2), (R - 2, 2.2)], 40, "galv_dark", at=(0, y, 0), exact=True))
        t.add(m.rotate(m.box(-9, 9, y - 5, y + 5, R, R + 9, "steel", bevel=1), "y", 24 + y))
    # light on the water
    for x, z, long, wide, turn in ((-90, 60, 60, 5, 12), (-60, 78, 34, 4, 12), (80, -70, 70, 5, 8), (120, -48, 36, 4, 10), (20, 170, 44, 4, 14), (-150, -90, 40, 4, 10), (150, 90, 30, 3.4, 12)):
        q = m.prism([(-long, 0), (-long * .4, -wide), (long * .5, -wide * .8), (long, 0), (long * .4, wide), (-long * .5, wide * .8)], 118, 122.6, "sky", axis="y")
        t.add(m.move(m.rotate(q, "y", turn), x, 0, z))
    # the pipe from the pump, up the wall and over; the outlet with its valve; the overflow with a wet mark under it
    a = lambda f, deg: m.rotate(f, "y", deg)
    t.add(a(m.path_tube([(0, 5, R + 60), (0, 5, R + 22), (0, 12, R + 13), (0, H + 14, R + 13), (0, H + 22, R + 5), (0, H + 22, R - 40), (0, H + 14, R - 48), (0, H + 4, R - 48)], 3.6, "galv", sides=8, up=(1, 0, 0)), 148))
    for y in (50, 110):
        t.add(a(m.box(-6, 6, y - 2, y + 2, R - 2, R + 17, "steel"), 148))
    t.add(a(m.tube((0, 125.6, R - 48), (0, H + 6, R - 48), 1.9, "sign_white", segments=8), 148), a(m.lathe([(0, 121), (7, 121), (4, 123.4), (0, 124)], 12, "sign_white", at=(0, 0, R - 48), exact=True), 148))
    out = m.tube((0, 22, R - 4), (0, 22, R + 26), 4, "galv", segments=10) + m.box(-6, 6, 15, 29, R + 10, R + 20, "ochre", bevel=1.4) + m.tube((0, 28, R + 15), (0, 38, R + 15), 1.4, "steel", segments=6) + _ring(0, 38, R + 15, 7, 1.3, "red", "y", 14, 5) + m.box(-7, 7, 37.2, 38.8, R + 14, R + 16, "red") + m.path_tube([(0, 22, R + 24), (0, 22, R + 30), (0, 14, R + 33), (0, 8, R + 33)], 3.4, "galv", sides=8, up=(1, 0, 0))
    t.add(a(out, 22), a(m.box(-16, 16, 2.6, 10, R + 4, R + 28, "concrete_dark", bevel=1.5), 22))
    t.add(a(m.tube((0, 128, R - 16), (0, 126, R + 16), 4.4, "galv", segments=10), -40), a(m.prism([(-7, 9), (9, 9), (6, 60), (4, 122), (-4, 122), (-8, 70)], R + .2, R + 4.6, "concrete_dark"), -40))
    # two blocks to stand on, stones and grass at the foot
    t.add(a(m.box(-24, 24, 2.6, 22, R + 5, R + 28, "mortar", bevel=1.4), 78), a(m.box(-22, 4, 21, 42, R + 6, R + 27, "mortar", bevel=1.4), 78))
    rnd = random.Random(4)
    for i in range(16):
        g = rnd.uniform(0, 360)
        if min(abs((g - q + 180) % 360 - 180) for q in (22, 78, 148)) < 9:
            continue
        for k in range(4):
            x, lean = rnd.uniform(-9, 9), rnd.uniform(-5, 5)
            h = rnd.uniform(11, 25)
            t.add(a(m.prism([(x - 1.6, 2.8), (x + 1.6, 2.8), (x + lean, h + 1)], R + 9 + 3.4 * k, R + 10.8 + 3.4 * k, ("leaf", "lime", "leaf_dark")[i % 3]), g))
    for g, k in ((-16, 13), (100, 10), (190, 15), (238, 9)):
        t.add(a(stone((0, k * .5 + 2.6, R + 14), (k, k * .7, k * .8), ("concrete", "ash", "mortar", "concrete_dark"), 12, int(g) + 300, .16), g))
    return metres(t)


def harvester():
    """A combine: the wide cutter in front with its reel, the cab above it, a tank full of maize, the long pipe folded along the side. Teal and
    cream, no maker's colours. The reel is a loose part that turns."""
    t = cm("farm_harvester_a", 45, .9)
    sw, two, dark = "teal", "cream", "charcoal"
    big_pair(t, "front", 146, 130, 92, 58, two, 14, 16)
    big_pair(t, "rear", 122, -236, 56, 36, two, 8, 12)
    t.add(m.box(-116, 116, 78, 108, 104, 156, dark, bevel=4), m.box(-104, 104, 48, 68, -248, -224, dark, bevel=3), m.box(-14, 14, 60, 112, -246, -226, dark))
    # the body: a low hull with sloping tail, panels on the sides
    hull = [(150, 112), (150, 250), (-250, 250), (-352, 214), (-380, 150), (-330, 118), (-210, 104)]
    t.add(side(hull, -132, 132, sw, bevel=6))
    for s in (1, -1):
        lo, hi = sorted((s * 128, s * 138))
        t.add(m.prism([(30, 188), (30, 238), (-246, 238), (-330, 210), (-346, 160), (-200, 150), (-130, 188)], lo, hi, sw, axis="x", bevel=3))
        t.add(_louvres(*sorted((s * 132, s * 140)), 184, 226, -226, -140, 5, "x"), m.box(*sorted((s * 134, s * 140.6)), 196, 206, -330, 24, two), m.box(*sorted((s * 134, s * 141)), 168, 174, -300, -280, dark))
        t.add(lip(130, 92, 100, 5, 118, 178, sw, 20, 150, 12)[0 if s > 0 else 10 ** 6:])
    # the tank: open, on top, with the maize in it
    t.add(m.box(-124, 124, 246, 256, -190, 60, sw, bevel=2))
    for z0, z1, tilt in ((58, 66, 1), (-196, -188, -1)):
        t.add(m.prism([(-124, 252), (124, 252), (142, 322), (-142, 322)], z0, z1, sw))
    for s in (1, -1):
        t.add(m.prism([(s * 116, 252), (s * 124, 252), (s * 142, 322), (s * 134, 322)], -190, 60, sw))
    t.add(m.box(-145, 145, 318, 324, 57, 68, two, bevel=1), m.box(-145, 145, 318, 324, -198, -187, two, bevel=1), pair(m.box(133, 145, 318, 324, -190, 60, two, bevel=1)))
    grain = _mound(0, 306, -65, lambda a: 1, lambda a, q: 34 * (1 - q ** 1.6), "reflect", 4, 24)
    for f in grain:
        f.pts = [(x * 134 / max(abs(math.sin(math.atan2(x, z + 65))), abs(math.cos(math.atan2(x, z + 65))), .72) if abs(x) + abs(z + 65) > 1e-6 else x, y, -65 + (z + 65) * 124 / max(abs(math.sin(math.atan2(x, z + 65))), abs(math.cos(math.atan2(x, z + 65))), .72) if abs(x) + abs(z + 65) > 1e-6 else z) for x, y, z in f.pts]
    t.add(m.prism([(-116, 258), (116, 258), (133, 307), (-133, 307)], -187, 57, "reflect"), grain)
    # engine hood behind it, exhaust, a rail
    t.add(m.prism([(-196, 248), (-196, 300), (-300, 292), (-332, 226), (-250, 246)], -108, 108, sw, axis="x", bevel=5), m.tube((70, 290, -236), (70, 346, -236), 6, "steel", segments=10), m.tube((70, 344, -236), (70, 356, -246), 6, "steel", segments=10), disc(-60, 292, -246, 17, 13, dark, "y", 16))
    t.add(m.box(-100, 100, 122, 150, -400, -372, dark, bevel=3), m.prism([(-366, 200), (-352, 214), (-424, 96), (-440, 98)], -96, 96, dark, axis="x"), pair(m.box(104, 124, 176, 204, -374, -352, "lamp_red", bevel=2)), pair(m.box(104, 124, 206, 218, -366, -346, "lamp_amber", bevel=1.6)))
    # the pipe that empties the tank, folded back along the left side
    t.add(m.path_tube([(128, 240, 40), (150, 262, 40), (156, 292, 24), (156, 306, -10), (156, 306, -350), (156, 292, -376)], 15, two, sides=10, up=(1, 0, 0)), m.box(130, 160, 270, 292, -304, -292, dark), m.box(118, 136, 214, 290, -304, -292, dark), m.lathe([(0, 0), (18, 0), (18, 8), (0, 8)], 14, dark, at=(156, 306, -30), axis="z", exact=True))
    # the cab: glass all round
    x1, z0, z1, y0, y1 = 82, 76, 226, 206, 372
    lean = lambda y: z1 + (y - y0) * .10
    t.add(m.box(-x1, x1, 196, 218, z0, z1 + 2, sw, bevel=3), m.box(-x1 - 5, x1 + 5, y1 - 10, y1 + 10, z0 - 6, lean(y1) + 12, two, bevel=6))
    for x in (-x1 + 5, x1 - 5):
        t.add(m.prism([(lean(214), 214), (lean(214) - 9, 214), (lean(y1) - 9, y1 - 6), (lean(y1), y1 - 6)], x - 5, x + 5, dark, axis="x"), m.box(x - 5, x + 5, 214, y1 - 6, z0, z0 + 10, dark), m.box(x - 5, x + 5, 214, y1 - 6, 142, 149, dark))
        t.add(m.prism([(z0 + 8, 216), (lean(216) - 7, 216), (lean(y1 - 7) - 7, y1 - 7), (z0 + 8, y1 - 7)], x - 1, x + 1, "glass", axis="x", mat="glass"))
    t.add(m.prism([(lean(216) - 3, 216), (lean(y1 - 7) - 3, y1 - 7), (lean(y1 - 7) - 5, y1 - 7), (lean(216) - 5, 216)], -x1 + 9, x1 - 9, "glass", axis="x", mat="glass"), m.box(-x1 + 8, x1 - 8, 214, 320, z0 + 1, z0 + 5, two))
    t.add(m.box(-22, 22, 216, 246, 104, 150, "black", bevel=4), m.box(-22, 22, 242, 306, 96, 110, "black", bevel=4), m.box(-9, 9, 216, 252, 178, 190, dark, bevel=2), m.move(steering(0, 0, 0, 19, 22), 0, 262, 174))
    for x in (-52, -26, 26, 52):
        t.add(m.box(x - 9, x + 9, y1 - 2, y1 + 9, lean(y1) + 6, lean(y1) + 15, "lamp_white", bevel=2))
    t.add(m.lathe([(0, 0), (8, 0), (8, 12), (5, 16), (0, 17)], 12, "lamp_amber", at=(60, y1 + 9, 100), exact=True))
    for s in (1, -1):
        t.add(m.path_tube([(s * 80, y1 - 4, lean(y1) + 4), (s * 118, y1 - 8, lean(y1) + 26), (s * 124, y1 - 20, lean(y1) + 28)], 2.4, dark, sides=6), m.box(*sorted((s * 112, s * 136)), 296, 354, lean(y1) + 24, lean(y1) + 33, dark, bevel=3), m.box(*sorted((s * 115, s * 133)), 300, 350, lean(y1) + 21, lean(y1) + 26, "galv"))
    # the ladder and a small landing with its rail at the door on the left
    t.add(m.box(78, 178, 200, 207, 78, 168, dark, bevel=1.4), _rail_round([(174, 206, 82), (174, 206, 122), (174, 206, 140)], 82, two, 2.2))
    for y in (52, 84, 116, 148, 180):
        t.add(m.box(182, 208, y, y + 4, 148, 184, dark, bevel=.8))
    for z in (148, 182):
        t.add(m.box(180, 186, 50, 206, z, z + 4, dark))
    t.add(m.box(172, 188, 198, 206, 146, 188, dark))
    # the throat and the cutter
    t.add(m.prism([(140, 118), (140, 186), (212, 178), (330, 92), (330, 36), (300, 34)], -54, 54, sw, axis="x", bevel=4), pair(ram((66, 104, 190), (66, 58, 316), 8, .4)), pair(m.box(52, 72, 96, 112, 172, 200, dark)), pair(m.box(52, 72, 48, 66, 308, 334, dark)))
    W = 296
    t.add(m.prism([(326, 14), (336, 96), (322, 98), (308, 60), (308, 14)], -W, W, sw, axis="x"), m.prism([(310, 12), (310, 22), (440, 12), (440, 6)], -W, W, "steel", axis="x"), m.box(-W, W, 94, 104, 318, 340, two, bevel=2), pair(m.box(120, 160, 0, 16, 316, 388, dark, bevel=4)))
    for s in (1, -1):
        t.add(m.prism([(300, 10), (300, 92), (350, 100), (420, 62), (508, 10), (440, 4)], *sorted((s * (W - 4), s * (W + 6))), two, axis="x", bevel=2))
        t.add(m.prism([(326, 92), (344, 92), (424, 114), (420, 122), (330, 106)], *sorted((s * (W - 14), s * (W - 4))), dark, axis="x"), ram((s * (W - 9), 78, 346), (s * (W - 9), 108, 400), 3.4, .4))
    # the screw that brings the crop to the middle
    t.add(m.tube((-W + 4, 44, 366), (W - 4, 44, 366), 14, two, segments=12))
    for i in range(16):
        x = -270 + 36 * i
        if abs(x) > 40:
            t.add(m.move(m.rotate(m.lathe([(0, -1.2), (25, -1.2), (25, 1.2), (0, 1.2)], 14, "steel", axis="x", exact=True), "y", 13 if x < 0 else -13), x, 44, 366))
    for i in range(24):                                         # the knife
        x = -W + 12.4 + 24.7 * i
        t.add(m.prism([(x - 6, 434), (x + 6, 434), (x, 458)], 6.6, 10.4, "steel", axis="y"))
    # the reel
    cy, cz, R = 112, 418, 44
    g = m.tube((-W + 6, cy, cz), (W - 6, cy, cz), 5, dark, segments=8)
    for i in range(6):
        a = math.tau * i / 6 + .3
        y, z = cy + R * math.cos(a), cz + R * math.sin(a)
        g += m.tube((-W + 14, y, z), (W - 14, y, z), 2.6, two, segments=6)
        for x in (-W + 16, -98, 98, W - 16):
            g += _beam((x, cy, cz), (x, y, z), 6, 3, two)
        for k in range(13):
            x = -W + 36 + 43.6 * k
            g += m.tube((x, y + 1, z), (x, y - 15, z - 3), .9, dark, segments=3, smooth=False)
    t.part("reel", (0, cy, cz), g)
    return metres(t)


def cattle_trailer():
    """A two-axle trailer for cattle: a steel floor under straw, slatted sides, half a roof, a ramp behind that is a loose part and folds down."""
    t = cm("farm_trailer_cattle_a", 45, .6)
    sw, r, W, A, B, F = "maroon", 34, 94, -196, 194, 60
    for name, z in (("axle1", 38), ("axle2", -38)):
        for s, hand in ((1, "left"), (-1, "right")):
            t.part("wheel_%s_%s" % (name, hand), (s * 107, r, z), wheel(s * 107, z, r, 20, "galv", segs=20))
        t.add(m.tube((-107, r, z), (107, r, z), 4, "black", segments=8), pair(m.box(70, 82, r - 4, F - 8, z - 5, z + 5, "charcoal")))
    guard = [(-82, 42), (-70, 71), (-54, 78), (54, 78), (70, 71), (82, 42), (76, 42), (66, 66), (52, 73), (-52, 73), (-66, 66), (-76, 42)]
    t.add(pair(m.prism(guard, W - 1, W + 25, "charcoal", axis="x")))
    t.add(m.box(-W, W, F - 8, F, A, B, "charcoal", bevel=1.5), m.box(-W + 6, W - 6, F - 1, F + 2.4, A + 6, B - 6, "wood"), pair(m.box(56, 66, F - 16, F - 6, A, B, "charcoal")))
    # the drawbar, jockey wheel, coupling
    for s in (1, -1):
        t.add(_beam((s * 58, F - 11, B - 30), (s * 4, F - 11, 292), 9, 9, "charcoal"))
    t.add(m.box(-7, 7, F - 17, F - 3, 282, 306, "charcoal", bevel=2), m.box(-5.5, 5.5, F - 19, F - 7, 302, 322, "steel", bevel=2), m.box(-2, 2, F - 6, F + 3, 296, 318, "steel", bevel=1), m.box(-20, 20, F - 16, F - 7, 254, 262, "charcoal"))
    t.add(m.tube((13, 14, 258), (13, F + 24, 258), 3, "steel", segments=10), m.tube((13, F + 24, 258), (13, F + 24, 270), 1.4, "steel", segments=6), m.lathe([(0, -3), (9, -3), (9, 3), (0, 3)], 14, "rubber", at=(13, 9, 258), axis="x", exact=True), m.box(8.6, 17.4, 8, 18, 255, 261, "steel"))
    # posts, a closed lower panel, slats above it, the rail on top
    top = 216
    for s in (1, -1):
        for z in (A + 4, A + 100, -1, B - 100, B - 4):
            t.add(m.box(*sorted((s * (W - 7), s * (W + 1.6))), F - 2, top, z - 4, z + 4, sw))
        t.add(m.box(*sorted((s * (W - 5), s * (W - 1))), F - 2, F + 54, A + 4, B - 4, sw), m.box(*sorted((s * (W - 7), s * (W + 1))), F + 52, F + 58, A + 4, B - 4, sw))
        for y in (134, 154, 174, 194):
            t.add(m.box(*sorted((s * (W - 4.6), s * (W - 1.4))), y - 5, y + 5, A + 4, B - 4, "galv"))
        t.add(m.box(*sorted((s * (W - 8), s * (W + 2))), top - 3, top + 4, A, B, sw, bevel=1), m.box(*sorted((s * (W - 2), s * (W + 1.8))), F + 6, F + 12, A + 30, A + 44, "lamp_amber"), m.box(*sorted((s * (W - 2), s * (W + 1.8))), F + 6, F + 12, B - 44, B - 30, "lamp_amber"))
    for x in (-W + 4, -32, 32, W - 4):
        t.add(m.box(x - 4, x + 4, F - 2, top, B - 7, B + 1.6, sw))
    t.add(m.box(-W + 3, W - 3, F - 2, F + 54, B - 5, B - 1, sw), m.box(-W, W, top - 3, top + 4, B - 8, B + 2, sw, bevel=1), m.box(-W, W, top - 3, top + 4, A - 2, A + 8, sw, bevel=1), pair(m.box(74, 92, F + 58, F + 66, B, B + 4, "reflect")))
    for y in (134, 154, 174, 194):
        t.add(m.box(-W + 3, W - 3, y - 5, y + 5, B - 4.6, B - 1.4, "galv"))
    # the roof over the front half, corrugated, round
    n = 24
    arc = [(W + 5) * math.sin(math.radians(-72 + 144 * i / n)) / math.sin(math.radians(72)) for i in range(n + 1)]
    lift = [top + 3 + 22 * (math.cos(math.radians(-72 + 144 * i / n)) - math.cos(math.radians(72))) / (1 - math.cos(math.radians(72))) for i in range(n + 1)]
    t.add(m.prism(list(zip(arc, lift)) + [(x * .985, y - 2.4) for x, y in zip(arc[::-1], lift[::-1])], -6, B + 10, "galv", smooth=True))
    for z in (0, B - 4):
        t.add(m.prism([(x * .985, y - 1.6) for x, y in zip(arc[1:-1], lift[1:-1])] + [(W - 8, top), (-W + 8, top)], z - 3, z + 3, sw) if z else m.prism([(x * .985, y - 1.6) for x, y in zip(arc[1:-1], lift[1:-1])] + [(x * .95, y - 8) for x, y in zip(arc[-3:1:-1], lift[-3:1:-1])], z - 3, z + 3, sw))
    # a gate halfway, straw on the floor
    for y in (92, 124, 156, 188):
        t.add(m.box(-W + 6, W - 6, y - 3, y + 3, -4, 0, "galv"))
    rnd = random.Random(8)
    t.add(_mound(0, F + 2, 30, lambda a: 1, lambda a, q: 7 * (1 - q * q), "bread", 3, 20))
    for f in t.nodes[t.name][-(20 * 3 + 1):]:
        f.pts = [(x * 70, y, 30 + (z - 30) * 130) for x, y, z in f.pts]
    for i in range(26):
        x, z, a = rnd.uniform(-60, 60), rnd.uniform(-60, 130), rnd.uniform(0, math.pi)
        q = math.hypot(x / 70, (z - 30) / 130)
        y = F + 2 + 7 * max(0, 1 - q * q)
        t.add(m.tube((x - 9 * math.cos(a), y - .6, z - 9 * math.sin(a)), (x + 9 * math.cos(a), y + 2, z + 9 * math.sin(a)), .8, ("thatch", "cream")[i % 2], segments=3, smooth=False))
    # behind: lamps under the floor, plate, and the ramp standing closed
    t.add(m.box(-W, W, F - 20, F - 6, A - 4, A + 3, "charcoal", bevel=1), pair(m.box(66, 90, F - 18, F - 8, A - 6, A, "lamp_red", bevel=1)), pair(m.box(52, 64, F - 18, F - 8, A - 6, A, "lamp_amber", bevel=1)), m.box(-24, 24, F - 19, F - 8, A - 5.6, A, "sign_white"))
    g = m.box(-W + 6, W - 6, F + 1, F + 104, A - 5, A - 1, sw)
    for i in range(6):                                          # bars on the inside, so hooves hold
        g += m.box(-W + 10, W - 10, F + 10 + 16 * i, F + 14 + 16 * i, A - 2, A + 2, "wood")
    for x in (-W + 9, 0, W - 9):
        g += m.box(x - 4, x + 4, F + 1, F + 142, A - 8, A - 3, sw)
    for y in (F + 116, F + 136):
        g += m.box(-W + 6, W - 6, y - 5, y + 5, A - 6, A - 3, "galv")
    g += pair(m.tube((56, F - 1, A - 5), (76, F - 1, A - 5), 2.6, "steel", segments=8)) + pair(m.box(W - 12, W + 3, F + 92, F + 98, A - 9, A + 2, "steel", bevel=.8))
    t.part("ramp", (0, F - 1, A - 5), g)
    return metres(t)


def scarecrow():
    """Old clothes stuffed with straw on two sticks, a face of sacking, a straw hat. In centimetres."""
    t = cm("farm_scarecrow_a", 50, .3)
    rnd = random.Random(12)
    t.add(limb([(0, 0, 0), (.6, 40, 0), (-.4, 90, 0), (.3, 150, 0)], [2.6, 2.4, 2.2, 2.0], "bark", 7), limb([(-68, 127, 0), (-30, 129.5, .4), (0, 130, 0), (34, 129, -.4), (68, 131.5, 0)], [1.5, 1.8, 1.9, 1.8, 1.5], "bark", 7))
    t.add(_ring(0, 129.6, 0, 3.0, .9, "sand", "y", 8, 4))
    ring = lambda w, d, y, x=0.0, z=0.0: egg(w, d, y, z, 2.6, 12, x)
    # the coat: open rags at the hem, a patch, buttons, a rope for a belt
    coat = [ring(17, 9.5, 74), ring(17.5, 10, 80), ring(15.4, 9, 92), ring(17, 10, 106), ring(19, 10, 120), ring(16, 8.4, 129), ring(7, 6.4, 134.5)]
    t.add(loft(coat, "blue"))
    for i in range(9):
        a = math.tau * i / 9
        x, z = 16.6 * math.sin(a), 9.2 * math.cos(a)
        side_ = (math.cos(a), 0, -math.sin(a) * .56)
        p = lambda q, y, k: (x * k + side_[0] * q, y, z * k + side_[2] * q)
        t.add(m.outward(_wedge(p(-5, 76, 1.0), p(5, 76, 1.0), p(rnd.uniform(-2, 2), rnd.uniform(63, 69), 1.05), (x * .09, 0, z * .12), "blue")))
    t.add(_ring(0, 0, 0, 1, .055, "sand", "y", 14, 4))
    for f in t.nodes[t.name][-14 * 4:]:
        f.pts = [(x * 16.6, 92 + y * 20, z * 10.0) for x, y, z in f.pts]
    t.add(m.tube((3, 92, 9.6), (4.4, 83, 11.4), .9, "sand", segments=5), m.tube((1.4, 92, 9.8), (-1.4, 82, 11.2), .9, "sand", segments=5))
    for y in (100, 108, 116):
        t.add(m.lathe([(0, 0), (1.5, 0), (1.2, 1), (0, 1)], 10, "reflect", at=(0, y, 9.3 if y > 100 else 8.8), axis="z", exact=True))
    t.add(m.prism([(-13, 104), (-5.6, 103), (-5, 111), (-12.6, 112)], 7.4, 10.6, "red"), m.prism([(6, 80), (13, 81), (12.4, 88), (6.4, 87.4)], 6.6, 10.4, "ochre"))
    # sleeves hang from the stick, straw out of the cuffs
    for s in (1, -1):
        rows = []
        for x, r, y in ((12, 7.8, 125), (24, 7.2, 126.4), (38, 6.4, 125.6), (50, 6.6, 126), (55, 7.4, 126)):
            rows.append([(s * x, y + r * math.cos(math.tau * i / 9), .82 * r * math.sin(math.tau * i / 9)) for i in range(9)])
        t.add(loft(rows, "blue"))
        t.add(m.box(*sorted((s * 41, s * 47)), 127.6, 133.4, -3, 3.4, "ochre", bevel=.8))
        for i in range(8):
            a = math.tau * i / 8
            t.add(m.tube((s * 53, 126 + 3 * math.cos(a), 2.6 * math.sin(a)), (s * rnd.uniform(62, 69), 124 + 9 * math.cos(a) + rnd.uniform(-2, 2), 7 * math.sin(a)), .75, ("thatch", "reflect", "sand")[i % 3], segments=3, smooth=False))
    # trousers of sacking, two short legs with straw at the ends
    for s in (1, -1):
        rows = [ring(6.4, 6, 28, s * 9.4), ring(6, 5.6, 36, s * 9), ring(7, 6.4, 52, s * 8.4), ring(7.6, 6.6, 68, s * 6.8), ring(6.6, 5.6, 80, s * 6)]
        t.add(loft(rows, "wood_dark"))
        for i in range(8):
            a = math.tau * i / 8
            t.add(m.tube((s * 9.4 + 3.4 * math.sin(a), 30, 3.2 * math.cos(a)), (s * 9.4 + 6.4 * math.sin(a), rnd.uniform(17, 21), 6 * math.cos(a)), .75, ("thatch", "reflect", "sand")[i % 3], segments=3, smooth=False))
    t.add(m.prism([(-13, 46), (-5.4, 45), (-5, 55), (-12.6, 55.6)], 4.4, 7.8, "teal"))
    # the head: a sack tied at the neck, buttons for eyes, a stitched mouth, a carrot of cloth
    head = [ring(4.4, 4.2, 132), ring(3.8, 3.7, 136), ring(8.6, 8, 141), ring(11, 10, 149), ring(10.8, 10, 157), ring(7.8, 7.4, 164), ring(2.6, 2.4, 167)]
    t.add(loft(head, "sand"), _ring(0, 136, 0, 4.4, 1, "red", "y", 12, 4))
    for x, sw in ((-4, "charcoal"), (4.2, "blue")):
        t.add(m.lathe([(0, 0), (1.9, 0), (1.6, 1.3), (0, 1.3)], 12, sw, at=(x, 153, 8.6), axis="z", exact=True))
    t.add(m.tube((0, 149.6, 9), (0, 148.4, 13.6), 1.5, "orange", segments=8, r1=.5), m.path_tube([(-5, 145.4, 8.0), (-2.4, 143.8, 8.9), (0, 143.4, 9.2), (2.4, 143.8, 8.9), (5, 145.4, 8.0)], .55, "charcoal", sides=5))
    for x, y in ((-3.4, 144.4), (-1.1, 143.6), (1.1, 143.6), (3.4, 144.4)):
        t.add(m.box(x - .35, x + .35, y - 1.7, y + 1.7, 8.0, 9.9, "charcoal"))
    # the hat, tipped a little, with a frayed brim, a band and straw hair under it
    hat = m.lathe([(0, 0), (20.6, -1.4), (21, -.4), (11.4, 1.8), (10.6, 9.6), (8.6, 12.8), (3, 13.6), (0, 13.2)], 16, "thatch", exact=True) + m.lathe([(9, 1.6), (12, 1.4), (11.5, 4.8), (9, 4.8)], 16, "red", exact=True)
    for i in range(11):
        a = math.tau * i / 11 + .1
        hat += m.tube((17 * math.sin(a), -.7, 17 * math.cos(a)), (rnd.uniform(22.5, 25) * math.sin(a), -2.4, rnd.uniform(22.5, 25) * math.cos(a)), .6, "thatch", segments=3, smooth=False)
    t.add(m.move(m.rotate(hat, "z", 6), 0, 160, -.6))
    for i in range(10):
        a = math.radians(70 + 220 * i / 9)
        t.add(m.tube((8.4 * math.sin(a), 160, 8 * math.cos(a)), (13 * math.sin(a), rnd.uniform(146, 150), 12 * math.cos(a)), .8, ("reflect", "thatch")[i % 2], segments=3, smooth=False))
    # a heap of earth at the foot
    t.add(_mound(0, 0, 0, lambda a: 17 + 2 * math.sin(3 * a), lambda a, q: 6 * (1 - q * q) + .2, "wood_dark", 3, 14))
    return metres(t)


def _wedge(a, b, c, inward, sw):
    """A rag: a triangle with a little thickness towards `inward`."""
    part = m.new_part()
    lo = [m.sub(p, inward) for p in (a, b, c)]
    hi = (a, b, c)
    return [m.Face(list(hi), sw, 0.0, "main", False, part), m.Face(lo[::-1], sw, 0.0, "main", False, part)] + [m.Face([hi[i], lo[i], lo[(i + 1) % 3], hi[(i + 1) % 3]], sw, 0.0, "main", False, part) for i in range(3)]


def vineyard():
    """Three metres of a trellised row: a post, two old vines, wires, leaves and black grapes, the drip pipe. Rows are made end to end along x."""
    t = cm("farm_vineyard_row_a", 60, .4)
    rnd = random.Random(21)
    t.add(m.lathe([(0, 0), (5, 0), (4.6, 150), (4, 156), (0, 157)], 10, "wood", exact=True))
    for y in (74, 104, 134):
        t.add(m.tube((-150, y, 5 if y > 80 else 0), (150, y, 5 if y > 80 else 0), .55, "galv", segments=4))
        if y > 80:
            t.add(m.tube((-150, y, -5), (150, y, -5), .55, "galv", segments=4), m.box(-1.2, 1.2, y - 1.4, y + 1.4, -6, 6, "steel"))
    t.add(m.tube((-150, 33, 1), (150, 33, 1), 1.0, "black", segments=6), m.tube((-150, 36, 0), (150, 36, 0), .5, "galv", segments=4), m.box(-1.4, 1.4, 31, 38, -5.4, 5.4, "steel"))
    balls = []
    for x in (-75, 75):
        w = rnd.uniform(-2, 2)
        t.add(limb([(x, -.5, 0), (x + 3 + w, 14, 1.4), (x - 3, 30, -1.4), (x + 2, 48, 1.2), (x - 1, 64, 0), (x, 74, 0)], [5.4, 4.0, 3.6, 3.4, 3.8, 4.2], "bark", 8))
        for s in (1, -1):
            t.add(limb([(x, 71, 0), (x + s * 14, 76, .8), (x + s * 34, 74.6, -.6), (x + s * 56, 75.6, .4), (x + s * 73, 74.4, 0)], [3.6, 2.8, 2.3, 1.9, 1.4], "bark", 7))
            for k in range(4):                                  # canes that climb between the wires
                q = x + s * (10 + 17 * k)
                t.add(limb([(q, 74, 0), (q + rnd.uniform(-3, 3), 104, rnd.uniform(-3, 3)), (q + rnd.uniform(-6, 6), 136, rnd.uniform(-3, 3))], [.9, .75, .5], "wood_dark", 4))
    for i in range(10):
        x = -135 + 30 * i
        balls.append(((x, 118 + (4 if i % 2 else -3), 2 * math.sin(i * 2.1)), (20, 33, 17)))
    leaves = foliage(balls, [("leaf", .10), "leaf", "leaf", "leaf_dark"], 670, 16, 7.2, (.7, .35, -.15), .5, 6, "leaf_dark", deep=.68)
    keep = {}
    for f in leaves:
        keep.setdefault(f.part, []).append(f)
    t.add([f for fs in keep.values() if max(abs(p[0]) for g in fs for p in g.pts) < 150.6 or getattr(fs[0], "mat", "") == "core" for f in fs])
    for f in t.nodes[t.name]:
        f.pts = [(max(-150, min(150, x)), y, z) for x, y, z in f.pts]
    # bunches hang under the leaves on both sides
    for i in range(10):
        x, s = -130 + 28.8 * i, 1 if i % 2 else -1
        z, y = s * rnd.uniform(6, 10), rnd.uniform(84, 89)
        t.add(m.tube((x, 101, z * .3), (x, y, z), .6, "leaf_dark", segments=4))
        for yy, n, rr in ((0, 4, 3.4), (-4.6, 3, 2.7), (-9, 1, 0)):
            for k in range(n):
                a = math.tau * k / n + yy
                t.add(m.lathe([(0, -3.1), (2.7, -1.5), (2.7, 1.5), (0, 3.1)], 5, "purple", at=(x + rr * math.sin(a), y + yy, z + rr * math.cos(a)), exact=True))
    return plants.metres(t, (3.0, 1.57, .80))


# ---------------------------------------------------------------- the mine
def headframe():
    """The tower over a gold mine's shaft: steel legs, two long stays against the pull of the ropes, two big wheels on top, a cage in the
    guides. The wheels turn. It is no real mine's."""
    t = cm("mine_headframe_a", 40, 3)
    st, X, Z0, Z1, top = "galv_dark", 190, -520, -60, 2440
    shaft = -360
    levels = [70, 470, 870, 1270, 1670, 2070, top]
    post = lambda x, z: m.box(x - 21, x + 21, 40, top + 10, z - 21, z + 21, st)
    for x in (-X, X):
        for z in (Z0, Z1):
            t.add(post(x, z), m.box(x - 46, x + 46, 0, 60, z - 46, z + 46, "concrete", bevel=5))
    for i, y in enumerate(levels):
        if i:
            for x in (-X, X):
                t.add(m.box(x - 14, x + 14, y - 16, y + 16, Z0, Z1, st))
            for z in (Z0, Z1):
                t.add(m.box(-X, X, y - 16, y + 16, z - 14, z + 14, st))
    for y0, y1 in zip(levels, levels[1:]):
        if y0 > 100:                                            # braces, crossed on the sides, single at the front so the cage shows
            for x in (-X, X):
                t.add(_beam((x - 7, y0, Z0), (x - 7, y1, Z1), 18, 12, st), _beam((x + 7, y1, Z0), (x + 7, y0, Z1), 18, 12, st))
            t.add(_beam((-X, y0, Z0 - 6), (X, y1, Z0 - 6), 12, 18, st), _beam((X, y0, Z0 + 6), (-X, y1, Z0 + 6), 12, 18, st))
        up = (levels.index(y0) % 2) * 2 - 1
        if y0 > 100:
            t.add(_beam((-up * X, y0, Z1), (up * X, y1, Z1), 12, 18, st))
    # the stays, tied to each other and to the tower
    foot, head = (330, 40, 560), (172, top - 10, Z1)
    at = lambda s, k: tuple((s if i == 0 else 1) * (foot[i] + (head[i] - foot[i]) * k) for i in range(3))
    for s in (1, -1):
        t.add(_beam(at(s, 0), at(s, 1), 52, 44, st), m.box(*sorted((s * 270, s * 390)), 0, 64, 500, 620, "concrete", bevel=6))
        for k in (.18, .345, .51, .675, .84):
            x, y, z = at(s, k)
            t.add(_beam((x, y, z), (s * X, y, Z1), 22, 18, st))
        ks = (.18, .345, .51, .675, .84)
    for k in ks:
        t.add(_beam(at(1, k), at(-1, k), 24, 20, st))
    for a, b in zip(ks, ks[1:]):
        t.add(_beam(at(1, a), at(-1, b), 16, 12, st), _beam(at(-1, a), at(1, b), 16, 12, st))
    # the deck of the wheels
    t.add(m.box(-X - 60, X + 60, top + 4, top + 22, Z0 - 40, Z1 + 210, "charcoal", bevel=3), pair(m.box(X + 20, X + 56, top - 30, top + 8, Z0 - 30, Z1 + 200, st)), m.box(-X - 50, X + 50, top - 30, top + 8, Z1 + 168, Z1 + 200, st), m.box(-X - 50, X + 50, top - 30, top + 8, Z0 - 34, Z0 - 6, st))
    for s in (1, -1):
        t.add(_beam((s * X, top - 330, Z1 + 10), (s * X, top - 20, Z1 + 180), 22, 18, st), m.box(*sorted((s * (X - 12), s * (X + 30))), top - 36, top - 12, Z1, Z1 + 190, st))
    h = top + 21
    t.add(_rail_round([(-X - 54, h, Z1 + 204), (-X - 54, h, -140), (-X - 54, h, Z0 - 34), (0, h, Z0 - 34), (X + 54, h, Z0 - 34), (X + 54, h, -140), (X + 54, h, Z1 + 204), (0, h, Z1 + 204), (-X - 54, h, Z1 + 204)], 110, "reflect", 5, sides=4))
    # the wheels: rim with a groove, twelve spokes, bearings on blocks
    R, cy, cz = 236, top + 290, shaft + 236
    for s, hand in ((1, "left"), (-1, "right")):
        x = s * 76
        g = m.lathe([(R - 34, -13), (R + 4, -17), (R + 4, -12), (R - 10, -5), (R - 10, 5), (R + 4, 12), (R + 4, 17), (R - 34, 13)], 28, "maroon", at=(x, cy, cz), axis="x", exact=True)
        g += m.lathe([(0, -34), (34, -34), (40, -20), (40, 20), (34, 34), (0, 34)], 16, "maroon", at=(x, cy, cz), axis="x", exact=True)
        for i in range(12):
            a, q = math.tau * i / 12, 14 * (1 if i % 2 else -1)
            g += m.tube((x + q, cy + 30 * math.cos(a), cz + 30 * math.sin(a)), (x + q * .5, cy + (R - 26) * math.cos(a), cz + (R - 26) * math.sin(a)), 6.4, "maroon", segments=5)
        t.part("sheave_" + hand, (x, cy, cz), g)
        for q in (x - 58, x + 58) if s > 0 else (x - 58,):
            t.add(m.prism([(cz - 76, h - 2), (cz + 76, h - 2), (cz + 28, cy + 4), (cz - 28, cy + 4)], q - 12, q + 12, st, axis="x", bevel=2), m.box(q - 20, q + 20, cy - 24, cy + 26, cz - 30, cz + 30, "charcoal", bevel=5))
    t.add(m.tube((-150, cy, cz), (150, cy, cz), 13, "steel", segments=10))
    # a beam to lift them with, and the red lamp for aircraft
    for x in (-X - 30, X + 30):
        t.add(m.box(x - 11, x + 11, h - 2, 3010, cz - 11, cz + 11, st), _beam((x, h, cz - 150), (x, 2960, cz), 14, 12, st), _beam((x, h, cz + 150), (x, 2960, cz), 14, 12, st))
    t.add(m.box(-X - 60, X + 60, 2996, 3030, cz - 13, cz + 13, "yellow", bevel=3), m.box(80, 120, 2960, 3000, cz - 20, cz + 20, "charcoal", bevel=4), m.lathe([(0, 0), (11, 0), (11, 14), (7, 22), (0, 24)], 12, "lamp_red", at=(-X - 30, 3028, cz), exact=True))
    # ropes: straight down the shaft, and slanting to the winder's house
    house = (0, 260, 560)
    d = (house[2] - cz, house[1] - cy)
    q, a0 = math.hypot(*d), math.atan2(d[1], d[0])
    turn = math.acos((R - 6) / q)
    tz, ty = cz + (R - 6) * math.cos(a0 + turn), cy + (R - 6) * math.sin(a0 + turn)
    for s in (1, -1):
        x, low = s * 76, 560 if s > 0 else 30
        t.add(m.tube((x, low, cz - R + 6), (x, cy, cz - R + 6), 4, "black", segments=6), m.tube((x, ty, tz), (x, house[1] - 30, house[2]), 4, "black", segments=6))
        arc = [math.pi + (a0 + turn - math.pi) * k / 8 for k in range(9)]
        t.add(m.path_tube([(x, cy + (R - 6) * math.sin(a), cz + (R - 6) * math.cos(a)) for a in arc], 4, "black", sides=4, up=(1, 0, 0)))
    # the winder's house the ropes run into
    t.add(m.box(-190, 190, 0, 210, 430, 640, "brick", bevel=0), m.prism([(410, 206), (660, 206), (660, 222), (410, 268)], -206, 206, "galv", axis="x", bevel=3), m.box(-190, 190, 200, 232, 430, 445, "brick"))
    t.add(m.box(-110, 110, 236, 266, 520, 600, "charcoal", bevel=2), m.box(-46, 46, -.5, 170, 636, 645, "teal", bevel=1), pair(m.box(90, 160, 90, 160, 636, 645, "charcoal")), pair(m.box(94, 156, 94, 156, 638, 647, "navy")))
    # the shaft: a concrete collar, darkness, guides, and the cage at the bank with its gate
    t.add(m.box(-X + 10, X - 10, 0, 6, Z0 + 40, -190, "black"))
    t.add(m.box(-X + 4, X - 4, 0, 74, Z0 + 26, Z0 + 56, "concrete", bevel=3), m.box(-X + 4, X - 4, 0, 74, -216, -186, "concrete", bevel=3), pair(m.box(X - 40, X - 4, 0, 74, Z0 + 30, -190, "concrete", bevel=3)), m.box(-X + 4, X - 4, 0, 30, -190, Z1 + 20, "concrete", bevel=3))
    for x in (-148, -4, 4, 148):
        t.add(m.box(x - 5, x + 5, 4, top - 10, shaft - 6, shaft + 6, "steel"))
    for y in levels[1:-1]:
        t.add(m.box(-X, X, y - 9, y + 9, shaft - 16, shaft - 5, st))
    cage = m.box(12, 140, 78, 86, -430, -290, "charcoal") + m.box(12, 140, 330, 340, -430, -290, "yellow", bevel=2)
    for x in (16, 136):
        for z in (-426, -294):
            cage += m.box(x - 5, x + 5, 80, 336, z - 5, z + 5, "yellow")
    for y in (120, 160, 200, 240):
        cage += m.box(14, 138, y - 3, y + 3, -296, -291, "yellow") + m.box(14, 138, y - 3, y + 3, -429, -424, "yellow") + m.box(12.4, 18, y - 3, y + 3, -426, -294, "yellow") + m.box(134, 139.6, y - 3, y + 3, -426, -294, "yellow")
    cage += m.box(64, 88, 338, 372, -372, -348, "charcoal", bevel=3)
    for x in (22, 130):
        cage += _beam((x, 338, -360), (76, 470, -360), 5, 5, "steel")
    cage += m.box(66, 86, 460, 570, -370, -350, "steel", bevel=3)
    t.add(cage, pair(m.box(136, 158, 76, 84, -372, -348, "steel")), pair(m.box(-2, 14, 76, 84, -368, -352, "steel")))
    # gates in front, and the stair: ladders from landing to landing on the right
    t.add(_rail_round([(-X + 24, 73, -201), (-60, 73, -201), (60, 73, -201), (X - 24, 73, -201)], 110, "reflect", 4, sides=4))
    for i, y in enumerate([0] + levels[1:-1]):
        y1 = levels[i + 1]
        x, z = -X - 40, -330 if i % 2 else -240
        t.add(m.box(-X - 74, -X + 10, y1 - 6, y1 + 6, -390, -180, "galv") if i < 5 else [])
        rungs = m.rotate(ladder(-20, 20, y + (0 if i == 0 else 4), y1 + (90 if i < 5 else 20), 0, 8, 2.6, "reflect"), "y", 90)
        t.add(m.move(rungs, -X - 74 if i % 2 else -X - 74, 0, z))
    return metres(t)


def _ore(x, y, z, k, seed, gold=False):
    return stone((x, y, z), (k, k * .78, k * .9), ("ash", "concrete_dark", "ash", "charcoal"), 11, seed, .2, turn=seed * 37) + ([] if not gold else m.box(x - k * .16, x + k * .16, y + k * .30, y + k * .60, z + k * .30, z + k * .72, "reflect", bevel=.4))


def _light_rail(x, y, z0, z1):
    """The pack's rail at three quarters: 12 high, for a mine's narrow track."""
    g = _rail([(0, 0, z0), (0, 0, z1)])
    for f in g:
        f.pts = [(x + .75 * a, y + .75 * b, c) for a, b, c in f.pts]
    return g


def mine_cart():
    """An ore cart on a piece of its narrow track. The tub is a loose part that tips sideways, the axles with their wheels turn."""
    t = cm("mine_cart_a", 40, .35)
    G, y0 = 30, 6
    for z in (-72, -24, 24, 72):
        t.add(m.box(-48, 48, 0, 7, z - 8, z + 8, "wood_dark", bevel=1))
    for s in (1, -1):
        t.add(_light_rail(s * G, y0, -90, 90))
        for z in (-72, -24, 24, 72):
            t.add(m.box(s * G - 8.4, s * G + 8.4, 6.6, 8.4, z - 3, z + 3, "charcoal"))
    r, y = 13, y0 + 12
    for node, z in (("axle_front", 32), ("axle_rear", -32)):
        g = m.tube((-39, y + r, z), (39, y + r, z), 2.4, "steel", segments=8)
        for s in (1, -1):
            w = m.lathe([(0, -4), (r + 3, -4), (r + 3, -2.2), (r, -1.4), (r - .6, 4), (r - 3.4, 4), (r - 4.4, 2), (5, 2), (4.4, 6), (0, 6)], 16, "steel", axis="x", exact=True)
            g += m.move(w if s > 0 else m.rotate(w, "y", 180), s * (G + .4), y + r, z)
        t.part(node, (0, y + r, z), g)
    # the frame: two side bars with bearings, buffers and hooks
    f = "charcoal"
    t.add(pair(m.box(36.6, 41, 28, 38, -58, 58, f, bevel=1)), *[m.box(-41, 41, 29, 38, q - 4, q + 4, f, bevel=1) for q in (-56, 56)], *[pair(m.box(35.4, 43, 24, 36, q - 7, q + 7, f, bevel=1.4)) for q in (-32, 32)])
    for s in (1, -1):
        t.add(m.box(-9, 9, 30, 39, *sorted((s * 58, s * 70)), f, bevel=1.4), m.box(-12, 12, 28, 41, *sorted((s * 68, s * 73)), "steel", bevel=1.4), _ring(0, 31, s * 77, 4.2, 1.1, "steel", "y", 12, 6))
        # the cradle the tub rocks on
        t.add(m.prism([(-26, 37), (26, 37), (14, 54), (-14, 54)], *sorted((s * 44, s * 50)), f, axis="z", bevel=1))
    t.add(m.box(-10, 10, 33, 38, -56, 56, f))
    # the tub
    shape = [(-14, 53), (14, 53), (40, 76), (43, 104), (39, 104), (36, 78), (12, 57), (-12, 57), (-36, 78), (-39, 104), (-43, 104), (-40, 76)]
    whole = [(-14, 53), (14, 53), (40, 76), (43, 104), (-43, 104), (-40, 76)]
    sw = "brick"
    g = m.prism(shape, -60, 60, sw, axis="z") + m.prism(whole, -64, -59, sw, axis="z", bevel=.8) + m.prism(whole, 59, 64, sw, axis="z", bevel=.8)
    g += pair(m.box(38, 46.4, 100, 106, -66, 66, "galv_dark", bevel=1)) + m.box(-46, 46, 100, 106, 58, 66.4, "galv_dark", bevel=1) + m.box(-46, 46, 100, 106, -66.4, -58, "galv_dark", bevel=1)
    for z in (-34, 0, 34):
        for s in (1, -1):
            g += _beam((s * 41.4, 76, z), (s * 44.2, 102, z), 5, 3, "galv_dark") + _beam((s * 15, 53.4, z), (s * 41, 76.4, z), 5, 3, "galv_dark")
    for s in (1, -1):
        g += m.lathe([(0, 0), (6, 0), (6, 4), (0, 4)], 12, "steel", at=(0, 57, 47 if s > 0 else -51), axis="z", exact=True) + m.path_tube([(-14, 88, s * 63), (-14, 88, s * 70), (14, 88, s * 70), (14, 88, s * 63)], 1.5, "galv_dark", sides=6)
    fill = m.prism([(-33, 74), (33, 74), (38, 95), (-38, 95)], -59.4, 59.4, "charcoal", axis="z")
    g += fill
    rnd = random.Random(3)
    for i, (x, z) in enumerate(((-22, -44), (4, -42), (26, -40), (-26, -14), (0, -16), (24, -12), (-20, 14), (8, 16), (28, 20), (-26, 42), (0, 44), (24, 46), (-10, -28), (12, 0), (-8, 30))):
        k = rnd.uniform(12.5, 16) if i < 12 else rnd.uniform(14, 17)
        k = min(k, 40 - abs(x), 61 - abs(z)) if i < 12 else k
        x *= .86
        g += _ore(x, 97 + (0 if i < 12 else 10), z, max(k, 11), 10 + i, i % 4 == 1)
    t.part("tub", (0, 57, 0), g)
    return metres(t)


def tunnel():
    """Four metres of a mine tunnel: rough rock, timber sets, a lamp on its cable, a narrow track. Pieces fit end to end along z."""
    t = cm("mine_tunnel_a", 30, .8)
    L, rnd = 200, random.Random(17)
    # the rock: an outer block and an inner vault, one closed skin, both ends flat and always the same
    n = 22
    inner, outer = [], []
    for i in range(n + 1):
        a = math.pi * i / n
        x, y = -math.cos(a), math.sin(a)
        inner.append((158 * math.copysign(abs(x) ** .62, x), 22 + 218 * abs(y) ** .62))
        outer.append((198 * math.copysign(abs(x) ** .5, x), 296 * abs(y) ** .42))
    zs = [-L, -160, -118, -74, -30, 14, 58, 104, 150, L]
    part, rows = m.new_part(), []
    for j, z in enumerate(zs):
        rough = 0 < j < len(zs) - 1
        jig = lambda k: rnd.uniform(-k, k) if rough else 0
        up = [(x + jig(8) - (rnd.uniform(0, 14) if rough else 0) * (1 if x > 0 else -1), max(y + jig(9), 14), z + jig(9)) for x, y in inner]
        up[0], up[-1] = (-158 + abs(jig(8)), 0, z), (158 - abs(jig(8)), 0, z)
        out = [(x + jig(5) * (abs(x) < 190), y + (jig(8) if y > 60 else 0), z + jig(6)) for x, y in outer]
        out[0], out[-1] = (-198, 0, z), (198, 0, z)
        rows.append(out + up[::-1])
    k = len(rows[0])
    mark = lambda i: ("concrete_dark", "ash", "concrete_dark", "concrete")[rnd.randrange(4)]
    fs = []
    for a, b in zip(rows, rows[1:]):
        for i in range(k):
            h = (i + 1) % k
            inside = n + 1 <= i < k - 1
            floor = i == k - 1 or i == n
            sw = "bark" if floor else ("ash" if inside else "concrete_dark")
            tone = rnd.uniform(-.06, .07)
            fs += [m.Face([a[i], b[i], b[h]], sw, tone, "main", False, part), m.Face([a[i], b[h], a[h]], sw, tone + rnd.uniform(-.03, .03), "main", False, part)]
    for row, rev in ((rows[0], True), (rows[-1], False)):
        for i in range(n):
            q = [row[i], row[i + 1], row[k - 2 - i], row[k - 1 - i]]
            fs.append(m.Face(q if rev else q[::-1], "concrete_dark", -.05, "main", False, part))
    t.add(m.outward(fs))
    t.add(m.box(-157.8, 157.8, 0, 18, -L, L, "wood_dark"))
    # timber sets: two props, a cap, wedges and boards behind
    for z in (-110, 90):
        for s in (1, -1):
            t.add(limb([(s * 126, 14, z), (s * 124, 110, z + 1), (s * 121, 206, z)], [11, 10.4, 10], "wood", 10), m.box(*sorted((s * 104, s * 142)), 16, 23, z - 17, z + 17, "wood_dark", bevel=1), m.prism([(s * 108, 217), (s * 140, 217), (s * 140, 224), (s * 108, 221)], z - 9, z + 9, "wood_dark"))
        t.add(m.tube((-143, 213, z), (143, 213, z), 11.5, "wood", segments=10))
        for x in (-86, -28, 34, 92):
            t.add(m.box(x - 13, x + 13, 220, 226, z - 34, z + 34, "wood_dark", bevel=.8))
            t.add(m.box(x - 7, x + 7, 225, 262, z - 9, z + 9, "wood_dark"))
    # the lamp, its cable along the roof, a pipe for air
    t.add(m.path_tube([(60, 200, -L), (60, 199, -155), (60, 203, -110), (60, 197, -10), (60, 203, 90), (60, 199, 150), (60, 200, L)], 1.5, "black", sides=5, up=(1, 0, 0)))
    t.add(m.tube((60, 200, -10), (60, 184, -10), 1.2, "black", segments=5), m.lathe([(0, 0), (4, 0), (5, 3), (11, 8), (11, 9.4), (3.6, 12), (0, 12)], 14, "charcoal", at=(60, 174, -10), exact=True), m.lathe([(0, -9), (4, -8), (5.6, -3), (4.4, 2), (0, 3)], 12, "lamp_white", at=(60, 175, -10), exact=True))
    for z in (-110, 90):
        t.add(m.box(58, 62, 201, 206, z - 3, z + 3, "steel"))
    t.add(m.tube((-108, 176, -L), (-108, 176, L), 8, "reflect", segments=12))
    for z in (-110, 90):
        t.add(_ring(-108, 176, z, 9, 1.4, "steel", "z", 14, 5), m.box(-122, -114, 173, 179, z - 2, z + 2, "steel"))
    # the track
    for z in (-175, -125, -75, -25, 25, 75, 125, 175):
        t.add(m.box(-48, 48, 14, 24, z - 9, z + 9, "wood_dark", bevel=1))
    for s in (1, -1):
        t.add(_light_rail(s * 30, 23, -L, L))
    for x, z, kk in ((-128, 0, 17), (132, -40, 14), (-120, 150, 12), (128, 150, 18), (-134, -160, 13), (118, -160, 9), (84, 30, 7), (-80, 60, 6)):
        t.add(stone((x, 17 + kk * .5, z), (kk, kk * .72, kk * .85), ("ash", "concrete_dark", "concrete", "charcoal"), 11, int(x + z) + 400, .18, turn=z))
    m.rotate(t.nodes[t.name], "y", 90)                          # its two ends are kept exactly: `joins` looks along x
    t.scale(.01).settle(joins=True)
    m.rotate(t.nodes[t.name], "y", -90)
    return t


def conveyor():
    """A belt that carries ore up: a steel frame on legs, a hopper at the foot, rollers, a drum and its motor at the head, a walkway."""
    t = cm("mine_conveyor_a", 40, .6)
    a, b = (52, 440), (238, -440)                               # height and place of the belt's two drums
    rise = math.atan2(b[0] - a[0], a[1] - b[1])
    c, s_ = math.cos(rise), math.sin(rise)
    long = math.hypot(b[0] - a[0], b[1] - a[1])
    P = lambda x, d, h: (x, a[0] + d * s_ + h * c, a[1] - d * c + h * s_)       # d along the belt from the foot, h square above it

    def slab(x0, x1, d0, d1, h0, h1, sw, bevel=0.0):
        g = m.box(x0, x1, h0, h1, d0, d1, sw, bevel=bevel)
        for f in g:
            f.pts = [P(x, d, h) for x, h, d in f.pts][::-1]
        return m.outward(g)

    st, r = "blue", 17
    # the belt: up on top as a shallow trough, back below
    W = 38
    trough = [(-W, 10), (-20, 1.0), (20, 1.0), (W, 10), (W, 12.4), (20, 3.4), (-20, 3.4), (-W, 12.4)]
    
    def run(sect, d0, d1, sw):
        part = m.new_part()
        p, q = [P(x, d0, h) for x, h in sect], [P(x, d1, h) for x, h in sect]
        n = len(sect)
        return m.outward([m.Face(p[::-1], sw, 0.0, "main", False, part), m.Face(q, sw, 0.0, "main", False, part)] + [m.Face([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], sw, 0.0, "main", False, part) for i in range(n)])
    t.add(run([(x, h + r) for x, h in trough], 24, long - 24, "charcoal"), slab(-W, W, 0, long, -r - 2.4, -r, "charcoal"))
    for d in (0, long):
        x0 = P(0, d, 0)
        t.add(m.tube((-W - 14, x0[1], x0[2]), (W + 14, x0[1], x0[2]), 4, "steel", segments=8), m.tube((-W, x0[1], x0[2]), (W, x0[1], x0[2]), r + 2.4, "charcoal", segments=18), pair(m.box(W + 4, W + 15, x0[1] - 9, x0[1] + 9, x0[2] - 11, x0[2] + 11, "galv_dark", bevel=2)))
    for d0, d1 in ((0, 25), (long - 25, long)):
        t.add(slab(-W, W, d0, d1, r - .6, r + 3.2, "charcoal"))
    # side frames: two rails with a zigzag between them
    n = 12
    for s in (1, -1):
        x0, x1 = sorted((s * (W + 5), s * (W + 11)))
        t.add(slab(x0, x1, -8, long + 8, 4, 12, st), slab(x0, x1, 40, long - 40, -40, -33, st))
        for i in range(n):
            d0, d1 = 42 + (long - 84) * i / n, 42 + (long - 84) * (i + 1) / n
            p, q = P(s * (W + 8), d0, -36 if i % 2 else 8), P(s * (W + 8), d1, 8 if i % 2 else -36)
            t.add(_beam(p, q, 5, 4, st))
        for d in (42, long - 42):
            t.add(slab(x0, x1, d - 3, d + 3, -38, 8, st))
    for i in range(10):                                         # rollers under the belt, a bracket each side
        d = 60 + (long - 120) * i / 9
        t.add(m.tube(P(-20, d, r - 4), P(20, d, r - 4), 4.6, "steel", segments=8))
        for s in (1, -1):
            t.add(m.tube(P(s * 20, d, r - 4), P(s * (W + 1), d, r + 5.4), 4.2, "steel", segments=8), m.tube(P(s * (W - 1), d, r + 4.6), P(s * (W + 8), d, 9), 1.8, "galv_dark", segments=5))
        if i % 3 == 1:
            t.add(m.tube(P(-W - 7, d, -r - 6.4), P(W + 7, d, -r - 6.4), 4.4, "steel", segments=8))
        if i % 3 == 0:
            t.add(slab(-W - 8, W + 8, d - 3, d + 3, -39, -34, st))
    # legs on concrete blocks
    for d in (250, 520, 790):
        q = P(0, d, -36)
        for s in (1, -1):
            t.add(_beam((s * (W + 8), q[1] + 2, q[2]), (s * (W + 20), 8, q[2] + 6), 9, 9, st), m.box(*sorted((s * (W + 6), s * (W + 34))), 0, 13, q[2] - 14, q[2] + 26, "concrete", bevel=2))
        if q[1] > 60:
            y = q[1]
            t.add(_beam((-W - 17, 34, q[2] + 5), (W + 9, y - 6, q[2]), 5, 5, st), _beam((W + 17, 34, q[2] + 5), (-W - 9, y - 6, q[2]), 5, 5, st))
    q = P(0, 34, -8)
    t.add(pair(m.box(W + 3, W + 15, 0, q[1] + 2, q[2] - 7, q[2] + 7, st)), pair(m.box(W - 4, W + 24, 0, 8, q[2] - 18, q[2] + 18, "concrete", bevel=1.5)))
    # the hopper at the foot
    y0, y1, z0, z1 = 94, 142, 322, 430
    for s in (1, -1):
        t.add(m.prism([(s * 24, y0), (s * 28, y0), (s * 62, y1), (s * 58, y1)], z0 - 4, z1 + 4, "ochre"))
        t.add(m.box(*sorted((s * 55, s * 60)), 48, y1 - 4, 340, 348, "ochre"), m.box(*sorted((s * 55, s * 60)), 48, y1 - 4, 404, 412, "ochre"), m.box(*sorted((s * 44, s * 60)), 48, 56, 338, 414, "ochre"))
    t.add(m.prism([(-28, y0 - 8), (28, y0 - 8), (62, y1), (-62, y1)], z1, z1 + 5, "ochre"), m.prism([(-28, y0 + 5), (28, y0 + 5), (62, y1), (-62, y1)], z0 - 5, z0, "ochre"), pair(m.box(58, 65, y1 - 4, y1 + 2, z0 - 7, z1 + 7, "ochre", bevel=1)), m.box(-65, 65, y1 - 4, y1 + 2, z1 + 1, z1 + 8, "ochre", bevel=1), m.box(-65, 65, y1 - 4, y1 + 2, z0 - 8, z0 - 1, "ochre", bevel=1))
    t.add(m.prism([(-34, y0 + 8), (34, y0 + 8), (54, y1 - 10), (-54, y1 - 10)], z0 - 2, z1 + 2, "charcoal"))
    rnd = random.Random(9)
    for i, (x, z) in enumerate(((-34, 344), (-4, 340), (30, 346), (-30, 374), (4, 376), (36, 378), (-36, 406), (-2, 410), (32, 408))):
        t.add(_ore(x, y1 - 6 + (6 if i == 4 else 0), z, 18, 60 + i))
    # ore on the belt
    for i in range(24):
        d = 150 + (long - 200) * i / 23 + rnd.uniform(-8, 8)
        x = rnd.uniform(-15, 15)
        k = rnd.uniform(9, 14)
        t.add(_ore(*P(x, d, r + 2 + k * .44), k, 80 + i))
    # head: a chute, the motor on its shelf with a guard over the drive
    z = b[1]
    t.add(pair(m.prism([(z - 34, 214), (z + 6, 206), (z + 20, 284), (z - 40, 284)], W + 12, W + 16, "ochre", axis="x")), m.prism([(z - 46, 176), (z - 40, 176), (z - 36, 284), (z - 42, 284)], -W - 16, W + 16, "ochre", axis="x"), m.box(-W - 16, W + 16, 280, 286, z - 43, z + 22, "ochre", bevel=1), pair(m.prism([(z - 46, 176), (z - 22, 180), (z - 20, 224), (z - 42, 224)], W + 12, W + 16, "ochre", axis="x")))
    q = P(0, long - 74, 0)
    t.add(slab(-W - 58, -W - 6, long - 112, long - 40, -10, -4, "galv_dark"), m.lathe([(0, -26), (12, -26), (17, -20), (17, 18), (12, 24), (0, 24)], 14, "teal", at=(-W - 32, q[1] + 16, q[2]), axis="x", exact=True), m.box(-W - 50, -W - 16, q[1] - 6, q[1] + 4, q[2] - 12, q[2] + 12, "charcoal", bevel=1.5), slab(-W - 24, -W - 12, long - 84, long + 12, -8, 26, "reflect", 2))
    # the walkway on the left with its rail
    x0, x1 = W + 12, W + 60
    t.add(slab(x0 - 4, x1, 70, long - 20, -14, -9, "galv"))
    for i in range(13):
        d = 90 + (long - 130) * i / 12
        t.add(slab(x0, x1 - 2, d - 1.6, d + 1.6, -10, -6, "charcoal"))
    for i in range(6):
        d = 74 + (long - 98) * i / 5
        p = P(x1 - 3, d, -12)
        t.add(m.tube(p, (p[0], p[1] + 104, p[2]), 1.9, "reflect", segments=6), _beam(P(x1 - 5, d, -13), P(W + 9, d, -35), 4, 4, st))
    for high in (56, 103):
        p, q = P(x1 - 3, 74, -12), P(x1 - 3, long - 24, -12)
        t.add(m.tube((p[0], p[1] + high, p[2]), (q[0], q[1] + high, q[2]), 1.9, "reflect", segments=6))
    return metres(t)


# ---------------------------------------------------------------- the harbour's edge
def quay():
    """Four metres of quay: a concrete deck, a yellow edge, a bollard with a rope on it, tyres hung on chains against the wall, a ladder down.
    Pieces fit end to end along x; the water side is the front."""
    t = cm("harbour_quay_a", 40, .6)
    H, Z = 150, 182
    t.add(m.box(-200, 200, 0, H - 26, -200, Z - 8, "concrete_dark"), m.box(-200, 200, H - 26, H, -200, Z, "concrete"))
    t.add(m.prism([(-197, 4), (197, 4)] + [(197 - 19.7 * i, (27, 33, 25, 30, 38, 29, 24, 34, 28, 35)[i % 10] if i % 20 else 29) for i in range(21)], Z - 12, Z - 5.4, "tank_rib", tone=-.10))               # weed at the water line
    t.add(m.box(-197, 197, H - 4, H + 2.4, Z - 27, Z - 7, "reflect"))
    for z in (-70, 60):
        t.add(m.box(-197, 197, H - 2, H + 2.2, z - 1.4, z + 1.4, "concrete_dark"))
    t.add(m.box(-1.4, 1.4, H - 2, H + 2.2, -197, Z - 28, "concrete_dark"))
    # the bollard on its plate
    bx, bz = -72, 112
    t.add(m.box(bx - 34, bx + 34, H - 1, H + 5, bz - 34, bz + 34, "charcoal", bevel=1.5), m.lathe([(0, 0), (25, 0), (22, 5), (17, 12), (16, 30), (19, 38), (27, 42), (28, 48), (23, 54), (0, 57)], 20, "charcoal", at=(bx, H + 4, bz), exact=True, colours=["charcoal"] * 5 + ["reflect"] * 4))
    for a in (1, -1):
        for b in (1, -1):
            t.add(m.lathe([(0, 0), (3.6, 0), (3.6, 4), (0, 4)], 6, "steel", at=(bx + 26 * a, H + 4, bz + 26 * b), exact=True))
    for i in range(3):                                          # rope: three turns, and the end over the edge
        t.add(_ring(bx, H + 15 + 5.6 * i, bz, 19.2, 2.9, "sand", "y", 16, 6))
    t.add(m.path_tube([(bx + 19, H + 26, bz + 4), (bx + 24, H + 18, bz + 30), (bx + 28, H + 6, bz + 52), (bx + 29, H + 4.8, Z - 4), (bx + 30, H - 6, Z + 5.4), (bx + 30, H - 60, Z + 5.4), (bx + 30, 0, Z + 5.4)], 2.9, "sand", sides=7, up=(1, 0, 0)))
    for i, r in enumerate((26, 20.4, 14.8, 9)):                 # the rest coiled flat
        t.add(_ring(42, H + 2.6, 96, r, 2.9, "sand", "y", 16, 5))
    # tyres on chains: loose links all the way
    for x in (-140, 2, 144):
        y, r, w = 82, 32, 22
        t.add(m.move(m.rotate(m.lathe([(r * .56, -w * .36), (r * .62, -w * .5), (r * .86, -w * .5), (r, -w * .30), (r, w * .30), (r * .86, w * .5), (r * .62, w * .5), (r * .56, w * .36)], 16, "rubber"), "x", 90), x, y, Z + w * .5 - 8.6))
        for s in (1, -1):
            a, b = (x + s * 21, y + 18, Z + 3), (x + s * 27, H - 13, Z + 1.6)
            for i in range(5):
                k0, k1 = i / 5 - .02, (i + 1) / 5 + .05
                p, q = [tuple(u + (v - u) * k for u, v in zip(a, b)) for k in (k0, k1)]
                t.add(_beam(p, q, 5.4 if i % 2 else 2.2, 2.2 if i % 2 else 5.4, "galv_dark"))
            t.add(m.box(x + s * 27 - 5, x + s * 27 + 5, H - 19, H - 8, Z - 1, Z + 4.4, "steel", bevel=1))
    # the ladder let into the wall
    lx = 73
    for x in (lx - 19, lx + 19):
        t.add(m.path_tube([(x, 0, Z + 6), (x, H - 2, Z + 6), (x, H + 26, Z + 2), (x, H + 34, Z - 12), (x, H + 26, Z - 24), (x, H - 1, Z - 26)], 2.2, "reflect", sides=6, up=(1, 0, 0)))
        for y in (40, 112):
            t.add(m.box(x - 2.4, x + 2.4, y - 2.4, y + 2.4, Z - 9, Z + 6, "reflect"))
    for i in range(6):
        t.add(m.tube((lx - 19, 12 + 25 * i, Z + 6), (lx + 19, 12 + 25 * i, Z + 6), 1.9, "reflect", segments=6))
    # a drain, a ring let into the deck, a patch of newer concrete
    t.add(m.box(112, 152, H - 1, H + 2.6, -20, 20, "charcoal", bevel=.8), *[m.box(116 + 8 * i, 120 + 8 * i, H + 2, H + 5, -16, 16, "galv_dark") for i in range(5)])
    t.add(_ring(-140, H + 3, -10, 11, 2.2, "galv_dark", "y", 16, 6), m.box(-154, -146, H - 1, H + 7, -14, -6, "steel", bevel=1))
    return t.scale(.01).settle(joins=True)


def buoys():
    """What lies on a small harbour's quay: a heap of net with its floats, two orange buoys, a marker with a flag, crates of fish on ice."""
    t = cm("harbour_buoy_nets_a", 50, .35)
    rnd = random.Random(31)
    # the heap: a low mound, and over it the net itself, gathered into thick folds that lie across each other
    reach = lambda a: 54 + 9 * math.sin(2 * a + .6) + 5 * math.sin(3 * a)
    high = lambda a, q: 27 * max(0, 1 - q ** 2.2) * (1 + .16 * math.sin(2 * a + 1)) + .2
    cx, cz = -34, -6
    t.add(_mound(cx, 0, cz, lambda a: .84 * reach(a), high, "teal", 5, 22, lambda a, q: -.08))
    on = lambda a, q, up=.5: (cx + reach(a) * q * math.sin(a), max(high(a, q), 0) + up, cz + reach(a) * q * math.cos(a))
    over = lambda x, z, up: (cx + x, 27 * max(0, 1 - (math.hypot(x / 58, z / 50)) ** 2.2) + up, cz + z)
    folds = [([(-50, 30), (-34, 14), (-20, 24), (-4, 6), (12, 16), (28, -2), (46, 10)], "teal", 0.0), ([(-46, -18), (-30, -28), (-12, -12), (6, -26), (24, -14), (42, -26)], "teal", .07),
             ([(-52, 6), (-36, -6), (-18, 6), (0, -8), (18, 4), (36, -12), (50, -8)], "tank_rib", .10), ([(-26, 40), (-10, 30), (4, 36), (20, 26), (38, 28)], "teal", -.07), ([(-14, -40), (-20, -20), (-8, -2), (-14, 16), (0, 34)], "teal", .04)]
    for i, (line, sw, tone) in enumerate(folds):
        n = len(line)
        fine = []
        for k in range(2 * n - 1):
            a, b = line[k // 2], line[min(n - 1, (k + 1) // 2)]
            fine.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        rad = [(rnd.uniform(6.4, 9.6), rnd.uniform(5.4, 8.4)) for _ in fine]
        rad[0], rad[-1] = (3.4, 3), (3.4, 3)
        t.add(limb([over(x, z, 3.4 + (3.6 if i > 1 else 0) + (4.6 if i == 4 else 0) + 1.2 * math.sin(2.1 * k + i)) for k, (x, z) in enumerate(fine)], rad, sw, 7, helper=(0, 1, 0), tone=tone))
    line = [on(.4 + 5.0 * i / 20, .62 + .16 * math.sin(i * 1.1), 9.5) for i in range(21)]      # the head rope with its corks
    t.add(m.path_tube(line, 1.3, "sand", sides=3))
    for i in range(1, 20, 3):
        p, q = line[i], line[i + 1]
        d = m.norm(m.sub(q, p))
        t.add(m.tube(m.sub(p, m.mul(d, 4.6)), m.add(p, m.mul(d, 4.6)), 4.4, "reflect" if i % 2 else "sign_white", segments=7))
    # two round buoys with an eye, one on the heap
    def buoy(x, y, z, r, tilt, turn, sw="orange"):
        g = m.lathe([(r * math.sin(math.pi * k / 9), -r * math.cos(math.pi * k / 9)) for k in range(9)] + [(r * .26, r * .97), (r * .24, r * 1.22), (0, r * 1.24)], 14, sw, exact=True, colours=[sw] * 9 + ["blue", "blue"])
        g += _ring(0, r * 1.28, 0, r * .17, r * .07, "blue", "z", 10, 5)
        return m.move(m.rotate(m.rotate(g, "z", tilt), "y", turn), x, y, z)
    t.add(buoy(44, 21.6, 44, 22, 66, 40), buoy(6, 17.6, 58, 18, -70, 10, "red"))
    # the marker: a pole through a float, a weight below, a flag
    a, b = (-94, 4.4, -58), (84, 90, -48)
    at = lambda k: tuple(u + (v - u) * k for u, v in zip(a, b))
    t.add(m.tube(a, b, 1.5, "wood", segments=8), m.tube(at(.30), at(.42), 11, "sign_white", segments=16), m.tube(at(.42), at(.47), 11, "orange", segments=16), m.tube(at(-.01), at(.07), 4, "galv_dark", segments=10))
    p, q = at(.86), at(.985)
    t.add(_flag(p, q, 24, "charcoal"))
    # crates of fish: one full on another, one empty on its side
    def crate(x, y, z, turn, sw, full):
        w, d, h = 27, 18, 17
        g = m.box(-w, w, 0, 2, -d, d, sw)
        for s in (1, -1):
            g += m.box(-w, w, 1, h, *sorted((s * d, s * (d - 1.6))), sw) + m.box(*sorted((s * w, s * (w - 1.6))), 1, h, -d + 1, d - 1, sw) + m.box(-w - 1.2, w + 1.2, h - 2.4, h, *sorted((s * (d - 1.9), s * (d + 1.2))), sw) + m.box(*sorted((s * (w - 1.9), s * (w + 1.2))), h - 2.4, h, -d, d, sw)
            g += m.box(-8, 8, h - 8, h - 4.4, *sorted((s * (d - .6), s * (d + .7))), "charcoal")
            for q in (-16, 16):
                g += m.box(q - 1.4, q + 1.4, 1, h - 2, *sorted((s * (d - .6), s * (d + .9))), sw)
        if full:
            g += m.box(-w + 1, w - 1, 1.6, 11.5, -d + 1, d - 1, "sign_white")
            for i in range(3):                                  # ice
                q = rnd.uniform(1.6, 2.6)
                g += m.move(m.rotate(m.box(-q, q, -q * .7, q * .7, -q, q, ("sign_white", "galv")[i % 3 == 0]), "y", rnd.uniform(0, 90)), rnd.uniform(-w + 5, w - 5), 12, rnd.uniform(-d + 5, d - 5))
            for i in range(7):
                g += m.move(m.rotate(_fish(17, ("steel", "galv", "pink")[i % 3]), "y", 90 + rnd.uniform(-16, 16)), -19 + 6.4 * i, 14.4 + (i % 2) * 1.6, rnd.uniform(-2, 2))
        return m.move(m.rotate(g, "y", turn), x, y, z)
    t.add(crate(70, 0, -8, 8, "blue", None), crate(70, 16.6, -8, 5, "blue", True))
    # a coil of rope in front
    for i, r in enumerate((13, 13.6, 12.8)):
        t.add(_ring(-70 + .5 * (i % 2), 1.8 + 3.3 * i, 58, r, 1.9, "sand", "y", 14, 5))
    t.add(m.path_tube([(-57, 9.6, 58), (-50, 5, 62), (-44, 1.7, 66), (-34, 1.7, 68), (-26, 1.7, 65)], 1.7, "sand", sides=6))
    return metres(t)


def _flag(p, q, long, sw):
    """A small three-cornered flag that hangs from a slanting pole."""
    part = m.new_part()
    tip = (min(p[0], q[0]) - 2, p[1] - long * .72, p[2] + 3)
    n = (0, 0, .8)
    hi, lo = [m.add(v, n) for v in (p, q, tip)], [m.sub(v, n) for v in (p, q, tip)]
    return m.outward([m.Face(hi, sw, 0.0, "main", False, part), m.Face(lo[::-1], sw, 0.0, "main", False, part)] + [m.Face([hi[i], lo[i], lo[(i + 1) % 3], hi[(i + 1) % 3]], sw, 0.0, "main", False, part) for i in range(3)])


def _fish(long, sw):
    """A fish lying along x, its middle at 0."""
    k = long / 17
    rows = []
    for x, h, w in ((-16, .5, .4), (-13, 2.4, 1.5), (-7, 4.1, 2.4), (3, 3.8, 2.2), (12.6, 1.1, .7)):
        rows.append([(x * k, h * k * .55 * math.cos(math.tau * i / 6), w * k * 1.5 * math.sin(math.tau * i / 6)) for i in range(6)])
    g = loft(rows, sw)
    g += m.prism([(12 * k, -.8 * k), (12 * k, .8 * k), (18 * k, 5 * k), (16 * k, 0), (18 * k, -5 * k)], -.5 * k, .5 * k, sw, axis="y")
    return g + m.box(-13.2 * k, -11.8 * k, .5 * k, 2.1 * k, -.7 * k, .7 * k, "black")


THINGS = {"veh_excavator_a": excavator, "veh_grader_a": grader, "veh_truck_mine_a": mine_truck,
          "farm_reservoir_a": reservoir, "farm_harvester_a": harvester, "farm_trailer_cattle_a": cattle_trailer, "farm_scarecrow_a": scarecrow, "farm_vineyard_row_a": vineyard,
          "mine_headframe_a": headframe, "mine_cart_a": mine_cart, "mine_tunnel_a": tunnel, "mine_conveyor_a": conveyor,
          "harbour_container_a": container, "harbour_dolos_a": dolos, "harbour_quay_a": quay, "harbour_buoy_nets_a": buoys}
