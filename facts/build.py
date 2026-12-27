"""Loose building parts that fit together.

origin="end": the piece starts at x = 0, z = 0 is the line of the wall and the next piece starts `length` metres along.
Walls are 2 x 2.7 m and 20 cm thick; roof slopes and gables fit a house whose walls stand 4 m apart."""

FACTS = {
    "build_wall_plain_a": dict(title="Wall, plastered", size=(2.00, 2.70, 0.23), kind="furniture", front=None, origin="end", length=2.0, least=20),
    "build_wall_plain_b": dict(title="Wall, face brick", size=(2.00, 2.70, 0.23), kind="furniture", front=None, origin="end", length=2.0, least=20),
    "build_wall_window_a": dict(title="Wall with a window, plastered", size=(2.00, 2.70, 0.30), kind="furniture", front=None, origin="end", length=2.0, least=20),
    "build_wall_window_b": dict(title="Wall with a window, face brick", size=(2.00, 2.70, 0.30), kind="furniture", front=None, origin="end", length=2.0, least=20),
    "build_wall_door_a": dict(title="Wall with a door, plastered", size=(2.00, 2.70, 0.23), kind="furniture", front=None, origin="end", length=2.0, parts=("door",)),
    "build_wall_door_b": dict(title="Wall with a door, face brick", size=(2.00, 2.70, 0.23), kind="furniture", front=None, origin="end", length=2.0, parts=("door",)),
    "build_wall_shopfront_a": dict(title="Shop window", size=(2.00, 2.70, 0.23), kind="furniture", front=None, origin="end", length=2.0, least=20),
    "build_wall_shutter_a": dict(title="Roller shutter", size=(2.00, 2.70, 0.36), kind="furniture", front=None, origin="end", length=2.0),
    "build_post_a": dict(title="End post, plastered", size=(0.20, 2.70, 0.23), kind="furniture", front=None, origin="end", length=0.2, least=20),
    "build_post_b": dict(title="End post, face brick", size=(0.20, 2.70, 0.23), kind="furniture", front=None, origin="end", length=0.2, least=20),
    "build_floor_a": dict(title="Tiled floor", size=(2.00, 0.12, 2.00), kind="furniture", front=None, origin="end", length=2.0, look=(30, 34), side="top"),
    "build_roof_sheet_a": dict(title="Roof slope, iron sheet", size=(2.00, 1.63, 2.48), kind="furniture", front=None, origin="end", length=2.0, least=20, look=(34, 24)),
    "build_roof_tile_a": dict(title="Roof slope, tiles", size=(2.00, 1.60, 2.48), kind="furniture", front=None, origin="end", length=2.0, most=1900, look=(34, 24)),
    "build_roof_ridge_a": dict(title="Ridge cap", size=(2.00, 0.12, 0.34), kind="furniture", front=None, origin="end", length=2.0, least=15),
    "build_roof_flat_a": dict(title="Flat roof with a parapet", size=(2.00, 0.58, 2.26), kind="furniture", front=None, origin="end", length=2.0, least=20, look=(34, 24)),
    "build_gable_a": dict(title="Gable, plastered", size=(4.20, 1.28, 0.25), kind="furniture", front=None, origin="end", length=4.2, least=20),
    "build_gable_b": dict(title="Gable, face brick", size=(4.20, 1.28, 0.25), kind="furniture", front=None, origin="end", length=4.2, least=20),
    "build_stoep_a": dict(title="Stoep", size=(2.00, 0.35, 1.64), kind="furniture", front=None, origin="end", length=2.0, least=20, look=(34, 24)),
    "build_steps_a": dict(title="Steps with rails", size=(1.20, 1.23, 0.90), kind="furniture", front=None, origin="end", length=1.2, least=20, look=(34, 20)),
    "build_pillar_a": dict(title="Verandah pillar", size=(0.34, 2.70, 0.34), kind="furniture", front=None),
    "build_awning_a": dict(title="Striped awning", size=(2.00, 0.62, 1.01), kind="furniture", front=None, origin="end", length=2.0, least=20, look=(30, 14)),
    "build_signboard_a": dict(title="Blank shop sign with lamps", size=(2.00, 0.82, 0.45), kind="furniture", front=None, origin="end", length=2.0, least=20, look=(26, 10)),
    "build_chimney_a": dict(title="Chimney", size=(0.66, 1.86, 0.54), kind="furniture", front=None, least=20),
}
