"""Shops you work in: a gas cage, crates, a takeaway counter, a braai-shop grill, a mealie drum. A steel drum is 0.58 m across and 0.88 m
high, a braai grid stands at 0.95 to 1.0 m, a serving top at 0.9 m; a 9 kg gas bottle is about 0.30 m across, a 19 kg one 0.7 m high."""

FACTS = {
    "shop_drum_mealies_a": dict(title="Mealie roasting drum", size=(0.61, 0.90, 0.62), kind="furniture", most=4000, front=None, look=(28, 30)),
    "shop_grill_counter_a": dict(title="Braai-shop grill and counter", size=(2.54, 2.24, 0.96), kind="house", most=6700, front=("wood", None), look=(26, 22)),
    "shop_counter_takeaway_a": dict(title="Takeaway counter with blank menu", size=(2.02, 2.48, 0.70), kind="house", most=6700, front=("maroon", "wood"), look=(26, 14)),
    "shop_cage_gas_a": dict(title="Gas bottle cage", size=(1.58, 1.56, 0.88), kind="house", most=5800, front=("red", None), look=(28, 14)),
    "shop_crates_stack_a": dict(title="Stacked empty crates", size=(0.93, 1.38, 0.58), kind="house", most=4500, front=None, look=(28, 20)),
}
