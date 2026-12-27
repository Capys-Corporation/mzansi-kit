"""More of our own sign-writer capitals, for the shop boards. Same style as kit/letters.py, which is
not changed: these sit beside it."""
from .letters import _GLYPHS


def _h(w, s):
    lo, hi = 0.5 - s / 2, 0.5 + s / 2
    return [[(0, 0), (s, 0), (s, lo), (w - s, lo), (w - s, 0), (w, 0), (w, 1), (w - s, 1), (w - s, hi), (s, hi),
             (s, 1), (0, 1)]]


def _i(w, s):
    return [[(0, 0), (s, 0), (s, 1), (0, 1)]]


def _l(w, s):
    return [[(0, 0), (w, 0), (w, s), (s, s), (s, 1), (0, 1)]]


def _e(w, s):
    lo, hi = 0.5 - s / 2, 0.5 + s / 2
    return [[(0, 0), (w, 0), (w, s), (s, s), (s, lo), (w * 0.88, lo), (w * 0.88, hi), (s, hi), (s, 1 - s),
             (w, 1 - s), (w, 1), (0, 1)]]


def _n(w, s):
    k = s * 1.05
    return [[(0, 0), (s, 0), (s, 0.60), (w - k, 0), (w, 0), (w, 1), (w - s, 1), (w - s, 0.40), (k, 1), (0, 1)]]


def _m(w, s):
    mid = w / 2
    return [[(0, 0), (s, 0), (s, 0.62), (mid, 0.28), (w - s, 0.62), (w - s, 0), (w, 0), (w, 1), (w - s, 1),
             (mid, 0.62), (s, 1), (0, 1)]]


def _r(w, s):
    c, m, k = 0.16, 0.42, 0.24
    return [[(0, 0), (s, 0), (s, m), (k, m), (w - s, 0), (w, 0), (k + s, m), (w - c, m), (w, m + c), (w, 1 - c),
             (w - c, 1), (0, 1)],
            [(s, m + s * 0.9), (w - s - 0.05, m + s * 0.9), (w - s, m + s * 0.9 + 0.05), (w - s, 1 - s * 0.9 - 0.05),
             (w - s - 0.05, 1 - s * 0.9), (s, 1 - s * 0.9)]]


def _b(w, s):
    c, t = 0.15, s * 0.85
    return [[(0, 0), (w - c, 0), (w, c), (w, 0.5 - c / 2), (w - c / 2, 0.5), (w, 0.5 + c / 2), (w, 1 - c),
             (w - c, 1), (0, 1)],
            [(s, t), (w - s, t), (w - s, 0.5 - t / 2), (s, 0.5 - t / 2)],
            [(s, 0.5 + t / 2), (w - s, 0.5 + t / 2), (w - s, 1 - t), (s, 1 - t)]]


def _c(w, s):
    c, i = 0.22, 0.07
    return [[(c, 0), (w - c, 0), (w, c), (w, 0.37), (w - s, 0.37), (w - s, s + i), (w - s - i, s), (s + i, s), (s, s + i),
             (s, 1 - s - i), (s + i, 1 - s), (w - s - i, 1 - s), (w - s, 1 - s - i), (w - s, 0.63), (w, 0.63),
             (w, 1 - c), (w - c, 1), (c, 1), (0, 1 - c), (0, c)]]


def _d(w, s):
    c, i = 0.24, 0.10
    return [[(0, 0), (w - c, 0), (w, c), (w, 1 - c), (w - c, 1), (0, 1)],
            [(s, s), (w - s - i, s), (w - s, s + i), (w - s, 1 - s - i), (w - s - i, 1 - s), (s, 1 - s)]]


def _f(w, s):
    lo, hi = 0.46 - s / 2, 0.46 + s / 2
    return [[(0, 0), (s, 0), (s, lo), (w * 0.88, lo), (w * 0.88, hi), (s, hi), (s, 1 - s), (w, 1 - s), (w, 1), (0, 1)]]


def _g(w, s):
    c, i = 0.22, 0.07
    return [[(c, 0), (w - c, 0), (w, c), (w, 0.55), (w * 0.52, 0.55), (w * 0.52, 0.55 - s * 0.9), (w - s, 0.55 - s * 0.9),
             (w - s, s + i), (w - s - i, s), (s + i, s), (s, s + i), (s, 1 - s - i), (s + i, 1 - s), (w - 0.02, 1 - s),
             (w - 0.02, 1), (c, 1), (0, 1 - c), (0, c)]]


def _w(w, s):
    return [[(x, 1 - y) for x, y in ring][::-1] for ring in _m(w, s)]


MORE = {"C": (_c, 0.68), "D": (_d, 0.70), "F": (_f, 0.58), "G": (_g, 0.72), "W": (_w, 0.88),
        "H": (_h, 0.68), "I": (_i, 0.21), "L": (_l, 0.58), "E": (_e, 0.60), "N": (_n, 0.74), "M": (_m, 0.88),
        "R": (_r, 0.70), "B": (_b, 0.68)}


def word(text, cx, cy, height, stroke=0.21, gap=0.14, squeeze=1.0, space=0.42):
    """Like kit.letters.word, with these letters too, and spaces."""
    glyphs = dict(_GLYPHS)
    glyphs.update(MORE)
    widths = [space if ch == " " else (stroke if ch == "I" else glyphs[ch][1]) for ch in text]
    total = (sum(widths) + gap * (len(text) - 1)) * height * squeeze
    x = cx - total / 2
    out = []
    for ch, w in zip(text, widths):
        if ch != " ":
            out.append([[(x + px * height * squeeze, cy - height / 2 + py * height) for px, py in ring]
                        for ring in glyphs[ch][0](w, stroke)])
        x += (w + gap) * height * squeeze
    return out
