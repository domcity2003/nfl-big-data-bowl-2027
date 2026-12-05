# Handoff: SIGNAL-A (Gap A, the "transfer map")

2026-10-10 (US Central), Claude Opus 5.5. Time-boxed cheap version, not the final analysis.
Scripts: `scripts/a01_traps.py`, `a02_features.py`, `a03_transfer.py` (run with no argument = primary, `max` = sensitivity), `a04_outcomes.py`, `a05_figure.py`. Run from the project folder with `.venv\Scripts\python.exe`, `PYTHONIOENCODING=utf-8`, in that order.
Derived tables (gitignored, stay in `data/`): `data/parquet/siga_combine_attempts.parquet` (6,310 drill attempts x 5 qualities), `siga_game_plays.parquet` (239,505 REG player-plays x 5 qualities), `siga_player_qualities.parquet` (+ `_max`). Summary numbers only (no raw data): `docs/handoffs/signal_a_table.csv`, `signal_a_table_max.csv`, `signal_a_exposure.csv`, `signal_a_exposure_max.csv`. Draft figure: `figures/draft_signal_a.png`.

## The plain answer
1. **Top speed carries over: the clearest result in the map.** For WR the Forty top speed predicts the receiver's typical high game speed (r = +0.48 [0.23, 0.67], n = 57, after height, weight, draft class and pick). It is the only one of the 20 tests that also clears a multiple-testing bar (Bonferroni p < 0.0025). With the game **maximum** instead of p90 (a sensitivity check, not pre-specified), top speed carries over in **every** group at about +0.33 to +0.39 (DL, OL, WR, DB; each CI excludes 0). This agrees with SIGNAL-B.
2. **Acceleration carries over for linemen only.** DL +0.30 [0.09, 0.49] (n = 76), OL +0.25 [0.03, 0.44] (n = 69). WR and DB about 0. WR re-acceleration at speed (> 4 yd/s) +0.25 [0.06, 0.46].
3. **Braking and turning force from position drills do not carry over** in any group (all CIs include 0). These drill measures are also not very repeatable (drill-to-drill reliability 0.23-0.63). For WR and DB this matches the public "the Combine can't see the cut" result.
4. **Tracking adds to the official tests in only 1 of 20 primary cells: DL acceleration.** It adds over the 10-yd split, NGS athleticism score, size and pick (partial r +0.31 [0.06, 0.55], n = 60). Sensitivity: OL top speed (game max) adds over the forty (+0.31 [0.01, 0.54]). In WR top speed, the tracked number beats the official forty on the same players (|0.48| vs |0.39|), but the gain is not significant (+0.30 [-0.02, 0.57]).
5. **The 2025 holdout is too small to settle anything** (n = 13-24 per cell). It agrees in direction for most of the transfers (DL accel, WR top speed). It "replicates" (CI excludes 0) only for OL accel and WR re-acceleration, and it flips for DL top speed.
6. **Transfer does not mean it predicts outcomes.** None of the transferring qualities predicts a per-snap outcome (get-off, pressure, separation) once size, pick and role are held fixed. There is one odd exception: OL whose in-game acceleration is higher **allow more** pressure (+0.30 [0.06, 0.50]), most likely because a beaten blocker has to recover. The Combine side of OL acceleration does not relate to pressure (-0.03).

## 1. Trap verification (`a01_traps.py`; my own checks, independent of SIGNAL-B)
| trap (public claim) | our data | verdict |
|---|---|---|
| combine `dis` is wrong | `dis` vs step length from x,y: r 0.95; vs step squared: r 0.99, and dis / step^2 = 0.98 in all three years. Vendor `s` agrees with step/0.1 s (r 0.998, ratio 1.003) | **Confirmed.** `dis` is roughly the squared step. Recompute distance from x,y. `s` is fine |
| `a` is unsigned | combine min a = 0, share < 0 = 0. r(a, ds/dt) = 0.09, r(a, \|ds/dt\|) = 0.63. Game `a` min also 0 | **Confirmed** in both datasets. Braking must come from ds/dt. Here every acceleration is computed from smoothed x,y as tangential a_t = v·a/\|v\| (signed) and turning a_n = \|v×a\|/\|v\| |
| 2025 combine on a different grid | share of x on a 1/30-yd grid: 2023 1.000, 2024 1.000, 2025 0.002. Same venue frame (Forty starts at x ~ 10.4-11.0 and ends at ~51 in all years) | **Confirmed** (quantization, not a moved frame). I z-score every drill within draft year x group, which removes any level shift |
| 2024 DB backpedal reps truncated | median frames / path per attempt, 45-degree transition drill: 2023 115 frames / 72 yd, **2024 59 / 34 yd**, 2025 100 / 62 yd. 90-degree break: 70/40, **62/29**, 65/36 | **Confirmed** (2024 is about half length). Within-year z-scoring limits the damage to braking and turning, but 2024 DB drill values are less comparable. They feed the DB composite, and the DB composite does not transfer anyway |
| game files contain duplicate rows | 2023/24/25: 3.67M / 7.83M / 11.16M rows, **0 duplicates** on (game, play, player, time) and 0 fully identical rows. Frames are 0.1 s apart (3 gaps of 0.2 s in 2023) | **Not confirmed.** The "2.6x documented rows" is extra coverage (preseason and postseason are about 20% of tracked plays; 857 of 108,720 tracked 2024 player-plays are not in player_play), not duplication. I still dedupe defensively |

The game files also hold PRE and POST plays (2024: REG 86,219, PRE 18,210, POST 4,291 player-plays). I filter to REG, not nullified, from the `ball_snap` frame on.

## 2. Method (pre-specified before any combine-to-game correlation was run)
- **Same kinematics on both sides.** Positions x, y smoothed with a 0.5 s centered moving average, central differences over 0.2 s. Vendor `s`, `a` and `dis` are not used.
- **5 qualities, each = max within one attempt or play:** top speed; acceleration (positive a_t); braking (-a_t); turning force (a_n at speed > 1 yd/s); re-acceleration at speed (a_t at speed > 4 yd/s). Five qualities x four groups = **20 primary tests**. TE (n ~ 20) is an annotation only. Nothing else was tried, except the exposure fix and the "game max" sensitivity below.
- **Combine value.** Top speed comes from the Forty only. Acceleration and re-acceleration use all drills including the Forty. Braking and turning use all drills except the Forty, because the Forty clip stops at the line, so the Forty has no braking (median ~0). Merged drill names follow data-notes. Each attempt is z-scored within drill x year x group, averaged over attempts, then over drills (at least 3 drills). Reliability: Forty attempt 1 vs 2. Composites: odd vs even drills. Both are Spearman-Brown corrected.
- **Game value** (coordinator ruling applied): each player gets the p90 over plays of the per-play max, computed from **a fixed random sample of 100 REG plays** and averaged over 5 draws. Players with < 100 plays are excluded. Reliability: 50 plays from odd games vs 50 from even games, Spearman-Brown corrected to 100 plays, averaged over draws.
- **Exposure check** (r of game value with log plays; `signal_a_exposure*.csv`). My primary p90 statistic was only mildly exposure-biased even before the fix: all-plays r -0.20 to +0.29, except DL re-acceleration +0.45. After the fix the range is -0.21 to +0.31 (DL re-acceleration still +0.31, because a DL only reaches 4 yd/s on some snaps). The "game max" statistic **was** strongly biased (all-plays r +0.26 to +0.68, top speed DL 0.56, OL 0.68, DB 0.59). With fixed-100 plays it falls to -0.08 to +0.14 for top speed, but stays 0.24-0.40 for WR acceleration, braking and re-acceleration. SIGNAL-B's warning was right for the max. The p90 was the safer choice.
- **Statistics.** Pearson r raw. Then partial r on height, weight and class dummies (size). Then also log pick + undrafted dummy (primary, "r"). Disattenuated = r / sqrt(rel_c x rel_g). 95% CI by player bootstrap (2,000). Holdout: the same partial r in 2023-24 vs the 2025 class. "Replicates" = same sign and the 2025 CI excludes 0. "Same sign" = direction only.
- **Beats official.** Partial r of the tracked quality after also holding fixed the most similar official test (top speed and re-acceleration: forty; acceleration: 10-yd split; braking: shuttle; turning: 3-cone; forty is used when the matched test has < 30 players) plus `ngs_athleticism_score`. "Yes" = CI excludes 0. Shuttle and 3-cone had < 30 players in most cells, so the forty was the fallback there.

## 3. The summary table (primary: game p90, fixed 100 plays; r = partial on size + class + pick)
rel = reliability (Combine / game). r_dis = primary r disattenuated. Beats = adds beyond official test + NGS score (official used; partial r and CI). Holdout = 2023-24 r (n) / 2025 r (n).

| group | quality | rel C | rel G | r raw | r (size+pick) [95% CI] | r_dis | n | beats official | 2025 holdout |
|---|---|---|---|---|---|---|---|---|---|
| DL | top speed | 0.99 | 0.76 | +0.51 | +0.11 [-0.12, +0.34] | +0.12 | 59 | no (forty; -0.04) | no (+0.15 n46 / -0.25 n13) |
| DL | **acceleration** | 0.70 | 0.92 | +0.75 | **+0.30 [+0.09, +0.49]** | +0.38 | 76 | **yes** (10-yd split; +0.31 [+0.06, +0.55]) | same sign (+0.28 n52 / +0.36 n24) |
| DL | braking | 0.49 | 0.82 | +0.46 | -0.05 [-0.29, +0.21] | -0.08 | 76 | no | no (-0.17 / +0.24) |
| DL | turning | 0.63 | 0.85 | +0.54 | +0.07 [-0.18, +0.32] | +0.09 | 76 | no | same sign (+0.04 / +0.07) |
| DL | re-accel at speed | 0.85 | 0.87 | +0.71 | +0.16 [-0.10, +0.42] | +0.18 | 67 | no | same sign (+0.11 / +0.30) |
| OL | top speed | 0.96 | 0.59 | +0.14 | +0.19 [-0.13, +0.43] | +0.26 | 56 | no | same sign (+0.14 / +0.08) |
| OL | **acceleration** | 0.31 | 0.68 | +0.19 | **+0.25 [+0.03, +0.44]** | +0.55 | 69 | no (10-yd split; +0.19 [-0.12, +0.44]) | **yes** (+0.09 n49 / +0.51 n20) |
| OL | braking | 0.29 | 0.40 | +0.14 | +0.15 [-0.09, +0.37] | +0.46 | 69 | no (shuttle) | same sign |
| OL | turning | 0.34 | 0.54 | +0.06 | +0.06 [-0.13, +0.27] | +0.15 | 69 | no (3-cone) | no |
| OL | re-accel at speed | 0.45 | 0.50 | -0.01 | +0.02 [-0.24, +0.27] | +0.04 | 54 | no | no |
| WR | **top speed** | 0.94 | 0.79 | +0.54 | **+0.48 [+0.23, +0.67]** | +0.55 | 57 | no (forty; +0.30 [-0.02, +0.57]) | same sign (+0.44 n43 / +0.42 n14) |
| WR | acceleration | 0.68 | 0.88 | +0.08 | +0.05 [-0.20, +0.29] | +0.06 | 63 | no | same sign |
| WR | braking | 0.29 | 0.38 | +0.22 | +0.19 [-0.06, +0.42] | +0.59 | 63 | no | same sign |
| WR | turning | 0.58 | 0.57 | +0.19 | +0.20 [-0.08, +0.45] | +0.35 | 63 | no | no (+0.28 / -0.22) |
| WR | **re-accel at speed** | 0.66 | 0.81 | +0.31 | **+0.25 [+0.06, +0.46]** | +0.34 | 63 | no (forty; +0.18 [-0.06, +0.46]) | **yes** (+0.18 n48 / +0.70 n15) |
| DB | top speed | 0.95 | 0.39 | +0.09 | +0.05 [-0.22, +0.34] | +0.09 | 60 | no | same sign |
| DB | acceleration | 0.17 | 0.33 | -0.01 | +0.06 [-0.19, +0.29] | +0.26 | 71 | no | same sign |
| DB | braking | 0.23 | 0.39 | +0.06 | +0.09 [-0.13, +0.29] | +0.31 | 71 | no | same sign |
| DB | turning | 0.40 | 0.55 | +0.07 | +0.04 [-0.23, +0.26] | +0.09 | 71 | no | same sign |
| DB | re-accel at speed | 0.25 | -0.12 | -0.03 | -0.10 [-0.37, +0.16] | n/a | 70 | no | same sign |
| *sensitivity: game MAX (fixed 100 plays)* | | | | | | | | | |
| DL | top speed (max) | 0.99 | 0.62 | +0.69 | +0.39 [+0.14, +0.62] | +0.50 | 59 | no (forty; -0.03) | no (+0.47 n46 / -0.14 n13) |
| OL | top speed (max) | 0.96 | 0.20 | +0.32 | +0.33 [+0.07, +0.58] | +0.76 | 56 | **yes** (forty; +0.31 [+0.01, +0.54]) | same sign (+0.20 / +0.58) |
| WR | top speed (max) | 0.94 | 0.44 | +0.42 | +0.35 [+0.12, +0.58] | +0.55 | 57 | no (forty; +0.14) | same sign (+0.26 / +0.46) |
| DB | top speed (max) | 0.95 | 0.25 | +0.34 | +0.36 [+0.08, +0.60] | +0.75 | 60 | no (forty; +0.13) | same sign (+0.37 / +0.52) |

TE (annotation only, n 18-21): all r +0.27 to +0.46, all CIs span 0; holdout n 4-6 so not estimable.

**Multiple testing.** 20 primary tests at alpha 0.05 would give about 1 false positive by chance. Four CIs exclude 0 (DL accel, OL accel, WR top speed, WR re-acceleration). Only WR top speed passes Bonferroni (|r| about 0.4 or more needed at these n). DL accel (p ~ 0.009) is the next strongest. The game-max top-speed row was added after the coordinator's exposure note and after seeing B's result. Treat it as a confirmatory cross-check of B, not a fresh test.

**Size matters a lot for DL.** Raw r for DL is 0.46-0.75 in every quality. Holding height and weight fixed cuts it to -0.05 to +0.32. Heavier bodies are slower everywhere, at the Combine and in games, so raw DL correlations mostly measure body type. For OL, WR and DB, raw and partial r are nearly the same.

**Why DL/DB top speed (p90) does not transfer but game max does.** The p90 of per-play max speed measures how often a player runs fast on a typical snap, which depends on his job (an interior DL or a box safety rarely opens up). The max over 100 plays measures capacity. The Combine Forty measures capacity, so the max is the like-for-like match for top speed. For acceleration, the max is noisy in games (reliability 0.03-0.35 for WR/DB/OL). So the natural final spec is **max-type statistics for top speed and p90 for accelerations**. This should be fixed in advance in Wave 3 and tested on fresh splits, not chosen from this table.

## 4. Secondary: do the transferring qualities relate to a per-snap outcome? (`a04_outcomes.py`)
Partial r on size, class, pick and role share (DL edge, OL tackle). Outcome floor 100 outcome snaps (from `clean_player_outcomes`).

| pair | game quality -> outcome | Combine quality -> outcome |
|---|---|---|
| DL accel -> get-off (s, lower = faster) | -0.14 [-0.41, +0.15], n 65 | -0.08 [-0.31, +0.16] |
| DL accel -> pressure rate | +0.15 [-0.11, +0.42] | +0.13 [-0.15, +0.44] |
| OL accel -> pressure allowed | **+0.30 [+0.06, +0.50]** (more accel, more pressure) | -0.03 [-0.31, +0.24] |
| WR top speed -> separation | +0.01 [-0.22, +0.24] | +0.14 [-0.16, +0.38] |
| WR re-accel -> separation | -0.19 [-0.42, +0.09] | +0.02 [-0.22, +0.28] |

The signs mostly point the expected way (faster DL acceleration goes with quicker get-off and more pressure), but every interval includes 0 except the OL result. That one is probably reverse causation: a beaten blocker scrambles to recover. So the chain "Combine quality -> same quality in games -> outcome" is shown only for the first link.

Sensitivity of the primary r (all plays, older spec, before the exposure fix; same conclusions): DL accel 0.26-0.31, OL accel 0.19-0.25, WR top speed 0.40-0.56, and WR re-acceleration 0.08-0.26 across p50/p75/p90 and floors 100/200. WR re-acceleration is fragile (0.08 at p50).

## 5. Open problems
- **Choice of statistic is a forking path.** p90 vs max changes the DL/OL/DB top-speed answer from "no" to "yes". Wave 3 should fix the statistic per quality on football grounds (capacity measure: max or p99 of frames, glitch-trimmed; frequency measure: p90) before re-running.
- **Game-side glitches.** Per-play maxima reach 16.5 yd/s and 48 yd/s². The quantiles absorb them, but a max-type statistic needs a glitch filter (for example, drop plays whose max beats the player's Combine Forty top speed by more than 1.5 yd/s, or a jerk limit).
- **Role and phase are not conditioned.** Game qualities use all snaps from the snap on, so alignment (slot vs outside WR, CB vs S, edge vs interior) and play type (pass vs run) shape the numbers. DB game reliability is low (0.33-0.55), likely for this reason. Conditioning on `lined_up_position` and dropback would be the next step.
- **Combine composites mix drills.** DB/OL drill-to-drill reliability is 0.17-0.45, which says these are drill-specific skills, not one trait. A per-drill map (each drill's own quality vs games) would be more precise, but it multiplies the tests.
- **2024 DB backpedal truncation** biases those drills' braking and turning. Within-year z-scoring corrects only the level.
- **Disattenuated r** uses point reliabilities. Its CI is the partial-r CI scaled by the same factor, which is approximate. Disattenuating a partial r with raw reliabilities is also approximate.
- 2025 holdout n = 13-24 per cell: a replication check of direction, not a test.
- Comparison with SIGNAL-B: we agree that top speed transfers (B: about 0.56 for DL/WR, 0.48 for DB; mine 0.35-0.39 with the game max, 0.48 for WR with p90). We **disagree on acceleration.** B finds that max acceleration does not transfer. I find that a multi-drill acceleration composite vs game p90 does transfer, for DL and OL only. These are different definitions (single Forty start vs all drills; max vs p90). The coordinator should reconcile them.

## 6. Verdict: lead or supporting section?
**Supporting section, not the lead.** The map is honest and teams can use it ("time top speed and DL/OL burst; do not trust braking or cutting numbers from the position drills"). But four things keep it from being the lead:
1. Only one cell clears multiple testing, and the strongest result (top speed transfers) is the least surprising. It is also already public for WR, and SIGNAL-B owns it in a richer form (the engine curve).
2. Tracking beats the official tests in only 1 of 20 primary cells (DL acceleration over the 10-yd split + NGS score).
3. Transfer does not carry through to outcomes.
4. The holdout is too small to confirm anything.

The heat map (`figures/draft_signal_a.png`) works as a compact figure inside B's story: "which Combine qualities reappear in games, by position". It gives the writeup its "which drills are worth timing" use-section and its honest-null section (braking and turning do not carry over). Best single takeaway for the writeup: **DL acceleration measured across the Combine drills shows up in the same lineman's games and adds to the 10-yard split and the NGS score (+0.31 [0.06, 0.55]). WR/DB braking and turning from drills do not show up at all.**
