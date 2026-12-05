# Handoff: ANALYSIS agent (Wave 3, final numbers after the determinism fix)

2026-10-11 (US Central), Claude Opus 5.5. Supersedes the 2026-10-10 frozen numbers. (Saved by the coordinator from the agent's returned report, with Dominic's approval; the agent's own write was blocked.)

**Locked question (Gate 2):** "Which Combine movements show up on Sundays?"

**Pre-registration:** `docs/preregistration.md`, including Deviation 7 (the determinism fix).

**Pipeline.** Run in order: `scripts/f00_common.py` (helpers), `f01_qualities.py`, `f02_transfer.py`, `f03_robustness.py`, `f04_mediation.py`, `f05_usable.py`. Seed 2027. About 9.5 minutes, mostly the 100 engine-curve draws in f01. Upstream: `a02_features.py`, `b02`, `b03`, plus the clean tables (`03`, `04`). `b04` is no longer used for game values; `sigb_profiles` is read only for the all-plays reference line in the hero curve.

**Reproducibility.** f01–f05 were run end to end three times.
- All 8 summary CSVs are byte-identical across runs.
- 5 of 7 derived parquets are byte-identical.
- `final_player_qualities` and `final_outcomes` differ only by ≤2.2e-16 (floating-point summation order in parallel group means).

**Derived tables** (gitignored, in `data/parquet/`): `final_player_qualities`, `final_roles`, `final_game_draws`, `final_game_profiles`, `final_outcomes`, `final_case_pool`, `final_hero_curve`.

**Summary CSVs** (no raw rows, in `docs/handoffs/`): `final_reliability`, `final_transfer_grid`, `final_robustness`, `final_placebo_matrix`, `final_mediation`, `final_scouting`, `final_trust_table`, `final_case_studies`.

Nothing was submitted, no secrets were read, and no data was copied outside `data/`.

## Changed after the determinism fix (vs the 2026-10-10 frozen run)

| item | frozen (5 draws, arbitrary order) | now (100 draws, deterministic) | verdict change? |
|---|---|---|---|
| OL top speed | +.36, BH q .055, suggestive | **+.37 [.11, .57], BH q .040** | **yes: suggestive → transfers; trust table "use with care" → "trust"** |
| OL tracking adds beyond forty | +.35 [.10, .58] | **+.30 [.00, .53]**, BH q .39 | no (still nominal "adds", now at the edge) |
| WR turning | +.37, q .034, Bonferroni no | **+.43 [.16, .63], q .006, Bonferroni .022** | yes: now passes Bonferroni; still "use with care" (p90 CI includes 0) |
| WR turning adds beyond forty | +.30 [−.02, .57], no | **+.36 [.05, .61]**, BH q .25 | yes: no → adds (nominal only) |
| DL multi-drill acceleration | −.00 [−.17, .18] | **+.17 [.01, .40], p .15, BH .52** | no (still no evidence) |
| top speed DL / WR / DB | +.44 / +.43 / +.37 | **+.47 / +.52 / +.47** | no; DB now also passes Bonferroni |
| count: p < .05 / BH / Bonferroni | 5 / 4 / 2 | **5 / 5 / 4** | stronger |
| scouting line | +.54 [.37, .70] | **+.53 [.39, .67]** | no |
| WR tracked vs forty | +.43 vs −.41; adds +.17 | +.52 vs −.45; adds +.29 [−.12, .58] (t-test p .049, bootstrap CI spans 0) | no |
| a0, OL | +.26, p .067 | +.15, p .28 | no |
| off-diagonal placebo pairs at p < .05 | 7 / 120 (5.8%) | **11 / 120 (9.2%)** | weaker margin (diagonal: 5 / 24) |
| disagreements sided with tracking | 43 / 68 (63%, p .04) | **46 / 68 (68%, p .005)** | no |
| DB case study | Sydney Brown | **Cole Bishop** | yes |
| hero | Addison, game top 20.2 mph | Addison, **20.5 mph** | no |
| DL top speed, 2025 holdout | −.14 (n 13) | −.38 (n 13) | no (still flips) |
| mediation | all CIs span 0 | all CIs span 0 | no |
| Monte Carlo SE of headline r | not estimated | **.011–.021** | new |

## The plain answer
1. **Top speed shows up on Sundays in all four groups.** After height, weight, draft class and pick: DL +.47 [.23, .66]; OL +.37 [.11, .57]; WR +.52 [.29, .70]; DB +.47 [.22, .66]. All four pass BH; DL, WR and DB also pass Bonferroni. Each survives leave-one-class-out, the 200-play floor, no pick, a role control, permutation tests and shuffles.
2. **In football units:** each 1 mph of tracked Combine top speed equals **+0.53 mph in games [0.39, 0.67]** (pooled, n 232).
3. **For DL, WR and DB the forty carries the same information** (WR +.52 vs −.45; DL +.47 vs −.46; DB +.47 vs −.42). Tracking adds beyond forty + NGS + size + pick only for **OL** (+.30 [.00, .53]), nominally.
4. **Acceleration does not transfer under the pre-registered statistic.** DL multi-drill acceleration is +.17 (p .15); its p90 version is +.31 [.10, .48], exploratory only. a0 is −.05 to +.15 everywhere.
5. **Braking and re-acceleration transfer nowhere.**
6. **Turning force: no in DL, OL and DB; yes for WR** (+.43 [.16, .63], passes Bonferroni, adds beyond the forty nominally). It was not predicted and it fails the p90 (+.17) and 2025 (+.15) checks, so it is "use with care".
7. **No chain to outcomes.** Every mediation indirect effect's CI includes 0. DB has no defender coverage outcome.
8. **Team takeaway:** trust top speed (tracked or forty) in every group; for OL the tracked number is better. Do not treat drill acceleration, braking or re-acceleration as game-relevant. WR turning force is the one lead to watch.

## 1. Sample and definitions (f01)
- **Plays:** regular season, not nullified, frames from the snap. Floor of 100 REG plays.
- **Game value:** max over a 100-play random sample, mean of 100 draws, drawn after sorting. Game a0 is the engine-curve intercept on the same design.
- **Plausibility ceiling:** a play's value is dropped above 12.0 yd/s or above 11.0 yd/s². Plays removed out of 239,505: top speed 6, acceleration 146, re-acceleration 85, braking 281, turning 110.
- **n per cell:** top speed and a0: DL 59, OL 56, WR 57, DB 60, TE 18. Composites (acceleration, re-acceleration, braking, turning): DL 76, OL 69, WR 63, DB 71, TE 21.
- **Controls:** height, weight, class dummies, log pick + undrafted dummy.
- **Mean top speeds:**

| | DL | OL | WR | DB |
|---|---|---|---|---|
| In games | 16.3 mph | 13.6 mph | 19.9 mph | 19.4 mph |
| Combine, tracked | 20.6 mph | 19.3 mph | 22.6 mph | 22.6 mph |

## 2. Reliability (`final_reliability.csv`)
**Columns:** *Single sample* = r between a 100-play sample from odd games and one from even games, averaged over 100 draws (the pre-registered floor). *Draw-mean* = r between the 100-draw means computed inside the odd-game and even-game pools. Each cell lists DL / OL / WR / DB.

| quality | Combine | game max, single sample | game max, draw-mean | game p90 |
|---|---|---|---|---|
| top speed | .99/.96/.95/.96 | .53/.22/.38/.17 | .79/.64/.69/.37 | .79/.61/.73/.27 |
| a0 | .71/.81/.20/.51 | .82/.25/.68/.28 | .92/.64/.83/.51 | n/a |
| multi-drill acceleration | .70/.31/.68/.17 | .31/.22/−.01/.08 | .48/.42/−.01/.27 | .91/.64/.84/.54 |
| re-acceleration | .85/.45/.66/.25 | .32/.11/.07/.06 | .44/.29/.17/.19 | .81/.20/.80/.34 |
| braking | .49/.29/.29/.23 | .35/.05/−.06/.05 | .57/.16/−.13/.18 | .80/.51/.36/.42 |
| turning | .63/.34/.58/.40 | .64/.10/.18/−.06 | .85/.23/.47/−.15 | .86/.55/.64/.35 |

**Reading:** Combine top speed is near-perfectly repeatable. The OL and DB drill composites are not one trait. Averaging 100 draws makes game top speed usable (DL .79, OL .64, WR .69; DB .37). Game acceleration and braking maxima stay near noise for WR and DB.

## 3. Transfer map (`final_transfer_grid.csv`, f02)
**Columns:** r = partial r on the controls. CI = player bootstrap, 2,000 resamples. p = t-test. p perm = 10,000 permutations. BH and Bonferroni over the 24 cells. MC SE = Monte Carlo SE of r over the draws (10 batches of 10). r dis = disattenuated with the draw-mean game reliability; n.i. = not interpretable (reliability below .30, or result above 1).

| grp | quality | n | raw | **r [CI]** | p | p perm | BH q | Bonf | MC SE | verdict | r dis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DL | top speed | 59 | +.75 | **+.47 [.23, .66]** | .0004 | <.001 | .003 | .010 | .013 | transfers | +.53 |
| DL | a0 | 59 | +.27 | −.05 [−.29, .24] | .74 | .72 | .93 | 1 | .008 | none | −.06 |
| DL | multi-drill acceleration | 76 | +.55 | +.17 [.01, .40] | .15 | .14 | .52 | 1 | .017 | none | +.30 |
| DL | re-acceleration | 76 | +.63 | +.15 [−.01, .34] | .22 | .20 | .59 | 1 | .011 | none | +.24 |
| DL | braking | 76 | +.34 | −.07 [−.30, .15] | .58 | .56 | .92 | 1 | .009 | none | −.13 |
| DL | turning | 76 | +.58 | +.18 [−.02, .40] | .13 | .12 | .52 | 1 | .009 | none | +.25 |
| OL | top speed | 56 | +.38 | **+.37 [.11, .57]** | .008 | .005 | .040 | .20 | .020 | transfers | +.47 |
| OL | a0 | 56 | +.03 | +.15 [−.10, .41] | .28 | .26 | .62 | 1 | .016 | none | +.22 |
| OL | multi-drill acceleration | 69 | +.09 | +.16 [−.12, .37] | .22 | .20 | .59 | 1 | .011 | none | +.43 |
| OL | re-acceleration | 69 | +.01 | +.05 [−.20, .25] | .70 | .68 | .93 | 1 | .016 | none | n.i. |
| OL | braking | 69 | +.03 | +.04 [−.22, .25] | .78 | .77 | .94 | 1 | .014 | none | n.i. |
| OL | turning | 69 | +.00 | −.08 [−.31, .17] | .55 | .54 | .92 | 1 | .017 | none | n.i. |
| WR | top speed | 57 | +.60 | **+.52 [.29, .70]** | <.001 | <.001 | .002 | .002 | .015 | transfers | +.64 |
| WR | a0 | 57 | +.07 | +.01 [−.31, .35] | .94 | .94 | 1.0 | 1 | .010 | none | +.03 |
| WR | multi-drill acceleration | 63 | +.10 | −.00 [−.29, .27] | 1.0 | 1.0 | 1.0 | 1 | .022 | none | n.i. |
| WR | re-acceleration | 63 | +.15 | +.06 [−.22, .33] | .65 | .63 | .93 | 1 | .020 | none | n.i. |
| WR | braking | 63 | +.03 | −.01 [−.27, .26] | .96 | .96 | 1.0 | 1 | .032 | none | n.i. |
| WR | turning | 63 | +.45 | **+.43 [.16, .63]** | .0009 | <.001 | .006 | .022 | .021 | transfers (fragile) | +.81 |
| DB | top speed | 60 | +.36 | **+.47 [.22, .66]** | .0003 | <.001 | .003 | .008 | .011 | transfers | +.79 |
| DB | a0 | 60 | −.07 | +.01 [−.32, .29] | .97 | .97 | 1.0 | 1 | .013 | none | +.01 |
| DB | multi-drill acceleration | 71 | −.07 | −.06 [−.29, .16] | .66 | .65 | .93 | 1 | .014 | none | n.i. |
| DB | re-acceleration | 71 | −.17 | −.14 [−.45, .04] | .27 | .23 | .62 | 1 | .009 | none | n.i. |
| DB | braking | 71 | −.12 | −.12 [−.39, .14] | .35 | .31 | .70 | 1 | .018 | none | n.i. |
| DB | turning | 71 | +.13 | +.08 [−.16, .30] | .54 | .52 | .92 | 1 | .024 | none | n.i. |

- **TE** (annotation only): top speed +.60 [.09, .93] (p .03, n 18, not in the correction); the other five are −.16 to +.29 and every CI spans 0.
- **Size matters for DL:** raw DL r is .27–.75; partial r is −.07 to +.47.
- **Exposure check** (r of game value with log plays): top speed DL +.10, OL +.11, WR +.13, DB −.17. Residual exposure remains in WR acceleration (+.46), WR re-acceleration (+.47) and OL turning (−.31), probably role; none of those cells transfers.

### Beyond official
Matched official test + NGS athleticism + NGS production + controls; complete cases.

| cell | official test | n | tracked r | official r [CI] | **adds [CI]** | p | BH q |
|---|---|---|---|---|---|---|---|
| DL top speed | forty | 59 | +.47 | −.46 [−.63, −.20] | +.08 [−.26, .41] | .59 | .94 |
| OL top speed | forty | 56 | +.37 | −.27 [−.50, .02] | **+.30 [.00, .53]** | .038 | .39 |
| WR top speed | forty | 57 | +.52 | −.45 [−.64, −.22] | +.29 [−.12, .58] | .049 | .39 |
| DB top speed | forty | 60 | +.47 | −.42 [−.63, −.18] | +.22 [−.02, .45] | .12 | .67 |
| DL multi-drill acceleration | 10-yd split | 60 | +.22 | −.29 [−.51, .01] | +.19 [−.13, .50] | .19 | .67 |
| WR turning | forty (3-cone < 30 players) | 58 | +.39 | +.02 [−.31, .36] | **+.36 [.05, .61]** | .011 | .25 |

- **"Adds"** (bootstrap CI excludes 0) in 2 of 24 cells: OL top speed and WR turning. Neither survives BH.
- The forty's sign is negative because a lower time is faster.

## 4. Robustness (`final_robustness.csv`, `final_placebo_matrix.csv`, f03)

| check | DL top speed | OL top speed | WR top speed | DB top speed | WR turning | DL multi-drill acceleration |
|---|---|---|---|---|---|---|
| primary | +.47 | +.37 | +.52 | +.47 | +.43 | +.17 |
| Monte Carlo SE | .013 | .020 | .015 | .011 | .021 | .017 |
| leave one class out (min / max) | .24 / .58 | .28 / .46 | .43 / .63 | .41 / .56 | .22 / .53 | .06 / .33 |
| floor 200 | +.48 [.17, .70] n50 | +.35 [.13, .56] n52 | +.57 [.32, .76] n45 | +.52 [.23, .70] n55 | +.44 [.14, .65] n50 | +.19 [.01, .43] n65 |
| without pick | +.43 [.18, .62] | +.41 [.12, .62] | +.57 [.37, .73] | +.43 [.15, .64] | +.45 [.23, .64] | +.19 [.01, .39] |
| permutation p | <.001 | .005 | <.001 | <.001 | <.001 | .14 |
| shuffle null band / p | ±.26 / <.002 | [−.30, .27] / .01 | ±.29 / <.002 | [−.25, .27] / <.002 | ±.26 / <.002 | [−.25, .21] / .13 |
| missing official data | forty never missing when the tracked 40 exists | same | same | same | 5 WR missing; imputed add +.40 [.13, .63] | 16 DL missing the split (r −.25 in them); imputed add +.18 [−.01, .41] |
| game p90 instead of max | +.12 [−.11, .34] | +.14 [−.21, .38] | +.48 [.24, .67] | −.04 [−.33, .28] | +.17 [−.11, .40] | **+.31 [.10, .48]** |
| 2023-24 r / 2025 r (n) | .58 / **−.38 (13)** | .28 / .66 (16) | .49 / .41 (14) | .50 / .56 (15) | .53 / .15 (15) | .33 / −.01 (24) |
| role-share control | +.40 [.12, .61] | +.35 [.07, .58] | +.52 [.28, .71] | +.42 [.17, .62] | +.43 [.17, .64] | +.11 [−.06, .34] |
| exposure r | +.10 | +.11 | +.13 | −.17 | +.22 | +.21 |

**Placebos:**
- **Top speed → braking:** DL −.02, OL +.19, WR −.02, DB +.03. All CIs span 0.
- **Off-diagonal pairs:** 11 of 120 (9.2%) at p < .05, median |r| .09. Diagonal: 5 of 24 (21%).
- Most off-diagonal hits involve linemen's speed or explosiveness spilling across qualities, for example OL Combine top speed → game re-acceleration +.43 and DL a0 → game top speed +.39.
- **Shuffles:** the null band is about ±.27; all five significant cells sit outside it.

**How to read p90 vs max.** For top speed, the max measures capacity (what the forty measures); the p90 measures how often a player runs fast, which is role. So DL, OL and DB losing the transfer under p90 is expected; WR holds under both. For accelerations the p90 is the more reliable game number. DL acceleration appears under p90 (+.31), but that is exploratory because Wave 2 chose p90.

**2025 holdout:** direction check only. Top speed goes the same way for OL, WR and DB and flips for DL (n 13).

## 5. Mediation (`final_mediation.csv`, f04)
**Method:** variables standardised within group; outcomes empirical-Bayes shrunk; floor 100 outcome snaps; bootstrap 2,000 resamples. Mean shrink weight: DL .97, OL .78, WR .84.

| chain | n | a | b | c | **indirect [95%]** | 99.2% CI |
|---|---|---|---|---|---|---|
| DL multi-drill acceleration → game acceleration → get-off | 63 | +.10 [−.09, .31] | +.00 [−.34, .40] | −.06 | +.000 [−.047, .076] | [−.073, .100] |
| OL multi-drill acceleration → game acceleration → pressure allowed | 66 | +.08 [−.15, .25] | **+.34 [.09, .62]** | −.04 | +.029 [−.050, .102] | [−.073, .127] |
| WR top speed → game top speed → separation | 57 | **+.48 [.27, .67]** | +.20 [−.10, .52] | +.12 | +.098 [−.052, .269] | [−.096, .308] |

- Floor 50 gives the same picture.
- Raw outcome means: DL get-off 0.99 s, OL pressure allowed 9.0%, WR route-adjusted separation +0.04 yd.
- **Only the first link (Combine → game) holds**, and only for WR top speed. The OL b-path is likely reverse causation (a beaten blocker scrambles).
- DB was not tested: no defender coverage outcome exists, and `cushion` is an alignment choice.

## 6. Scouting lines (`final_scouting.csv`)

| group | n | game mph per 1 mph tracked Combine top speed | game mph per 0.1 s faster forty |
|---|---|---|---|
| DL | 59 | +0.51 [0.24, 0.79] | +0.29 [0.13, 0.44] |
| OL | 56 | +0.46 [0.13, 0.76] | +0.17 [−0.01, 0.33] |
| WR | 57 | +0.50 [0.27, 0.69] | +0.32 [0.14, 0.52] |
| DB | 60 | +0.70 [0.28, 1.11] | +0.44 [0.15, 0.75] |
| pooled | 232 | **+0.53 [0.39, 0.67]** | +0.26 [0.18, 0.35] |

**One-liner:** "Each 1 mph of tracked Combine top speed is worth about half a mph of in-game top speed after size, draft class and pick. For offensive linemen the tracked number tells you more than the forty."

**DL acceleration beyond the 10-yd split** (per 1 SD of the tracked composite): primary (max) +0.16 yd/s² [−0.11, +0.41] (game SD 0.70); p90 +0.13 [+0.03, +0.25] (exploratory). No confirmed DL acceleration line.

## 7. Trust table (`final_trust_table.csv`)
**Rule:** "Trust" = BH-significant transfer, same sign in every leave-one-class-out fit, at floor 200 and without pick. **Fragility rule:** a non-top-speed "trust" cell becomes "use with care" if its p90 CI includes 0.

| quality | DL | OL | WR | DB | beyond official? | verdict |
|---|---|---|---|---|---|---|
| top speed | trust (+.47) | trust (+.37) | trust (+.52) | trust (+.47) | OL nominal | Trust; the forty already gives DL, WR and DB the same; for OL use tracking |
| a0 | no | no | no | no | no | Do not use; the clip start is unreliable (WR .20) |
| multi-drill acceleration | no (+.17) | no | no | no | no | Do not trust; DL p90 hint only |
| re-acceleration | no | no | no | no | no | Do not trust |
| braking | no | no | no | no | no | Do not trust |
| turning | no | no | use with care (+.43) | no | WR nominal | WR only, the lead to watch |

## 8. Case studies (`final_case_studies.csv`)
**Rule:** tracked top speed differs from what the forty implies by more than 1 SD, games moved the same way, at least 200 REG plays, best per group.

**Pool result:** 68 disagreements; games sided with tracking in **46 (68%, p .005)**. By group: DB 16/20, WR 11/15, OL 10/13, DL 9/20. This restates the top-speed result rather than adding independent evidence.

| player | group, class, pick | forty | tracked Combine top speed | game top speed | tracking vs forty | games vs forty | REG plays |
|---|---|---|---|---|---|---|---|
| Isaiah Bond | WR, 2025, undrafted | 4.39 | 24.0 mph (both attempts agree) | 20.9 mph | +3.7 SD | +1.7 SD | 333 |
| Byron Young | DL edge, 2023, pick 77 | 4.43 | 23.3 mph | 18.6 mph | +2.7 SD | +1.6 SD | 2,535 |
| Cole Bishop | DB, 2024, pick 60 | 4.45 | 22.0 mph | 18.9 mph | −2.1 SD (slower) | −1.4 SD | 1,206 |

- **Alternates:** Anthony Bradford (OL), Jalen Brooks (WR), Kelvin Banks (OL), Eric Watts (DL).
- **Counter-case shown in the figure:** Will Anderson (DL, 2023, pick 3): forty 4.60 s, tracked Combine top speed 21.3 mph, game top speed 17.2 mph, 1,786 REG plays; tracking vs forty −2.16 SD, games vs forty +1.36 SD (values asserted in v07 from `final_case_pool`).
- **Other counter-cases:** Will Anderson (DL, pick 3), Anton Harrison (OL), Princely Umanmielen (DL), Kris Abrams-Draine (DB), Marvin Mims (WR).
- **Caution:** one player is an anecdote.

## 9. Hero player (`data/parquet/final_hero_curve.parquet`)
**Choice: Jordan Addison** (WR, 2023, pick 23), 1,484 REG plays. Unchanged.
- Combine top speed 22.7 mph, in-game 20.5 mph (residual −.17 SD).
- Fit R²: .93 (Combine), .98 (games). Capacity used: .94; the WR median is .88.
- Runners-up: Michael Wilson, Rashee Rice, Xavier Hutchinson.

**Curve data:** Combine: 33 points and a fit with a0 9.31, v0 11.73 yd/s. Games, all plays: 76 points and a fit with a0 11.50, v0 10.63. `games_fixed100x100`: fit with a0 10.64, v0 10.23 (20.9 mph); this line matches the analysis.

**Facts for the writeup (verified by the polish agent and v01):** every one of the 57 receivers is slower in games than at the Combine on top speed (57 of 57). The Figure 1 game play (Addison, week 3 of 2023) is his fastest play in the first fixed 100-play sample, peak 20.1 mph; v01 asserts it against `final_game_draws`.

**Viz caution:** below 3 yd/s both lines are extrapolations, and WR Combine a0 is unreliable (.20). Show only the speeds he actually reached, and put the message on the top end.

## 10. Numbers the writeup will quote
| number | value | source |
|---|---|---|
| top speed transfer | DL +.47 [.23, .66]; OL +.37 [.11, .57]; WR +.52 [.29, .70]; DB +.47 [.22, .66] | f02 |
| grid | 24 tests; 5 at p < .05; 5 BH; 4 Bonferroni; 1.2 expected | f02 |
| Monte Carlo SE | .011–.021 | f02 |
| scouting line | +0.53 [0.39, 0.67], n 232 | f05 |
| forty equivalent | +0.26 mph per 0.1 s [0.18, 0.35] | f05 |
| WR head-to-head | +.52 vs −.45 | f02 |
| OL adds beyond forty | +.30 [.00, .53], q .39 | f02 |
| WR turning | +.43 [.16, .63], q .006, Bonferroni .022; p90 +.17; 2025 +.15; adds +.36 [.05, .61] | f02, f03 |
| DL multi-drill acceleration | +.17 [.01, .40], p .15; p90 +.31 [.10, .48] | f02, f03 |
| a0 | DL −.05, OL +.15, WR +.01, DB +.01 | f02 |
| placebo: top speed → braking | −.02 to +.19, all span 0 | f03 |
| off-diagonal rate | 11/120 = 9.2% (diagonal 5/24) | f03 |
| leave-one-class-out, top speed | DL .24–.58, OL .28–.46, WR .43–.63, DB .41–.56 | f03 |
| game reliability, top speed (draw-mean / single) | DL .79/.53, OL .64/.22, WR .69/.38, DB .37/.17 | f01 |
| Combine reliability, top speed | .95–.99 | f01 |
| mediation indirect | DL +.000, OL +.029, WR +.098, all span 0 | f04 |
| disagreement cases | 46 of 68 sided with tracking | f05 |
| reproducibility | 3 runs, 8/8 CSVs identical | this handoff |

## 11. What we cannot conclude
- That any Combine movement improves get-off, pressure or separation. DB was not testable.
- That tracking beats the forty for DL, WR or DB top speed. The OL result is only nominal.
- That acceleration transfers. The p90 hint is exploratory.
- That WR turning is settled. It was unpredicted, its game reliability is .18–.47, and it fails the p90 and 2025 checks.
- Anything from the 2025 class alone (n 13–24 per cell).
- Disattenuated r beyond a rough guide. Quote partial r.
- Freedom from selection: the play floor leans toward higher picks. Pick is controlled, and dropping it changes little.

## 12. Open problems
1. **For the coordinator:** the story holds (speed shows up; acceleration, braking and cutting mostly do not). OL top speed is now clean. OL "beyond the forty" sits at the edge (+.30 [.00, .53]). WR turning is the strongest non-speed cell but fragile: a lead, not a headline.
2. The off-diagonal placebo rate is 9.2%, above 5% (linemen's speed spills across qualities). It needs one sentence in the limits section.
3. Game braking and turning maxima include contact.
4. The OL and DB composites are not single traits.
5. Residual exposure remains in the WR acceleration cells (none transfers).
6. **Notebook:** f01 now needs only `siga_*` and `sigb_game_bins` / `sigb_combine_*`. b04 is not used for game values; f05 reads `sigb_profiles` only for the all-plays line. f01 takes about 7 minutes locally, roughly 20–25 minutes on Kaggle. Deterministic sorts are in f00 (`load`), f01, f03 and f04. Update the section-10 check values.

## Deviations from the pre-registration
1. **Case-study pool:** the top-speed cells of all groups (DL acceleration did not transfer).
2. **Extra reliability column** (draw-mean); r dis uses it, and the single-sample floor is reported alongside.
3. **Trust thresholds** were set in f05; the fragility rule replaces the earlier one-cell judgment.
4. **Hero tie-break:** capacity within 0.10 of the WR median, then most plays.
5. **Mediation a-path** includes role share.
6. **a0** has no p90 sensitivity.
7. **Determinism fix (2026-10-11):** sort before every draw, and 100 draws for every game value (see the preregistration, Deviation 7).


## 13. v2: decision tests and snap-count curve (2026-10-11, US Central, Claude Opus 5.5)

Pre-registration Addendum A (A1-A3) and Addendum B, written before `scripts/f06_decision.py` and `scripts/f07_exposure.py` existed. Trigger: outside review `writeup/sol 6.1 review.md`. Outputs in `docs/handoffs/final_tiebreak.csv`, `final_tiebreak_pairs.csv`, `final_heldout.csv`, `final_equivalence.csv`, `final_exposure_curve.csv`, `final_exposure_r.csv`. Seed 2027, deterministic.

**A1 stopwatch tie** (same group and class, official forties within 0.02 s; draft pick not used):

| spec | group | pairs | sensor right | share [95% CI] |
|---|---|---:|---:|---|
| primary | pooled | 274 | 143 | 0.52 [0.41, 0.63] |
| primary | DL | 35 | 18 | 0.51 [0.24, 0.82] |
| primary | OL | 53 | 31 | 0.58 [0.37, 0.79] |
| primary | WR | 76 | 42 | 0.55 [0.36, 0.73] |
| primary | DB | 110 | 52 | 0.47 [0.30, 0.66] |
| also within 15 lb | pooled | 189 | 101 | 0.53 [0.42, 0.66] |
| 0.03 s tie | pooled | 363 | 188 | 0.52 [0.43, 0.61] |

Verdict: the sensor does **not** break stopwatch ties (pooled lower bound below 0.50). Mean game-speed gap in favour of the sensor's pick +0.10 mph [−0.09, +0.27]. Example used in the writeup (2025 WR, all 4.39-4.41): Isaiah Bond 24.03 sensor mph vs Luther Burden 22.83 and Kyle Williams 22.84; game 20.94 vs 20.01 and 21.02. Unplanned descriptive look (not quoted): pairs with a sensor gap of at least 0.5 mph, 45 pairs, 56%.

**This supersedes the v1 "disagreement" claim** (section 8: games sided with tracking for 46 of 68, 68%). That count compared residual signs within the same fitted sample; it was not a decision test, and by group it was DL 9/20, OL 10/13, WR 11/15, DB 16/20. The v2 writeup does not use it.

**A2 held-out prediction** (game top speed, mph; B0 = forty + height + weight + class; B1 = B0 + tracked top speed):

| group | n | LOO MAE B0 | LOO MAE B1 | diff [95% CI] | LCO centred MAE B0 / B1 | LCO Spearman B0 / B1 |
|---|---:|---:|---:|---|---|---|
| DL | 59 | 0.637 | 0.647 | −0.010 [−0.051, 0.032] | 0.656 / 0.665 | 0.63 / 0.57 |
| OL | 56 | 0.658 | 0.631 | +0.027 [−0.020, 0.074] | 0.598 / 0.577 | 0.28 / 0.39 |
| WR | 57 | 0.435 | 0.415 | +0.020 [−0.011, 0.054] | 0.408 / 0.404 | 0.55 / 0.56 |
| DB | 60 | 0.525 | 0.520 | +0.006 [−0.027, 0.039] | 0.521 / 0.501 | 0.25 / 0.30 |
| pooled | 232 | 0.563 | 0.553 | +0.010 [−0.009, 0.030] | | |

Verdict: no held-out improvement (pooled CI includes 0).

**A3 equivalence** (90% bootstrap CI of the partial r against ±0.30, the 20 non-top-speed cells): 12 "rules out a top-speed-sized link" (DL a0, DL braking, OL re-accel, OL braking, OL turning, WR a0, WR multi-drill, WR re-accel, WR braking, DB a0, DB multi-drill, DB turning); 7 inconclusive (DL multi-drill, DL re-accel, DL turning, OL a0, OL multi-drill, DB re-accel, DB braking); WR turning transfers (BH). The ±0.30 bound was chosen with the top-speed results known (weakest top-speed transfer 0.37).

**Addendum B snap-count curve** (median player, rookies with ≥ 400 REG plays; exact expected maximum): gain from 100 to 400 plays, median of per-player gains: DL +1.10, OL +1.49, WR +0.70, DB +1.02, pooled +1.07 mph (= 2.0 Combine mph at the pooled slope 0.53). Median-curve gains 0.84 (WR) to 1.58 (OL). r(raw all-plays max, log plays): DL +0.52, OL +0.55, WR +0.52, DB +0.30; r(expected 100-play max, log plays): +0.13, +0.10, +0.19, −0.16.

**Other numbers quoted in the v2 writeup:** WR forty equivalent +0.32 game mph per 0.1 s [0.14, 0.52] (v1 wrongly quoted the pooled +0.26). Without draft pick the top-speed partial r moves by at most 0.050 (DL .43, OL .41, WR .57, DB .43). Braking cross-drill consistency 0.24-0.49 (DL .49, OL .29, WR .29, DB .24); Spearman-Brown factor to reach 0.80: 4.2 to 13.0. Braking game reliability (draw mean): DL .57, OL .16, WR −.13, DB .18. 0.5 mph = 0.24 yd/s, about half a yard over two seconds.


## 14. v2.1: Addendum C follow-ups (2026-10-11, US Central, Claude Opus 5.5)

Trigger: `writeup/review_round2.md`. Script `scripts/f08_followups.py` (written after Addendum C). Outputs `final_c1_rawmax.csv`, `final_c2_residual_rel.csv`, `final_c3_card.csv`.

**C1 raw all-plays max vs expected 100-play max, partial r with Combine top speed (same 232 players):**

| controls | DL | OL | WR | DB | mean of four: diff [95% CI] |
|---|---|---|---|---|---|
| primary (with pick) | .40 → .47 | .34 → .37 | .43 → .52 | .14 → .47 | +0.13 [0.02, 0.22] |
| no pick | .44 → .43 | .45 → .41 | .49 → .57 | .23 → .43 | +0.06 [−0.04, 0.14] |

Verdict (primary): the fixed sample tracks the Combine better. Sensitivity without pick does not pass; reading: the raw maximum's playing-time component correlates with draft status, which correlates with Combine speed. Descriptive: 63% of players move 5+ places in their group ranking (max move 40).

**C2 sensor residual repeatability** (attempt-level tracked top speed residualised on the official forty, attempt 1 vs 2): DL .66 [.49, .78] n 51; OL .70 [.47, .83] n 47; WR .74 [.53, .88] n 47; DB .70 [.55, .82] n 54. Pre-set reading (r ≥ 0.5): stable information the stopwatch misses that does not show up in games. Caveat noticed after running: both residuals share the official forty's own error, which inflates this r; the stable part is start-vs-top-end split plus official timing error.

**C3 card** (g_val mph from forty + height + weight, median size; 80% LOO range): DL 4.81 → 16.3 [15.3, 17.4], +0.23 per 0.1 s; OL 5.13 → 13.7 [12.7, 14.9], +0.15; WR 4.46 → 19.9 [19.2, 20.5], +0.32; DB 4.48 → 19.4 [18.6, 20.2], +0.32.

**Corrections from review round 2 applied in the v2.1 writeup:** tie CI upper 0.62 (not 0.63; analysis section 13 table rounds 0.6246 up, read it as 0.62); "season" / "rookies" replaced (game data spans the 2023-25 seasons); Figure 5 labels now the plotted curve gains (0.84-1.58); reliability split is odd vs even games; OL +0.30 (pick-adjusted) dropped from the pick-free section; WR turning add-beyond claim dropped; pathway unit added; held-out result leads the stopwatch section with the tie test's power stated; Figure 2 prints 90% CIs.
