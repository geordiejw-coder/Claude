# Saadiyat Lagoons Z1 V5: v3 showcase film

Run order (Blender 5.3.x; Metal is used automatically on a Mac, CPU otherwise):

```
python fetch_assets.py            # CC0 textures, HDRIs, plants -> ./assets (cached)
python build_shell.py             # architecture from parts.json (traced from brochure p48)
python soft.py seats              # cloth-simulated soft goods; also: pillows, duvet, throws
python furnish.py                 # interiors + landscape
python lookdev.py                 # materials, golden-hour light, portals, cameras
python still.py OUT 100 128 qa_02_exterior_hero,qa_03_family_living,...
python titles.py label IN.png OUT.png ; python titles.py card OUT.png
```

Tested with Python 3 plus the `bpy` 5.3.1 module on Linux CPU. The Metal path is written but has not been run on a Mac yet.
Paths: `SAADIYAT_PACK` (brochure pack), `SAADIYAT_ASSETS`, `SAADIYAT_WORK3`.

- **From Aldar:** walls, openings, void, slats, rear facade, pod and Premium Warm finishes (`parts.json`).
- **Ours:** furniture, styling, lighting and planting. Illustrative only.
- **No water:** `furnish.py` fails if any object or material is named water or pool, and the pool provision is wiped from the plan image.
- **Sun:** 19 degrees elevation; the compass direction is set per shot (`AZ` in `lookdev.py`).
