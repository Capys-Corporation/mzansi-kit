"""Street furniture. Sizes in metres, written down before the models were made.

Where they come from: a 240 litre wheelie bin is about 0.58 x 1.07 x 0.74; township high masts stand
20 to 30 m; wooden distribution poles stand about 7 to 10 m out of the ground. The others are ordinary
street sizes from general knowledge, not from a South African standard.

`most` raises the triangle limit of a kind for the few things that need it: the high mast (ten
floodlights on a ring, 25 m up), the power pole (twelve lines that must reach both ends of the
span) and the two shelters (corrugated roof sheets, and on the rank shelter six metres of rails).
"""

FACTS = {
    "street_robot_a": dict(title="Robot", size=(0.60, 3.68, 0.50), kind="prop", front=("lamp_red", "charcoal"),
                           look=(30, 8)),
    "street_sign_stop_a": dict(title="Stop sign", size=(0.90, 2.91, 0.18), kind="prop", front=("sign_red", "galv_dark"),
                               look=(24, 8)),
    "street_light_road_a": dict(title="Street light", size=(0.38, 9.15, 2.27), kind="prop",
                                front=("lamp_white", "galv_dark"), look=(62, 6), side="left"),
    "street_mast_high_a": dict(title="High-mast light", size=(4.25, 25.55, 4.25), kind="prop",
                               front=("reflect", None), look=(24, 5), most=900),
    "street_pole_wood_a": dict(title="Power pole with lines", size=(12.0, 9.0, 1.60), kind="prop",
                               front=("reflect", None), look=(30, 9), most=1400),
    "street_bin_wheelie_a": dict(title="Wheelie bin", size=(0.59, 1.07, 0.74), kind="prop",
                                 front=("tank_rib", "rubber"), look=(38, 20), side="left", most=1200),
    "street_shelter_bus_a": dict(title="Bus stop shelter", size=(3.72, 2.65, 1.92), kind="furniture",
                                 front=("reflect", "teal"), look=(30, 22), most=900),
    "street_shelter_taxi_a": dict(title="Taxi rank shelter", size=(6.0, 3.19, 3.50), kind="furniture",
                                  front=("blue", "wood"), look=(34, 14), most=1500),
    "street_rank_queue_a": dict(title="Rank queue rails", size=(4.55, 2.49, 1.66), kind="furniture",
                                front=("sign_white", "galv_dark"), look=(30, 24), side="raised", most=2000),
}
