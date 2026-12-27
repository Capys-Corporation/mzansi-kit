"""People at work and at home. See facts/people.py for the rules."""
from facts.people import _p

FACTS = {
    "people_parent_baby_a": _p("Parent with a baby on the back", (0.571, 1.693, 0.47), look=(150, 10)),
    "people_toddler_a": _p("Toddler in a romper", (0.297, 0.871, 0.214)),
    "people_pregnant_a": _p("Expectant mother", (0.624, 1.723, 0.467)),
    "people_health_worker_a": _p("Community health worker", (0.642, 1.744, 0.79)),
    "people_paramedic_a": _p("Paramedic with a kit bag", (0.703, 1.715, 0.375)),
    "people_roadworker_a": _p("Road worker with a red flag", (0.872, 1.72, 0.51)),
    "people_collector_refuse_a": _p("Refuse collector with a bag", (0.776, 1.782, 0.394)),
    "people_reclaimer_a": _p("Recycling reclaimer", (0.764, 1.773, 0.701), most=7800),
    "people_electrician_a": _p("Electrician", (0.595, 1.71, 0.338), most=7800),
    "people_game_guide_a": _p("Game guide", (0.63, 1.825, 0.425)),
    "people_shopkeeper_a": _p("Shop keeper", (0.587, 1.638, 0.367)),
    "people_lifeguard_a": _p("Lifeguard with a float", (0.799, 1.81, 0.733)),
    "people_graduate_a": _p("Graduate", (0.713, 1.738, 0.386), most=7800),
}
