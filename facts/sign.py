"""Road signs, after the South African sign codes (SADC road traffic signs manual).

Sizes: National Road Traffic Regulations, regulation 286, minimum dimensions for 61 to 80 km/h
(circle 900, triangle side 1200, rectangle 900 high x 675 wide), so that they sit beside the 900 mm
stop sign that set the style. Towns may use the smaller 600 and 900 sizes. The lower edge of every
plate is at 2.01 m, as on the stop sign.

Some signs need a few more than the 300 triangles of a prop (`most`): round outlines and symbols
painted into the plate are all triangles.
"""

FACTS = {
    "sign_yield_a": dict(title="Yield", size=(1.20, 3.05, 0.18), kind="prop", front=("sign_red", "galv_dark"),
                         look=(24, 8)),
    "sign_stop_fourway_a": dict(title="4-way stop", size=(0.90, 2.91, 0.18), kind="prop",
                                front=("sign_red", "galv_dark"), look=(24, 8), most=350),
    "sign_speed_60_a": dict(title="Speed limit 60", size=(0.90, 2.91, 0.18), kind="prop",
                            front=("sign_red", "galv_dark"), look=(24, 8), most=350),
    "sign_noentry_a": dict(title="No entry", size=(0.90, 2.91, 0.18), kind="prop",
                           front=("sign_red", "galv_dark"), look=(24, 8)),
    "sign_reserve_minibus_a": dict(title="Minibuses only", size=(0.675, 2.91, 0.18), kind="prop",
                                   front=("blue", "galv_dark"), look=(24, 8), most=400),
    "sign_warn_people_a": dict(title="Pedestrians ahead", size=(1.20, 3.05, 0.18), kind="prop",
                               front=("sign_red", "galv_dark"), look=(24, 8)),
    "sign_keep_left_a": dict(title="Keep left", size=(0.90, 2.91, 0.18), kind="prop", front=("blue", "galv_dark"),
                             look=(24, 8)),
    "sign_noparking_a": dict(title="No parking", size=(0.90, 2.91, 0.18), kind="prop",
                             front=("sign_red", "galv_dark"), look=(24, 8), most=350),
    "sign_warn_cattle_a": dict(title="Cattle ahead", size=(1.20, 3.05, 0.18), kind="prop",
                               front=("sign_red", "galv_dark"), look=(24, 8)),
    # blank on purpose: put your own places on it
    "sign_direction_blank_a": dict(title="Direction board (blank)", size=(3.60, 4.05, 0.30), kind="prop",
                                   front=("tank_green", "galv_dark"), look=(24, 8), most=350),
    "sign_warn_hump_a": dict(title="Speed hump ahead", size=(1.20, 3.05, 0.18), kind="prop",
                             front=("sign_red", "galv_dark"), look=(24, 8)),
}
