# Handoff: Saadiyat Lagoons Z1 V5 walkthrough

A 50-second vertical film (1080 × 1920, 24 fps, silent) of a 5-bedroom villa, built entirely in code: Python drives Blender, nothing was placed by hand.
The delivered draft is `out/saadiyat-lagoons-z1v5-walkthrough-v3-DRAFT.mp4`. The next step is a full-quality render on a Mac mini M4.

**Status.** This package was unpacked into a fresh folder on Linux, every scene rebuilt from code and one test frame of each main shot rendered; all matched the draft. **Not yet run on a Mac**: the Metal path is written but untested. Do the three checks in "First hour on the Mac" before committing to a long render.

## Contents
1. [First hour on the Mac](#1-first-hour-on-the-mac)
2. [Folders](#2-folders)
3. [Scripts and run order](#3-scripts-and-run-order)
4. [Versions](#4-versions)
5. [Judgement calls](#5-judgement-calls)
6. [Draft render settings](#6-draft-render-settings)
7. [Full-quality render on the Mac](#7-full-quality-render-on-the-mac)
8. [Known bugs and shortcuts](#8-known-bugs-and-shortcuts)
9. [Rules the film must keep](#9-rules-the-film-must-keep)

## 1. First hour on the Mac

```bash
brew install python@3.13 ffmpeg
cd saadiyat-lagoons-walkthrough-project
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt                     # installs Blender itself as a Python module (242 MB)

# Small zip only (no assets/textures folder): download the free textures and plants, then build the scenes
python scripts/fetch_assets.py && bash scripts/build_all.sh

python core/layout.py                               # check 1: prints the plot, pod and room sizes
python scripts/film.py check                        # check 2: camera path report, a few seconds
python scripts/render.py living renders/test --frame-start 470 --frame-end 471 --spp 128 --live-rooms     # check 3: one full-size frame
```

Check 3 must print `device METAL` and end with `FRAME living 470 1/1 avg …s`. If it prints `device CPU`, stop and fix that first.
Compare `renders/test/living_0470.png` with second 19–20 of the draft.

You do not need the Blender app, but `blend/*.blend` open in Blender 5.3 if you want to look around. Everything uses relative paths, so the folder can live anywhere.

## 2. Folders

| Folder | What |
|---|---|
| `core/layout.py` | **Every position in metres**: plot, levels, walls, openings, rooms, pod, paving, planting, furniture, lamps, sun, cameras, film timeline. Change it here, rebuild, done |
| `core/brand.py` | Every word on screen, with colours, sizes, positions and timings |
| `core/paths.py` | Folder names, all relative to the project |
| `scripts/` | The pipeline (next section) |
| `blend/` | Blender scenes, textures linked by relative path to `assets/` |
| `assets/` | Textures, plants, sky. `assets/generated/` is written by the scripts. Sources and licences: `ASSETS.md` |
| `brand/` | Inter font, sp_ce logos, design tokens |
| `refs/` | The Aldar brochure pages you supplied. Reference only, © Aldar |
| `out/` | Draft film, contact sheet, stills |
| `archive/` | Scripts and contact sheet of the 30-second first version, plus superseded files. History only: they do **not** use `core/layout.py`, and the first film itself is in the GitHub repository, not the zip |
| `renders/`, `cache/` | Created when needed. Frames and light data; both can be rebuilt |

## 3. Scripts and run order

Run everything from the project folder. `bash scripts/build_all.sh` does steps 1–4; `bash scripts/render_all.sh final` does steps 6–7.

| # | Command | What it does | Writes |
|---|---|---|---|
| – | `python scripts/fetch_assets.py` | Downloads the CC0 assets. Needed once with the small zip; the full zip already has them | `assets/` |
| – | `python scripts/soft.py seats` (also `pillows`, `duvet`, `throws`) | Cloth simulation of soft furnishings. Only to change their shape | `blend/soft_*.blend` |
| 1 | `python scripts/build_shell.py` | Walls, openings, stairs, roofs, facade, pod, paving, plot line, opening plan image | `blend/shell.blend` |
| 2 | `python scripts/furnish.py` | Interiors, garden, lawn, lamps. Stops if anything is named water or pool | `blend/villa.blend` |
| 3 | `python scripts/lookdev.py` | Materials, sun, sky, still cameras | `blend/look.blend` |
| 4 | `python scripts/film.py scene` | Animation-ready film scene, plants trimmed at the walls | `blend/film.blend` |
| 5 | `python scripts/bake.py mesh day`, then `solve day 48`, then `apply day`; the same for `master` | Pre-calculated room light. **Only for draft-style renders** | `blend/lit_*.blend` |
| 6 | `bash scripts/run.sh SHOT renders/x/raw [options]` | Renders one shot as numbered PNGs. Finished frames are skipped, crashes restart | `renders/` |
| 7 | `python scripts/assemble.py frames RAW FRAMES`, then `mp4 FRAMES FILE.mp4`, then `sheet FRAMES FILE.jpg` | Dissolves, text, logo, end card, encode, contact sheet | `out/` |

Shots: `live` (plan to terrace), `slab` and `bare` (short helpers for soft reveals), `living`, `kitchen`, `master`, `dusk`.

Helpers: `common.py` (geometry, load and save), `kit.py` (furniture parts), `palms.py` (palm generator), `fast.py` (noise as tiles, for speed), `still.py` (single stills).

**If you change…** a word or logo: step 7 only, after deleting the old `frames` folder. A camera: steps 6–7. Anything else in `layout.py`: steps 1–4, and 5 if you use pre-calculated light, then 6–7.

## 4. Versions

| | Used for the draft |
|---|---|
| Blender | **5.3.1**, as the `bpy` 5.3.1 Python module |
| Python | **3.13.18** (this Blender needs 3.13.x) |
| Python packages | numpy 2.6.0, scipy 1.18.1, Pillow 13.0.0 |
| ffmpeg | 6.1.1 |
| Computer | Linux x86-64, 4 CPU cores, 16 GB, no GPU |

The same Blender, numpy, scipy and Pillow versions are published for Apple Silicon.

## 5. Judgement calls

### Plot and garden
- **Plot outline.** The plan dimensions a 22 × 36 m rectangle, which is 792 sqm. The title area is 865.49 sqm. I scaled the rectangle in proportion to 23.00 × 37.63 m (865.48 sqm). The brochure does not show where the extra area really lies, so **check this against the title plan**.
- **Where the extra went.** The carport sits on the street and west edges, so those stay. The rear gains 1.63 m and the east side 1.00 m. The house is not scaled.
- **Garden depth.** 6.80 m from the rear facade to the plot line, 2.05 m behind the pod, 1.30 m east of it.
- **Plot edge.** No wall, kerb or raised base. A 2 cm line shows during the dollhouse view and fades before the exterior hero. The lawn continues past it to a distant tree belt.
- **Paving, planting and stepping stones** are my design. Paving tones follow the finishes page.
- **No pool or water.** The pool provision is erased from the opening plan.

### House
- Walls and openings are traced from the brochure plan (p48) at 49.5 pixels per metre: good to a few centimetres, not survey-accurate.
- **Family living differs from its printed size.** It traces as 4.97 × 4.18 m; the plan prints 5.00 × 4.50 m. The on-screen label uses the printed figure. The other four rooms match within 3 cm.
- Facade, balcony, slatted void and pod were read by eye from the brochure images. Heights are partly my estimate: 3.4 m ground-floor ceiling, 3.6 m upper floor, 6.8 m living void.
- **Pod and lift.** Brochure p48 says they are not included in the initial price. The pod is shown and the film does not mention this. Decide whether the caption or small print should.
- All furniture and styling is illustrative.

### Brand and text
- **Logo:** no placeholder was needed. It is your official "sp_ce | Real Estate" file, shrinking to the small mark after 3 seconds.
- **"Unicorn"** on the end card is read as the brand gradient (#AABCFF to #E0ADF9) on the word "space". No separate artwork exists in the pack.
- "Find your space." has a full stop, per your brand standard. Contact details from the Equinox videos are left out.
- Soft shading sits behind text because the rooms are bright.
- The first small-print line shrinks to 16.25 px to fit. "INDICATIVE VISUALISATION" is 16 px at 45 %, faint on pale walls.

### Film
- The film is one camera move until the kitchen, then dissolves to the master suite and to dusk. Rooms also dissolve into each other. No hallways or stairs are shown.
- Sun height is 19° throughout. Its direction turns 13° for the master suite so light reaches the bed. This is a lighting choice, not a real compass bearing.
- The master camera was re-planned to keep the whole bed in frame, and an armchair was moved out of its way.

### Simplified to save time
- **Room light is pre-calculated** in the draft for living, kitchen and master. Direct sun, reflections and glass are live.
- Samples and render sizes were cut (next section), then enlarged to 1080 × 1920.
- Rooms the film never enters have simple furniture, only for the dollhouse view.
- Lawn is repeated patches, not individual blades everywhere. Distant trees are copies.
- Two helper shots soften the first floor and lawn appearing, instead of a more elaborate build animation.

## 6. Draft render settings

`bash scripts/render_all.sh draft` holds these exact settings.

| Shot | Frames | Size | Samples | Light | Time per frame |
|---|---|---|---|---|---|
| live | 0–365 | 864 × 1536 | 20 | live, 6 bounces | about 62 s |
| slab, bare | 79–88, 105–113 | 864 × 1536 | 20 | live, 6 bounces | – |
| living | 356–581 | 864 × 1536 to frame 366, then 792 × 1408 | 24 | pre-calculated | about 62 s |
| kitchen | 570–797 | 720 × 1280 | 24 | pre-calculated | about 36 s |
| master | 786–1013 | 864 × 1536 | 24 | pre-calculated | about 53 s |
| dusk | 1002–1109 | 864 × 1536 | 48 | live, 6 bounces | about 103 s |

Times are for the 4-core cloud computer. Common to all: Cycles, no adaptive sampling, OpenImageDenoise (fast prefilter), motion blur shutter 0.35, depth of field on, AgX "Medium High Contrast", indirect clamp 5, no caustics.
Frames were enlarged with Lanczos plus light sharpening. Text is drawn at full size. Encode: H.264, CRF 16, yuv420p, BT.709, no audio.

## 7. Full-quality render on the Mac

`bash scripts/render_all.sh final` is my recommended starting point:

| | Draft | Final |
|---|---|---|
| Size | 720–864 px wide, enlarged | 1080 × 1920, no enlargement |
| Room light | pre-calculated | path-traced live (`--live-rooms`), 9 bounces |
| Samples, exterior / rooms / dusk | 20 / 24 / 48 | up to 256 / 512 / 768 |
| Sampling | fixed | adaptive, noise threshold 0.01 |
| Denoiser | fast prefilter | accurate prefilter |

Suggested order:
1. **Time it first.** Render one frame of each shot at final settings and multiply by the frame counts above. I have no Mac timing, so do not trust any estimate until you have this.
2. **Too slow?** Raise `--adaptive` to 0.02, then lower `--spp`. Keep the size at 1080 × 1920; that is the most visible gain.
3. **Flicker?** Render 24 consecutive frames of each room before the full run. Fine patches that shimmer need more samples, not more denoising.
4. **Match the brightness.** Live rooms come out slightly deeper in the shadows than the draft in my small tests. Adjust exposure in the `GR` table in `scripts/film.py`.
5. **Run overnight** with `caffeinate -i bash scripts/render_all.sh final`. It resumes where it stopped.

Memory: a live room frame used about 6 GB here. A 16 GB Mac should cope; close other apps.

What will look better: finer fabric, stone and grass; cleaner slat shadows; softer corner shading; glass and brass with real reflections of a fully lit room; less smearing on moving plants.

Worth improving while you are there: larger "INDICATIVE VISUALISATION", 2K model textures (add `@2k` to a name in `assets/assets.json`, delete that model's folder, fetch again), more varied lawn near the terrace.

## 8. Known bugs and shortcuts

- **Mac and Metal are untested**, as above.
- **The small zip has no pre-lit scenes** (`lit_day.blend`, `lit_master.blend`). The full-quality render does not use them. For a draft-style render run `bash scripts/build_all.sh --bake`, which is slow without a GPU.
- **The pre-lit scenes do not follow layout changes.** After editing `layout.py`, redo step 5 or use `--live-rooms`.
- **Light cache is reused.** `bake.py solve` skips parts already in `cache/`. Empty that folder before a fresh calculation; `build_all.sh --bake` stops and tells you if it is not empty.
- **Finished frames are skipped,** even after a scene change. Use a new `renders/` folder when settings change.
- **One horizon fix is done in assembly,** frames 224–258: `horizon()` in `assemble.py` tints a pale band at the edge of the lawn. If the sky or haze changes, re-check those frames. Its colour is hard-coded.
- **Three outdoor pots:** their soil had no light in the draft's pre-lit scene. It is fixed in the supplied `lit_day.blend`, so a new render differs from the draft there.
- **What `layout.py` does not hold:** the shape of single objects (chair legs, frame profiles, stitching) stays in the script that models them, relative to the object's own position. The timing of the dollhouse rise is in `build()` in `film.py`; colour and exposure are in `lookdev.py` and `film.py`.
- **Wood grain and veins** may repeat on close inspection.
- The draft's ceilings and the top of the living void are only partly visible, because of the portrait frame.
- CUEW and HIPEW warnings in the logs are harmless: Blender looking for NVIDIA and AMD cards.

## 9. Rules the film must keep

From your briefs, for whoever continues:
- No pool or water. No plot wall, kerb or plinth. No hallway or stair filler. No people or pets. No text on walls or in art.
- No invented price, completion or availability claims.
- Walls, openings and finishes stay locked to the Aldar plan and the Premium Warm palette.
- Wording exactly as in `core/brand.py`, including the licence and permit lines.
- Text stays inside the safe area (the script checks this). Silent, 24 fps, 50 seconds.
- Your GitHub repository is **public**: keep `refs/`, `assets/` and `blend/` out of it (`.gitignore` already does).
