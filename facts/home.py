"""Homes.

The sizes are ordinary real ones, written down before the models were made:
a state-subsidised house is about 40 square metres (walls about 6 x 5 m, eaves
2.5 m), a backyard room about 3.6 x 3 m, a double garage door 4.9 x 2.15 m, a
door leaf 813 x 2032 mm, a rondavel about 4.5 m across with walls about 2.3 m.
"""

FACTS = {
    "home_state_small_a": dict(title="Small house", size=(6.80, 3.44, 6.05), kind="house", front=("tank_green", None)),
    "home_state_extended_a": dict(title="Painted house, extended", size=(7.14, 3.44, 8.08), kind="house",
                                  front=("wood", None)),
    "home_room_backyard_a": dict(title="Backyard room", size=(5.42, 2.67, 3.75), kind="house", front=("blue", None)),
    "home_iron_a": dict(title="Corrugated-iron home", size=(6.77, 3.08, 5.87), kind="house", front=("yellow", None),
                             look=(30, 18)),
    "home_facebrick_a": dict(title="Face-brick house", size=(10.35, 4.86, 7.03), kind="house", front=("wood", None), most=5400),
    "home_modern_flat_a": dict(title="Modern house", size=(14.46, 3.87, 8.28), kind="house", front=("wood", None)),
    "home_capedutch_farm_a": dict(title="Cape Dutch farmhouse", size=(14.14, 5.82, 8.03), kind="house",
                                  most=5300,       # one soft coat of thatch, windows with shutters all round
                                  front=("tank_green", None), look=(30, 18)),
    "home_karoo_verandah_a": dict(title="Karoo house", size=(9.26, 4.38, 8.11), kind="house", front=("maroon", None), most=5200),
    "home_terrace_flat_a": dict(title="Terrace house, pink", size=(5.00, 4.73, 7.61), kind="house",
                                front=("teal", None), look=(30, 18)),
    "home_terrace_flat_b": dict(title="Terrace house, blue", size=(5.00, 4.92, 7.61), kind="house",
                                front=("yellow", None), look=(30, 18)),
    "home_terrace_flat_c": dict(title="Terrace house, green", size=(5.00, 4.83, 7.61), kind="house",
                                front=("red", None), look=(30, 18)),
    "home_rondavel_thatch_a": dict(title="Rondavel", size=(5.73, 4.58, 5.85), kind="house", front=("wood", None)),
}
