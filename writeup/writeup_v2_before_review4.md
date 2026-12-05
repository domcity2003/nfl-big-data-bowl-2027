# Combine Top Speed Carries Into Games; Read It From the 40 and Compare Game Speed on Equal Snaps

## The question

At the 2023 Combine the sensors clocked Jordan Addison at 22.7 mph in the 40. In regular-season games, his best sprint in a random 100 plays averages 20.5 mph. A team reading the new sensor numbers needs two answers: does the Combine order survive the drop to game speed, and does the sensor say anything the stopwatch did not?

I matched six tracked movement qualities to the same movement in games for defensive linemen, offensive linemen, receivers and defensive backs (2023 to 2025 draft classes), then tested the sensor against the official 40. In order of importance:

1. **Top speed carries in every group.** Each Combine mph goes with +0.53 mph in games (95% CI 0.39 to 0.67; 232 players), holding size, class and draft pick fixed.
2. **The stopwatch already knew.** Added to the 40, size and class, sensor top speed cuts held-out error only from 0.56 to 0.55 mph (gain 95% CI −0.01 to +0.03). On stopwatch ties it picks the faster game player 52% of the time (95% CI 41% to 62%).
3. **Game speed needs a fixed play count.** A player's maximum rises about 1 mph from 100 to 400 plays, as much as 2 Combine mph would add. A fixed 100-play value tracks the Combine better (+0.13 in partial r, 95% CI 0.02 to 0.22), mostly through defensive backs; without draft pick in the model the gain is not significant.
4. **Most other drill links are ruled out.** For 12 of the other 19 quality-group cells, the data rule out a link as strong as top speed's. Seven are inconclusive. Receiver turning is the one lead.

![Figure 1](../figures/fig1_hero.png)

*Figure 1. Left: Addison's two Combine 40s and his fastest play in one fixed 100-play sample (20.1 mph); averaged over 100 samples, his game value is 20.5 mph. He was chosen by a fixed rule. Right: all 57 receivers, both axes adjusted to average size, class and pick (so Addison sits at 22.2 and 19.6): +0.50 game mph per Combine mph (95% CI 0.27 to 0.69).*

## Why a team should care

Every new sensor number invites a scout to re-sort the board, and every weekly top-speed list mixes speed with snaps. This paper shows where the stopwatch is enough and how to read game speed fairly.

Draft pick is an imperfect proxy for what the league knew. I hold it fixed when estimating transfer and leave it out of the decision tests, which a team must make before the draft.

## Data

The data covers 510 prospects with Combine results and 10 Hz tracking at the Combine and in the 2023 to 2025 regular seasons. I kept non-nullified plays and players with at least 100 of them: 232 for top speed (56 to 60 per group), 63 to 76 per group for drill composites. Players who never earned snaps, and tight ends, are out.

The tracked 40 matches the official time closely (r = 0.96). Vendor distance is wrong and acceleration unsigned, so I recomputed both from x and y.

## Method

A maximum grows with every extra play, so every game value is an expected 100-play maximum: the best play in a random sample of 100, averaged over 100 samples.

| quality | Combine source | game value |
|---|---|---|
| top speed | 40-yard dash peak speed | expected 100-play max |
| 40-start acceleration | intercept of the 40's acceleration-speed profile | same profile in games |
| multi-drill acceleration | peak forward acceleration, z-scored across drills | expected 100-play max |
| re-acceleration at speed | as above, only above 4 yd/s | expected 100-play max |
| braking | peak deceleration in position drills (e.g., WR gauntlet, DB backpedal-and-transition) | expected 100-play max |
| turning | peak sideways acceleration in the same drills | expected 100-play max |

For each quality and group I report the partial correlation (r) between Combine and game values, controlling for height, weight, draft class, log pick and an undrafted flag. Intervals come from 2,000 player bootstraps. I correct the 24 tests with Benjamini-Hochberg and report Bonferroni alongside.

I froze definitions, grid and corrections in an analysis plan before the final run, after an exploratory pass had seen similar links. The decision tests, equivalence rule and play-count test came after two outside reviews and were written down before they ran. A disclosed bug fix is in the notebook; reruns are identical.

## Findings

### Top speed transfers in every group

![Figure 2](../figures/fig2_transfer_map.png)

*Figure 2. Partial r between each Combine quality and the same quality in games, with 90% intervals. Top speed transfers in all four groups. Gray cells rule out a link as strong as top speed's; outlined cells are inconclusive.*

Five of 24 cells pass Benjamini-Hochberg: the four top-speed cells and receiver turning. A receiver who reaches 23.6 mph at the Combine instead of 22.6 runs about 0.5 mph faster in games, or half a yard more over a two-second deep route.

### Why I believe it

![Figure 3](../figures/fig4_robustness.png)

*Figure 3. The top-speed link stays clear of the shuffled-player null band (about ±0.27) under every check except p90.*

Leaving out one draft class at a time, every group stays positive (lowest +0.24, defensive line). A 200-play floor, dropping pick or a role control moves no estimate by more than 0.07. The placebo, Combine top speed against game braking, is near zero (−0.02 to +0.19, all intervals spanning zero).

One check is weak: with the 90th percentile of play maxima, the link holds only for receivers (+0.48, 95% CI 0.24 to 0.67; +0.14 or lower elsewhere).

### The sensor does not beat the stopwatch

![Figure 4](../figures/fig8_stopwatch.png)

*Figure 4. Sensor top speed and the official 40 track game top speed about equally (left). The sensor neither breaks stopwatch ties (middle) nor cuts held-out error (right).*

Sensor top speed edges the 40 in every group (DL +0.47 vs +0.46, OL +0.37 vs +0.27, WR +0.52 vs +0.45, DB +0.47 vs +0.42). So I tested two decisions directly, without draft pick.

Prediction is the stronger test. Leaving one player out at a time, adding sensor top speed to the 40, size and class moves the average error from 0.56 to 0.55 mph. The upper bound, 0.03 mph, caps the gain at about 5% of a typical miss.

The tiebreaker is weaker. Among pairs in the same group and class whose 40s differ by 0.02 s or less, the higher sensor speed picked the faster game player in 143 of 274 (52%, 95% CI 41% to 62%). Pairs within 15 lb, or a 0.03 s tie, give 52% to 53%. The test could detect a hit rate of about 65%, not a smaller edge.

A single sensor reading is precise, and its gap from the 40 repeats between attempts (r 0.66 to 0.74). Part of that repeat is the official time's own error, which both readings share, so it does not prove the sensor sees extra speed. Whatever the gap holds, it improves held-out game speed by at most 0.03 mph.

Offensive line leans positive (58% of ties; held-out rank correlation rises from 0.28 to 0.39 with the sensor), but no OL test passes, so it is a lead.

### Fixing the play count

![Figure 5](../figures/fig9_exposure.png)

*Figure 5. Left: the median player's expected maximum rises 0.8 to 1.6 mph from 100 to 400 plays. Right: Combine top speed tracks the fixed 100-play maximum more closely than the all-plays maximum.*

Every snap is another chance at a peak, so a maximum over all plays rewards playing time (r with log plays +0.30 to +0.55, against −0.16 to +0.19 for the 100-play value). Combine top speed tracks the fixed-sample value better, by +0.13 in partial r (95% CI 0.02 to 0.22). Most of the gain is defensive backs (+0.14 to +0.47), whose single maximum is noisy (one 100-play sample repeats at 0.17 between odd and even games, the 100-sample average at 0.37): averaging also removes freak plays. Without pick in the controls the gain is +0.06 (95% CI −0.04 to +0.14), since a raw maximum partly re-measures draft status.

Swapping the two moves 63% of players five or more places in their group. Among defensive backs (descriptive), Jaylon Jones, with 2,064 plays, falls from 7th to 37th of 60; Kitan Crawford, with 136 plays and a 23.2 mph Combine, rises from 41st to 8th.

### Acceleration, braking and cutting

For 12 of the 19 non-top-speed cells, the 90% interval lies inside ±0.30, below top speed's weakest link (0.37). That includes every receiver cell except turning and braking in three of four groups. I set ±0.30 after seeing top speed, so it is a benchmark. Seven cells are inconclusive; three are defensive line, led by multi-drill acceleration (+0.17, p = 0.15).

Measurement is part of the problem. Braking agrees only weakly across a player's own drills (cross-drill consistency 0.24 to 0.49), and its game value repeats poorly between odd and even games in three groups. Sensor top speed repeats at 0.90 to 0.98 from one 40 attempt to the next.

Receiver turning is the open lead: +0.43 (95% CI 0.16 to 0.63), passing Bonferroni. I did not predict it, and it falls to +0.17 under the 90th percentile and +0.15 in the 2025 class, so I mark it fragile.

## How a team can use it

| group | median 40 | expected game top speed | 80% range | per 0.1 s faster |
|---|---|---|---|---|
| DL | 4.81 | 16.3 mph | 15.3 to 17.4 | +0.23 mph |
| OL | 5.13 | 13.7 mph | 12.7 to 14.9 | +0.15 mph |
| WR | 4.46 | 19.9 mph | 19.2 to 20.5 | +0.32 mph |
| DB | 4.48 | 19.4 mph | 18.6 to 20.2 | +0.32 mph |

*Game speed (expected 100-play maximum) from the official 40, at median size; the range comes from leave-one-out errors.*

- Read game speed off the 40 with this card. Use the sensor to audit a suspect 40, not to re-rank the board.
- Compare game speed on equal play counts; a season or career maximum partly counts snaps.
- Give sensor acceleration, braking and re-acceleration little weight until drills measure them consistently.
- Recheck offensive-line top speed and receiver turning on the 2026 class.

For the league and its tracking vendor, the bottleneck is drill design: on a Spearman-Brown projection, braking needs 4 to 13 times as many comparable drills to reach a consistency of 0.80.

## What this cannot claim

I tested one planned pathway per group from a Combine quality, through the game quality, to a per-snap outcome: get-off (DL) and pressure allowed (OL) through multi-drill acceleration, and separation (WR) through top speed. All three intervals include zero; the receiver pathway is closest (+0.10 SD of separation per SD of Combine top speed, 95% CI −0.05 to +0.27). So I cannot show that Combine speed wins snaps; defensive backs have no coverage outcome to test.

Selection remains even with pick controlled. Opponents are not tracked. Game braking and turning maxima include contact.

## Appendix

Public notebook with code (Apache-2.0), analysis plan, addenda and deviations: [link]. Data stays on Kaggle under the competition license.

Two public 2027 notebooks shaped this one. Candice Williams's [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) found that speed carries and the cut does not for receivers, and Dariush Afshar's [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) flagged data traps fixed here. This entry adds three groups, decision tests against the 40, equivalence bounds and the play-count correction.
