"""The communal tap, the prepaid meter, the bench and bin, the guard hut, the speed hump, and for the farm and the
roof the wind pump and the solar geyser."""
import math

from kit import mesh as m
from things.common import on_side, window


def _plate(corners, off, sw, tone=0.0):
    """A thin four-cornered sheet: corners in order, pushed out by the vector `off`."""
    part = m.new_part()
    back = [m.add(p, off) for p in corners]
    faces = [m.Face(corners, sw, tone, "main", False, part), m.Face(back[::-1], sw, tone, "main", False, part)]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(m.Face([corners[j], corners[i], back[i], back[j]], sw, tone, "main", False, part))
    return m.outward(faces)


def _hoop(cx, cy, z, r, n, thick, sw):
    """A closed ring standing upright, facing the viewer: one solid without a seam."""
    part = m.new_part()
    turns = [2 * math.pi * i / n for i in range(n)]
    ring = [[(cx + q * math.cos(a), cy + q * math.sin(a), d) for q, d in
             ((r + thick, z - thick), (r + thick, z + thick), (r - thick, z))] for a in turns]
    faces = []
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        for k in range(3):
            j = (k + 1) % 3
            faces.append(m.Face([a[k], b[k], b[j], a[j]], sw, 0.0, "main", False, part))
    return m.outward(faces)


# ---------------------------------------------------------------- the farm wind pump
def windpump():
    """A many-bladed wheel on a steel lattice tower, a plain tail behind it and the pump rod down the middle. The
    wheel is a loose part on its hub, so it can turn. The tail is blank: no maker's name."""
    t = m.Thing("yard_windpump_steel_a", smooth_angle=30, ao_reach=0.25, ao_strength=0.20)
    top, wide, narrow = 8.72, 0.95, 0.13

    def corner(i, y):
        r = wide + (narrow - wide) * y / top
        sx, sz = ((1, 1), (-1, 1), (-1, -1), (1, -1))[i % 4]
        return (sx * r, y, sz * r)

    levels = (0.0, 2.35, 4.45, 6.30, 7.85)
    for i in range(4):
        t.add(m.tube(corner(i, 0.0), corner(i, top), 0.040, "galv", segments=4, phase=45, smooth=False))
        x, _, z = corner(i, 0.0)
        t.add(m.box(x - 0.16, x + 0.16, 0.0, 0.14, z - 0.16, z + 0.16, "concrete"))
        for a, b in zip(levels, levels[1:]):
            t.add(m.bar(corner(i, b), corner(i + 1, b), 0.024, "galv"))
            t.add(m.bar(corner(i, a + 0.12), corner(i + 1, b), 0.016, "galv"))
            t.add(m.bar(corner(i + 1, a + 0.12), corner(i, b), 0.016, "galv"))
    # the small platform for the person who greases it, and a ladder up one leg face
    t.add(m.box(-0.42, 0.42, 7.86, 7.91, -0.42, 0.42, "wood_dark"))
    for k in range(12):
        y = 0.45 + k * 0.60
        z = wide + (narrow - wide) * y / top
        t.add(m.bar((-0.19, y, -z - 0.03), (0.19, y, -z - 0.03), 0.014, "galv"))
    for x in (-0.19, 0.19):
        t.add(m.bar((x, 0.10, -wide - 0.02), (x, 7.86, -0.255), 0.018, "galv"))
    # pump rod, pipe and outlet
    t.add(m.tube((0, 0.0, 0), (0, 0.95, 0), 0.060, "tank_green", segments=6))
    t.add(m.tube((0, 0.90, 0), (0, 8.90, 0), 0.018, "galv_dark", segments=4))
    t.add(m.tube((0.0, 0.70, 0.0), (0.62, 0.70, 0.0), 0.035, "tank_green", segments=5))
    t.add(m.tube((0.60, 0.72, 0.0), (0.60, 0.46, 0.0), 0.035, "tank_green", segments=5))

    # the gear box and the tail
    hub_y, hub_z = 8.98, 0.46
    t.add(m.box(-0.13, 0.13, 8.70, 9.16, -0.20, 0.26, "tank_green", bevel=0.035))
    t.add(m.tube((0, hub_y, 0.20), (0, hub_y, hub_z), 0.045, "galv_dark", segments=6))
    for y0, y1 in ((8.90, 8.80), (9.06, 9.18)):
        t.add(m.bar((0, y0, -0.18), (0, y1, -1.42), 0.024, "galv"))
    tail = [(-1.42, 8.72), (-2.42, 8.52), (-2.50, 9.46), (-1.42, 9.26)]
    band = [(-2.13, 8.60), (-2.24, 8.60), (-2.30, 9.39), (-2.18, 9.39)]
    side = dict(regions=[("teal", [band])])
    t.add(m.prism(tail, -0.012, 0.012, "sign_white", axis="x", paint_lo=side, paint_hi=side))

    wheel = _hoop(0, hub_y, hub_z, 0.50, 18, 0.018, "galv_dark") + _hoop(0, hub_y, hub_z, 1.16, 18, 0.018, "galv_dark")
    for k in range(18):
        a = 2 * math.pi * (k + 0.5) / 18
        out, along = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)

        def at(r, side, depth):
            return (out[0] * r + along[0] * side, hub_y + out[1] * r + along[1] * side, hub_z + depth)

        # each blade leans into the wind: one long edge in front, the other behind
        blade = [at(0.42, -0.062, 0.045), at(1.32, -0.165, 0.085), at(1.32, 0.165, -0.055), at(0.42, 0.062, -0.030)]
        wheel += _plate(blade, (0.0, 0.0, -0.012), "galv", tone=0.05 if k % 2 else -0.05)
    for k in range(6):
        a = math.pi * k / 3
        wheel += m.bar((0, hub_y, hub_z), (1.16 * math.cos(a), hub_y + 1.16 * math.sin(a), hub_z), 0.020, "galv_dark")
    wheel += m.lathe([(0.0, -0.07), (0.13, -0.07), (0.13, 0.05), (0.07, 0.12), (0.0, 0.13)], 8, "red",
                     at=(0, hub_y, hub_z), axis="z")
    t.part("wheel", (0, hub_y, hub_z), wheel)
    return t.settle()


# ---------------------------------------------------------------- the solar geyser
def geyser():
    """A flat collector with its water tank along the top, on a frame that leans it at 18 degrees. A copper pipe takes
    cold water from the tank down to the foot of the panel, another brings the hot water back up.
    It stands as it is on a flat roof; on a pitched one, tip the whole thing with the roof."""
    t = m.Thing("yard_geyser_solar_a", smooth_angle=45, ao_reach=0.3, ao_strength=0.28)

    def tip(faces):
        return m.move(m.rotate(faces, "x", 18, about=(0, 0, 0)), 0.0, 0.32, 0.0)

    def lean(p):
        c, s = math.cos(math.radians(18)), math.sin(math.radians(18))
        return (p[0], p[1] * c - p[2] * s + 0.32, p[1] * s + p[2] * c)

    panel = m.box(-0.62, 0.62, 0.0, 0.09, -0.88, 0.92, "galv", bevel=0.012)
    rows = [("blue", [m.rect(-0.55 + 0.157 * i, -0.80, -0.53 + 0.157 * i, 0.84)]) for i in range(1, 7)]
    # the dark glass, one flat face with the pipes showing through
    face = m.prism(m.rect(-0.56, -0.82, 0.56, 0.86), 0.05, 0.112, "navy", axis="y", paint_hi=dict(regions=rows))
    t.add(tip(panel + face))
    # the tank along the top edge with its two dished ends
    y, z, r = 0.70, -0.86, 0.235
    body = [(0.0, -0.86), (0.10, -0.85), (0.18, -0.825), (0.225, -0.78), (r, -0.74), (r, 0.74), (0.225, 0.78),
            (0.18, 0.825), (0.10, 0.85), (0.0, 0.86)]
    t.add(m.lathe(body, 28, "sign_white", at=(0, y, z), axis="x"))
    for x in (-0.50, 0.50):
        t.add(m.box(x - 0.024, x + 0.024, 0.0, 0.50, z - 0.024, z + 0.024, "galv_dark"))
        t.add(m.box(x - 0.024, x + 0.024, 0.0, 0.12, 0.776, 0.824, "galv_dark"))
        t.add(m.box(x - 0.035, x + 0.035, 0.0, 0.05, -0.92, 0.86, "galv_dark"))
        t.add(m.tube((x, 0.03, -0.30), (x, 0.47, z), 0.018, "galv_dark", segments=6))
        t.add(m.lathe([(r - 0.006, -0.04), (r + 0.021, -0.04), (r + 0.021, 0.04), (r - 0.006, 0.04)], 28, "galv_dark",
                      at=(x, y, z), axis="x"))
    # copper: out of the tank, along the side of the panel, into it; lagged where it is hot
    cold = [(0.67, 0.60, -0.70), (0.67, 0.60, -0.56), lean((0.67, 0.045, -0.40)), lean((0.67, 0.045, 0.74)), lean((0.60, 0.045, 0.80))]
    hot = [(-0.67, 0.72, -0.68), (-0.67, 0.70, -0.52), lean((-0.67, 0.045, -0.36)), lean((-0.60, 0.045, -0.30))]
    t.add(m.path_tube(cold, 0.021, "brick_light", sides=8), m.path_tube(hot, 0.021, "brick_light", sides=8))
    for x, y0, z0 in ((0.67, 0.60, -0.645), (-0.67, 0.72, -0.63)):
        t.add(m.tube((x, y0, z0 - 0.05), (x, y0 - 0.002, z0 + 0.03), 0.036, "ochre", segments=8))
    # the end with the element's cover, and the safety valve underneath
    t.add(m.lathe([(0.0, 0.83), (0.085, 0.83), (0.085, 0.868), (0.07, 0.876), (0.0, 0.876)], 14, "charcoal", at=(0, y, z), axis="x"))
    t.add(m.tube((-0.74, 0.55, z), (-0.74, 0.40, z), 0.018, "brick_light", segments=8), m.tube((-0.74, 0.43, z), (-0.74, 0.37, z), 0.032, "ochre", segments=8))
    return t.settle()


# ---------------------------------------------------------------- electricity and water
def meter():
    """The keypad unit you punch the token into: a small screen, twelve keys and a light, on its backing board with
    the pipe going up."""
    t = m.Thing("street_meter_prepaid_a", smooth_angle=45, ao_reach=0.08, ao_strength=0.24)
    t.add(m.box(-0.15, 0.15, 0.0, 0.42, 0.0, 0.026, "wood", bevel=0.006))
    t.add(m.tube((0, 0.36, 0.040), (0, 0.62, 0.040), 0.016, "sign_white", segments=6))
    t.add(m.box(-0.098, 0.098, 0.045, 0.375, 0.02, 0.050, "sign_white", bevel=0.012))
    keys = [("lime", [m.rect(-0.062, 0.275, 0.062, 0.335)])]
    for i, x in enumerate((-0.045, -0.018, 0.009, 0.036)):          # four dark figures, as bars
        keys.append(("charcoal", [m.rect(x, 0.288, x + 0.012, 0.322)]))
    for row in range(4):
        for col in range(3):
            x, y = -0.050 + col * 0.050, 0.090 + row * 0.042
            sw = "sign_red" if (row, col) == (0, 0) else ("tank_rib" if (row, col) == (0, 2) else "sign_white")
            keys.append((sw, [m.rect(x - 0.018, y - 0.014, x + 0.018, y + 0.014)]))
    t.add(m.prism(m.rect(-0.078, 0.062, 0.078, 0.355), 0.045, 0.074, "charcoal", axis="z",
                  paint_hi=dict(regions=keys)))
    return t.settle()


def standpipe():
    """The shared tap: a concrete slab with a kerb and a drain, the pipe in its concrete post, and a yellow
    twenty-litre can filling under it."""
    t = m.Thing("street_standpipe_tap_a", smooth_angle=45, ao_reach=0.25, ao_strength=0.30)
    t.add(m.prism([(-0.60, -0.66), (0.60, -0.66), (0.60, 0.62), (-0.60, 0.62)], 0.0, 0.09, "concrete", axis="y",
                  paint_hi=dict(regions=[("concrete_dark", [m.rect(-0.52, -0.40, 0.52, 0.54)])])))
    t.add(m.prism([(-0.13, 0.05), (0.13, 0.05), (0.09, 0.96), (-0.09, 0.96)], -0.44, -0.20, "concrete", axis="z",
                  bevel=0.02))
    t.add(m.tube((0, 0.90, -0.32), (0, 1.13, -0.32), 0.026, "galv", segments=6))
    t.add(m.tube((0, 1.105, -0.33), (0, 1.105, -0.06), 0.026, "galv", segments=6))
    t.add(m.tube((0, 1.12, -0.075), (0, 0.99, -0.060), 0.030, "ochre", segments=6))
    t.add(m.tube((0, 1.10, -0.0975), (0, 1.15, -0.0975), 0.013, "ochre", segments=6))
    t.add(m.box(-0.065, 0.065, 1.135, 1.160, -0.115, -0.080, "sign_red"))
    # the can: square, with a shoulder, a handle and an open neck under the tap
    can = m.box(-0.15, 0.15, 0.085, 0.50, -0.16, 0.12, "yellow", bevel=0.045)
    can += m.lathe([(0.0, 0.49), (0.040, 0.49), (0.040, 0.56), (0.028, 0.56), (0.026, 0.51), (0.0, 0.51)], 10, "yellow",
                   at=(0, 0, -0.070), colours=["yellow"] * 4 + ["black"])
    can += m.path_tube([(0.0, 0.48, 0.105), (0.0, 0.565, 0.090), (0.0, 0.565, 0.015), (0.0, 0.48, 0.0)], 0.018, "yellow",
                       sides=8, up=(1, 0, 0))
    t.add(can)
    # a bucket waiting its turn
    t.add(m.lathe([(0.0, 0.0), (0.105, 0.0), (0.145, 0.27), (0.125, 0.27), (0.095, 0.05), (0.0, 0.05)], 12, "blue",
                  at=(0.36, 0.088, 0.22)))
    return t.settle()


# ---------------------------------------------------------------- bin and bench
def bin_on_post():
    t = m.Thing("street_bin_post_a", smooth_angle=45, ao_reach=.2, ao_strength=.28)
    t.add(m.tube((0, .02, -.215), (0, 1.19, -.215), .038, "charcoal", segments=6),
          m.lathe([(0, 0), (.08, 0), (.08, .06), (.06, .08), (0, .08)], 8, "concrete", at=(0, 0, -.215)))
    for y in (.48, .93):
        t.add(m.box(-.06, .06, y, y + .055, -.235, -.17, "charcoal"),
              m.tube((0, y - .006, -.215), (0, y + .061, -.215), .05, "charcoal", segments=6, tone=.24))
    # Rolled rim and a deep, dark liner. Leave a bay for the mounting post.
    green = "tank_green"
    t.add(m.lathe([(0, .4), (.14, .4), (.174, .435), (.19, .97), (.204, .98), (.204, 1.016),
                   (.195, 1.026), (.165, 1.026), (.144, .47), (0, .47)], 20, green, exact=True,
                  colours=[green] * 4 + ["tank_rib"] * 3 + ["black"]))
    for i in range(-5, 6):
        rib = m.prism([(.165, .46), (.185, .48), (.202, .93), (.18, .955)], -.018, .018, "tank_rib", axis="x")
        t.add(m.rotate(rib, "y", i * 30))
    for a in (45, 135, 225, 315):
        x, z = .18 * math.sin(math.radians(a)), .18 * math.cos(math.radians(a))
        t.add(m.tube((x, 1.018, z), (x, 1.18, z), .012, "charcoal", segments=4, phase=22.5))
    t.add(m.lathe([(0, 1.16), (.23, 1.16), (.23, 1.186), (.184, 1.215), (.09, 1.24), (0, 1.25)],
                  20, green, exact=True, colours=["black", "tank_rib", green]))
    return t.settle()


def bench():
    """Timber slats on two cast concrete ends."""
    t = m.Thing("street_bench_wood_a", smooth_angle=45, ao_reach=0.2, ao_strength=0.28)
    end = [(-0.26, 0.0), (-0.12, 0.0), (-0.09, 0.30), (0.13, 0.30), (0.16, 0.0), (0.29, 0.0), (0.27, 0.41),
           (-0.10, 0.38), (-0.235, 0.80), (-0.315, 0.79), (-0.22, 0.36)]
    for x in (-0.66, 0.66):
        t.add(m.prism(end, x - 0.055, x + 0.055, "concrete", axis="x", bevel=.012, smooth=False))
    for i, z in enumerate((-0.03, 0.095, 0.22)):
        slat = m.box(-0.90, 0.90, 0.0, 0.045, -0.052, 0.052, "wood", bevel=0.010, tone=0.04 if i == 1 else -0.02)
        for x in (-.66, .66):
            slat += m.tube((x, .04, 0), (x, .052, 0), .014, "charcoal", segments=6)
        t.add(m.move(m.rotate(slat, "x", -4.6), 0.0, 0.376 + (z + 0.10) * 0.03 / 0.37, z))
    lean = math.degrees(math.atan2(0.135, 0.42))
    for i, y in enumerate((0.545, 0.685, 0.80)):
        slat = m.box(-0.90, 0.90, -0.050, 0.050, 0.0, 0.040, "wood", bevel=0.010, tone=0.04 if i == 1 else -0.02)
        for x in (-.66, .66):
            slat += m.tube((x, 0, -.03), (x, 0, .047), .014, "charcoal", segments=6)
        m.rotate(slat, "x", -lean)
        t.add(m.move(slat, 0.0, y, -0.105 - (y - 0.38) * 0.135 / 0.42))
    for x in (-.72, .72):
        # Bent steel arms fixed through the back and front seat boards.
        t.add(m.path_tube([(x, .685, -.18), (x, .685, .18), (x, .62, .25), (x, .42, .25)],
                          .015, "charcoal", sides=8, up=(1, 0, 0)),
              m.box(x - .04, x + .04, .648, .722, -.085, .174, "wood", bevel=.012, tone=.08))
    return t.settle()


# ---------------------------------------------------------------- the guard hut and its boom
def guard_hut():
    """A one-person hut with windows on three sides and a boom across one lane. The boom is a loose part that
    lifts about its hinge: turn it on z."""
    t = m.Thing("street_guardhut_boom_a", smooth_angle=45, ao_reach=0.4, ao_strength=0.30)
    X0, X1, Z, H = -3.35, -1.75, 0.80, 2.42
    ox = X0
    base = lambda w: [("maroon", [m.rect(0, 0, w, 0.50)])]
    glass = lambda a, b: ("interior", [m.rect(a, 1.08, b, 2.02)])
    paint = {"front": (base(X1 - X0) + [glass(0.20, 1.40)], ()), "back": (base(X1 - X0), ()),
             "left": (base(2 * Z) + [glass(0.95 - 0.55, 0.95 + 0.35)], ()),
             "right": (base(2 * Z), ())}
    t.add(m.walls(X0, X1, 0.0, H, -Z, Z, "cream", paint=paint))
    t.add(window(X0 + 0.20, 1.08, X1 - 0.20, 2.02, Z, panes=2))
    t.add(on_side(window(-0.40, 1.08, 0.50, 2.02, 0.0, panes=2), "left", X1, -0.10))
    # the door on the far side, away from the cars
    door = m.box(-0.40, 0.40, 0.08, 2.02, -0.01, 0.045, "wood")
    door += m.box(-0.46, -0.40, 0.08, 2.08, -0.01, 0.07, "sign_white") + m.box(0.40, 0.46, 0.08, 2.08, -0.01, 0.07, "sign_white")
    door += m.box(-0.40, 0.40, 2.02, 2.08, -0.01, 0.07, "sign_white") + m.box(0.26, 0.32, 0.98, 1.06, 0.03, 0.085, "ochre")
    t.add(on_side(door, "right", X0, 0.05))
    # a flat roof with a generous shade all round, and a lamp under it
    t.add(m.box(X0 - 0.17, X1 + 0.20, H - 0.02, H + 0.13, -Z - 0.17, Z + 0.35, "galv", bevel=0.03))
    t.add(m.box(-2.68, -2.42, 2.20, 2.34, Z - 0.01, Z + 0.13, "lamp_white", bevel=0.03))
    t.add(m.box(X0 - 0.45, X1 + 0.95, 0.0, 0.10, -Z - 0.10, Z + 0.30, "concrete", bevel=0.02))

    # the boom's cabinet, the boom with its stripes and round plate, and the post it rests on
    px, py = -1.02, 0.98
    t.add(m.box(px - 0.15, px + 0.15, 0.09, 1.12, -0.16, 0.16, "yellow", bevel=0.03))
    t.add(m.box(px - 0.17, px + 0.17, 1.11, 1.16, -0.18, 0.18, "charcoal"))
    end = 3.40
    t.add(m.box(end - 0.24, end - 0.14, 0.0, 0.93, 0.18, 0.26, "charcoal"))
    t.add(m.box(end - 0.28, end - 0.10, 0.0, 0.06, 0.12, 0.32, "concrete"))
    for a, b in ((0.15, 0.185), (0.255, 0.29)):
        t.add(m.box(end - 0.24, end - 0.14, 0.92, 1.03, a, b, "charcoal"))
    boom, n = [], 9
    x0, x1 = px + 0.10, end
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        boom += m.box(a, b, py - 0.045, py + 0.045, 0.195, 0.245, "sign_red" if i % 2 else "sign_white")
    boom += m.tube((px, py, 0.14), (px, py, 0.275), 0.075, "galv_dark", segments=8, smooth=False)
    boom += m.box(px - 0.40, px + 0.10, py - 0.045, py + 0.045, 0.195, 0.245, "charcoal")
    boom += m.box(px - 0.52, px - 0.24, py - 0.13, py + 0.13, 0.170, 0.270, "charcoal", bevel=0.02)
    plate = [("sign_red", [m.ngon(1.25, py, 0.205, 12)]), ("sign_white", [m.rect(1.10, py - 0.045, 1.40, py + 0.045)])]
    boom += m.prism(m.ngon(1.25, py, 0.225, 12), 0.240, 0.272, "sign_white", axis="z", paint_hi=dict(regions=plate))
    t.part("boom", (px, py, 0.22), boom)
    return t.settle()


# ---------------------------------------------------------------- the speed hump
def _clip(poly, x0, x1, y0, y1):
    """A convex outline cut to a rectangle."""
    for axis, limit, sign in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = sign * (a[axis] - limit), sign * (b[axis] - limit)
            if da >= 0:
                out.append(a)
            if (da > 0 > db) or (da < 0 < db):
                k = da / (da - db)
                out.append((a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def hump():
    """A long flat-topped hump right across the road, which runs along x. On the way up from either side white arrow
    stripes point to the crown: 0.2 m wide, 0.4 m apart, 30 degrees (marking WM10, SADC road traffic signs manual,
    volume 4, figure 12.14). The crown itself is plain tar, so the two sets never run into each other."""
    t = m.Thing("road_hump_a", smooth_angle=20, ao_reach=0.2, ao_strength=0.10)
    foot, h, half = 1.85, 0.109, 3.30
    # the outline from the middle out: a flat crown, a soft shoulder, a straight ramp, a thin foot
    line = [(0.0, h), (0.62, h), (0.86, h - 0.007), (1.08, h - 0.026), (1.72, 0.012), (foot, 0.0)]
    lean, wide, step = 1 / math.tan(math.radians(30)), 0.2 / math.sin(math.radians(30)), 0.6 / math.sin(math.radians(30))

    def height(x):
        x = min(foot, abs(x))
        for (a, p), (b, q) in zip(line, line[1:]):
            if x <= b + 1e-9:
                return p + (q - p) * (x - a) / (b - a)
        return 0.0

    paint = []
    for side in (1, -1):
        for lane in (1, -1):
            for k in range(-3, 3):
                a = 0.10 + k * step                          # where the stripe would meet the middle line, from the centre
                ring = [(0.0, a), (foot, a + lean * foot), (foot, a + wide + lean * foot), (0.0, a + wide)]
                ring = _clip(ring, 0.50, 1.70, 0.05, half - 0.10)
                if ring and abs(m._area2(ring)) > 0.004:
                    paint.append(("sign_white", [[(side * x, lane * z) for x, z in ring]]))
    across = sorted({s * x for x, _ in line for s in (1, -1)})
    edge = [(x, -half) for x in across] + [(x, half) for x in across[::-1]]
    part = m.new_part()
    cuts = [((x, -half), (x, half)) for x in across[1:-1]]
    faces = [m.Face([(x, height(x), z) for x, z in tri[::-1]], sw, 0.0, "main", False, part)
             for tri, sw in m.paint_triangles(edge, "charcoal", paint, cuts)]
    faces.append(m.Face([(x, 0.0, z) for x, z in ((-foot, -half), (foot, -half), (foot, half), (-foot, half))], "charcoal", 0.0,
                        "main", False, part))
    for z, turn in ((half, 1), (-half, -1)):
        side = [(-foot, 0.0, z), (foot, 0.0, z)] + [(x, height(x), z) for x in across[-2:0:-1]]
        faces.append(m.Face(side[::turn], "concrete", 0.0, "main", False, part))
    t.add(m.outward(faces))
    return t.settle()


THINGS = {"yard_windpump_steel_a": windpump, "yard_geyser_solar_a": geyser, "street_meter_prepaid_a": meter,
          "street_standpipe_tap_a": standpipe, "street_bin_post_a": bin_on_post, "street_bench_wood_a": bench,
          "street_guardhut_boom_a": guard_hut, "road_hump_a": hump}
