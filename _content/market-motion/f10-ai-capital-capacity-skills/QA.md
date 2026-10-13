# F10 Revision 5 QA note: what was actually inspected

This covers the final render, `ai-capital-capacity-skills.mp4` (43.6 MB), from the current `scene.html` and
`render.mjs`. Revision 5 brings brand-consistent statement type, the MARKET INTELLIGENCE header, and the "Find your
space." end card with the licence footer. The film is now 35 s; the limits were 45 s and 120 MB.

## Brand check of the closing slides (the reported issue)

| Item | Before (Revision 4) | Now | Source |
|---|---|---|---|
| Statement lines (title, foundations, question) | 84 px, first line 800 and the rest 600; question's last line in Ice Blue | **Inter 600, 88 px, line-height 1.05, −0.02em, white, every line the same** | Design-system guide §4, hero headline at Reels size |
| Header top-right | Missing | **`MARKET INTELLIGENCE`, Inter 600 18 px, +0.22em, uppercase, Mist, right edge x 984** | Production spec §1 |
| End card | None | **`Find your` / `space.` at 160 px, Inter 600, −0.025em. Only "space" in the Unicorn gradient** | Guide §4 tagline; approved reel's end-card size |
| Licence footer | None | **`The Prop Co Real Estate Space LLC OPC` / `Broker Licence No. 202400892044`**, Inter 400 22 px Mist, two centred lines ending at y 1600 | Guide §6a: locked wording, split on Reels |

These were measured in the browser by `qa.mjs`:
- **Statement lines:** every one computes to `88px 600 -1.76px 92.4px rgb(255,255,255)`.
- **Header:** `18px 600 3.96px`, with its right edge at 984.
- **"space":** clipped to text with the 135° `#AABCFF → #E0ADF9` gradient.
- **Weights in use:** 400, 600 and 700. The 700 is only on the hero figures, which follow the production spec.

## Machine checks (run on the final scene and render)

| Check | Result |
|---|---|
| Container (`ffprobe`) | H.264 High, 1080 × 1920, yuv420p, 30/1 fps, **1,050 frames, 35.000 s, 43.6 MB**. No audio stream |
| Native length | Every frame is rendered at `t = i/30`. Nothing is stretched |
| Decode | Clean |
| Fonts / network | Only Inter is used · 0 network requests |
| Copy | All 8 blocks match the copy exactly, in order. No other text |
| Data holds ≥ 2.5 s | US$1.5bn 2.70 s · 1GW 2.70 s · 95% 2.60 s |
| Overview ≥ 4.5 s | 4.67 s |
| Other holds | Title 2.63 s · foundations 2.73 s · question 3.73 s · end card fully on at 31.80 s, holding 3.2 s to the end |
| Sources while figures are on | 0 violations on all 1,050 frames |
| 95% split before the number | 950 Ice Blue + 50 Soft Violet settled at the first 95% frame (11.77 s), and on every hold frame |
| Text keep-out | 0 particles inside glyph boxes |
| Particle identity | Constant at 24,000 |
| Render determinism | Frames 402 and 855 are identical to isolated renders. Frame 1005 differs by at most 1 level |

## Looked at by eye

- **The eight stills** in `stills/`:
  - title 1.8 s
  - US$1.5bn 5.3 s
  - 1GW 9.3 s
  - 95% 13.4 s
  - overview 18.7 s
  - foundations 24.0 s
  - question 28.5 s
  - end card 33.5 s
- **The end-card frame** at full resolution:
  - "space." gradient
  - centring
  - the licence lines inside the safe area
- **A contact sheet** of the MP4 (`contact-sheet.jpg`, 1 fps, 35 frames).

## For review

- **Brand-source conflicts.** The guide and the production spec disagree on several points (hero weight, source
  font, tagline size, header position, Soft Violet, logo on the end card). The resolution is tabled in
  `COPY-SOURCE-MANIFEST.md`.
- **Licence footer line break.** It is two lines, so the "·" becomes the break. This is what the guide prescribes
  for Reels, because one line would cross x 920.
- **Bright bursts.** The flare from the sphere into the wave (about 15 s) and the dispersal into the end card (about
  30 s) are the two brightest moments.
- **Carried over:** the sources are the brief's wording and were not re-fetched.
