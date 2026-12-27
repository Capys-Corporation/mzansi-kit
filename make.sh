#!/bin/sh
# Build everything from nothing.
#   ./make.sh                 models, drawings, preview pictures, checks, tests
#   ./make.sh models drawings check      only those steps
# Needs Blender 5.2 (set BLENDER=/path/to/blender), Python 3 and Node.
# JOBS=3 builds, draws and checks three things at a time.
# WRAP="..." is put in front of every heavy step (a lock, nice, a timer).
set -eu
cd "$(dirname "$0")"
BLENDER=${BLENDER:-blender}
OUT=${OUT:-"$(pwd)/out"}
WRAP=${WRAP:-}
JOBS=${JOBS:-1}
export BLENDER JOBS

shared() {                        # the same step JOBS times side by side, each with its own share of the things
  pids=
  i=0
  while [ "$i" -lt "$JOBS" ]; do
    $WRAP "$@" --share "$i/$JOBS" &
    pids="$pids $!"
    i=$((i + 1))
  done
  for pid in $pids; do wait "$pid" || return 1; done
}
steps=${*:-"models drawings pictures check tests"}

if [ ! -x venv/bin/python ]; then
  python3 -m venv venv
  venv/bin/pip install -q -r requirements.txt
fi
if [ ! -d node_modules/gltf-validator ]; then
  npm install --no-audit --no-fund --silent
fi
mkdir -p "$OUT"

for step in $steps; do
  begin=$(date +%s)
  case $step in
    models)   rm -rf "$OUT/models" "$OUT/textures" "$OUT/stats.json"
              shared "$BLENDER" -b --factory-startup --python-exit-code 1 -P build.py -- --out "$OUT" ;;
    drawings) rm -rf "$OUT/drawings"
              shared venv/bin/python drawings.py --out "$OUT" ;;
    pictures) rm -rf "$OUT/previews"
              shared "$BLENDER" -b --factory-startup --python-exit-code 1 -P preview.py -- --out "$OUT"
              venv/bin/python sheets.py --out "$OUT" ;;
    check)    $WRAP venv/bin/python check.py --out "$OUT" --blender "$BLENDER" ;;
    tests)    $WRAP env OUT="$OUT" venv/bin/python -m unittest discover -s tests -v
              $WRAP "$BLENDER" -b --factory-startup --python-exit-code 1 -P tests/in_blender.py ;;
    *)        echo "unknown step: $step" >&2; exit 2 ;;
  esac
  echo "STEP $step took $(( $(date +%s) - begin )) s"
done
