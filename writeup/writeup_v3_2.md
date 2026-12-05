# Equal-Snap Speed Shows Who Plays Faster Than His 40

## The question

Kamren Kinchens ran a 4.65 forty in 2024, slow for a safety. Cole Bishop ran 4.45. The Combine's tracking sensor clocked their top speeds 0.07 mph apart. In games, Kinchens played 0.8 to 1.0 mph faster than his 40 predicted in each of his first two seasons; Bishop played 0.7 to 1.1 mph slower. Scouts call this "plays faster than he times". This paper turns it into a number that repeats from one season to the next, and shows the sensor previews part of it.

Playing time gets in the way. A player's fastest game play rises with every snap he gets, so raw speed leaderboards reward starters. I replace the raw maximum with **equal-snap speed**, the expected fastest play in 100 random plays. Three planned comparisons decide whether it helps:

1. **It tracks the Combine better.** Partial r with Combine top speed rises by +0.13 (95% CI 0.02 to 0.22; 232 players).
2. **It forecasts next season better.** Correlation with season-2 speed rises by +0.16 (95% CI 0.07 to 0.24; 136 players).
3. **It makes "faster than timed" repeatable.** The gap from a player's 40 repeats from season 1 to season 2 at partial r +0.42 (95% CI 0.23 to 0.59; 114 players), against +0.20 (95% CI −0.01 to +0.43) on raw maxima.

Of what repeats, about 58% is visible in the 40 and size, 7% more in the sensor, and 35% only in games.

![Figure 1](../figures/fig1_hero_field.png)

*Figure 1. The safety with the slower 40 played faster in both seasons. Left: one in-bounds rookie play each that peaks near the player's equal-snap speed, colored by speed. Right: equal-snap speed against the prediction from the 40, height and weight. I chose this pair by hand to illustrate; Bishop has the lowest sensor reading beyond his 40 of the 31 defensive backs. The tests use every player.*

![Figure 1, animated](../figures/fig1_hero_play.gif)

*The same two plays replayed at real speed from the snap.*

## Data and method

The data cover 510 prospects from the 2023 to 2025 classes, with Combine results and 10 Hz Combine and regular-season tracking. I keep non-nullified scrimmage plays and players with at least 100 such plays, in four groups: defensive line, offensive line, receivers, defensive backs. Speed comes from smoothed coordinates (5-frame mean, 0.2 s difference), from the snap on, capped at 12 yd/s to drop glitches.

For a player with N plays whose per-play top speeds are sorted low to high (v₁ ≤ … ≤ v_N), equal-snap speed is

**E[best of n] = Σₖ vₖ · C(k−1, n−1) / C(N, n),   n = 100.**

It is exact, needs no random draws, and stays on the scale scouts quote (a top speed in mph). n = 100 is the floor every player meets.

Tests use partial correlations within position group, 2,000 player bootstraps, and the mean of the four groups. Each test was written into the analysis plan before it ran (addenda B to G). The sensor checks in addenda F and G followed outside reviewers' exploratory looks, which the plan records.

## Findings

### A raw maximum rewards playing time

![Figure 2](../figures/fig_v3_problem.png)

*Figure 2. A raw game maximum rewards playing time. Left: the median player's expected best play rises 0.8 to 1.6 mph from 100 to 400 plays. Right: 60 defensive backs ranked by fastest play ever and by equal-snap speed.*

The all-plays maximum correlates with log playing time at +0.30 to +0.55 across groups; equal-snap speed correlates at −0.16 to +0.19. Switching measures moves 63% of players five or more places. Jaylon Jones (2,064 plays) falls from 7th to 37th of 60 defensive backs; Kitan Crawford (136 plays) rises from 41st to 8th. Any leaderboard that mixes 136-play reserves with 2,000-play starters needs a fixed play count before it ranks anyone.

### Fixed exposure beats the raw maximum

![Figure 3](../figures/fig_v3_proof.png)

*Figure 3. Equal snaps beat the raw maximum in all three planned comparisons. Gain in correlation from switching measures, by group and on average, with 95% intervals.*

Against Combine top speed, the defensive-back partial r rises from 0.14 to 0.47; the four-group gain is +0.13, or +0.06 (95% CI −0.04 to +0.14) without draft pick in the controls.

For each player's first two seasons with 100+ plays, season-1 equal-snap speed forecasts season 2 at r 0.59 on average; the raw maximum manages 0.43. Point estimates favor equal snaps in every group (defensive line +0.09, offensive line +0.18, receivers +0.12, defensive backs +0.24), though the line intervals include zero. Scored against season 2's raw maximum, which favors the raw measure because starters stay starters, equal snaps still lead by +0.04 (95% CI −0.07 to +0.13).

The finding is fixed exposure, not one formula. In the 114-player sample, a season's 95th-percentile play forecasts as well as equal-snap speed (r 0.63 vs 0.61; equal-snap minus p95 −0.02, 95% CI −0.11 to +0.07). I keep equal-snap speed because it reads as a top speed in mph.

### Playing faster than the 40 repeats

![Figure 4](../figures/fig_v3_repeat.png)

*Figure 4. Playing faster than the 40 predicts repeats after one season on equal snaps, much less on raw maxima. Each dot is a player's gap from his 40-based prediction in his first and second seasons.*

I predict each player's equal-snap speed from his official 40, height and weight, within group and separately for first and second seasons, and keep the gap. The sample is 114 of the 177 players from the 2023 and 2024 classes with an official 40 and 100+ plays; the 2025 class has no second season yet.

The gap repeats at partial r +0.42 (95% CI 0.23 to 0.59): defensive line +0.53, offensive line +0.40, defensive backs +0.47, receivers +0.29 (interval includes zero). On a season's 95th-percentile play it repeats at +0.60 (95% CI 0.44 to 0.74), so teams tracking the gap may prefer that version.

Adding draft pick, sensor top speed, season pair, play counts or role share, one at a time, leaves it between +0.38 and +0.45. Draft position shows no clear sign of pricing it: with the 40 and size fixed, earlier picks played only slightly faster in season 1 (partial r +0.05, 95% CI −0.13 to +0.25).

With leave-one-out predictions, 73% (95% CI 54% to 86%) of the 26 players who beat their 40 by more than 0.5 mph in season 1 beat it again, by +0.56 mph on average. Of 27 who fell 0.5 mph short, 81% (63% to 92%) fell short again (−0.53 mph). Across all 114, the gap keeps its sign 61% of the time. Receivers are the weak spot: 2 of 4 fast receivers repeated. For the other three groups, a gap beyond ±0.5 mph after season 1 is a flag worth carrying into year 2.

### What the Combine sees

![Figure 5](../figures/fig_v3_decompose.png)

*Figure 5. A quarter to a third of repeatable game speed is invisible at the Combine. Shares of the season-to-season covariance in equal-snap speed explained by the 40 and size, added by the sensor, and left to games alone.*

Before the draft, the official 40 sets the speed baseline: each 0.1 s faster goes with +0.26 game mph (95% CI 0.18 to 0.35; 232 players), holding size, class and pick fixed. Splitting what repeats from season 1 to season 2 exactly into parts, the 40, height and weight account for 58% (95% CI 41% to 83%), sensor top speed adds 7% (0% to 22%), and 35% (7% to 49%) shows only in games. Weighting groups by how much they repeat gives 65%, 7% and 28%. Single-group shares are noisy: for offensive linemen and receivers, about a third of bootstrap draws fall outside 0% to 100%.

The sensor's part is real but small. Holding the 40 fixed, each extra mph of sensor top speed goes with +0.57 game mph (95% CI 0.19 to 0.90), about 0.15 game mph (95% CI 0.05 to 0.21) per 0.26 mph of sensor speed beyond the 40. It relates to the season-1 gap at partial r +0.37 (95% CI 0.15 to 0.52), +0.35 (0.12 to 0.52) with the official 10-yard split also held fixed, and to the season-2 gap at +0.20 (0.01 to 0.40). At that size, the expected cut in forecast error is a few hundredths of a mph, below what these samples can detect: held-out error for game speed moves from 0.56 to 0.55 mph (gain 95% CI −0.01 to +0.03) and for season 2 stays at 0.62 mph (−0.03 to +0.03), and on stopwatch ties the sensor picks the faster game player 52% of the time (95% CI 41% to 62%).

| group | median 40 | expected equal-snap speed | 80% range | per 0.1 s faster |
|---|---|---|---|---|
| DL | 4.81 | 16.3 mph | 15.3 to 17.4 | +0.23 mph |
| OL | 5.13 | 13.7 mph | 12.7 to 14.9 | +0.15 mph |
| WR | 4.46 | 19.9 mph | 19.2 to 20.5 | +0.32 mph |
| DB | 4.48 | 19.4 mph | 18.6 to 20.2 | +0.32 mph |

*Expected equal-snap speed from the official 40 at each group's median size, for players who earn 100+ plays. The 80% range comes from leave-one-out errors.*

### Why top speed

![Figure 6](../figures/fig2_transfer_map.png)

*Figure 6. Top speed is the one Combine quality that reliably reaches games. Partial r between each Combine quality and its game counterpart, 90% intervals, 24 tests with Benjamini-Hochberg correction.*

Of six Combine movement qualities, top speed transfers in all four groups. For 12 of the other 20 cells, the 90% interval rules out |r| ≥ 0.30, below top speed's weakest link (0.37); seven are inconclusive, and receiver turning (+0.43) fails two robustness checks. The transfer is about top-end speed: on a season's 90th-percentile play it holds for receivers (+0.48) but fades for linemen and defensive backs. Combine time is best spent on the sprint; the drill qualities do not carry.

## How a team can use it

- **Before the draft:** read the 40 card. Where sensor top speed beats what the 40 implies, nudge the expectation up by about 0.15 game mph per 0.26 mph of extra sensor speed.
- **After season 1:** rank young players by equal-snap speed minus the 40's prediction (95th-percentile speed repeats even more). A gap beyond ±0.5 mph kept its sign for 73% to 81% of players, against 61% overall.
- **On a roster:** compare speed on equal snaps. A 2,000-play starter's career maximum and a 136-play reserve's are not on the same scale.
- **Roles and contracts:** treat a repeated gap as one speed input for second-year roles and extension talks; this paper does not test which role pays.

## What this cannot claim

Equal-snap speed measures how fast a player gets on scrimmage plays, not whether speed wins snaps. I tested one planned pathway per group from a Combine quality to a per-snap outcome (get-off, pressure allowed, receiver separation); all three intervals include zero. The repeat test covers players who earned 100 plays in two straight seasons, with 26 to 32 per group. Opponents are not tracked, and 109 of the 114 players had the same main team in both seasons, so the game-only share mixes the player with his team's scheme and role.

## Appendix

Public notebook with code (Apache-2.0), analysis plan with addenda A to G and deviations: [link]. Data stays on Kaggle under the competition license.

Two public 2027 notebooks shaped this one. Candice Williams's [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) found that speed carries and the cut does not for receivers, and Dariush Afshar's [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) flagged data traps fixed here. This entry adds the equal-snap measure, its next-season tests, the faster-than-timed trait and its split between Combine and games.
