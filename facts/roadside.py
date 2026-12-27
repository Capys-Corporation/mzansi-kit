"""More road: gravel tiles, squares, parking, the taxi rank, the circle, the low bridge and what stands beside a road.

A gravel tile is as large as a tar tile and joins on in the same places: the road is 7 m wide, the ground beside it is
0.15 m up, level with the pavement. So the side without a road meets the paved side of any tile at the same height, and
road_tile_join_a leads from tar to gravel. The wheel ruts of all gravel tiles lie at the same places on the side:
"""
from facts.road import ROAD_Y, PAVE_Y, TILE, _tile

RUTS = (0.90, 2.42)        # the middle of each rut from the middle of the road: where the wheels of a car in its lane run
RUT, RIM = 0.18, 0.36      # half the flat bottom of a rut, and where the loose gravel beside it is level again
LOOSE_Y = 0.070            # the loose gravel between the ruts; the bottom of a rut is at ROAD_Y, like tar
GRAVEL_HALF, BANK = 3.5, 0.60

# from, to (metres from the middle of the side), height at both, colour: one half, the other half is its mirror
GRAVEL_SIDE = tuple((a, b, ya, yb, sw) for a, b, ya, yb, sw in (
    (0.0, 0.54, LOOSE_Y, LOOSE_Y, "brick_light"), (0.54, 0.72, LOOSE_Y, ROAD_Y, "brick_light"), (0.72, 1.08, ROAD_Y, ROAD_Y, "brick_light"),
    (1.08, 1.26, ROAD_Y, LOOSE_Y, "brick_light"), (1.26, 2.06, LOOSE_Y, LOOSE_Y, "brick_light"), (2.06, 2.24, LOOSE_Y, ROAD_Y, "brick_light"),
    (2.24, 2.60, ROAD_Y, ROAD_Y, "brick_light"), (2.60, 2.78, ROAD_Y, LOOSE_Y, "brick_light"), (2.78, 3.50, LOOSE_Y, LOOSE_Y, "brick_light"),
    (3.50, 4.10, LOOSE_Y, PAVE_Y, "brick_light"), (4.10, 6.00, PAVE_Y, PAVE_Y, "thatch")))


def _ground(title, gravel=(), tar=(), high=PAVE_Y, most=2600, river=()):
    return dict(title=title, size=(TILE, high, TILE), kind="furniture", front=None, gravel=gravel, tar=tar, river=river, look=(24, 44), side="top", most=most)


FACTS = {
    "road_tile_gravel_straight_a": _ground("Gravel road: straight", ("+x", "-x"), high=.45),
    "road_tile_gravel_corner_a": _ground("Gravel road: corner", ("-x", "+z"), high=.45),
    "road_tile_gravel_tee_a": _ground("Gravel road: T-junction", ("+x", "-x", "+z"), high=.45, most=3000),
    "road_tile_join_a": _ground("Road: tar to gravel", ("-x",), ("+x",), high=.45),
    "road_tile_pavement_a": _tile("Paved square", ()),
    "road_tile_dirt_a": _ground("Bare earth", high=.45),
    "road_tile_parking_a": _tile("Parking bays", ("+z",)),
    "road_tile_rank_a": _tile("Taxi rank bays", ("+x", "-x")),
    "road_tile_end_a": _tile("Road: turning circle", ("+z",)),
    "road_tile_roundabout_a": dict(_tile("Traffic circle", ("+x", "-x", "+z", "-z")), size=(TILE, .85, TILE)),
    # its sides at +z and -z are open where the river runs: 4.6 m of water at 0.06 m
    "road_tile_bridge_low_a": _ground("Low-water bridge", ("+x", "-x"), high=1.54, most=3600, river=("+z", "-z")),
    "road_pothole_a": dict(title="Pothole", size=(1.20, .055, 1.00), kind="prop", front=None, look=(24, 40), side="top"),
    "road_marker_post_a": dict(title="Road edge post", size=(.19, 1.02, .19), kind="prop", front=("lamp_red", "lamp_white"), look=(28, 12)),
    "road_barrier_concrete_a": dict(title="Concrete road barrier", size=(3.00, .81, .61), kind="prop", front=None, look=(34, 16)),
    "road_guardrail_a": dict(title="Steel guardrail", size=(4.00, .84, .42), kind="prop", front=("galv", "wood"), look=(30, 14)),
}
