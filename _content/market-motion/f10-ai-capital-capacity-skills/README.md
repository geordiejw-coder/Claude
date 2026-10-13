# F10 Revision 5 — Abu Dhabi's AI bet: capital, capacity, skills

This is an sp_ce market-intelligence film: 35 s and 1,050 natively rendered frames at 1080 × 1920, 30 fps. It is
silent H.264 (High profile, yuv420p). It replaces the 1GW-only cut, which stays untouched in `../f10-ai-bet-physical/`.

| File | What |
|---|---|
| `scene.html` | The whole film: one HTML page, where `renderAt(t)` is a pure function of time |
| `render.mjs` | Headless Chromium (Playwright) → PNG frames → ffmpeg |
| `qa.mjs` | Measures timing, copy, source pairing, the 95% split and text keep-out from the scene. Writes `qa-timing.json` |
| `ai-capital-capacity-skills.mp4` | The render |
| `stills/` | One frame from the middle of each hold (see `QA.md`) |
| `contact-sheet.jpg` | One frame per second, decoded from the MP4 |
| `COPY-SOURCE-MANIFEST.md` | Exact copy, sources, timings and claims guardrails |
| `QA.md` | What was inspected and the results |
| `assets/` | Inter variable TTF and the official sp_ce SVG wordmark, both unchanged |

## Render

```sh
cd _content/market-motion/f10-ai-capital-capacity-skills
NODE_PATH=/opt/node22/lib/node_modules node render.mjs --frames /path/to/frames --workers 4   # ≈ 4 min on 4 vCPU
NODE_PATH=/opt/node22/lib/node_modules node qa.mjs
```

- **Fonts and logo:** before frame 0 the page waits for local Inter (weights 400, 600, 700 and 800) and the logo. If
  either fails, the render stops.
- **Network:** any request that is not `file://` is aborted, and the render fails.
- **Encode:** `ffmpeg -framerate 30 -i f%04d.png -an -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -movflags +faststart`
- **Frames:** every frame is rendered at its own time. Nothing is retimed or stretched.
- **Workers:** each worker runs its own Chromium with `--disable-partial-raster`. Without that flag, screenshots
  alternated with a stale buffer that kept a 1 px text sliver (see `QA.md`).
- **Preview:** open `scene.html` in a browser for a real-time loop, or add `?t=13` for a single moment.

## How the film works

There is one particle system of 24,000 points, seeded once with `mulberry32(0xF10C4)`. Every point keeps its
identity throughout, and every state keeps moving. Slots in each state are matched to particles by screen position
(40 x-bands, then y), so travel stays local.

| State | Picture | Motion | Settled by |
|---|---|---|---|
| 0 | Dense cloud | Turbulent churn | — |
| 1 | Network: 46 hubs, each linked to its 3 nearest | Turns in 3D; material streams along the links with light packets | 3.25 s, before US$1.5bn |
| 2 | Compute-like lattice, 9 × 4 × 5 | Rotates; material streams along every edge; a scan plane sweeps through | 7.6 s, before 1GW |
| 3 | Share sphere: 1,000 equal dots on a Fibonacci sphere | Spins about an axis through the 5% cap, so the cap stays in view | 11.6 s, before 95% |
| 4 | Wave surface under the overview rows | Flows continuously | — |
| 5 | Foundation grid | Light runs along its lines | — |
| 6 | 42 columns of light rising from grid intersections under the closing question | The rest of the grid stays lit | — |
| 7 | Quiet dust deep behind the end card | Slow drift | — |

**Transitions.** Each change of state is a burst. Particles are thrown outward from the old structure's centre, each
with its own seeded kick, then pulled into the new shape. An Ice Blue shockwave ring expands from the old centre.
Motion is drawn as 1-frame light trails, with a flash as each particle lands.

**The 95% sphere.**
- Every dot is drawn at the same fixed size.
- The 950 share dots turn Ice Blue, and the 50 remainder dots turn Soft Violet. That follows spec §5, which tints the
  share Ice Blue and the remainder toward Soft Violet.
- Dots on the far side are drawn quieter but at the same size.
- The split wave finishes at 11.7 s, before the figure starts to appear at 11.75 s.

**What the pictures do not show.** None of the shapes scales with a figure. The overview sets all three figures at
150 px, with no bars.

**Camera and text.**
- The camera makes one continuous orbit around the stage (yaw −14° → +17°), rising and breathing in distance, with no
  cuts.
- A screen-space keep-out, plus a cleared core behind each line of text, keeps particles and rings off the letters.

**Text.** Statement lines use the brand guide's hero headline at Reels size: Inter 600, 88 px, one weight. The header
shows the wordmark and `MARKET INTELLIGENCE`, and fades out into the end card. The end card is "Find your space.",
with only "space" in the Unicorn gradient, and the licence footer below it.

**Brand.** Values follow `MARKET-MOTION-PRODUCTION-SPEC.md` and the pack tokens. The local copy at
`_content/market-motion/` was used.
