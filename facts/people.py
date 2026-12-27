"""People: invented, in everyday clothes. Every body, age, skin and dress can do every job.

Heights are ordinary for the age. Width counts the arms hanging at the sides; the size is that of the
relaxed pose. `clips` are the movements inside the GLB and FBX files."""

CLIPS = ("idle", "walk", "run", "sit", "wave")


def _p(title, size, look=(24, 8), **more):
    return dict(title=title, size=size, kind="person", front=("black", None), look=look, clips=CLIPS, **more)


FACTS = {
    "people_gogo_a": _p("Gogo in a cardigan", (0.604, 1.60, 0.362)),
    "people_learner_a": _p("School learner with a bag", (0.398, 1.35, 0.356)),
    "people_taxi_driver_a": _p("Taxi driver", (0.644, 1.75, 0.344)),
    "people_trader_a": _p("Street trader in an apron", (0.559, 1.72, 0.379)),
    "people_nurse_a": _p("Nurse", (0.550, 1.67, 0.338)),
    "people_builder_a": _p("Builder", (0.606, 1.72, 0.331)),
    "people_office_worker_a": _p("Office worker", (0.613, 1.79, 0.339)),
    "people_chef_a": _p("Chef", (0.714, 1.83, 0.430)),
    "people_farm_worker_a": _p("Farm worker", (0.584, 1.68, 0.435)),
    "people_petrol_attendant_a": _p("Petrol attendant", (0.581, 1.77, 0.332)),
    "people_car_guard_a": _p("Car guard", (0.572, 1.75, 0.330)),
    "people_grandfather_a": _p("Grandfather", (0.564, 1.69, 0.331)),
    "people_child_a": _p("Small child", (0.307, 1.06, 0.196)),
    "people_teenager_a": _p("Teenager in a hoodie", (0.541, 1.67, 0.321)),
    "people_soccer_fan_a": _p("Soccer fan", (0.660, 1.79, 0.373)),
    "people_commuter_a": _p("Commuter with a bag", (0.560, 1.63, 0.344)),
    "people_mechanic_a": _p("Mechanic", (0.679, 1.84, 0.353)),
}
