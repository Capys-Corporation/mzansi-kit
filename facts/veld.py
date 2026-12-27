"""The veld: plants, rocks, water, and two things for the yard. Ordinary sizes from general knowledge."""

FACTS = {
    "nature_grass_dry_a": dict(title="Tall dry grass", size=(1.03, 0.895, 1.02), kind="prop", front=None, look=(30, 14)),
    "nature_shrub_thorn_a": dict(title="Thorn bush", size=(1.83, 1.39, 1.81), kind="tree", front=None, look=(30, 12), most=4000),
    "nature_tree_dead_a": dict(title="Dead tree", size=(3.45, 4.58, 2.4), kind="tree", front=None, look=(30, 10), most=4000),
    "nature_boulder_a": dict(title="Granite boulder", size=(2.42, 1.35, 1.78), kind="prop", front=None, look=(28, 14), most=1800),
    "nature_koppie_a": dict(title="Koppie", size=(19.6, 8.12, 15.1), kind="tree", front=None, look=(28, 14), most=4400),
    # The river tile and the water square meet road_tile_bridge_low_a: water at .06 m, 4.6 m wide, banks up to .15 m at 2.9 m from the middle.
    "nature_tile_water_a": dict(title="Square of water", size=(4, 0.06, 4), kind="furniture", front=None, look=(30, 40), side="top"),
    "nature_tile_river_a": dict(title="River with banks", size=(12, 0.763, 12), kind="furniture", front=None, look=(24, 44), side="top", most=3600),
    "nature_reeds_a": dict(title="Reeds and bulrushes", size=(0.964, 1.71, 1.06), kind="prop", front=None, look=(30, 12), most=1800),
    "nature_restio_a": dict(title="Cape reeds", size=(0.922, 1.16, 0.934), kind="prop", front=None, look=(30, 14), most=1800),
    "nature_cosmos_a": dict(title="Cosmos", size=(1.42, 0.805, 1.28), kind="prop", front=None, look=(24, 18), most=1800),
    "nature_vygie_a": dict(title="Vygies in flower", size=(1.48, 0.166, 1.43), kind="tree", front=None, look=(30, 34), side="raised", most=4600),
    "nature_cycad_a": dict(title="Cycad", size=(2.09, 1.31, 1.96), kind="tree", front=None, look=(30, 14), most=3600),
    "nature_camelthorn_nest_a": dict(title="Camel thorn with a weavers' nest", size=(8.4, 6.18, 7.25), kind="tree", front=None, look=(-30, 8), most=5000),
    "yard_woodpile_a": dict(title="Firewood and chopping block", size=(1.55, 0.74, 0.786), kind="furniture", front=None, look=(26, 18), most=3700),
    "yard_veg_bed_a": dict(title="Bed of spinach", size=(3.03, 0.573, 1.51), kind="furniture", front=None, look=(28, 26), most=4000),
}
