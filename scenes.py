"""Small scenes, to show how the things go together. Each is one plain table.

    blender -b --factory-startup -P scenes.py -- [--out out] [--only pavement,parts,school,savanna,feast,coast,farm,room,river,rescue,mine,harbour] [--quick]
        [--frames folder count]          one scene only: pictures for a short film, 15 a second
"""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import preview  # noqa: E402

def house(x, z, wall, gable, roof, front, back="plain", side="window"):
    """A house or shop from the loose parts, 6 x 4 m inside its walls. Every wall starts where its neighbour's side
    ends, so four runs of 3, 2, 3 and 2 walls close up. `x`, `z` is the middle of the house."""
    part = lambda kind: "build_wall_%s_%s" % (kind, "a" if kind in ("shopfront", "shutter") else wall)
    out = [(part(kind), x - 3.1 + 2 * i, z + 2, 0, 0) for i, kind in enumerate(front)]
    out += [(part(back), x + 3.1 - 2 * i, z - 2, 180, 0) for i in range(3)]
    out += [(part(side), x + 3, z + 2.1 - 2 * i, 90, 0) for i in range(2)]
    out += [(part(side), x - 3, z - 2.1 + 2 * i, -90, 0) for i in range(2)]
    out += [("build_floor_a", x - 3 + 2 * i, z + k, 0, -0.02) for i in range(3) for k in (-1, 1)]
    if roof == "flat":
        return out + [("build_roof_flat_a", x + s * -3.0 + s * 2 * i, z + s * 2, 0 if s > 0 else 180, 2.7) for s in (1, -1) for i in range(3)]
    for s in (1, -1):                                     # the slopes lean together 2 m behind the front wall
        out += [("build_roof_%s_a" % roof, x + s * (-4 + 2 * i), z + s * 2, 0 if s > 0 else 180, 2.44) for i in range(4)]
    out += [("build_roof_ridge_a", x - 4 + 2 * i, z, 0, 4.0) for i in range(4)]
    return out + [("build_gable_" + gable, x + 3, z + 2.1, 90, 2.7), ("build_gable_" + gable, x - 3, z - 2.1, -90, 2.7)]


def scatter(name, spots):
    return [(name, x, z, (x * 97 + z * 41) % 360, 0) for x, z in spots]


# things: name, x, z, turn, height.  people: name, x, z, turn, movement, moment (0 to 1), height (if not the ground).
# frame: what the camera holds: x, y and z from and to.  look: camera turn, camera height, lens.
SCENES = {
    "pavement": dict(
        size=(1500, 900), look=(6, 6, 50), ground=("sand", .55), frame=[((-2.35, 2.95), (0, 1.75), (-.6, 1.4)), ((-1.6, 1.6), (3.62, 3.62), (-1.9, -1.9))],
        things=[("shop_spaza_house_a", 0.0, -3.4, 0, 0), ("shop_table_sweets_a", 1.95, 0.35, -12, 0), ("yard_chair_white_a", -1.62, 0.25, 24, 0),
                ("nature_jacaranda_a", -6.4, -5.2, 0, 0), ("street_bin_wheelie_a", 3.6, -0.5, -8, 0), ("yard_tank_green_a", 4.75, -2.7, -10, 0)],
        people=[("people_gogo_a", -1.60, 0.27, 24, "sit", 0.10), ("people_learner_a", -0.45, 1.25, 38, "walk", 0.02),
                ("people_taxi_driver_a", 0.62, 0.55, -8, "wave", 0.09), ("people_trader_a", 2.05, -0.55, -10, "idle", 0.0)]),
    "parts": dict(
        size=(1700, 850), look=(14, 10, 55), ground=("sand", .55), frame=[((-8.2, 8.2), (0, 0), (3.2, 4.4)), ((-8.4, 8.2), (0, 4.9), (-2, 2))],
        things=house(-4.6, 0, "a", "a", "sheet", ("window", "door", "window"))
        + house(4.8, 0, "b", "b", "flat", ("shopfront", "door", "shutter"))
        + [("build_stoep_a", -7.7 + 2 * i, 2.13, 0, -.22) for i in range(3)] + [("build_pillar_a", x, 3.5, 0, 0) for x in (-7.4, -1.9)]
        + [("build_chimney_a", -6.6, -.9, 0, 2.75), ("build_signboard_a", 3.75, 2.24, 0, 2.62), ("build_awning_a", 1.7, 2.12, 0, 2.05),
           ("gear_wheelbarrow_a", .1, 3.6, 60, 0), ("build_wall_window_b", .25, .2, 74, 0), ("street_skip_a", 11.4, 1.2, -70, 0), ("nature_marula_a", -10.6, -4.6, 0, 0), ("gear_broom_grass_a", 7.4, 2.5, 0, 0)],
        people=[("people_builder_a", -.55, 4.3, 30, "wave", .1), ("people_gogo_a", -3.0, 2.9, 20, "idle", .2), ("people_mechanic_a", 5.4, 3.9, -30, "walk", .1)]),
    "school": dict(
        size=(1700, 850), look=(-10, 10, 55), ground=("sand", .55), frame=[((-10.2, 10.2), (0, 5.2), (-7.2, -7.2)), ((-7.0, 6.4), (0, 0), (4.4, 4.4))],
        things=[("school_classroom_brick_a", -3.6, -9.4, 0, 0), ("school_classroom_prefab_a", 7.4, -9.0, -8, 0), ("school_flagpole_a", 1.6, -2.4, 0, 0), ("school_swings_a", -6.6, .2, 24, 0),
                ("school_climbing_frame_a", 5.8, .4, -20, 0), ("school_tuckshop_a", 10.6, -2.4, -34, 0), ("school_taps_a", -11.2, -3.4, 30, 0), ("nature_acacia_a", -13.0, -11.5, 0, 0),
                ("school_bag_a", 3.4, 3.0, 30, 0), ("sport_soccer_ball_a", .6, 3.75, 0, 0), ("street_bench_wood_a", -2.6, -1.0, 0, 0), ("sport_skipping_rope_a", -3.9, 3.4, 0, 0)],
        people=[("people_learner_a", -2.3, 2.6, 60, "run", .1), ("people_child_a", 2.4, 3.2, -50, "run", .5), ("people_teenager_a", 4.2, 2.5, -20, "wave", .1),
                ("people_office_worker_a", -1.0, .6, 10, "idle", .2), ("people_learner_a", -2.25, -.93, 0, "sit", .1)]),
    "savanna": dict(
        size=(1700, 850), look=(8, 3.5, 50), ground=("thatch", .60), frame=[((-8.6, 8.8), (0, 0), (4.4, 4.4)), ((-10, 10), (0, 7.4), (-7, -7))],
        things=[("nature_mountain_flat_a", -30, -330, 0, -1.0), ("nature_acacia_a", -8.6, -8.6, 0, 0), ("nature_baobab_a", 13.5, -17, 0, 0), ("animal_elephant_a", 5.6, -5.2, -48, 0), ("animal_giraffe_a", -5.2, -6.6, 58, 0),
                ("animal_zebra_a", -1.6, -2.2, 68, 0), ("animal_zebra_a", .3, -4.4, 96, 0), ("animal_rhino_a", 1.0, -10.5, -70, 0), ("animal_springbok_a", -5.6, 1.6, 40, 0), ("animal_springbok_a", -4.2, .4, 80, 0),
                ("animal_lion_a", 5.0, 1.6, -34, 0), ("animal_ostrich_a", -9.4, -1.2, 60, 0), ("nature_termite_mound_a", 8.6, -.6, 0, 0), ("nature_rocks_a", 7.6, 2.8, 20, 0), ("animal_guineafowl_a", -1.4, 3.4, 50, 0), ("animal_guineafowl_a", -.7, 3.0, 80, 0)]
        + scatter("nature_grass_tuft_a", [(-7.8, 3.4), (-6.7, 2.9), (-3.0, 2.2), (2.4, 3.6), (3.0, 3.0), (1.2, .4), (-9.0, .8), (9.4, 1.6), (-2.6, -5.4), (3.6, -1.4), (-7.4, -3.0), (6.4, 4.2), (-.2, 1.4), (-4.6, 4.2), (8.8, -4.2), (4.2, 3.8)])),
    "feast": dict(
        size=(1700, 850), look=(-12, 11, 55), ground=("leaf", .66), frame=[((-5.6, 6.4), (0, 4.4), (-3, -3)), ((-4.6, 4.8), (0, 0), (3.6, 3.6))],
        things=[("party_tent_frame_a", 0, -3.6, 0, 0), ("party_table_trestle_a", -1.6, -.4, 0, 0), ("party_pots_fire_a", 4.6, 1.5, -18, 0), ("party_speaker_stack_a", -4.6, .3, 26, 0), ("party_marimba_a", 1.5, -.6, -8, 0),
                ("party_drum_a", 2.75, .2, 0, 0), ("party_cake_balloons_a", -3.0, 2.2, 14, 0), ("yard_chair_white_a", .1, 1.7, 30, 0), ("gear_wheelchair_a", -.95, 2.0, 12, 0), ("gear_braai_round_a", 5.9, .1, 0, 0),
                ("party_gifts_a", -4.0, 2.9, 0, 0), ("nature_bluegum_a", -9.5, -13, 0, 0), ("home_rondavel_thatch_a", 11.5, -9.5, -20, 0)]
        + [("yard_chair_white_a", x, -3.2, 0, 0) for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)],
        people=[("people_grandfather_a", .1, 1.72, 30, "sit", .1), ("people_commuter_a", -.95, 2.03, 12, "sit", .6), ("people_soccer_fan_a", 1.5, -1.25, -8, "idle", .4), ("people_chef_a", 3.6, 2.2, 40, "wave", .1),
                ("people_child_a", -2.0, 2.7, -40, "run", .3), ("people_nurse_a", -1.7, -1.25, 0, "idle", .1)]),
    "coast": dict(
        size=(1700, 850), look=(9, 5, 55), ground=("sand", .72), sea=(-400, 400, -400, -3.6),
        land=[[(-400, -52), (-96, -62), (-66, -84), (-44, -100), (-33, -116), (-37, -133), (-52, -142), (-80, -138), (-130, -150), (-400, -175)]], frame=[((-9.6, 10.4), (0, 0), (4.2, 4.2)), ((-11.5, 12), (0, 7.2), (-6, -6))],
        things=[("town_lighthouse_a", -47, -118, 0, 0), ("town_jetty_a", 3.2, -8.6, 0, -.5), ("veh_boat_fishing_a", 9.4, -15, 62, -1.55), ("veh_boat_rowing_a", -.6, -5.6, 74, -.12), ("town_beach_huts_a", -6.2, -1.4, 14, 0),
                ("town_lifeguard_tower_a", 8.7, -.6, -16, 0), ("yard_beach_umbrella_a", -.3, 1.7, 0, 0), ("yard_camp_chairs_a", -2.6, 2.3, 22, 0), ("sport_surfboard_a", 5.6, 1.4, -14, 0), ("nature_driftwood_a", 5.4, 3.5, 20, 0),
                ("nature_palm_a", -10.2, -2.2, 0, 0), ("nature_rocks_a", 9.7, 3.0, 30, 0), ("nature_boulders_stacked_a", -36, -110, 40, 0), ("nature_boulders_stacked_a", -39, -131, 200, 0), ("nature_rocks_a", -45, -101, 70, 0), ("nature_rocks_a", -34, -121, 10, 0), ("animal_seal_a", 4.2, -1.2, 34, 0), ("animal_kelp_gull_a", 2.3, 3.7, -50, 0), ("animal_kelp_gull_a", 6.6, 2.7, 30, 0)],
        people=[("people_child_b", -1.3, 3.5, 40, "run", .1), ("people_runner_a", 3.3, 1.9, 70, "run", .5), ("people_fisher_a", 1.6, -2.4, 24, "wave", .1), ("people_teenager_a", -4.6, 2.5, 30, "idle", .1)]),
    "farm": dict(
        size=(1700, 850), look=(-9, 7, 55), ground=("leaf", .9), frame=[((-9.4, 9.8), (0, 0), (4.4, 4.4)), ((-12, 12), (0, 11.7), (-14, -14))],
        things=[("farm_barn_a", -6.4, -14.5, 16, 0), ("farm_silo_a", 4.8, -18, -6, 0), ("yard_windpump_steel_a", 10.4, -11, 0, 0), ("farm_greenhouse_a", 15.6, -10, -24, 0), ("veh_tractor_a", 1.0, -3.8, 34, 0),
                ("farm_hay_bales_a", 4.2, -3.4, -14, 0), ("farm_trough_water_a", -4.2, .4, 12, 0), ("animal_cow_nguni_a", -5.7, -1.6, 74, 0), ("animal_cow_nguni_a", -8.0, .6, 118, 0), ("animal_horse_a", -2.4, -4.6, 60, 0),
                ("animal_sheep_a", -1.8, 2.0, 60, 0), ("animal_sheep_a", -.7, 1.2, 100, 0), ("animal_sheep_a", -3.0, 3.1, 30, 0), ("animal_pig_a", 4.6, .3, -50, 0), ("farm_chicken_coop_a", 7.4, -1.8, -18, 0),
                ("animal_chicken_a", 5.4, 1.4, 40, 0), ("animal_chicken_a", 6.2, 2.2, -30, 0), ("farm_beehives_a", 9.2, 1.6, -26, 0), ("animal_dog_a", 1.5, 3.0, -24, 0), ("food_eggs_tray_a", 4.1, 3.0, 20, 0), ("food_pumpkin_a", 4.8, 3.3, 0, 0)]
        + [("nature_poplar_a", x, -26, x * 31, 0) for x in (-21, -17.6, -14.2, 13, 16.4, 19.8, 23.2)] + [("nature_mealie_plants_a", x, z, x * 90, 0) for x in (11.6, 13.4) for z in (-3.4, -1.6)],
        people=[("people_farm_worker_a", 2.4, 1.6, 10, "wave", .1), ("people_child_a", .2, 2.7, 62, "run", .3)]),
    "room": dict(                                         # the floor lies at 0, so the walls stand a little lower
        size=(1700, 850), look=(12, 12, 50), ground=("sand", .55), frame=[((-4.3, 4.3), (0, 0), (2.0, 2.0)), ((-4.3, 4.3), (0, 2.65), (-2, -2))],
        things=[("build_floor_wood_a", -4 + 2 * i, z, 0, -.125) for i in range(2) for z in (-1, 1)] + [("build_floor_lino_a", 2 * i, z, 0, -.125) for i in range(2) for z in (-1, 1)]
        + [("build_wall_%s_a" % kind, 4.1 - 2 * i, -2, 180, -.105) for i, kind in enumerate(("plain", "window_wide", "window", "plain"))]
        + [("build_wall_plain_a", -4, -2.1 + 2 * i, -90, -.105) for i in range(2)]
        + [("gear_kitchen_unit_a", 1.12, -1.54, 0, 0), ("gear_stove_oven_a", 2.42, -1.54, 0, 0), ("gear_fridge_a", 3.3, -1.54, 0, 0), ("gear_table_kitchen_a", 2.35, .75, 0, 0),
           ("gear_curtains_a", -.95, -1.80, 0, 0), ("gear_cabinet_display_a", -3.1, -1.62, 0, 0), ("gear_armchair_a", -3.2, .35, 62, 0), ("gear_table_coffee_a", -1.72, .75, 0, 0),
           ("gear_lamp_table_a", -3.6, -.55, 0, 0), ("nature_pot_plants_a", -.95, -1.3, 0, 0), ("gear_mat_grass_a", -.3, 1.45, 20, 0)],
        people=[("people_gogo_a", -3.18, .36, 62, "sit", .1), ("people_toddler_a", -.55, .55, -40, "wave", .1), ("people_shopkeeper_a", .55, -.85, 24, "idle", .2)]),
    "river": dict(
        size=(1700, 850), look=(24, 15, 50), ground=("thatch", .60), banks=(6, .146), frame=[((-12, 12), (0, 0), (6.5, 6.5)), ((-14, 13), (0, 7.4), (-14, -14))],
        things=[("road_tile_gravel_straight_a", 12 * i, 0, 0, 0) for i in (-3, -2, -1, 1, 2, 3)] + [("road_tile_bridge_low_a", 0, 0, 0, 0)] + [("nature_tile_river_a", 0, 12 * i, 0, 0) for i in range(-14, 4) if i]
        + [("nature_koppie_a", -19, -26, 20, 0), ("nature_koppie_a", 22, -38, 200, 0), ("veh_bakkie_loaded_a", -8.4, -1.62, 90, .02), ("nature_camelthorn_nest_a", 10.5, -10.5, 0, .1), ("nature_boulder_a", 6.6, 8.6, 30, .1),
           ("animal_cow_nguni_a", 5.8, -7.0, -60, .15), ("animal_calf_nguni_a", 7.4, -5.6, -30, .15), ("animal_cow_nguni_a", 9.2, -7.6, 20, .15), ("animal_impala_a", -7.0, -9.4, 50, .15), ("animal_impala_a", -8.6, -8.2, 20, .15),
           ("sign_warn_antelope_a", 9.4, 4.5, 90, .15), ("nature_tree_dead_a", -11.5, -12.6, 0, .1), ("nature_shrub_thorn_a", 7.6, 6.2, 0, .15), ("nature_shrub_thorn_a", -5.2, -6.4, 90, .15)]
        + [("nature_reeds_a", x, z, (x * 97 + z * 41) % 360, .06) for x, z in ((-2.5, 7.6), (-2.7, 8.8), (2.6, 7.2), (2.5, 9.6), (-2.6, -8.4), (2.6, -9.6), (2.7, -11), (-2.5, -13), (2.5, -15))]
        + [("nature_grass_dry_a", x, z, (x * 97 + z * 41) % 360, .15) for x, z in ((-6.6, 6.0), (-8.4, 7.2), (5.2, 5.6), (9.6, 5.4), (4.8, -5.4), (-4.8, -7.8), (-9.6, -5.6), (11, -6), (6.4, -10))],
        people=[("people_farm_worker_a", 5.0, -5.0, -20, "wave", .1, .15), ("people_child_a", 6.1, -4.3, -30, "wave", .1, .15)]),
    "rescue": dict(
        size=(1700, 850), look=(-10, 12, 50), ground=("sand", .55), frame=[((-15, 14), (0, 0), (5, 5)), ((-17.5, 15.5), (0, 7.6), (-12, -12))],
        things=[("road_tile_straight_a", 12 * i, 0, 0, 0) for i in (-3, -2, -1, 1, 2, 3)] + [("road_tile_crossing_a", 0, 0, 0, 0)]
        + [("town_hospital_a", -8.4, -14.6, 0, .1), ("rescue_fire_station_a", 9.2, -13.6, 0, .1), ("veh_fire_engine_a", 6.0, -6.2, 0, .1), ("veh_ambulance_a", -13.2, -1.62, 90, .02), ("veh_van_clinic_a", 11.4, 1.75, -90, .02),
           ("veh_taxi_minibus_open_a", -7.0, 1.62, -90, .02), ("street_robot_pedestrian_a", 2.6, 4.4, 180, .15), ("street_robot_pedestrian_a", -2.6, -4.4, 0, .15), ("nature_jacaranda_a", -20, -12, 0, 0),
           ("care_stretcher_a", -5.0, -6.6, 90, 0), ("street_light_solar_a", 14.2, -4.6, 0, .15), ("street_bench_wood_a", -13.6, -5.2, 0, .15)],
        people=[("people_paramedic_a", -3.4, -6.6, -90, "walk", .1), ("people_firefighter_a", 3.3, -5.6, 10, "wave", .1), ("people_wheelchair_user_a", .3, -1.0, 180, "walk", .1, .02), ("people_parent_baby_a", -.7, 1.4, 180, "walk", .4, .02),
                ("people_health_worker_a", 8.4, 4.6, 20, "idle", .1, .15), ("people_cane_white_a", 3.6, 5.0, -80, "walk", .1, .15)]),
    "mine": dict(
        size=(1700, 850), look=(20, 5, 50), ground=("sand", .60), frame=[((-13, 13), (0, 0), (6, 6)), ((-19, 13), (0, 15), (-16, -16))],
        things=[("mine_headframe_a", -116, -180, 24, 0), ("mine_conveyor_a", 9.6, -8.4, -70, 0), ("veh_truck_mine_a", 0.2, -6.4, 48, 0), ("veh_excavator_a", -9.8, -7.4, 62, 0), ("mine_tunnel_a", -9.4, 1.0, 40, 0), ("mine_cart_a", -5.8, 3.2, 40, 0),
                ("nature_boulders_stacked_a", -14.4, -1.6, 0, 0), ("nature_rocks_a", 3.4, 3.6, 20, 0), ("veh_bakkie_doublecab_a", 9.6, 1.4, -62, 0), ("nature_koppie_a", -22, -120, 60, 0), ("nature_bluegum_a", 9, -34, 0, 0), ("nature_bluegum_a", 13, -39, 90, 0),
                ("street_toilet_portable_a", 13.4, -4.6, -30, 0)],
        people=[("people_miner_a", -3.2, 4.0, -20, "wave", .1), ("people_roadworker_a", 4.6, 1.6, -20, "idle", .1), ("people_electrician_a", 6.2, 3.0, 60, "walk", .1)]),
    "harbour": dict(                                      # the deck of the quay is the ground, the sea lies 90 cm lower
        size=(1700, 850), look=(20, 13, 50), ground=("concrete", .75), shore=-3, sea=(-400, 400, -3.5, 400), tide=-.9, frame=[((-10.5, 10.5), (-.9, -.9), (5.5, 5.5)), ((-13, 13), (0, 5.8), (-9, -9))],
        things=[("harbour_quay_a", -46 + 4 * i, -2, 0, -1.5) for i in range(24)] + [("harbour_container_a", x, z, 0, y) for x, z, y in ((-9.4, -8.2, 0), (-9.0, -8.2, 2.6), (-2.4, -8.4, 0), (13.4, -9.6, 0))]
        + [("veh_truck_horse_trailer_a", 0.6, -13.6, 90, 0), ("harbour_buoy_nets_a", -4.4, -2.4, 24, 0), ("veh_boat_fishing_a", 3.0, 3.4, 90, -2.45), ("animal_kelp_gull_a", -6.6, -3.6, 40, 0), ("animal_kelp_gull_a", -5.8, -4.2, -20, 0),
           ("veh_forklift_a", 3.2, -6.6, -60, 0), ("animal_seal_a", 10.2, -1.9, 20, 0), ("harbour_dolos_a", -7.0, 3.0, 20, -1.8), ("harbour_dolos_a", -10.2, 2.4, 110, -1.8), ("harbour_dolos_a", -8.4, 5.6, 230, -1.9)],
        people=[("people_fisher_a", -2.2, -1.8, 20, "idle", .1), ("people_builder_a", .4, -5.0, 30, "wave", .1), ("people_commuter_a", 7.6, -3.2, -40, "walk", .1)]),
}


def play(objects, clip, share):
    """Put a person at one moment of a movement."""
    rig = next(o for o in objects if o.type == "ARMATURE")
    action = next(a for a in bpy.data.actions if a.name.split("|")[-1].split(".")[0].split("_")[0] == clip
                  and a in {s.action for t in rig.animation_data.nla_tracks for s in t.strips} | {rig.animation_data.action})
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)
    rig.animation_data.action = None
    start, end = action.frame_range
    strip = rig.animation_data.nla_tracks.new().strips.new(clip, 0, action)
    strip.action_frame_start, strip.action_frame_end = start, end
    strip.frame_start = -share * (end - start)
    strip.repeat = 40
    return rig


def picture(out, which, argv):
    want = SCENES[which]
    scene = preview.stage(*want["size"])
    scene.cycles.samples = 12 if "--quick" in argv else 128
    ground = preview.material("ground", preview.linear(*want["ground"]))
    preview.slab(scene, -400, 400, -400, want.get("shore", 400), -0.004, ground)
    if "sea" in want:
        preview.slab(scene, *want["sea"], want.get("tide", 0.004), preview.material("sea", preview.linear("sky", .62)))
    if "banks" in want:                                   # the land beside a road and a river that cross, level with the edges of their tiles
        edge, y = want["banks"]
        for x0, x1 in ((-400, -edge), (edge, 400)):
            for z0, z1 in ((-400, -edge), (edge, 400)):
                preview.slab(scene, x0, x1, z0, z1, y, ground)
    for points in want.get("land", ()):                   # land lying on the sea: its corners as (x, z)
        mesh = bpy.data.meshes.new("land")
        mesh.from_pydata([preview.bl((x, 0.008, z)) for x, z in points], [], [tuple(range(len(points)))])
        mesh.materials.append(ground)
        scene.collection.objects.link(bpy.data.objects.new("land", mesh))
    for name, x, z, turn, y in want["things"]:
        new = preview.bring(out, name, x, z, turn)
        next(o for o in new if o.parent and o.parent.name.startswith(name + "_at")).parent.location.z = y          # Blender's z is up
    for name, x, z, turn, clip, share, *y in want.get("people", ()):
        new = preview.bring(out, name, x, z, turn)
        next(o for o in new if o.parent and o.parent.name.startswith(name + "_at")).parent.location.z = y[0] if y else 0.0
        play(new, clip, share)
    scene.frame_set(0)
    bpy.context.view_layer.update()
    frame = [preview.bl((x, y, z)) for xs, ys, zs in want["frame"] for x in xs for y in ys for z in zs]
    turn, height, lens = want["look"]
    preview.fitted_camera(scene, frame, turn, height, lens=lens, margin=0.98)
    scene.camera.data.clip_end = 1000
    scene.render.film_transparent = False
    if "--frames" in argv:
        i = argv.index("--frames")
        folder, count = argv[i + 1], int(argv[i + 2])
        os.makedirs(folder, exist_ok=True)
        for f in range(count):
            scene.frame_set(f * 2)
            scene.render.filepath = os.path.join(folder, "%03d.png" % f)
            bpy.ops.render.render(write_still=True)
        return
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    scene.render.filepath = os.path.join(out, "previews", which + ".png")
    bpy.ops.render.render(write_still=True)
    print("PICTURED", which, flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(ROOT, "out")
    for which in argv[argv.index("--only") + 1].split(",") if "--only" in argv else SCENES:
        picture(out, which, argv)


main()
