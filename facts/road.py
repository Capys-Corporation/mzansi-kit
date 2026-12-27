"""Road tiles, the cone and the barrier board.

One tile is 12 x 12 m: two lanes of 3.5 m, a 0.2 m kerb and 2.3 m of pavement on each side.
The bottom of a tile is the ground (y = 0). The driving surface is 0.02 m up, so cars can stand
on the ground; the pavement is 0.15 m up. Markings after the SADC manual: white centre and stop
lines, a yellow line on the left edge of each direction, traffic keeping left.
"""

TILE = 12.0
ROAD_HALF = 3.5            # centre of the road to the face of the kerb
KERB = 0.20
ROAD_Y = 0.02
PAVE_Y = 0.15
EDGE_LINE = (3.15, 3.25)   # the yellow line, measured from the centre of the road
LINE_HALF = 0.05

# What every side of a tile must look like, from one end of the side to the other (metres from its
# middle): from, to, height, colour. Both kinds read the same backwards, so tiles join any way round.
OPEN_SIDE = (
    (-6.00, -3.70, PAVE_Y, "concrete"), (-3.70, -3.50, PAVE_Y, "white"),
    (-3.50, -3.25, ROAD_Y, "charcoal"), (-3.25, -3.15, ROAD_Y, "yellow"), (-3.15, 3.15, ROAD_Y, "charcoal"),
    (3.15, 3.25, ROAD_Y, "yellow"), (3.25, 3.50, ROAD_Y, "charcoal"),
    (3.50, 3.70, PAVE_Y, "white"), (3.70, 6.00, PAVE_Y, "concrete"))
CLOSED_SIDE = ((-6.00, 6.00, PAVE_Y, "concrete"),)


def _tile(title, roads):
    return dict(title=title, size=(TILE, PAVE_Y, TILE), kind="tile", front=None, roads=roads,
                look=(24, 44), side="top")


FACTS = {
    "road_tile_straight_a": _tile("Road: straight", ("+x", "-x")),
    "road_tile_corner_a": _tile("Road: corner", ("-x", "+z")),
    "road_tile_tee_a": _tile("Road: T-junction", ("+x", "-x", "+z")),
    "road_tile_cross_a": _tile("Road: crossroads", ("+x", "-x", "+z", "-z")),
    "road_tile_crossing_a": _tile("Road: crossing", ("+x", "-x")),
    "road_cone_a": dict(title="Traffic cone", size=(0.400, 0.750, 0.400), kind="prop", front=None, look=(30, 18)),
    "road_barrier_a": dict(title="Barrier board", size=(2.00, 1.04, 0.550), kind="prop",
                           front=("sign_red", "galv_dark"), look=(30, 16)),
}
