"""Two wheels and hand-pulled things."""

FACTS = {
    # 125 cc delivery motorcycles: about 1.89 to 2.08 m long, 0.68 to 0.75 m wide, 1.0 to 1.16 m high,
    # wheelbase 1.25 to 1.31 m (maker's figures). A delivery box on the rack reaches about 1.4 m
    "veh_motorbike_delivery_a": dict(title="Delivery motorbike", size=(0.742, 1.42, 2.07), kind="vehicle",
                                     parts=("wheel_front", "wheel_rear"), front=("lamp_white", "lamp_red"),
                                     look=(58, 14), side="left"),
    # a low flat cart on small wheels, one bulk bag on it (standard bags are 0.9 x 0.9 m and 1.1 m high,
    # overstuffed ones stand taller and bulge)
    "veh_trolley_recycler_a": dict(title="Recycler's trolley", size=(1.19, 1.80, 2.17), kind="vehicle",
                                   parts=("wheel_front_left", "wheel_front_right",
                                                    "wheel_rear_left", "wheel_rear_right"),
                                   front=("orange", None), look=(42, 16), side="left"),
}
