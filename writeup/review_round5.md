# Writeup review, round 5 (v3, "Equal-Snap Speed")

2026-10-11, US Central. Reviewer: Claude Opus 5.5 subagent, round 5. Role: harsh independent judge (Open Track rubric). Scope: `writeup/writeup.md` (v3), all seven referenced figures, Addenda A to E, result CSVs in `docs/handoffs/`, scripts f09, f10, v10 to v13. Read-only exploratory checks were run in the session scratchpad (`r5_checks.py`); no project file other than this review was written, and no result file was changed.

## Verdict

v3 is a real improvement. It now has one movement aspect (top speed), one new measure, a vivid two-player hook drawn on the field, and a trait test that survives every cheap confound I could throw at it. The faster-than-timed result is the best thing in the project.

It has two strategic weaknesses. First, the comparator is a strawman: the "raw maximum" loses, but a plain 95th percentile of a season's plays does as well as equal-snap speed. Second, and more important, the paper sits on a pre-draft sensor link and does not report it. The Combine sensor's top speed, beyond the 40, already sees about a third of the season-1 faster-than-timed gap. The hero pair shows this directly: Kinchens and Bishop ran 0.20 s apart in the 40, but the sensor clocked their top speeds within 0.07 mph of each other. The paper's own pre-draft section still says "the sensor adds no clear edge". That is the competition's central question, and the data answer it more favorably than the text does.

Score: **7.6 / 10** (v2: 7.35 to 7.4). A credible runner-up candidate. With the fixes below, it could reach finalist range (8.2 to 8.5).

## 1. Number check (writeup vs CSVs)

I checked every number in the writeup against the CSVs. All but four match. The four below are rounding or wording errors.

| # | writeup text | source | correct value |
|---|---|---|---|
| 1 | "defensive line +0.10" (next-season gain) | final_next_season.csv, D1 fix2 DL est 0.0948 | **+0.09** |
| 2 | "Equal snaps still edge it, +0.04 (95% CI −0.07 to +0.14)" | D1 raw2 MEAN4 hi 0.1349 | **+0.13** |
| 3 | "the 90% interval rules out a link as strong as top speed's weakest (0.37)" | final_equivalence.csv; Addendum A3; Figure 6 footer | The margin was **±0.30**, not 0.37. The claim is true as written, because ruling out 0.30 also rules out 0.37, but it understates what was shown and disagrees with Figure 6. Write "rules out \|r\| ≥ 0.30, below top speed's weakest link (0.37)". |
| 4 | "Braking ... cross-drill consistency 0.24 to 0.49, while sensor top speed repeats at 0.90 to 0.98 between 40 attempts" | final_reliability.csv | Braking 0.24 to 0.49 is Spearman-Brown stepped up. Top speed 0.90 to 0.98 is single-attempt r (stepped up: 0.95 to 0.99). The numbers are right but the two are not on the same footing. Say so, or use 0.95 to 0.99. |

Smaller wording issues:
- "mostly from defensive backs (+0.14 to +0.47)" reads like an interval. It is DB raw r 0.14 rising to 0.47. Write "DB partial r rises from 0.14 to 0.47".
- "positive in every group" (D1) is true for the point estimates, but the DL and OL intervals include zero. Add "point estimates".
- "Prediction fitted within group and season" (Figure 1 and Figure 4 footers, f10 comment): f10 fits one model per group for the season-1 slot and one for the season-2 slot. It does not fit per calendar season, so 2023-24 and 2024-25 pairs are pooled. Say "within group, separately for each player's first and second season".
- Data section: "I kept non-nullified scrimmage plays and players with at least 100" is missing its noun ("100 such plays").

Verified exactly, with no mismatch: C1 +0.13 (0.02 to 0.22) and no-pick +0.06 (−0.04 to +0.14); exposure r +0.30 to +0.55 vs −0.16 to +0.19; 63% moved; Jones 7→37 and Crawford 41→8 (asserted in v11); D1 0.59 vs 0.43, +0.16 (0.07 to 0.24), p90 +0.16 (0.07 to 0.28), log plays r 0.60; E1 +0.42 (0.23 to 0.59), raw +0.20 (−0.01 to +0.43), diff +0.22 (0.01 to 0.41); group E1 values; 22/68%/+0.42 and 24/83%/−0.48; 0.13 to 0.15 s conversion; role +0.42 (0.22 to 0.60) and high-safety +0.43 (0.23 to 0.61); D2 +0.17 (−0.04 to +0.36) and +0.18 (−0.01 to +0.34); scouting slope +0.53 (0.39 to 0.67); held-out 0.56→0.55 and CI −0.01 to +0.03; ties 143/274, 52% (41% to 62%); the card table (all 12 numbers, plus the 1.6 mph span); WR turning +0.43 (0.16 to 0.63); 12 and 7 equivalence counts; LOCO minimum +0.24; ≤0.07 sensitivity shift; DL 2025 −0.38 (13 players); Kinchens +0.96/+0.80 and Bishop −1.11/−0.68; high-safety shares 0.86/0.66; tracked 40 r 0.96; 1,924 words (limit 2,000); 7 figures + 1 table (limit < 10).

## 2. Statistical attack on Addenda D and E

My read-only checks used the 114-player E sample, bootstrap 1,000, mean of four groups. They are exploratory and not preregistered. Use them to decide what to preregister next, not as results.

| # | attack | severity | what I found | cheap check to put in the paper |
|---|---|---|---|---|
| S1 | **Strawman comparator.** The raw maximum is the worst possible baseline: its quantile drifts with N. Any fixed-quantile summary should beat it. | **High (novelty and DS)** | Predicting season-2 equal-snap speed, mean r by season-1 measure: FIX1 0.61, **p95 0.63**, p99 0.59, p90 0.57, raw max adjusted for log plays 0.54, raw max 0.44. Predicting season-2 p90: **p90_1 0.71**, p95 0.69, FIX1 0.53. Equal-snap speed is not uniquely better. Its advantage is "fixed exposure", which any percentile shares. | Add one sentence and one line to Fig 3 (or a table row): "A season-1 95th percentile does about as well (r 0.63). What matters is removing playing time, not the exact formula." The defensible reason to prefer equal-snap speed is that it stays on the same scale as a max, and the max is what scouts quote. Say that plainly. |
| S2 | **Shared functional form in D1.** FIX1 and FIX2 use the same estimator. The p90 target was meant to break this. | Medium | It does not fully break it. p90_1 beats FIX1 by 0.18 on the p90_2 target, so quantile matching matters, and the "+0.16 on p90 as well" check partly reflects FIX being closer in quantile to p90 than the raw max is. | Drop "so the result does not depend on measuring both seasons the same way", or replace it with the comparator line from S1. |
| S3 | **Residual confounding through a noisy or different-construct control.** The 40 mixes acceleration and top speed, so "faster than his 40" can mean "higher top end than his 40 implies". That is a Combine-visible trait, not a game-only one. | Medium (interpretation), and also an **opportunity** | Without the 40 control, r = 0.52. With it, 0.42. Adding the Combine sensor top speed lowers it to 0.38 (0.18 to 0.57), so most of the trait is beyond both Combine numbers. But the sensor's beyond-40 part correlates with the season-1 gap at **partial r +0.37 (0.15 to 0.51; DL 0.45, OL 0.37, WR 0.25, DB 0.39)** and with the season-2 gap at +0.20 (−0.03 to +0.40). | Report the E1 + sensor control (0.38). Then preregister Addendum F (see Fix 1): does the sensor-minus-40 residual predict the game gap? |
| S4 | **Calendar season or tracking calibration.** Pairs are 2023-24 or 2024-25. A season-level speed shift would show up in both residuals. | Low | Adding a season-pair dummy: 0.40 (0.21 to 0.57). Adding a rookie-season dummy: 0.46. | One clause: "a season-pair dummy leaves it at 0.40". |
| S5 | **Draft pick, meaning scouts already know.** If pick absorbs the gap, the trait is not hidden. | Low | Adding log pick and undrafted gives 0.45 (0.25 to 0.62). The trait is not priced by draft slot. This is a selling point and the paper does not use it. | Add the line: "Draft pick does not explain it (0.45 with pick)". The market lens fits here. |
| S6 | **Team or scheme persistence.** 96% of the 114 stayed on the same team, so scheme carries over. | Low | Teammates' gaps do not correlate (r 0.04 in season 1, 0.03 in season 2). Controlling for teammates' own-season equal-snap speed gives 0.41. Controlling for own-season dropback share gives 0.40. | One clause in the role paragraph. |
| S7 | **Role persistence beyond alignment.** The limits section says "the role control covers alignment, not coverage call". | Low, and the stated limit is wrong | `player_play.coverage_assignment` exists (MAN, DEEP_HALF, QUARTERS, etc.). Own-season deep-zone and man share as controls give 0.40 (0.20 to 0.58). | Run it under a deviation note. Then replace the limit with the result. |
| S8 | **Playing time inside equal snaps.** Plays still differ in kind across seasons. | Low | Own-season log plays as a control gives 0.40. Raw-max contrast with log plays controlled: still 0.21. The raw max loses for noise reasons, not only exposure. | None needed beyond one clause. |
| S9 | **In-sample residual model, regression to the mean in the persistence counts.** | Low | Leave-one-out residuals give 26 fast players (73% stay positive, season-2 mean +0.56) and 27 slow players (81% stay negative, −0.53). That is no worse than in-sample. The reported season-2 means are already the regressed values, which is correct. | Optional. Per group, the fast-side count for WR is 3 players and 1 stayed (33%), so the pooled 68% hides a WR weakness. Mention it beside "the receiver estimate is the least certain". |
| S10 | **Selection into two 100-play seasons.** The 2025 class cannot enter E (no second season). Coaches may bench players who look slow. | Medium (external validity) | Truncation on playing time usually attenuates correlations, so this is unlikely to inflate E1. But the population is "players who earned two seasons of snaps from the 2023-24 classes". | State "2023 and 2024 classes only" in the trait section. Report how many of the 279 players with 100+ plays qualify (114, about 40%). |
| S11 | **Multiplicity of the v3 pivot.** D and E were written after reviews, after C1 had shown DB drove the Combine gain, and E after D was seen. | Medium (credibility) | The addenda are honest about this. But the paper calls them "pre-registered tests" in the Figure 3 title. | Use "tests fixed in the analysis plan before they ran" (as in the footer). Keep "pre-registered" out of headline titles. |
| S12 | **p90 fragility of the top-speed transfer, omitted from the text.** Figure 7 shows p90 transfer near zero for DL (0.12), OL (0.14) and DB (−0.04). | Medium | The text lists LOCO, floor, pick and role, but not p90. That looks selective, and the figure title "holds across exposure and control checks" is contradicted by its own row. | One sentence: "On a season's 90th-percentile play the link fades for linemen and DBs, so the transfer is about top-end speed, not typical speed." This also explains why equal snaps (a top-end measure) is the right tool. |

Nothing I found overturns E1. It survives every confound I tried (range 0.38 to 0.46). D1 is real against the raw maximum but not unique to equal-snap speed.

## 3. Football, novelty, figures, prose

**Football value (30%).** "Plays faster than he times" is scout language turned into a stable number, and it is not priced by draft slot (S5). That is usable after season 1 for second-contract and role decisions. Weaknesses:
- The decision it changes is narrow. The paper never says what a team does with a +0.5 mph DB beyond "check role". Name one or two decisions and their stakes: deep-safety vs box usage, gunner or special-teams speed roles, contract-year comparison against a slower-timed peer.
- The pre-draft half ("read the 40; the sensor adds no clear edge") is the part NGS and AWS judges will mark down. Their own data (S3, and the `r_add` column of final_transfer_grid.csv: beyond-the-40 partial r +0.08 DL, +0.30 OL, +0.29 WR, +0.22 DB, all positive) say the sensor adds a modest, consistent amount. The paper reports only the two lowest-power tests (MAE and ties) and concludes "no clear edge". That is honest about those tests, but it is the wrong headline when the four-group pattern points one way.
- There is no speed-to-outcome link (the mediation intervals include zero). The limits section says this, which is correct.

**Novelty vs prior art.** Exposure-adjusting a maximum with order statistics is standard in sports science (peak-speed exposure is well known in GPS literature), and fixed-quantile game speed is what most analysts would reach for. The novelty is (a) applying it to Combine-to-game transfer and (b) the faster-than-timed trait test. Williams already showed speed transfers for WR, and Afshar documented sensor reliability. "Speed carries" is not new. "Speed beyond the 40 repeats, is not priced by the draft, and is partly visible on the sensor" would be new.

**Figures (20%).**
- Fig 1 (hero field): the best figure in the project and a real tracking-on-field visual. Defects: Kinchens' path runs off the top of the drawn field, about 6 yards past the sideline, because `set_clip_on(False)` lets it draw outside. Either the coordinates are not in the drawn frame or the play went out of bounds. Check it, and mark the sideline. Also add the sensor top speed to the two labels (21.96 vs 21.89 mph). That one number turns the figure into the paper's sensor story.
- Fig 2: clear. The slopegraph makes the exposure problem obvious. Left-panel labels for WR and DB sit close together.
- Fig 3: clean, but it shows gains in r, which is abstract for a scout. Consider adding the p95 comparator (S1), or keep the figure and move the comparator to text.
- Fig 4: strong. One outlier is clipped at the top of the right panel. Label placement for Eric Watts and Suamataia is ambiguous (the labels sit off their dots).
- Fig 5 (stopwatch), Fig 6 (transfer map), Fig 7 (robustness) are v2 carry-overs. Three audit figures out of seven dilute the v3 story. Fig 7's title is contradicted by its own p90 row (S12). Merge Figs 6 and 7, or move one to the notebook.
- None is animated or interactive. One short animation of the Kinchens play would match the winner pattern in prior-art.md.

**Prose (20%).** Voice rules are met: "I" throughout, no em dashes, no banned words, units and intervals on nearly every estimate, answer-first sections, and the limits are named. Problems:
- Number density is very high in Findings. Several paragraphs carry five or more estimates and read as a results dump, which breaks rule 2 (one idea per sentence).
- The opening claim, "a number a team can trust after one season", overreaches with n = 114, WR CI including zero and 26 to 32 per group. Use "a number that repeats after one season".
- The order is v3 story, then the v2 audit. The "Before the draft, the 40 sets the baseline" and "Why only top speed" sections take about 500 words to argue against the sensor, which the hero figure quietly contradicts.
- The Method section is very compressed. A judge needs one sentence on why n = 100, and the formula should be written as a display equation.

## 4. Scores

| component | weight | v2 (Gemini / Codex) | v3 (this review) | why it moved |
|---|---|---|---|---|
| Football | 30% | 6.3 | **7.2** | Narrow, scout-language trait that repeats and is not priced by the draft. Still argues against the sensor pre-draft. Weak decision examples. |
| Data science | 30% | 7.8 | **7.6** | Tests were fixed before they ran and survive the confound checks. Docked for the strawman comparator (S1, S2), the omitted p90 fragility (S12), the unreported sensor-residual link (S3), and small n per group. |
| Writeup | 20% | 8.5 | **8.0** | Clean voice, clear hook. Too dense in Findings, and the second half pulls against the first. |
| Visualization | 20% | 7.5 | **7.7** | A real field plot and a strong repeat scatter. Fig 1 off-field path, three carry-over audit figures, no animation. |
| **Weighted** | | **7.35 to 7.4** | **7.62** | 0.3·7.2 + 0.3·7.6 + 0.2·8.0 + 0.2·7.7 |

## 5. Ranked fixes to win

1. **Preregister and run Addendum F: does the sensor see "faster than timed" before the draft?** Partial r of the Combine sensor top speed with the season-1 and season-2 gaps (holding the 40 and size fixed), mean of four, bootstrap. Also: E1 with the sensor as an extra control. Write it before running. My exploratory numbers (+0.37 and +0.20) say it will likely be positive for season 1. Then reframe the pre-draft section from "the sensor adds no clear edge" to "the sensor's top speed beyond the 40 previews part of the gap; the tie and MAE tests are too coarse to see it", and report the four-group beyond-the-40 r_add pattern (+0.08 to +0.30, all positive) with its pooled interval. Put the sensor values for Kinchens and Bishop in Figure 1. *Impact: Football +0.6 to +0.8, DS +0.2, Writeup +0.2. This is the single change that answers the host's question with a yes.*
2. **Replace the strawman.** Add a p95 (and raw-max-adjusted-for-log-plays) comparator to the D1 text or Figure 3. State that any fixed-exposure measure works, and that equal-snap speed is preferred because it stays on the max scale scouts quote. Drop the "does not depend on measuring both seasons the same way" sentence. *Impact: DS +0.3 (removes the first thing a quant judge will attack).*
3. **Show the confound checks in one compact row or sentence.** With pick 0.45, sensor 0.38, season pair 0.40, coverage assignment 0.40, team context 0.41, dropback share 0.40, LOO persistence 73%/81%. Preregister them as a single deviation note before rerunning in f10. Replace the "role control covers alignment, not coverage call" limit with the coverage-assignment result. Add "draft pick does not explain it". *Impact: DS +0.2, Football +0.2.*
4. **Cut the v2 audit to make room.** Fold Figs 6 and 7 into one small panel or move them to the notebook. Shrink "Why only top speed" to three sentences. Add the p90 fragility sentence (S12). Use the freed words for two concrete team decisions with a named player each, plus the WR caveat (3 fast WRs, 1 repeat). *Impact: Writeup +0.3, Football +0.2, Viz +0.1.*
5. **Fix Figure 1 and add one motion asset.** Clip or explain the off-field path, draw sidelines, and add the sensor top speed to the labels. Make a 6 to 8 second GIF of the Kinchens and Bishop plays side by side, colored by speed. *Impact: Viz +0.3 to +0.4.*
6. **Fix the four number and wording mismatches** in section 1, and soften "trust after one season" to "repeats after one season". *Impact: small, but a judge who catches 0.37 vs 0.30 docks DS.*
7. **State the sample plainly:** 2023 and 2024 classes only, 114 of 279 players with 100+ plays, 26 to 32 per group. *Impact: DS credibility +0.1.*

If fixes 1 to 5 land cleanly, I would expect about 8.2 to 8.4 (Football 8.0, DS 8.1, Writeup 8.4, Viz 8.2). That puts it in finalist range.

## Notes on what I did and did not do

- Exploratory script: `C:\Users\DomBa\AppData\Local\Temp\claude\C--Users-DomBa-DOM-3-Kaggle-nfl-big-data-bowl-2027\962e35c3-d76d-4764-9a68-23f3273cdf45\scratchpad\r5_checks.py`. It reads `data/parquet` and `docs/handoffs`, writes nothing, and copies no data out of `data/`. Its numbers are not preregistered and must not go into the writeup without a written addendum and a rerun in the project scripts.
- No Kaggle upload, no CLI, no secrets read. `writeup.md` and all other existing files are unchanged.
