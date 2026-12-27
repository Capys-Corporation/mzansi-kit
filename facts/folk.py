"""More people. See facts/people.py for the rules."""
from facts.people import _p

FACTS = {
    "people_wheelchair_user_a": _p("Adult using a wheelchair", (0.79, 1.37, 0.91), look=(38, 10), most=9500),
    "people_crutches_a": _p("Adult on elbow crutches", (0.638, 1.77, 0.341), most=8000),
    "people_cane_white_a": _p("Adult with a white cane", (0.566, 1.68, 0.92), look=(38, 10), most=7000),
    "people_runner_prosthetic_a": _p("Runner with a running blade", (0.55, 1.71, 0.33)),
}
