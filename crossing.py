"""One picture of a small crossing laid out from the road tiles, with signs, lamps, the shelters,
power poles and the minibus taxi on it. Traffic keeps left.

    blender -b --factory-startup -P crossing.py -- [--out out] [--quick]
"""
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import preview  # noqa: E402
from facts import road  # noqa: E402

P, R = road.PAVE_Y, road.ROAD_Y

# name, x, z, turn, height the thing stands on
TILES = [
    ("road_tile_cross_a", 0, 0, 0, 0), ("road_tile_crossing_a", -12, 0, 0, 0), ("road_tile_straight_a", 12, 0, 0, 0),
    ("road_tile_straight_a", 0, -12, 90, 0), ("road_tile_straight_a", 0, 12, 90, 0),
]
THINGS = [
    # a 4-way stop on the left of each approach, facing the driver who comes to it
    ("sign_stop_fourway_a", 5.35, 4.35, 90, P), ("sign_stop_fourway_a", -5.35, -4.35, -90, P),
    ("sign_stop_fourway_a", -4.35, 5.35, 0, P), ("sign_stop_fourway_a", 4.35, -5.35, 180, P),
    ("sign_speed_60_a", 16.4, 4.4, 90, P), ("sign_warn_people_a", -17.2, -4.4, -90, P),
    ("sign_warn_hump_a", -4.4, 16.0, 0, P), ("sign_reserve_minibus_a", -6.6, 4.4, -90, P),
    # lamps, their arms over the road
    ("street_light_road_a", 9.0, -4.0, 0, P), ("street_light_road_a", -8.6, 4.0, 180, P),
    ("street_light_road_a", 4.0, -12.5, -90, P),
    # power poles 12 m apart, so the lines join, running over the road that leads away
    ("street_pole_wood_a", -18, -6.9, 0, 0), ("street_pole_wood_a", -6, -6.9, 0, 0),
    ("street_pole_wood_a", 6, -6.9, 0, 0), ("street_pole_wood_a", 18, -6.9, 0, 0),
    ("street_shelter_bus_a", 13.2, -4.75, 0, P), ("street_bin_wheelie_a", 15.8, -5.3, 8, P),
    ("street_shelter_taxi_a", -14.6, 8.2, 180, 0), ("street_shelter_taxi_a", -8.6, 8.2, 180, 0),
    ("street_rank_queue_a", -8.4, 12.2, 0, 0), ("street_bin_wheelie_a", -18.4, 8.6, 180, 0),
    # one taxi waiting before the zebra crossing, one at the stop line: both on the left of their road
    ("veh_taxi_minibus_a", -17.5, -1.62, 90, R), ("veh_taxi_minibus_a", 8.2, 1.62, -90, R),
    ("road_cone_a", 6.4, 7.2, 0, P), ("road_cone_a", 5.5, 8.6, 0, P), ("road_barrier_a", 4.7, 10.2, 90, P),
    # the neighbours, from the first ten
    ("shop_spaza_house_a", 11.6, -11.6, 0, 0), ("home_state_small_a", -12.6, -12.8, 6, 0),
    ("nature_jacaranda_a", 12.0, 11.0, 0, 0),
]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(ROOT, "out")
    scene = preview.stage(1600, 1000)
    scene.cycles.samples = 12 if "--quick" in argv else 96
    ground = preview.material("soil", preview.linear("sand", 0.55))
    preview.slab(scene, -200, 200, -200, 200, -0.03, ground)
    for name, x, z, turn, y in TILES + THINGS:
        new = preview.bring(out, name, x, z, turn)
        new[0].parent.location.z = y          # Blender's z is up
    bpy.context.view_layer.update()
    # frame the crossing itself: the tiles and about a house height above them
    frame = [preview.bl((x, y, z)) for x in (-17.5, 17.0) for z in (-12.5, 12.5) for y in (0.0, 3.5)]
    preview.fitted_camera(scene, frame, 32, 42, lens=62, margin=0.97)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.66
    scene.render.film_transparent = False
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    scene.render.filepath = os.path.join(out, "previews", "crossing.png")
    bpy.ops.render.render(write_still=True)
    print("PICTURED crossing", flush=True)


main()
