"""More loose building parts, on the grid of facts/build.py. Sizes: an inside wall is half a brick with plaster on both
sides, 10 cm; a door leaf is 813 x 2032 mm; steps climb 18 cm for every 25 cm, 15 of them make one storey of 2.7 m.

Where they go beside the parts of facts/build.py, with y = 0 at the floor and z = 0 on the line of the wall:
floors at y -0.02; the ceiling at y 2.608 (its boards then lie on 2.70); roof slopes and the hip corner at y 2.44; balcony,
gutter, lean-to roof and ramp have z = 0 on the OUTSIDE face of the wall, so they go at z +0.10. The ramp climbs 35 cm,
as build_steps_a does. The iron wall is as high as the other walls, 2.7 m, so that the same roofs fit on it."""

_WALL = dict(kind="furniture", front=None, origin="end", length=2.0)
_FLOOR = dict(_WALL, look=(30, 34), side="top", least=100)

FACTS = {
    "build_wall_inner_a": dict(_WALL, title="Inside wall", size=(2.00, 2.70, 0.165), least=20),
    "build_wall_inner_door_a": dict(_WALL, title="Inside wall with a doorway", size=(2.00, 2.70, 0.186)),
    # its hinges are at x = 0, so it turns about its own origin
    "build_door_panel_a": dict(title="Loose wooden door", size=(0.813, 2.03, 0.162), kind="furniture", front=None, origin="end", length=0.813, look=(24, 10)),
    "build_door_steel_a": dict(title="Steel stable door", size=(0.905, 2.10, 0.169), kind="furniture", front=None, parts=("bottom", "top"), look=(26, 12)),
    "build_floor_concrete_a": dict(_FLOOR, title="Concrete floor", size=(2.00, 0.125, 2.00)),
    "build_floor_lino_a": dict(_FLOOR, title="Lino floor", size=(2.00, 0.125, 2.00)),
    "build_floor_wood_a": dict(_FLOOR, title="Plank floor", size=(2.00, 0.125, 2.00)),
    "build_floor_stoep_red_a": dict(_FLOOR, title="Polished red stoep floor", size=(2.00, 0.125, 2.00)),
    "build_ceiling_a": dict(_WALL, title="Ceiling panel with a light", size=(2.00, 0.15, 2.00), look=(30, -26)),
    "build_stairs_straight_a": dict(title="Inside stairs", size=(1.04, 3.78, 3.78), kind="furniture", front=None, look=(52, 16), side="left"),
    "build_balcony_a": dict(_WALL, title="Balcony with a rail", size=(2.00, 1.20, 1.10), look=(32, 20)),
    "build_ramp_access_a": dict(title="Access ramp with rails", size=(1.50, 1.29, 4.60), kind="furniture", front=None, origin="end", length=1.5, look=(38, 20)),
    # it ends a row of roof slopes: nothing follows it along x
    "build_roof_corner_a": dict(title="Hip roof corner", size=(2.48, 1.68, 2.48), kind="furniture", front=None, origin="end", length=2.48, look=(40, 26)),
    "build_roof_leanto_a": dict(_WALL, title="Lean-to roof on poles", size=(2.00, 2.38, 2.00), look=(32, 14)),
    "build_roof_sheet_rusty_a": dict(_WALL, title="Rusty roof slope", size=(2.00, 1.63, 2.48), most=3000, look=(34, 24)),
    "build_gutter_a": dict(_WALL, title="Gutter and downpipe", size=(2.00, 2.63, 0.49), look=(32, 14)),
    "build_wall_window_wide_a": dict(_WALL, title="Wall with a wide window", size=(2.00, 2.70, 0.325)),
    "build_wall_garage_a": dict(title="Wall with a garage door", size=(3.00, 2.70, 0.246), kind="furniture", front=None, origin="end", length=3.0, parts=("door",)),
    "build_wall_hatch_a": dict(_WALL, title="Wall with a serving hatch", size=(2.00, 2.70, 1.28), parts=("flap",)),
    "build_wall_half_done_a": dict(_WALL, title="Half-built block wall", size=(2.00, 1.61, 0.23), look=(32, 24)),
    "build_wall_iron_a": dict(_WALL, title="Iron sheet wall", size=(2.00, 2.70, 0.20)),
    "build_wall_glass_a": dict(_WALL, title="Glass office wall", size=(2.00, 2.70, 0.10)),
}
