# Saadiyat Lagoons Z1 V5 – indicative walkthrough

**Current film: `out/saadiyat-lagoons-z1v5-walkthrough-v3-DRAFT.mp4`** (50 s, 1080×1920, 24 fps, silent), with `out/v3-DRAFT-contact-sheet.jpg`. Source and notes are in `v3/`.

## Earlier version (v1)

30 s, 1080×1920, 30 fps, silent. **Indicative artist's impression**, not a filmed or handed-over home. No pool or water is modelled.

`out/saadiyat-lagoons-z1v5-indicative-v1.mp4` is the deliverable; `out/contact-sheet.jpg` shows one frame per beat.

## Rebuild
Needs Python with `bpy` 5.3, `numpy`, `scipy`, `pillow`, and `ffmpeg`. `SAADIYAT_WORK` sets the scratch folder. From `scripts/`:

1. `python build_materials.py` – procedural textures
2. `python scene.py` – shell, garden and furniture, with the no-water and nothing-floating checks
3. `python bake_light.py 128` – static indirect light
4. `python dress_context.py` – solid hedges and trees beyond the plot (once, after the bake)
5. `python render.py frames FRAMES 0 900 100 16` – resumable
6. `python finish.py encode FRAMES OUT.mp4` – dissolves, label, end card, H.264 CRF 16

Label and end-card text are in `finish.py`: changing them needs only step 6.

The delivered entrance, formal living, kitchen/living and landing frames were rendered before step 4 existed. A ray test shows they do not see the planting it replaces, apart from a few distant leaves above the garden wall around frames 184-253 (about 0.05 % of the picture).
