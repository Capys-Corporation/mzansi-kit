"""Every thing in the pack. Each file here holds one group; its table of sizes is in facts/."""
import importlib
import pkgutil

from facts import FACTS

made = {}
for module in pkgutil.iter_modules(__path__):
    if module.name != "common":
        made.update(importlib.import_module("things." + module.name).THINGS)
if set(made) != set(FACTS):
    raise ValueError("in only one of things/ and facts/: %s" % sorted(set(made) ^ set(FACTS)))
THINGS = {name: made[name] for name in FACTS}
