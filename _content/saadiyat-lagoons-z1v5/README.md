# Saadiyat Lagoons Z1 V5 walkthrough

50-second vertical film (1080 × 1920, 24 fps, silent), built with Python and Blender 5.3.1. Indicative visualisation: architecture traced from the Aldar plan; furniture, styling and landscaping illustrative.

- **Start here:** `HANDOFF.md` (setup, run order, settings, decisions, known issues)
- **Positions:** `core/layout.py` · **Words and brand:** `core/brand.py` · **Asset licences:** `ASSETS.md`
- **Film:** `out/saadiyat-lagoons-z1v5-walkthrough-v3-DRAFT.mp4` · **Contact sheet:** `out/v3-DRAFT-contact-sheet.jpg`

`assets/`, `blend/` and `refs/` are not in git. They come with the project zip, or can be rebuilt: `python scripts/fetch_assets.py`, `python scripts/soft.py seats` (also `pillows`, `duvet`, `throws`), then `bash scripts/build_all.sh`. The opening plan needs the brochure page in `refs/plans/`.
