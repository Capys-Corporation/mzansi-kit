"""One picture of a road of homes: a painted terrace, an extended small house behind a precast wall, a face-brick
house behind a high wall with a sliding gate, and a modern house behind palisade. Traffic keeps left.

    blender -b --factory-startup -P neighbourhood.py -- [--out out] [--quick]
"""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import preview  # noqa: E402
from facts import FACTS, road  # noqa: E402

P, R = road.PAVE_Y, road.ROAD_Y
LINE = -6.6                                    # the fence line, just behind the pavement


def run(x, *names):
    """Wall pieces one after the other along the fence line, each starting where the last one ends."""
    out = []
    for name in names:
        if isinstance(name, (int, float)):     # a gap to walk or drive through
            x += name
            continue
        out.append((name, x, LINE, 0, 0))
        x += FACTS[name]["length"]
    return out


PRECAST, HIGH, PALE = "wall_precast_panel_a", "wall_high_electric_a", "wall_palisade_a"
THINGS = [("road_tile_straight_a", x, 0, 0, 0) for x in (-30, -18, -6, 6, 18, 30)]
THINGS += [("home_terrace_flat_b", -25.0, -10.8, 0, 0), ("home_terrace_flat_a", -20.0, -10.8, 0, 0),
           ("home_terrace_flat_c", -15.0, -10.8, 0, 0)]
THINGS += [("home_state_extended_a", -7.3, -12.2, 0, 0), ("yard_tank_green_a", -2.6, -14.6, 0, 0),
           ("home_facebrick_a", 4.6, -13.4, 0, 0), ("home_modern_flat_a", 19.4, -12.6, 0, 0)]
THINGS += run(-12.0, PRECAST, PRECAST, PRECAST, 1.2, PRECAST, "wall_precast_post_a")
THINGS += run(-2.2, HIGH, HIGH, "wall_gate_sliding_a", "wall_high_pier_a")
THINGS += run(11.2, PALE, PALE, "wall_palisade_post_a")
THINGS += [("nature_jacaranda_a", -12.2, -16.2, 0, 0), ("nature_jacaranda_a", 11.0, -14.6, 40, 0),
           ("nature_jacaranda_a", 29.6, -15.0, 90, 0),
           ("street_light_road_a", -12.6, -4.0, 0, P), ("street_light_road_a", 11.0, -4.0, 0, P),
           ("street_bin_wheelie_a", -3.0, -5.3, 6, P), ("street_bin_wheelie_a", -21.0, -5.4, -4, P),
           ("veh_car_hatch_a", -14.0, -1.75, 90, R), ("veh_car_suv_a", 6.4, 1.7, -90, R),
           ("veh_bakkie_singlecab_a", 19.6, -1.75, 90, R), ("sign_speed_60_a", -28.4, -4.4, -90, P)]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(ROOT, "out")
    scene = preview.stage(2000, 800)
    scene.cycles.samples = 12 if "--quick" in argv else 96
    preview.slab(scene, -200, 200, -200, 200, -0.03, preview.material("soil", preview.linear("sand", 0.55)))
    lawn = preview.material("lawn", preview.linear("leaf", 0.66))
    for x0, x1 in ((-12.0, -2.3), (-2.0, 10.7), (11.2, 29.0)):
        preview.slab(scene, x0, x1, -17.0, LINE - 0.1, 0.004, lawn)
    for name, x, z, turn, y in THINGS:
        new = preview.bring(out, name, x, z, turn)
        new[0].parent.location.z = y          # Blender's z is up
    bpy.context.view_layer.update()
    frame = [preview.bl((x, y, z)) for x in (-27.0, 26.5) for z in (-13.0, 2.6) for y in (0.0, 4.4)]
    preview.fitted_camera(scene, frame, 20, 19, lens=62, margin=0.98)
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.66
    scene.render.film_transparent = False
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    scene.render.filepath = os.path.join(out, "previews", "neighbourhood.png")
    bpy.ops.render.render(write_still=True)
    print("PICTURED neighbourhood", flush=True)


main()
