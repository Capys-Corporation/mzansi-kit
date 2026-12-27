"""One palette picture for the whole pack.

512 x 512, 8 x 8 swatches of 64 px. Every swatch is a ramp: light at the top,
dark at the bottom. A face picks a colour by swatch name and a tone 0..1, so
soft light and contact shade are painted without a special shader.
"""
import struct
import zlib

SIZE = 512
COLS = 8
CELL = SIZE // COLS
MARGIN = 0.125          # of a cell; UVs never go nearer to a swatch edge
BASE_T = 0.62           # the tone at which a swatch shows its named colour

# name: named colour (sRGB). Order gives the place in the picture.
SWATCHES = [
    ("white", "EEEBE3"), ("cream", "EBDDB8"), ("sand", "D9B583"), ("peach", "EAAE86"),
    ("yellow", "F2B42C"), ("ochre", "C9872C"), ("orange", "E86F27"), ("red", "C62F28"),
    ("maroon", "7D2E2B"), ("brick", "AC5138"), ("brick_dark", "8A3A2C"), ("brick_light", "C26B48"),
    ("mortar", "CBB79C"), ("tile", "B4502C"), ("tile_dark", "8E3B24"), ("wood", "9C6B3E"),
    ("wood_dark", "684328"), ("bark", "776456"), ("leaf", "5E8A3A"), ("leaf_dark", "3E6832"),
    ("tank_green", "2E6A45"), ("tank_rib", "3B7C52"), ("jac_light", "B69BE3"), ("jac", "9671D0"),
    ("jac_deep", "7351B3"), ("petal", "A586DA"), ("sky", "6DB6D9"), ("blue", "2C68AE"),
    ("navy", "27406B"), ("teal", "23887F"), ("galv", "B4BBC0"), ("galv_dark", "8C949B"),
    ("steel", "9BA1A7"), ("charcoal", "3B3E44"), ("black", "24262B"), ("rubber", "2C2C30"),
    ("concrete", "B7B0A3"), ("concrete_dark", "8E877C"), ("glass", "8FBDD1"), ("lamp_white", "F7F1D2"),
    ("lamp_red", "E33428"), ("lamp_amber", "F7A11F"), ("lamp_green", "20B35A"), ("reflect", "F5C80F"),
    ("ember", "F4711C"), ("ash", "8A8580"), ("meat", "8C3A2B"), ("sausage", "A2482C"),
    ("interior", "4B4852"), ("seat", "B8544A"), ("steering", "2F3136"), ("sign_white", "F5F2EA"),
    ("sign_red", "C3171D"), ("bread", "D99A4A"), ("pink", "D86C8A"), ("lime", "9DBE3B"),
    ("thatch", "A98A56"), ("skin_deep", "5B3829"), ("skin_dark", "7C4F37"), ("skin_mid", "A06C49"),
    ("skin_warm", "C48F67"), ("skin_light", "E2B493"), ("purple", "6E4A86"),
]

INDEX = {name: i for i, (name, _) in enumerate(SWATCHES)}
assert len(INDEX) == len(SWATCHES) <= COLS * COLS


def _rgb(hexcode):
    return tuple(int(hexcode[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def colour(name, t):
    """sRGB colour of swatch `name` at tone t (0 dark .. 1 light)."""
    base = _rgb(SWATCHES[INDEX[name]][1])
    t = min(1.0, max(0.0, t))
    # shadows lean to a cool plum, lights to a warm cream
    shadow = _mix(tuple(c * 0.50 for c in base), (52, 36, 82), 0.22)
    light = _mix(base, (255, 246, 222), 0.42)
    if t < BASE_T:
        c = _mix(shadow, base, (t / BASE_T) ** 0.9)
    else:
        c = _mix(base, light, (t - BASE_T) / (1 - BASE_T))
    return tuple(int(round(v)) for v in c)


def hex_at(name, t):
    return "#%02x%02x%02x" % colour(name, t)


def uv(name, t):
    """glTF style UV (origin top left) inside the swatch."""
    i = INDEX[name]
    col, row = i % COLS, i // COLS
    t = min(1.0, max(0.0, t))
    u = (col + 0.5) / COLS
    v = (row + MARGIN + (1.0 - t) * (1.0 - 2 * MARGIN)) / COLS
    return (u, v)


def lookup(u, v):
    """(swatch name or None, tone, inside the safe part of the swatch)."""
    col, row = int(u * COLS), int(v * COLS)
    if not (0 <= col < COLS and 0 <= row < COLS):
        return None, 0.0, False
    i = row * COLS + col
    if i >= len(SWATCHES):
        return None, 0.0, False
    fu, fv = u * COLS - col, v * COLS - row
    eps = 1e-4
    safe = (MARGIN - eps <= fu <= 1 - MARGIN + eps) and (MARGIN - eps <= fv <= 1 - MARGIN + eps)
    t = 1.0 - (fv - MARGIN) / (1.0 - 2 * MARGIN)
    return SWATCHES[i][0], min(1.0, max(0.0, t)), safe


def write_png(path):
    """Write the palette picture with the standard library only."""
    rows = []
    for y in range(SIZE):
        row = bytearray([0])
        cell_row = y // CELL
        fv = (y % CELL + 0.5) / CELL
        t = 1.0 - (fv - MARGIN) / (1.0 - 2 * MARGIN)
        for x in range(SIZE):
            i = cell_row * COLS + x // CELL
            rgb = colour(SWATCHES[i][0], t) if i < len(SWATCHES) else (128, 128, 128)
            row += bytes(rgb)
        rows.append(bytes(row))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(png)
