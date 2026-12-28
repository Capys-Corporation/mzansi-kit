"""What is known about every thing before it is built: one plain table per group.

title  the name people read        size   width, height, depth in metres (within 10 %)
kind   which triangle limit        front  colour on the front, colour on the back (proves the direction)
Optional: body (size without mirrors), parts (loose pieces), most (own triangle limit),
look (camera azimuth and elevation for its picture), side (view of the flat drawing).
No Blender needed here, so the checker and the sheets can read it.
"""
import importlib
import pkgutil

# the sections of the guide and of the picture sheets, in order: title, name of the sheet, first word of the file names
SECTIONS = (
    ("People", "people", ("people",)), ("Homes", "homes", ("home",)), ("Building parts", "parts", ("build",)),
    ("Walls, fences and gates", "walls", ("wall",)), ("Shops and stalls", "shops", ("shop",)), ("Town and farm", "town", ("town", "farm")),
    ("Mine and harbour", "works", ("mine", "harbour")), ("Clinic, office and rescue", "care", ("care", "office", "rescue")), ("Vehicles", "vehicles", ("veh",)),
    ("Street and yard", "street", ("street", "yard")), ("Road signs and road", "road", ("sign", "road")),
    ("Food", "food", ("food",)), ("Household things", "household", ("gear",)), ("School", "school", ("school",)),
    ("Sport and games", "sport", ("sport",)), ("Celebrations", "celebrations", ("party",)), ("Animals", "animals", ("animal",)),
    ("Plants and landscape", "plants", ("nature",)),
    ("Marks for adverts", "marks", ("mark",)),
)
PLACE = {word: i for i, (_, _, words) in enumerate(SECTIONS) for word in words}
found = {}
for module in pkgutil.iter_modules(__path__):
    for name, fact in importlib.import_module("facts." + module.name).FACTS.items():
        if name in found:
            raise ValueError("two things are called " + name)
        found[name] = fact
FACTS = {name: found[name] for name in sorted(found, key=lambda n: PLACE[n.split("_")[0]])}        # as written within a section


def section(sheet):
    """The names of the things in one section."""
    i = [s[1] for s in SECTIONS].index(sheet)
    return [name for name in FACTS if PLACE[name.split("_")[0]] == i]
