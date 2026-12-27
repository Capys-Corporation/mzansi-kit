"""Vehicles."""

FACTS = {
    # our own sizes, inside the usual range for 16-seaters; mirrors add width, bumpers and rail a little
    "veh_taxi_minibus_a": dict(title="Minibus taxi", size=(2.15, 2.33, 5.35), body=(1.89, None, 5.35), kind="vehicle",
                               parts=("wheel_front_left", "wheel_front_right", "wheel_rear_left",
                                      "wheel_rear_right", "mirror_left", "mirror_right"),
                               front=("steering", "lamp_red"), look=(48, 14), side="left"),
}

_MINIBUS_PARTS = ("wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right",
                  "mirror_left", "mirror_right")
FACTS.update({
    # our own sizes for a long minibus of thirty years ago, on purpose not those of any real one
    "veh_minibus_older_a": dict(title="Older minibus", size=(2.02, 2.17, 5.12), body=(1.69, None, 5.00),
                                kind="vehicle", parts=_MINIBUS_PARTS, front=("steering", "lamp_red"),
                                look=(48, 14), side="left"),
    # the taxi above with a load about 0.5 m high on the rail and a tow ball behind
    # most: the taxi alone has about 3,470 triangles; the luggage, its check pattern, two ropes and the tow ball
    # need about 700 more
    "veh_taxi_minibus_b": dict(title="Loaded taxi", size=(2.15, 2.82, 5.47), body=(1.89, None, 5.47),
                               kind="vehicle", most=4300, parts=_MINIBUS_PARTS, front=("steering", "lamp_red"),
                               look=(48, 16), side="left"),
    # listed luggage trailers: 2.59 to 3.24 m long, 1.55 to 1.66 m wide, 1.09 to 1.82 m high. Coupler 0.35 m up, so it goes under the taxi's bumper
    # most=1000: it is filed with the furniture for its size, but two road wheels (about 250 triangles
    # each), the rounded tub and lid and the A-frame cannot be done in furniture's 600
    "veh_trailer_luggage_a": dict(title="Luggage trailer", size=(1.62, 1.41, 2.90), kind="furniture",
                                  parts=("wheel_rear_left", "wheel_rear_right"), front=("black", "lamp_red"),
                                  look=(46, 18), side="left"),
})
