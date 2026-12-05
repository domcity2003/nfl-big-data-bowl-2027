# Combine Top Speed Carries Into Games; Use the 40 and Compare Equal Play Counts

## The question

Combine top speed carries into games, but the sensor adds little measurable information beyond the official 40. Jordan Addison's 22.7 mph at the 2023 Combine becomes 20.5 mph in games over equal play counts. Reading game speed requires separating speed from opportunities to reach it.

I matched six Combine movement qualities to their game counterparts for defensive linemen, offensive linemen, receivers and defensive backs (2023 to 2025 classes). Four findings matter:

1. **Top speed carries in every group.** Each Combine mph goes with +0.53 mph in games (95% CI 0.39 to 0.67; 232 players), holding size, class and draft pick fixed.
2. **The 40 captures most of the measured signal.** Adding sensor top speed cuts held-out error from 0.56 to 0.55 mph (gain 95% CI −0.01 to +0.03; 232 players). On stopwatch ties it picks the faster game player 52% of the time (95% CI 41% to 62%).
3. **Game speed needs a fixed play count.** A maximum rises about 1 mph from 100 to 400 plays. The fixed-count measure tracks the Combine better (+0.13 in partial r, 95% CI 0.02 to 0.22; 232 players), mostly through defensive backs. The gain is inconclusive without draft pick.
4. **Most other links are smaller or unresolved.** Of 20 non-top-speed quality-group cells, 12 rule out a link as strong as top speed's. Seven are inconclusive; receiver turning is a fragile lead.

![Figure 1](../figures/fig1_hero.png)

*Figure 1. Faster Combine receivers tend to run faster in games. Left: Addison's two 40s and the fastest play in one 100-play sample (20.1 mph); his 100-sample average is 20.5 mph. He illustrates the measure. Right: 57 receivers, both axes adjusted to average size, class and pick (Addison: 22.2 and 19.6 mph); slope +0.50 (95% CI 0.27 to 0.69) game mph per Combine mph.*

## Why a team should care

The official 40 supplies a prospect's game-speed baseline. On a roster, compare speed over equal play counts: a career maximum gives a starter more chances than a reserve to look fast.

Draft pick is an imperfect proxy for what the league knew. I control for it in transfer and roster comparisons, where pick is known. Pre-draft decision tests leave it out.

## Data

The supplied data cover 510 prospects from the 2023 to 2025 classes, with Combine results and 10 Hz Combine and regular-season tracking. I kept non-nullified plays and players with at least 100: 232 for top speed (56 to 60 per group), 63 to 76 per group for drill composites. These results describe players who earned that exposure; tight ends are excluded.

The tracked 40 matches the official time closely (r = 0.96). I recomputed distance and signed acceleration from coordinates because vendor distance is unreliable and acceleration is unsigned.

## Method

More plays create more chances for a peak. I estimate game maxima from 100 random plays, averaged over 100 samples. The acceleration-speed profile uses the same samples rather than a maximum.

| quality | Combine source | game value |
|---|---|---|
| top speed | 40-yard dash peak speed | expected 100-play max |
| 40-start acceleration | intercept of the 40's acceleration-speed profile | same profile in games |
| multi-drill acceleration | peak forward acceleration, z-scored across drills | expected 100-play max |
| re-acceleration at speed | as above, only above 4 yd/s | expected 100-play max |
| braking | peak deceleration in position drills (e.g., WR gauntlet, DB backpedal-and-transition) | expected 100-play max |
| turning | peak sideways acceleration in the same drills | expected 100-play max |

For each quality and group I report the partial correlation (r) between Combine and game values, controlling for height, weight, draft class, log pick and an undrafted flag. Intervals come from 2,000 player bootstraps. I correct the 24 tests with Benjamini-Hochberg and report Bonferroni alongside.

I froze definitions and corrections before the final run, after exploration had seen similar links. Decision tests, equivalence bounds and the play-count test were specified after outside reviews but before execution. The notebook discloses a determinism bug fix; reruns match.

## Findings

### Top speed transfers in every group

![Figure 2](../figures/fig2_transfer_map.png)

*Figure 2. Top speed transfers in all four groups. Cells show partial r between each Combine quality and its game counterpart, with 90% intervals. Gray cells fall within the ±0.30 benchmark; outlined cells are inconclusive.*

Five of 24 cells pass Benjamini-Hochberg: four top-speed cells and receiver turning. For receivers, 1 extra Combine mph goes with +0.50 game mph (95% CI 0.27 to 0.69; 57 players). Sustained for two seconds, that difference covers about half a yard; it does not establish extra separation.

### Why I believe it

![Figure 3](../figures/fig4_robustness.png)

*Figure 3. The top-speed association remains positive under exposure and control checks. Points show partial r with 95% intervals; the shaded band is the shuffled-player null, and the leave-one-class-out bar spans three estimates.*

Leaving out one draft class at a time, every group stays positive (lowest +0.24, defensive line). A 200-play floor, dropping pick or controlling role changes no estimate by more than 0.07. The braking placebo ranges from −0.02 to +0.19; every interval includes zero.

With the 90th percentile of play maxima, the link holds only for receivers (+0.48, 95% CI 0.24 to 0.67). In the 2025 class alone, defensive line reverses sign (r = −0.38; 13 players). Transfer across pooled classes is better supported than prediction for a new class.

### The sensor adds no clear predictive gain

![Figure 4](../figures/fig8_stopwatch.png)

*Figure 4. No clear sensor advantage appears in decision tests. Top: correlations with game speed. Bottom left: stopwatch-tie hit rates. Bottom right: held-out error saved. Intervals allow a small predictive gain or tiebreaking edge.*

Sensor correlations exceed those of the 40 slightly in every group. I tested whether that difference improves two pre-draft decisions, without controlling for pick.

Prediction is the stronger test. Leaving one player out at a time, adding sensor top speed to the 40, size and class reduces mean absolute error from 0.56 to 0.55 mph. The gain's 95% interval is −0.01 to +0.03 mph, allowing an improvement of about 5% of baseline error.

The tiebreaker is weaker. Among pairs in the same group and class whose 40s differ by 0.02 s or less, the higher sensor speed picked the faster game player in 143 of 274 pairs from 192 players (52%, 95% CI 41% to 62%). Pairs within 15 lb, or a 0.03 s tie, give 52% to 53%. The test could detect a hit rate of about 65%, not a smaller edge.

The sensor's gap from the 40 repeats between attempts (r 0.66 to 0.74). Both residuals use the same official time, so timing error can inflate their correlation. Repeatability alone cannot establish information beyond the stopwatch.

Offensive line leans positive (58% of ties; held-out rank correlation rises from 0.28 to 0.39 with the sensor), but no OL test passes, so it is a lead.

### Fixing the play count

![Figure 5](../figures/fig9_exposure.png)

*Figure 5. Equal play counts reduce opportunity differences. Left: group median curves rise 0.8 to 1.6 mph from 100 to 400 plays among players with at least 400. Right: the fixed-count measure tracks Combine speed more closely, mainly for defensive backs.*

An all-plays maximum correlates with playing time (r with log plays +0.30 to +0.55, versus −0.16 to +0.19 for the fixed-count value). The mean gain in partial r across four groups is +0.13 (95% CI 0.02 to 0.22), mainly from defensive backs (r rises from +0.14 to +0.47). Averaging also improves their odd/even-game reliability: 0.17 for one 100-play sample, 0.37 for the 100-sample average. This does not measure all-plays maximum reliability.

Without draft pick, the mean gain is +0.06 (95% CI −0.04 to +0.14). Equalizing opportunities is useful, but a stronger Combine association is not established under every specification.

Switching measures moves about 63% of players at least five places within their group. Among defensive backs, Jaylon Jones (2,064 plays) falls from 7th to 37th of 60; Kitan Crawford (136 plays) rises from 41st to 8th. These descriptive ranks illustrate opportunity adjustment, not football value.

### Acceleration, braking and cutting

For 12 of 20 non-top-speed cells, the 90% interval lies inside ±0.30, below top speed's weakest association (0.37). I chose that benchmark after seeing top speed. Seven cells are inconclusive; three are defensive line, including multi-drill acceleration (+0.17, p = 0.15).

Measurement is part of the problem. Braking agrees only weakly across a player's own drills (cross-drill consistency 0.24 to 0.49), and its game value repeats poorly between odd and even games in three groups. Sensor top speed repeats at 0.90 to 0.98 from one 40 attempt to the next.

Receiver turning is the remaining cell: +0.43 (95% CI 0.16 to 0.63; 63 players), passing Bonferroni. It was unpredicted and falls to +0.17 under the 90th percentile and +0.15 in 2025. Recheck it before using it to rank prospects.

## How a team can use it

| group | median 40 | expected game top speed | 80% range | per 0.1 s faster |
|---|---|---|---|---|
| DL | 4.81 | 16.3 mph | 15.3 to 17.4 | +0.23 mph |
| OL | 5.13 | 13.7 mph | 12.7 to 14.9 | +0.15 mph |
| WR | 4.46 | 19.9 mph | 19.2 to 20.5 | +0.32 mph |
| DB | 4.48 | 19.4 mph | 18.6 to 20.2 | +0.32 mph |

*Expected 100-play game maximum from the official 40, at each group's median size (40 times in seconds). The approximate 80% prediction range uses leave-one-out residuals; it is not a confidence interval for the mean.*

- Use the card as a baseline for prospects who earn at least 100 tracked plays. Its wide ranges limit individual rankings.
- Compare roster speed on equal play counts. Check role and play context before interpreting a rank change.
- Give these sensor acceleration and braking measures little weight until comparable drills measure them consistently.
- Recheck offensive-line top speed and receiver turning on the 2026 class.

For tracking vendors, repeated comparable drills are the next measurement test. A Spearman-Brown projection suggests 4 to 13 times as many braking measurements to reach 0.80 consistency, assuming equally reliable repetitions.

## What this cannot claim

I tested one planned pathway per group from a Combine quality, through the game quality, to a per-snap outcome: get-off (DL) and pressure allowed (OL) through multi-drill acceleration, and separation (WR) through top speed. All three intervals include zero; the receiver pathway is closest (+0.10 SD of separation per SD of Combine top speed, 95% CI −0.05 to +0.27). So I cannot show that Combine speed wins snaps; defensive backs have no coverage outcome to test.

Selection remains even with pick controlled. Opponents are not tracked, and game braking and turning maxima include contact. This is a movement baseline, not a player-value model.

## Appendix

Public notebook with code (Apache-2.0), analysis plan, addenda and deviations: [link]. Data stays on Kaggle under the competition license.

Two public 2027 notebooks shaped this one. Candice Williams's [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) found that speed carries and the cut does not for receivers, and Dariush Afshar's [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) flagged data traps fixed here. This entry adds three groups, decision tests against the 40, equivalence bounds and the play-count correction.
