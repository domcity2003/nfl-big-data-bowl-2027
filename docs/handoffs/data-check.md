# Handoff: data-check agent

2026-10-10 (US Central), Claude Opus 5.5. Scripts `scripts/02`-`06` (all run end to end with `.venv\Scripts\python.exe`, `PYTHONIOENCODING=utf-8`, run from the project folder, in order 03, 04, 05, 06). Cleaned tables in `data/parquet/clean_*.parquet` (gitignored, CC BY-NC 4.0, stay in `data/`). Model summaries (no raw data) in `docs/handoffs/baseline_block_r2.csv` and `baseline_per_measure.csv`.

## The plain answer
1. **Tracking reproduces the official 40 well (r = 0.956), but the 10-yard split only moderately (r = 0.62).** The finish-side lines are exact (10-to-40 "flying 30": r = 0.979, bias -0.025 s). All the disagreement comes from **where the run starts**, and the start phase is also the least repeatable part of the tracking (attempt-to-attempt r: 10-yd 0.69, peak acceleration 0.56; vs flying 30 at 0.99 and max speed at 0.99).
2. **The "tracking fills missing official times" pitch fails for the 40.** Zero players have a tracked 40 without an official 40. The 86 players with no official forty also have no 40-yard tracking. Small gap-fill for agility drills only: 10 players have tracked three-cone but no official time, 10 for short shuttle. Do not use the gap-filling pitch for the 40 in the writeup.
3. **Samples are much smaller than data-notes suggested** once you keep only regular-season, non-nullified plays and count outcome-specific snaps: at 200 snaps DL has 42 players (pass rushes), OL 60 (pass blocks), WR 44 (routes). Recommended floor: **100 outcome snaps** (DL 65, OL 66, WR 63), with shrinkage, 200 as a sensitivity check.
4. **The bar to beat (combine on NFL outcome, after draft pick):** DL get-off is strongly predicted by official measures (partial R2 0.35 given draft; LOO-CV R2 rises from 0.48 to 0.56). DL pressure rate moderately (partial R2 0.18; CV gain about zero). OL pressure allowed: nothing (no official measure's CI excludes 0; CV R2 falls when you add combine). WR separation: only size (height/weight, beta about -0.5), speed does not show.
5. **Size is the big confounder for DL.** Within DL, weight alone explains 70-76% of the variance in 40 time. Size-adjusting the 40 drops its correlation with DL get-off from 0.72 to 0.20. Any DL tracking feature must be size-adjusted (and role-adjusted, edge vs interior) or it is just "lighter players get off faster".

## 1. Script 02 fix
`scripts/02_profile_depth.py` crashed at `pl.col("len").describe()` because `describe` is a Series method, not an expression. Changed to `best.group_by("nfl_id").len()["len"].describe()` (same for the forty describe line). It now runs end to end. New facts from it: 418 players have 40-yard tracking, 1.9 attempts each (max 2); tracked game counts per season are REG 271/272/272, PRE 49, POST 13.

## 2. Tracking 40 rebuild and validation (`scripts/03_forty_tracking.py`)

**Geometry (check passed: frame consistent across years).** The forty clip is in a fixed stadium field frame, the same in 2023, 2024 and 2025: the start line is at x = 10, the finish at x = 50, the run goes in +x along y about -0.7 (median dir 90 degrees, all 793 runs). The clip is **not** a long run-in/run-out: it starts just after motion onset (first-frame speed median 0.6 yd/s) and ends just past x = 50 (all 793 clips reach x = 50; 160 do not reach 40 yd of displacement from the first frame, because the shoulder sensor starts 0.3-1.0 yd ahead of the start line in stance). So the 10/20/40 marks are the **x = 20 / 30 / 50 line crossings** (like the lasers), interpolated between 0.1 s frames. All clips are exactly 0.1 s spaced. Other drills sit at the same spots in all years (three-cone x about 98, shuttle x about 95), so the frame is the same venue frame. One difference: 2023 and 2024 positions are quantized to 1/30 yd (99.9% of values), 2025 is full precision (different processing). This may explain part of the per-year bias below.

**Start rule.** Start = first time speed reaches 2.0 yd/s (interpolated). Tested and rejected: first frame (r40 0.88), back-extrapolated onset to zero speed (r40 0.86-0.92), displacement thresholds (r40 0.92-0.95). Speed threshold sensitivity: 1.0 yd/s r40 0.923, 1.5 0.941, **2.0 0.952**, 2.5 0.959, 3.0 0.962 (10-yd r peaks at 2.5: 0.626). I kept the pre-specified 2.0 rather than tune to the official numbers.

**Glitch filter.** 12 attempts (11 in 2024, 1 in 2025) have impossible starts (tracked 10-yd near 1.2 s, acceleration near 9-10 yd/s2 from rest). Flagged when the 10-yd time is more than 3 robust SD from what the attempt's own flying-30 predicts; flagged attempts are not used when picking a player's best run (`start_glitch`). No player lost all attempts.

**Best attempt.** Fastest clean tracked 40 per player (the official forty is the best attempt). Sensitivity: the attempt closest to the official time (optimistic because it uses the official time).

**Agreement (tracked minus official, n = 418, bootstrap 95% CI):**

| measure | r | bias (s) | SD diff | MAE | MAE after removing bias | Bland-Altman 95% limits |
|---|---|---|---|---|---|---|
| 40 yd, fastest | 0.956 [0.949, 0.963] | -0.119 [-0.128, -0.110] | 0.091 | 0.126 | 0.073 | -0.297 to +0.059 |
| 10 yd, fastest | 0.623 [0.571, 0.673] | -0.094 [-0.103, -0.085] | 0.097 | 0.109 | 0.080 | -0.284 to +0.097 |
| 10-to-40 flying 30 | 0.979 [0.975, 0.983] | -0.025 [-0.029, -0.021] | 0.044 | 0.040 | 0.035 | -0.112 to +0.062 |
| 40 yd, matched attempt | 0.970 [0.965, 0.976] | -0.100 | 0.075 | 0.107 | 0.057 | -0.247 to +0.048 |
| 10 yd, matched attempt | 0.695 [0.647, 0.741] | -0.077 | 0.086 | 0.093 | 0.069 | -0.246 to +0.091 |

By draft class (fastest attempt): 40 yd r = 0.981 / 0.943 / 0.973 (2023/24/25), bias -0.133 / -0.153 / -0.066 s; 10 yd r = 0.769 / 0.625 / 0.712, bias -0.108 / -0.132 / -0.037 s; flying 30 r = 0.970 / 0.987 / 0.981. **The bias shifts by year** (2025 about 0.07 s closer), so use the per-year calibrated columns (`t40_cal_yr`, `t10_cal_yr`) when putting tracked times on the official scale, or include draft class as a control. Bland-Altman slopes are small for the 40 (-0.06); for the 10 the 2023 slope is -0.46 (the tracked 10 compresses the spread). Outliers beyond 3 SD after the glitch filter: none (before the filter: 2, both 2024 start glitches).

**Pass/fail.**
- PASS: tracked 40 is a valid stand-in for the official 40 (r 0.96, debiased MAE 0.07 s), and the 10-to-40 segment is near-exact.
- PARTIAL: tracked 10-yd split agrees only moderately (r 0.62). The official split is tied much more to the 40 (r 0.95 with forty) than the tracked split is (r 0.82 with tracked 40). The start of the clip (first 0.3 s) is the weak point.
- FAIL: tracking fills gaps in the 40: 0 players. (Three-cone and shuttle: 10 players each.)
- PASS: frame consistent across years (same venue frame, same lines), with the 2023/24 quantization note.

**Repeatability (players with 2 clean attempts, n = 363):** test-retest r for t10 0.691, t20 0.850, t40 0.952, flying 30 0.992, max speed 0.986, peak acceleration (first second) 0.560. Signal agents: **acceleration-onset features from the 40 are noisy**; average both attempts, or prefer features from later in the run.

## 3. Player filters (`scripts/04_clean_tables.py`)
- Column check: `games.season_type` (values REG, PRE, POST). All `player_play.game_id` match `games`.
- player_play rows: REG 249,269, PRE 51,759, POST 13,169. After dropping PRE and POST and the 8,857 REG plays nullified by penalty: **240,412 rows, 401 players**.
- **96 of the 497 players in player_play have only preseason or playoff rows** (no REG plays at all). Players with any vs REG rows: DB 118/96, DL 115/98, OL 120/91, TE 38/33, WR 106/83.
- Dropback = `pass_result != ""` (empty string means a designed run; C, I, S, R = scramble, IN are dropbacks). Note it is an empty string, not null.
- Snap definitions: DL pass rush = dropback and `blitzing == True` (in this data `blitzing` marks a DL who rushed: 35,566 of 39,985 DL dropback rows); OL pass block = dropback and `pressure_allowed` not null; WR route = dropback and `separation_at_pass_forward` not null, excluding SCREEN (separation on all routes, targeted or not).
- Undrafted: `undrafted` flag (127 of 510: 44 / 36 / 47 by class). In models: `log_pick` (log overall pick for drafted, 0 for undrafted) plus the `undrafted` dummy, so the slope comes from drafted players only. Undrafted are rare above the floor (at 200 snaps: DL 1, OL 2, WR 4); when fewer than 3 undrafted are in a model sample they are dropped from it.
- Draft pick drives exposure: r(log pick, outcome snaps) = -0.52 DL, -0.42 OL, -0.35 WR. A snap floor therefore selects toward high picks; state it.

**Players at each floor (outcome-specific REG snaps):**

| outcome | any | >=50 | >=100 | >=200 | >=500 | median snaps |
|---|---|---|---|---|---|---|
| DL pass rush (get-off, pressure, sack) | 98 | 79 | 65 | 42 | 17 | 146 |
| DL get-off, all snaps with a value | 98 | 82 | 69 | 49 | 22 | 195 |
| OL pass block | 89 | 70 | 66 | 60 | 41 | 432 |
| WR routes (no screens) | 83 | 69 | 63 | 44 | 24 | 243 |
| WR by route type (GO, the biggest) | 80 | 41 | 22 | 7 | 0 | 52 |

At floor 200 by class (2023/2024/2025): DL 17/15/10, OL 22/22/16, WR 23/14/7. The 2025 class is thin, so leave-one-class-out replication will be weak for WR.

**Outcome reliability** (split-half by odd/even game, players with >= 200 snaps, Spearman-Brown): DL get-off 0.96, DL pressure rate 0.80, WR separation 0.83, **OL pressure allowed 0.66** (noisy; the OL idea starts with a ceiling on what any predictor can explain). Means at 200: DL get-off 0.98 s (SD 0.10), pressure rate 9.3% (SD 3.4), OL pressure allowed 8.8% (SD 2.5), WR separation 3.04 yd (SD 0.25).

**Recommended floor: 100 outcome snaps** for the main analysis with empirical-Bayes shrinkage of the outcome; 200 and 50 as sensitivity. 500 leaves 17-41 players: do not use it as the main floor. Per-route WR separation is too thin per player (at most 22 players with 100 GO routes); pool routes or use a mixed model with route as a fixed effect over play-level rows.

## 4. Combine-to-NFL baseline: the bar (`scripts/05_baseline.py`)
OLS, one row per player, floor 100 unless noted. Base model M0 = draft-class dummies + role share (DL `edge_share`, OL `tackle_share`). Core combine block = forty, vertical, broad jump, height, weight (complete cases; ten-yd split left out of the block because r = 0.95 with forty). Draft = log pick + undrafted dummy. LOO-CV R2 is the honest out-of-sample number; in-sample partial R2 is always >= 0, so its bootstrap CI cannot "exclude zero" and is not a test.

| outcome | n (core) | R2 base | + draft | + combine | + both | partial R2 combine given draft [boot 95%] | CV R2 draft model | CV R2 draft + combine |
|---|---|---|---|---|---|---|---|---|
| DL get-off (pass rush) | 47 | 0.52 | 0.60 | 0.73 | 0.74 | 0.35 [0.19, 0.67] | 0.48 | 0.56 |
| DL get-off (all snaps) | 50 | 0.39 | 0.46 | 0.57 | 0.59 | 0.23 [0.13, 0.57] | 0.32 | 0.33 |
| DL pressure rate | 47 | 0.35 | 0.39 | 0.49 | 0.50 | 0.18 [0.10, 0.51] | 0.20 | 0.15 |
| OL pressure allowed | 49 | 0.31 | 0.45 | 0.39 | 0.49 | 0.06 [0.04, 0.44] | 0.19 | -0.01 |
| WR separation | 52 | 0.01 | 0.05 | 0.27 | 0.30 | 0.27 [0.13, 0.60] | -0.13 | -0.08 |

Floor 200 (n core 27-42) gives the same picture with wider intervals (DL get-off partial 0.42, pressure 0.54, OL 0.16, WR 0.26); CV R2 at 200 and 500 is unstable (often negative) because n is 16-42.

**Per-measure standardized betas (each measure alone + base, controlled for draft; outcome and measure in SD units; bootstrap 95% CI; full table in `baseline_per_measure.csv`):**
- DL get-off (higher = slower): forty +0.46 [0.20, 0.72], ten split +0.42 [0.17, 0.68], broad -0.44 [-0.64, -0.23], vertical -0.37 [-0.54, -0.19], weight +0.42 [0.14, 0.73], height 0.02 (ns), three-cone/shuttle ns (n 24-25). n 51-65.
- DL pressure rate: forty -0.32 [-0.58, -0.09], ten split -0.27 [-0.52, -0.06], broad +0.42 [0.17, 0.67], vertical +0.22 (ns), weight/height ns.
- OL pressure allowed: nothing; all eight CIs include 0 (largest: height -0.20 [-0.43, 0.07]).
- WR separation: height -0.50 [-0.67, -0.30], weight -0.48 [-0.68, -0.24]; forty -0.28 [-0.55, 0.05] ns; others ns. Likely a role effect (big X receivers run contested routes, small slot receivers get open), not athleticism.
- Draft pick alone (drafted players): r(log pick, outcome) = +0.23 DL get-off, -0.40 DL pressure rate, +0.11 OL pressure allowed, +0.20 WR separation.

**What a tracking feature has to beat:** for DL, the official 40/broad jump plus weight and role already explain about 55% (CV) of get-off; a tracking feature must add beyond forty + broad + weight + edge share + draft. For OL the bar is low (the official measures give nothing), but the outcome is noisy (reliability 0.66). For WR the bar is size, not speed.

## 5. Size adjustment (`scripts/06_size_adjust.py`)
R2 of each measure on height + weight:

| measure | pooled, size only | group dummies only | within-group (n-weighted) | within DL | within OL | within WR |
|---|---|---|---|---|---|---|
| official 40 | 0.83 | 0.76 | 0.22 | 0.76 | 0.01 | 0.06 |
| official 10 | 0.86 | 0.80 | 0.22 | 0.74 | 0.08 | 0.03 |
| tracked 40 | 0.77 | 0.73 | 0.17 | 0.70 | 0.04 | 0.00 |
| tracked 10 | 0.35 | 0.35 | 0.08 | 0.24 | 0.04 | 0.03 |
| tracked flying 30 | 0.82 | 0.75 | 0.20 | 0.72 | 0.01 | 0.06 |
| tracked max speed | 0.81 | 0.74 | 0.19 | 0.69 | 0.01 | 0.08 |
| tracked peak accel (1st s) | 0.26 | 0.26 | 0.06 | 0.17 | 0.03 | 0.03 |

Weight carries almost all of it (height adds little). Size matters a lot inside DL (edge vs interior bodies) and little inside OL, WR, DB, TE.

**Proposal:** size-adjusted speed = residual of the measure on height + weight **within each combine group** (columns `*_sz`, in the measure's own units, mean 0; positive time residual = slower than expected for the body). Speed score (weight x 200 / 40^4, column `speed_score`) is a poor size adjustment here: it correlates with weight at -0.45 (DL) to +0.62 (WR), so it reintroduces size. Also added `force_index` = weight x peak acceleration (a push proxy, noisy because peak acceleration is noisy).

Effect on outcome links (floor 100): DL get-off r with tracked 40 drops from +0.72 to +0.20 after size adjustment; max speed -0.73 to -0.19; peak acceleration -0.42 to -0.19. DL pressure rate: tracked 40 -0.57 to -0.20. OL and WR: near zero either way. **So most of the DL "speed predicts get-off" link is size/role.** Report both raw and size-adjusted.

## 6. Cleaned tables (data/parquet, gitignored)
- `clean_players.parquet` (510 rows, one per player): players + combine_results + career table, plus `undrafted` (bool), `draft_class` (= draft_year), `log_pick` (log overall pick, 0 if undrafted; use with `undrafted`), `round_ud8` (draft round, 8 = undrafted), `speed_score` (official 40), `reg_plays`, `reg_games`, `reg_seasons` (REG, non-nullified plays in player_play; 0 if none).
- `clean_player_outcomes.parquet` (long: player x outcome, REG only, nullified plays dropped): `outcome`, `value`, `n_den` (snaps in the denominator; filter on this for the snap floor), `n_val` (non-null values or event count), `edge_share` (DL share of rows lined up EDGE), `tackle_share` (OL share at T), `combine_position`, `draft_class`, `undrafted`, `reg_plays`. Outcomes: `dl_getoff_mean` (mean player_get_off on pass rushes, s, lower = faster), `dl_getoff_all` (all snaps with a get-off), `dl_pressure_rate` (time_to_pressure not null / pass rushes), `dl_sack_rate`, `ol_pressure_allowed_rate`, `ol_sack_allowed_rate`, `wr_sep_mean` (yd, no screens), `wr_sep_<ROUTE>` for GO, HITCH, CROSS, IN, OUT, POST, CORNER, SLANT. These are raw per-player rates: signal agents still need opponent adjustment and shrinkage from play-level rows.
- `clean_forty_tracking.parquet` (418 rows, one per player, best clean attempt): `t10`, `t20`, `t40` (raw tracked times from the 2 yd/s start to the x = 20/30/50 lines), `fly30` (10-to-40), `peak_accel_1s` (max a in the first second after start, yd/s2), `peak_accel` (max a before the 20-yd line), `max_speed` (yd/s), `t40_cal`/`t10_cal`/`t20_cal` (shifted by the pooled bias onto the official scale), `t40_cal_yr`/`t10_cal_yr` (per-year bias), `*_sz` size-adjusted residuals, `speed_score` (tracked 40), `force_index`, `n_attempts`, `start_glitch`, `forty`, `ten_yd_split`, `res40`, `res10`. (`forty_filled`/`ten_filled` exist but fill nothing, see the gap result.)
- `clean_forty_attempts.parquet` (793 rows, per attempt): same timing features per attempt plus `start_glitch`, `start_flag`. Use it to average two attempts for noisy features.

## Open problems
- Start detection limits every early-acceleration feature (10-yd, first-step, peak acceleration). Repeatability 0.56-0.69. A better start (for example, fitting a smooth acceleration curve to each run) might help; not done.
- Per-year bias in tracked vs official times (2025 about 0.07 s closer than 2023/24). Cause unknown (processing change; 2025 coordinates are not quantized). Control for draft class.
- Glitch starts are concentrated in 2024 (11 of 12). The cause is not visible in the data (timestamps are regular).
- The `blitzing` meaning (DL rushed) is inferred from the pattern of non-nulls, not from a data dictionary. Check the Kaggle Data tab.
- Outcomes are not opponent-adjusted here. OL pressure allowed is the least reliable outcome.
- Snap floors select toward high picks; an exposure-weighted or shrinkage model is better than a hard floor.

## What the signal agents need
- Use `clean_player_outcomes` filtered on `n_den >= 100` (sensitivity 200), and join `clean_players` on `nfl_id` for draft controls (`log_pick` + `undrafted`), `draft_class`, and size.
- Always include role (`edge_share` / `tackle_share`) and weight for DL; report raw and size-adjusted (`*_sz`) effects.
- Bar: tracking must add over forty + broad + weight + role + draft (DL), over draft (OL), over height/weight (WR). Use LOO-CV R2 or a permutation test, not in-sample partial R2.
- Prefer late-run tracking features (flying 30, max speed: repeatability 0.99) over start features, or average both attempts for start features.
- Drop the "tracking fills missing 40 times" story; at most mention 10 three-cone and 10 shuttle gap-fills.
