"""Active areas based on 6.3, 10.4, 14.1, 23.9, 55 and 42.6 inch displays.
Outdoor boards use 500 mm modules. The stage wall uses 500 x 250 mm tiles.
"""

FACTS = {
    "gear_phone_upright_a": dict(title="Phone, standing upright", size=(0.078, 0.152, 0.0095),
        kind="small", parts=("screen",), front=None, look=(32, 14)),
    "gear_phone_desk_a": dict(title="Phone on a small stand", size=(0.078, 0.162, 0.081),
        kind="small", parts=("screen",), front=("black", "steel"), look=(-38, 18)),
    "gear_tablet_a": dict(title="Tablet on its cover", size=(0.25, 0.155, 0.124),
        kind="small", parts=("screen",), front=None, look=(36, 16)),
    "gear_laptop_plain_a": dict(title="Open laptop", size=(0.320, 0.209, 0.27),
        kind="small", parts=("screen",), front=None, look=(32, 29)),
    "office_monitor_a": dict(title="Monitor with keyboard and mouse", size=(0.55, 0.433, 0.37),
        kind="furniture", parts=("screen",), front=("black", "steel"), look=(31, 23)),
    "gear_tv_flat_a": dict(title="Flat television on its feet", size=(1.24, 0.78, 0.280),
        kind="furniture", parts=("screen",), front=("black", "charcoal"), look=(30, 12)),
    "street_screen_led_a": dict(title="Big screen on a post", size=(6.18, 7.73, 2.068),
        kind="furniture", parts=("screen",), front=("sign_white", "galv_dark"), look=(30, 12)),
    "party_screen_stage_a": dict(title="Stage screen on a frame", size=(5.13, 3.405, 1.41),
        kind="furniture", most=2600, parts=("screen",), front=("black", "galv"), look=(28, 12)),
    "shop_board_menu_a": dict(title="Lit menu board", size=(2.928, 0.559, 0.142),
        kind="furniture", parts=("screen", "screen_2", "screen_3"), front=("sign_white", "steering"), look=(26, 16)),
    "gear_hand_phone_a": dict(title="Hand holding a phone", size=(0.117, 0.244, 0.08),
        kind="small", parts=("screen",), front=("black", "skin_warm"), look=(-33, 12)),
}
