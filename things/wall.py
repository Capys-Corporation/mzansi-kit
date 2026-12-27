"""Walls, fences, gates and the openings that go in them.

A wall or fence piece starts at x = 0 and ends at exactly x = LENGTH, with z = 0
the line of the wall. Put the next one LENGTH further along and they meet. Each
piece has its post at the start, so the end of a run is closed with the post on
its own. The posts are square and centred on the line, so a second run can also
turn the corner from that post. Moving leaves are separate parts with their
origin on the hinge line, or on the track for the sliding gate.
"""
import math

from kit import mesh as m


def _stand(t):
    """Stand a wall piece on the ground without sliding it along or off its line."""
    lowest = min(p[1] for faces in t.nodes.values() for f in faces for p in f.pts)
    for node, faces in t.nodes.items():
        m.move(faces, 0.0, -lowest, 0.0)
        if node != t.name:
            o = t.origins[node]
            t.origins[node] = (o[0], o[1] - lowest, o[2])
    return t


def _back(faces, sw):
    """Paint the faces that look back into the yard."""
    return m.recolour(faces, sw, lambda f, n, c: n[2] < -0.9)


# ---------------------------------------------------------------- precast concrete
def _precast_post(x0):
    out = m.box(x0, x0 + 0.15, 0.0, 1.86, -0.075, 0.075, "concrete", bevel=0.014)
    out += m.lathe([(0.0, 1.855), (0.105, 1.855), (0.0, 1.925)], 4, "concrete", at=(x0 + 0.075, 0.0, 0.0),
                   smooth=False, phase=45)
    return _back(out, "concrete_dark")


def precast_panel():
    """A post and six slabs, the top one with its rounded middle."""
    t = m.Thing("wall_precast_panel_a", smooth_angle=40, ao_reach=0.35, ao_strength=0.28)
    t.add(_precast_post(0.0))
    for i in range(5):
        slab = m.box(0.15, 2.0, 0.30 * i, 0.30 * (i + 1), -0.032, 0.032, "concrete", bevel=0.014,
                     tone=0.025 if i % 2 else -0.025)
        t.add(_back(slab, "concrete_dark"))
    top = [(0.15, 1.50), (2.0, 1.50), (2.0, 1.72), (1.66, 1.73), (1.42, 1.85), (1.075, 1.91), (0.73, 1.85),
           (0.49, 1.73), (0.15, 1.72)]
    t.add(_back(m.prism(top, -0.032, 0.032, "concrete", axis="z", bevel=0.014, smooth=False), "concrete_dark"))
    return _stand(t)


def precast_post():
    t = m.Thing("wall_precast_post_a", smooth_angle=40, ao_reach=0.35, ao_strength=0.28)
    t.add(_precast_post(0.0))
    return _stand(t)


# ---------------------------------------------------------------- high wall with electric fence
PIER = 0.35
STRANDS = (2.34, 2.44, 2.54, 2.63)


def _pier(x0, width=PIER, depth=0.175, height=2.20, inset=True):
    """A plastered pier with a flat cap; nothing sticks out along the wall."""
    back = depth - 0.025 if inset else depth                   # behind the wall there is room for a sliding gate
    out = m.box(x0, x0 + width, 0.26 if inset else 0.0, height, -back, depth, "mortar")
    out += m.box(x0, x0 + width, height, height + 0.08, -depth - 0.025, depth + 0.025, "concrete")
    if inset:
        for s, deep in ((-1, back), (1, depth)):              # a raised panel towards the street and towards the yard
            out += m.box(x0 + 0.24 * width, x0 + 0.76 * width, 0.42, height - 0.30, *sorted((s * (deep - 0.004), s * (deep + 0.024))),
                         "concrete")
        out += m.box(x0, x0 + width, 0.0, 0.26, -back - 0.022, depth + 0.022, "concrete_dark")
    return out


def _bracket(x, base):
    """A steel stay for the fence wires with a black insulator for each."""
    out = m.bar((x, base - 0.01, 0.0), (x, 2.676, 0.0), 0.017, "galv_dark")
    for y in STRANDS:
        out += m.box(x - 0.036, x + 0.036, y - 0.022, y + 0.022, -0.036, 0.036, "black")
    return out


def _wires(x0, x1):
    out = []
    for y in STRANDS:
        out += m.bar((x0, y, 0.0), (x1, y, 0.0), 0.009, "galv")
    return out


def wall_electric():
    """Pier, plastered wall, coping and four live wires, with the yellow warning
    plate that such a fence carries."""
    t = m.Thing("wall_high_electric_a", smooth_angle=40, ao_reach=0.45, ao_strength=0.30)
    L = 3.0
    t.add(_pier(0.0))
    t.add(m.box(PIER, L, 0.0, 0.26, -0.14, 0.14, "concrete_dark"))
    t.add(m.box(PIER, L, 0.26, 2.05, -0.115, 0.115, "mortar"))
    t.add(m.box(PIER, L, 2.05, 2.13, -0.145, 0.145, "concrete"))
    t.add(_bracket(PIER / 2, 2.28))
    for x in (1.25, 2.20):
        t.add(_bracket(x, 2.13))
    t.add(_wires(0.0, L))
    bolt = [(1.735, 2.515), (1.665, 2.425), (1.71, 2.43), (1.675, 2.355), (1.76, 2.455), (1.715, 2.45)]
    paint = dict(regions=[("black", [bolt])])                 # it hangs on the wires and can be read from both sides
    t.add(m.prism(m.rect(1.58, 2.31, 1.85, 2.56), 0.013, 0.0345, "reflect", axis="z", paint_hi=paint, paint_lo=paint))
    for x in (1.61, 1.82):
        for y in (STRANDS[0], STRANDS[2]):
            t.add(m.box(x - 0.014, x + 0.014, y - 0.030, y + 0.018, -0.030, 0.0135, "charcoal"))
    return _stand(t)


def wall_pier():
    """The pier that closes a run, or turns its corner."""
    t = m.Thing("wall_high_pier_a", smooth_angle=40, ao_reach=0.45, ao_strength=0.30)
    t.add(_pier(0.0))
    t.add(_bracket(PIER / 2, 2.28))
    t.add(_wires(0.0, PIER))
    return _stand(t)


# ---------------------------------------------------------------- palisade
POST = 0.08


def _palisade_post(x0):
    out = m.box(x0, x0 + POST, 0.0, 2.15, -POST / 2, POST / 2, "charcoal", bevel=0.010)
    out += m.lathe([(0.0, 2.145), (0.054, 2.145), (0.0, 2.19)], 4, "charcoal", at=(x0 + POST / 2, 0.0, 0.0),
                   smooth=False, phase=45)
    return out


def _pale(x, w=0.034):
    """One upright with its three sharp points."""
    top = 2.10
    shape = [(x - w, 0.07), (x + w, 0.07), (x + w, top - 0.02), (x + 0.45 * w, top - 0.11), (x, top + 0.02),
             (x - 0.45 * w, top - 0.11), (x - w, top - 0.02)]
    return m.prism(shape, -0.014, 0.016, "charcoal", axis="z")


def palisade():
    t = m.Thing("wall_palisade_a", smooth_angle=30, ao_reach=0.2, ao_strength=0.22)
    L, N = 3.0, 19
    t.add(_palisade_post(0.0))
    for y in (0.34, 1.66):
        t.add(m.box(POST, L, y, y + 0.065, -0.048, -0.012, "galv_dark"))
    pitch = (L - POST) / N
    for i in range(N):
        t.add(_pale(POST + pitch * (i + 0.5)))
    return _stand(t)


def palisade_post():
    t = m.Thing("wall_palisade_post_a", smooth_angle=30, ao_reach=0.2, ao_strength=0.22)
    t.add(_back(_palisade_post(0.0), "galv_dark"))
    for y in (0.3725, 1.6925):                                # the bolts that hold the rails
        t.add(m.lathe([(0.0, 0.035), (0.020, 0.035), (0.015, 0.0505), (0.0, 0.0505)], 6, "charcoal", at=(POST / 2, y, 0.0), axis="z", smooth=False))
    return _stand(t)


# ---------------------------------------------------------------- sliding driveway gate
GATE = 4.4


def gate_sliding():
    """Two gate posts, a steel leaf that slides behind the next piece of wall on
    its ground track, and the motor beside it. Slide the leaf 4.1 m along +x to
    open it."""
    t = m.Thing("wall_gate_sliding_a", smooth_angle=30, ao_reach=0.35, ao_strength=0.26)
    for x0 in (0.0, GATE - 0.20):
        t.add(_pier(x0, width=0.20, depth=0.10, height=2.14, inset=False))
        t.add(m.box(x0 + 0.05, x0 + 0.15, 2.215, 2.31, -0.05, 0.05, "lamp_white", bevel=0.03))
    t.add(m.box(0.0, 8.55, 0.0, 0.035, -0.245, -0.195, "galv_dark"))
    t.add(m.box(4.46, 4.90, 0.0, 0.06, -0.58, -0.27, "concrete"))
    t.add(m.box(4.50, 4.86, 0.05, 0.40, -0.55, -0.30, "galv", bevel=0.045))
    t.add(m.box(4.56, 4.80, 0.39, 0.45, -0.51, -0.34, "charcoal", bevel=0.02))

    leaf = []
    x0, x1, z0, z1 = 0.08, 4.32, -0.248, -0.192
    for y0, y1 in ((0.13, 0.21), (1.66, 1.72), (1.93, 2.00)):
        leaf += m.box(x0, x1, y0, y1, z0, z1, "charcoal")
    for a, b in ((x0, x0 + 0.075), (x1 - 0.075, x1)):
        leaf += m.box(a, b, 0.14, 2.02, z0 - 0.004, z1 + 0.004, "charcoal")
    n = 27
    for i in range(n):
        x = x0 + 0.075 + (x1 - x0 - 0.15) * (i + 0.5) / n
        shape = [(x - 0.017, 0.17), (x + 0.017, 0.17), (x + 0.017, 2.04), (x, 2.14), (x - 0.017, 2.04)]
        leaf += m.prism(shape, -0.234, -0.206, "charcoal", axis="z")
    for x in (0.55, 3.85):
        leaf += m.prism(m.ngon(x, 0.103, 0.072, 10), -0.2275, -0.2125, "black", axis="z")
    t.part("leaf", (x0, 0.035, -0.22), leaf)
    return _stand(t)


# ---------------------------------------------------------------- openings
def _curtain(x0, x1, y0, y1, z, sw, folds, deep=0.012, thick=0.010):
    """A curtain that hangs in soft folds, seen from both sides."""
    n = folds * 4
    top = [(x0 + (x1 - x0) * i / n, z + deep * math.cos(math.tau * folds * i / n)) for i in range(n + 1)]
    out = m.prism(top + [(x, q - thick) for x, q in top[::-1]], y0, y1, sw, axis="y", smooth=True)
    for f in out:                                             # the hollows of the folds lie in shade
        x, _, q = m.centroid(f.pts)
        f.tone = 0.10 * math.cos(math.tau * folds * (x - x0) / (x1 - x0)) * (1 if m.newell(f.pts)[2] > 0 else -1)
    return out


def window_barred():
    """A steel cottage window with a net curtain and drapes, and burglar bars that follow the panes, with a diamond in
    the middle. It can be looked at from the room as well."""
    t = m.Thing("wall_window_barred_a", smooth_angle=50, ao_reach=0.3, ao_strength=0.24)
    X, Y0, Y1, MID = 0.75, 0.125, 1.12, 0.80
    t.add(m.frame(-X, X, Y0, Y1, -0.050, 0.070, 0.055, "sign_white"))
    t.add(m.box(-X, X, Y0, Y1, 0.018, 0.030, "glass", mat="glass"))
    for x in (-0.25, 0.25):
        t.add(m.box(x - 0.020, x + 0.020, Y0 - 0.005, Y1 + 0.005, 0.002, 0.050, "sign_white"))
    t.add(m.box(-X - 0.005, X + 0.005, MID - 0.020, MID + 0.020, 0.0025, 0.0495, "sign_white"))
    t.add(m.box(-X - 0.12, X + 0.12, 0.0, 0.075, -0.055, 0.14, "concrete", bevel=0.010))
    t.add(m.tube((-X - 0.01, Y1 - 0.012, -0.034), (X + 0.01, Y1 - 0.012, -0.034), 0.011, "wood_dark", segments=6))
    t.add(_curtain(-0.60, 0.60, Y0 - 0.004, Y1 + 0.004, -0.004, "lamp_white", 8, deep=0.006))
    for s in (-1, 1):
        t.add(_curtain(*sorted((s * 0.745, s * 0.42)), Y0 - 0.002, Y1 - 0.021, -0.026, "yellow", 4, deep=0.012, thick=0.016))

    z = 0.108
    for x in (-0.50, -0.25, 0.0, 0.25, 0.50):
        t.add(m.tube((x, Y0 - 0.052, z), (x, Y1 + 0.035, z), 0.011, "charcoal", segments=4, smooth=False))
    for y in (0.19, MID, 1.05):
        t.add(m.box(-X - 0.035, X + 0.035, y - 0.013, y + 0.013, z - 0.008, z + 0.006, "charcoal"))
        for s in (-1, 1):                                     # the ends turn in and are fixed to the frame
            t.add(m.box(*sorted((s * (X + 0.012), s * (X + 0.035))), y - 0.013, y + 0.013, 0.060, z + 0.004, "charcoal"))
    mid, w, h = (0.19 + MID) / 2, 0.17, 0.235
    points = ((0.0, mid + h), (w, mid), (0.0, mid - h), (-w, mid))
    for i, a in enumerate(points):
        b = points[(i + 1) % 4]
        t.add(m.tube((a[0], a[1], z + 0.004), (b[0], b[1], z + 0.004), 0.011, "charcoal", segments=4, smooth=False))
    return t.settle()


def door_security():
    """A front door with a steel security gate in front of it, each on its own
    hinge line so either can be swung open."""
    t = m.Thing("wall_door_security_a", smooth_angle=40, ao_reach=0.3, ao_strength=0.28)
    W = 0.4065
    t.add(m.prism([(-W - 0.075, 0.0), (-W, 0.0), (-W, 2.035), (W, 2.035), (W, 0.0), (W + 0.075, 0.0), (W + 0.075, 2.20), (-W - 0.075, 2.20)],
                  -0.060, 0.045, "sign_white"))
    t.add(m.box(-0.55, 0.55, 0.0, 0.035, -0.07, 0.15, "concrete"))
    t.add(m.box(-0.13, 0.13, 2.085, 2.165, 0.040, 0.066, "charcoal", bevel=0.008), m.box(-0.11, 0.11, 2.095, 2.155, 0.060, 0.105, "lamp_white", bevel=0.018))

    leaf = m.box(-W + 0.003, W - 0.003, 0.04, 2.03, -0.048, -0.008, "wood")
    for y0, y1 in ((0.18, 0.90), (1.12, 1.88)):
        for x0, x1 in ((-0.31, -0.035), (0.035, 0.31)):
            leaf += m.box(x0, x1, y0, y1, -0.071, 0.015, "wood_dark", bevel=0.014)
    for s, z in ((1, -0.008), (-1, -0.048)):                  # a plate and a lever on either side
        q = lambda a, b: sorted((z + s * a, z + s * b))
        leaf += m.box(W - 0.075, W - 0.032, 0.92, 1.08, *q(-0.004, 0.023), "steel", bevel=0.005)
        leaf += m.box(W - 0.165, W - 0.045, 1.022, 1.044, *q(0.020, 0.040), "steel", bevel=0.006)
    for y in (0.30, 1.02, 1.80):
        leaf += m.tube((-W, y - 0.05, -0.056), (-W, y + 0.05, -0.056), 0.012, "steel", segments=6)
    t.part("door", (-W, 0.04, -0.028), leaf)

    gate = []
    z0, z1 = 0.068, 0.096
    for a, b in ((-0.445, -0.395), (0.395, 0.445)):
        gate += m.box(a, b, 0.05, 2.03, z0, z1, "charcoal")
    for y0, y1 in ((0.05, 0.11), (0.95, 1.01), (1.97, 2.03)):
        gate += m.box(-0.40, 0.40, y0, y1, z0 + 0.003, z1 - 0.003, "charcoal")
    for x in (-0.27, -0.135, 0.0, 0.135, 0.27):
        gate += m.tube((x, 0.09, 0.082), (x, 1.99, 0.082), 0.011, "charcoal", segments=4, smooth=False)
    for y in (0.53, 1.49):
        ring = ((0.0, y + 0.20), (0.135, y), (0.0, y - 0.20), (-0.135, y))
        for i, a in enumerate(ring):
            b = ring[(i + 1) % 4]
            gate += m.tube((a[0], a[1], 0.086), (b[0], b[1], 0.086), 0.011, "charcoal", segments=4, smooth=False)
    gate += m.box(0.27, 0.40, 0.92, 1.10, z0 - 0.010, z1 + 0.018, "galv_dark", bevel=0.012)
    gate += m.box(0.30, 0.355, 0.985, 1.005, z1 + 0.012, z1 + 0.040, "charcoal", bevel=0.005)
    for y in (0.30, 1.05, 1.75):
        gate += m.tube((-0.455, y - 0.06, 0.082), (-0.455, y + 0.06, 0.082), 0.020, "black", segments=6)
        t.add(m.box(-0.478, -0.440, y - 0.03, y + 0.03, 0.040, 0.080, "charcoal"))                 # the lug it hangs on
    t.add(m.box(0.410, 0.440, 0.96, 1.06, 0.040, 0.070, "charcoal"))                               # the keep of the lock
    t.part("gate", (-0.455, 0.05, 0.082), gate)
    return t.settle()


THINGS = {"wall_precast_panel_a": precast_panel, "wall_precast_post_a": precast_post,
          "wall_high_electric_a": wall_electric, "wall_high_pier_a": wall_pier, "wall_palisade_a": palisade,
          "wall_palisade_post_a": palisade_post, "wall_gate_sliding_a": gate_sliding,
          "wall_window_barred_a": window_barred, "wall_door_security_a": door_security}
