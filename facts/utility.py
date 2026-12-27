"""Water, power, seats and gates: the small public things of a street or a farm.

Sizes in metres, ordinary real ones written down before the models: a farm wind pump of the 2.4 m (8 ft) class on
a 9 m tower (makers list 2.4 to 7.5 m wheels on 6 to 15 m towers); a solar water heater of about 150 litres; a
round-topped road hump about 3.7 m long and 0.1 m high; a boom gate for one lane. General knowledge unless stated.

`most`: the wind pump is lattice and blades, nothing else, and cannot be read with fewer; the guard hut is counted
as a small building.
"""

FACTS = {
    "yard_windpump_steel_a": dict(title="Farm wind pump", size=(2.72, 10.35, 3.60), kind="furniture", most=1400,
                                  parts=("wheel",), front=("red", "sign_white"), look=(38, 6), side="front"),
    "yard_geyser_solar_a": dict(title="Solar geyser", size=(1.75, 1.03, 2.0), kind="furniture",
                                front=("navy", "sign_white"), look=(34, 24), side="raised"),
    "street_meter_prepaid_a": dict(title="Prepaid electricity meter", size=(0.30, 0.62, 0.074), kind="prop",
                                   front=("charcoal", None), look=(24, 10)),
    "street_standpipe_tap_a": dict(title="Communal tap", size=(1.20, 1.15, 1.30), kind="prop",
                                   front=("blue", None), look=(32, 22)),
    "street_bin_post_a": dict(title="Litter bin", size=(0.46, 1.25, 0.50), kind="prop", front=("tank_rib", None),
                              look=(30, 14)),
    "street_bench_wood_a": dict(title="Bench", size=(1.80, 0.84, 0.66), kind="furniture", front=("high", None),
                                look=(32, 18)),
    "street_guardhut_boom_a": dict(title="Guard hut and boom gate", size=(7.20, 2.55, 2.12), kind="house",
                                   parts=("boom",), front=("sign_red", None), look=(26, 14)),
    # lies across the road tiles, which have 7 m between the kerbs; the driver sees the marks of the own lane
    "road_hump_a": dict(title="Speed hump", size=(3.70, 0.10, 6.60), kind="prop", front=None, look=(58, 30),
                        side="top"),
}
