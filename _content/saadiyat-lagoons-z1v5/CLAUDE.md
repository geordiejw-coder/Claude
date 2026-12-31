# For Claude Code
Read `HANDOFF.md` before changing anything; section 9 lists the client's fixed rules.
- Positions live only in `core/layout.py` (metres), on-screen text only in `core/brand.py`, folders only in `core/paths.py`. Do not hard-code them in scripts.
- Run commands from the project root with the `.venv` (Python 3.13, `bpy` 5.3.1). Save scenes through `common.save()`, which keeps paths relative.
- After a layout change: `python core/layout.py`, `bash scripts/build_all.sh`, `python scripts/film.py check`, then one test frame per affected shot.
- `archive/` is history. Do not edit or import from it.
- Never commit `refs/`, `assets/` or `blend/`: the repository is public.
