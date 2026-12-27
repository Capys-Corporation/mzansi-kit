"""The drawing maker: a straight view of the finished model, hidden parts
removed exactly, shapes of one colour joined, saved as SVG and PNG.

Only the finished GLB goes in, so the drawing always matches the model.
"""
import re

import numpy as np
import shapely
from PIL import Image, ImageChops, ImageDraw
from shapely import STRtree
from shapely.geometry import LineString, MultiPolygon, Polygon, box
from shapely.ops import polygonize, unary_union

from . import glb, palette
from .credit import CREDIT

GRID = 0.0008                     # metres
TONES = {"light": 0.86, "base": 0.62, "side": 0.44, "shade": 0.27}
GLASS_OPACITY = 0.44
FOLIAGE = ("jac", "jac_light", "jac_deep", "petal", "leaf", "leaf_dark")   # no facet shading
VIEWS = {  # towards the viewer, to the right of the page
    "front": ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
    "left": ((1.0, 0.0, 0.0), (0.0, 0.0, -1.0)),
    "raised": ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),     # the front, from a little above
    "top": ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),        # straight down, the front towards the bottom
}
RAISE = 34.0                      # degrees: enough to see what lies on top
UP = np.array((0.0, 1.0, 0.0))
SIZE = 1200                       # longest side of a drawing in pixels
MARGIN = 36


def allowed_colours():
    return {palette.hex_at(name, t) for name, _ in palette.SWATCHES for t in TONES.values()}


def _load(path):
    doc, blob = glb.read(path)
    pos, uvs, _, glass, _ = glb.triangles(doc, blob)
    names = [palette.lookup(*uv.mean(axis=0))[0] for uv in uvs]
    n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    size = np.linalg.norm(n, axis=1)
    keep = size > 1e-7
    return pos[keep], n[keep] / size[keep, None], np.array(names)[keep], glass[keep]


def _crossings(pos, n, pts, front):
    """Lines where two faces cut through each other (projected later)."""
    idx = np.where(front)[0]
    lo, hi = pos[idx].min(axis=1), pos[idx].max(axis=1)
    out = []
    for a_i, a in enumerate(idx):
        near = np.where(np.all(lo[a_i + 1:] < hi[a_i] - 1e-4, axis=1) &
                        np.all(hi[a_i + 1:] > lo[a_i] + 1e-4, axis=1))[0] + a_i + 1
        for b in idx[near]:
            line = np.cross(n[a], n[b])
            if np.linalg.norm(line) < 1e-3:
                continue
            spans = []
            for me, other in ((a, b), (b, a)):
                d = (pos[me] - pos[other][0]) @ n[other]
                if d.max() <= 1e-5 or d.min() >= -1e-5:
                    break
                cut = []
                for i in range(3):
                    j = (i + 1) % 3
                    if d[i] * d[j] < 0:
                        cut.append(pos[me][i] + (pos[me][j] - pos[me][i]) * (d[i] / (d[i] - d[j])))
                    elif abs(d[i]) <= 1e-9:
                        cut.append(pos[me][i])
                if len(cut) < 2:
                    break
                spans.append(sorted(cut[:2], key=lambda p: float(p @ line)))
            if len(spans) != 2:
                continue
            start = max(spans[0][0], spans[1][0], key=lambda p: float(p @ line))
            end = min(spans[0][1], spans[1][1], key=lambda p: float(p @ line))
            if float((end - start) @ line) > 1e-6:
                out.append((start, end))
    return out


def _polys(geom):
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return [geom]
    return [g for part in getattr(geom, "geoms", ()) for g in _polys(part)]   # lines and points drop out


def _union(parts):
    return shapely.union_all(np.array(parts, dtype=object), grid_size=GRID) if parts else Polygon()


def _sound(geom):
    """A shape whose outline crosses or folds onto itself in a point cannot be cut any more: the same shape, mended."""
    return geom if geom.is_valid else _union(_polys(shapely.make_valid(geom)))


def draw(path, view="front"):
    """[(geometry in metres, colour, opacity)] from back to front, plus lines."""
    pos, n, sw, glass = _load(path)
    longest = float((pos.reshape(-1, 3).max(axis=0) - pos.reshape(-1, 3).min(axis=0)).max())
    if longest < 0.6:                 # a koeksister is drawn as carefully as a house
        pos = pos * (0.8 / longest)
    if view in ("raised", "top"):     # tip the model towards the reader, then draw it from the front
        angle = RAISE if view == "raised" else 90.0
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        tip = np.array(((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c)))
        pos, n = pos @ tip.T, n @ tip.T
    w = np.array(VIEWS[view][0])
    r = np.array(VIEWS[view][1])
    light = -0.46 * r + 0.74 * UP + 0.49 * w
    light /= np.linalg.norm(light)

    pts = np.stack([pos @ r, pos @ UP], axis=2)
    facing = n @ w
    front = facing > 0.03
    ab, ac = pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]
    area = np.abs(ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0])
    front &= area > 2e-6

    tri_polys = np.array([Polygon(p) for p in pts], dtype=object)
    idx = np.where(front)[0]
    lines = [LineString(np.vstack([pts[i], pts[i][:1]])) for i in idx]
    for a, b in _crossings(pos, n, pts, front):
        line = np.array([[a @ r, a @ UP], [b @ r, b @ UP]])
        if np.linalg.norm(line[1] - line[0]) > 0.002:
            lines.append(LineString(line))
    noded = shapely.union_all(np.array(lines, dtype=object), grid_size=GRID)
    regions = [g for g in polygonize(noded) if g.area > 3e-6]

    # which face is nearest in every region
    tree = STRtree(tri_polys[idx])
    probes = [g.representative_point() for g in regions]
    hit_r, hit_t = tree.query(np.array(probes, dtype=object), predicate="intersects")
    xy = np.array([(p.x, p.y) for p in probes])
    faces = idx[hit_t]
    d = np.einsum("ij,ij->i", n[faces], pos[faces, 0])
    z = (d - (n[faces] @ r) * xy[hit_r, 0] - (n[faces] @ UP) * xy[hit_r, 1]) / facing[faces]
    solid = np.full(len(regions), -1)
    solid_z = np.full(len(regions), -1e9)
    pane = np.full(len(regions), -1)
    pane_z = np.full(len(regions), -1e9)
    for region, face, depth in zip(hit_r, faces, z):
        store, best = (pane, pane_z) if glass[face] else (solid, solid_z)
        if depth > best[region]:
            store[region], best[region] = face, depth

    def level(face):
        if sw[face] in FOLIAGE:
            return "base"
        lit = float(n[face] @ light)
        return "light" if lit > 0.78 else ("base" if lit > 0.36 else "side")

    # cast shadows, one flat plane at a time
    planes = {}
    for k, face in enumerate(solid):
        if face >= 0 and sw[face] not in FOLIAGE:
            key = tuple(np.round(n[face], 2)) + (round(float(n[face] @ pos[face, 0]), 2),)
            planes.setdefault(key, []).append(k)
    shade_of = {}
    casters = pos[~glass]
    for members in planes.values():
        face = solid[members[0]]
        normal, origin = n[face], pos[face, 0]
        slope = float(normal @ light)
        if slope < 0.2:
            continue
        visible = _union([regions[k] for k in members])
        if visible.area < 0.002:
            continue
        x0, y0, x1, y1 = visible.bounds
        dist = (casters - origin) @ normal
        some = np.where((dist.max(axis=1) > 0.045) & (dist.min(axis=1) < 2.5))[0]
        shadows = []
        for i in some:
            tri, dd = casters[i], dist[i]
            clipped = []
            for a in range(3):
                b = (a + 1) % 3
                if dd[a] > 0.045:
                    clipped.append((tri[a], dd[a]))
                if (dd[a] - 0.045) * (dd[b] - 0.045) < 0:
                    k = (dd[a] - 0.045) / (dd[a] - dd[b])
                    clipped.append((tri[a] + (tri[b] - tri[a]) * k, 0.045))
            if len(clipped) < 3:
                continue
            flat = [p - light * (h / slope) for p, h in clipped]
            poly = np.array([(p @ r, p @ UP) for p in flat])
            if poly[:, 0].max() < x0 or poly[:, 0].min() > x1 or poly[:, 1].max() < y0 or poly[:, 1].min() > y1:
                continue
            g = Polygon(poly)
            if g.area > 1e-5:
                shadows.extend(_polys(shapely.make_valid(g)))
        if not shadows:
            continue
        cast = _union(shadows)
        cast = _sound(cast.buffer(-0.006, join_style="mitre").buffer(0.006, join_style="mitre"))
        for k in members:
            part = MultiPolygon(_polys(shapely.intersection(regions[k], cast, grid_size=GRID)))
            if part.area > 2e-5:
                shade_of[k] = part

    fills = {}
    for k, region in enumerate(regions):
        face = solid[k]
        if face < 0:
            continue
        key = (sw[face], level(face))
        part = shade_of.get(k)
        if part is None:
            fills.setdefault(key, []).append(region)
        else:
            fills.setdefault((sw[face], "shade"), []).extend(_polys(part))
            fills.setdefault(key, []).extend(_polys(shapely.difference(region, part, grid_size=GRID)))

    shapes = [(_union(parts), palette.hex_at(name, TONES[tone]), 1.0)
              for (name, tone), parts in sorted(fills.items())]

    # glass over what lies behind it
    over, clear = [], []
    for k, region in enumerate(regions):
        if pane[k] >= 0 and pane_z[k] > solid_z[k]:
            (over if solid[k] >= 0 else clear).append(region)
    if clear:
        shapes.append((_union(clear), palette.hex_at("glass", TONES["base"]), 1.0))
    if over:
        shapes.append((_union(over), palette.hex_at("glass", TONES["base"]), GLASS_OPACITY))
    panes = _union(over + clear)
    if not panes.is_empty:
        x0, y0, x1, y1 = panes.bounds
        streaks = []
        for pane_poly in _polys(panes):
            a0, b0, a1, b1 = pane_poly.bounds
            if (a1 - a0) < 0.25 or (b1 - b0) < 0.2:
                continue
            h = b1 - b0
            x = a0 + 0.22 * (a1 - a0)
            for offset, width in ((0.0, 0.085), (0.13, 0.035)):
                band = Polygon([(x + offset, b0), (x + offset + width, b0), (x + offset + width + 0.55 * h, b1),
                                (x + offset + 0.55 * h, b1)])
                streaks.extend(_polys(shapely.intersection(band, pane_poly, grid_size=GRID)))
        if streaks:
            shapes.append((_union(streaks), palette.hex_at("glass", TONES["light"]), 0.75))

    # a fine darker line where something stands clear in front of what is behind
    edges = {}
    top = np.where(solid >= 0)[0]
    geo = np.array([regions[k] for k in top], dtype=object)
    near = STRtree(geo).query(geo, predicate="intersects")
    for a, b in near.T:
        if a >= b:
            continue
        ka, kb = top[a], top[b]
        if abs(solid_z[ka] - solid_z[kb]) < 0.012:
            continue
        shared = shapely.intersection(geo[a].boundary, geo[b].boundary)
        if shared.length < 0.004:
            continue
        mid = shared.interpolate(0.5, normalized=True) if shared.geom_type == "LineString" else \
            shared.representative_point()

        def depth(face):
            return (float(n[face] @ pos[face, 0]) - float(n[face] @ r) * mid.x - float(n[face] @ UP) * mid.y) \
                / float(facing[face])

        za, zb = depth(solid[ka]), depth(solid[kb])
        if abs(za - zb) < 0.028:
            continue
        nearer = solid[ka] if za > zb else solid[kb]
        if sw[nearer] in FOLIAGE:
            continue
        edges.setdefault(palette.hex_at(sw[nearer], TONES["shade"]), []).extend(
            g for g in (shared.geoms if hasattr(shared, "geoms") else [shared]) if g.geom_type == "LineString")
    strokes = [(shapely.line_merge(_union(parts)), colour) for colour, parts in sorted(edges.items())]
    return shapes, strokes


def to_svg(shapes, strokes, svg_path, ground=True):
    everything = unary_union([g for g, _, _ in shapes])
    x0, y0, x1, y1 = everything.bounds
    scale = (SIZE - 2 * MARGIN) / max(x1 - x0, y1 - y0)
    width = int(round((x1 - x0) * scale + 2 * MARGIN))
    height = int(round((y1 - y0) * scale + 2 * MARGIN))

    def at(x, y):
        return "%.1f %.1f" % ((x - x0) * scale + MARGIN, (y1 - y) * scale + MARGIN)

    def ring(coords):
        return "M" + "L".join(at(x, y) for x, y in list(coords)[:-1]) + "Z"

    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
           % (width, height, width, height)]
    if ground:
        cx, half = (x0 + x1) / 2, (x1 - x0) * 0.54
        deep = min(0.09, (x1 - x0) * 0.04)
        pts = [(cx + half * np.cos(a), y0 + deep * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 49)]
        out.append('<path fill="%s" fill-opacity="0.28" d="%s"/>'
                   % (palette.hex_at("concrete_dark", TONES["shade"]), ring(pts)))
    for geom, colour, opacity in shapes:
        d = ""
        for poly in _polys(geom):
            if poly.area < 2e-5:
                continue
            d += ring(poly.exterior.coords) + "".join(ring(i.coords) for i in poly.interiors)
        if not d:
            continue
        if opacity < 1.0:
            out.append('<path fill="%s" fill-opacity="%.2f" fill-rule="evenodd" d="%s"/>' % (colour, opacity, d))
        else:
            out.append('<path fill="%s" stroke="%s" stroke-width="0.7" stroke-linejoin="round" '
                       'fill-rule="evenodd" d="%s"/>' % (colour, colour, d))
    for geom, colour in strokes:
        lines = geom.geoms if hasattr(geom, "geoms") else [geom]
        d = "".join("M" + "L".join(at(x, y) for x, y in line.coords) for line in lines
                    if not line.is_empty and line.length > 0.012)
        if d:
            out.append('<path fill="none" stroke="%s" stroke-width="2.0" stroke-linecap="round" d="%s"/>'
                       % (colour, d))
    out.append("<!-- %s -->" % CREDIT)
    out.append("</svg>\n")
    with open(svg_path, "w", newline="\n") as handle:
        handle.write("\n".join(out))


def to_png(svg_path, png_path, supersample=3):
    """Paint our own simple SVG (paths of M, L, Z only) onto a clear picture."""
    text = open(svg_path).read()
    width, height = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', text).groups())
    size = (width * supersample, height * supersample)
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    for attrs in re.findall(r"<path ([^>]*)/>", text):
        a = dict(re.findall(r'([a-z-]+)="([^"]*)"', attrs))
        rings = []
        for chunk in a["d"].split("M")[1:]:
            closed = chunk.endswith("Z")
            points = [tuple(float(v) * supersample for v in pair.split()) for pair in chunk.rstrip("Z").split("L")]
            rings.append((points, closed))
        mask = Image.new("1", size, 0)
        if a.get("fill") != "none":
            for points, _ in rings:
                if len(points) >= 3:
                    one = Image.new("1", size, 0)
                    ImageDraw.Draw(one).polygon(points, fill=1)
                    mask = ImageChops.logical_xor(mask, one)
        mask = mask.convert("L")
        if "stroke" in a:
            pen = ImageDraw.Draw(mask)
            thick = max(1, int(round(float(a.get("stroke-width", 1)) * supersample)))
            for points, closed in rings:
                pen.line(points + points[:1] if closed else points, fill=255, width=thick, joint="curve")
        opacity = float(a.get("fill-opacity", 1.0))
        if opacity < 1.0:
            mask = mask.point(lambda v: int(v * opacity))
        colour = a["fill"] if a.get("fill") != "none" else a["stroke"]
        layer = Image.new("RGBA", size, colour + "ff")
        layer.putalpha(mask)
        canvas.alpha_composite(layer)
    canvas.resize((width, height), Image.LANCZOS).save(png_path, optimize=True)
