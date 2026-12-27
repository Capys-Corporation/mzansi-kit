"""Fences, garden walls and gates for the yard and the veld, a row of rooms, and a house that is still being built.

Wall pieces start at x = 0 and end at exactly x = LENGTH, z = 0 is the line of the wall. The two fences carry half a post
at either end: two pieces make a whole one, and a run that stops is closed by itself. Gate leaves turn about their hinges.
"""
import math
import random

from kit import mesh as m
from things.build import L, brick_box, soldiers, solid
from things.home import _dish, _sheet, bricks, downpipe, drain, hang, pot_plant, sash, vent
from things.housing import _ring
from things.kit import _thing
from things.outside import _mound, _peak
from things.plants import _clip, _on_ground, blade, bough, stone
from things.wall import _back, _precast_post, _stand


# ---------------------------------------------------------------- stone and thorns
def _rubble(lo, hi, rnd, sws, cut=.05, tilt=.05, keep=()):
    """One building stone that nearly fills a box: its corners knocked off, its faces not quite straight.
    keep: axes (0, 1, 2, signed as +1 or -1) of faces that stay flat."""
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    h = [(b - a) / 2 for a, b in zip(lo, hi)]
    p = lambda i, j, k: (h[0] * i, h[1] * j, h[2] * k)
    block = [[p(*q) for q in face] for face in (((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
                                                ((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), ((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)))]
    for axis in (2, 1):                                       # the faces lean a little
        for s in (1, -1):
            if (axis, s) in keep:
                continue
            n = [rnd.uniform(-tilt, tilt) for _ in range(3)]
            n[axis] = s
            n = m.norm(n)
            block = _clip(block, n, sum(abs(a) * b for a, b in zip(n, h)) * (1 - rnd.uniform(.0, .05)))
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                n = m.norm((sx * rnd.uniform(.5, 1), sy * rnd.uniform(.6, 1.1), sz * rnd.uniform(.4, .9)))
                block = _clip(block, n, sum(abs(a) * b for a, b in zip(n, h)) - rnd.uniform(.4, 1.3) * cut)
    joined, part, fs = [], m.new_part(), []

    def same(q):                                              # corners that nearly meet become one, so no slivers are left
        for o in joined:
            if m.length(m.sub(q, o)) < .014:
                return o
        joined.append(q)
        return q

    sw = sws[rnd.randrange(len(sws))]
    shade = rnd.uniform(-.05, .05)
    for poly in block:
        ring = []
        for q in map(same, poly):
            if q not in ring:
                ring.append(q)
        if len(ring) > 2:
            tone = shade + rnd.uniform(-.03, .03)
            fs += [m.Face([m.add(c, ring[0]), m.add(c, ring[i]), m.add(c, ring[i + 1])], sw, tone, "main", False, part) for i in range(1, len(ring) - 1)]
    return m.outward([f for f in fs if m.length(m.newell(f.pts)) > 1e-8])


def stone_kraal():
    """Stones laid without mortar, the big ones at the foot, as cattle have been kept behind for hundreds of years."""
    t = _thing("wall_stone_kraal_a", 20, .3, .36)
    rnd = random.Random(5)
    sws = ("concrete", "concrete_dark", "mortar", "ash", "concrete", "bark")
    y, rows = 0.0, (.21, .19, .18, .165, .155, .15, .135)
    for r, high in enumerate(rows):
        half = .30 - .075 * r / len(rows)
        cuts, x = [0.0], 0.0
        while x < 1.62:
            x += rnd.uniform(.21, .40) * (1.12 - .04 * r) * (.55 if x == 0 and r % 2 else 1)
            cuts.append(min(x, 1.80))
        cuts.append(2.0)
        for a, b in zip(cuts, cuts[1:]):
            if b - a < .1:
                continue
            up = rnd.uniform(-.045, .05) if r == len(rows) - 1 else 0.0
            out = [rnd.uniform(-.022, .022) for _ in range(2)]
            t.add(_rubble((a, y, -half + out[0]), (b, y + high + up, half + out[1]), rnd, sws, .055 if r < len(rows) - 1 else .075, .10, ((1, -1),) if r == 0 else ()))
        y += high
    t.add(m.prism([(-.23, .02), (.23, .02), (.17, y - .16), (-.17, y - .16)], .05, 1.95, "interior", axis="x"))
    return _stand(t)


# ---------------------------------------------------------------- wire
def _half_post(x, s, r, y0, y1, sw, n=8):
    """Half of a round post that stands on the end of a piece; s: which way it bulges."""
    ring = [(x + s * r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    return m.prism(ring, y0, y1, sw, axis="y", smooth=True)


def chainlink():
    """Diamond mesh on steel posts. The diamonds are drawn larger than life, so they show from the street."""
    t = _thing("wall_mesh_chainlink_a", 50, .2, .2)
    W, low, high, step = 3.0, .05, 1.70, .125
    for x, s in ((0, 1), (W, -1)):
        t.add(_half_post(x, s, .032, .045, 1.78, "galv_dark"), _half_post(x, s, .040, 1.78, 1.80, "charcoal"), _half_post(x, s, .10, 0, .045, "concrete"))
    n = int(round((W + high - low) / step))
    for i in range(1, n):
        c = -(high - low) + step * i                          # where the wire would cross the lower edge
        a, b = max(0.0, c), min(W, c + high - low)
        if b - a < .02:
            continue
        for z, flip in ((.0045, False), (-.0045, True)):
            p, q = (a, low + a - c), (b, low + b - c)
            if flip:
                p, q = (W - p[0], p[1]), (W - q[0], q[1])
            t.add(m.bar((*p, z), (*q, z), .0075, "galv"))
    for y in (low, .88, high):                                # the straining wires it is tied to
        t.add(m.tube((0, y, 0), (W, y, 0), .009, "galv_dark", segments=4))
    return _span(_stand(t), W)


def _span(t, long):
    """Stretch the piece by a hair, so that it fills its length exactly."""
    pts = [p for fs in t.nodes.values() for f in fs for p in f.pts]
    lo, hi = min(p[0] for p in pts), max(p[0] for p in pts)
    for fs in t.nodes.values():
        for f in fs:
            f.pts = [((x - lo) * long / (hi - lo), y, z) for x, y, z in f.pts]
    return t


def _stick(a, b, r0, r1, tone, n=4, long=L):
    """A straight thick branch with n sides, sawn off where the piece ends and flat where it lies on the ground."""
    d = m.norm(m.sub(b, a))
    u = m.norm(m.cross(d, (0, 0, 1)))
    v = m.cross(d, u)
    ring = lambda c, r: [m.add(c, m.add(m.mul(u, r * x), m.mul(v, r * y))) for x, y in ((math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n))]
    p, q = ring(a, r0), ring(b, r1)
    solid_ = [p[::-1], q] + [[p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]] for i in range(n)]
    for way, far in (((-1, 0, 0), 0.0), ((1, 0, 0), long), ((0, -1, 0), 0.0)):
        solid_ = _clip(solid_, way, far)
    part = m.new_part()
    return m.outward([m.Face(poly, "bark", tone, "main", False, part) for poly in solid_])


def brush_kraal():
    """Cut thorn branches heaped into a hedge between a few poles, bundle across bundle: nothing sees or walks through it."""
    t = _thing("wall_brush_kraal_a", 45, .35, .40)
    rnd = random.Random(24)
    for x, z, h, lean in ((.30, .02, 1.24, .04), (1.02, -.02, 1.20, -.05), (1.70, .02, 1.26, .03)):
        t.add(m.tube((x, 0, z), (x + lean, h, z), .046, "bark", segments=7, r1=.036))
    thick = lambda y: .20 - .15 * y / .93                     # half the depth of the heap: broad at its foot
    t.add(m.prism([(-.20, 0), (.20, 0), (.05, .93), (-.05, .93)], .03, L - .03, "bark", axis="x", tone=-.46))        # the packed inside, all shade
    shades = (-.30, -.18, -.08, .02, .14)
    for end, way in ((0, 1), (L, -1)):                        # at both ends the butts of the branches in it
        for k, y in enumerate((.07, .20, .33, .46, .59, .72, .85)):
            for q in ((-.55, .55) if k < 5 else (0,)):
                z = q * thick(y) + rnd.uniform(-.015, .015)
                t.add(_stick((end - way * .02, y + rnd.uniform(-.02, .02), z), (end + way * .30, y + rnd.uniform(-.01, .05), z * .6), rnd.uniform(.066, .084), .04, shades[rnd.randrange(4)]))

    def twig(a, b, side, tone):
        u = rnd.uniform(.45, .92)
        root = m.add(a, m.mul(m.sub(b, a), u))
        if not .06 < root[0] < 1.94:
            return
        way = 1 if b[0] > a[0] else -1
        tip = (min(1.99, max(.01, root[0] + way * rnd.uniform(.05, .17))), max(.01, root[1] + rnd.uniform(-.03, .17)), max(-.38, min(.38, root[2] + side * rnd.uniform(.03, .13))))
        t.add(bough(root, tip, .010, .003, "bark", (0, 0, 0), 3, 1, tone))
        if rnd.random() < .45:                                # the long white thorns
            mid = m.mul(m.add(root, tip), .5)
            t.add(bough(mid, m.add(mid, (rnd.uniform(-.05, .05), rnd.uniform(.02, .06), side * .03)), .0055, .0012, "cream", (0, 0, 0), 3, 1))

    for side in (1, -1):
        for layer in (0, 1):
            for r, y in enumerate((.06, .29, .52, .72, .90) if layer == 0 else (.17, .42, .66, .86)):
                for k in range(5):
                    x = -.02 + .51 * k + (.12 if (r + layer) % 2 else 0) + rnd.uniform(-.08, .08)
                    tilt = math.radians(rnd.uniform(14, 36) * (.4 if r + layer == 0 else 1)) * (1 if (r + k + layer) % 2 else -1)
                    way = 1 if rnd.random() < .5 else -1
                    c, sn = math.cos(tilt), math.sin(tilt)
                    for q in range(3):                         # a bundle: branches side by side, not quite in line
                        off, half, turn = .060 * (q - 1), rnd.uniform(.32, .50), rnd.uniform(-.09, .09)
                        mid = (x - sn * off + rnd.uniform(-.07, .07), y + c * off)
                        dx, dy = way * half * (c - sn * turn), way * half * (sn + c * turn)
                        y0, y1 = max(.012, mid[1] - dy), min(1.13, max(.02, mid[1] + dy))
                        z = lambda h, out: side * (thick(min(h, .93)) + out)
                        a, b = (mid[0] - dx, y0, z(y0, .004 + .030 * layer)), (mid[0] + dx, y1, z(y1, .022 + .036 * layer + rnd.uniform(0, .035)))
                        tone = shades[rnd.randrange(5)] + rnd.uniform(-.03, .03) - (.08 if layer == 0 else 0)
                        t.add(_stick(a, b, rnd.uniform(.028, .038) + .006 * (1 - layer), rnd.uniform(.009, .015), tone, 3 + layer))
                        if q == 0 or q == 2 and k % 2:
                            twig(a, b, side, tone)
    for i in range(15):                                       # the crown: branches thrown over the top
        x, way = .07 + .133 * i, 1 if i % 2 else -1
        a, b = (x - way * .22, rnd.uniform(.80, .92), rnd.uniform(-.04, .04)), (x + way * rnd.uniform(.20, .38), rnd.uniform(1.00, 1.17), rnd.uniform(-.12, .12))
        tone = shades[rnd.randrange(5)]
        t.add(_stick(a, b, .030, .008, tone, 3))
        twig(a, b, 1 if i % 3 else -1, tone)
    for i in range(5):                                        # dry grass that has blown in at the foot
        x, z = .2 + .4 * i, (.36, -.34, .33, -.36, .35)[i]
        for k in range(4):
            c = k * 1.6 + i
            t.add(_on_ground(blade([(x + .022 * math.cos(c), 0, z + .012 * math.sin(c)), (x + .04 * math.cos(c), .11, z + .02 * math.sin(c)), (x + .09 * math.cos(c), .19 - .02 * k, z + .03 * math.sin(c))], [.010, .009], "thatch", .4)))
    return _span(_stand(t), L)


def farm_wire():
    """A stock fence: wooden posts, six strands, the upper two barbed, and droppers that keep the strands apart."""
    t = _thing("wall_wire_farm_a", 50, .2, .22)
    W, r = 3.0, .065
    for x, s in ((0, 1), (W, -1)):
        t.add(_half_post(x, s, r, 0, 1.20, "bark"), _half_post(x, s, r * .72, 1.200, 1.225, "wood"))
    rows = (.16, .34, .52, .70, .89, 1.08)
    for i, y in enumerate(rows):
        t.add(m.tube((0, y, 0), (W, y, 0), .0068, "galv", segments=4))
        for x, s in ((0, 1), (W, -1)):                        # staples
            t.add(m.box(*sorted((x + s * .024, x + s * (r + .012))), y - .012, y + .012, -.012, .012, "galv_dark"))
        if i > 3:
            for k in range(20):
                x = .075 + .15 * k
                t.add(m.bar((x - .012, y - .026, -.014), (x + .012, y + .026, .014), .0042, "galv"), m.bar((x + .012, y - .026, .014), (x - .012, y + .026, -.014), .0042, "galv"))
    for x in (.75, 1.5, 2.25):
        t.add(m.box(x - .017, x + .017, .06 if x != 1.5 else 0, 1.14 if x != 1.5 else 1.20, -.014, .014, "wood_dark" if x != 1.5 else "tank_green"))
        if x == 1.5:                                          # in the middle a steel standard, driven into the ground
            t.add(m.box(x - .005, x + .005, 0, 1.20, .010, .040, "tank_green"))
        for y in rows:
            t.add(m.box(x - .040, x + .040, y - .007, y + .007, -.036, .036 if x != 1.5 else .064, "galv"))
    return _stand(t)


# ---------------------------------------------------------------- garden walls
def brick_low():
    """The low face-brick wall along the pavement: a wider foot, six rows, a row on end and a cement coping."""
    t = _thing("wall_brick_low_a", 40, .4, .26)
    row = .135
    t.add(brick_box(0, L, 0, row, -.135, .135, seed=3, share=.45), brick_box(0, L, row, 6 * row, -.11, .11, seed=23, share=.36))
    y0, y1 = 6 * row, 6 * row + .125
    ends = [("mortar", [m.rect(.004, .004, .216, .018)])]
    t.add(solid(m.rect(0, y0, L, y1), "brick", paint=soldiers(.003, L - .003, y0 + .003, y1 - .003, 18), behind=soldiers(.003, L - .003, y0 + .003, y1 - .003, 18), z0=-.11, z1=.11, inside="brick", ends=ends))
    t.add(m.prism([(-.142, y1), (.142, y1), (.142, y1 + .032), (.020, y1 + .062), (-.020, y1 + .062), (-.142, y1 + .032)], 0, L, "concrete", axis="x"))
    return _stand(t)


def precast_broken():
    """The precast wall after a car has been through it: the upper slabs gone, one snapped, the pieces at its foot."""
    t = _thing("wall_precast_broken_a", 40, .35, .28)
    t.add(_precast_post(0.0))
    for i in range(3):
        t.add(_back(m.box(.15, 2.0, .30 * i, .30 * (i + 1), -.032, .032, "concrete", bevel=.014, tone=.025 if i % 2 else -.025), "concrete_dark"))
    y = .90                                                   # the fourth has snapped, the fifth left a stump in its post
    snap = [(.15, y), (1.16, y), (1.09, y + .07), (1.13, y + .12), (.98, y + .19), (1.01, y + .24), (.90, y + .30), (.15, y + .30)]
    stump = [(.15, y + .30), (.52, y + .30), (.44, y + .38), (.47, y + .43), (.33, y + .52), (.29, y + .60), (.15, y + .60)]
    for ring, tone in ((snap, .025), (stump, -.025)):
        t.add(_back(m.prism(ring, -.032, .032, "concrete", axis="z", tone=tone), "concrete_dark"))
    for a, b in (((1.05, y + .06, 0), (1.27, y + .045, .02)), ((.93, y + .235, 0), (1.17, y + .20, -.03)), ((.38, y + .43, 0), (.60, y + .47, .03))):         # the wires that ran through them
        t.add(m.path_tube([a, m.add(m.mul(m.add(a, b), .5), (0, .015, 0)), b], .006, "tile_dark", sides=5))
    lean = m.prism([(-.45, 0), (.40, 0), (.46, .10), (.36, .16), (.42, .30), (-.45, .30)], -.032, .032, "concrete", axis="z", bevel=.006, smooth=False)
    m.rotate(m.rotate(lean, "z", 74), "x", -13)               # a piece that stands against what is left
    low = min(p[1] for f in lean for p in f.pts)
    m.move(lean, 1.62, -low, 0)
    back = min(p[2] for f in lean for p in f.pts if p[1] < .92)
    t.add(m.move(lean, 0, 0, .036 - back))
    top = [(-.52, 0), (.36, 0), (.42, .08), (.34, .15), (.37, .24), (.18, .33), (-.10, .39), (-.30, .33), (-.52, .22)]
    flat = m.rotate(m.prism(top, -.032, .032, "concrete", axis="z", bevel=.010, smooth=False), "x", -84)          # the rounded top slab, face up on the ground
    m.rotate(flat, "y", 14)
    t.add(m.move(flat, .74, -min(p[1] for f in flat for p in f.pts), .60))
    for i, (x, z, r) in enumerate(((.42, .20, .085), (.66, .13, .05), (1.02, .18, .10), (1.22, .33, .06), (1.34, .15, .07), (1.12, -.16, .08), (1.42, -.22, .055), (.80, -.15, .045), (.30, .36, .04), (1.44, .50, .05), (1.74, .52, .038))):
        t.add(stone((x, r * .50, z), (r, r * .62, r * .82), ("concrete", "concrete", "concrete_dark"), 12, 40 + i, .24, None, i * 47))
    for x, z in ((.10, .16), (1.88, .10), (1.86, -.11)):
        for k in range(5):
            c = k * 1.3 + x
            t.add(_on_ground(blade([(x + .024 * math.cos(c), 0, z + .024 * math.sin(c)), (x + .035 * math.cos(c), .13, z + .035 * math.sin(c)), (x + .075 * math.cos(c), .22 - .025 * k, z + .075 * math.sin(c))], [.011, .010], ("leaf", "thatch", "lime")[k % 3], .4)))
    return _stand(t)


# ---------------------------------------------------------------- gates
def _spear(x, y0, y1, w=.010, sw="charcoal"):
    """A square bar with a flat spear point."""
    return m.box(x - w, x + w, y0, y1 - .075, -w, w, sw) + m.prism([(x - .009, y1 - .080), (x + .009, y1 - .080), (x + .024, y1 - .045), (x, y1), (x - .024, y1 - .045)], -.006, .006, sw)


def gate_small():
    """The gate for people beside the drive: bars with spear points, a row of rings, a latch. It opens on its left post."""
    t = _thing("wall_gate_pedestrian_a", 45, .25, .24)
    sw = "charcoal"
    for x0 in (0.0, .94):
        t.add(m.box(x0, x0 + .06, .03, 1.76, -.03, .03, sw), m.lathe([(0, 1.755), (.0424, 1.755), (0, 1.80)], 4, sw, at=(x0 + .03, 0, 0), smooth=False, phase=45, exact=True))
        t.add(m.box(x0, x0 + .06, 0, .03, -.055, .055, "concrete"))
    a, b = .082, .922
    leaf = []
    for x0 in (a, b - .034):
        leaf += m.box(x0, x0 + .034, .08, 1.52, -.017, .017, sw)
    rails = (.10, .70, .86, 1.44)
    for y in rails:
        leaf += m.box(a + .030, b - .030, y, y + .030, -.015, .015, sw)
    n = 6
    for i in range(n):
        x = a + .034 + (b - a - .068) * (i + .5) / n
        leaf += m.box(x - .009, x + .009, .12, .71, -.009, .009, sw) + _spear(x, .88, 1.70 if i in (2, 3) else (1.66 if i in (1, 4) else 1.62), .009)
        leaf += _ring(x, .795, 0, .0585, .0085, sw, "z", 12, 5)
    leaf += m.box(b - .137, b - .028, .93, 1.09, -.030, .030, "galv_dark", bevel=.006)                       # lock box, handles, bolt
    for s in (1, -1):
        leaf += m.path_tube([(b - .072, 1.04, s * .026), (b - .072, 1.04, s * .062), (b - .16, 1.04, s * .062)], .0085, "steel", sides=7, up=(0, 1, 0))
    leaf += m.box(b - .003, .948, .985, 1.015, -.008, .008, "steel")
    for y in (.30, 1.28):
        leaf += m.lathe([(0, y - .045), (.015, y - .045), (.015, y + .045), (0, y + .045)], 10, "steel", at=(.071, 0, 0)) + m.box(.071, a + .004, y - .02, y + .02, -.009, .009, "steel")
        t.add(m.box(.056, .0790, y - .062, y - .046, -.010, .010, "steel"))
    t.part("leaf", (.071, .08, 0), leaf)
    return _stand(t)


def gate_double():
    """Two leaves that swing on heavy steel posts, higher to the middle, with sheet steel below against dogs."""
    t = _thing("wall_gate_swing_a", 45, .3, .24)
    W, sw, post = 3.0, "charcoal", .10
    for x0 in (0.0, W - post):
        t.add(m.box(x0, x0 + post, .035, 1.72, -.05, .05, sw), m.lathe([(0, 1.715), (.0706, 1.715), (0, 1.79)], 4, sw, at=(x0 + .05, 0, 0), smooth=False, phase=45, exact=True))
        t.add(m.box(x0, x0 + post, 0, .035, -.085, .085, "concrete"))
    t.add(m.box(1.40, 1.60, 0, .030, -.09, .09, "concrete"))    # the block the bolt drops into
    line = lambda x: 1.36 + .34 * math.sin(math.pi / 2 * min(1.0, max(0.0, (x - .13) / 1.36))) ** 1.4
    for name, flip in (("left", False), ("right", True)):
        a, b = .135, 1.492
        leaf = m.box(a, a + .045, .07, line(a) + .02, -.0275, .0275, sw) + m.box(b - .045, b, .07, line(b) + .02, -.0275, .0275, sw)
        for y in (.07, .56):
            leaf += m.box(a + .04, b - .04, y, y + .042, -.0258, .0258, sw)
        xs = [a + .02 + (b - a - .04) * i / 12 for i in range(13)]
        leaf += m.prism([(x, line(x) - .021) for x in xs] + [(x, line(x) + .021) for x in xs[::-1]], -.0250, .0250, sw, smooth=False)
        leaf += m.box(a + .04, b - .04, .108, .565, -.005, .005, "galv_dark")
        for i in range(5):                                    # ribs pressed into the sheet
            x = a + .045 + (b - a - .09) * (i + .5) / 5
            leaf += m.prism([(x, -.026), (x + .050, 0), (x, .026), (x - .050, 0)], .108, .565, "galv_dark", axis="y")
        for i in range(9):
            x = a + .045 + (b - a - .09) * (i + .5) / 9
            top = line(x) + .13
            leaf += _spear(x, .59, top, .0095)
        for y in (.26, 1.16):
            leaf += m.lathe([(0, y - .055), (.018, y - .055), (.018, y + .055), (0, y + .055)], 10, "steel", at=(.1185, 0, 0)) + m.box(.1185, a + .004, y - .025, y + .025, -.012, .012, "steel")
            lug = m.box(post - .004, .1225, y - .075, y - .056, -.012, .012, "steel")
            t.add(lug if not flip else m.move(m.mirror_x(lug), W))
        if name == "left":                                    # the drop bolt, and a chain with a padlock round both
            leaf += m.tube((b - .022, .018, .042), (b - .022, .52, .042), .009, "steel", segments=7) + m.tube((b - .022, .50, .042), (b - .072, .50, .052), .008, "steel", segments=6) + m.box(b - .044, b, .20, .225, .0268, .055, "steel") + m.box(b - .044, b, .40, .425, .0268, .055, "steel")
        else:
            leaf += m.box(b - .085, b - .004, .98, 1.05, .020, .052, "steel", bevel=.005) + m.lathe([(0, .012), (.022, .012), (.022, .06), (0, .06)], 10, "steel", at=(b - .045, 1.015, 0), axis="z")
        if flip:
            leaf = m.move(m.mirror_x(leaf), W)
        t.part(name, (W - .1185 if flip else .1185, .07, 0), leaf)
    return _stand(t)


# ---------------------------------------------------------------- homes
def row_rooms():
    """Three rooms to let in one row behind the house, each with its own door, window and step, under one iron roof."""
    t = m.Thing("home_row_rooms_a", smooth_angle=45, ao_reach=.55, ao_strength=.34)
    X, Z, H0, H1 = 4.5, 1.5, 2.20, 2.56
    foot = lambda w: [("maroon", [m.rect(0, 0, w, .28)])]
    paint = {k: (foot(2 * X if k in ("front", "back") else 2 * Z), ()) for k in ("front", "back", "left", "right")}
    t.add(m.walls(-X, X, 0, H0, -Z, Z, "cream", paint=paint, levels=(.5,)))
    t.add(m.prism([(-Z, H0), (Z, H0), (Z, H1 + .03), (-Z, H0 + .03)], -X, X, "cream", axis="x"))
    rise = (H1 - H0) / (2 * Z)
    fz, bz = Z + .42, -Z - .20
    high, low = H1 + .42 * rise + .035, H0 - .20 * rise + .035
    t.add(_sheet(-X - .16, X + .16, (fz, high), (bz, low), "galv", pitch=.36))
    t.add(m.box(-X - .20, X + .20, high - .15, high + .002, fz - .07, fz + .035, "sign_white"))
    for x in (-X - .20, X + .15):
        t.add(m.prism([(bz, low - .12), (fz - .05, high - .14), (fz - .05, high + .05), (bz, low + .05)], x, x + .05, "sign_white", axis="x"))
    looks = (("teal", "tank_green", "pink"), ("red", "maroon", "yellow"), ("blue", "navy", "lime"))
    back = []
    for i, (door, deep, cloth) in enumerate(looks):
        c = 3.0 * (i - 1)
        a, b = c - 1.10, c - .28
        for x0, x1, y0, y1 in ((a - .08, b + .08, 2.12, 2.20), (a - .08, a, 0, 2.12), (b, b + .08, 0, 2.12)):
            t.add(m.box(x0, x1, y0, y1, Z - .01, Z + .08, "sign_white"))
        t.add(m.box(a, b, .09, 2.12, Z - .01, Z + .035, door))
        for y0, y1 in ((.28, .92), (1.12, 1.94)):
            t.add(m.box(a + .13, b - .13, y0, y1, Z + .025, Z + .062, deep, bevel=.010))
        t.add(m.box(b - .12, b - .05, 1.00, 1.10, Z + .02, Z + .09, "steel"))
        t.add(m.box(a - .18, b + .18, 0, .10, Z - .01, Z + .60, "concrete", bevel=.02))
        t.add(hang(sash(c + .28, 1.02, c + 1.18, 1.96, bars=4, curtain=cloth), "front", Z, 0))
        t.add(m.box(c - .10, c + .06, 1.90, 2.04, Z - .01, Z + .12, "lamp_white", bevel=.03))
        t.add(m.box(c - .09, c + .05, 1.38, 1.60, Z - .01, Z + .085, "sign_white", bevel=.012), m.box(c - .055, c + .015, 1.50, 1.56, Z + .07, Z + .115, "charcoal"))        # its own meter
        back += sash(-c - .72, 1.50, -c - .12, 1.92, panes=1) + vent(-c + .75, 1.86) + vent(-c + .75, .42)
    for x, sw, seed, r in ((-4.22, "yellow", 4, .14), (1.62, "sky", 9, .15), (4.30, "brick_light", 6, .13)):
        t.add(pot_plant(x, Z + .30, seed=seed, pot=sw, r=r))
    basin = [(0, 0), (.24, 0), (.33, .22), (.30, .24), (.23, .06), (0, .06)]
    t.add(m.lathe(basin, 12, "teal", at=(-1.62, 0, Z + .42)))
    # behind: high windows, air bricks, one gutter with a pipe at each end
    back += m.box(-X - .16, X + .16, low - .12, low - .03, .18, .28, "galv_dark") + downpipe(-4.2, low - .08, .23, "galv_dark") + downpipe(4.2, low - .08, .23, "galv_dark")
    t.add(hang(back, "back", -Z))
    # the tap that all three share, over a drain, at the end wall
    side = m.tube((.55, 0, .05), (.55, .92, .05), .022, "galv_dark", segments=6) + m.path_tube([(.55, .88, .03), (.55, .89, .19), (.55, .80, .21)], .024, "ochre", sides=6) + drain(.55)
    side += m.box(.50, .60, .93, .955, .09, .13, "red") + m.box(.54, .56, .89, .94, .10, .12, "ochre") + vent(-.7, 1.9) + vent(.0, 1.9)
    t.add(hang(side, "left", X), hang(vent(-.6, 1.9) + vent(.6, 1.9), "right", -X))
    t.add(_dish(X + .28, 2.10, -.70, 8))
    return t.settle()


def half_built():
    """A house on its slab: some walls up to the roof, some still in steps, the steel frames in place, sand and bricks waiting."""
    t = m.Thing("home_halfbuilt_a", smooth_angle=40, ao_reach=.6, ao_strength=.32)
    X, Z, base, thick, row = 3.6, 2.5, .20, .10, .125
    t.add(m.box(-X - .22, X + .22, 0, base, -Z - .22, Z + .22, "concrete", bevel=.02))

    def wall(ring, holes=(), share=.12, seed=1, inside_share=.05):
        full = list(ring)
        keep = [(min(p[0] for p in h) - .07, min(p[1] for p in h) - .08, max(p[0] for p in h) + .07, max(p[1] for p in h) + .20) for h in holes]
        within = lambda x, y: m._inside((x, y), [full])
        x0, x1, y1 = min(p[0] for p in full), max(p[0] for p in full), max(p[1] for p in full)
        look = lambda k, q: bricks(x0, x1, 0, y1, keep, within, k, lay=.44, course=row, seed=q)
        return solid(full, "brick", holes, look(share, seed), z0=-thick, z1=thick, inside="brick", behind=look(inside_share, seed + 3))

    def stairs_down(x, y, steps, dx=.44, dy=2 * row):
        """The stepped edge of a wall that is not finished: from (x, y) down along +x."""
        out = [(x, y)]
        for _ in range(steps):
            x, y = x + dx, y - dy
            out += [(x, y + dy), (x, y)]
        return out

    h = 20 * row
    window = lambda a, b, c=.875, d=2.0: m.rect(a, c, b, d)
    # in front: finished on the left, going down in steps on the right; the doorway cuts right down to the slab
    door = (-.70, .20, 2.125)
    front = [(-X, 0), (door[0], 0), (door[0], door[2]), (door[1], door[2]), (door[1], 0), (X, 0), (X, h - 10 * row)] + stairs_down(X - 5 * .44, h, 5)[::-1][1:] + [(-X, h)]
    parts = [("front", 0, Z - thick, wall(front, [window(-2.9, -1.5)], seed=2), [(-2.9, -1.5, .875, 2.0)])]
    rear = [(-X, 0), (X, 0), (X, h), (-X, h)]
    parts.append(("back", 0, -Z + thick, wall(rear, [window(-2.6, -1.6), window(-.5, .1, 1.5), window(1.4, 2.8)], seed=5), [(-2.6, -1.6, .875, 2.0), (-.5, .1, 1.5, 2.0), (1.4, 2.8, .875, 2.0)]))
    zi = Z - 2 * thick
    gable = [(-zi, 0), (zi, 0), (zi, h)] + [q for i in range(5) for q in ((zi - .22 - .44 * i, h + row * i), (zi - .22 - .44 * i, h + row * (i + 1)))] + [q for i in range(5)[::-1] for q in ((-zi + .22 + .44 * i, h + row * (i + 1)), (-zi + .22 + .44 * i, h + row * i))] + [(-zi, h)]
    parts.append(("left", -X + thick, 0, wall(gable, [window(-.6, .6)], seed=8), [(-.6, .6, .875, 2.0)]))
    low = [(-zi, 0), (zi, 0), (zi, h)] + [(zi - .66, h), (zi - .66, h - 2 * row), (zi - 1.10, h - 2 * row), (zi - 1.10, h - 5 * row), (zi - 1.76, h - 5 * row), (zi - 1.76, h - 8 * row), (zi - 2.64, h - 8 * row), (zi - 2.64, h - 10 * row), (-zi, h - 10 * row)]
    parts.append(("right", X - thick, 0, wall(low, seed=11), []))
    for side, x, z, fs, holes in parts:
        for a, b, c, d in holes:                              # frames in red primer, and a cement beam over each
            fs += m.frame(a + .045, b - .045, c + .045, d - .045, -.055, .055, .048, "maroon")
            k = 2 if b - a > .8 else 1
            for i in range(1, k + 1):
                q = a + (b - a) * i / (k + 1)
                if k > 1 or b - a > .8:
                    fs += m.box(q - .018, q + .018, c + .04, d - .04, -.03, .03, "maroon")
            if d - c > .8:
                fs += m.box(a + .04, b - .04, d - .32, d - .285, -.029, .029, "maroon")
            fs += m.box(a - .16, b + .16, d, d + .125, -thick - .022, thick + .022, "concrete")
        if side == "front":
            a, b, d = door
            fs += m.prism([(a - .002, 0), (a + .045, 0), (a + .045, d - .045), (b - .045, d - .045), (b - .045, 0), (b + .002, 0), (b + .002, d), (a - .002, d)], -.06, .06, "maroon") + m.box(a - .16, b + .16, d, d + .125, -thick - .022, thick + .022, "concrete")
        if side in ("left", "right"):
            m.rotate(fs, "y", 90 if side == "right" else -90)
        t.add(m.move(fs, x, base, z))
    # the wall between the rooms has only been started
    inner = [(-zi, 0), (.35, 0), (.35, 6 * row), (-.09, 6 * row), (-.09, 9 * row), (-.75, 9 * row), (-.75, 13 * row), (-1.41, 13 * row), (-1.41, 16 * row), (-zi, 16 * row)]
    t.add(m.move(m.rotate(wall(inner, share=.06, seed=14), "y", -90), .75, base, 0))
    # sand, with the spade in it, bricks on a pallet, cement under a sheet, a plank walk on drums
    rnd = random.Random(6)
    t.add(_mound(2.55, 0, Z + 1.35, lambda a: .95 + .06 * math.sin(3 * a + 1), lambda a, q: .62 * _peak(q) * (1 + .06 * math.sin(3 * a) * q) + .004, "sand", 8, 26, lambda a, q: rnd.uniform(-.02, .03)))
    spade = m.prism([(-.11, .30), (-.12, .14), (-.08, .04), (0, -.02), (.08, .04), (.12, .14), (.11, .30)], -.012, .012, "steel") + m.tube((0, .26, 0), (0, 1.0, 0), .021, "wood", segments=7) + m.tube((-.08, 1.02, 0), (.08, 1.02, 0), .021, "wood", segments=7)
    t.add(m.move(m.rotate(m.rotate(spade, "z", 12), "x", -9), 2.35, .42, Z + 1.35))
    px, pz = -2.75, Z + 1.05
    for z in (-.42, 0, .42):
        t.add(m.box(px - .52, px + .52, 0, .11, pz + z - .05, pz + z + .05, "wood"))
    for k in range(6):
        for i in range(4):
            if k == 5 and i == 3:
                continue
            q = -.5 + .25 * i
            fs = m.prism(m.rect(pz - .45, 0, pz + .45, .12), px + q + .004, px + q + .246, ("brick", "brick_light", "brick", "brick_dark")[(k * 3 + i) % 4], axis="x")
            t.add(m.move(fs, 0, .105 + .12 * k, 0))
    for i, (x, z, a) in enumerate(((-1.72, Z + .95, 25), (-1.56, Z + 1.18, -40), (-1.78, Z + 1.32, 70))):
        t.add(m.move(m.rotate(m.box(-.12, .12, 0, .08, -.055, .055, ("brick", "brick_light", "brick_dark")[i]), "y", a), x, 0, z))
    for i, (x, y, z, a) in enumerate(((1.95, 0, -.9, 0), (1.95, .15, -.88, 4), (2.42, 0, -.92, 3), (2.18, .30, -.9, -5))):         # cement in paper bags, indoors
        t.add(m.move(m.rotate(m.box(-.21, .21, 0, .155, -.32, .32, "mortar", bevel=.05, tone=.05 * (i % 2)), "y", a), x, base - .003 + y, z))
    for x in (1.15, 3.05):                                    # the plank walk along the wall that is being laid
        t.add(m.lathe([(0, 0), (.28, 0), (.28, .28), (.295, .30), (.28, .32), (.28, .58), (.295, .60), (.28, .62), (.28, .86), (0, .86)], 12, "blue" if x < 2 else "teal", at=(x, 0, Z + .56)))
    for i in range(2):
        t.add(m.box(.70, 3.50, .855, .895, Z + .33 + .24 * i, Z + .555 + .24 * i, "wood", tone=.05 * i))
    return t.settle()


THINGS = {
    "wall_stone_kraal_a": stone_kraal, "wall_brush_kraal_a": brush_kraal, "wall_mesh_chainlink_a": chainlink, "wall_wire_farm_a": farm_wire,
    "wall_brick_low_a": brick_low, "wall_precast_broken_a": precast_broken, "wall_gate_pedestrian_a": gate_small, "wall_gate_swing_a": gate_double,
    "home_row_rooms_a": row_rooms, "home_halfbuilt_a": half_built,
}
