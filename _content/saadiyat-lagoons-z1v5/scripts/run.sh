#!/bin/bash
# scripts/run.sh SHOT OUT_DIR [render.py options] : keeps going until every frame of the shot exists; a crash costs one frame
cd "$(dirname "$0")/.." || exit 1; PY=${PY:-python}; mkdir -p "$2"; n=0
while :; do
  "$PY" scripts/render.py "$1" "$2" "${@:3}" >> "$2/$1.log" 2>&1 && { echo "$1 complete"; exit 0; }
  n=$((n+1)); echo "restart $n after exit" >> "$2/$1.log"; [ $n -ge 25 ] && { echo "$1 gave up, see $2/$1.log"; exit 1; }; sleep 10
done
