"""Our own letter shapes (no font): chunky sign-writer capitals.
Each glyph is a list of rings (outline, then holes), one unit high.
"""


def _o(w, s):
    def octagon(x0, y0, x1, y1, c):
        return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
                (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
    return [octagon(0, 0, w, 1, 0.24), octagon(s, s, w - s, 1 - s, 0.11)]


def _s(w, s):
    c = 0.17
    h = s / 2
    return [[(c, 0), (w - c, 0), (w, c), (w, 0.5 + h - c), (w - c, 0.5 + h), (s + 0.02, 0.5 + h),
             (s, 0.5 + h + 0.02), (s, 1 - s - 0.02), (s + 0.02, 1 - s), (w - 0.02, 1 - s), (w - 0.02, 1),
             (c, 1), (0, 1 - c), (0, 0.5 - h + c), (c, 0.5 - h), (w - s - 0.02, 0.5 - h),
             (w - s, 0.5 - h - 0.02), (w - s, s + 0.02), (w - s - 0.02, s), (0.02, s), (0.02, c * 0.3), (c, 0)][:-1]]


def _t(w, s):
    a, b = w / 2 - s / 2, w / 2 + s / 2
    return [[(a, 0), (b, 0), (b, 1 - s), (w, 1 - s), (w, 1), (0, 1), (0, 1 - s), (a, 1 - s)]]


def _z(w, s):
    k = s * 1.25
    return [[(0, 0), (w, 0), (w, s), (k, s), (w, 1 - s), (w, 1), (0, 1), (0, 1 - s), (w - k, 1 - s), (0, s)]]


def _p(w, s):
    c, m = 0.16, 0.42
    return [[(0, 0), (s, 0), (s, m), (w - c, m), (w, m + c), (w, 1 - c), (w - c, 1), (0, 1)],
            [(s, m + s), (w - s - 0.05, m + s), (w - s, m + s + 0.05), (w - s, 1 - s - 0.05),
             (w - s - 0.05, 1 - s), (s, 1 - s)]]


def _a(w, s):
    top = s * 0.62
    a = w / 2 - top          # how far a leg leans in over the full height
    k = s * 1.12             # width of a leg measured level
    y0, y1 = 0.22, 0.22 + s * 0.85
    left = lambda y: k + a * y
    right = lambda y: w - k - a * y
    apex = (w - 2 * k) / (2 * a)
    outline = [(0, 0), (k, 0), (left(y0), y0), (right(y0), y0), (w - k, 0), (w, 0), (w - a, 1), (a, 1)]
    hole = [(left(y1), y1), (right(y1), y1), (w / 2, min(apex, 0.86))]
    return [outline, hole]


_GLYPHS = {"S": (_s, 0.66), "P": (_p, 0.66), "A": (_a, 0.82), "Z": (_z, 0.66), "T": (_t, 0.68), "O": (_o, 0.74)}


def word(text, cx, cy, height, stroke=0.21, gap=0.14, squeeze=1.0):
    """Regions for `text` centred on (cx, cy): [(ring, hole, ...), ...]."""
    widths = [_GLYPHS[ch][1] for ch in text]
    total = (sum(widths) + gap * (len(text) - 1)) * height * squeeze
    x = cx - total / 2
    out = []
    for ch, w in zip(text, widths):
        make = _GLYPHS[ch][0]
        out.append([[(x + px * height * squeeze, cy - height / 2 + py * height) for px, py in ring]
                    for ring in make(w, stroke)])
        x += (w + gap) * height * squeeze
    return out

