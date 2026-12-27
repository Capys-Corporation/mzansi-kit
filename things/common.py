"""Small pieces that houses and the shop share."""
from kit import mesh as m


def opening(x0, y0, x1, y1, origin_x, curtain=None):
    """Paint for a window hole on a front wall: the dark room and curtains.
    origin_x is the wall's left edge; returns regions in wall coordinates."""
    a, b = x0 - origin_x, x1 - origin_x
    out = [("interior", [m.rect(a, y0, b, y1)])]
    if curtain:
        w = b - a
        out.append((curtain, [[(a + 0.03, y1 - 0.03), (a + 0.40 * w, y1 - 0.03), (a + 0.20 * w, y0 + 0.45 * (y1 - y0)),
                               (a + 0.26 * w, y0 + 0.04), (a + 0.03, y0 + 0.04)]]))
        out.append((curtain, [[(b - 0.03, y1 - 0.03), (b - 0.03, y0 + 0.04), (b - 0.26 * w, y0 + 0.04),
                               (b - 0.20 * w, y0 + 0.45 * (y1 - y0)), (b - 0.40 * w, y1 - 0.03)]]))
    return out


def window(x0, y0, x1, y1, z, frame="sign_white", panes=2, sill="concrete", bars=0, bar_sw="sign_white",
           glass=True):
    """A steel window on a wall facing +z at depth z."""
    f = 0.055
    out = m.frame(x0, x1, y0, y1, z - 0.01, z + 0.07, f, frame)
    for i in range(1, panes):
        x = x0 + (x1 - x0) * i / panes
        out += m.bar((x, y0, z + 0.045), (x, y1, z + 0.045), 0.026, frame)
    if glass:
        out += m.box(x0, x1, y0, y1, z + 0.02, z + 0.034, "glass", mat="glass")
    if sill:
        out += m.box(x0 - 0.12, x1 + 0.12, y0 - f - 0.07, y0 - f, z - 0.01, z + 0.13, sill)
    for i in range(bars):
        x = x0 + (x1 - x0) * (i + 0.5) / bars
        out += m.bar((x, y0 - 0.02, z + 0.096), (x, y1 + 0.02, z + 0.096), 0.016, bar_sw)
    if bars:
        y = (y0 + y1) / 2
        out += m.bar((x0 - 0.02, y, z + 0.086), (x1 + 0.02, y, z + 0.086), 0.016, bar_sw)
    return out


def on_side(faces, side, x_wall, z_wall=0.0):
    """Take pieces made for a front wall at z = 0 and hang them on a side wall."""
    m.rotate(faces, "y", 90 if side == "left" else -90)
    return m.move(faces, x_wall, 0, z_wall)


def pot_plant(x, z, seed=3, pot="brick_light", r=0.14):
    out = m.lathe([(0.0, 0.0), (r * 0.72, 0.0), (r, 0.24), (0.0, 0.23)], 8, pot, at=(x, 0, z), smooth=False)
    out += m.blob((x, 0.36, z), (r * 1.25, r * 1.2, r * 1.25), "leaf", subdiv=1, jitter=0.12, seed=seed, smooth=True,
                  low_sw="leaf_dark")
    return out


def corrugations(x0, x1, pitch, depth):
    """A zigzag profile across a roof sheet: (x, height)."""
    n = max(2, int(round((x1 - x0) / (pitch / 2))))
    n += n % 2
    return [(x0 + (x1 - x0) * i / n, depth if i % 2 else 0.0) for i in range(n + 1)]


def cm(name, smooth=50, reach=0.3, strength=0.32):
    """A thing that is described in centimetres; finish it with `metres`."""
    return m.Thing(name, smooth_angle=smooth, ao_reach=reach, ao_strength=strength)


def metres(t, stand=True):
    t.scale(0.01)
    return t.settle() if stand else t


def pipe(points, r, sw, sides=6, closed_smooth=True):
    """A bent steel pipe: straight pieces with a ball of nothing between them, simply joined."""
    return m.path_tube(points, r, sw, sides=sides, smooth=closed_smooth)


def four_legs(x, z, high, w, sw, lean=0.0):
    out = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            out += m.tube((sx * x, high, sz * z), (sx * (x + lean), 0, sz * (z + lean)), w, sw, segments=5)
    return out
