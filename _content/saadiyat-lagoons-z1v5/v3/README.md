# Saadiyat Lagoons Z1 V5: v3 showcase film

Run order (Blender 5.3.x; Metal is used automatically on a Mac, CPU otherwise):

```
python fetch_assets.py            # CC0 textures, HDRIs, plants -> ./assets (cached)
python build_shell.py             # architecture from parts.json (traced from brochure p48)
python soft.py seats              # cloth-simulated soft goods; also: pillows, duvet, throws
python furnish.py                 # interiors + landscape
python lookdev.py                 # materials, golden-hour light, portals, cameras
python still.py OUT 100 128 qa_02_exterior_hero,qa_03_family_living,...
```

That gives the hero stills. The 50 s film continues from there:

```
python film.py scene              # film.blend: animation-ready scene (plants trimmed at the walls)
cp film.blend film_locked.blend   # in the work folder: frozen copy that every shot renders from
python bake.py mesh day   ; python bake.py solve day 48   ; python bake.py apply day      # lighting for living + kitchen
python bake.py mesh master; python bake.py solve master 48; python bake.py apply master   # lighting for the master suite
./run.sh live|slab|bare|living|kitchen|master|dusk RAW --size 864x1536 --spp 24           # numbered PNGs, resumable
python assemble.py frames RAW FINAL      # upscale, dissolves, text, logo, end card
python assemble.py mp4 FINAL OUT.mp4     # H.264 CRF 16, 24 fps, silent
python assemble.py sheet FINAL OUT.jpg   # one frame per second
```

All wording, sizes and positions are at the top of `assemble.py`; changing them needs only the last three steps.
Delivered draft: opening, exterior, master and dusk 864x1536, living 792x1408, kitchen 720x1280, all scaled to 1080x1920 with text drawn at
full size. Samples: 20 opening and exterior, 24 rooms, 48 dusk. For the Mac render use `--size 1080x1920` and raise `--spp`.

Tested with Python 3 plus the `bpy` 5.3.1 module on Linux CPU. The Metal path is written but has not been run on a Mac yet.
Paths: `SAADIYAT_PACK` (brochure pack), `SAADIYAT_ASSETS`, `SAADIYAT_WORK3`.

- **From Aldar:** walls, openings, void, slats, rear facade, pod and Premium Warm finishes (`parts.json`).
- **Ours:** furniture, styling, lighting and planting. Illustrative only.
- **Plot:** 23.00 x 37.63 m = 865.48 sq m, scaled from the dimensioned 22 x 36 m outline on the plan. The house itself is not scaled. No wall, kerb or raised base.
- **No water:** `furnish.py` fails if any object or material is named water or pool, and the pool provision is wiped from the plan image.
- **Sun:** 19 degrees elevation; the compass direction is set per shot (`AZ` in `lookdev.py`).
