# F10 Revision 4 QA note: what was actually inspected

This covers the final render, `ai-capital-capacity-skills.mp4` (35.1 MB), from the current `scene.html` and
`render.mjs`. Revision 4 brings more dynamic motion, burst transitions, a share sphere in place of the flat grid,
and a closing question.

## Machine checks (run on the final scene and render)

| Check | Result |
|---|---|
| Container (`ffprobe`) | H.264 High, 1080 × 1920, yuv420p, 30/1 fps, **900 frames**, 30.000 s. **No audio stream** |
| Native length | Every frame is rendered at `t = i/30`. Nothing is stretched |
| Decode (`ffmpeg -f null`) | Clean |
| Fonts | Only Inter is used. The render fails if any weight is missing |
| Network | 0 requests |
| Copy | All 7 blocks match the copy exactly, in order. No other text |
| Data holds ≥ 2.5 s | US$1.5bn **2.70 s** · 1GW **2.70 s** · 95% **2.60 s** |
| Overview ≥ 4.5 s | **4.67 s** (16.33–21.00) |
| Title / foundations / question | Title 2.67 s · foundations 2.73 s · question fully on at **26.30 s**, holding 3.7 s to the end |
| Sources while figures are on | **0 violations** on all 900 frames, for the beats and each overview row |
| 95% split before the number | At the first frame where 95% has any opacity (11.77 s): **950 Ice Blue + 50 Soft Violet** dots settled |
| Sphere during the hold | 950 + 50 on every readable frame. All dots are a fixed 5.2 px |
| Not compared by size | All three overview figures at 150 px. No shape is scaled by any value |
| Text keep-out | **0** particles inside glyph boxes over 900 frames |
| Particle identity | Constant at 24,000 |
| Render determinism | Full-run frames 159, 402, 615 and 840 are **identical** to isolated single-frame renders. The partial-raster fix from Revision 3 still holds |

Numbers come from `qa-timing.json`.

## Looked at by eye

- **The seven stills** in `stills/`, mid-hold of each state:
  - title 1.8 s
  - US$1.5bn 5.3 s
  - 1GW 9.3 s
  - 95% 13.4 s
  - overview 18.7 s
  - foundations 24.0 s
  - question 28.5 s
- **A contact sheet** decoded from the MP4 (`contact-sheet.jpg`, 1 fps). It shows motion in every state, a burst at
  every state change, and no cuts.
- **Close crops of the sphere** at 12.7, 13.3 and 14.0 s, checking that the 5% cap reads as a separate group.

## Issues found while building Revision 4 and fixed

1. **The 5% was invisible on the sphere.** The cap was white, which is close to Ice Blue, and the back-face dots
   blurred it further.
   - The remainder now follows spec §5 and turns Soft Violet.
   - The far side of the sphere is drawn at 28% alpha, at the same size.
   - The spin axis passes through the cap, so the cap stays facing the viewer.
2. **The first version of the ending was too faint.** It now raises 42 columns of light from the foundation grid
   while the rest of the grid stays lit.

## For review

- **Burst at 14.7–15.2 s.** The sphere bursting into the wave is the brightest moment in the film, a white flare for
  about half a second. Say if it should be gentler.
- **Light columns.** The columns under the question are abstract light. They are not buildings and not a skyline, but
  a viewer could read them as rising towers. That suits the question, but it is worth a look against the "no
  skyline" brand rule.
- **Soft Violet.** It is used only for the 5% remainder, as the production spec describes for share splits.
- **Closing question.** It is new copy added at your request. It makes no claim about prices, rents or jobs.
- **Carried over from Revision 3:**
  - The sources are the brief's wording and were not re-fetched.
  - There is still no "MARKET INTELLIGENCE" label and no licence line.
  - The `/Volumes` spec path is not mounted here, so the repo copy was used.
