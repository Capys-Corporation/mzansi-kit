"""More signs and street things. The signs follow the sizes in facts/sign.py."""

FACTS = {
    "sign_warn_antelope_a": dict(title="Wild animals ahead", size=(1.20, 3.05, .18), kind="prop", front=("sign_red", "galv_dark"), look=(24, 8), most=350),
    "sign_warn_children_a": dict(title="Children ahead", size=(1.20, 3.05, .18), kind="prop", front=("sign_red", "galv_dark"), look=(24, 8), most=500),
    "sign_speed_120_a": dict(title="Speed limit 120", size=(.90, 2.91, .18), kind="prop", front=("sign_red", "galv_dark"), look=(24, 8)),
    "sign_parking_a": dict(title="Parking", size=(.675, 2.91, .18), kind="prop", front=("blue", "galv_dark"), look=(24, 8)),
    # blank on purpose: no words on the board, no names on the blades, nothing on the billboard
    "road_stopgo_board_a": dict(title="Stop and go board", size=(.60, 2.02, .10), kind="prop", front=("sign_red", "lamp_green"), look=(26, 10)),
    "street_robot_pedestrian_a": dict(title="Crossing light", size=(.31, 2.90, .46), kind="prop", front=("lamp_red", "charcoal"), look=(30, 8)),
    "street_sign_name_a": dict(title="Street name post (blank)", size=(1.02, 2.75, 1.02), kind="prop", front=None, look=(-32, 10)),
    "street_billboard_blank_a": dict(title="Billboard (blank)", size=(6.00, 6.00, 1.60), kind="furniture", front=("sign_white", "galv"), look=(28, 8)),
    "street_box_utility_a": dict(title="Electricity box", size=(.94, 1.235, .54), kind="prop", front=("reflect", "charcoal"), look=(30, 14), most=1500),
    "road_rail_signal_a": dict(title="Rail signal", size=(.60, 4.39, 1.00), kind="prop", front=("lamp_red", "yellow"), look=(30, 8), most=1800),
    "street_toilet_block_a": dict(title="Public toilets", size=(4.30, 3.06, 3.07), kind="house", front=("teal", None), look=(28, 12), most=4400),
    "street_bags_refuse_a": dict(title="Refuse bags", size=(1.10, .65, .80), kind="furniture", front=None, look=(24, 20)),
    "street_light_solar_a": dict(title="Solar street light", size=(.94, 5.25, 1.36), kind="prop", front=("lamp_white", "charcoal"), look=(58, 8), side="left", most=1300),
}
