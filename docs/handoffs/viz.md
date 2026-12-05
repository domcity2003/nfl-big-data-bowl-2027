# Handoff: VIZ agent (Wave 3b)

First version 2026-10-10; **re-run 2026-10-11 (US Central)** against the post-determinism-fix analysis (analysis.md dated 2026-10-11, Deviation 7). Claude Opus 5.5. Every plotted number comes from `docs/handoffs/analysis.md` or the `final_*` CSVs/parquets it cites. Nothing submitted or uploaded, no secrets read, no data copied outside `data/`.

## Polish round 2 (R3, R4, R5, R7), 2026-10-11
- **R3 Fig 4** subtitle now gives p90 as a reading: "My reading: p90 likely tracks how often a player runs fast (his role) rather than how fast he can run, so DL, OL and DB drop there."
- **R4 Cover** subtitle: "The Combine's acceleration and braking numbers do not carry over."
- **R5 Fig 7** (Figure 6 in the writeup) footer no longer mentions analysis.md. It now reads: "Players chosen by a fixed rule (largest agreeing disagreement per group, at least 200 plays)."
- **R7 Fig 1** footer now ends: "Compare peaks only: the Combine clip starts after the first step."
- Re-rendered Fig 1, Fig 4, Fig 7 and the cover; I looked at each, and nothing overlaps or gets cut off. Numbers are unchanged.

## Polish round 1 (F15-F18), 2026-10-11
- **F15 Fig 1 redesigned.** Left panel is now Addison's **speed over time**: his two clean Combine 40s (22.78 and 22.65 mph peaks; mean 22.7 = his Combine value) against his fastest play inside one fixed 100-play sample (week 3, 2023; peak 20.1 mph), with dashed reference lines at 22.7 mph (Combine value) and 20.5 mph (game value = mean of the sample maxima over 100 draws). The sample is f01's draw 0 (seed 2027, plays sorted by nfl_id, game_id, play_id, numbers attached by row position). v01 asserts that the play's peak equals draw 0 in `final_game_draws.parquet` and that the 100-draw mean equals g_val, and it recomputes speed exactly as a02 does. Right panel is now an added-variable plot (as Fig 3), with Addison highlighted on the line and slope +0.50 [0.27, 0.69]. The engine curve is gone. Display only; no rows are written anywhere.
- **F16 Fig 4** retitled "The top-speed link survives class splits, a 200-play floor, no pick and a role control; p90 is the weak check".
- **F17 Cover** is now the pooled added-variable scatter (232 players, adjusted for size, class, pick and group; v01 asserts the slope equals the pooled +0.53). Headline on the image: "+0.5 mph on Sundays for every Combine mph". Subtitle: "Its acceleration and braking numbers do not." Size is 1800×945.
- **F18 Fig 7** (Figure 6 in the writeup; the image carries no figure number, so nothing to relabel; docstring updated). v07 now asserts Will Anderson's values from `final_case_pool.parquet`: DL, 2023, pick 3, forty 4.60 s, tracked Combine top speed 21.27 mph (21.3), game top speed 17.17 mph (17.2), 1,786 REG plays, z_track −2.16 SD, z_game +1.36 SD.
- Wording: the mph slope now says "goes with" (Fig 1 subtitle, Fig 3 title); no figure says "is worth".

## What changed in the 2026-10-11 re-run
- All seven figures and the cover regenerated from the new files; captions below rewritten with the new numbers.
- Fig 1: game line source renamed `games_fixed100x100`; Addison's game top speed is now 20.5 mph. Both engine lines are now **faded below 18 mph** (the start of the shaded top-end band), so the low-speed crossing no longer draws the eye. Line labels moved next to the solid segments. The cover uses the same fade.
- Fig 2 and Table 1: OL top speed is now full "transfers" / "trust" (dark blue). Fig 2's fill is now driven by `final_trust_table.csv`, so the two can no longer disagree. WR turning shows as "fragile" (passes Bonferroni, fails the p90 rule).
- Fig 4: x-axis widened to −1.0 so the DL 2025-only interval (−0.91 to +0.47) is not clipped; subtitle now says DL, OL **and** DB drop under p90.
- Fig 5: the highlight now uses f02's `beyond_official == "adds"` flag (OL's lower bound is +0.002, prints as 0.00) rather than recomputing it.
- Fig 7: DB case study is Cole Bishop (slower than his forty implies; games agree), replacing Sydney Brown; the count reads 46 of 68 from the CSV.
- Self-checks now assert against the new CSVs: v02 (5 BH and 4 Bonferroni cells; trust cells are "transfers"), v03 (refitted slopes equal `final_scouting.csv` to 1e-3, n 232), v05 (OL is the only top-speed "adds" cell), v06 (exactly the four top-speed cells are "trust"), v07 (68 / 46 and the case names Bond, Young, Bishop + Anderson), v01 (WR n 57).

## Count
**7 items for the writeup: 6 figures + 1 table (rendered as an image).** The limit is fewer than 10, so 2 slots stay free. The cover image is separate (Writeup cover field, not in the body).

| # | file | type | role in the story |
|---|---|---|---|
| 1 | `figures/fig1_hero.png` | figure | hero: same skill, measured twice |
| 2 | `figures/fig2_transfer_map.png` | figure | the punchline: one row lit |
| 3 | `figures/fig3_scouting_line.png` | figure | the effect in mph (usable number) |
| 4 | `figures/fig4_robustness.png` | figure | why to believe it |
| 5 | `figures/fig5_tracking_vs_forty.png` | figure | what tracking adds over the stopwatch |
| 6 | `figures/fig6_trust_table.png` | table | the team output |
| 7 | `figures/fig7_case_studies.png` | figure | named players, with a counter-case |
| - | `figures/cover.png` | cover | 1800x945 px, Writeup cover |

All also saved as SVG (same name). PNGs are 200 dpi, 2,200-2,800 px wide.

If the writeup must cut to 6: fold Figure 5 into the text (WR tracked +0.52 vs forty +0.45; OL adds +0.30 [0.00, 0.53], BH q 0.39). Figure 2 and Table 1 overlap on purpose (statistics vs decision); either can go if space is tight, but keep one.

## How to rebuild
From the project root: `PYTHONIOENCODING=utf-8 PYTHONPATH=scripts .venv\Scripts\python.exe scripts\v0N_*.py`, any order, after f01-f05. Each runs in seconds, is deterministic, and fails loudly if its numbers stop matching the CSVs.
- `scripts/v00_style.py`: shared palette, fonts, title/footer/save helpers.
- `scripts/v01_hero.py` (Fig 1 + cover), `v02_transfer_map.py`, `v03_scouting_line.py`, `v04_robustness.py`, `v05_tracking_vs_forty.py`, `v06_trust_table.py`, `v07_case_studies.py`.
- Notebook port: inline `v00_style` in one cell; `v03` also imports `design` and `load` from `f00_common`.

## Design system
- **Colour roles, fixed across figures:** blue `#2a78d6` = measured at the Combine (tracked); orange `#eb6834` = measured in games; near-black `#3d3c39` = official forty; grays = no evidence. Dark blue `#1c5cab` = transfers / trust; light blue `#b7d3f6` = fragile / care.
- **Colour-blind check:** blue / orange / aqua are the first three slots of a validated categorical set; the dataviz validator in all-pairs mode gives worst CVD dE 9.2 (target >= 8) and normal-vision dE 24.0, all pass on the light surface. Verdicts never rely on colour alone: every cell carries a word (and ✓ / ~ / ✗ in the table), hollow vs filled markers split the case-study groups, square vs round split forty vs tracked.
- Direct labels, no legends; white background; mph wherever the quantity allows (acceleration in mph per second in Fig 1); 95% intervals on every estimate; footers carry source and definitions.

## Captions, takeaways, sources
Voice: The Mathematical Strategist at caption level (data as the subject, takeaway first with number and interval, "I" only if a person is needed, no performed lines); style-guide banned list checked. Each in-image title is already the takeaway; the caption is for the writeup text under the image.

### Figure 1: hero (`fig1_hero.png`)
- **Caption (coordinator's two sentences, plus the panel sentences the new left panel needs).** Figure 1. Across 57 receivers, each 1 mph of tracked Combine top speed goes with +0.50 mph of game top speed (95% CI 0.27 to 0.69), after size, class and pick. Jordan Addison was chosen by a fixed rule as a typical receiver, not a standout. Left: his speed in his two Combine 40s (22.7 mph on average at the peak) and in his fastest play of one fixed 100-play sample (20.1 mph); his game value, that sample maximum averaged over 100 samples, is 20.5 mph. Right: all 57 receivers, both axes adjusted for size, class and pick; band = 95% bootstrap CI.
- **Takeaway.** A fast Combine receiver is a fast Sunday receiver, about half a mph per mph.
- **Source.** Left: `combine_tracking` (his two clean 40 attempts; speed recomputed exactly as in a02) and `game_tracking_2023` (one play, week 3 of 2023), chosen from `siga_game_plays` by f01's draw-0 rule. v01 checks it against `final_game_draws.parquet` (draw 0 and the 100-draw mean) and `final_player_qualities.parquet` (c_val, g_val). Right: `final_player_qualities.parquet` via `f00_common.load()`; `final_scouting.csv` (WR slope). analysis.md sections 6 and 9.
- **Note.** The single-play peak (20.1 mph) and the game value (20.5 mph) differ because 20.5 is the mean of the sample maximum over 100 draws, and draw 0 sits below that mean. Both are labelled on the image. Addison's adjusted dot sits just below the line (residual −0.17 SD), which fits "typical".

### Figure 2: transfer map (`fig2_transfer_map.png`)
- **Caption.** Figure 2. Top speed is the one Combine tracking quality that shows up again in games in every position group: partial r +0.47 (DL), +0.37 (OL), +0.52 (WR) and +0.47 (DB), all Benjamini-Hochberg significant. Of the other 20 cells, only WR turning clears the correction (+0.43, 95% CI 0.16 to 0.63), and it fails the p90 and 2025-class checks, so it is marked fragile. Each cell: partial r with the same quality in regular-season games, holding height, weight, draft class and pick; 95% CI from 2,000 player bootstraps; 24 tests, 5 pass BH where about 1.2 would by chance.
- **Takeaway.** One row lights up; acceleration, braking and re-acceleration do not transfer anywhere.
- **Source.** `final_transfer_grid.csv` (primary rows: r_partial, r_lo, r_hi, n, q_bh, verdict) with fill from `final_trust_table.csv` (trust). analysis.md sections 3 and 7.

### Figure 3: scouting line (`fig3_scouting_line.png`)
- **Caption.** Figure 3. Each 1 mph of tracked Combine top speed goes with +0.53 mph of in-game top speed (95% CI 0.39 to 0.67; 232 players), after height, weight, draft class and pick. The slope is positive in every group: DL +0.51, OL +0.46, WR +0.50, DB +0.70 mph per mph. Dots are adjusted for the controls (added-variable plot), so the line through them is the reported coefficient; band = 95% bootstrap CI; every panel spans the same mph on each axis. Each panel also prints the forty equivalent (pooled +0.26 game mph per 0.1 s faster forty, 95% CI 0.18 to 0.35).
- **Takeaway.** About half a mph on Sundays for every mph at the Combine, in all four groups.
- **Source.** `final_player_qualities.parquet` via `f00_common.load()` (top speed, floor 100); `final_scouting.csv`. analysis.md section 6.

### Figure 4: robustness (`fig4_robustness.png`)
- **In-image title (F16).** "The top-speed link survives class splits, a 200-play floor, no pick and a role control; p90 is the weak check".
- **Caption.** Figure 4. The top-speed link keeps its sign when any one draft class is left out (lowest refit +0.24, DL), at a 200-play floor, without draft pick and with a role control, and every primary estimate sits outside the shuffled-player null band (about ±0.27). Two checks are weak. Under the p90 statistic DL (+0.12), OL (+0.14) and DB (−0.04) drop, because p90 measures how often a player runs fast, which depends on his job, not how fast he can run. The 2025 class alone (13-16 players) is too small to judge, and DL flips there (−0.38, n 13). The placebo, Combine top speed against game braking, is near zero in every group (−0.02 to +0.19).
- **Takeaway.** The result does not hinge on one class, the play floor, the pick control or role.
- **Source.** `final_transfer_grid.csv` (primary CI); `final_robustness.csv` (loco_min/max, floor 200, no pick, role, p90, 2025, shuffle_null_lo/hi); `final_placebo_matrix.csv` (top_speed vs decel). analysis.md section 4.

### Figure 5: tracking vs forty (`fig5_tracking_vs_forty.png`)
- **Caption.** Figure 5. For top speed, tracking mostly repeats the stopwatch: on the same players, tracked top speed and the official forty track game top speed almost equally for DL (+0.47 vs +0.46), WR (+0.52 vs +0.45) and DB (+0.47 vs +0.42; forty sign-flipped so faster is positive). Offensive line is the exception: the tracked number adds +0.30 (95% CI 0.00 to 0.53) beyond the forty, NGS scores, size, class and pick, which is nominal and does not survive correction for 24 tests (BH q 0.39).
- **Takeaway.** A team that already trusts the forty gains little from tracked top speed, except possibly for offensive linemen.
- **Source.** `final_transfer_grid.csv`, top_speed rows: r_partial, r_lo/hi, r_off_same, r_off_lo/hi, r_add, r_add_lo/hi, beyond_official, q_bh_add. analysis.md section 3 (beyond official).

### Table 1 (image): trust table (`fig6_trust_table.png`)
- **Caption.** Table 1. Which Combine drill numbers to trust: top speed in all four groups, WR turning with care, nothing else. "Trust" = multiple-test significant and stable across draft classes, the 200-play floor and the no-pick fit; "care" = significant but fragile (its p90 interval includes 0). Each cell gives the transfer (partial r) and the drill's own test-retest reliability. Braking (0.23 to 0.49) and most OL and DB drill numbers barely repeat at the Combine, so they have little signal to carry into games.
- **Takeaway.** Trust top speed; treat acceleration, braking and re-acceleration drill numbers as noise; watch WR turning.
- **Source.** `final_trust_table.csv` (trust, rel_combine); partial r from `final_transfer_grid.csv` so rounding matches Figure 2; verdict wording from analysis.md section 7.
- **Note.** "Noisy before irrelevant" is stated only where the numbers show it. DL acceleration (Combine reliability 0.70) and re-acceleration (0.85) repeat well and still do not transfer.

### Figure 6 in the writeup: case studies (`fig7_case_studies.png`, file name kept)
- **Caption.** Figure 6. When tracked top speed and the forty disagree by more than 1 SD, game top speed sided with the tracking for 46 of 68 players (68%, binomial p 0.005). Isaiah Bond (WR, undrafted 2025; forty 4.39 s, tracked 24.0 mph, both attempts agree) and Byron Young (DL, pick 77) were faster than their forties implied, at the Combine and on Sundays. Cole Bishop (DB, pick 60) was slower than his 4.45 implied, and his games agreed. Will Anderson (DL, pick 3) is the counter-case: his tracked top speed looked slow for his forty, and his games sided with the forty. Players were picked by a fixed rule (largest agreeing disagreement per group, at least 200 plays). This restates the top-speed result; it is not separate evidence.
- **Takeaway.** The sensors win most disagreements with the stopwatch, not all, so neither number should overrule the other on its own.
- **Source.** `data/parquet/final_case_pool.parquet` (z_track_vs_forty, z_game_vs_forty, mph values); `final_case_studies.csv`. analysis.md section 8.
- **Anderson's values (F18), asserted in v07 from `final_case_pool.parquet`, for analysis.md section 8:** DL, 2023, pick 3; forty 4.60 s; tracked Combine top speed 21.27 mph (21.3); game top speed 17.17 mph (17.2); 1,786 REG plays; tracking vs forty −2.16 SD; games vs forty +1.36 SD.

### Cover (`cover.png`, 1800×945)
Pooled added-variable scatter: 232 rookies in four groups, adjusted for size, class, pick and group, with the fitted line (+0.53, asserted against `final_scouting.csv`). Headline on the image: "+0.5 mph on Sundays for every Combine mph". Subtitle: "Its acceleration and braking numbers do not." The axes carry only arrow labels ("Combine top speed (tracked) →", "Game top speed →"), so the cover cannot read as "speed is lost".

## Open points for the coordinator / notebook agent
1. Figure 1 names Jordan Addison outside the case-study section. The new caption sentence ("chosen by a fixed rule as a typical receiver, not a standout") now does the job of the caution line.
2. Figure 1 left draws one real play's speed trace. It is derived (speed recomputed from x, y) and shown only as an image; no rows leave `data/`. To rebuild it, the notebook needs `combine_tracking`, `game_tracking_2023` and `siga_game_plays`, plus `final_game_draws` for the checks.
3. In Fig 4 the lowest DL leave-one-class-out refit (+0.24) sits just inside the DL null band (±0.26). The caption claims sign stability, not significance in every split; keep it that way in the text.
4. Off-diagonal placebo rate is now 11/120 (9.2%); it is not drawn (Fig 4 shows only the top speed vs braking placebo). The limits section needs the sentence analysis.md asks for.
5. The cover is 1800×945 px (checked). Dominic still needs to confirm the size the Kaggle Writeup form asks for.
6. Old drafts (`draft_signal_*.png`) are Wave-2 artefacts with superseded numbers; do not use them.
