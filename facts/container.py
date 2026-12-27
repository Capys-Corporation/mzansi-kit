"""Shops in shipping containers. A 20 ft box is 6.06 x 2.59 x 2.44 m, a 10 ft box 2.99 x 2.59 x 2.44 m
(ISO outside sizes). Sign boards and raised shutters add to the height and depth."""

FACTS = {
    "shop_spaza_container_a": dict(title="Container spaza", size=(6.19, 3.33, 3.38), kind="house",
                                   front=("yellow", None)),
    "shop_salon_container_a": dict(title="Hair salon", size=(3.15, 3.29, 3.17), kind="house",
                                   front=("sign_white", None)),
}
