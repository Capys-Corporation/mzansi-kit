"""Things for a room. Ordinary shop sizes from general knowledge; seats are 45 cm, tables 75 cm and counters 90 to 110 cm high."""

FACTS = {
    "gear_cabinet_display_a": dict(title="Display cabinet with the best plates", size=(1.21, 1.99, 0.47), kind="furniture", front=("lamp_amber", None), look=(26, 12), most=4000),
    "gear_kitchen_unit_a": dict(title="Kitchen sink unit", size=(1.82, 1.22, 0.67), kind="furniture", front=("white", "wood_dark"), look=(28, 24), most=4000),
    "gear_stove_oven_a": dict(title="Four-plate stove with oven", size=(0.60, 0.96, 0.65), kind="furniture", front=("lamp_red", None), look=(30, 24), parts=("door",), most=3600),
    "gear_bed_double_a": dict(title="Double bed", size=(1.54, 1.04, 2.03), kind="furniture", front=None, look=(40, 26), side="left", most=4000),
    "gear_armchair_a": dict(title="Armchair", size=(0.91, 0.86, 0.89), kind="furniture", front=None, look=(28, 20)),
    "gear_table_coffee_a": dict(title="Coffee table with a doily", size=(1.00, 0.68, 0.60), kind="furniture", front=None, look=(28, 26), most=3600),
    "gear_curtains_a": dict(title="Curtains on a rod, open", size=(1.85, 2.19, 0.14), kind="furniture", front=None, look=(22, 8), parts=("curtain_left", "curtain_right"), most=4000),
    "gear_chairs_stacked_a": dict(title="Stack of plastic chairs", size=(0.61, 1.22, 0.68), kind="furniture", front=None, look=(34, 14), most=4000),
    "gear_brazier_a": dict(title="Imbawula fire drum", size=(0.39, 0.62, 0.35), kind="furniture", front=None, look=(28, 24), most=3600),
    "care_desk_reception_a": dict(title="Clinic reception desk", size=(2.00, 1.29, 0.85), kind="furniture", front=None, look=(30, 20), most=4000),
    "care_bench_waiting_a": dict(title="Waiting room bench", size=(2.00, 0.80, 0.55), kind="furniture", front=("high", None), look=(28, 18), most=3400),
    "care_shelf_medicine_a": dict(title="Medicine shelves", size=(1.28, 2.00, 0.48), kind="furniture", front=None, look=(24, 12), most=4000),
    "care_screen_curtain_a": dict(title="Ward curtain screen", size=(1.68, 1.78, 0.48), kind="furniture", front=None, look=(26, 14), most=4000),
    "rescue_fire_station_a": dict(title="Fire station", size=(12.07, 6.53, 9.45), kind="house", front=None, look=(34, 16), parts=("door_left", "door_right"), most=6200),
    "town_hospital_a": dict(title="Small hospital", size=(18.00, 7.52, 11.50), kind="house", front=None, look=(34, 16), most=7000),
}
