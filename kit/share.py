"""Spread a long list of things over several programs that run side by side (JOBS in make.sh)."""
import json
import os
import time


def take(argv, names):
    """`--share 1/3` in the arguments: keep the second of three equal parts of the list."""
    if "--share" not in argv:
        return names
    i = argv.index("--share")
    mine, of = (int(v) for v in argv[i + 1].split("/"))
    del argv[i:i + 2]
    return names[mine::of]


def add_to(path, new):
    """Put entries into a JSON file that other programs write as well."""
    lock = path + ".lock"
    for _ in range(600):
        try:
            os.mkdir(lock)
            break
        except FileExistsError:
            time.sleep(0.1)
    else:
        raise SystemExit("another program holds " + lock)
    try:
        old = json.load(open(path)) if os.path.exists(path) else {}
        old.update(new)
        with open(path + ".new", "w") as handle:
            json.dump({name: old[name] for name in sorted(old)}, handle, indent=1)
        os.replace(path + ".new", path)
    finally:
        os.rmdir(lock)
