"""Shops with a building of their own, a car wash and the pumps. Counters are 0.9 m high, doors 2.05 to 2.1 m,
shop ceilings 3 m and more; a petrol canopy clears about 4.5 m so a truck fits under it."""

FACTS = {
    "shop_cafe_corner_a": dict(title="Corner cafe", size=(7.60, 4.70, 6.40), kind="house", front=("sign_red", None),
                               look=(34, 14)),
    # most: an iron roof in three slopes, a stoep with posts and rails, a bench and thirteen hand-painted letters
    "shop_dealer_general_a": dict(title="General dealer", size=(8.64, 4.42, 7.65), kind="house", most=4000,
                                  front=("maroon", None), look=(30, 14)),
    # exactly 5 m wide with flat sides, so units stand in a row under one long canopy
    "shop_unit_shutter_a": dict(title="Shop unit with shutter", size=(5.00, 4.93, 7.20), kind="house",
                                front=("teal", None), look=(28, 12)),
    "shop_table_sweets_a": dict(title="Sweets table", size=(1.84, 1.18, 1.10), kind="furniture", most=1500,
                                front=("sign_white", None), look=(28, 24), side="raised"),
    "shop_carwash_gazebo_a": dict(title="Car wash", size=(3.06, 2.90, 3.60), kind="house", front=("sign_red", None),
                                  look=(32, 16)),
    # the two sides are the same, so a car can fill up on either
    "shop_petrol_pumps_a": dict(title="Petrol pumps", size=(7.50, 4.98, 5.20), kind="house", front=None,
                                look=(32, 12)),
}
