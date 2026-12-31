#!/bin/bash
# Rebuilds every .blend from core/layout.py.
#   scripts/build_all.sh            shell -> furniture -> materials -> film scene (about a minute)
#   scripts/build_all.sh --soft     also re-simulates cushions, duvet and throws first
#   scripts/build_all.sh --bake     also re-calculates the interior light (only needed for renders without --live-rooms)
set -e; cd "$(dirname "$0")/.."; PY=${PY:-python}
if [[ " $* " == *" --bake "* ]] && ls cache/gi_* cache/seen_* >/dev/null 2>&1; then
  echo "cache/ still holds light from an earlier calculation, which would be reused. Empty the cache folder yourself, then run this again."; exit 1
fi
if [[ " $* " == *" --soft "* ]]; then for s in seats pillows duvet throws; do "$PY" scripts/soft.py $s; done; fi
"$PY" scripts/build_shell.py; "$PY" scripts/furnish.py; "$PY" scripts/lookdev.py; "$PY" scripts/film.py scene
if [[ " $* " == *" --bake "* ]]; then
  for r in day master; do "$PY" scripts/bake.py mesh $r; "$PY" scripts/bake.py solve $r 48; "$PY" scripts/bake.py apply $r; done
fi
