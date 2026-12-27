"""Stalls and kiosks. Counted as small buildings for triangles: they are shops.
Trestle tables stand 0.75 to 0.9 m high; a market umbrella 2.2 to 2.5 m; a half drum braai as in the yard."""

FACTS = {
    "shop_stall_fruit_a": dict(title="Fruit and veg stall", size=(2.50, 2.50, 1.90), kind="house", most=5400,
                               front=("orange", "wood_dark"), look=(28, 18)),
    "shop_stall_braai_a": dict(title="Braai stall", size=(3.10, 2.60, 2.30), kind="house",
                               front=("sign_red", None), look=(30, 18), side="raised"),   # so the meat shows
    "shop_kiosk_airtime_a": dict(title="Airtime kiosk", size=(2.30, 2.80, 2.20), kind="house",
                                 front=("sign_white", None)),
}
