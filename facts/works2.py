"""Machines, farm, mine and harbour. Shipping container: the 20-foot box of ISO 668 is 6.058 x 2.591 x 2.438 m. The other sizes are
ordinary ones from general knowledge."""

_SIX = ("wheel_front_left", "wheel_front_right", "wheel_rear_left", "wheel_rear_right", "wheel_rear2_left", "wheel_rear2_right")

FACTS = {
    "veh_excavator_a": dict(title="Tracked excavator", size=(2.96, 4.10, 9.10), kind="vehicle", front=None, look=(42, 14), side="left", parts=("house",), most=9000),
    "harbour_container_a": dict(title="Shipping container", size=(6.06, 2.59, 2.44), kind="house", front=None, look=(38, 14), side="front", parts=("door_left", "door_right"), most=5500),
    "harbour_dolos_a": dict(title="Dolos breakwater block", size=(3.31, 2.95, 3.0), kind="prop", front=None, look=(35, 14)),
    "veh_grader_a": dict(title="Road grader", size=(3.5, 3.55, 8.3), kind="vehicle", front=("steering", "lamp_red"), look=(48, 14), side="left", parts=_SIX + ("blade",), most=10000),
    # a truck of the 90-ton class; there are far bigger ones
    "veh_truck_mine_a": dict(title="Mine haul truck", size=(6.62, 6.12, 10.4), kind="vehicle", front=("steering", "lamp_red"), look=(42, 12), side="left", parts=_SIX[:4] + ("tipper",), most=10000),
    "farm_reservoir_a": dict(title="Round farm dam", size=(6.2, 1.70, 6.3), kind="house", front=None, look=(35, 24), most=5000),
    "farm_harvester_a": dict(title="Combine harvester", size=(6.04, 3.93, 9.5), kind="vehicle", front=("steering", "lamp_red"), look=(44, 14), side="left", parts=_SIX[:4] + ("reel",), most=10000),
    "farm_trailer_cattle_a": dict(title="Cattle trailer", size=(2.34, 2.42, 5.3), kind="vehicle", front=None, look=(142, 14), side="left",
                                  parts=("wheel_axle1_left", "wheel_axle1_right", "wheel_axle2_left", "wheel_axle2_right", "ramp"), most=6000),
    "farm_scarecrow_a": dict(title="Scarecrow", size=(1.38, 1.74, .46), kind="furniture", front=None, look=(25, 8), most=3000),
    "farm_vineyard_row_a": dict(title="Vineyard row", size=(3.0, 1.57, .80), kind="tree", front=None, look=(30, 14), most=5000),
    "mine_headframe_a": dict(title="Mine headgear tower", size=(7.8, 30.5, 12.2), kind="house", front=None, look=(48, 6), parts=("sheave_left", "sheave_right"), most=7000),
    "mine_cart_a": dict(title="Ore cart on rails", size=(.96, 1.24, 1.8), kind="furniture", front=None, look=(40, 18), parts=("axle_front", "axle_rear", "tub"), most=4000),
    "mine_tunnel_a": dict(title="Mine tunnel segment", size=(4.0, 3.0, 4.0), kind="house", front=None, look=(28, 8), most=4000),
    "mine_conveyor_a": dict(title="Conveyor belt", size=(1.94, 3.26, 9.45), kind="house", front=None, look=(50, 14), most=7000),
    "harbour_quay_a": dict(title="Quay edge tile", size=(4.0, 2.11, 4.0), kind="house", front=None, look=(30, 20), most=5000),
    "harbour_buoy_nets_a": dict(title="Buoys, nets and fish crates", size=(2.0, .95, 1.5), kind="furniture", front=None, look=(25, 24), most=4000),
}
