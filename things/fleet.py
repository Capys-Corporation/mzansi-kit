"""Trucks, emergency and building machines, boats, trains and aircraft, in centimetres. No maker's face, no badges,
no operator's colours, blank plates. Left-hand traffic: the driver sits on the right (-x)."""
import math

import numpy as np

from kit import mesh as m
from kit.flesh import Flesh, curve
from things.animals import tube
from things.common import cm, metres
from things.housing import _beam, _ring, block, disc
from things.veh import arch, dark_arch, lettering, lip, rounded, steering


def pair(faces):
    """The same piece left and right."""
    return faces + m.mirror_x(faces)


def wheel(x, z, r, w, hub="galv", sw="rubber", segs=20):
    """A wheel standing on the ground, w wide, centred on x."""
    out = m.lathe([(0, -w / 2), (r * .86, -w / 2), (r, -w * .34), (r, w * .34), (r * .86, w / 2), (r * .62, w / 2), (r * .58, w * .36), (r * .22, w * .30), (r * .20, w * .46), (0, w * .46)], segs, sw,
                  colours=[sw] * 5 + [hub, hub, "charcoal", "charcoal"], axis="x", exact=True)
    if x < 0:
        m.rotate(out, "y", 180)
    return m.move(out, x, r, z)


def side(profile, x0, x1, sw, bevel=0.0):
    """An outline of (z, y) seen from the side, pushed from x0 to x1."""
    return m.prism(profile, x0, x1, sw, axis="x", bevel=bevel)


def seam(z0, y0, z1, y1, sw="charcoal", w=1.5):
    """A painted line on a side panel."""
    if z0 == z1:
        return (sw, [m.rect(z0 - w / 2, y0, z0 + w / 2, y1)])
    return (sw, [m.rect(z0, y0 - w / 2, z1, y0 + w / 2)])


def lamps(t, x, y, z, back=False, w=12, h=8):
    s = -1 if back else 1
    t.add(pair(m.box(x - w, x + w, y - h, y + h, *sorted((z - s, z + s * 2.4)), "lamp_red" if back else "lamp_white", bevel=.8)))
    t.add(pair(m.box(x - w, x + w, y + h + 1.4, y + h + 6, *sorted((z - s, z + s * 2.2)), "lamp_amber", bevel=.6)))


def plate(t, y, z, back=False):
    t.add(m.box(-22, 22, y, y + 10, *sorted((z + (1 if back else -1), z + (-1.6 if back else 1.6))), "sign_white"))


def tail_bar(t, y, z, half=112, chrome="charcoal"):
    """The bar under the back of a truck with all its lamps in one row each side, and the plate in the middle."""
    t.add(m.box(-half, half, y - 8, y + 8, z, z + 10, chrome, bevel=1.5))
    for x0, x1, sw in ((half - 17, half - 5, "lamp_amber"), (half - 35, half - 18.5, "lamp_red"), (half - 43, half - 36.5, "lamp_white")):
        t.add(pair(m.box(x0, x1, y - 5.4, y + 5.4, z - 2.4, z + 2, sw, bevel=.7)))
    t.add(m.box(-24, 24, y - 5.6, y + 5.6, z - 2, z + 2, "sign_white"))


def seat(x, y, z, w=22, high=50, sw="seat"):
    out = side([(z - 10, y), (z + 12, y), (z + 5, y + high), (z - 9, y + high + 2)], x - w, x + w, sw)
    return out + side([(z - 12, y + high + 1), (z + 1, y + high + 1), (z - 1, y + high + 13), (z - 11, y + high + 13)], x - w * .5, x + w * .5, sw)


def cab(t, sw, back, front, axle=212, high=250, half=108, floor=62, r=48, panes=None, trim="charcoal"):
    """The cab of a truck: arches over the front wheels, a flat face with a slot grille of our own, clear windows all round,
    two seats, the steering wheel on the right. panes: where each side window begins and ends; the last one follows the front."""
    belt, ar, top = 150, 60, high - 22
    lean = lambda y: front - 1 - (y - belt) * .15               # the line of the front posts
    panes = panes or [(back + 16, None)]
    lines = []
    for z0, z1 in panes:
        low = lambda z: floor + 9 if abs(z - axle) > ar + 7 else 48 + math.sqrt((ar + 8) ** 2 - (z - axle) ** 2)
        lines.append(seam(z0, low(z0), z0, belt - 8))
        if z1 is None:
            lines.append(seam(front - 13, floor + 12, front - 13, belt - 8))
    body = rounded([(back, floor)] + arch(axle, r, ar, floor, 11) + [(front - 5, floor), (front, floor + 7), (front, belt - 6), (front - 3, belt), (back, belt)], half, 5, sw, paint=dict(regions=lines))
    dark_arch(body, axle, r, ar, "black")
    m.recolour(body, "interior", lambda f, n, c: n[1] > .95 and abs(c[1] - belt) < 1)
    t.add(body, m.box(-half + 38, half - 38, r - 2, r + ar - 3, axle - ar + 5, axle + ar - 5, "black"), lip(axle, r, ar - 1, 5, half - 5, half + 2, trim, 14, 166, bevel=.6))
    # posts, roof, the back wall with its window
    post = side([(lean(belt), belt - 2), (lean(belt) - 13, belt - 2), (lean(top) - 13, top + 2), (lean(top), top + 2)], half - 15, half - 2, sw)
    for i, (z0, z1) in enumerate(panes):
        a = back if i == 0 else panes[i - 1][1]
        post += m.box(half - 14, half - 2, belt - 2, top + 2, a, z0, sw)
        if z1 is None:
            post += m.prism([(z0 - 1, belt), (lean(belt) - 12, belt), (lean(top) - 12, top + 1), (z0 - 1, top + 1)], half - 9, half - 7, "glass", axis="x", mat="glass")
        else:
            post += m.box(half - 9, half - 7, belt, top + 1, z0 - 1, z1 + 1, "glass", mat="glass")
        post += m.box(half - 1, half + 2.4, belt - 17, belt - 13, z0 + 7, z0 + 25, trim)
    post += m.box(half - 15, half + 1.4, belt - 3, belt + 3, back + 6, front - 15, trim)
    t.add(pair(post), rounded([(back, top), (lean(top) + 2, top), (lean(top) - 3, high - 7), (lean(top) - 16, high), (back, high)], half - 1, 6, sw, steps=3))
    for y0, y1, x0, x1 in ((belt - 2, 174, -half + 13, half - 13), (208, top + 2, -half + 13, half - 13), (172, 210, -half + 13, -46), (172, 210, 46, half - 13)):
        t.add(m.box(x0, x1, y0, y1, back, back + 6, sw))
    t.add(m.box(-47, 47, 173, 209, back + 2, back + 3.6, "glass", mat="glass"))
    # the windscreen in its rubber, wipers, a visor above
    t.add(m.prism([(lean(belt) - 3, belt), (lean(top) - 3, top + 1), (lean(top) - 5, top + 1), (lean(belt) - 5, belt)], -half + 14, half - 14, "glass", axis="x", mat="glass"))
    t.add(m.box(-half + 14, half - 14, belt - 3, belt + 4, front - 12, front - .2, trim), side([(lean(top) - 4, top + 3), (lean(top) + 13, top - 5), (lean(top) + 14, top - 2), (lean(top) - 2, top + 9)], -half + 12, half - 12, trim))
    for x in (-62, 8):
        t.add(m.tube((x, belt + 2, lean(belt + 2) - 2), (x + 48, belt + 24, lean(belt + 24) - 2.4), 1.1, "black", segments=5))
    # the face
    t.add(m.box(-half + 22, half - 22, 90, 134, front - 3, front + 2, "black", bevel=1))
    for i in range(4):
        t.add(m.box(-half + 26, half - 26, 94.5 + 10 * i, 99.5 + 10 * i, front, front + 4, "steel"))
    t.add(m.box(-half - 1, half + 1, 38, 72, front - 23, front + 9, trim, bevel=3))
    lamps(t, half - 23, 53, front + 8.6, w=15, h=8)
    plate(t, 47, front + 9)
    t.add(pair(m.box(half - 34, half - 20, high - 2, high + 4, lean(top) - 26, lean(top) - 16, "lamp_amber", bevel=1)))
    q = lean(200)
    mirror = m.tube((half - 6, 204, q - 7), (half + 15, 206, q + 5), 1.6, trim, segments=5) + m.tube((half - 6, 166, lean(166) - 7), (half + 15, 166, q + 5), 1.6, trim, segments=5)
    mirror += m.box(half + 9, half + 25, 160, 210, q + 1, q + 9, trim, bevel=2) + m.box(half + 11, half + 23, 163, 207, q - .8, q + 2, "galv")
    t.add(pair(mirror))
    # inside
    t.add(m.box(-half + 16, half - 16, belt - 1, belt + 11, front - 46, front - 14, "charcoal", bevel=2), m.move(m.copy(steering(0, 0, 0, 21, 34)), -48, belt + 23, front - 58), seat(-48, belt - 1, front - 108), seat(48, belt - 1, front - 108))
    if len(panes) > 1:
        t.add(*[seat(x, belt - 1, back + 26) for x in (-62, 0, 62)])


def chassis(t, z0, z1, axles, r=48, w=30, track=88, hub="galv", twin=()):
    """Two long rails, axles and wheels; the axles in `twin` carry broad double tyres."""
    t.add(pair(m.box(28, 42, 58, 78, z0, z1, "charcoal")))
    for z in axles:
        x, wide = (track - 5, w + 14) if z in twin else (track, w)
        t.add(wheel(x, z, r, wide, hub), wheel(-x, z, r, wide, hub), m.tube((-track, r, z), (track, r, z), 6, "black", segments=8))
        t.add(pair(m.box(30, 40, r, 60, z - 14, z + 14, "black")))


def flaps(t, z, x0=63, x1=105, y0=22, y1=70):
    """Rubber flaps behind the wheels, hanging from a bar."""
    t.add(pair(m.box(x0, x1, y0, y1, z - 1, z + 1, "rubber")), pair(m.box(36, x1, y1 - 4, y1, z - 2, z + 2, "charcoal")))


def tanks(t, z0, z1):
    """Diesel on the left, batteries on the right, between the wheels."""
    t.add(m.lathe([(0, 0), (17, 0), (19, 2), (19, z1 - z0 - 2), (17, z1 - z0), (0, z1 - z0)], 16, "steel", at=(72, 66, z0), axis="z", exact=True))
    for z in (z0 + 14, z1 - 14):
        t.add(m.box(38, 72, 60, 72, z - 3, z + 3, "charcoal"), m.lathe([(17, -2), (20.4, -2), (20.4, 2), (17, 2)], 16, "charcoal", at=(72, 66, z), axis="z", exact=True))
    t.add(m.box(-92, -38, 48, 78, z0 + 6, z1 - 6, "charcoal", bevel=1.5), m.box(-94.6, -91, 53, 73, z0 + 12, z1 - 12, "galv_dark"))


def box_truck():
    t = cm("veh_truck_box_a", 45, .7)
    chassis(t, -332, 190, (212, -190), track=91, twin=(-190,))
    cab(t, "blue", 142, 300)
    t.add(side([(262, 248), (270, 251), (196, 292), (150, 304), (150, 248)], -92, 92, "blue", bevel=1.6))                                      # the wind sheet on the roof
    t.add(pair(m.box(22, 46, 77, 102, -334, 128, "charcoal")), rounded([(-338, 100), (132, 100), (132, 310), (-338, 310)], 118, 4, "sign_white", paint=dict(regions=[("yellow", [m.rect(-328, 128, 122, 158)]), ("orange", [m.rect(-328, 166, 122, 174)])])))
    t.add(pair(m.box(114, 119.6, 98, 108, -338, 132, "galv")))
    # doors behind: two leaves, three hinges each, bars that lock top and bottom
    t.add(m.box(-111, 111, 106, 303, -344, -336, "galv"), m.box(-1.4, 1.4, 106, 303, -346, -342, "charcoal"))
    for x in (18, 58):
        t.add(pair(m.tube((x, 104, -346), (x, 305, -346), 1.8, "steel", segments=6)), pair(m.box(x - 5, x + 5, 101, 109, -348, -340, "charcoal")), pair(m.box(x - 5, x + 5, 300, 308, -348, -336, "charcoal")))
        t.add(pair(m.box(x - 3, x + 16, 168, 173, -350, -344, "charcoal", bevel=.8)))
    for y in (126, 204, 282):
        t.add(pair(m.box(92, 116, y - 4, y + 4, -347, -340, "charcoal")))
    tail_bar(t, 52, -342)
    t.add(pair(m.box(28, 42, 44, 70, -338, -326, "charcoal")), pair(m.box(100, 112, 301, 306, -341, -334, "lamp_red")))
    flaps(t, -252)
    tanks(t, 10, 104)
    for y in (58, 80):                                          # the rails that keep a bicycle out
        t.add(pair(m.box(108, 111, y - 4, y + 4, -122, -4, "galv")))
    for z in (-104, -20):
        t.add(pair(m.box(104, 109, 54, 102, z - 3, z + 3, "charcoal")))
    return metres(t)


def tipper():
    t = cm("veh_truck_tipper_a", 45, .7)
    chassis(t, -332, 190, (212, -140, -250), track=91, twin=(-140, -250))
    cab(t, "orange", 142, 300)
    for z in (-140, -250):
        t.add(lip(z, 48, 51, 2.6, 62, 107, "charcoal", 22, 158, 9), pair(m.box(44, 66, 97.6, 101, z - 3, z + 3, "charcoal")))
    green, rib = "tank_green", "tank_rib"
    t.add(pair(m.box(24, 46, 77, 106, -336, 124, "charcoal")), m.box(-112, 112, 104, 112, -342, 126, green))
    t.add(pair(side([(-342, 105), (126, 105), (126, 212), (-342, 204)], 107, 116, green, bevel=1)), pair(side([(-344, 202), (128, 210), (128, 220), (-344, 212)], 104, 120, rib, bevel=1.4)))
    for i in range(7):
        z = -318 + 71 * i
        t.add(pair(m.box(114, 121, 106, 206, z - 5, z + 5, rib, bevel=1.2)))
    # the front wall with its hood over the cab, ribbed too
    t.add(m.box(-112, 112, 105, 252, 120, 128, green, bevel=1), side([(121, 246), (132, 246), (222, 258), (222, 264), (121, 254)], -112, 112, green, bevel=1.2), pair(side([(126, 214), (132, 214), (204, 257), (126, 250)], 104, 111, green)))
    # the tail board hangs from two pins at the top and is held by hooks below
    t.add(m.box(-107, 107, 114, 206, -351, -342, green, bevel=1.4))
    for x in (-88, -44, 0, 44, 88):
        t.add(m.box(x - 5, x + 5, 116, 204, -356, -349, rib, bevel=1.2))
    for y in (120, 158, 198):
        t.add(m.box(-105, 105, y - 4.5, y + 4.5, -355, -349, rib, bevel=1.2))
    t.add(pair(m.box(106, 114, 196, 218, -354, -338, "steel", bevel=1)), pair(m.tube((98, 210, -349), (117, 210, -349), 3.4, "steel", segments=6)), pair(m.box(106, 113, 112, 124, -358, -338, "steel", bevel=1)), pair(m.box(80, 90, 200, 214, -354, -346, "steel")))
    f = Flesh()                                                 # a load of sand
    f.tube([(0, 150, -300), (0, 170, -200), (0, 176, -90), (0, 164, 30), (0, 152, 88)], [(88, 34), (98, 54), (98, 60), (96, 48), (88, 36)], 20)
    t.add(f.skin("sand", [], cell=11, faces=420), m.box(-108, 108, 111, 168, -343, 121, "sand"))
    tail_bar(t, 56, -342)
    flaps(t, -308)
    tanks(t, 0, 100)
    return metres(t)


def fire_engine():
    t = cm("veh_fire_engine_a", 45, .7)
    chassis(t, -330, 190, (212, -190), track=91, twin=(-190,))
    cab(t, "red", 60, 300, high=258, panes=[(76, 142), (158, None)])
    t.add(m.box(-96, 96, 66, 238, 48, 64, "black"))
    stripe = [("reflect", [m.rect(-332, 114, 44, 127)]), ("sign_white", [m.rect(-332, 128.5, 44, 132)])]
    lockers = [("galv", [m.rect(-122, 70, -44, 106)]), ("galv_dark", [m.rect(-118, 74, -48, 102)]), ("galv", [m.rect(-36, 70, 42, 106)]), ("galv_dark", [m.rect(-32, 74, 38, 102)]), ("galv", [m.rect(-326, 70, -260, 106)]), ("galv_dark", [m.rect(-322, 74, -264, 102)])]
    body = rounded([(-340, 62)] + arch(-190, 48, 59, 62, 11) + [(52, 62), (52, 262), (-340, 262)], 118, 5, "red", paint=dict(regions=stripe + lockers))
    dark_arch(body, -190, 48, 59, "black")
    t.add(body, lip(-190, 48, 58, 5, 113, 120, "charcoal", 14, 166, bevel=.6))
    for z0, z1 in ((-328, -240), (-230, -142), (-132, -46), (-36, 42)):     # roller shutters
        t.add(pair(m.box(114, 121, 138, 246, z0, z1, "galv")))
        for i in range(7):
            t.add(pair(m.box(120, 122.6, 142 + 15 * i, 144 + 15 * i, z0 + 3, z1 - 3, "galv_dark")))
        t.add(pair(m.box(120, 124, 139, 142, (z0 + z1) / 2 - 12, (z0 + z1) / 2 + 12, "charcoal")))
    # the bar of red lamps: red is the colour of rescue here, blue belongs to the police
    t.add(m.box(-94, 94, 255, 264, 232, 258, "charcoal", bevel=2), pair(m.box(30, 90, 262, 280, 234, 256, "lamp_red", bevel=4)), m.box(-27, 27, 262, 276, 236, 254, "sign_white", bevel=2))
    t.add(pair(m.box(92, 112, 260, 274, -334, -316, "lamp_red", bevel=3)))
    for x in (-38, 38):                                         # the ladder on the roof
        t.add(m.box(x - 3, x + 3, 276, 286, -350, 200, "steel"))
    for i in range(17):
        t.add(m.tube((-38, 281, -336 + 32 * i), (38, 281, -336 + 32 * i), 2, "steel", segments=5))
    for z in (-300, 40, 170):
        t.add(m.box(-46, 46, 256, 277, z - 5, z + 5, "charcoal"))
    # behind: the pump room under a shutter, hoses, a way up
    t.add(m.box(-102, 102, 70, 250, -344, -336, "galv"), m.box(-60, 60, 146, 240, -347, -342, "galv_dark"))
    for i in range(6):
        t.add(m.box(-57, 57, 151 + 15 * i, 160 + 15 * i, -350, -345, "galv"))
    for x, sw in ((-34, "yellow"), (34, "yellow")):
        t.add(_ring(x, 110, -348, 21, 5, sw, "z", 18, 6), _ring(x, 110, -348, 10, 5, sw, "z", 14, 6), disc(x, 110, -352, 5, 12, "steel", "z", 10))
    for x in (-90, -72):
        t.add(m.tube((x, 82, -350), (x, 262, -350), 1.8, "steel", segments=6), m.box(x - 2, x + 2, 246, 250, -351, -342, "steel"), m.box(x - 2, x + 2, 86, 90, -351, -342, "steel"))
    for i in range(6):
        t.add(m.tube((-90, 100 + 26 * i, -350), (-72, 100 + 26 * i, -350), 1.5, "steel", segments=5))
    t.add(m.box(74, 94, 84, 236, -347, -342, "reflect"), pair(m.box(104, 112, 70, 248, -345.6, -336, "red")))
    tail_bar(t, 52, -346)
    t.add(pair(m.box(28, 42, 46, 66, -340, -326, "charcoal")))
    return metres(t)


def refuse_truck():
    t = cm("veh_truck_refuse_a", 45, .7)
    chassis(t, -330, 190, (212, -118, -226), track=91, twin=(-118, -226))
    cab(t, "leaf", 142, 300)
    t.add(m.box(-60, 60, 77, 104, -300, 128, "charcoal"), rounded([(-250, 100), (130, 100), (130, 300), (94, 318), (-250, 318)], 116, 6, "sign_white", paint=dict(regions=[("reflect", [m.rect(-242, 122, 122, 140)])])))
    for i in range(5):
        z = -222 + 80 * i
        t.add(pair(m.box(113, 120.4, 104, 306 if z < 90 else 292, z - 5, z + 5, "galv", bevel=1)))
    # the hopper: two cheeks, a roof and a floor, open behind
    cheek = [(-240, 98), (-292, 66), (-362, 62), (-396, 92), (-398, 176), (-300, 324), (-240, 324)]
    t.add(pair(side(cheek, 104, 119, "leaf", bevel=2.5)))
    t.add(side([(-240, 320), (-300, 320), (-396, 176), (-390, 170), (-296, 311), (-240, 311)], -106, 106, "leaf"), side([(-396, 100), (-362, 64), (-292, 68), (-252, 94), (-252, 104), (-292, 78), (-356, 74), (-388, 104)], -106, 106, "leaf"))
    t.add(m.box(-106, 106, 100, 314, -258, -249, "black"), side([(-262, 250), (-346, 178), (-352, 146), (-344, 146), (-336, 172), (-256, 238)], -103, 103, "galv_dark"), side([(-398, 96), (-388, 96), (-388, 112), (-398, 112)], -106, 106, "reflect", bevel=1))
    for x, y, z, rx, ry, sw, seed in ((-74, 98, -350, 27, 23, "black", 1), (-22, 100, -356, 28, 25, "charcoal", 2), (34, 97, -350, 28, 23, "black", 3), (78, 99, -354, 24, 23, "tank_green", 4), (4, 118, -322, 32, 24, "black", 5), (-56, 116, -318, 28, 22, "charcoal", 6), (58, 116, -318, 28, 22, "black", 7)):
        t.add(m.blob((x, y, z), (rx, ry, 25), sw, subdiv=1, jitter=.10, seed=seed, smooth=True), m.lathe([(0, 0), (6, 0), (2.4, 5), (6, 11), (0, 9)], 7, sw, at=(x, y + ry * .9, z), exact=True))
    # where the crew stand and hold on, lamps, a beacon
    t.add(pair(m.box(74, 118, 40, 45, -404, -366, "steel", bevel=1)), pair(m.box(108, 113, 42, 68, -372, -366, "charcoal")), pair(m.box(78, 83, 42, 72, -372, -366, "charcoal")))
    t.add(pair(m.path_tube([(112, 112, -392), (112, 114, -406), (112, 160, -406), (112, 164, -394)], 2.2, "yellow", sides=6, up=(1, 0, 0))), pair(m.box(107, 116, 204, 222, -384, -360, "lamp_red", bevel=1)))
    t.add(m.box(-18, 18, 320, 333, -290, -268, "lamp_amber", bevel=3), pair(m.tube((121, 128, -300), (121, 238, -262), 4, "steel", segments=8)), pair(m.box(117, 124, 120, 132, -308, -292, "charcoal")), pair(m.box(117, 124, 232, 246, -268, -254, "charcoal")))
    tail_bar(t, 54, -384, half=70)
    t.add(pair(m.box(30, 40, 50, 70, -376, -320, "charcoal")))
    for z in (-118, -226):
        t.add(lip(z, 48, 50.4, 2, 62, 107, "charcoal", 24, 156, 9))
    tanks(t, 12, 108)
    return metres(t)


def mixer_truck():
    t = cm("veh_truck_mixer_a", 45, .7)
    chassis(t, -332, 190, (212, -140, -250), track=91, twin=(-140, -250))
    cab(t, "teal", 142, 300)
    t.add(m.box(-50, 50, 77, 90, -334, 128, "charcoal"))
    for z in (-140, -250):
        t.add(lip(z, 48, 51, 2.6, 62, 107, "teal", 22, 158, 9), pair(m.box(44, 66, 97.6, 101, z - 3, z + 3, "charcoal")), pair(m.box(44, 49, 88, 100, z - 3, z + 3, "charcoal")))
    place = lambda faces: m.move(m.rotate(faces, "x", 14), 0, 222, -62)
    drum = m.lathe([(0, -206), (40, -206), (40, -214), (48, -214), (54, -206), (107, -44), (114, 16), (107, 76), (66, 142), (28, 158), (0, 160)], 24, "sign_white", axis="z", exact=True,
                   colours=["black", "black", "sign_white", "sign_white", "sign_white", "orange", "orange", "sign_white", "sign_white", "steel"])
    t.add(place(drum), place(m.lathe([(66, -166), (75, -166), (75, -152), (70, -152)], 24, "steel", axis="z", exact=True)))
    for k in range(3):                                          # the blades inside show as a spiral of weld outside
        pts = []
        for i in range(7):
            z = -190 + 24 * i
            r = 54 + 53 * (z + 206) / 162 if z < -44 else 107 + 7 * (z + 44) / 60
            a = math.tau * k / 3 + i * .34
            pts.append(((r + .6) * math.cos(a), (r + .6) * math.sin(a), z))
        t.add(place(m.path_tube(pts, 2.9, "galv", sides=4)))
    # the drum turns on a motor in front and two rollers behind
    t.add(m.prism([(-58, 86), (58, 86), (32, 204), (-32, 204)], 104, 122, "charcoal", axis="z", bevel=1.5), place(m.lathe([(0, 154), (30, 154), (30, 172), (0, 172)], 16, "charcoal", axis="z", exact=True)))
    t.add(pair(_beam((44, 86, -244), (44, 188, -214), 22, 12, "charcoal")), pair(_beam((44, 88, -160), (44, 184, -206), 12, 9, "charcoal")), m.box(-52, 52, 172, 184, -226, -204, "charcoal", bevel=1.5), pair(m.lathe([(0, -9), (11, -9), (11, 9), (0, 9)], 14, "steel", at=(40, 192, -210), axis="z", exact=True)))
    # hopper above the mouth, the chute below it, both on two posts
    for s in (1, -1):
        t.add(m.tube((s * 56, 86, -322), (s * 56, 316, -322), 3.6, "charcoal", segments=6), _beam((s * 56, 150, -322), (s * 46, 180, -218), 8, 6, "charcoal"), m.box(*sorted((s * 57, s * 22)), 296, 304, -326, -316, "charcoal"))
    funnel = m.lathe([(20, 0), (58, 54), (54, 54), (17, 2)], 4, "orange", exact=True, smooth=False, phase=45)
    t.add(m.move(m.rotate(funnel, "x", 14), 0, 280, -312))
    chute = []
    for i in range(9):
        a = math.pi * (1.06 + .88 * i / 8)
        chute.append((26 * math.cos(a), 26 * math.sin(a)))
    at = lambda s, h, u: (s, 226 - 100 * u + h, -286 - 116 * u + h * .5)
    t.add(m.strip(chute, 2.4, 0, 1, "steel", at, smooth=True), m.tube((-57, 196, -322), (57, 196, -322), 3, "charcoal", segments=6), m.tube((0, 88, -330), (0, 156, -352), 3.4, "steel", segments=6))
    # the ladder to the hopper, with a small stand
    for x in (66, 94):
        t.add(m.tube((x, 74, -338), (x, 300, -338), 2.2, "steel", segments=6), m.tube((x, 300, -338), (x, 300, -300), 2.2, "steel", segments=6))
    for i in range(9):
        t.add(m.tube((66, 92 + 25 * i, -338), (94, 92 + 25 * i, -338), 1.8, "steel", segments=5))
    t.add(m.box(54, 96, 228, 232, -338, -300, "steel"), m.tube((54, 150, -326), (67, 150, -338), 2, "steel", segments=5), m.tube((54, 290, -324), (67, 290, -338), 2, "steel", segments=5))
    # water for washing out, under the drum on the left
    t.add(m.lathe([(0, 0), (15, 0), (18, 3), (18, 87), (15, 90), (0, 90)], 16, "sign_white", at=(78, 110, -46), axis="z", exact=True), pair(m.box(40, 80, 82, 96, -34, -24, "charcoal")), pair(m.box(40, 80, 82, 96, 24, 34, "charcoal")), m.box(-98, -58, 92, 126, -46, 44, "teal", bevel=2))
    tail_bar(t, 56, -341)
    flaps(t, -310)
    tanks(t, 0, 100)
    return metres(t)


# ---------------------------------------------------------------- vans
def van(name, sw, right=(), left=None, behind=(), rail=True):
    """A high panel van of our own shape with a cab you can look into; right, left: paint on the sides, behind: on the doors."""
    t = cm(name, 50, .6)
    lines = [seam(71, 54, 71, 124), seam(172, 92, 172, 122), seam(72, 54, 128, 54), seam(-60, 54, -60, 217), seam(-122, 88, -122, 217)]
    slide = [("charcoal", [m.rect(-206, 136, -123, 139)]), ("charcoal", [m.rect(-121, 136, -61, 139)])] if rail else []    # the sliding door hangs on it
    left = right if left is None else left
    body = rounded([(-272, 46)] + arch(-176, 34, 43, 46, 11) + arch(180, 34, 43, 46, 11) + [(250, 46), (266, 56), (270, 74), (266, 98), (234, 118), (184, 133), (68, 133), (68, 228), (-262, 228), (-272, 218)], 96, 7, sw,
                   paint=dict(regions=lines + list(right)), left=dict(regions=lines + slide + list(left)), steps=3)
    for z in (180, -176):
        dark_arch(body, z, 34, 43, "black")
        t.add(m.box(-60, 60, 32, 74, z - 39, z + 39, "black"), m.tube((-90, 34, z), (90, 34, z), 4, "black", segments=6))
        for s in (1, -1):
            t.add(wheel(s * 82, z, 34, 24))
    m.recolour(body, "interior", lambda f, n, c: (n[1] > .95 and abs(c[1] - 133) < 1) or (n[2] > .95 and abs(c[2] - 68) < 1 and c[1] > 133))
    t.add(body)
    lean = lambda y: 184 - (y - 133) * .60
    t.add(rounded([(60, 214), (lean(214) + 1, 214), (lean(222), 221), (108, 228), (60, 228)], 95, 3.4, sw, steps=3))
    post = side([(lean(131), 131), (lean(131) - 15, 131), (lean(216) - 15, 216), (lean(216), 216)], 80, 94, sw)
    post += m.prism([(67, 134), (lean(134) - 13, 134), (lean(215) - 13, 215), (67, 215)], 87, 89, "glass", axis="x", mat="glass")
    post += m.box(82, 97.4, 129.5, 136.5, 69, 170, "charcoal") + m.box(94, 98.4, 116, 120, 78, 96, "charcoal") + m.box(94, 98.4, 141, 145, -56, -38, "charcoal")
    post += m.tube((88, 148, 160), (110, 150, 160), 2, "charcoal", segments=6) + m.box(104, 124, 142, 170, 154, 163, "charcoal", bevel=2) + m.box(106, 122, 145, 167, 152.4, 156, "galv")
    t.add(pair(post))
    t.add(m.prism([(lean(132) - 2, 132), (lean(215) - 2, 215), (lean(215) - 4.4, 215), (lean(132) - 4.4, 132)], -81, 81, "glass", axis="x", mat="glass"), side([(186, 131), (180, 137), (174, 135), (176, 131)], -82, 82, "charcoal"))
    for x in (-58, 8):
        t.add(m.tube((x, 136, lean(136) - 1.6), (x + 44, 154, lean(154) - 1.6), 1.1, "black", segments=5))
    t.add(m.box(-82, 82, 131, 145, 132, 170, "charcoal", bevel=2), m.move(steering(0, 0, 0, 18, 30), -44, 158, 126), seat(-44, 132, 86, 21, 46), seat(44, 132, 86, 21, 46))
    # the face: a black mouth between oblong lamps, a deep bumper
    t.add(m.box(-97, 97, 32, 62, 226, 277, "charcoal", bevel=4), m.box(-50, 50, 70, 92, 258, 271.6, "black", bevel=1))
    for y in (74, 81, 88):
        t.add(m.box(-47, 47, y, y + 2.6, 268, 273.8, "steel"))
    t.add(pair(m.box(56, 90, 70, 91, 258, 272.6, "lamp_white", bevel=2)), pair(m.box(82, 96.8, 70, 91, 246, 269, "lamp_amber", bevel=1.4)))
    plate(t, 41, 276.8)
    # behind: two doors with hinges and a handle, tall lamps, a bumper to step on
    t.add(m.prism([(-80, 56), (80, 56), (80, 216), (-80, 216)], -274.2, -268, sw, axis="z", paint_lo=dict(regions=list(behind))), m.box(-1, 1, 56, 216, -276, -270, "charcoal"))
    for y in (78, 134, 200):
        t.add(pair(m.box(74, 85, y - 5, y + 5, -276.4, -270, "charcoal")))
    t.add(m.box(4, 10, 118, 136, -278, -272, "charcoal"), pair(m.box(83, 94, 100, 150, -276, -268, "lamp_red", bevel=1)), pair(m.box(83, 94, 152, 166, -276, -268, "lamp_amber", bevel=1)), pair(m.box(83, 94, 88, 98, -276, -268, "lamp_white", bevel=1)))
    t.add(m.box(-97, 97, 34, 54, -284, -262, "charcoal", bevel=3))
    plate(t, 64, -274, True)
    return t


def _pane(x0, x1, y0, y1, z=0):
    return [("charcoal", [m.rect(x0, y0, x1, y1)]), ("navy", [m.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3)])]


def ambulance():
    """White with a broad green band over a red one and the word on every side. No cross and no star: those marks are protected."""
    band = [("lime", [m.rect(-262, 88, -224, 106)]), ("red", [m.rect(-262, 80, -224, 86)]), ("lime", [m.rect(-128, 88, 66, 106)]), ("red", [m.rect(-128, 80, 66, 86)]), ("lime", [m.rect(-224, 88, -128, 106)])]
    side_paint = lambda flip: band + _pane(-196, -132, 166, 206) + lettering("AMBULANCE", -98, 125, 22, "red", flip)
    chevrons = []
    for s in (1, -1):
        for i in range(4):
            y = 60 + 17 * i
            chevrons.append((("red", "reflect")[i % 2], [[(s * 3, y + 24), (s * 72, y), (s * 72, y + 13), (s * 3, y + 37)]]))
    behind = chevrons + _pane(-72, -12, 164, 210) + _pane(12, 72, 164, 210)
    t = van("veh_ambulance_a", "sign_white", side_paint(1), side_paint(-1), behind, rail=False)
    t.add(m.box(-74, 74, 225, 236, 72, 98, "charcoal", bevel=2), pair(m.box(21, 72, 233, 251, 74, 96, "lamp_red", bevel=4)), m.box(-19, 19, 233, 247, 76, 94, "sign_white", bevel=2))
    t.add(pair(m.box(46, 78, 225, 238, -258, -242, "lamp_red", bevel=2)), pair(m.box(38, 52, 100, 106, 236, 250, "lamp_red", bevel=1.4)))
    t.add(m.box(-34, 34, 226, 233, -150, -80, "sign_white", bevel=2, tone=-.08))
    return metres(t)


def panel_van():
    sign = [("sign_white", [m.rect(-250, 92, -130, 126)])]
    t = van("veh_van_panel_a", "yellow", [("sign_white", [m.rect(-248, 148, -130, 206)])], None, [])
    t.add(pair(m.box(60, 64, 236, 240, -238, 62, "steel")))
    for z in (-228, -132, -36, 52):
        t.add(m.box(-64, 64, 236, 240, z - 3, z + 3, "steel"), pair(m.box(59, 65, 224, 238, z - 4, z + 4, "charcoal")))
    # a ladder and two pipes, tied down
    for x in (-46, -10):
        t.add(m.box(x - 3, x + 3, 239, 248, -244, 72, "sand"))
    for i in range(10):
        t.add(m.tube((-46, 243.6, -230 + 32 * i), (-10, 243.6, -230 + 32 * i), 1.9, "sand", segments=6))
    for x, z in ((22, 74), (34, 44)):
        t.add(m.lathe([(3.6, 0), (5.2, 0), (5.2, z + 240), (3.6, z + 240)], 10, "sign_white", at=(x, 244.6, -240), axis="z", exact=True))
    for z in (-180, 6):
        t.add(m.path_tube([(-60, 239, z), (-49, 249.6, z), (-6, 249.6, z), (14, 249.6, z), (40, 250.8, z), (60, 239, z)], .9, "blue", sides=4))
    return metres(t)


def food_truck():
    """The serving hatch is really open: a counter, a gas plate with pots, shelves. Behind: a door with a step and the gas bottles."""
    t = cm("veh_food_truck_a", 45, .6)
    chassis(t, -236, 180, (190, -140), r=38, w=24, track=86)
    sw, box, belt = "teal", "cream", 140
    lean = lambda y: 222 - (y - belt) * .52
    body = rounded([(84, 50)] + arch(190, 38, 47, 50, 11) + [(250, 50), (262, 62), (264, 112), (256, 126), (222, belt), (84, belt)], 98, 6, sw, paint=dict(regions=[seam(102, 58, 102, 132), seam(103, 58, 133, 58), seam(212, 100, 212, 132)]))
    dark_arch(body, 190, 38, 47, "black")
    m.recolour(body, "interior", lambda f, n, c: n[1] > .95 and abs(c[1] - belt) < 1)
    t.add(body, m.box(-62, 62, 36, 82, 148, 232, "black"), rounded([(84, 218), (lean(218) + 2, 218), (lean(226), 226), (158, 234), (84, 234)], 97, 3.6, sw, steps=3))
    post = side([(lean(138), 138), (lean(138) - 14, 138), (lean(220) - 14, 220), (lean(220), 220)], 83, 96, sw) + m.box(84, 96, 138, 220, 84, 100, sw)
    post += m.prism([(99, belt), (lean(belt) - 13, belt), (lean(219) - 13, 219), (99, 219)], 89, 91, "glass", axis="x", mat="glass") + m.box(84, 99.4, belt - 3, belt + 3, 96, lean(belt) - 9, "charcoal")
    post += m.box(96, 100.6, 122, 126, 108, 126, "charcoal") + m.tube((90, 158, 200), (112, 160, 202), 2, "charcoal", segments=6) + m.box(106, 124, 150, 182, 198, 206, "charcoal", bevel=2) + m.box(108, 122, 153, 179, 196.4, 200, "galv")
    t.add(pair(post), m.prism([(lean(139) - 2, 139), (lean(219) - 2, 219), (lean(219) - 4.4, 219), (lean(139) - 4.4, 139)], -84, 84, "glass", axis="x", mat="glass"))
    t.add(side([(lean(belt) + 2, 138), (lean(belt) - 4, 144), (lean(belt) - 10, 142), (lean(belt) - 8, 138)], -84, 84, "charcoal"))
    for x in (-58, 8):
        t.add(m.tube((x, 143, lean(143) - 1.6), (x + 44, 160, lean(160) - 1.6), 1.1, "black", segments=5))
    t.add(m.box(-84, 84, 138, 151, 172, 206, "charcoal", bevel=2), m.move(steering(0, 0, 0, 18, 30), -44, 163, 164), seat(-44, 139, 122, 21, 46), seat(44, 139, 122, 21, 46))
    t.add(m.box(-99, 99, 34, 62, 222, 271, "charcoal", bevel=4), m.box(-42, 42, 78, 108, 256, 266, "black", bevel=1))
    for y in (83, 91, 99):
        t.add(m.box(-39, 39, y, y + 3.4, 262, 268.4, "steel"))
    lamps(t, 72, 90, 264, w=14, h=9)
    plate(t, 43, 270.8)

    # the kitchen: walls 6 cm thick
    y0, y1, z0, z1 = 62, 268, -250, 92
    low = [(z0, y0)] + arch(-140, 38, 47, y0, 11) + [(z1, y0)]
    skirt = [("teal", [[(z0 + 8, 68), (-196, 68), (-196, 104), (z0 + 8, 104)]]), ("teal", [m.rect(-84, 68, z1 - 8, 104)])]
    right = m.prism(low + [(z1, y1), (z0, y1)], -104, -97, box, axis="x", bevel=1.5, paint_lo=dict(regions=skirt + [seam(z0 + 8, 112, z1 - 8, 112, "orange", 4)] + _pane(-196, -96, 158, 214)))
    front = m.prism(low + [(z1, 128), (z0, 128)], 97, 104, box, axis="x", bevel=1.5, paint_hi=dict(regions=skirt + [seam(z0 + 8, 112, z1 - 8, 112, "orange", 4)]))
    for wall in (right, front):
        dark_arch(wall, -140, 38, 47, "black")
    t.add(right, front, m.box(97, 104, 214, y1, z0, z1, box, bevel=1.5), m.box(97, 104, 126, 216, z0, -200, box, bevel=1.5), m.box(97, 104, 126, 216, 42, z1, box, bevel=1.5))
    t.add(m.box(-100, 100, y0 + 2, y1 - 2, z1 - 8, z1 - 1, box), m.box(-100, 100, y0 + 2, y1 - 2, z0 + 1, z0 + 8, box), m.box(-103.4, 103.4, y1 - 5, y1 + 4, z0 - 1, z1 + 1, box, bevel=2.4), m.box(-99, 99, 82, 92, z0 + 4, z1 - 4, "galv_dark"), m.box(-60, 60, 60, 84, z0 + 6, z1 - 4, "charcoal"))
    t.add(m.box(64, 97.6, 86, 88, -186, -94, "black"))
    # inside: the steel counter, the plate with two pots under a hood, shelves with jars
    t.add(m.box(68, 98, 90, 126, -196, 38, "steel"), m.box(-97, -52, 90, 126, -196, 38, "steel"), m.box(-97, -50, 126, 130, -192, 34, "galv"))
    t.add(m.box(-94, -56, 129, 134, -108, -28, "black", bevel=1))
    for z, r, h, pot in ((-88, 15, 20, "galv"), (-48, 14, 14, "charcoal")):
        t.add(m.lathe([(0, 133), (r, 133), (r + 1, 133 + h), (r - 1.4, 133 + h), (r - 1.4, 137 + h * .5), (0, 137 + h * .5)], 14, pot, at=(-74, 0, z), exact=True, colours=[pot, pot, pot, pot, "orange"]))
    t.add(m.prism([(-98, 226), (-46, 212), (-46, 206), (-98, 206)], -114, -22, "steel", axis="z"), m.box(-82, -62, 222, 266, -78, -58, "steel"))
    t.add(m.box(-98, -76, 182, 185, -14, 38, "wood"), m.box(-98, -76, 182, 185, -196, -126, "wood"))
    for i, jar in enumerate(("red", "sign_white", "yellow", "leaf", "sign_white", "red")):
        t.add(block(-87, 184.6, (-184 + 22 * i) if i < 3 else (-6 + 16 * (i - 3)), 11, 15, 11, jar, 1))
    # the hatch: a shelf outside, the striped awning on two struts, sauce bottles
    t.add(m.box(100, 134, 124, 129.6, -200, 42, "wood", bevel=1))
    for z in (-180, 22):
        t.add(_beam((103, 106, z), (128, 125, z), 3, 3, "steel"))
    for i in range(8):
        a = -200 + 30.25 * i
        t.add(m.prism([(101, 218), (170, 240), (170, 246), (101, 226)], a, a + 30.27 if i < 7 else a + 30.25, ("orange", "sign_white")[i % 2], axis="z"))
    for z in (-192, 34):
        t.add(m.tube((103, 192, z), (164, 240, z), 1.5, "steel", segments=6))
    for i, bottle in enumerate(("red", "yellow", "sign_white")):
        t.add(m.lathe([(0, 129), (4.4, 129), (4.4, 142), (1.4, 147), (0, 147)], 12, bottle, at=(124, 0, -160 + 14 * i), exact=True))
    menu = [("charcoal", [m.rect(50, 142, 84, 204)])] + [("sign_white", [m.rect(55, 194 - 9 * i, 79 - 5 * (i % 2), 197 - 9 * i)]) for i in range(6)]
    t.add(m.prism(m.rect(47, 139, 87, 207), 102, 106.4, "wood", axis="x", paint_hi=dict(regions=menu)))
    # the roof: chimney, the board (blank), a vent
    t.add(m.lathe([(0, 0), (11, 0), (11, 17), (18, 19), (18, 23), (0, 30)], 14, "steel", at=(-72, 270, -68), exact=True), m.box(-60, 60, 280, 306, 42, 48, "orange", bevel=1.5), m.box(-54, 54, 284, 302, 46, 50, "cream"), pair(m.box(38, 43, 268, 284, 43, 47, "charcoal")), m.box(16, 56, 270, 282, -190, -150, "galv", bevel=3))
    # the back: a door with window, handle and step; two gas bottles in a cage
    t.add(m.prism(m.rect(-78, 70, -4, 250), z0 - 4, z0 + 2, "teal", axis="z", bevel=1, paint_lo=dict(regions=_pane(-66, -16, 180, 234))), m.box(-12, -8, 132, 156, z0 - 9, z0 - 3, "steel", bevel=1))
    for y in (92, 160, 228):
        t.add(m.box(-82, -74, y - 6, y + 6, z0 - 6, z0, "steel"))
    t.add(m.box(-78, -4, 40, 45, z0 - 34, z0 + 2, "steel", bevel=1))
    for x in (-70, -14):
        t.add(m.box(x, x + 5, 42, 66, z0 - 3, z0 + 8, "charcoal"))
    for x in (34, 68):
        t.add(m.lathe([(0, 0), (13, 0), (15, 3), (15, 44), (12, 52), (4, 55), (4, 60), (0, 60)], 14, "tank_green" if x > 40 else "galv", at=(x, 72, z0 - 16), exact=True), m.tube((x, 130, z0 - 16), (x, 136, z0 - 16), 3, "steel", segments=6))
    t.add(m.box(14, 88, 66, 72, z0 - 34, z0 + 2, "charcoal", bevel=1), m.path_tube([(17, 98, z0 + 1), (17, 98, z0 - 33), (85, 98, z0 - 33), (85, 98, z0 + 1)], 1.6, "charcoal", sides=6))
    for x in (17, 85):
        t.add(m.tube((x, 70, z0 - 33), (x, 98, z0 - 33), 1.6, "charcoal", segments=6))
    t.add(m.path_tube([(51, 136, z0 - 16), (51, 150, z0 - 8), (51, 150, z0 + 2)], 1.2, "orange", sides=6), m.tube((34, 134, z0 - 16), (68, 134, z0 - 16), 1.2, "orange", segments=6))
    t.add(m.box(-101, 101, 46, 60, z0 - 6, z0 + 10, "charcoal", bevel=1.5), pair(m.box(90, 100, 70, 88, z0 - 3, z0 + 2, "lamp_red", bevel=1)), pair(m.box(90, 100, 90, 100, z0 - 3, z0 + 2, "lamp_amber", bevel=1)), m.box(30, 74, 47.5, 58.5, z0 - 8, z0 - 4, "sign_white"))
    t.add(m.box(-105.6, -102, 220, 240, 0, 50, "galv", bevel=1), m.box(-105.6, -102, 74, 98, 30, 70, "galv", bevel=1))
    return metres(t)


# ---------------------------------------------------------------- machines
def digger():
    """The yellow machine with a bucket in front and an arm behind."""
    t = cm("veh_digger_loader_a", 45, .6)
    for s in (1, -1):
        t.add(wheel(s * 84, -96, 72, 46, "charcoal"), wheel(s * 82, 122, 46, 32, "charcoal"))
    t.add(side([(-150, 58), (150, 58), (176, 76), (176, 126), (40, 144), (-40, 144), (-150, 116)], -46, 46, "yellow", bevel=4), m.box(-40, 40, 74, 122, 174, 180, "charcoal"), m.tube((-84, 72, -96), (84, 72, -96), 9, "black", segments=8), m.tube((-82, 46, 122), (82, 46, 122), 7, "black", segments=8))
    for x in (-62, 62):                                       # the cab
        for z in (-108, 26):
            t.add(m.box(x - 4, x + 4, 112, 262, z - 4, z + 4, "charcoal"))
    t.add(m.box(-68, 68, 260, 274, -122, 42, "yellow", bevel=3), m.box(-60, 60, 150, 260, 23, 27, "glass", mat="glass"), pair(m.box(60.4, 63.4, 150, 260, -104, 22, "glass", mat="glass")), m.box(-60, 60, 150, 260, -109, -105, "glass", mat="glass"), m.box(-66, 66, 108, 150, -112, 30, "yellow", bevel=2), m.box(-24, 24, 150, 176, -80, -34, "black", bevel=3), m.box(-24, 24, 170, 214, -84, -72, "black", bevel=3), m.lathe([(0, 274), (7, 274), (6, 288), (0, 290)], 10, "lamp_amber", at=(-44, 0, -20)))
    t.add(m.box(-17, 17, 146, 172, 8, 21, "black", bevel=2), m.move(steering(0, 0, 0, 17, 30), 0, 181, -10))
    for s in (1, -1):                                         # loader arms and rams
        t.add(m.prism([(-10, 138), (8, 152), (150, 128), (218, 52), (208, 36), (140, 106)], s * 54 - 6, s * 54 + 6, "yellow", axis="x"), m.tube((s * 54, 92, 60), (s * 54, 118, 142), 5, "steel", segments=8))
    bucket = [(214, 14), (300, 6), (302, 11), (240, 24), (226, 48), (232, 84), (240, 92), (232, 94), (216, 84), (208, 44)]
    t.add(m.prism(bucket, -112, 112, "charcoal", axis="x"), pair(m.prism([(222, 16), (296, 9), (238, 90), (224, 78), (216, 44)], 108, 114, "charcoal", axis="x")))
    for i in range(7):
        t.add(m.box(-99 + 33 * i - 5, -99 + 33 * i + 5, 5.6, 10.4, 296, 314, "steel"))
    # the arm behind, folded up
    t.add(m.box(-14, 14, 60, 150, -178, -146, "yellow", bevel=3), _beam((0, 132, -168), (0, 316, -262), 26, 20, "yellow"), _beam((0, 306, -258), (0, 160, -330), 22, 17, "yellow"), m.tube((0, 178, -160), (0, 262, -216), 5, "steel", segments=8), m.tube((0, 330, -262), (0, 240, -312), 5, "steel", segments=8), m.tube((-14, 312, -260), (14, 312, -260), 8, "charcoal", segments=8))
    t.add(m.prism([(-318, 168), (-344, 160), (-352, 112), (-322, 88), (-288, 92), (-286, 98), (-316, 104), (-326, 126)], -24, 24, "charcoal", axis="x"))
    for x in (-18, 0, 18):
        t.add(m.box(x - 4, x + 4, 89, 95, -290, -274, "steel"))
    for s in (1, -1):
        t.add(_beam((s * 40, 90, -164), (s * 92, 14, -172), 14, 12, "yellow"), m.box(s * 94 - 20, s * 94 + 20, 0, 8, -188, -156, "charcoal", bevel=2))
        t.add(m.box(s * 50 - 9, s * 50 + 9, 250, 262, 38, 45, "lamp_white", bevel=1), m.box(s * 54 - 7, s * 54 + 7, 118, 130, -118, -110, "lamp_red"))
    return metres(t)


def forklift():
    t = cm("veh_forklift_a", 45, .5)
    for s in (1, -1):
        t.add(wheel(s * 44, 48, 32, 22, "yellow"), wheel(s * 42, -72, 26, 18, "yellow"))
    t.add(side([(-108, 24), (80, 24), (80, 60), (14, 62), (4, 88), (-90, 92), (-110, 74)], -40, 40, "orange", bevel=5), side([(-116, 34), (-88, 30), (-84, 96), (-104, 98), (-118, 80)], -46, 46, "charcoal", bevel=4), m.box(-22, 22, 88, 100, -58, -14, "black", bevel=3), m.box(-22, 22, 96, 138, -64, -54, "black", bevel=3))
    for s in (1, -1):
        t.add(m.tube((s * 38, 88, -86), (s * 36, 204, -72), 3, "charcoal", segments=7), m.tube((s * 38, 58, 66), (s * 36, 204, 34), 3, "charcoal", segments=7), m.box(s * 26 - 4.6, s * 26 + 4.6, 8, 216, 88, 100, "charcoal"), m.box(s * 17 - 3.4, s * 17 + 3.4, 12, 200, 92, 104, "steel"))
        t.add(m.box(s * 22 - 6, s * 22 + 6, 6, 10, 106, 218, "steel"), m.box(s * 22 - 6, s * 22 + 6, 6, 62, 104, 110, "steel"))
    t.add(m.box(-40, 40, 202, 208, -78, 40, "charcoal"), m.box(-34, 34, 206, 214, 88, 100, "charcoal"), m.box(-34, 34, 24, 32, 100, 106, "black"), m.box(-34, 34, 50, 58, 100, 106, "black"), m.box(-24, 24, 58, 88, 34, 50, "orange", bevel=2), m.move(steering(0, 0, 0, 14, 34), 0, 102, 20), m.tube((-24, 104, -96), (24, 104, -96), 13, "steel", segments=12))
    # a pallet with boxes on the forks
    for x in (-36, 0, 36):
        t.add(m.box(x - 5, x + 5, 0, 10.4, 122, 218, "wood"))
    for i in range(5):
        t.add(m.box(-42, 42, 10, 13, 122 + 20.2 * i, 137.4 + 20.2 * i, "wood"))
    for x, y, z, w, h, sw in ((-20, 13, 146, 38, 34, "sand"), (20, 13, 146, 38, 34, "sand"), (-20, 13, 192, 38, 34, "sand"), (20, 13, 192, 38, 34, "sand"), (0, 47, 168, 46, 32, "ochre")):
        t.add(block(x, y, z, w, h, 42, sw, .6), block(x, y + h - .8, z, 5, 1.4, 42.6, "cream"))
    return metres(t)


def caravan():
    """A holiday home on one axle: the door and its step on the left, framed windows with curtains, a drawbar with the gas box."""
    t = cm("veh_caravan_a", 50, .6)
    band = [(sw, [[(z0, y0), (z1, y0), (z1, y1), (z0, y1)]]) for sw, z0, z1, y0, y1 in (("teal", -204, 196, 92, 110), ("orange", -206, 198, 114, 120))]
    door = [("charcoal", [m.rect(28, 56, 98, 236)]), ("cream", [m.rect(30.5, 58.5, 95.5, 233.5)])]
    left = [(sw, [m.rect(z0, y0, z1, y1)]) for sw, y0, y1 in (("teal", 92, 110), ("orange", 114, 120)) for z0, z1 in ((-204, 28), (98, 196))]
    body = rounded([(-208, 46)] + arch(-20, 33, 42, 46, 11) + [(190, 46), (214, 86), (214, 150), (176, 238), (150, 252), (-172, 252), (-206, 236), (-220, 150)], 108, 8, "sign_white", paint=dict(regions=band), left=dict(regions=left + door), steps=3)
    dark_arch(body, -20, 33, 42, "black")
    t.add(body, m.box(-80, 80, 31, 74, -58, 18, "black"), m.tube((-98, 33, -20), (98, 33, -20), 4, "black", segments=6))

    def window(z0, z1, y0=148, y1=206):
        out = m.prism(m.rect(z0 - 4, y0 - 4, z1 + 4, y1 + 4), 105, 110.5, "charcoal", axis="x", bevel=1, paint_hi=dict(regions=[("interior", [m.rect(z0, y0, z1, y1)]), ("cream", [m.rect(z0 + 1, y0 + 1, z0 + 13, y1 - 1)]), ("cream", [m.rect(z1 - 13, y0 + 1, z1 - 1, y1 - 1)])]))
        return out
    t.add(pair(window(-186, -92)), m.mirror_x(window(30, 124)), m.prism(m.rect(40, 156, 86, 212), 105, 110.5, "charcoal", axis="x", bevel=1, paint_hi=dict(regions=[("interior", [m.rect(44, 160, 82, 208)]), ("cream", [m.rect(45, 194, 81, 207)])])), m.box(107, 113, 128, 134, 36, 46, "charcoal"), m.box(106.5, 110, 52, 58, 26, 100, "galv"))
    for y in (84, 146, 208):
        t.add(m.box(106, 111, y - 5, y + 5, 94, 99, "charcoal"))
    # the step stands on its own legs and hooks under the sill
    t.add(m.box(104, 146, 22, 27, 34, 92, "steel", bevel=1))
    for z in (38, 88):
        t.add(m.box(138, 142, 0, 24, z - 2, z + 2, "steel"), _beam((143, 25, z), (100, 48, z), 3, 3, "steel"))
    # front and back windows lie in frames on the skin
    lie = lambda f: m.move(m.rotate(f, "x", -23.3), 0, 160, 208.6)
    t.add(lie(m.prism(m.rect(-78, 0, 78, 58), -4, 2.6, "charcoal", axis="z", bevel=1, paint_hi=dict(regions=[("interior", [m.rect(-73, 5, 73, 53)]), ("cream", [m.rect(-72, 6, -56, 52)]), ("cream", [m.rect(56, 6, 72, 52)])]))))
    back = lambda f: m.move(m.rotate(f, "x", 9.2), 0, 158, -218.8)
    t.add(back(m.prism(m.rect(-66, 0, 66, 54), -2.6, 5, "charcoal", axis="z", bevel=1, paint_lo=dict(regions=[("interior", [m.rect(-61, 5, 61, 49)]), ("cream", [m.rect(-60, 6, -46, 48)]), ("cream", [m.rect(46, 6, 60, 48)])]))))
    t.add(m.box(-44, 44, 248, 262, -60, 20, "galv", bevel=3), m.box(-108.5, 108.5, 44, 56, -216, -203, "charcoal", bevel=2), pair(m.box(82, 100, 66, 92, -217.5, -206, "lamp_red", bevel=1)), pair(m.box(82, 100, 94, 104, -219.5, -206, "lamp_amber", bevel=1)), m.box(-24, 24, 66, 78, -216.5, -206, "sign_white"))
    for s in (1, -1):
        t.add(wheel(s * 92, -20, 33, 24), _beam((s * 60, 46, 186), (0, 46, 316), 9, 6, "charcoal"), m.tube((s * 84, 48, -186), (s * 84, 2, -190), 3, "steel", segments=6), m.box(s * 84 - 8, s * 84 + 8, 0, 4, -198, -182, "steel"))
    t.add(m.box(-46, 46, 48, 52, 212, 262, "galv", bevel=1), pair(m.lathe([(0, 0), (15, 0), (16, 2), (16, 38), (10, 46), (4, 47), (4, 52), (0, 52)], 14, "tank_green", at=(19, 51, 238), exact=True)))
    t.add(m.tube((0, 52, 296), (0, 8, 296), 3, "steel", segments=6), m.lathe([(0, -3), (7.6, -3), (7.6, 3), (0, 3)], 14, "rubber", at=(0, 7.6, 296), axis="x", exact=True), m.box(-6, 6, 40, 52, 306, 326, "steel", bevel=2))
    return metres(t)


# ---------------------------------------------------------------- boats
def _rows(rows, steps):
    """More stations between the given ones, on a soft line."""
    pts, rad = curve([(z, top, low) for z, w, top, low, full in rows], [(w, full) for z, w, top, low, full in rows], steps)
    return [(p[0], r[0], p[1], p[2], r[1]) for p, r in zip(pts, rad)]


def _at(rows, z):
    """The station of a hull at any z."""
    z = min(max(z, rows[0][0]), rows[-1][0])
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0]:
            q = (z - a[0]) / max(b[0] - a[0], 1e-9)
            return tuple(u + (v - u) * q for u, v in zip(a, b))


def hull(rows, sw, inside, wall=5.0, n=11, paint=None):
    """A closed boat's hull with a wall, a flat stern board and a stem. rows from the back to the front of
    (z, half width at the top, height of the top, depth of the keel, how full 0-1). paint(k): colour of the k-th strake from the top."""
    def ring(row, wall=0.0):
        z, w, top, low, full = row
        w, low = max(w - wall, .5), min(low + wall, top - 1)
        out = []
        for i in range(n):
            x = -math.cos(math.pi * i / (n - 1))
            out.append((x * w, low + (top - low) * abs(x) ** (1 + 3 * full), z))
        return out

    part = m.new_part()
    zs = [r[0] for r in rows]
    zs[0], zs[-1] = zs[0] + min(wall, .8 * (zs[1] - zs[0])), zs[-1] - min(1.6 * wall, .8 * (zs[-1] - zs[-2]))
    out, inn = [ring(r) for r in rows], [ring(_at(rows, z), wall) for z in zs]
    kind = lambda k: (paint(min(k, n - 2 - k)) if paint else None) or sw
    fs = []
    for a, b, c, d in zip(out, out[1:], inn, inn[1:]):
        for k in range(n - 1):
            fs += [([a[k], a[k + 1], b[k + 1], b[k]], kind(k)), ([c[k], d[k], d[k + 1], c[k + 1]], inside)]
        fs += [([a[0], b[0], d[0], c[0]], sw), ([a[-1], c[-1], d[-1], b[-1]], sw)]
    for a, c, turn in ((out[0], inn[0], 1), (out[-1], inn[-1], -1)):
        fs += [(a[::-1][::turn], sw), (c[::turn], inside), ([a[0], c[0], c[-1], a[-1]][::turn], sw)]
    return m.outward([m.Face(q, c, 0.0, "main", True, part) for q, c in fs])


def _inside(rows, z, y, wall):
    """How far out from the middle the inside of the hull is at height y."""
    _, w, top, low, full = _at(rows, z)
    q = min(max((y - low - wall) / max(top - low - wall, 1), 0), 1)
    return max(w - wall, .5) * q ** (1 / (1 + 3 * full))


def plank(rows, z0, z1, y0, y1, sw, wall, steps=1, more=1.2, bevel=0.0):
    """A board across the boat, cut to its shape and let into both walls."""
    zs = [z0 + (z1 - z0) * i / steps for i in range(steps + 1)]
    half = [_inside(rows, z, y0, wall) + more for z in zs]
    return m.prism([(-w, z) for z, w in zip(zs, half)] + [(w, z) for z, w in list(zip(zs, half))[::-1]], y0, y1, sw, axis="y", bevel=bevel)


def gunwale(rows, sw, r, sink=.5, low=.4):
    """The rubbing strip along both top edges."""
    pts = [(row[1] - sink, row[2] - r * low, row[0]) for row in rows]
    return pair(m.path_tube(pts, r, sw, sides=4))


def rowing_boat():
    t = cm("veh_boat_rowing_a", 50, .4)
    rows = _rows([(-184, 46, 56, 16, .55), (-120, 64, 51, 5, .6), (-20, 72, 48, 0, .6), (80, 63, 51, 2, .5), (140, 41, 58, 8, .32), (178, 16, 66, 22, .18), (190, 5, 70, 34, .12)], 2)
    t.add(hull(rows, "blue", "wood", 4, 13, lambda k: "sign_white" if k == 0 else None), gunwale(rows, "wood_dark", 2.6))
    for z0, z1, y in ((-176, -138, 32), (-34, -6, 31), (72, 98, 34)):                   # three seats, each on a knee
        t.add(plank(rows, z0, z1, y, y + 3.4, "wood_dark", 4, bevel=.6))
    t.add(m.box(-2.4, 2.4, 3, 32, -22, -18, "wood"), m.box(-2.4, 2.4, 5, 35, 83, 87, "wood"), plank(rows, -130, -44, 9, 11, "wood_dark", 4, 4), plank(rows, 4, 62, 9, 11, "wood_dark", 4, 3))
    for z in (-96, 34, 122):                                                              # ribs
        t.add(m.path_tube([(x * _inside(rows, z, 47, 4) * 1.0, min(q, 47), z) for x, q in ((s * v, _at(rows, z)[3] + 4.4 + (_at(rows, z)[2] - _at(rows, z)[3] - 4) * abs(v) ** (1 + 3 * _at(rows, z)[4])) for s, v in [(-1, 1), (-1, .85), (-1, .6), (-1, .3), (1, 0), (1, .3), (1, .6), (1, .85), (1, 1)])], 1.7, "wood_dark", sides=4, up=(0, 0, 1)))
    for s in (1, -1):                                                                     # rowlocks and oars
        w = _at(rows, -40)[1]
        t.add(m.box(*sorted((s * (w - 6), s * (w + 1.6))), 44, 51, -46, -34, "wood_dark", bevel=.6), m.tube((s * (w - 2.4), 50, -40), (s * (w - 2.4), 54, -40), 1.2, "steel", segments=6), _ring(s * (w - 2.4), 57, -40, 3.6, .9, "steel", "z", 12, 5))
        # the oar lies in its rowlock, the handle inside, the blade trailing outside
        oar = m.tube((0, 0, 92), (0, 0, -44), 1.7, "sand", segments=6) + m.prism([(-2.2, -38), (2.2, -38), (8.6, -58), (9.2, -98), (-9.2, -98), (-8.6, -58)], -1.1, 1.1, "sky", axis="y", bevel=.6) + m.tube((0, 0, 100), (0, 0, 88), 1.9, "charcoal", segments=6)
        t.add(m.move(m.rotate(m.rotate(oar, "x", -2), "y", s * -21), s * (w - 2.4), 55.7, -40))
    t.add(_ring(0, 50, 190, 3.4, .9, "steel", "x", 12, 5), m.path_tube([(0, 53, 188), (0, 72, 186), (3, 62, 164), (7, 34, 142), (12, 20, 128), (0, 18.6, 116), (-11, 19, 128), (0, 21, 138), (9, 21.4, 126)], 1.5, "cream", sides=5))
    return metres(t)


def ski_boat():
    """A ski-boat on its trailer: two outboard engines, a steering console under a small roof. The hull lies on two padded beams."""
    t = cm("veh_boat_trailer_a", 50, .6)
    rows = _rows([(-240, 90, 146, 78, .72), (-120, 99, 147, 68, .68), (0, 101, 150, 62, .6), (110, 88, 157, 64, .45), (190, 57, 166, 78, .3), (238, 22, 174, 106, .18), (256, 6, 178, 126, .12)], 2)
    wall = 7
    t.add(hull(rows, "sign_white", "sign_white", wall, 13, lambda k: "red" if k == 1 else ("blue" if k > 3 else None)), gunwale(rows, "charcoal", 3))
    t.add(plank(rows, -231, 196, 98, 102, "sky", wall, 12), plank(rows, 118, 226, 144, 149, "sign_white", wall, 6), m.box(-60, 60, 99, 146, 117, 122, "sign_white", bevel=1))
    # console, wheel on it, the seat, the roof on four posts, rods in their holders
    t.add(side([(6, 101), (62, 101), (54, 160), (34, 176), (10, 170)], -31, 31, "sign_white", bevel=3), m.prism([(50, 164), (38, 204), (35.6, 204), (47, 164)], -29, 29, "glass", axis="x", mat="glass"), m.move(steering(0, 0, 0, 15, 22), 0, 172, -4))
    t.add(m.box(-30, 30, 101, 138, -80, -40, "blue", bevel=3), m.box(-30, 30, 136, 168, -84, -72, "blue", bevel=3), m.box(-26, 26, 101, 130, -206, -170, "cream", bevel=2), m.box(-27, 27, 129, 134, -207, -169, "sky", bevel=1.4))
    for x in (-36, 36):
        t.add(m.tube((x, 100, 40), (x, 262, 14), 2.4, "steel", segments=6), m.tube((x, 100, -88), (x, 262, -66), 2.4, "steel", segments=6), m.tube((x, 180, 27), (x, 180, -77), 1.8, "steel", segments=6))
        # an engine: cowl, leg, a flat plate over the propeller
        motor = side([(-296, 150), (-292, 134), (-250, 132), (-246, 158), (-256, 186), (-284, 188)], x - 15, x + 15, "charcoal", 4) + m.box(x - 16, x + 16, 143, 149, -297, -245, "red", bevel=1)
        motor += side([(-284, 136), (-256, 136), (-260, 88), (-262, 62), (-280, 62), (-284, 88)], x - 5, x + 5, "charcoal", 1.5) + m.box(x - 11, x + 11, 86, 89, -300, -254, "charcoal", bevel=.8) + side([(-280, 64), (-262, 64), (-268, 46), (-277, 46)], x - 1.6, x + 1.6, "charcoal")
        motor += m.lathe([(0, 0), (3, 3), (5.4, 10), (5.4, 34), (0, 44)], 12, "charcoal", at=(x, 70, -299), axis="z", exact=True) + m.box(x - 10, x + 10, 118, 140, -258, -236, "steel", bevel=1)
        for i in range(3):
            motor += m.move(m.rotate(m.rotate(m.box(-4, 4, 3, 16, -.9, .9, "steel", bevel=.4), "y", 28), "z", 120 * i), x, 70, -292)
        t.add(motor)
    t.add(rounded([(-100, 259), (46, 259), (44, 268), (-98, 268)], 50, 3, "blue"))
    for x in (-32, 0, 32):
        t.add(m.tube((x, 262, -101), (x, 284, -108), 2, "steel", segments=6))
    # the trailer: frame, two axles, guards on brackets, padded beams right under the hull, lamps on a board
    keel = lambda x, z: _at(rows, z)[3] + (_at(rows, z)[2] - _at(rows, z)[3]) * (x / _at(rows, z)[1]) ** (1 + 3 * _at(rows, z)[4])
    for s in (1, -1):
        t.add(_beam((s * 62, 46, -236), (s * 62, 46, 130), 10, 7, "galv"), _beam((s * 62, 46, 124), (0, 46, 332), 10, 7, "galv"), wheel(s * 98, -56, 31, 20), wheel(s * 98, -124, 31, 20))
        guard = m.prism([(-162, 34), (-158, 58), (-144, 69), (-36, 69), (-22, 58), (-18, 34), (-14, 34), (-18, 60), (-34, 73), (-146, 73), (-162, 60), (-166, 34)], *sorted((s * 84, s * 111)), "galv", axis="x", bevel=.6)
        t.add(guard, m.box(*sorted((s * 60, s * 88)), 44, 48, -94, -86, "galv"), m.box(*sorted((s * 84, s * 87)), 46, 71, -94, -86, "galv"))
        for x in (30, 64):
            za, zb = -214, 66
            t.add(_beam((s * x, keel(x, za) - 2.6, za), (s * x, keel(x, zb) - 2.6, zb), 11, 7, "black"))
            for z in (-196, 40):
                t.add(m.box(s * x - 3, s * x + 3, 45, keel(x, za) + (keel(x, zb) - keel(x, za)) * (z - za) / (zb - za) - 4, z - 4, z + 4, "galv"))
        t.add(m.box(s * 78 - 14, s * 78 + 14, 42, 56, -246, -238, "lamp_red", bevel=1))
    for z, w in ((-196, 66), (-124, 96), (-56, 96), (40, 66), (130, 62)):
        t.add(m.box(-w, w, 41, 49, z - 4, z + 4, "galv"))
    t.add(m.box(-96, 96, 40, 58, -241, -232, "sign_white", bevel=1), m.box(-22, 22, 43, 55, -243.4, -238, "sign_white"))
    t.add(m.tube((0, 46, 272), (0, 142, 272), 4, "galv", segments=8), m.box(-8, 8, 128, 144, 250, 276, "black", bevel=2), m.lathe([(0, -7), (7, -7), (7, -5.4), (4, -5.4), (4, 5.4), (7, 5.4), (7, 7), (0, 7)], 12, "blue", at=(0, 108, 282), axis="x", exact=True), m.box(-6, 6, 102, 114, 270, 280, "galv"))
    t.add(m.box(-6, 6, 40, 53, 324, 346, "steel", bevel=2), m.tube((0, 48, 304), (0, 8, 304), 3, "steel", segments=6), m.lathe([(0, -3), (8, -3), (8, 3), (0, 3)], 14, "rubber", at=(0, 8, 304), axis="x", exact=True))
    return metres(t)


def trawler():
    """A small wooden fishing boat on blocks in the yard, so its keel, propeller and rudder show."""
    t = cm("veh_boat_fishing_a", 50, 1.0)
    rows = _rows([(-470, 128, 212, 92, .8), (-420, 152, 204, 44, .72), (-250, 176, 196, 10, .7), (0, 184, 200, 2, .65), (220, 160, 226, 6, .45), (300, 134, 243, 15, .36), (380, 96, 262, 28, .25), (462, 38, 290, 68, .14), (500, 9, 302, 100, .1)], 2)
    wall = 9
    t.add(hull(rows, "tank_green", "wood", wall, 13, lambda k: "sign_white" if k == 0 else ("maroon" if k > 2 else None)), gunwale(rows, "wood_dark", 5, low=0))
    t.add(plank(rows, -458, 452, 150, 160, "wood", wall, 16))
    # the wheelhouse with real panes in its front
    t.add(m.box(-92, 92, 158, 262, 60, 250, "sign_white", bevel=4), m.box(-92, 92, 326, 350, 60, 250, "sign_white", bevel=4), m.box(-106, 106, 346, 360, 38, 272, "tank_green", bevel=4), m.box(-84, 84, 260, 264, 68, 242, "interior"))
    for x, z in ((-84, 68), (84, 68), (-84, 242), (84, 242), (-28, 242), (28, 242), (-84, 156), (84, 156), (-30, 68), (30, 68)):
        t.add(m.box(x - 7.6, x + 7.6, 258, 330, z - 7.6, z + 7.6, "sign_white"))
    t.add(m.box(-80, 80, 260, 328, 241, 244, "glass", mat="glass"), pair(m.box(84, 87, 260, 328, 72, 238, "glass", mat="glass")), pair(m.box(34, 80, 260, 328, 66, 69, "glass", mat="glass")))
    t.add(m.box(-32, 32, 160, 332, 55, 62, "wood_dark", bevel=1.4), m.box(16, 22, 242, 252, 51, 57, "steel"), m.box(-70, 70, 262, 284, 206, 236, "wood", bevel=2), _ring(-34, 296, 196, 20, 2.4, "wood_dark", "z", 16, 5), m.tube((-34, 296, 192), (-34, 276, 212), 3, "steel", segments=6), m.tube((-54, 296, 196), (-14, 296, 196), 1.8, "wood_dark", segments=5), m.tube((-34, 277, 196), (-34, 315, 196), 1.8, "wood_dark", segments=5))
    # mast, boom, and the line from the boom's end down to the winch
    t.add(m.tube((0, 356, 150), (0, 620, 150), 7, "sand", segments=10), m.tube((0, 470, 150), (0, 556, -230), 5, "sand", segments=8), m.tube((0, 600, 150), (0, 296, 474), 1.2, "steel", segments=5), m.tube((0, 600, 150), (0, 556, -228), 1.2, "steel", segments=5), m.tube((0, 556, -228), (0, 236, -346), 1.4, "steel", segments=5), m.box(-7, 7, 546, 562, -238, -222, "charcoal", bevel=1.4))
    for s in (1, -1):
        t.add(m.tube((s * 126, 156, -436), (s * 126, 420, -420), 6, "yellow", segments=9), _ring(s * 90, 212, 252, 17, 4.6, "orange", "z", 16, 7))
        rail = []
        for z in (-380, -240, -100, 60):
            x, y = _at(rows, z)[1] - 5, _at(rows, z)[2]
            t.add(m.tube((s * x, y - 6, z), (s * x, 252, z), 2, "steel", segments=6))
            rail.append((s * x, 252, z))
        t.add(m.path_tube(rail, 2.6, "steel", sides=6))
    t.add(m.tube((-130, 420, -420), (130, 420, -420), 6, "yellow", segments=9), m.tube((-70, 206, -350), (70, 206, -350), 34, "teal", segments=14))
    for x in (-74, 74):
        t.add(disc(x - 3, 206, -350, 46, 6, "steel", "x"), m.box(x - 8, x + 8, 158, 206, -362, -338, "charcoal"))
    for x, z, sw in ((-90, -160, "orange"), (-36, -170, "blue"), (-70, -110, "blue"), (80, -150, "orange")):
        t.add(m.box(x - 24, x + 24, 159, 190, z - 18, z + 18, sw, bevel=2), m.prism(m.rect(x - 20, z - 14, x + 20, z + 14), 186, 191.6, "reflect", axis="y"))
    t.add(m.box(-14, 14, 356, 372, 200, 226, "charcoal", bevel=2), m.blob((0, 624, 150), (8, 9, 8), "lamp_white", smooth=True), pair(m.box(96, 104, 358, 368, 220, 236, "charcoal")))
    # under the stern: the skeg, the propeller on its shaft, the rudder on its post
    t.add(m.prism([(-300, 0), (-300, 30), (-410, 60), (-404, 20), (-430, 4), (-430, 0)], -5, 5, "maroon", axis="x", bevel=1), m.prism([(-462, 4), (-440, 4), (-440, 82), (-462, 100)], -3.4, 3.4, "wood_dark", axis="x", bevel=1), m.tube((0, 0, -442), (0, 86, -442), 3.4, "steel", segments=6), m.box(-5, 5, 0, 5, -446, -424, "maroon"))
    t.add(m.tube((0, 36, -392), (0, 36, -424), 4, "steel", segments=8), m.lathe([(0, 0), (6, 3), (7, 14), (0, 16)], 12, "ochre", at=(0, 36, -428), axis="z", exact=True))
    for i in range(4):
        t.add(m.move(m.rotate(m.rotate(m.box(-7, 7, 4, 29, -1.2, 1.2, "ochre", bevel=.6), "y", 32), "z", 90 * i + 20), 0, 36, -420))
    for z in (-250, 160):
        t.add(m.box(-60, 60, -46, 16, z - 24, z + 24, "wood_dark", bevel=2), pair(_beam((152, -46, z), (140, 100, z), 16, 16, "wood_dark")))
    return metres(t)


# ---------------------------------------------------------------- trains
def bogie(t, z, r=42, track=74):
    for s in (1, -1):
        t.add(m.box(s * (track + 9) - 7, s * (track + 9) + 7, 34, 66, z - 118, z + 118, "charcoal", bevel=2))
        for q in (z - 72, z + 72):
            t.add(disc(s * track - 6, r, q, r, 12, "steel", "x", 14), disc(s * track - (8 if s > 0 else 4), r, q, r + 3, 3, "galv_dark", "x", 14), disc(s * (track + 9) - 9, r, q, 11, 18, "black", "x", 10))
    for q in (z - 72, z + 72):
        t.add(m.tube((-track, r, q), (track, r, q), 7, "charcoal", segments=8))
    t.add(m.box(-60, 60, 52, 84, z - 30, z + 30, "black"))


def _coupler(z, s):
    lo, hi = sorted((z, z + s * 44))
    return m.box(-10, 10, 70, 92, lo, hi, "steel", bevel=2) + m.box(-15, 15, 66, 96, *sorted((z + s * 32, z + s * 44)), "steel", bevel=3)


def train_coach():
    """A suburban coach you can look through: benches along big windows, three wide doorways a side, a door in each end."""
    t = cm("veh_train_coach_a", 45, 1.0)
    for z in (-560, 560):
        bogie(t, z)
    L, half, belt, top, doors = 850, 140, 188, 300, (-560, 0, 560)
    leaves = [("charcoal", [m.rect(d - 68, 100, d + 68, belt - 2)]) for d in doors] + [("teal", [m.rect(d - 64, 104, d - 1.5, belt - 5)]) for d in doors] + [("teal", [m.rect(d + 1.5, 104, d + 64, belt - 5)]) for d in doors]
    band = [("sign_white", [m.rect(a, 146, b, 160)]) for a, b in ((-842, -634), (-486, -74), (74, 486), (634, 842))]
    leaves += band
    body = m.prism([(-L, 96), (L, 96), (L, belt), (-L, belt)], -half, half, "cream", axis="x", paint_lo=dict(regions=leaves), paint_hi=dict(regions=leaves))
    m.recolour(body, "interior", lambda f, n, c: n[1] > .95)
    t.add(body, side([(-L + 4, 80), (L - 4, 80), (L - 4, 98), (-L + 4, 98)], -half + 5, half - 5, "charcoal"), m.prism([(-half, top - 2), (half, top - 2), (half, 334), (half - 9, 353), (half - 46, 372), (-half + 46, 372), (-half + 9, 353), (-half, 334)], -L, L, "ash", axis="z", bevel=2))
    wall = []
    for d in doors:
        for a, b in ((-68, -58), (-6, 6), (58, 68)):
            wall += m.box(half - 10, half - 1.6, belt - 2, top, d + a, d + b, "teal")
        wall += m.box(half - 10, half - 1.6, top - 14, top, d - 66, d + 66, "teal")
        t.add(pair(m.box(half - 2, half + 3, 206, 262, d - 10, d - 6, "steel")), pair(m.box(half - 2, half + 3, 206, 262, d + 6, d + 10, "steel")))
    for z0, z1 in ((-L, -826), (-740, -726), (-646, -626), (-494, -474), (-386, -374), (-286, -274), (-186, -174), (-86, -66), (66, 86), (174, 186), (274, 286), (374, 386), (474, 494), (626, 646), (726, 740), (826, L)):
        wall += m.box(half - 12, half, belt - 2, top, z0, z1, "cream")
    wall += m.box(half - 8, half - 5.6, belt - 1, top, -830, 830, "glass", mat="glass")
    t.add(pair(wall))
    for z0, z1 in ((-826, -646), (-474, -86), (86, 474), (646, 826)):                 # sills, benches, rails to hold
        t.add(pair(m.box(half - 13, half + 2.4, belt - 4, belt + 4, z0, z1, "charcoal")), pair(m.box(78, 126, belt - 1, belt + 9, z0 + 16, z1 - 16, "blue", bevel=2)), pair(m.box(114, 126, belt + 7, belt + 42, z0 + 16, z1 - 16, "blue", bevel=2)))
    for d in doors:
        t.add(pair(m.tube((66, belt - 1, d - 84), (66, top + 2, d - 84), 2.4, "yellow", segments=6)), pair(m.tube((66, belt - 1, d + 84), (66, top + 2, d + 84), 2.4, "yellow", segments=6)))
    for s in (1, -1):                                                                  # the ends
        z = s * L
        for x0, x1, y0, y1 in ((-half + 2, half - 2, 96, 100), (46, 58, belt - 2, top), (-58, -46, belt - 2, top), (128, 138, belt - 2, top), (-138, -128, belt - 2, top), (-half + 2, half - 2, top - 14, top)):
            t.add(m.box(x0, x1, y0, y1, *sorted((z - s * 8, z - s * .8)), "cream"))
        t.add(m.box(-132, 132, belt - 1, top, *sorted((z - s * 6, z - s * 4)), "glass", mat="glass"))
        # the way through: a door with its own window inside a thick black rubber frame
        t.add(m.prism(m.rect(-46, 100, 46, 306), *sorted((z - s * 6, z + s * 4)), "teal", axis="z", **{"paint_hi" if s > 0 else "paint_lo": dict(regions=[("interior", [m.rect(-24, 210, 24, 276)]), ("steel", [m.rect(28, 188, 34, 212)])])}))
        for x0, x1, y0, y1 in ((-58, -44, 98, 316), (44, 58, 98, 316), (-46, 46, 302, 316)):
            t.add(m.box(x0, x1, y0, y1, *sorted((z - s * 2, z + s * 16)), "black", bevel=2))
        t.add(m.box(-56, 56, 94, 102, *sorted((z - s * 2, z + s * 20)), "steel", bevel=1), _coupler(z - s * 6, s), pair(m.box(86, 122, 116, 140, *sorted((z - s * 2, z + s * 3)), "charcoal", bevel=1)))
        t.add(pair(disc(94, 128, z + 1 if s > 0 else z - 5, 7.4, 4, "lamp_red", "z", 14)), pair(disc(113, 128, z + 1 if s > 0 else z - 5, 7.4, 4, "lamp_white", "z", 14)))
        for y in (168, 196, 224, 252, 280):                                  # steps up the corner on one side
            t.add(m.box(*sorted((s * 104, s * 124)), y - 1.6, y + 1.6, *sorted((z - s * 4, z + s * 6)), "steel"))
    for z in (-420, 0, 420):
        t.add(m.box(-60, 60, 366, 392, z - 70, z + 70, "galv", bevel=4), m.box(-50, 50, 390, 394, z - 58, z + 58, "charcoal"))
    return metres(t)


def locomotive():
    """An electric engine with a cab at each end; one arm is up at the wire, the other lies folded."""
    t = cm("veh_train_engine_a", 45, 1.0)
    for z in (-430, 430):
        bogie(t, z)
    half, deck, top = 140, 206, 312
    doors = [("charcoal", [m.rect(s * 536 - 27, 104, s * 536 + 27, 199)]) for s in (1, -1)] + [("teal", [m.rect(s * 536 - 24, 107, s * 536 + 24, 197)]) for s in (1, -1)]
    # the stripe runs in the skin of the side, between the doors and on past them to the nose
    stripe = [("cream", [m.rect(-506, 132, 506, 158)]), ("cream", [m.rect(566, 132, 668, 158)]), ("cream", [m.rect(-668, 132, -566, 158)])]
    low = [(-664, 84), (664, 84), (682, 100), (682, 190), (676, deck), (506, deck), (506, 350), (-506, 350), (-506, deck), (-676, deck), (-682, 190), (-682, 100)]
    body = m.prism(low, -half, half, "teal", axis="x", bevel=5, paint_lo=dict(regions=doors + stripe), paint_hi=dict(regions=doors + stripe))
    m.recolour(body, "interior", lambda f, n, c: n[1] > .95 and abs(c[1] - deck) < 1 or (abs(n[2]) > .95 and abs(abs(c[2]) - 506) < 1 and c[1] > deck))
    t.add(body, m.prism([(-half + 28, 349), (half - 28, 349), (half - 38, 371), (-half + 38, 371)], -500, 500, "charcoal", axis="z", bevel=2))
    for s in (1, -1):
        z = s * 682
        slope = lambda y: 676 - (y - deck) * .30
        poly = lambda q: [(s * a, b) for a, b in q]
        # the cab: roof, leaning corner posts and middle post, doors with their own window, glass
        t.add(m.prism(poly([(500, top - 2), (slope(top), top - 2), (slope(326) - 4, 330), (612, 344), (590, 350), (500, 350)]), -half, half, "teal", axis="x", bevel=5))
        lean = lambda a, b, y0, y1: poly([(slope(y0) - a, y0), (slope(y0) - b, y0), (slope(y1) - b, y1), (slope(y1) - a, y1)])
        t.add(pair(m.prism(lean(1, 17, deck - 2, top), 122, half - 1.4, "teal", axis="x")), m.prism(lean(1, 14, deck - 2, top), -7, 7, "teal", axis="x"), m.prism(lean(6, 9, deck - 1, top), -126, 126, "glass", axis="x", mat="glass"))
        t.add(pair(m.box(half - 13, half - 1.4, deck - 2, top, *sorted((s * 502, s * 518)), "teal")), pair(m.box(half - 13, half - 1.4, deck - 2, top, *sorted((s * 556, s * 572)), "teal")), pair(m.prism(poly([(510, deck - 1), (slope(deck) - 10, deck - 1), (slope(top) - 10, top), (510, top)]), half - 9, half - 6.6, "glass", axis="x", mat="glass")))
        t.add(m.box(-120, 120, deck - 2, 224, *sorted((s * 610, s * 652)), "charcoal", bevel=2), pair(m.move(m.rotate(seat(0, 0, 0, 20, 44), "y", 0 if s > 0 else 180), 62, deck - 1, s * 570)))
        for x in (-92, 30):
            t.add(m.tube((x, deck + 4, s * (slope(deck + 4) - 4)), (x + 46, deck + 48, s * (slope(deck + 48) - 4)), 1.6, "black", segments=5))
        t.add(pair(m.tube((half + 4, 120, s * 503), (half + 4, 262, s * 503), 2, "steel", segments=6)), pair(m.box(half - 4, half + 5, 122, 127, *sorted((s * 501, s * 505)), "steel")), pair(m.box(half - 4, half + 5, 255, 260, *sorted((s * 501, s * 505)), "steel")))
        for y in (66, 84):
            t.add(pair(m.box(104, half + 2, y, y + 4, *sorted((s * 512, s * 560)), "steel")))
        t.add(pair(m.box(106, 112, 64, 100, *sorted((s * 533, s * 539)), "steel")))
        # the nose: a warning stripe low down, big white lamps, small red ones outside them, a plough
        t.add(m.prism([(-half + 5, 104), (half - 5, 104), (half - 5, 128), (-half + 5, 128)], *sorted((z - s * 4, z + s * 3)), "yellow", axis="z", **{"paint_hi" if s > 0 else "paint_lo": dict(regions=[("black", [[(x - 9, 105), (x + 5, 105), (x + 15, 127), (x + 1, 127)]]) for x in range(-114, 126, 32)])}))
        t.add(pair(m.box(58, 126, 148, 182, *sorted((z - s * 4, z + s * 3)), "black", bevel=2)), pair(disc(78, 165, z + 2 if s > 0 else z - 8, 13, 6, "lamp_white", "z", 14)), pair(disc(110, 165, z + 2 if s > 0 else z - 6, 6, 4, "lamp_red", "z", 12)), m.box(-24, 24, 318, 338, *sorted((s * 612, s * 640)), "black", bevel=2), pair(disc(11, 328, 639 if s > 0 else -644, 7.6, 5, "lamp_white", "z", 12)))
        t.add(m.prism([(-half + 4, 98), (half - 4, 98), (half - 16, 40), (30, 34), (-30, 34), (-half + 16, 40)], *sorted((s * 646, s * 668)), "charcoal", axis="z", bevel=3), _coupler(z - s * 16, s), pair(m.box(44, 62, 78, 96, *sorted((z - s * 6, z + s * 20)), "charcoal", bevel=2)))
    # the sides differ: louvres all along the left, louvres and round windows on the right
    for i in range(7):
        z = -360 + 120 * i
        for s in (1, -1):
            if s < 0 and i % 2:
                t.add(m.mirror_x(m.lathe([(0, half - 3), (30, half - 3), (30, half + 3), (24, half + 3), (24, half + .6), (0, half + .6)], 22, "steel", at=(0, 254, z), axis="x", exact=True, colours=["steel", "steel", "steel", "steel", "interior"])))
                continue
            keep = (lambda f: f) if s > 0 else m.mirror_x
            t.add(keep(m.box(half - 2, half + 2.8, 190, 316, z - 44, z + 44, "charcoal")))
            for k in range(5):
                t.add(keep(m.box(half + 1, half + 6, 198 + 23 * k, 209 + 23 * k, z - 39, z + 39, "galv_dark")))
    # on the roof
    t.add(m.box(-64, 64, 369, 392, -120, 120, "galv", bevel=4))
    for z, up in ((-330, True), (330, False)):
        t.add(m.box(-70, 70, 369, 384, z - 70, z + 70, "galv_dark", bevel=2), pair(m.lathe([(0, 0), (9, 0), (9, 3), (6, 4), (9, 7), (6, 10), (6, 14), (0, 14)], 10, "maroon", at=(56, 372, z + 58), exact=True)))
        knee, tip = ((426, z + 66), (462, z - 26)) if up else ((394, z + 66), (402, z - 30))
        t.add(pair(m.tube((52, 382, z - 50), (52, *knee), 3.4, "teal", segments=6)), pair(m.tube((52, *knee), (52, *tip), 3, "teal", segments=6)), m.tube((-54, *knee), (54, *knee), 3.4, "teal", segments=6), m.box(-88, 88, tip[0] - 3, tip[0] + 5, tip[1] - 7, tip[1] + 7, "charcoal", bevel=1.4), pair(m.path_tube([(86, tip[0] + 1, tip[1]), (98, tip[0] - 2, tip[1]), (106, tip[0] - 12, tip[1])], 2.4, "charcoal", sides=4)))
    return metres(t)


# ---------------------------------------------------------------- on two and four small wheels
def scooter():
    t = cm("veh_scooter_a", 55, .3)
    for z in (58, -52):
        t.add(m.lathe([(0, -5.4), (15, -5.4), (22, -4), (23, 0), (22, 4), (15, 5.4), (0, 5.4)], 14, "rubber", axis="x", at=(0, 23, z), colours=["galv", "rubber", "rubber", "rubber", "rubber", "galv"]), m.tube((-8, 23, z), (8, 23, z), 2.4, "steel", segments=8))
    f = Flesh()
    f.tube([(0, 47, -86), (0, 53, -60), (0, 52, -30), (0, 38, -12)], [(9, 5), (15, 13), (15, 14), (12, 7)], 5)
    f.tube([(0, 25, -16), (0, 24, 6), (0, 27, 24)], [(13, 4), (14, 4), (13, 5)], 4)
    f.tube([(0, 27, 24), (0, 46, 32), (0, 70, 34), (0, 86, 28)], [(16, 5), (19, 5), (17, 5), (9, 5)], 4, helper=(0, 0, 1))
    f.tube([(0, 47, 42), (0, 50, 58), (0, 42, 74)], [(7, 3), (8, 3.4), (6, 2.6)], 3)
    t.add(f.skin("sky", [], cell=2.1, faces=1700))
    t.add(m.box(-13.4, 13.4, 65, 73, -78, -22, "black", bevel=3.4), m.box(-10, 10, 28.6, 30.6, -14, 20, "charcoal"), m.tube((0, 84, 30), (0, 98, 22), 3, "charcoal", segments=8), m.tube((-31, 100, 18), (31, 100, 18), 1.6, "steel", segments=8), m.box(-12, 12, 90, 103, 17, 34, "sky", bevel=4), disc(0, 96, 32.6, 5.6, 3, "lamp_white", "z", 14))
    for s in (1, -1):
        t.add(m.tube((s * 21, 100, 18), (s * 33, 100, 18), 2.4, "black", segments=9), m.tube((s * 17, 100.4, 18.4), (s * 24, 117, 16), .8, "charcoal", segments=6), m.lathe([(0, -1), (5.6, -1), (5.6, 1), (0, 1)], 12, "charcoal", at=(s * 25, 121, 15), axis="z"), m.tube((s * 4.4, 23, 58), (s * 5, 68, 40), 2, "steel", segments=8), m.box(s * 9.5 - 4, s * 9.5 + 4, 50, 56, -90, -80, "lamp_amber", bevel=1))
    t.add(m.box(-7, 7, 54, 61, -92, -84, "lamp_red", bevel=1.4), m.box(-8, 8, 36, 45, -92, -90, "sign_white"), m.box(-6.6, 6.6, 37, 55, -90.6, -86, "charcoal"), m.tube((11, 22, -20), (13, 26, -78), 4, "steel", segments=9), m.box(-16, 16, 74, 100, -112, -80, "red", bevel=3), m.box(-16.4, 16.4, 92, 94, -112.4, -79.6, "charcoal"), pair(m.path_tube([(8, 52, -66), (9, 71, -84), (9, 72, -110)], 1.4, "steel", sides=7, up=(1, 0, 0))), m.box(-14, 14, 71, 75, -110, -82, "steel"), m.box(-6, 6, 44, 56, -90, -80, "charcoal", bevel=1), m.tube((-6, 24, -8), (-19, 2, -4), 1.3, "steel", segments=7))
    return metres(t)


def quad():
    t = cm("veh_quad_bike_a", 50, .4)
    for s in (1, -1):
        for z in (58, -58):
            t.add(wheel(s * 44, z, 29, 24, "steel", segs=18))
            for i in range(12):
                q = math.tau * i / 12
                t.add(m.move(m.rotate(m.box(-10, 10, 27.4, 30.2, -3, 3, "rubber"), "x", math.degrees(q)), s * 44, 29, z))
            t.add(m.tube((s * 36, 29, z), (s * 10, 40, z * .8), 2.2, "red", segments=6), m.tube((s * 30, 32, z), (s * 14, 64, z * .7), 2.4, "yellow", segments=6))
    # arched mudguards that turn down at the ends, joined to the body by a shoulder
    for z, a0, a1 in ((58, 20, 152), (-58, 26, 160)):
        ang = [math.radians(a0 + (a1 - a0) * i / 12) for i in range(13)]
        ring = [(z + q * math.cos(a), 29 + q * .98 * math.sin(a)) for q, way in ((40.4, 1), (37.4, -1)) for a in ang[::way]]
        t.add(pair(m.prism(ring, 24, 58, "orange", axis="x", bevel=.8)), pair(m.prism([(z + (q + (1 if q < 39 else -1) * .0) * math.cos(a), 29 + q * .98 * math.sin(a)) for q, way in ((41.4, 1), (36.4, -1)) for a in ang[::way]], 56.6, 59.6, "charcoal", axis="x")))
        t.add(m.prism([(z - 27, 56), (z + 27, 56), (z + 20, 65), (z + 8, 69.6), (z - 8, 69.6), (z - 20, 65)], -26, 26, "orange", axis="x", bevel=1.4))
    f = Flesh()
    f.tube([(0, 67, 80), (0, 71, 64), (0, 74, 40), (0, 74, 14), (0, 67, -8)], [(19, 6), (19, 9), (16, 12), (13, 12), (11, 9)], 5)
    t.add(f.skin("orange", [], cell=2.5, faces=700))
    t.add(side([(-74, 72), (-70, 80), (-40, 82), (-14, 77), (2, 80), (4, 70), (-40, 66)], -13, 13, "black", bevel=3), m.box(-18, 18, 28, 62, -30, 34, "charcoal", bevel=4), m.box(-8, 8, 34, 60, -62, -28, "charcoal"))
    for k in range(4):                                                                       # cooling fins of the engine
        t.add(m.box(-20, 20, 36 + 6 * k, 38.6 + 6 * k, -6, 24, "steel"))
    # the handlebar: bent, with rubber grips, brake levers and a dial
    t.add(m.tube((0, 72, 30), (0, 99, 14), 3.4, "charcoal", segments=6), m.path_tube([(-36, 104, -4), (-24, 106, 4), (-10, 99, 13), (10, 99, 13), (24, 106, 4), (36, 104, -4)], 1.6, "steel", sides=6), m.box(-10, 10, 96, 104, 8, 20, "charcoal", bevel=2), disc(0, 100, 19, 6, 2.6, "sign_white", "z", 12))
    for s in (1, -1):
        t.add(m.tube((s * 25, 106, 3.4), (s * 38, 103.6, -5.4), 2.7, "black", segments=6), m.path_tube([(s * 21, 104.4, 7), (s * 24, 104, 13), (s * 37, 102, 5)], .9, "steel", sides=4), m.box(s * 27 - 9 + (3 if s > 0 else -3), s * 27 + 9 + (3 if s > 0 else -3), 32, 36, -26, 28, "charcoal", bevel=1), m.tube((s * 17, 34, 0), (s * 23, 34, 0), 2, "steel", segments=6))
        t.add(m.lathe([(0, -10), (5.4, -9), (6.4, -2), (6.4, 1.6), (5.2, 1.6), (5.2, .6), (0, 2)], 14, "charcoal", at=(s * 12.6, 63.6, 86), axis="z", exact=True, colours=["charcoal"] * 5 + ["lamp_white"]), m.box(s * 40 - 6, s * 40 + 6, 48, 54, -97, -92, "lamp_red", bevel=1))
        t.add(m.box(s * 40 - 3, s * 40 + 3, 46, 58, -96, -90, "charcoal"))
    # bumper bars and two racks
    t.add(m.path_tube([(-18, 44, 60), (-20, 43, 90), (-14, 51, 94), (14, 51, 94), (20, 43, 90), (18, 44, 60)], 1.8, "steel", sides=6), pair(m.box(12, 18, 40, 48, 30, 64, "charcoal")))
    for z, y in ((62, 80), (-66, 84)):
        for x in (-28, -14, 0, 14, 28):
            t.add(m.tube((x, y, z - 17), (x, y, z + 17), 1, "black", segments=5))
        for q in (z - 17, z + 17):
            t.add(m.tube((-32, y, q), (32, y, q), 1.3, "black", segments=6))
        t.add(pair(m.tube((28, y, z - 12), (22, 62, z - 8), 1.2, "black", segments=5)), pair(m.tube((28, y, z + 12), (22, 62, z + 8), 1.2, "black", segments=5)))
    return metres(t)


# ---------------------------------------------------------------- in the air
class Pod:
    """A cabin as a shell with a wall and real window openings. rows: (z, middle height, half width, up, down, power) from back
    to front; angles in degrees from the top, clockwise seen from the front; both make a net of cells."""
    def __init__(self, rows, angles, wall):
        self.rows, self.angles, self.wall = rows, angles, wall
        self.n = len(angles)

    def point(self, z, a, inside=0.0):
        rows = self.rows
        z = min(max(z, rows[0][0]), rows[-1][0])
        for p, q in zip(rows, rows[1:]):
            if p[0] <= z <= q[0]:
                k = (z - p[0]) / (q[0] - p[0])
                _, cy, w, up, down, power = (u + (v - u) * k for u, v in zip(p, q))
                break
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        high = (up if c > 0 else down) - inside
        return ((w - inside) * math.copysign(abs(s) ** (2 / power), s), cy + high * math.copysign(abs(c) ** (2 / power), c), z)

    def grid(self, inside):
        zs = [r[0] for r in self.rows]
        zs[0], zs[-1] = zs[0] + inside, zs[-1] - inside
        return [[self.point(z, a, inside) for a in self.angles] for z in zs]

    def slab(self, cells, outer, inner, colour, mat="main", caps=False, spread=0.0, lining=None):
        a, b, n, part, fs = self.grid(outer), self.grid(inner), self.n, m.new_part(), []
        if spread:                                              # a pane reaches a little way into its frame
            zs = [i + e for i, _ in cells for e in (0, 1)]
            i0, i1 = min(zs), max(zs)
            js = [(j + e) for _, j in cells for e in (0, 1)]
            j0, j1 = min(js), max(js)
            for g in (a, b):
                for j in range(n):
                    g[i0][j], g[i1][j] = (g[i0][j][0], g[i0][j][1], g[i0][j][2] - spread), (g[i1][j][0], g[i1][j][1], g[i1][j][2] + spread)
                for row in g:
                    for j, k in ((j0, j0 + 1), (j1, j1 - 1)):
                        p, q = row[j % n], row[k % n]
                        d = math.dist(p, q)
                        row[j % n] = tuple(u + (u - v) * spread / d for u, v in zip(p, q))
        for i, j in cells:
            k = (j + 1) % n
            c = colour(i, j)
            fs += [([a[i][j], a[i][k], a[i + 1][k]], c), ([a[i][j], a[i + 1][k], a[i + 1][j]], c)]      # both skins fold along the same line
            fs += [([b[i][j], b[i + 1][k], b[i][k]], lining or c), ([b[i][j], b[i + 1][j], b[i + 1][k]], lining or c)]
            for near, p, q in (((i - 1, j), (i, j), (i, k)), ((i + 1, j), (i + 1, k), (i + 1, j)), ((i, (j - 1) % n), (i + 1, j), (i, j)), ((i, k), (i, k), (i + 1, k))):
                if near not in cells and not (caps and near[0] in (-1, len(a) - 1)):
                    (pi, pj), (qi, qj) = p, q
                    fs.append(([a[qi][qj], a[pi][pj], b[pi][pj], b[qi][qj]], c))
        if caps:
            fs += [(a[0][::-1], colour(0, 0)), (b[0], lining or colour(0, 0)), (a[-1], colour(len(a) - 2, 0)), (b[-1][::-1], lining or colour(len(a) - 2, 0))]
        return m.outward([m.Face(q, c, 0.0, mat, True, part) for q, c in fs])

    def shell(self, colour, windows, lining="interior"):
        """windows: lists of cells; each list is one pane."""
        gone = {c for w in windows for c in w}
        every = [(i, j) for i in range(len(self.rows) - 1) for j in range(self.n) if (i, j) not in gone]
        out = self.slab(set(every), 0, self.wall, colour, caps=True, lining=lining)
        for w in windows:
            out += self.slab(set(w), self.wall * .3, self.wall * .65, lambda i, j: "glass", "glass", spread=self.wall * .1)
        return out

    def seam(self, places, sw="charcoal", r=.7):
        """A thin line on the skin through (z, angle) places."""
        pts = []
        for (z0, a0), (z1, a1) in zip(places, places[1:]):
            steps = max(1, int(abs(a1 - a0) // 14))
            pts += [self.point(z0 + (z1 - z0) * k / steps, a0 + (a1 - a0) * k / steps) for k in range(steps)]
        return m.path_tube(pts + [self.point(*places[-1])], r, sw, sides=4, up=(0, 0, 1) if places[0][0] == places[1][0] else (0, 1, 0))


ANGLES = [5, 28, 50, 80, 94, 106, 128, 152, 180, 208, 232, 254, 266, 280, 310, 332, 355]


def _panes(rows, *spots):
    """Cells between two stations for the given columns, and the same on the other side."""
    zs = [r[0] for r in rows]
    out = []
    for z0, z1, columns, mirror in spots:
        cells = [(i, j) for i in range(zs.index(z0), zs.index(z1)) for j in columns]
        out.append(cells)
        if mirror:
            out.append([(i, 15 - j) for i, j in cells])
    return out


def plane():
    """A four-seater with its wing on top: the windscreen stands in front of the wing, two windows and a door a side."""
    t = cm("veh_plane_small_a", 50, 1.0)
    rows = [(-428, 172, 6, 9, 9, 2.0), (-300, 163, 20, 22, 24, 2.1), (-180, 150, 38, 44, 42, 2.3), (-106, 142, 51, 65, 49, 2.6), (-94, 141, 52, 68, 50, 2.7), (-60, 140, 55, 71, 51, 2.8), (-50, 140, 55.4, 71, 51, 2.8), (-4, 139, 56, 72, 51, 2.8), (6, 139, 56, 72, 51, 2.8), (52, 138, 56, 72, 50, 2.8), (66, 138, 56, 71, 50, 2.8), (124, 137, 53, 38, 47, 2.6), (180, 137, 48, 34, 43, 2.5), (258, 137, 42, 30, 38, 2.4), (286, 137, 36, 25, 32, 2.3), (296, 137, 28, 18, 25, 2.2)]
    pod = Pod(rows, ANGLES, 3.4)
    stripe = lambda i, j: "red" if j in (4, 11) or (rows[i][0] >= 258) else "sign_white"
    glass = _panes(rows, (66, 124, (0, 1), True), (6, 52, (2,), True), (-50, -4, (2,), True), (-94, -60, (2,), True))
    t.add(pod.shell(stripe, glass))
    for s in (1, -1):
        q = lambda a: a if s > 0 else 360 - a
        t.add(pod.seam([(57, q(40)), (57, q(134))]), pod.seam([(1, q(40)), (1, q(134))]), pod.seam([(57, q(134)), (1, q(134))]), pod.seam([(250, q(38)), (250, q(150))]))
        x, y, z = pod.point(12, 100)
        t.add(m.box(*sorted((s * (x - 1), s * (x + 2.4))), y - 2, y + 2, 7, 19, "steel"), m.tube((s * 24, 104, 262), (s * 24, 86, 250), 4, "steel", segments=8))
        x, y, z = pod.point(292, 90)
        t.add(m.box(*sorted((s * 10, s * 25)), 139, 150, 292, 297.4, "black", bevel=1))
    # inside: floor, the dark board, two rows of seats, one wheel for each pilot
    t.add(m.box(-34, 34, 98, 105, -92, 118, "interior"), m.box(-46, 46, 122, 156, 104, 122, "charcoal", bevel=2))
    for x in (-24, 24):
        t.add(m.move(seat(0, 0, 0, 17, 52), x, 103, 24), m.move(seat(0, 0, 0, 17, 52), x, 103, -56), m.tube((x, 142, 106), (x, 142, 88), 1.4, "steel", segments=6), m.box(x - 11, x + 11, 139, 145, 86, 89, "black", bevel=1))
    # one wing right across, let into the roof, with a rounded shoulder under it
    half = [(0, 214, 48), (120, 217, 48), (330, 224, 46), (502, 230.4, 44.4)]
    chord = [(76, 9.4), (76, 9), (72, 7.4), (58.6, 5.4)]
    t.add(tube([(-x, y, z) for x, y, z in half[:0:-1]] + half, chord[:0:-1] + chord, "sign_white", 14, 2, helper=(0, 1, 0)), m.box(-46, 46, 198, 216, -30, 116, "sign_white", bevel=7))
    for s in (1, -1):
        t.add(m.tube((s * 50, 108, 48), (s * 254, 216, 48), 4, "sign_white", segments=9), tube([(s * 488, 230, 44.5), (s * 514, 231, 44.2), (s * 532, 231.6, 43.4), (s * 548, 232, 42)], [(62.6, 8.7), (58, 7.2), (49, 5), (30, 2.4)], "red", 14, 2, helper=(0, 1, 0)))
    tail = lambda pts, rad, sw, h: tube(pts, rad, sw, 14, 3, helper=h)
    t.add(tail([(-170, 177, -410), (-90, 175, -398), (0, 174, -392), (90, 175, -398), (170, 177, -410)], [(20, 2), (34, 3.4), (40, 4.4), (34, 3.4), (20, 2)], "sign_white", (0, 1, 0)), tail([(0, 166, -382), (0, 226, -408), (0, 278, -432)], [(4.4, 46), (3.8, 36), (2.4, 20)], "red", (0, 0, 1)))
    t.add(m.lathe([(0, 0), (17, 0), (15, 14), (8, 27), (0, 32)], 16, "red", at=(0, 137, 300), axis="z", exact=True), m.tube((0, 137, 288), (0, 137, 304), 12, "charcoal", segments=10))
    for i in range(2):
        blade = tube([(0, 6, 0), (0, 44, 0), (0, 86, 0), (0, 92, 0)], [(7, 2.4), (9, 2), (6, 1.2), (3, .8)], "charcoal", 9, 3, helper=(.4, 0, 1))
        t.add(m.move(m.rotate(blade, "z", 25 + 180 * i), 0, 137, 306))
    for s in (1, -1):
        t.add(m.tube((s * 34, 104, 10), (s * 104, 30, 6), 4, "steel", segments=8), wheel(s * 108, 6, 22, 14), tube([(s * 108, 38, 28), (s * 108, 45, 6), (s * 108, 33, -34)], [(6, 6), (9.6, 10), (2, 3)], "sign_white", 12))
    t.add(m.tube((0, 104, 226), (0, 24, 236), 4, "steel", segments=8), wheel(0, 238, 20, 12), tube([(0, 36, 258), (0, 42, 238), (0, 30, 206)], [(5, 5), (8.4, 9), (2, 3)], "sign_white", 12), m.blob((-548, 233, 50), (4, 4, 7), "lamp_red", smooth=True), m.blob((548, 233, 50), (4, 4, 7), "lime", smooth=True), m.blob((0, 281, -436), (3, 4, 5), "lamp_red", smooth=True))
    return metres(t)


def helicopter():
    """Five seats behind a big windscreen in two halves, two full-size doors a side with windows in frames."""
    t = cm("veh_helicopter_a", 50, 1.0)
    rows = [(-140, 156, 32, 38, 36, 2.1), (-108, 142, 56, 62, 54, 2.3), (-64, 130, 71, 77, 60, 2.7), (-54, 129, 72, 78, 60, 2.7), (8, 128, 74, 79, 60, 2.7), (20, 128, 74, 79, 60, 2.7), (84, 126, 73, 79, 58, 2.6), (98, 125, 71, 77, 57, 2.6), (150, 120, 61, 54, 49, 2.4), (192, 114, 42, 28, 36, 2.2), (208, 112, 24, 14, 20, 2.0)]
    pod = Pod(rows, ANGLES, 3.6)
    paint = lambda i, j: "sign_white" if 4 < j < 11 else ("charcoal" if j in (4, 11) else "orange")
    t.add(pod.shell(paint, _panes(rows, (98, 192, (0, 1, 2), True), (20, 84, (2, 3), True), (-54, 8, (2, 3), True), (-108, -64, (2,), True))))
    for s in (1, -1):
        q = lambda a: a if s > 0 else 360 - a
        for z0, z1 in ((14, 91), (-59, 14)):
            t.add(pod.seam([(z1, q(34)), (z1, q(136))], r=.9), pod.seam([(z0, q(34)), (z0, q(136))], r=.9) if z0 != 14 else [], pod.seam([(z1, q(136)), (z0, q(136))], r=.9), pod.seam([(z1, q(34)), (z0, q(34))], r=.9))
            x, y, _ = pod.point(z0 + 10, 101)
            t.add(m.box(*sorted((s * (x - 1), s * (x + 3))), y - 2, y + 2, z0 + 5, z0 + 18, "black", bevel=.8))
            for a in (60, 122):
                x, y, _ = pod.point(z1, a)
                t.add(m.box(*sorted((s * (x - 1.4), s * (x + 1.8))), y - 4, y + 4, z1 - 3, z1 + 3, "steel"))
    # inside
    t.add(m.box(-60, 60, 78, 90, -50, 120, "interior"), side([(112, 88), (150, 88), (150, 112), (132, 130), (112, 128)], -22, 22, "charcoal", bevel=2))
    for x in (-32, 32):
        t.add(m.move(seat(0, 0, 0, 20, 62), x, 89, 44), m.path_tube([(x, 89, 92), (x, 112, 82), (x, 124, 78)], 1.6, "black", sides=4), m.box(x - 4, x + 4, 122, 130, 75, 80, "black", bevel=1))
    for x in (-44, 0, 44):
        t.add(m.move(seat(0, 0, 0, 18, 58), x, 89, -36))
    # engine house on the roof, mast and rotor, boom
    f = Flesh()
    f.tube([(0, 206, 56), (0, 218, 4), (0, 206, -88), (0, 190, -130)], [(22, 14), (33, 22), (28, 24), (20, 20)], 8).tube([(0, 172, -96), (0, 182, -240), (0, 196, -478)], [(27, 28), (17, 18), (9, 10)], 14)
    t.add(f.skin("orange", [("sign_white", lambda x, y, z: np.minimum(-196 - z, z + 226))], cell=6, faces=1100), pair(m.tube((20, 212, -96), (28, 214, -134), 7, "charcoal", segments=10)), pair(m.box(29, 35, 210, 226, -34, 22, "charcoal", bevel=2)))
    t.add(m.tube((0, 230, -4), (0, 272, -4), 7, "charcoal", segments=10), m.lathe([(0, 262), (18, 262), (18, 268), (12, 278), (0, 281)], 14, "steel", at=(0, 0, -4), exact=True))
    for i in range(3):
        blade = m.box(12, 500, 269, 272, -13, 13, "charcoal") + m.box(440, 488, 268.2, 272.8, -13.8, 13.8, "yellow") + m.box(8, 52, 267, 274, -6, 6, "steel", bevel=1)
        t.add(m.move(m.rotate(blade, "y", 40 + 120 * i), 0, 0, -4))
    t.add(tube([(0, 188, -440), (0, 246, -474), (0, 286, -500)], [(4.4, 32), (3.6, 26), (2.4, 14)], "orange", 14, 3, helper=(0, 0, 1)), tube([(0, 192, -404), (0, 164, -436), (0, 146, -452)], [(4, 22), (3, 16), (2, 9)], "orange", 12, 3, helper=(0, 0, 1)), tube([(-70, 192, -400), (0, 192, -394), (70, 192, -400)], [(12, 2), (20, 3.4), (12, 2)], "sign_white", 12, 3, helper=(0, 1, 0)), m.tube((-2, 220, -470), (22, 220, -470), 5, "steel", segments=9))
    for i in range(2):
        t.add(m.move(m.rotate(m.box(-1.2, 1.2, 0, 70, -7, 7, "charcoal", bevel=.5) + m.box(-1.8, 1.8, 54, 66, -7.6, 7.6, "yellow"), "x", 30 + 180 * i), 19, 220, -470))
    for s in (1, -1):
        t.add(tube([(s * 94, 26, 204), (s * 94, 9, 180), (s * 94, 6, 120), (s * 94, 6, -130)], [5, 5, 5, 5], "charcoal", 10, 3))
        for z in (86, -46):
            t.add(m.path_tube([(s * 34, 80, z), (s * 74, 46, z), (s * 94, 7, z)], 4, "charcoal", sides=8))
        t.add(m.box(*sorted((s * 74, s * 104)), 38, 42, 30, 70, "charcoal", bevel=1), m.tube((s * 76, 40, 50), (s * 50, 80, 50), 2.4, "charcoal", segments=6))
    t.add(m.blob((0, 66, 150), (10, 8, 10), "lamp_white", smooth=True), m.blob((0, 290, -502), (4, 5, 5), "lamp_red", smooth=True))
    return metres(t)


THINGS = {
    "veh_truck_box_a": box_truck, "veh_truck_tipper_a": tipper, "veh_truck_mixer_a": mixer_truck, "veh_truck_refuse_a": refuse_truck, "veh_fire_engine_a": fire_engine, "veh_ambulance_a": ambulance,
    "veh_van_panel_a": panel_van, "veh_food_truck_a": food_truck, "veh_digger_loader_a": digger,
    "veh_forklift_a": forklift, "veh_caravan_a": caravan, "veh_scooter_a": scooter, "veh_quad_bike_a": quad, "veh_boat_rowing_a": rowing_boat,
    "veh_boat_trailer_a": ski_boat, "veh_boat_fishing_a": trawler, "veh_train_engine_a": locomotive, "veh_train_coach_a": train_coach,
    "veh_plane_small_a": plane, "veh_helicopter_a": helicopter,
}
