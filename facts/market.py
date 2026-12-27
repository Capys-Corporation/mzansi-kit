"""Inside the shop. Shelf boards stand 30 to 40 cm apart and are 40 cm deep; a glass-door fridge is about 0.7 m wide and 2 m high."""

FACTS = {
    "shop_shelf_stocked_a": dict(title="Stocked shelf", size=(1.26, 2.00, 0.46), kind="house", most=5300, front=None, look=(28, 14)),
    "shop_shelf_empty_a": dict(title="Empty shelf", size=(1.23, 2.00, 0.46), kind="furniture", front=None, look=(28, 14)),
    "shop_fridge_drinks_a": dict(title="Drinks fridge", size=(0.71, 1.96, 0.76), kind="house", most=5300, front=("lamp_white", "black"), look=(28, 12), parts=("door",)),
    "shop_counter_grille_a": dict(title="Spaza counter with grille", size=(2.06, 2.20, 0.73), kind="house", most=5900, front=("teal", None), look=(28, 14)),
    "shop_freezer_chest_a": dict(title="Chest freezer", size=(1.48, 0.91, 0.82), kind="house", most=4400, front=None, look=(28, 26)),
    "shop_till_a": dict(title="Till and card machine", size=(0.51, 0.40, 0.40), kind="furniture", most=3000, front=None, look=(26, 24)),
    "shop_scale_a": dict(title="Trader's scale", size=(0.40, 0.56, 0.30), kind="furniture", most=3300, front=None, look=(28, 18)),
    "shop_rack_sacks_a": dict(title="Stack of food sacks", size=(1.22, 1.04, 0.84), kind="house", most=5400, front=None, look=(28, 18)),
    "shop_rack_bread_a": dict(title="Bread rack", size=(0.92, 1.61, 0.54), kind="house", most=4500, front=None, look=(28, 16)),
    "shop_butcher_counter_a": dict(title="Butchery counter", size=(2.04, 1.32, 0.79), kind="house", most=6200, front=("maroon", None), look=(26, 20)),
}
