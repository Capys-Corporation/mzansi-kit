"""More ways to get about, in centimetres. No maker's lines or names; the donkey for the cart is `animal_donkey_a`."""
import math

from kit import mesh as m
from things.common import cm, metres
from things.cycle import bag
from things.sport import _hoop


def _rim(x, z, r, tyre=2.0, spokes=10, rim_sw="steel", y=None):
    """A spoked wheel that rolls along z."""
    y = r if y is None else y
    n = 20
    ring = [(x, y + (r - tyre) * math.sin(math.tau * i / n), z + (r - tyre) * math.cos(math.tau * i / n)) for i in range(n)]
    out = _hoop(ring, tyre, "rubber", 6)
    out += m.tube((x - 3.4, y, z), (x + 3.4, y, z), 2.2, rim_sw, segments=8)
    for i in range(spokes):
        a = math.tau * i / spokes
        out += m.tube((x + (1.6 if i % 2 else -1.6), y, z), (x, y + (r - tyre * 1.6) * math.sin(a), z + (r - tyre * 1.6) * math.cos(a)), .35, rim_sw, segments=3)
    return out


def bicycle():
    t = cm("veh_bicycle_a", 55, .3)
    R = 33
    for node, z in (("wheel_front", 52), ("wheel_rear", -52)):
        t.part(node, (0, R, z), _rim(0, z, R))
    red = "blue"
    bottom, seat, head, headlow = (0, 28, -8), (0, 74, -24), (0, 82, 34), (0, 70, 38)
    for a, b, r in ((bottom, seat, 1.7), (seat, head, 1.6), (bottom, headlow, 1.9), (head, headlow, 2.2)):
        t.add(m.tube(a, b, r, red, segments=7))
    for s in (-1, 1):
        t.add(m.tube((s * 1.4, 28, -8), (s * 4.6, R, -52), 1.0, red, segments=5), m.tube((s * 1.2, 72, -23), (s * 4.6, R, -52), .9, red, segments=5))
        t.add(m.path_tube([(s * 1.6, 70, 38), (s * 4.6, 64, 41), (s * 4.6, R, 52)], 1.2, red, sides=5, up=(1, 0, 0)))
        t.add(m.tube((s * 4, 28 - s * 8, -8 + s * 14), (s * 4, 28, -8), 1.1, "steel", segments=5), m.box(min(s * 5, s * 14), max(s * 5, s * 14), 28 - s * 8 - 1.2, 28 - s * 8 + 1.2, -8 + s * 14 - 4, -8 + s * 14 + 4, "black"))
        t.add(m.path_tube([(0, 96, 31), (s * 14, 98, 32), (s * 27, 97, 22)], 1.1, "steel", sides=6), m.tube((s * 27, 97, 23), (s * 29, 96.4, 11), 1.9, "black", segments=7))
    t.add(m.tube((0, 82, 34), (0, 96, 31), 1.2, "steel", segments=6), m.tube((0, 72, -23.6), (0, 86, -28), 1.3, "steel", segments=6))
    t.add(m.move(m.prism([(-3.5, 16), (3.5, 16), (9, -10), (6, -15), (-6, -15), (-9, -10)], 86, 91, "black", axis="y", bevel=1.4), 0, 0, -27))
    t.add(m.tube((-5, 28, -8), (7, 28, -8), 1.3, "steel", segments=6), m.tube((5, 28, -8), (6.2, 28, -8), 8.4, "charcoal", segments=14))                                    # chain wheel and guard
    t.add(m.prism([(0, 31), (-5, 36.4), (-11, 37.6), (-56, 37), (-57, 35.4), (-11, 35.8), (-6, 34.6), (-1.4, 30)], 5.4, 7.0, red, axis="x"), m.tube((2, 35, -30), (6, 36.4, -30), .7, "steel", segments=5))
    t.add(m.box(-9, 9, 68, 70, -83, -33, "charcoal"))                                                       # a carrier with a crate
    for s in (-1, 1):
        t.add(m.tube((s * 7, 69, -76), (s * 5, R, -53), .8, "charcoal", segments=5))
    t.add(m.box(-14, 14, 69.8, 72, -80, -46, "red"))
    for x0, x1, z0, z1 in ((-14, 14, -80, -78), (-14, 14, -48, -46), (-14, -12, -78.4, -47.6), (12, 14, -78.4, -47.6)):
        for y0, y1 in ((71.6, 78), (80.4, 90)):
            t.add(m.box(x0, x1, y0, y1, z0, z1, "red"))
    for x in (-12.6, 12.6):
        for z in (-78.6, -63, -47.4):
            t.add(m.box(x - 1, x + 1, 71, 89, z - 1, z + 1, "red"))
    t.add(m.blob((0, 92, 36), (3.6, 3.6, 3.6), "lamp_white", subdiv=1, smooth=True), m.box(-3.4, 3.4, 62.6, 68.6, -85.4, -81.6, "lamp_red", bevel=.8))
    return metres(t)


def cart():
    t = cm("veh_cart_donkey_a", 50, .5)
    for s, node in ((1, "wheel_left"), (-1, "wheel_right")):
        t.part(node, (s * 74, 34, -40), m.tube((s * 74 - 9, 34, -40), (s * 74 + 9, 34, -40), 34, "rubber", segments=16) + m.tube((s * 74 - 11.4, 34, -40), (s * 74 + 11.4, 34, -40), 19, "sign_white", segments=12) + m.tube((s * 74 - 14, 34, -40), (s * 74 + 14, 34, -40), 5, "charcoal", segments=8))
    t.add(m.tube((-74, 34, -40), (74, 34, -40), 3.6, "charcoal", segments=6), m.box(-60, 60, 62, 68, -110, 40, "wood"))
    for x in (-44, 44):
        t.add(m.box(x - 7, x + 7, 34, 56, -48, -32, "charcoal"), m.box(x - 4, x + 4, 56, 62, -106, 36, "wood_dark"))
    for s in (-1, 1):                                         # sides of three planks
        for i, y in enumerate((70, 84, 98)):
            t.add(m.box(min(s * 57, s * 60.5), max(s * 57, s * 60.5), y, y + 11, -109, 39, ("tank_green", "yellow", "tank_green")[i]))
        for z in (-100, -36, 28):
            t.add(m.box(min(s * 59.4, s * 63.4), max(s * 59.4, s * 63.4), 62, 111, z - 3, z + 3, "wood_dark"))
        t.add(m.path_tube([(s * 40, 58, 30), (s * 34, 66, 90), (s * 30, 74, 190)], 3.2, "wood_dark", sides=6), m.tube((s * 30.4, 73.4, 180), (s * 30, 74.2, 191.6), 3.8, "charcoal", segments=9), _hoop([(s * 34.6 + s * 2.4 * math.cos(math.tau * i / 10), 73 + 2.4 * math.sin(math.tau * i / 10), 176) for i in range(10)], .7, "steel"))
    for y in (70, 84, 98):
        t.add(m.box(-57, 57, y, y + 11, -109, -105.6, "tank_green" if y != 84 else "yellow"))
    t.add(m.box(-58, 58, 88, 92, 8, 34, "wood"), m.box(-38, 38, 62.4, 66, 62, 74, "wood"), m.box(-57, 57, 67, 82, 34, 38.6, "tank_green"))
    for x, z, r, d, h, sw, y in ((-28, -86, 24, 15, 40, "sign_white", 67.6), (25, -84, 23, 15, 36, "thatch", 67.6), (-26, -48, 24, 16, 38, "thatch", 67.6), (25, -46, 24, 17, 20, "sign_white", 67.6), (24, -47, 23, 16, 19, "sign_white", 86)):       # full sacks, two of them lying on each other
        lying = h < 25
        levels = [(0, r * .84, d * .74), (h * .1, r * .95, d * .93), (h * .32, r, d), (h * .62, r * .98, d * .98), (h * .84, r * .9, d * .84), (h * .95, r * .78, d * .52), (h, r * .72, d * .2 if not lying else d * .4)]
        t.add(bag(levels, (x, y, z), sw, 16, 3.2, .03, 4))
        if not lying:                                             # the sewn top
            t.add(m.box(x - r * .74, x + r * .74, y + h - 1.4, y + h + 3.4, z - 1.2, z + 1.2, sw, tone=-.08))
    return metres(t)


def tuktuk():
    t = cm("veh_tuktuk_a", 50, .5)
    for node, x, z in (("wheel_front", 0, 92), ("wheel_rear_left", 54, -66), ("wheel_rear_right", -54, -66)):
        w = m.tube((x - 6, 23, z), (x + 6, 23, z), 23, "rubber", segments=14) + m.tube((x - 8.2, 23, z), (x + 8.2, 23, z), 12, "steel", segments=10)
        t.part(node, (x, 23, z), w)
    t.add(m.prism([(-104, 30), (40, 30), (70, 34), (86, 58), (88, 92), (78, 96), (66, 60), (40, 44), (-20, 44), (-20, 86), (-104, 86)], -44, 44, "lime", axis="x", bevel=3))
    for s in (-1, 1):
        t.add(m.prism([(-96, 30), (-90, 50), (-66, 58), (-42, 50), (-36, 30)], min(s * 44, s * 57.5), max(s * 44, s * 57.5), "lime", axis="x", bevel=2))
        t.add(m.path_tube([(s * 40, 92, 82), (s * 42, 150, 62), (s * 42, 172, 48)], 2.4, "charcoal", sides=6, up=(1, 0, 0)), m.tube((s * 43, 84, -22), (s * 43, 172, -22), 2.0, "charcoal", segments=6), m.tube((s * 43, 84, -98), (s * 43, 170, -96), 2.4, "charcoal", segments=6))
        t.add(m.lathe([(0, 0), (6, 0), (6, 4), (0, 5)], 10, "lamp_white", at=(s * 24, 74, 86), axis="z"), m.tube((s * 42, 128, 72), (s * 58, 130, 72), 1, "black", segments=4), m.box(s * 60 - 6, s * 60 + 6, 124, 136, 70, 73, "black"))
        t.add(m.box(s * 34 - 6, s * 34 + 6, 62, 74, -107, -103, "lamp_red"))
    t.add(_screen())
    roof = [(-108, 168), (-104, 176), (-40, 184), (30, 184), (62, 174), (64, 168)]
    t.add(m.prism(roof, -48, 48, "yellow", axis="x", bevel=2.5))
    t.add(m.box(-38, 38, 86, 98, -62, -24, "charcoal", bevel=3), m.box(-38, 38, 88, 138, -75, -60, "charcoal", bevel=3))
    # the back: a canvas wall with a clear window, louvres over the engine, a bumper
    t.add(m.box(-42, 42, 84, 122, -101, -97.6, "yellow"), m.box(-42, 42, 154, 172, -101, -97.6, "yellow"), m.box(-34, 34, 121, 155, -100, -98.8, "glass", mat="glass"))
    for s in (-1, 1):
        t.add(m.box(min(s * 33, s * 43), max(s * 33, s * 43), 120, 156, -101, -97.6, "yellow"))
    for i in range(4):
        t.add(m.box(-24, 24, 59 + 6 * i, 62 + 6 * i, -106.4, -102, "charcoal"))
    t.add(m.box(-50, 50, 30, 40, -109, -100, "charcoal", bevel=2), m.tube((-28, 33, -100), (-28, 33, -112), 2.6, "steel", segments=8))
    t.add(m.box(-18, 18, 60, 72, 4, 34, "charcoal", bevel=3), m.box(-16, 16, 44, 61, 6, 32, "black"), m.box(-16, 16, 62, 100, -1, 8, "charcoal", bevel=2))
    t.add(m.path_tube([(0, 60, 74), (0, 104, 60)], 2.2, "steering", sides=6), m.path_tube([(-26, 106, 54), (-10, 105, 60), (10, 105, 60), (26, 106, 54)], 1.6, "steering", sides=6))
    t.add(m.box(-15, 15, 44, 54, -107.4, -103, "sign_white"), m.lathe([(0, 0), (17, 0), (18, 12), (0, 14)], 12, "lime", at=(0, 40, 92)))
    return metres(t)


def _screen():
    pane = m.prism([(-38, 0), (38, 0), (37, 62), (-37, 62)], -.6, .6, "glass", mat="glass")
    return m.move(m.rotate(pane, "x", -20), 0, 96, 80.5)


def tractor():
    t = cm("veh_tractor_a", 50, .6)
    for s, a, b in ((1, "wheel_rear_left", "wheel_front_left"), (-1, "wheel_rear_right", "wheel_front_right")):
        big = m.tube((s * 78 - 19, 76, -82), (s * 78 + 19, 76, -82), 70, "rubber", segments=18)
        big += m.lathe([(0, -21.4), (38, -21.4), (42, -18), (42, 18), (38, 21.4), (0, 21.4)], 14, "yellow", axis="x", at=(s * 78, 76, -82)) + m.tube((s * 78 - 24.5, 76, -82), (s * 78 + 24.5, 76, -82), 11, "steel", segments=8)
        for i in range(18):                                   # bars of the tread
            q = math.tau * i / 18
            bar = m.box(-18, 18, 68, 76, -4, 4, "rubber")
            big += m.move(m.rotate(m.rotate(bar, "y", 22 if i % 2 else -22), "x", math.degrees(q)), s * 78, 76, -82)
        t.part(a, (s * 78, 76, -82), big)
        t.part(b, (s * 62, 38, 92), m.tube((s * 62 - 10, 38, 92), (s * 62 + 10, 38, 92), 38, "rubber", segments=16) + m.tube((s * 62 - 12.4, 38, 92), (s * 62 + 12.4, 38, 92), 21, "yellow", segments=12) + m.tube((s * 62 - 15, 38, 92), (s * 62 + 15, 38, 92), 6, "steel", segments=8))
        guard = [(-82 + 82 * math.cos(math.radians(q)), 76 + 82 * math.sin(math.radians(q))) for q in (18, 45, 70, 95, 120, 145)]
        inner = [(-82 + 78 * math.cos(math.radians(q)), 76 + 78 * math.sin(math.radians(q))) for q in (145, 120, 95, 70, 45, 18)]
        t.add(m.prism(guard + inner, min(s * 46, s * 98), max(s * 46, s * 98), "red", axis="x"))
        t.add(m.prism([(-82, 76)] + guard, min(s * 46, s * 49), max(s * 46, s * 49), "red", axis="x"))
    t.add(m.box(-24, 24, 62, 100, -10, 122, "charcoal", bevel=3), m.box(-28, 28, 98, 142, 2, 126, "red", bevel=6), m.box(-34, 34, 58, 96, -110, -8, "charcoal", bevel=4))
    t.add(m.box(-22, 22, 66, 134, 124.6, 129.4, "black", bevel=1.5))
    for i in range(5):
        t.add(m.box(-19, 19, 74 + 10 * i, 77.6 + 10 * i, 128, 131.6, "steel"))
    for s in (-1, 1):
        t.add(m.lathe([(0, 0), (6.4, 0), (6.4, 4), (0, 5)], 10, "lamp_white", at=(s * 15, 126, 129), axis="z"))
        t.add(m.prism([(24, 108), (108, 108), (108, 120), (24, 120)], min(s * 27, s * 30.2), max(s * 27, s * 30.2), "sign_white", axis="x"))
        t.add(m.tube((s * 26, 40, 92), (s * 54, 38, 92), 4.4, "charcoal", segments=6))
    t.add(m.box(-28, 28, 34, 64, 84, 100, "charcoal", bevel=3))
    t.add(m.tube((14, 140, 84), (14, 196, 84), 3.4, "charcoal", segments=8), m.tube((14, 196, 84), (14, 204, 80), 3.4, "charcoal", segments=8))
    t.add(m.box(-26, 26, 104, 114, -92, -48, "black", bevel=3), m.box(-26, 26, 107, 148, -100, -88, "black", bevel=3), m.box(-14, 14, 94, 105, -84, -56, "charcoal"))
    t.add(m.tube((0, 121, 8), (0, 152, -26), 2.2, "steering", segments=6))
    wheel = [(21 * math.sin(math.tau * i / 14), 0, 21 * math.cos(math.tau * i / 14)) for i in range(14)]
    w = _hoop(wheel, 1.7, "steering")
    for i in range(3):
        a = math.tau * i / 3
        w += m.tube((0, 0, 0), (20 * math.sin(a), 0, 20 * math.cos(a)), 1.2, "steering", segments=5)
    t.add(m.move(m.rotate(w, "x", -42), 0, 152, -26))
    for x in (-42, 42):                                       # a bar that protects the driver, with a small roof
        t.add(m.path_tube([(x, 90, -112), (x, 236, -108)], 3.2, "charcoal", sides=6, up=(1, 0, 0)), m.tube((x, 236, -108), (x, 236, -20), 2.6, "charcoal", segments=6))
    t.add(m.tube((-42, 236, -108), (42, 236, -108), 3.2, "charcoal", segments=6), m.box(-54, 54, 238, 244, -118, -6, "red", bevel=2))
    t.add(m.box(-6, 6, 50, 62, -132, -106, "steel", bevel=1), m.box(-13, 13, 74, 84, -114.4, -109, "sign_white"))
    for s in (-1, 1):
        t.add(m.box(s * 34 - 5, s * 34 + 5, 84, 92, -114.4, -108, "lamp_red"))
    return metres(t)


def wheelchair():
    """A wheelchair with its seat at 45 cm: every grown person sits in it with the movement `sit`."""
    t = cm("gear_wheelchair_a", 55, .3)
    for s, a, b in ((1, "wheel_left", "caster_left"), (-1, "wheel_right", "caster_right")):
        w = _rim(s * 29, -12, 30, tyre=1.7, spokes=12)
        ring = [(s * 33.4, 30 + 25 * math.sin(math.tau * i / 18), -12 + 25 * math.cos(math.tau * i / 18)) for i in range(18)]
        w += _hoop(ring, .8, "steel", 5)
        for i in range(3):
            q = math.tau * i / 3
            w += m.tube((s * 29.6, 30 + 27.6 * math.sin(q), -12 + 27.6 * math.cos(q)), (s * 33.4, 30 + 25 * math.sin(q), -12 + 25 * math.cos(q)), .6, "steel", segments=4)
        t.part(a, (s * 29, 30, -12), w)
        t.part(b, (s * 22, 9, 28), m.tube((s * 22 - 1.8, 9, 28), (s * 22 + 1.8, 9, 28), 9, "rubber", segments=12) + m.tube((s * 22 - 3.9, 9, 28), (s * 22 + 3.9, 9, 28), 4.6, "steel", segments=8))
        x = s * 22
        t.add(m.path_tube([(x, 92, -34), (x, 88, -26), (x, 42, -21), (x, 30, -14)], 1.5, "blue", sides=6, up=(1, 0, 0)), m.tube((x, 91.6, -33), (x, 93, -45), 2.0, "black", segments=7))
        t.add(m.path_tube([(x, 41, -22), (x, 41, 22), (x, 34, 30), (x, 15, 36)], 1.5, "blue", sides=6, up=(1, 0, 0)), m.tube((x, 38, 25), (x, 17, 27), 1.7, "blue", segments=6))
        t.add(m.path_tube([(x, 41, 14), (x, 62, 14), (x, 65, 10), (x, 65, -23)], 1.3, "blue", sides=6, up=(1, 0, 0)), m.box(x - 3.6, x + 3.6, 66.1, 69.7, -20, 12, "black", bevel=1))
        t.add(m.box(min(x * .98, x - s * 16), max(x * .98, x - s * 16), 12, 14.4, 32, 48, "charcoal"))
    for s in (-1, 1):
        t.add(m.tube((s * 21.6, 20.4, -8 + s * 1.3), (-s * 21.6, 40.6, -8 + s * 1.3), 1.2, "steel", segments=5))
        t.add(m.path_tube([(s * 22, 20, 27), (s * 22, 20, -9), (s * 22, 31, -14.5)], 1.3, "blue", sides=6, up=(1, 0, 0)))
    t.add(m.tube((-28, 30, -12), (28, 30, -12), 1.5, "steel", segments=6))
    t.add(m.box(-22, 22, 41.8, 45, -20, 21, "black", bevel=.8), m.move(m.rotate(m.box(-22, 22, 0, 38, -1.8, 1.8, "black", bevel=.7), "x", -7), 0, 47, -21))
    return metres(t)


THINGS = {"veh_bicycle_a": bicycle, "veh_cart_donkey_a": cart, "veh_tuktuk_a": tuktuk, "veh_tractor_a": tractor, "gear_wheelchair_a": wheelchair}
