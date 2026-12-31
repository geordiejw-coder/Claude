#!/bin/bash
# Renders all shots, then assembles the film. Finished frames are skipped, so it can be stopped and started again at any time.
#   scripts/render_all.sh draft     the settings of out/saadiyat-lagoons-z1v5-walkthrough-v3-DRAFT.mp4
#   scripts/render_all.sh final     1080 x 1920, everything path-traced live (GPU)
cd "$(dirname "$0")/.." || exit 1; PY=${PY:-python}; M=${1:-draft}; RAW=renders/$M/raw; FR=renders/$M/frames; mkdir -p "$RAW" "$FR"
run() { bash scripts/run.sh "$1" "$RAW" "${@:2}" || exit 1; }
if [ "$M" = final ]; then
  A="--size 1080x1920 --adaptive 0.01"
  run live $A --spp 256; run slab $A --spp 256; run bare $A --spp 256
  for r in living kitchen master; do run $r $A --spp 512 --live-rooms; done
  run dusk $A --spp 768
else
  run live --size 864x1536 --spp 20; run slab --size 864x1536 --spp 20; run bare --size 864x1536 --spp 20
  run living --size 864x1536 --spp 24 --frame-end 367; run living --size 792x1408 --spp 24 --frame-start 367
  run kitchen --size 720x1280 --spp 24; run master --size 864x1536 --spp 24; run dusk --size 864x1536 --spp 48
fi
"$PY" scripts/assemble.py frames "$RAW" "$FR" && "$PY" scripts/assemble.py mp4 "$FR" "out/walkthrough-$M.mp4" && "$PY" scripts/assemble.py sheet "$FR" "out/walkthrough-$M-contact-sheet.jpg"
