"""Bakkies. Our own sizes, inside the usual range for one-ton pickups. The width in the table includes the
mirrors."""

_PARTS = ("wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right",
          "mirror_left", "mirror_right")

FACTS = {
    "veh_bakkie_singlecab_a": dict(title="Single-cab bakkie", size=(2.12, 1.80, 5.26), body=(1.83, None, 5.26),
                                   kind="vehicle", parts=_PARTS, front=("steering", "lamp_red"),
                                   look=(48, 16), side="left"),
    # a canopy usually stands a little above the cab: about 1.93 m in all
    "veh_bakkie_doublecab_a": dict(title="Double-cab bakkie", size=(2.12, 1.90, 5.26), body=(1.83, None, 5.26),
                                   kind="vehicle", parts=_PARTS, front=("steering", "lamp_red"),
                                   look=(48, 16), side="left"),
}
