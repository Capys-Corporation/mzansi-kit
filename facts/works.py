"""Vehicles that carry, pull and serve: ordinary outside sizes from general knowledge, none measured from a real make.
The width includes the mirrors."""

_FOUR = ("wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right")
_SIX = _FOUR + ("wheel_rear2_left", "wheel_rear2_right")
_MIRRORS = ("mirror_left", "mirror_right")

FACTS = {
    # the taxi of the pack, to the centimetre, so a game can swap one for the other
    "veh_taxi_minibus_open_a": dict(title="Minibus taxi, door open", size=(2.15, 2.33, 5.35), kind="vehicle", front=("steering", "lamp_red"), look=(50, 14), side="left", parts=_FOUR + _MIRRORS + ("door_slide",), most=6000),
    "veh_truck_tanker_water_a": dict(title="Water tanker truck", size=(2.66, 3.00, 6.65), kind="vehicle", front=("steering", "lamp_red"), look=(42, 16), side="left", parts=_SIX, most=10000),
    "veh_truck_tow_a": dict(title="Tow truck", size=(2.66, 3.24, 7.40), kind="vehicle", front=("steering", "lamp_red"), look=(140, 16), side="left", parts=_FOUR, most=9000),
    # the most a truck with a semi-trailer may measure here is 18.5 m long, 2.6 m wide (without mirrors) and 4.3 m high
    "veh_truck_horse_trailer_a": dict(title="Long-haul truck and trailer", size=(3.00, 4.02, 17.75), kind="vehicle", front=("steering", "lamp_red"), look=(48, 12), side="left",
                                      parts=("wheel_front_left", "wheel_front_right", "wheel_drive_left", "wheel_drive_right", "wheel_drive2_left", "wheel_drive2_right", "trailer"), most=10000),
    # twelve metres of coach and a trailer of 3.7 m on its drawbar
    "veh_bus_coach_a": dict(title="Long-distance bus with trailer", size=(2.92, 3.60, 17.20), kind="vehicle", front=("steering", "lamp_red"), look=(48, 12), side="left", parts=_FOUR + _MIRRORS + ("trailer",), most=8500),
    "veh_bakkie_loaded_a": dict(title="Bakkie loaded with furniture", size=(2.12, 2.56, 5.34), kind="vehicle", front=("steering", "lamp_red"), look=(140, 18), side="left", parts=_FOUR + _MIRRORS, most=7000),
    "veh_car_stripped_a": dict(title="Car up on bricks", size=(1.62, 1.84, 4.15), kind="vehicle", front=("steering", "lamp_red"), look=(40, 16), side="left", most=6000),
    "veh_van_clinic_a": dict(title="Mobile clinic van", size=(3.32, 3.21, 6.55), kind="vehicle", front=("steering", "lamp_red"), look=(50, 14), side="left", parts=_FOUR + ("door_side",), most=9000),
    "veh_cart_icecream_a": dict(title="Ice cream tricycle", size=(1.01, 1.81, 1.86), kind="vehicle", front=None, look=(50, 12), side="left", parts=("wheel_front_left", "wheel_front_right", "wheel_rear"), most=6000),
    "veh_cart_hand_a": dict(title="Flat hand cart", size=(1.03, .91, 2.15), kind="vehicle", front=None, look=(40, 20), side="left", parts=("wheel_left", "wheel_right")),
}
