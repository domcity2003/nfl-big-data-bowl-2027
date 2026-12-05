# Pre-registration: "Which Combine movements show up on Sundays?"

Written 2026-10-10 (US Central), Claude Opus 5.5 (analysis agent), **before** any final number was run (scripts `f01`-`f05` did not exist when this was written). Binding inputs: Gate 1 and Gate 2 in `docs/decision-log.md`.

**Honesty note.** This is not a blind pre-registration. It follows Wave 2 exploration (SIGNAL-A, B, C), which already looked at combine-to-game correlations with slightly different definitions (game p90 for A, all-frames envelopes for B before the exposure fix). What this document does is freeze the definitions, the statistic, the test grid, the correction and the robustness checks **before** the final run, so the final numbers cannot be tuned. Any deviation found necessary while running is logged at the end of `docs/handoffs/analysis.md` under "Deviations".

## 1. Sample
- Players: the 510 prospects; four position groups DL, OL, WR, DB (combine position). TE is annotation only (not in the correction).
- Games: regular season only (`games.season_type == REG`), plays not nullified by penalty, frames from the `ball_snap` event on.
- Game floor: at least **100** such REG plays with a snap (primary). Sensitivity: 200.
- Exposure fix (binding Gate-2 rule): every game value is computed on a **fixed random sample of 100 REG plays per player, averaged over 5 independent draws** (numpy seed 2027).

## 2. The six qualities (same physics on both sides)
Kinematics for Q1, Q3-Q6 (from `a02_features.py`, unchanged): x, y smoothed by a centred 5-frame (0.5 s) moving average per attempt / per player-play; velocity and acceleration by central differences over 0.2 s; tangential a_t = v·a/|v| (signed), normal a_n = |v×a|/|v| (both only when speed > 0.3 yd/s). Vendor `s`, `a`, `dis` are not used for these (combine `dis` is wrong, `a` is unsigned). Q2 uses SIGNAL-B's profile pipeline (vendor `s` 3-frame smoothed, ds/dt), which was shown to agree with x,y speed (r 0.997-0.999).

| # | quality | Combine value | Game per-play value | Game player value (primary) |
|---|---|---|---|---|
| Q1 | **top speed** (yd/s; reported in mph) | max speed in each Forty attempt, mean over the player's clean attempts (data-check start-glitch attempts dropped) | max speed in the play | **max over the 100-play sample**, mean of 5 draws |
| Q2 | **40-start acceleration** (a0, yd/s²; SIGNAL-B) | intercept of the in-situ acceleration-speed line fitted to the best a per 0.2 yd/s bin of the Forty's accelerating phase, pooled over clean attempts (`b03`) | top-2 tangential accelerations per 0.2 yd/s speed bin | intercept of the in-situ A-S line fitted to the bin envelope of the 100-play sample (bins from 2.0 yd/s for DL/OL, 3.0 for WR/DB, up to the highest bin with ≥ 5 frames), mean of 5 draws (`b04`). This envelope is the profile analogue of the max |
| Q3 | **multi-drill acceleration** (SIGNAL-A composite) | per attempt max positive a_t; z-scored within drill × draft year × group; mean over attempts, then over drills; all drills incl. the Forty; ≥ 3 drills | max a_t | max over 100-play sample, mean of 5 draws |
| Q4 | **re-acceleration at speed** | as Q3 but a_t only where speed > 4 yd/s; all drills incl. Forty | max a_t at speed > 4 | same |
| Q5 | **braking** | as Q3 with −a_t; all drills except the Forty (its clip ends at the line) | max −a_t | same |
| Q6 | **turning force** | as Q3 with a_n at speed > 1 yd/s; drills except the Forty | max a_n at speed > 1 | same |

**Game plausibility ceiling (data-quality rule, fixed after seeing only the overall distribution of per-play values, no link):** a play's value is set missing for that quality if it exceeds what anyone reached at the Combine: top speed > 12.0 yd/s (24.5 mph); any acceleration quality > 11.0 yd/s² (the Combine maximum over all 6,310 attempts is 10.9). This removes tracking spikes (≈0.05% of plays) and contact jolts that a maximum would otherwise pick up.

**Sensitivity statistic:** game p90 over the same 100-play samples (Q1, Q3-Q6). Not used for any headline claim.

## 3. Reliability
- Combine: Q1 and Q2 attempt 1 vs attempt 2, Spearman-Brown to the mean of 2. Q3-Q6 odd vs even drills (alphabetical), Spearman-Brown to 2.
- Game: two disjoint 100-play samples, one from the player's odd-numbered games and one from even-numbered games (players with ≥ 100 plays in each half), same statistic, Pearson r, mean over 5 draws. No Spearman-Brown step-up (a max over 100 plays is not an average); the primary value averages 5 draws, so this is a conservative floor.

## 4. Controls
Height, weight, draft-class dummies (2024, 2025), log overall pick (0 if undrafted) + undrafted dummy (the dummy is dropped if fewer than 3 undrafted are in a cell). Role is **not** a primary control (sensitivity only: DL edge share, OL tackle share, WR slot share, DB outside-CB share, from `lined_up_position` on the same REG plays).

## 5. Statistics per cell (group × quality)
- Observed r (raw); **partial r** on the controls (primary); disattenuated r = partial r / sqrt(rel_C × rel_G) (flagged "not interpretable" if either reliability < 0.30 or the result > 1).
- 95% CI: player bootstrap, 2,000 resamples, percentile. Disattenuated CI = partial-r CI scaled by the same factor (approximate).
- p-value: t-test of the partial r with df = n − 2 − k (k = number of controls). Permutation p (10,000 permutations of the residualised Combine value) reported for every cell.
- **Primary grid: 6 qualities × 4 groups = 24 tests.** Correction over the whole grid: Bonferroni (p < 0.05/24 = 0.0021) and Benjamini-Hochberg FDR (q = 0.05). Verdict: "transfers" = BH-significant; "suggestive" = p < 0.05 but not BH; "no evidence" otherwise.

## 6. "Beyond official" comparison (per cell)
Partial r of the tracked Combine quality with the game quality, holding fixed the controls **plus** the official test it most resembles **plus** `ngs_athleticism_score` and `ngs_college_production_score` (the final NGS score is a blend of these two, so it is left out). Matched test: Q1 forty; Q2 ten-yard split; Q3 ten-yard split; Q4 forty; Q5 short shuttle; Q6 three-cone; if the matched test has fewer than 30 players in the cell, the forty is used. Complete cases. Also reported on the same sample: the official test's own partial r with the game quality (head-to-head). Verdict "adds" = bootstrap CI excludes 0 with the sign of the primary r. BH is also applied within this family of 24.

## 7. The one outcome test (mediation)
One chain per group, fixed here:
- DL: Q3 Combine → Q3 game → **get-off** (mean `player_get_off` on pass rushes; rush = dropback and `blitzing == True`; seconds, lower = faster).
- OL: Q3 Combine → Q3 game → **pressure-allowed rate** (`pressure_allowed` on pass-block snaps).
- WR: Q1 Combine → Q1 game → **separation at pass forward** (route-adjusted: minus the league mean for that route; screens excluded).
- DB: **dropped.** `player_play` has no defender-side coverage outcome (no targeted defender, separation allowed or yards allowed); `cushion` is an alignment choice, not an outcome.

Outcomes: REG only, not nullified, floor ≥ 100 outcome snaps (sensitivity 50). Shrinkage: empirical Bayes per group (beta-binomial method of moments for the rate; normal-normal with each player's sampling variance for the means). Models (all variables standardised within group): a-path game_q ~ combine_q + controls; b-path outcome ~ game_q + combine_q + controls + role share; total outcome ~ combine_q + controls + role share. Indirect = a × b, bootstrap CI (2,000). Three tests; Bonferroni 0.05/3 stated alongside.

## 8. Robustness (run on all 24 cells; summarised for the headline cells)
R1 leave-one-draft-class-out; R2 floor 200; R3 without draft pick (size + class only); R4 permutation test; R5 bootstrap CIs; R6 missing official data: beyond-official with mean-imputed official test + missing flag vs complete case, and the transfer r in players with vs without the official test; R7 p90 vs max; R8 placebos: (a) Combine top speed vs game braking, (b) all 30 off-diagonal Combine-quality × game-quality pairs per group as a null distribution, (c) 1,000 mismatched-player shuffles within group × class; R9 2025 holdout: partial r on 2023-24 vs 2025, same sign = direction check only; R10 role-share control; R11 exposure check r(game value, log REG plays).

**Headline cells (named now, from Gate 2):** Q1 top speed in DL, OL, WR, DB; Q3 multi-drill acceleration in DL (and OL); Q1 WR and Q3 DL beyond-official; Q5/Q6 braking/turning as the expected nulls.

## 9. Making it usable (fixed now)
- Scouting line, top speed: slope of game top speed (mph) on Combine tracked top speed (mph) with the controls, per group and pooled with group fixed effects, bootstrap CI.
- Scouting line, DL acceleration: coefficient of game peak acceleration (yd/s²) per 1 SD of the tracked multi-drill composite, holding fixed the 10-yard split, NGS scores and controls.
- Trust table: per quality × group, reliability (C, G), transfer verdict, beyond-official verdict → "trust / use with care / do not trust".
- Case studies (rule): players in the WR top-speed and DL acceleration cells where the tracked value disagrees most with what the official test predicts (|z residual| > 1) and the game value residual (on official test + controls) has the same sign; ≥ 200 REG plays; top 2-3. Illustrations, not evidence.
- Hero player (rule): a WR with ≥ 300 REG plays, Combine and game A-S fit R² ≥ 0.8, game top speed within 0.5 SD of the value predicted from his Combine top speed, capacity-used near the WR median; the one with the most REG plays.

## Deviations recorded after the first run
Deviations 1-6 (case-study pool, extra reliability column, trust-table thresholds, hero tie-break, role in the mediation a-path, no p90 for a0) are listed in `docs/handoffs/analysis.md`.

**Deviation 7 (2026-10-11, US Central; Gate 3 fix, coordinator decision; Claude Opus 5.5). Bug fix, not a new analysis.**
- **The bug.** The first frozen run (2026-10-10) gave each play its random number by row position. The row order of `siga_game_plays` comes from a parallel `group_by` in `a02_features.py`, so it is arbitrary and changes from run to run. The same seed (2027) therefore picked different 100-play samples whenever `a02` was rerun.
- **What it meant.** The frozen numbers were one arbitrary draw, and with only 5 draws the game value still carried visible Monte Carlo noise. The notebook agent tried 30 alternative draws and found:
  - DL and WR top speed reached p < .05 on every draw; DB on 28 of 30 (93%). (Corrected 2026-10-11 by the coordinator after polish round 2.)
  - OL top speed was significant in only 53% of draws.
  - The OL "tracking adds beyond the forty" estimate moved from +0.35 to +0.16.
  - The frozen DL multi-drill acceleration value (−0.00) was below all 30 draws.
- **The fix.** Fixed before any new result was seen:
  1. Every table is sorted by (nfl_id, game_id, play_id) before a random number is attached, and player tables are sorted by nfl_id before every bootstrap, permutation and shuffle (f01-f05).
  2. The number of draws for every game value rises from 5 to **100**: the game max, the p90 sensitivity, the reliability samples, and the game a0 profile. Game a0 is now computed in `f01` instead of being read from `b04`.
- **Unchanged.** Every other pre-registered choice: statistic, ceilings, controls, grid, corrections, robustness list, outcome test, case-study and hero rules. No draw is selected; the 100-draw average is the result.
- **Checks.**
  - f01-f05 were run end to end three times: all 8 summary CSVs are byte-identical.
  - 5 of 7 derived parquet tables are byte-identical. The other 2 differ only by ≤ 2.2e-16 (floating-point summation order in parallel group means).
  - Monte Carlo SE of the headline partial r (10 batches of 10 draws) is 0.011-0.021.
- **Trust-table fragility rule.** The rule that downgrades a non-top-speed "trust" cell to "use with care" when its p90 CI includes 0 was written after the first run showed the WR turning fragility. It replaces the earlier one-cell judgment override and is disclosed as such.

## Addendum A: three decision tests (written 2026-10-11, US Central, Claude Opus 5.5, before any of them was run)

**Why.** An outside review (`writeup/sol 6.1 review.md`, GPT-6.1 Sol) found that the paper shows Combine and game top speed move together, but never tests whether the sensor improves a scouting decision beyond the official 40. It also found that "does not transfer" overstates wide intervals. These three tests answer those points. `scripts/f06_decision.py` did not exist when this was written.

**What I have already seen.** All the f02-f05 results, including that tracked top speed and the 40 have nearly equal partial r with game top speed in DL, WR and DB, and that OL is the only group where tracking adds beyond the 40 (+0.30, CI 0.00 to 0.53, not BH). So these are not blind tests; they are fixed before running so they cannot be tuned. No other variant will be tried; if one is added later it is reported as a deviation.

**Shared sample.** The four top-speed cells of the primary grid (DL, OL, WR, DB; at least 100 REG plays; tracked Combine top speed, official forty, height and weight all present). Game value = the primary g_val (expected max over a 100-play sample, mean of 100 draws), in mph. Draft pick is **not** used in A1 or A2: a team choosing before the draft does not know it. Seed 2027; player tables sorted by nfl_id first.

**A1. The stopwatch tie (primary decision test).**
- Pairs: two players in the same group and the same draft class whose official 40 times differ by 0.02 s or less (the stopwatch calls it a tie). Pairs with equal tracked top speed are dropped.
- Call: the player with the higher tracked Combine top speed is picked as the faster game player. Outcome: the share of pairs where the pick has the higher game top speed. Null: 50%.
- Primary: pooled share over all four groups. Also per group (descriptive, small).
- Uncertainty: 2,000 bootstrap resamples of players with replacement within group x class; pairs rebuilt each time from distinct players. 95% percentile CI. Verdict "the sensor breaks stopwatch ties" if the pooled lower bound is above 0.50.
- Also reported: the mean game-speed gap (mph) between the sensor's pick and the other player, with the same bootstrap.
- Sensitivity (not primary): (a) pairs also within 15 lb of each other; (b) threshold 0.03 s.

**A2. Held-out prediction.**
- Target: game top speed (mph). Model fitted separately per group by ordinary least squares.
- Baseline B0: official 40 + height + weight + draft-class dummies. Sensor model B1: B0 + tracked Combine top speed.
- Primary evaluation: leave-one-player-out. Metric: mean absolute error (mph). Statistic: pooled paired difference MAE(B0) - MAE(B1) over all players, with a 2,000-resample player bootstrap of the per-player error differences. Per group reported too.
- Secondary: leave-one-class-out (fit on two classes, predict the third, class dummies dropped). Because a draft board ranks players within one class, the held-out errors are centred within group x held-out class before the MAE is taken (a common shift does not change the order). Also reported: Spearman rank correlation between prediction and truth within each held-out group x class, averaged.
- Verdict "sensor improves held-out prediction" if the pooled leave-one-player-out difference has a 95% CI above 0.

**A3. Equivalence for the null cells.**
- For each of the 20 non-top-speed cells, a 90% player bootstrap CI of the partial r (same controls, 2,000 resamples, same procedure as f02). This is the two one-sided tests (TOST) form at alpha 0.05.
- Smallest effect of interest: |partial r| = 0.30. This is chosen with the top-speed results already seen: it sits below the weakest top-speed transfer (OL, 0.37). It asks "can I rule out a link as strong as the one top speed shows?"
- Labels: "transfers" (BH pass, unchanged); "rules out a top-speed-sized link" if the 90% CI lies inside (-0.30, +0.30); "inconclusive" otherwise.

**Wording fixes adopted with this addendum (no new numbers).** "Do not transfer" becomes "no reliable evidence" unless A3 rules out a top-speed-sized link. The composite drills' reliability is called cross-drill consistency (odd vs even drills), not test-retest; the 40-based qualities (top speed, a0) keep test-retest (attempt 1 vs attempt 2). The game statistic is called the expected 100-play maximum.

## Addendum B: exposure curve (written 2026-10-11, Claude Opus 5.5, before f07 was run; descriptive only)
Purely descriptive, no test and no headline claim depends on it. For rookies with at least 400 REG plays, the exact expected maximum of per-play top speed over n random plays (n = 25 to 400, order-statistic formula, no randomness), same ceiling as f01; median by group, and the median per-player gain from 100 to 400 plays. Also r(raw all-plays max, log plays) against r(expected 100-play max, log plays) for players with at least 100 plays. Wave 2 already reported the raw vs fixed-sample exposure r (signal_a_exposure_max.csv); this restates it on the final ceilinged values.

## Addendum C: three follow-ups from review round 2 (written 2026-10-11, US Central, Claude Opus 5.5, before f08 existed)

Trigger: `writeup/review_round2.md` (D1, D2, D5). Already seen: all A1-A3 and B results, and the reviewer's post hoc look at tie pairs (sensor gap vs game gap r = 0.003). Sample: the 232-player top-speed sample of Addendum A. Seed 2027. No other variant will be tried.

**C1. Does fixing the play count measure the athlete better? (one test)**
- Per group, partial r of tracked Combine top speed with (a) the raw all-plays maximum of game top speed (same per-play values and ceiling as f01) and (b) the primary game value g_val (expected 100-play max). Same players, primary controls (height, weight, class, log pick, undrafted).
- Statistic: difference (b) - (a) per group; primary = mean of the four group differences. 2,000 player bootstraps within group. Prediction: positive. Verdict "fixed sample tracks the Combine better" if the pooled 95% CI is above 0.
- Sensitivity: the same without draft pick (height, weight, class only).
- Descriptive (not a test): within each group, the share of players whose rank moves 5 or more places when the raw maximum is replaced by g_val.

**C2. Is the sensor's extra information stable? (one number per group)**
- Players in the sample with two clean Forty attempts. Within group, regress each attempt's tracked top speed on the official forty (OLS with intercept) and take residuals. Statistic: Pearson r between attempt-1 and attempt-2 residuals, player bootstrap 95% CI, plus the Spearman-Brown value for the mean of two.
- Reading fixed in advance: if the residual repeats well (r >= 0.5), the sensor holds stable information the stopwatch misses that does not show up in games; if it repeats poorly (r < 0.3), the sensor's extra part is mostly measurement noise, which explains A1 and A2.

**C3. A 40-to-game-speed card (descriptive, no test)**
- Per group, OLS of g_val (mph) on the official forty, height and weight (no pick, no sensor, no class). Prediction at the group's 25th, 50th and 75th percentile forty with height and weight at the group median. Interval: the 10th to 90th percentile of leave-one-player-out residuals (an 80% range). Also the slope per 0.1 s.

## Addendum D: does the fixed play count forecast next season better? (written 2026-10-11, US Central, Claude Opus 5.5, before f09 existed)

Trigger: `writeup/gemini 3.1 review.md` (Strategy A: prove the opportunity adjustment is useful, e.g. year 1 predicting year 2). Already seen: all A-C results, including C1 (fixed count tracks the Combine better, +0.13, mostly DB) and the player counts below. No season-2 outcome has been looked at. No other variant will be tried; anything added later is reported as a deviation.

**Sample.** DL, OL, WR, DB players in the final player table. Per-play top speed from `siga_game_plays` with the f07 ceiling (<= 12 yd/s), in mph. Each player's first two consecutive seasons (2023-24 or 2024-25) that both have at least 100 plays; one pair per player. Counts before running: DL 34, OL 33, WR 31, DB 38 (136).

**Season-1 predictors.** RAW1 = maximum over all season-1 plays. FIX1 = exact expected maximum of 100 plays sampled without replacement from season 1 (Addendum B formula; no randomness).

**D1 (primary).** Target Y2 = FIX of season 2. Per group, d = r(FIX1, Y2) - r(RAW1, Y2) (Pearson). Primary statistic = mean of the four group d. 2,000 player bootstraps within group, seed 2027, 95% percentile CI. Prediction: positive. Verdict "the fixed count forecasts next season better" if the CI is above 0.
- Secondary target (a check that the result is not the shared functional form): Y2 = 90th percentile of season-2 per-play top speed. Same statistic.
- Reported, with the bias stated: Y2 = raw season-2 maximum. This target shares playing time with RAW1, so it favours RAW1; also reported r(log plays season 1, log plays season 2).
- Descriptive: Spearman versions; per-group d.

**D2 (secondary).** After one season, does the Combine still add? Per group, partial r of tracked Combine top speed with Y2 holding FIX1 fixed (plus height and weight); the same with the official 40 (sign flipped so faster = positive). Mean of four groups with the D1 bootstrap. Players missing the Combine value are dropped from D2 only. Read as "adds" if the 95% CI is above 0.

## Addendum E: is "plays faster than he times" a repeatable trait? (written 2026-10-11, US Central, Claude Opus 5.5, before f10 existed)

Why: the review plan proposed a receiver drill-path study against separation. `docs/prior-art.md` lists at least ten public 2027 notebooks on that question, including a pre-registered null (Williams). I dropped it as not new and kept the paper on one movement aspect, top speed. Already seen: Addendum D results (FIX1 forecasts FIX2; the Combine/40 adds +0.17 to +0.18 given FIX1, not established). Nothing about residuals has been computed.

**Sample.** The Addendum D sample (first two consecutive seasons with >= 100 plays each, DL/OL/WR/DB), restricted to players with official 40, height and weight.

**E1 (primary).** Per group, the partial correlation of FIX1 and FIX2 holding the official 40, height and weight fixed (equivalently: the season-1 and season-2 residuals from the 40-plus-size model). Primary statistic: mean of the four group values; 2,000 player bootstraps within group, seed 2027, 95% percentile CI. Verdict "playing faster or slower than the 40 predicts is repeatable" if the CI is above 0. Reported against the raw-max version (same partial r with RAW1 and RAW2) as a descriptive contrast.
- Sensitivity: add the player's role share (DL edge, OL tackle, WR slot, DB outside corner) as a control.
- Descriptive: the share of season-1 "faster than timed" players (residual above +0.5 mph) whose season-2 residual is also positive; named examples only as illustrations.
- Deviation E-1 (added after E1 ran, before any writing): for DB, the pre-registered role control (outside-corner share) cannot separate slot corners from deep safeties, who get different chances to run fast. Added a sensitivity with DB role = share of tracked plays lined up at HIGH_SAFETY. Result: +0.43 (95% CI 0.23 to 0.60; corrected from a rounding slip "0.61"); DB +0.45 (0.01 to 0.73). The primary verdict is unchanged.

## Addendum F: does the Combine sensor preview "faster than timed"? Plus the round-5 checks (written 2026-10-11, US Central, Claude Opus 5.5, before f11 existed)

Trigger: `writeup/review_round5.md`. **Not blind.** The reviewer's exploratory script (scratchpad `r5_checks.py`, 1,000 bootstraps) already reported: sensor top speed beyond the 40 vs the season-1 gap partial r +0.37 (0.15 to 0.51), vs the season-2 gap +0.20 (−0.03 to +0.40); E1 with the sensor as a control 0.38; with pick 0.45; season-pair dummy 0.40; a season-1 95th percentile forecasting season 2 about as well as equal-snap speed (0.63 vs 0.61). F re-runs these in project code with the standard 2,000 bootstraps and fixes what will be reported, so nothing can be tuned. Sample: the Addendum E sample (114 players), group-wise, mean of four, seed 2027.

**F1. Sensor previews the gap.** Partial r of tracked Combine top speed (mph) with FIX1 and, separately, with FIX2, holding the official 40, height and weight fixed (equivalently, with the season-1 and season-2 gaps). Verdict "the sensor previews the season-s gap" if the 95% CI is above 0.
**F2. Held-out (not seen by anyone).** Leave-one-player-out prediction of FIX2 (mph) per group from 40 + height + weight (B0) vs B0 + sensor top speed (B1); pooled MAE difference with a 2,000-resample player bootstrap. Verdict "sensor improves the season-2 forecast" if the CI is above 0.
**F3. E1 confound checks (sensitivities, no new verdict).** E1 with, added one at a time: sensor top speed; log pick + undrafted; a season-pair dummy (2023-24 vs 2024-25); log plays in each season; for DB only, own-season share of plays with a deep-zone coverage assignment (`coverage_assignment` in DEEP_HALF, DEEP_THIRD, QUARTERS, or containing "DEEP"). Plus leave-one-out residual persistence (fast > +0.5, slow < −0.5).
**F4. Comparators (sensitivities).** D1 and E1 with the season-1 95th percentile of per-play top speed in place of the raw maximum and of equal-snap speed. Reading fixed now: if p95 matches equal-snap speed, the writeup says any fixed-exposure measure works and prefers equal-snap speed only for staying on the max scale.
**F5. Pre-draft context (descriptive).** On the 232-player top-speed sample, partial r of sensor top speed with the game value holding the official 40 and the primary controls fixed, mean of four groups with bootstrap CI.

## Addendum G: decomposition, pre-draft size, intervals and pricing (written 2026-10-11, US Central, Claude Opus 5.5, before f12 existed)

Trigger: `writeup/review_round6.md`. Partly not blind: the reviewer's exploratory script (`r6_checks.py`) reported F1 with the 10-yard split added (+0.36, 0.14 to 0.52), pick vs the season-1 gap (−0.13, −0.33 to +0.06; WR −0.41), repeat rates' Wilson-type intervals and a 61% base rate, and a rough 0.85 mph per sensor mph. G1 has not been computed by anyone. Sample and conventions as Addendum F (114 players; 232 for G2), seed 2027, 2,000 bootstraps, mean of four groups.

**G1. Where repeatable game speed comes from (descriptive decomposition).** Per group, with OLS on the same regressors for both seasons, cov(FIX1, FIX2) = cov(fitted1, fitted2) + cov(resid1, resid2) exactly. Shares of cov(FIX1, FIX2): (a) seen by the 40 + height + weight; (b) added by sensor top speed (model with the sensor minus model without); (c) game-only (residual covariance after the sensor model). Players without a sensor value dropped. Report each share per group and as the mean of four with bootstrap CIs.
**G2. Pre-draft size in mph.** On the 232-player sample: OLS slope of game top speed (mph, g_val) on sensor top speed (mph) holding the official 40 and the primary controls fixed; also per 1 SD of the sensor's residual on those controls. Mean of four with bootstrap CI. Plus F1 (season-1 gap) with the official 10-yard split also held fixed, on players with a split.
**G3. Intervals for the repeat rates.** Leave-one-out residuals as in F3. Wilson 95% intervals for the fast (> +0.5) and slow (< −0.5) repeat shares, and the base rate: share of all 114 whose season-2 residual has the same sign as season 1.
**G4. Did draft position price the gap?** Per group, partial r of log pick (sign flipped so earlier pick = positive; undrafted get the maximum log pick + 1 as in the primary controls' convention via the undrafted flag held fixed) with the season-1 gap; mean of four with bootstrap CI. Reading fixed now: a positive CI means earlier picks went to players who play faster than their 40 (priced); a CI spanning 0 means no evidence it was priced.
- Deviation G-1 (added after G ran, from `writeup/review_round7.md`, whose exploratory script reported 65/7/28): G1 also reported with groups weighted by how much they repeat (sum of each part's covariance over groups divided by the summed covariance), with a bootstrap CI, plus the share of bootstrap draws in which any group share falls outside 0 to 100%. Computed after all earlier G draws, so earlier numbers are unchanged.

## Addendum H: the strongest simple comparator, a within-season check, and role in both periods (written 2026-10-12, US Central, Claude Opus 5.5, before f13 existed)

Trigger: `docs/handoffs/winner-readiness.md` (Codex, GPT-6, 2026-10-12). **Partly not blind.** Already known: on the 114-player sample a season-1 95th percentile (p95) correlates with season-2 equal-snap speed about as well as season-1 equal-snap speed (0.63 vs 0.61), and the season-1 to season-2 gap repeats more strongly on p95 (+0.60, 95% CI 0.44 to 0.74) than on equal-snap speed (+0.42). Nobody has computed a held-out error comparison of the three measures, any within-season split, or role in both periods. The fresh scan of public notebooks (2026-10-12, `docs/prior-art.md`) found split-half reliabilities of similar residuals (odd/even games); I have not used their numbers. Conventions: DL/OL/WR/DB, official 40 + height + weight as the baseline, models fitted within group, seed 2027, 2,000 player bootstraps within group, mean of four groups unless stated.

**Measures (season or period s).** FIX_s = exact expected best of 100 plays; P95_s = 95th percentile of per-play top speed; RAW_s = maximum. All in mph from the same plays.

**H1. Held-out comparison across seasons (114-player sample of Addendum E).** Primary target fixed now: season-2 **p90** of per-play top speed, which is none of the three predictors' own definitions; it is a quantile, so it leans toward P95, which I disclose. Secondary targets: FIX_2 and P95_2 (each favors its own measure). Per group, leave-one-player-out predictions from B0 (40 + height + weight) and from B0 + one season-1 measure (FIX_1, P95_1 or RAW_1), all coefficients fitted on the training players only. Statistics: pooled mean absolute error (mph) per model; paired differences MAE(P95 model) − MAE(FIX model) and MAE(RAW model) − MAE(FIX model) and MAE(B0) − MAE(FIX model), with a 2,000-resample player bootstrap of the per-player error differences; mean-of-four Spearman correlation of prediction with target. Verdicts: "equal-snap speed beats p95" if the CI of MAE(P95) − MAE(FIX) is above 0; "p95 beats equal-snap speed" if below 0; otherwise "no detectable difference", and the writeup then recommends by task and drops any claim of predictive superiority over p95. Flag: for each measure, the leave-one-out season-1 gap from B0 beyond ±0.5 mph (fixed, not searched); share whose season-2 leave-one-out gap keeps the sign, Wilson 95% interval, and the same-sign base rate.

**H2. Within-season chronological check (when can a team act).** Every DL/OL/WR/DB player-season 2023-2025 with an official 40, height and weight. Midpoint fixed now: weeks 1-9 (early) vs weeks 10-18 (late). Qualify: at least 100 plays in each half (the existing floor; no lower floor will be tried). One row per player: his first qualifying season, so no player appears twice. Report counts per group and class, the share of qualifying seasons that are rookie seasons, the median week in which the player's 100th early play came, and how many qualifiers had fewer than 500 plays in that season (a reserve-like workload). Tests, on the same players for all three measures:
- H2a (primary): per group, partial r of early FIX and late FIX given 40 + height + weight; mean of four with CI. Verdict "the gap repeats within a season" if the CI is above 0. Same statistic for P95 and RAW, and the paired difference FIX − P95, FIX − RAW (descriptive).
- H2b: leave-one-out early gap beyond ±0.5 mph; share keeping the sign in the late half, Wilson interval, base rate; for each measure.
- H2c: held-out late-half p90 from B0 + each early measure, as H1.
Everything in the baseline uses only the 40 and size, known at the decision date. A null or a thin sample is reported as such, and the writeup then keeps the offseason use only.

**H3. Role in both periods.** Fixed now, per group, two role shares measured separately in each period (season or half) from the same tracked plays: DL edge share (`EDGE`) and pass-play share (`dropback`); OL tackle share (`T`) and pass-play share; WR slot share (`SLOT_WR`) and vertical-route share (GO, POST, CORNER, WHEEL among plays with a route); DB high-safety share (`HIGH_SAFETY`) and deep-zone share (assignments containing DEEP or QUARTERS among plays with an assignment other than NO_ASSIGNMENT). Statistic: the H2a/E1 partial r with both shares from both periods added (four extra controls), for FIX and P95, on the H1 and the H2 samples. Missing shares are set to the group mean and counted. Reading fixed now: a surviving CI above 0 is described as repeatable game speed conditional on observed role, not as an isolated player trait; scheme and opponents stay unmeasured. No subgroup searches.

**H4. Illustration rule for a decision card (descriptive).** On the H1 sample with leave-one-out FIX gaps: the flagged player (|season-1 gap| > 0.5 mph) with the largest season-1 gap whose sign held, and the flagged player with the largest season-1 gap whose sign flipped. The writeup shows both with exposure, the 40-based expectation, the observed gap and the season-2 result.
