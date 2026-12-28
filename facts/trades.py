"""Street, shop and home."""

FACTS = {
    "street_stand_newspaper_a": dict(title="Newspaper stand, blank", size=(0.513, 1.148, 0.588),
        kind="furniture", front=("white", "blue"), look=(27, 18)),
    "street_box_shoeshine_a": dict(title="Shoe-shine box", size=(0.805, 0.419, 0.471),
        kind="furniture", front=("sky", None), look=(32, 26), most=2400),
    "street_board_notice_a": dict(title="Community notice board", size=(1.580, 2.070, 0.465),
        kind="furniture", front=("white", "wood"), look=(23, 10)),
    "shop_washers_laundry_a": dict(title="Laundromat washers", size=(1.260, 1.140, 0.800),
        kind="furniture", front=("glass", None), look=(26, 16), most=3600),
    "shop_rack_tyres_a": dict(title="Tyre rack of a fitment shop", size=(0.837, 1.440, 0.632),
        kind="furniture", front=None, look=(49, 17), most=4000),
    "shop_workbench_a": dict(title="Mechanic's workbench with a vice", size=(1.500, 1.646, 0.890),
        kind="furniture", front=("maroon", None), look=(29, 17), most=3200),
    "shop_compressor_a": dict(title="Air compressor", size=(0.92, 0.614, 0.438),
        kind="furniture", front=None, look=(32, 17), most=4000),
    "gear_high_chair_a": dict(title="Baby high chair", size=(0.582, 1.020, 0.682),
        kind="furniture", front=("high", None), look=(32, 19), most=2800),
    "gear_hat_stand_a": dict(title="Hat and coat stand", size=(0.776, 1.771, 0.715),
        kind="furniture", front=None, look=(31, 13), most=4000),
    "party_piano_a": dict(title="Upright piano with a stool", size=(1.469, 1.210, 1.150),
        kind="furniture", front=("sign_white", "wood_dark"), look=(22, 25), most=3300),
}
