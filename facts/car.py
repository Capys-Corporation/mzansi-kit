"""Family cars and the city bus. Small hatchbacks sold here are 3.65 to 3.95 m long, 1.64 to 1.75 m wide and
about 1.5 m high; family SUVs 4.3 to 4.7 x 1.8 to 1.87 x 1.65 to 1.75 m. A commuter bus is about 12.2 x 2.5 m
with 6 m between the axles. The width in the table includes the mirrors."""

_PARTS = ("wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right",
          "mirror_left", "mirror_right")

FACTS = {
    "veh_car_hatch_a": dict(title="Small hatchback", size=(1.89, 1.48, 3.88), body=(1.64, None, 3.88), kind="vehicle",
                            parts=_PARTS, front=("steering", "lamp_red"), look=(48, 16), side="left"),
    "veh_car_suv_a": dict(title="Family SUV", size=(2.13, 1.76, 4.65), body=(1.89, None, 4.65), kind="vehicle",
                          parts=_PARTS, front=("steering", "lamp_red"), look=(48, 16), side="left"),
    # most: twelve metres of windows, two doors and 26 seats that show through the glass
    "veh_bus_city_a": dict(title="City bus", size=(2.96, 3.12, 12.31), body=(2.55, None, 12.20), kind="vehicle",
                           most=5000, parts=_PARTS, front=("steering", "lamp_red"), look=(48, 14), side="left"),
}
