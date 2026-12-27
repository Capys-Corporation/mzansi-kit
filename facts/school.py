"""The school. The front of a building is the side with its doors."""

FACTS = {
    "school_desk_double_a": dict(title="Double school desk with bench", size=(1.20, 0.764, 0.817), kind="furniture", front=("blue", None), look=(35, 24)),
    "school_desk_single_a": dict(title="School desk and chair", size=(0.600, 0.773, 1.01), kind="furniture", front=None, look=(40, 24)),
    "school_chalkboard_a": dict(title="Chalkboard", size=(2.50, 1.88, 0.670), kind="furniture", front=("tank_green", None), look=(24, 12)),
    "school_bag_a": dict(title="School bag", size=(0.376, 0.444, 0.312), kind="small", front=("yellow", None), look=(28, 14)),
    "school_books_a": dict(title="Books, pencils and an apple", size=(0.471, 0.175, 0.430), kind="small", front=None, look=(30, 32), side="raised"),
    "school_bell_a": dict(title="Hand bell", size=(0.208, 0.324, 0.208), kind="small", front=None, look=(30, 16)),
    "school_gate_a": dict(title="School gate with a blank board", size=(4.34, 3.22, 0.540), kind="furniture", front=("yellow", None), look=(26, 12)),
    "school_classroom_prefab_a": dict(title="Prefab classroom", size=(7.70, 3.67, 7.18), kind="house", front=("steel", None)),
    "school_classroom_brick_a": dict(title="Brick classroom block", size=(12.60, 4.21, 8.90), kind="house", front=("steel", None), most=3700),
    "school_tuckshop_a": dict(title="Tuck shop", size=(3.80, 2.94, 3.85), kind="house", front=("orange", None)),
    "school_flagpole_a": dict(title="Flagpole without a flag", size=(1.73, 6.05, 1.92), kind="prop", front=None, look=(30, 14), most=1800),
    "school_taps_a": dict(title="Drinking taps", size=(2.48, 1.12, 0.600), kind="furniture", front=None, look=(28, 24), most=3300),
    "school_climbing_frame_a": dict(title="Climbing frame", size=(1.86, 1.73, 2.46), kind="furniture", front=None, look=(38, 18)),
    "school_swings_a": dict(title="Swings", size=(3.56, 2.38, 1.97), kind="furniture", front=None, look=(34, 16)),
}
