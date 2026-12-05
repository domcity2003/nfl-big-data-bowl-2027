# Game Speed Beyond the 40 Repeats

## The question

Kamren Kinchens ran a 4.65 forty in 2024, slow for a safety. Cole Bishop ran 4.45. The Combine's tracking sensor clocked their top speeds 0.07 mph apart. In games, Kinchens played 0.8 to 1.0 mph faster than his 40 predicted in each of his first two seasons; Bishop played 0.7 to 1.1 mph slower. Scouts call this "plays faster than he times". I measure that gap, test whether it repeats, and check when a team can use it.

Playing time complicates the comparison. A player's fastest game play rises with every snap he gets, so raw speed leaderboards reward starters. I replace the raw maximum with **equal-snap speed**, the expected fastest play in 100 random plays. I tested it against the raw maximum in three planned comparisons:

1. **It tracks the Combine better.** Partial r with Combine top speed rises by +0.13 (95% CI 0.02 to 0.22; 232 players).
2. **It forecasts next season better.** Correlation with season-2 speed rises by +0.16 (95% CI 0.07 to 0.24; 136 players).
3. **It reveals more persistent gaps.** The gap from a player's 40 repeats from season 1 to season 2 at partial r +0.42 (95% CI 0.23 to 0.59; 114 players), against +0.20 (95% CI −0.01 to +0.43) on raw maxima.

I then checked forecasts and timing. The gap repeats from weeks 1–9 to weeks 10–18 at +0.52 (95% CI 0.40 to 0.64; 151 players). The 95th-percentile play forecasts better than equal-snap speed. Use equal snaps to compare top speeds and the 95th percentile to forecast; both reveal game speed beyond the 40's expectation.

![Figure 1](../figures/fig1_hero_field.png)

*Figure 1. The safety with the slower 40 played faster in both seasons. Top: one rookie play each that peaks near the player's equal-snap speed. Bottom: equal-snap speed against the prediction from the 40, height and weight. I chose this pair by hand; Bishop has the lowest sensor reading beyond his 40 of the 31 defensive backs. The tests use every player.*

![Figure 1, animated](../figures/fig1_hero_play.gif)

*The same two plays replayed at real speed from the snap.*

## Data and method

The data cover 510 prospects from the 2023 to 2025 classes, with Combine results and 10 Hz Combine and regular-season tracking. I keep non-nullified scrimmage plays and players with at least 100 such plays, in four groups: defensive line, offensive line, receivers, defensive backs. Speed comes from smoothed coordinates (5-frame mean, 0.2 s difference), from the snap on, capped at 12 yd/s to drop glitches.

For a player with N plays whose per-play top speeds are sorted low to high (v₁ ≤ … ≤ v_N), equal-snap speed is

**E[best of n] = Σₖ vₖ · C(k−1, n−1) / C(N, n),   n = 100.**

The calculation is exact and reports a top speed in mph, the scale scouts use. Every player in the sample meets the n = 100 floor.

Tests use partial correlations within position group, 2,000 player bootstraps, and the mean of the four groups. Each test was written into the analysis plan before it ran (addenda B to H). Addenda F to H followed outside reviewers' exploratory analyses, as recorded in the plan.

## Findings

### A raw maximum rewards playing time

![Figure 2](../figures/fig_v3_problem.png)

*Figure 2. A raw game maximum rewards playing time. Left: the median player's expected best play rises 0.8 to 1.6 mph from 100 to 400 plays. Right: 60 defensive backs ranked both ways.*

The all-plays maximum correlates with log playing time at +0.30 to +0.55 across groups; equal-snap speed correlates at −0.16 to +0.19. Switching measures moves 63% of players five or more places: Jaylon Jones (2,064 plays) falls from 7th to 37th of 60 defensive backs, and Kitan Crawford (136 plays) rises from 41st to 8th.

### Fixed exposure beats the raw maximum

![Figure 3](../figures/fig_v3_proof.png)

*Figure 3. Equal snaps beat the raw maximum in all three planned comparisons. Gain in correlation, by group and on average, with 95% intervals.*

Against Combine top speed the gain is +0.13, or +0.06 (95% CI −0.04 to +0.14) without draft pick in the controls. Season-1 equal-snap speed forecasts season 2 at r 0.59 on average, compared with 0.43 for the raw maximum.

The strongest simple alternative is the 95th-percentile play. I scored leave-one-player-out forecasts of the season-2 90th-percentile play from the 40 and size plus one season-1 measure (114 players). The target was fixed before this test; as a percentile, it favors a percentile predictor. Mean error is 0.465 mph with the 95th percentile, 0.526 with equal-snap speed and 0.562 with the raw maximum; the 95th percentile's edge over equal snaps is 0.06 mph (95% CI 0.01 to 0.12). Equal-snap speed adds no detectable accuracy over the 40 and size alone (0.01 mph, −0.05 to +0.07). For forecasts, use the 95th percentile; for a top-speed comparison at equal exposure, use equal-snap speed.

### Playing faster than the 40 repeats

![Figure 4](../figures/fig_v3_repeat.png)

*Figure 4. Playing faster than the 40 predicts repeats across seasons and within one. Left: each player's gap from his 40-based prediction in his first two seasons. Right: how strongly the gap repeats on three measures, and how often a ±0.5 mph flag keeps its sign.*

I predict each player's equal-snap speed from his official 40, height and weight, within group and period, and keep the gap. The cross-season sample is 114 players from the 2023 and 2024 classes with 100+ plays in two straight seasons.

The gap repeats at partial r +0.42 (95% CI 0.23 to 0.59), from +0.29 for receivers (interval includes zero) to +0.53 for the defensive line. On the 95th-percentile play it repeats at +0.60 (0.44 to 0.74). Adding pick, sensor top speed, season pair or play counts, one at a time, leaves +0.38 to +0.45.

Most players stayed on the same team: 109 of the 114 had the same main team in both seasons. Holding two role shares from both seasons fixed (alignment, plus pass-play share, route depth or deep-zone coverage) leaves +0.40 (95% CI 0.12 to 0.59). Speed still repeats after accounting for observed role, but scheme remains part of the result.

### After week 9, game speed improves the forecast

I split each season after week 9 and kept each player's first season with 100+ plays in both halves: 151 players, 77% in their rookie season, 69 with fewer than 500 plays that year. Using all weeks 1–9 plays, the gap beyond the 40 and size repeats into weeks 10–18 at +0.52 (95% CI 0.40 to 0.64), also +0.52 (0.36 to 0.67) with role in both halves held fixed.

Adding early-half 95th-percentile speed to the 40 and size cuts held-out late-half forecast error from 0.555 to 0.410 mph: a gain of 0.146 mph (95% CI 0.084 to 0.205; 151 players). Equal-snap speed adds 0.061 mph (0.010 to 0.107). These forecasts target late-half 90th-percentile speed. The tested checkpoint is week 9, not the first 100 plays.

Of 87 players beyond ±0.5 mph after week 9, 77% (67% to 85%) kept the same sign, against 66% overall. Across seasons, 77% of 53 flags held (64% to 87%). Keeping the sign does not mean keeping a 0.5 mph gap.

| player | plays, season 1 and 2 | 40 | season 1: expected vs equal-snap | gap | season 2 gap | flag |
|---|---|---|---|---|---|---|
| Kelee Ringo, DB | 186, 110 | 4.36 | 19.1 vs 21.0 mph | +1.9 | +0.6 | held |
| Austin Booker, DL | 271, 502 | 4.79 | 16.6 vs 18.3 mph | +1.7 | −0.1 | faded |

*Season-1 review card. Chosen by a fixed rule: the largest flagged season-1 gaps that held and that failed. Expected = leave-one-out prediction from the 40 and size. These are full-season examples.*

### What the Combine sees

![Figure 5](../figures/fig_v3_decompose.png)

*Figure 5. A quarter to a third of repeatable game speed is invisible at the Combine. Shares of season-to-season covariance in equal-snap speed.*

Before the draft, each 0.1 s faster in the official 40 goes with +0.26 game mph (95% CI 0.18 to 0.35; 232 players), holding size, class and pick fixed. In an exact decomposition of covariance from season 1 to season 2, the 40, height and weight account for 58% (95% CI 41% to 83%), sensor top speed adds 7% (0% to 22%), and 35% (7% to 49%) shows only in games. Weighting groups by how much they repeat gives 65%, 7% and 28%. These are covariance shares, not shares of talent, and the game-only part includes scheme and role.

The sensor's part is real but small. Holding the 40 fixed, each extra mph of sensor top speed goes with +0.57 game mph (95% CI 0.19 to 0.90). It relates to the season-1 gap at partial r +0.37 (0.15 to 0.52) and to the season-2 gap at +0.20 (0.01 to 0.40). Held-out season-2 error stays at 0.62 mph (gain −0.03 to +0.03). The sensor earns a closer look, not a board adjustment.

| group | median 40 | expected equal-snap speed | 80% range | per 0.1 s faster |
|---|---|---|---|---|
| DL | 4.81 | 16.3 mph | 15.3 to 17.4 | +0.23 mph |
| OL | 5.13 | 13.7 mph | 12.7 to 14.9 | +0.15 mph |
| WR | 4.46 | 19.9 mph | 19.2 to 20.5 | +0.32 mph |
| DB | 4.48 | 19.4 mph | 18.6 to 20.2 | +0.32 mph |

*The full-season 40 card: expected equal-snap speed at each group's median size, for players who earn 100+ plays; 80% range from leave-one-out errors. Midseason comparisons require a weeks 1–9 baseline.*

### Why top speed

![Figure 6](../figures/fig2_transfer_map.png)

*Figure 6. Top speed transfers across all four groups. Partial r with each quality's game counterpart, 90% intervals, Benjamini-Hochberg over 24 tests.*

Only top speed transfers in all four groups. For 12 of the other 20 cells, the 90% interval rules out |r| ≥ 0.30; seven are inconclusive. This supports sprint speed as a game-speed indicator; it does not rank drills' value for other football skills.

## How a team can use it

- **Before the draft:** use the full-season 40 card as context. Where sensor speed beats what the 40 implies, schedule a closer speed review.
- **After week 9:** with 100+ early plays, calculate speed from all weeks 1–9 plays. Subtract a position-specific weeks 1–9 expectation from the 40, height and weight; section 8i computes it. An equal-snap gap beyond ±0.5 mph flags tape review. Use the 95th percentile for forecasts.
- **At the review:** inspect plays near the measured speed and check alignment, assignment and available running space. Decide whether to update the speed expectation. Booker's flag did not hold.
- **On a roster:** compare top speeds on equal snaps. Deployment and contract decisions need evidence of football value.

## What this cannot claim

Three planned pathways to per-snap outcomes (get-off, pressure allowed, separation) all have intervals that include zero. Groups contain 26 to 43 players. The midseason sample requires 100 late-half plays, so it excludes players who later lose exposure. Calibration uses retrospective cohorts; it has not been tested in a prospective deployment. Opponents are not tracked, and scheme and role remain mixed into every gap.

## Appendix

Public notebook with code (Apache-2.0), analysis plan with addenda A to H and deviations: [Game Speed Beyond the 40 Repeats](https://www.kaggle.com/code/dombavuso/game-speed-beyond-the-40-repeats). Data stays on Kaggle under the competition license.

Three public 2027 notebooks shaped this one: Candice Williams's [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) (speed carries, the cut does not), Dariush Afshar's [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) (data traps fixed here), and Amer Alkhalili's [Speed Realization](https://www.kaggle.com/code/ameralkhalili/bdb27-speed-realization) (a similar gap against Combine top speed, with split-half reliability).
