"""Farm, sport and yard. Dimensions include the loose equipment."""
FACTS = {
    # 16 litre backpack, two 400 x 300 mm crates, 40 m span and 4 m flatbed.
    "farm_sprayer_knapsack_a": dict(title="Knapsack sprayer", size=(.713, .868, .528), kind="small", front=None, look=(32, 21)),
    "farm_crates_grapes_a": dict(title="Crates of grapes", size=(.829, .172, .389), kind="small", front=None, look=(24, 36), most=5000),
    "farm_pivot_irrigation_a": dict(title="Centre pivot, one span", size=(40.52, 6.147, 5.5), kind="furniture", front=None, look=(30, 9), most=3000),
    "farm_trailer_flat_a": dict(title="Flat farm trailer", size=(2.26, .955, 5.52), kind="vehicle", front=None, look=(55, 24), side="left"),
    # 15 foot tandem canoe, 7 foot rod, 36.5 inch sticks and a 9 inch stand bag.
    "sport_canoe_a": dict(title="Canoe with a paddle", size=(.9, .575, 4.617), kind="vehicle", front=None, look=(55, 39), side="left"),
    "sport_rod_fishing_a": dict(title="Fishing rod and tackle box", size=(2.133, .324, .39), kind="small", front=None, look=(25, 28)),
    "sport_hockey_set_a": dict(title="Hockey sticks and ball", size=(.94, .073, .253), kind="small", front=None, look=(24, 42)),
    "sport_golf_bag_a": dict(title="Golf bag with clubs", size=(.757, 1.281, .528), kind="small", front=None, look=(42, 16)),
    # 42 cm willow hamper, 46 cm rotary cutting deck.
    "yard_basket_picnic_a": dict(title="Picnic basket on a cloth", size=(.857, .492, .72), kind="small", front=None, look=(30, 30), most=4200),
    "yard_mower_a": dict(title="Lawnmower with a grass bag", size=(.585, 1.047, 1.52), kind="small", front=None, look=(51, 23), most=2700),
}
