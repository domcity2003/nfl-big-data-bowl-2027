# Handoff: SIGNAL-B (engine curve, Combine vs games)

2026-10-10 (US Central), Claude Opus 5.5. Time-boxed cheap version, not the final analysis.
Scripts `scripts/b00_asprofile.py` (shared fit) and `b01`-`b07` (run in order 01-07 with `.venv\Scripts\python.exe`, `PYTHONIOENCODING=utf-8`, from the project folder). Derived tables `data/parquet/sigb_*.parquet` (gitignored, CC BY-NC 4.0). Draft figure `figures/draft_signal_b.png`. Nothing submitted, no secrets touched.

## The plain answer
1. **The engine curve can be measured at both ends, but only half of it carries over.** The top-speed end transfers from the Combine 40 to games (combine max speed vs game v0, partial r after size and draft: DL 0.56, WR 0.56, DB 0.48, each 95% CI above 0). The acceleration end (a0) does not (DL 0.01, WR 0.07, DB 0.07; OL 0.26 [0.02, 0.49] is the only exception).
2. **It does not predict NFL outcomes beyond the bar.** 20 pre-specified tests (4 features x 5 outcomes): 1 cleared the bar (combine a0 vs snaps per season, beta +0.13 [0.01, 0.25]) and it failed the 2025 holdout. 1 of 20 is what chance gives.
3. **Tracking adds a little over the official 40 only for WR, and only for the game top-speed side.** Tracked combine max speed predicts game top speed beyond the official forty + size + draft for WR (beta +0.64 [0.06, 1.16]; LOO-CV R2 0.24 to 0.32), not for DL, OL or DB.
4. **Verdict: not the lead.** It is a good section inside Gap A (the transfer map) and has a strong picture, but there is no outcome result to stand on.

## 1. Data traps (b01_traps.py)
| trap | claim | result |
|---|---|---|
| combine `dis` | reportedly wrong | **Confirmed.** `dis` is about the squared step: r(dis, step^2) 0.989, MAE 0.024 yd; `dis`/step median ratio 0.46. Recompute distance from x,y. Game `dis` is fine (r 1.000 with the x,y step). |
| combine `s` | ? | **Fine.** r 0.999-1.000 with centred speed from x,y, median ratio 0.996, all three years. Used as is (3-frame smoothed). |
| `a` unsigned | reportedly | **Confirmed, combine and game.** min `a` = 0, no negative values in any year. `a` vs signed ds/dt: r 0.14-0.16 (combine), -0.07 to 0.03 (games); vs abs(ds/dt): r 0.62-0.72, and `a` is larger (it includes turning acceleration). Used tangential a = ds/dt, centred over 0.2 s, of the 3-frame smoothed speed. |
| 2025 combine grid | different grid | **Confirmed (positions only).** 2023/24 x is on a 1/30-yd grid for 100% of frames; 2025 for 0.2%. Time spacing is exactly 0.1 s in all years. Speed agrees with x,y in all years, so A-S fits are not affected; data-check's 2025 timing bias (0.07 s) remains a separate issue. Draft class is a control everywhere. |
| game rows 2.6x | duplicates? | **No duplicates.** 0 duplicate (game, play, player, time) keys and 0 exact duplicate rows in all three files (3.67M, 7.83M, 11.16M rows). 314,944 tracked player-plays vs 314,197 player_play rows (99% match). Frames are 0.1 s, median 69-70 frames per player-play (pre-snap included). The "2.6x" is the file holding more rows than the Kaggle text says, not duplication. |
| game `s` | ? | Fine: r 0.997-0.998 with x,y speed (vendor `s` about 1-2% lower). |

**New trap found here (the important one): the exposure bias of an envelope.** The in-situ profile takes the *best* accelerations per speed bin, and a maximum grows with sample size. Fitted on all a player's frames, game a0 correlated 0.55-0.78 with log(frames) inside every position group, and odd/even-game split-half "reliability" was inflated (DL a0 0.95) because both halves share the same exposure. Since draft pick drives snaps, this would have turned "engine curve" into "draft pick" in disguise. **Fix used:** every game profile is fitted on a fixed 100 random REG plays (mean of 5 random draws). Exposure correlation then drops to -0.06 to +0.13 by group. Any later use of maxima from game tracking (top speed, peak accel) needs the same fix.

## 2. Profiles and reliability (b02-b04)
**Method.** Morin-style in-situ A-S profile: speed bins of 0.2 yd/s, the two highest tangential accelerations per bin, linear fit `a = a0 - (a0/v0) v`, one pass dropping points outside 1.96 SD, refit.
- Combine (capacity): the accelerating phase of the 40 (from the group's lower speed limit up to max speed), best value per bin, pooled over a player's clean attempts (12 start-glitch attempts dropped). 418 players fitted, median fit R2 0.97. Robustness: Samozino mono-exponential fit per attempt; its a0 correlates 0.88 with the in-situ a0.
- Games (use): REG season, plays not nullified, frames from the snap on, fixed 100 plays per player (players with >= 100 REG plays: 300; with a combine profile too: 250; DB 60, DL 59, OL 56, TE 18, WR 57).
- **Speed window by position** (`V_LO` in b00): starts at 2.0 yd/s for OL and DL, 2.5 for TE, 3.0 for WR and DB; ends at the highest bin with >= 5 frames in the 100-play sample. Linemen rarely run fast in games (median top bin in a 100-play sample: OL 6.3, DL 7.6, TE 8.5, DB 9.3, WR 9.7 yd/s, vs combine max speeds of 9.4-11.1), so **lineman game v0 is an extrapolation**. "Capacity used" (`cap_auc`) is computed only over the common window, [V_LO, min(game top bin, combine max speed)].

**Medians (yd/s, yd/s^2).** Combine a0 / v0: WR 9.7 / 11.6, DB 9.6 / 11.6, TE 8.5 / 11.0, DL 8.0 / 10.9, OL 7.5 / 10.1 (plausible sprint values, about 7-9 m/s^2). Game a0 (100 plays): WR 10.1, DB 8.8, TE 8.9, DL 7.1, OL 6.1. Capacity used (game/combine area): WR 0.87, TE 0.83, DB 0.77, DL 0.72, OL 0.61.

**Reliability.**
| measure | attempt-to-attempt r (one attempt) | mean of 2 attempts | game split-half, two disjoint 100-play sets |
|---|---|---|---|
| combine a0 | 0.61 (pooled; by group WR 0.11, DB 0.34, DL 0.55, OL 0.67) | 0.76 pooled | |
| combine v0 | 0.91 | 0.95 | |
| combine max speed | 0.99 | 0.99 | |
| combine slope | 0.43 | 0.60 | |
| game a0 | | | DL 0.79, TE 0.73, WR 0.68, DB 0.28, OL 0.26 |
| game v0 | | | TE 0.79, WR 0.62, DL 0.41, OL 0.36, DB 0.14 |
| game slope | | | 0.16-0.63 |

Combine a0 has the same weak start phase data-check found (clip starts after motion; first-step frames are noisy). The WR combine a0 is nearly pure noise (0.20 for the mean of two attempts). Game profiles are usable for DL and WR, poor for DB and OL (DB backpedal and turning, OL short choppy movement).

## 3. Like-for-like link (b05_link.py)
Partial r between Combine and game measures after height, weight, log pick, undrafted and draft class; bootstrap 95% CI; disattenuated = partial r / sqrt(rel_combine x rel_game). 2025 class shown as holdout.

| group | pair | n | partial r [95% CI] | disattenuated | 2023-24 | 2025 (n) |
|---|---|---|---|---|---|---|
| DL | combine max speed vs game v0 | 59 | 0.56 [0.37, 0.71] | 0.89 | 0.62 | -0.17 (13) |
| WR | combine max speed vs game v0 | 57 | 0.56 [0.31, 0.74] | 0.74 | 0.53 | 0.51 (14) |
| DB | combine max speed vs game v0 | 60 | 0.48 [0.23, 0.68] | >1 (game rel 0.14) | 0.50 | 0.47 (15) |
| OL | combine max speed vs game v0 | 56 | 0.17 [-0.16, 0.44] | 0.29 | 0.00 | 0.54 (16) |
| DL | a0 vs a0 | 59 | 0.01 [-0.23, 0.28] | 0.01 | 0.02 | 0.07 (13) |
| WR | a0 vs a0 | 57 | 0.07 [-0.25, 0.40] | 0.20 | -0.10 | 0.71 (14) |
| DB | a0 vs a0 | 60 | 0.07 [-0.23, 0.33] | 0.20 | 0.12 | -0.16 (15) |
| OL | a0 vs a0 | 56 | 0.26 [0.02, 0.49] | 0.58 | 0.29 | 0.10 (16) |
| DL / WR | v0 vs v0 | 59 / 57 | 0.38 / 0.40 | 0.62 / 0.56 | 0.42 / 0.30 | -0.38 / 0.35 |
TE (n 18) is too small; full table in `sigb_link.parquet`.

Reading: the top end of the curve carries over for DL, WR and DB, as top speed did in data-check. Max acceleration does not, even after correcting for reliability; that is partly because the combine a0 is noisy (start phase) and partly because in-game acceleration is decided by the play (blocks, routes, reading), not the engine. The 2025 holdout is 13-16 players per group, too thin to confirm or refute anything; it agrees for WR and DB and flips for DL.

## 4. Outcome link and the one comparable summary table (b06_outcomes.py)
Pre-specified before looking at outcomes: 4 features (game a0, game v0, capacity used `cap_auc`, combine a0) x 5 outcomes (DL get-off, DL pressure rate, OL pressure allowed, WR separation, log snaps per available season pooled over groups) = **20 tests, all reported; nothing else tried on outcomes.** Floor 100 outcome snaps. Bar = draft class + log pick + undrafted + height + weight + forty + vertical + broad + NGS athleticism score (+ edge/tackle share for DL/OL); missing official tests mean-filled plus a missing flag. Effect = standardized beta added to the bar. Beats baseline = CI excludes 0 and LOO-CV R2 rises. Holdout replicates = trained on 2023-24, adding the feature improves the 2025 prediction and the 2025-only beta has the same sign. Outcomes are raw per-player rates, not shrunk or opponent-adjusted (cheap version). The last four rows are the transfer check (not part of the 20): does tracked combine max speed predict game v0 beyond the official forty + size + draft?

| feature | outcome | effect (std beta) | 95% CI | n | beats baseline | holdout replicates |
|---|---|---|---|---|---|---|
| game a0 | DL get-off (s, higher = slower) | +0.10 | [-0.36, 0.51] | 65 | no | no |
| game v0 | DL get-off | +0.12 | [-0.07, 0.34] | 65 | no | no |
| capacity used | DL get-off | +0.06 | [-0.28, 0.37] | 50 | no | no |
| combine a0 | DL get-off | +0.10 | [-0.21, 0.57] | 50 | no | no |
| game a0 | DL pressure rate | +0.21 | [-0.36, 0.76] | 65 | no | no |
| game v0 | DL pressure rate | +0.04 | [-0.28, 0.33] | 65 | no | no |
| capacity used | DL pressure rate | +0.08 | [-0.30, 0.52] | 50 | no | no |
| combine a0 | DL pressure rate | -0.04 | [-0.56, 0.40] | 50 | no | no |
| game a0 | OL pressure allowed | +0.11 | [-0.17, 0.38] | 66 | no | no |
| game v0 | OL pressure allowed | +0.08 | [-0.16, 0.33] | 66 | no | no |
| capacity used | OL pressure allowed | +0.14 | [-0.11, 0.39] | 53 | no | no |
| combine a0 | OL pressure allowed | -0.10 | [-0.38, 0.25] | 53 | no | no |
| game a0 | WR separation | -0.35 | [-0.64, 0.00] | 63 | no | no |
| game v0 | WR separation | +0.04 | [-0.25, 0.34] | 63 | no | no |
| capacity used | WR separation | -0.15 | [-0.49, 0.19] | 57 | no | no |
| combine a0 | WR separation | -0.08 | [-0.40, 0.22] | 57 | no | no |
| game a0 | snaps per season (log) | -0.07 | [-0.43, 0.31] | 300 | no | yes* |
| game v0 | snaps per season (log) | -0.12 | [-0.39, 0.13] | 300 | no | yes* |
| capacity used | snaps per season (log) | -0.11 | [-0.28, 0.06] | 250 | no | no |
| combine a0 | snaps per season (log) | +0.13 | [0.01, 0.25] | 418 | yes | no |
| combine max speed | game v0, WR (transfer) | +0.64 | [0.06, 1.16] | 57 | yes (CV R2 0.24 to 0.32 over forty) | yes (2025 partial r 0.51, n 14) |
| combine max speed | game v0, DL (transfer) | +0.63 | [-0.46, 1.56] | 59 | no | no |
| combine max speed | game v0, DB (transfer) | +0.39 | [-0.08, 0.77] | 60 | no | (0.47, n 15) |
| combine max speed | game v0, OL (transfer) | +0.37 | [-0.17, 0.91] | 56 | no | (0.54, n 16) |

\* "Replicates" here means a tiny holdout gain (R2 0.32 to 0.34) with a null pooled effect; it is not a finding. Snaps rows: the combine a0 row includes players with 0 snaps (no game profile needed); game-profile rows are conditional on >= 100 REG plays.

Count: 20 outcome tests, 1 "beats", 0 beats-and-replicates; 1.0 false positive expected at 5%. The WR separation x game a0 row (-0.35, CI touching 0) is the only other near-miss; its sign (more explosive receivers get *less* separation) matches data-check's size/role pattern and is not a lead.

## 5. Does tracking add anything beyond the official measures?
- **For outcomes: no.** Nothing from the engine curve (game or combine side) adds to forty + jumps + size + NGS score + draft for get-off, pressure, OL pressure allowed or WR separation.
- **For describing the player in games: a little.** Tracked combine top speed tells you a WR's in-game top-speed end of the curve better than the official forty does (CV R2 +0.08). For DL, the official forty already carries the same information (CV R2 0.43 either way).
- **Measurement value:** the method itself works (fits R2 0.95-0.98, combine v0 reliability 0.95, game a0 reliability 0.79 for DL), and the exposure fix is a reusable lesson for anyone using game maxima.

## Hero image draft
`figures/draft_signal_b.png`. Left: median engine curve per group (DL, WR), Combine 40 solid vs games dashed: WR use about all of their curve in games, DL use much less and never reach the fast part. Right: dot-and-whisker of Combine-to-game partial r by group, max acceleration vs top speed: "top speed carries over; acceleration does not". Draft issues: left-panel labels crowd each other; the two panels use blue/orange for different things (group vs measure), so the final version needs separate encodings; a single named player pair of curves would read better as the hook (pick with care, small n).

## Open problems
- Combine a0 is limited by the start phase of the clip (attempt-to-attempt 0.61, WR 0.11). A better start model (fit v(t) with a free onset) or using the shuttle/three-cone for low-speed acceleration might help; not done.
- Game profiles for DB and OL are unreliable at 100 plays (0.14-0.36). More plays per sample (e.g. 200) raise reliability but cut n.
- WR game a0 is slightly above the combine a0 at the low-speed end, which is physically odd for "capacity"; it points to the combine start underestimating a0, or to game accelerations on curved paths being only partly removed by the tangential projection. Check before showing a "capacity used" number for WR as a percentage.
- Lineman game v0 is an extrapolation (game speeds stop near 6.3 yd/s for OL and 7.6 for DL).
- Outcomes not shrunk or opponent-adjusted; baseline has about 12 parameters on n 50-65, so CV R2 of the baseline is itself unstable.
- 2025 holdout has 9-20 players per outcome: replication is weak by construction.

## For the coordinator
- **Verdict: do not lead with Gap B.** No outcome signal beyond the bar (1/20, failed holdout). Keep it as **one row block or section of Gap A (transfer map)**: "top speed transfers (r about 0.5-0.6 after size and draft, WR replicates in 2025), max acceleration does not", with the engine-curve picture as a strong visual, and the exposure-bias lesson as a data-science credibility point.
- Tell SIGNAL-A: any game-side maximum (top speed, peak acceleration, envelopes) must be computed on a fixed number of plays, or it measures snaps (and so draft pick). Reusable table: `sigb_game_bins.parquet` (play x speed bin, top-2 tangential acceleration).
