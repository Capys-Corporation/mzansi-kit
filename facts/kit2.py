"""Fences, garden walls, gates and two homes. origin="end": see facts/wall.py. Posts of the mesh fence and the farm fence
are halves, so that two pieces side by side make a whole post."""

_END = dict(kind="furniture", front=None, origin="end")

FACTS = {
    "wall_stone_kraal_a": dict(_END, title="Stone kraal wall", size=(2.00, 1.23, 0.63), length=2.0, most=3200, look=(30, 20)),
    "wall_brush_kraal_a": dict(_END, title="Thorn branch fence", size=(2.00, 1.26, 0.78), length=2.0, most=5000, look=(30, 18)),
    "wall_mesh_chainlink_a": dict(_END, title="Diamond mesh fence", size=(3.00, 1.80, 0.20), length=3.0),
    "wall_wire_farm_a": dict(_END, title="Farm wire fence", size=(3.00, 1.225, 0.13), length=3.0),
    "wall_brick_low_a": dict(_END, title="Low face-brick wall", size=(2.00, 1.00, 0.284), length=2.0),
    # it follows the pieces of wall_precast_panel_a: a post at its start, the next piece brings the next post
    "wall_precast_broken_a": dict(_END, title="Broken precast wall", size=(2.00, 1.925, 1.01), length=2.0, look=(32, 20)),
    "wall_gate_pedestrian_a": dict(_END, title="Small steel gate", size=(1.00, 1.80, 0.14), length=1.0, parts=("leaf",)),
    "wall_gate_swing_a": dict(_END, title="Double swing gate", size=(3.00, 1.83, 0.18), length=3.0, parts=("left", "right")),
    "home_row_rooms_a": dict(title="Row of rented rooms", size=(9.82, 2.70, 4.14), kind="house", front=None, look=(30, 16)),
    "home_halfbuilt_a": dict(title="House being built", size=(7.64, 3.33, 7.57), kind="house", front=None, most=4500, look=(30, 28)),
}
