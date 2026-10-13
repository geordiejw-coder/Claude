# F10 Revision 5: copy and source manifest

Film: **Abu Dhabi's AI bet: capital, capacity, skills** · `ai-capital-capacity-skills.mp4` · 35 s · 1,050 frames ·
1080 × 1920 · 30 fps

## On-screen copy, verbatim, in order

"Readable" means every line is at full opacity and at rest, as measured by `qa.mjs` (`qa-timing.json`).

| Window | Copy | Readable |
|---|---|---|
| 0–3 s | `A future economy` / `needs more than` / `a headline.` | 0.37–3.03 s (2.67 s) |
| 3–7 s | **`US$1.5bn`** / `Microsoft investment in G42 announced` / `April 2024` · source `Microsoft · 16 Apr 2024` | 3.93–6.63 s (2.70 s) |
| 7–11 s | **`1GW`** / `Stargate UAE cluster announced` / `Abu Dhabi · May 2025` · source `OpenAI · 22 May 2025` | 7.93–10.63 s (2.70 s) |
| 11–15 s | **`95%`** / `Public-sector employees` / `completed AI training` / `Abu Dhabi · 2025` · source `Abu Dhabi DGE · 2025 review · 8 Jan 2026` | 12.10–14.70 s (2.60 s) |
| 15–21.5 s | Three rows, each with its own source:<br>1. `US$1.5bn` · `Investment.` · `Microsoft · 16 Apr 2024`<br>2. `1GW` · `Planned computing capacity.` · `OpenAI · 22 May 2025`<br>3. `95%` · `Skills already developed.` · `Abu Dhabi DGE · 2025 review · 8 Jan 2026` | 16.33–21.00 s (4.67 s) |
| 21.8–25.7 s | `Look at the` / `foundations of the` / `next economy.` | 22.50–25.23 s (2.73 s) |
| 25.6–30.4 s | `How will this shape` / `Abu Dhabi's` / `real estate market?` | 26.30–30.03 s (3.73 s) |
| 30.5–35 s | End card: `Find your` / `space.` (only "space" in the Unicorn gradient), then the licence footer in two centred lines: `The Prop Co Real Estate Space LLC OPC` / `Broker Licence No. 202400892044` | fully on at 31.80 s, holds to 35.0 s (3.2 s) |
| 0.1–30.45 s | Header, top right: `MARKET INTELLIGENCE` (wordmark top left). Both fade out into the end card | — |

**Line breaks.** Three pieces of copy are split across lines because a single line is wider than the 888 px column
at spec sizes. The words themselves are unchanged.

| Copy | Single-line width | Split |
|---|---|---|
| 95% label | 1,022 px at 46 px | Two lines |
| Title | 1,077 px at 84 px | Three lines (730 / 689 / 442 px at 88 px) |
| Last line | 923 px for "Look at the foundations" | Three lines |
| Question | 1,000+ px on one line | Three lines: "How will this shape" 786 px, "real estate market?" 784 px at 88 px |
| Licence footer | 808 px on one line at 22 px; centred it would reach x 944, past the guide's x 920 action-rail edge | Two centred lines, as brand guide §6a prescribes for Reels |

**Styles.**
- **Hero figures:** Inter 700, Ice Blue #AABCFF, at 206 px (with the currency prefix) or 224 px. "US$" and "bn" are at
  0.40 em, and "GW" and "%" at 0.62 em.
- **Labels:** 46 px at weight 600.
- **Supporting lines:** 34 px, Cloud.
- **Sources:** 22 px at weight 400, Mist, with the bottom at y 1558.
- **Overview figures:** 150 px for all three, the same size. Row labels are 34 px.
- **Statement lines** (title, foundations, question): brand guide hero headline at Reels size. Inter 600, 88 px,
  line-height 1.05, −0.02em, solid white, one weight for every line.
- **Header:** official sp_ce wordmark top-left (113 px ink width). `MARKET INTELLIGENCE` top-right in Inter 600 18 px,
  +0.22em, uppercase, Mist, right edge at x 984 (production spec §1).
- **End card:** tagline in Inter 600, 160 px both lines, line-height 1.02, −0.025em, block centred on y 860, as in the
  approved reel. "space" carries the Unicorn gradient `linear-gradient(135deg, #AABCFF, #E0ADF9)`; "Find your" and
  the full stop are solid white. Licence footer in Inter 400 22 px Mist, ending at y 1600. No wordmark on the final
  card, as in the approved reel.
- **Everything else:** no other text, numbers, logos, maps, site plans or CTA.

## Sources (as supplied in the brief; not re-fetched during this build)

| Figure | Publisher | Date | On-screen claim |
|---|---|---|---|
| US$1.5bn | Microsoft | 16 Apr 2024 | Microsoft investment in G42, announced April 2024 |
| 1GW | OpenAI | 22 May 2025 | Stargate UAE cluster announced, Abu Dhabi, May 2025 |
| 95% | Abu Dhabi DGE, 2025 review | 8 Jan 2026 | Public-sector employees who completed AI training, Abu Dhabi, 2025 |

**Source pairing.** Each source is fully on screen before its figure first appears, and leaves only after its figure
has gone. `qa.mjs` checks this on all 1,050 frames, for the three beats and for each overview row: 0 violations.

## The closing question (added in Revision 4 at the reviewer's request)

"How will this shape Abu Dhabi's real estate market?" is a question, not a claim. Nothing on screen says prices,
rents or jobs have moved, and no figure is attached to it. It replaces the "no extra end card" rule from the
Revision 3 brief.

## What the film does not say

- **Cluster status:** it does not say the cluster is online. "Announced" and "Planned computing capacity" are the only
  status words.
- **Chips, jobs and rents:** it says nothing about chips, jobs or rents.
- **The Microsoft money:** it is labelled "Investment" and "Microsoft investment in G42". It is not framed as property.
- **The 95%:** it is labelled as training completed and as "Skills already developed". It is not called productivity.
- **Excluded figures:** it does not mention a 200MW phase or a 5GW campus. It has no housing arrow and no site plan.
- **Comparison:** the three figures are not compared. No shape is scaled by any value, and the overview uses
  identical type sizes with no bars.

## Brand-source conflicts (review if needed)

The design-system guide and the production spec measured from the approved reel disagree in places. Revision 5
resolves them as follows.

| Point | Guide says | Spec / approved reel | Used |
|---|---|---|---|
| Statement lines | Inter 600 88 px, −0.02em, max 3 lines | 84 px, mixing 800 and 600 | **Guide**. This was the inconsistency on the last slide |
| Hero figures | Statistic 600, 220 px, tabular | 700, 206–224 px | **Spec** (unchanged from Revision 4) |
| Source lines | JetBrains Mono 22 px | Inter 400 22 px | **Spec** |
| Tagline size | 88 px on a Reel end card | 160 px (job exception in the approved reel) | **Spec** |
| Header label / right edge | Section label 500 24 px; no text at x > 920 | 18 px 600 +0.22em, right edge x 984 | **Spec** |
| Soft Violet on dark | Only as the far end of the Unicorn gradient | Share-split remainder toward Soft Violet (§5) | **Spec**, for the 5% only |
| Logo on end card | "End card uses the plain wordmark and the tagline" | No logo; the header fades out | **Approved reel** |

Hero numerals are proportional, not tabular, so the "1" in "1GW" sits tight.
