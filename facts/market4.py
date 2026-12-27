"""Trades that need one table or one corner: clothes, telephones, shoes, hair, sewing. A clothes rail is 1.7 to 1.8 m high, a table 0.75 m,
a barber's seat 0.5 m, a shoe mender's bench 0.45 m because the work is done sitting low."""

FACTS = {
    "shop_stall_clothes_a": dict(title="Clothes rail stall", size=(1.98, 1.81, 1.02), kind="house", most=6800, front=("blue", None), look=(26, 16)),
    "shop_stall_phone_a": dict(title="Phone repair stall", size=(1.43, 2.22, 1.37), kind="house", most=6000, front=("jac_deep", None), look=(24, 18)),
    "shop_stall_cobbler_a": dict(title="Shoe mender's bench", size=(1.18, 1.18, 1.09), kind="house", most=5500, front=None, look=(26, 24)),
    "shop_barber_chair_a": dict(title="Barber chair and mirror", size=(1.00, 1.98, 1.29), kind="house", most=4000, front=("maroon", "sky"), look=(24, 14)),
    "shop_sewing_table_a": dict(title="Tailor's sewing table", size=(1.20, 1.24, 0.69), kind="house", most=5800, front=None, look=(26, 22)),
}
