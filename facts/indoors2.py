"""Things for a room, second part. Ordinary shop sizes from general knowledge."""

FACTS = {
    "care_monitor_vitals_a": dict(title="Blood pressure and heart monitor on a stand", size=(0.55, 1.44, 0.545), kind="furniture", front=None, look=(24, 12), most=4000),
    "care_scale_baby_a": dict(title="Baby scale on a trolley", size=(0.59, 0.99, 0.36), kind="furniture", front=("lamp_green", None), look=(28, 22), most=3600),
    "care_stretcher_a": dict(title="Ambulance stretcher", size=(0.57, 1.04, 1.94), kind="furniture", front=None, look=(48, 18), side="left", most=4000),
    "office_counter_window_a": dict(title="Service counter with a window", size=(1.50, 2.40, 0.66), kind="furniture", front=("lamp_red", None), look=(26, 12), most=3600),
    "office_cabinet_files_a": dict(title="Filing cabinet, one drawer open", size=(0.5, 1.56, 1.02), kind="furniture", front=None, look=(34, 22), parts=("drawer_1", "drawer_2", "drawer_3", "drawer_4"), most=3000),
    "office_printer_a": dict(title="Office printer", size=(0.86, 1.28, 0.71), kind="furniture", front=("lamp_green", None), look=(30, 24), parts=("lid",), most=3000),
    "office_cooler_water_a": dict(title="Water cooler", size=(0.41, 1.43, 0.375), kind="furniture", front=("red", None), look=(28, 14), most=3000),
    "office_table_meeting_a": dict(title="Meeting table with six chairs", size=(2.8, 0.98, 1.9), kind="furniture", front=None, look=(30, 28), most=4000),
    "rescue_hose_reel_a": dict(title="Fire hose reel", size=(0.68, 0.75, 0.32), kind="furniture", front=("sign_white", None), look=(28, 12), most=3600),
    "rescue_extinguisher_a": dict(title="Fire extinguisher", size=(0.23, 0.64, 0.23), kind="small", front=("sign_white", None), look=(24, 14)),
    "rescue_beater_veld_a": dict(title="Veld fire beaters in a rack", size=(1.08, 1.88, 0.38), kind="furniture", front=("lamp_amber", "rubber"), look=(24, 12), most=4000),
    "school_lab_bench_a": dict(title="Science bench with a stool", size=(1.8, 1.22, 0.74), kind="furniture", front=("cream", None), look=(26, 22), most=4000),
    "school_table_feeding_a": dict(title="School meals table", size=(1.94, 1.34, 0.76), kind="furniture", front=None, look=(26, 26), most=4000),
}
