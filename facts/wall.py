"""Walls, fences, gates and the openings that go in walls.

Ordinary real sizes, written down before the models were made: precast walls are
slabs about 30 cm high in posts about 2 m apart, six high; a plastered boundary
wall about 2.1 m with about half a metre of electric fence on top; palisade
panels 3 m long and about 2.1 m high; a driveway gate about 4 m wide; a cottage
pane window about 1.5 x 0.95 m; a door leaf 813 x 2032 mm.

origin="end": the piece starts at x = 0, z = 0 is the line of the wall and the
next piece starts `length` metres along.
"""

FACTS = {
    "wall_precast_panel_a": dict(title="Precast wall", size=(2.0, 1.92, 0.15), kind="furniture",
                                 front=("concrete", "concrete_dark"), origin="end", length=2.0),
    "wall_precast_post_a": dict(title="Precast post", size=(0.15, 1.92, 0.15), kind="prop",
                                front=("concrete", "concrete_dark"), origin="end", length=0.15),
    "wall_high_electric_a": dict(title="Wall with electric fence", size=(3.0, 2.65, 0.4), kind="furniture",
                                 front=("reflect", None), origin="end", length=3.0),
    "wall_high_pier_a": dict(title="Wall end pier", size=(0.35, 2.66, 0.4), kind="prop",
                             front=None, origin="end", length=0.35),
    "wall_palisade_a": dict(title="Palisade fence", size=(3.0, 2.14, 0.08), kind="furniture",
                            front=("charcoal", "galv_dark"), origin="end", length=3.0),
    "wall_palisade_post_a": dict(title="Palisade post", size=(0.08, 2.18, 0.08), kind="prop",
                                 front=("charcoal", "galv_dark"), origin="end", length=0.08),
    # the track runs on behind the next piece of wall, so the gate has somewhere to go
    "wall_gate_sliding_a": dict(title="Sliding gate", size=(8.6, 2.3, 0.7), kind="furniture", most=900,
                                front=("mortar", "charcoal"), origin="end", length=4.4, parts=("leaf",),
                                look=(24, 18)),
    "wall_window_barred_a": dict(title="Window with burglar bars", size=(1.75, 1.2, 0.2), kind="prop",
                                 front=("charcoal", None)),
    "wall_door_security_a": dict(title="Security door", size=(1.1, 2.2, 0.22), kind="furniture",
                                 front=("charcoal", None), parts=("door", "gate"), look=(26, 12)),
}
