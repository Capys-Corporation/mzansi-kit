"""Road tiles must meet whichever way they are joined. Proved on the built files, and broken on
purpose to show that the check catches it. Needs a finished build."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import check  # noqa: E402
from facts import road  # noqa: E402
from kit import glb, palette  # noqa: E402
from test_check import Broken, model  # noqa: E402

TILES = [name for name, fact in check.THINGS.items() if fact["kind"] == "tile"]
SIDES = ("+x", "-x", "+z", "-z")
STRAIGHT = "road_tile_straight_a"


def profile(name, side):
    _, tris = check.load_glb(model(name))
    return check.side_of_tile(tris["pos"], tris["uv"], side)


def misfit(a, b):
    """Why side a and side b of two tiles would not meet, or None. b is walked the other way."""
    turned = sorted((-p[1], -p[0]) + tuple(p[2:]) for p in b)
    if len(a) != len(turned):
        return "%d pieces against %d" % (len(a), len(turned))
    for p, q in zip(a, turned):
        if max(abs(p[0] - q[0]), abs(p[1] - q[1]), abs(p[2] - q[2])) > 0.001:
            return "a piece from %.3f to %.3f at %.3f meets %.3f to %.3f at %.3f" % (p[:3] + q[:3])
        if p[3] != q[3] or abs(p[4] - q[4]) > 0.02:
            return "%s %.2f meets %s %.2f" % (p[3], p[4], q[3], q[4])
    return None


class Tiles(unittest.TestCase):
    def test_there_are_ten(self):
        self.assertEqual(len(TILES), 10)

    def test_every_side_meets_every_side_of_its_kind(self):
        kinds = {True: [], False: []}
        for name in TILES:
            for side in SIDES:
                kinds[side in check.THINGS[name]["roads"]].append((name, side, profile(name, side)))
        self.assertEqual((len(kinds[True]), len(kinds[False])), (21, 19))
        for sides in kinds.values():
            for name, side, a in sides:
                for other, way, b in sides:
                    with self.subTest("%s %s meets %s %s" % (name, side, other, way)):
                        self.assertIsNone(misfit(a, b))

    def test_a_line_moved_by_two_centimetres_does_not_meet(self):
        a = profile(STRAIGHT, "+x")
        i = next(i for i, p in enumerate(a) if p[3] == "yellow")
        moved = list(a)
        moved[i - 1] = (a[i - 1][0], a[i - 1][1] + 0.02) + a[i - 1][2:]
        moved[i] = (a[i][0] + 0.02,) + a[i][1:]
        self.assertIsNotNone(misfit(a, moved))


def ground(name, side, step=0.05, tile=road.TILE):
    """Height and colour of the ground along one side of a tile, sloping ground too: {place: (height, colour)}."""
    _, tris = check.load_glb(model(name))
    pos, uv = tris["pos"], tris["uv"]
    axis, sign = (0 if side[1] == "x" else 2), (1 if side[0] == "+" else -1)
    along = 2 - axis
    up = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    up = up[:, 1] / np.maximum(np.linalg.norm(up, axis=1), 1e-12)
    out = {}
    for i in np.where(up > 0.3)[0]:
        on = [c for c in range(3) if abs(pos[i, c, axis] - sign * tile / 2) < 0.001]
        if len(on) != 2:
            continue
        a, b = sorted(on, key=lambda c: pos[i, c, along])
        (x0, y0), (x1, y1) = ((float(pos[i, c, along]), float(pos[i, c, 1])) for c in (a, b))
        colour = palette.lookup(*uv[i].mean(axis=0))[0]
        for n in range(int(np.ceil((x0 + tile / 2) / step - 0.5)), int(np.floor((x1 + tile / 2) / step - 0.5)) + 1):
            x = (n + 0.5) * step - tile / 2
            y = y0 + (y1 - y0) * (x - x0) / max(x1 - x0, 1e-9)
            if n not in out or y > out[n][0]:
                out[n] = (y, colour)
    return out


GRAVEL = [name for name, fact in check.THINGS.items() if "gravel" in fact]


class Gravel(unittest.TestCase):
    """The gravel tiles are ground, not kind "tile": their sides are held here."""

    def differs(self, a, b, colours=True):
        n = int(round(road.TILE / 0.05))
        if len(a) != n or len(b) != n:
            return "a gap: %d and %d of %d places" % (len(a), len(b), n)
        for i in range(n):
            p, q = a[i], b[n - 1 - i]           # the neighbour is turned round
            if abs(p[0] - q[0]) > 0.002 or (colours and p[1] != q[1]):
                return "at %.2f m: %.3f %s meets %.3f %s" % ((i + 0.5) * 0.05 - 6, *p, *q)
        return None

    def test_every_gravel_side_meets_every_other(self):
        sides = [(name, side, ground(name, side)) for name in GRAVEL for side in check.THINGS[name]["gravel"]]
        self.assertGreaterEqual(len(sides), 8)
        for name, side, a in sides:
            for other, way, b in sides:
                with self.subTest("%s %s meets %s %s" % (name, side, other, way)):
                    self.assertIsNone(self.differs(a, b))

    def test_the_tar_side_meets_a_tar_road(self):
        tar = profile(STRAIGHT, "+x")
        sides = [(name, side) for name in GRAVEL for side in check.THINGS[name]["tar"]]
        self.assertTrue(sides)
        for name, side in sides:
            with self.subTest("%s %s" % (name, side)):
                self.assertIsNone(misfit(tar, profile(name, side)))

    def test_a_side_without_a_road_is_as_high_as_the_pavement(self):
        for name in GRAVEL:
            fact = check.THINGS[name]
            for side in SIDES:
                if side in fact["gravel"] or side in fact["tar"] or side in fact.get("river", ()):
                    continue
                with self.subTest("%s %s" % (name, side)):
                    level = ground(name, side)
                    self.assertEqual(len(level), int(round(road.TILE / 0.05)))
                    self.assertLess(max(abs(y - road.PAVE_Y) for y, _ in level.values()), 0.002)

    def test_a_rut_five_centimetres_off_is_caught(self):
        a = ground("road_tile_gravel_straight_a", "+x")
        moved = {n: a[max(0, n - 1)] for n in a}
        self.assertIsNotNone(self.differs(a, moved))


class River(unittest.TestCase):
    """The river runs out of its own tile and in under the low bridge, whichever way the tiles are turned."""
    TILE, BRIDGE, WATER = "nature_tile_river_a", "road_tile_bridge_low_a", "nature_tile_water_a"
    differs = Gravel.differs

    def test_the_river_meets_the_bridge_and_itself(self):
        sides = [(name, side, ground(name, side)) for name in (self.TILE, self.BRIDGE) for side in ("+z", "-z")]
        for name, side, a in sides:
            for other, way, b in sides:
                with self.subTest("%s %s meets %s %s" % (name, side, other, way)):
                    self.assertIsNone(self.differs(a, b))

    def test_the_banks_meet_the_pavement(self):
        for side in ("+x", "-x"):
            level = ground(self.TILE, side)
            self.assertEqual(len(level), int(round(road.TILE / 0.05)))
            self.assertLess(max(abs(y - road.PAVE_Y) for y, _ in level.values()), 0.002)

    def test_open_water_lies_as_high_as_the_river(self):
        middle = ground(self.TILE, "+z")[int(road.TILE / 0.05 / 2)]
        for side in SIDES:
            level = ground(self.WATER, side, tile=4)     # three squares to a road tile
            self.assertEqual(len(level), int(round(4 / 0.05)))
            for spot in level.values():
                self.assertLess(abs(spot[0] - middle[0]), 0.002)
                self.assertEqual(spot[1], middle[1])

    def test_a_river_ten_centimetres_aside_is_caught(self):
        a = ground(self.TILE, "+z")
        self.assertIsNotNone(self.differs({n: a[max(0, n - 2)] for n in a}, ground(self.BRIDGE, "+z")))


class BrokenTiles(unittest.TestCase):
    setUp, broken, assertCaught = Broken.setUp, Broken.broken, Broken.assertCaught    # not its tests

    def edit_side(self, pick, change, key="POSITION", name=STRAIGHT):
        def damage(doc, blob, prims):
            for prim in prims:
                pos = glb.view(doc, blob, prim["attributes"]["POSITION"])
                data = glb.view(doc, blob, prim["attributes"][key])
                chosen = np.where(pick(pos.copy()))[0]
                self.assertGreater(len(chosen), 0)
                change(data, chosen)
        return self.broken(damage, name=name)

    def test_yellow_line_moved_on_one_side(self):
        def pick(p):
            return (np.abs(p[:, 0] - 6) < 1e-3) & (np.abs(p[:, 2] - 3.15) < 1e-3)

        def change(pos, chosen):
            pos[chosen, 2] += 0.05
        self.assertCaught(self.edit_side(pick, change), "tile: side +x")

    def test_pavement_lifted_on_a_closed_side(self):
        def pick(p):
            return (np.abs(p[:, 2] - 6) < 1e-3) & (np.abs(p[:, 1] - road.PAVE_Y) < 1e-3)

        def change(pos, chosen):
            pos[chosen, 1] += 0.01
        self.assertCaught(self.edit_side(pick, change), "tile: side +z")

    def test_kerb_in_another_colour(self):
        def pick(p):
            return (np.abs(np.abs(p[:, 2]) - 3.6) < 0.11) & (np.abs(p[:, 0] + 6) < 1e-3)

        def change(uv, chosen):
            uv[chosen] = palette.uv("brick", 0.6)
        self.assertCaught(self.edit_side(pick, change, key="TEXCOORD_0"), "tile: side -x")

    def test_a_road_where_the_table_says_pavement(self):
        _, tris = check.load_glb(model(STRAIGHT))
        turned = tris["pos"][:, :, [2, 1, 0]] * (1, 1, -1)          # a quarter turn: the road now runs along z
        problems = check.check_tile(STRAIGHT, turned, tris["uv"])
        for side in SIDES:
            self.assertCaught(problems, "tile: side %s" % side)

    def test_a_tile_a_little_too_short(self):
        _, tris = check.load_glb(model(STRAIGHT))
        self.assertCaught(check.check_tile(STRAIGHT, tris["pos"] * (0.999, 1, 1), tris["uv"]), "tile: x runs")


del Broken          # its own tests run from test_check.py


if __name__ == "__main__":
    unittest.main()
