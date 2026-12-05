# Combine Top Speed Carries Into Games; Acceleration, Braking and Cutting Do Not

## The question

At the 2023 Combine the sensors clocked Jordan Addison at 22.7 mph in the 40. In regular-season games, his best sprint in a random 100 plays averages 20.5 mph. Every receiver loses speed on the trip. The question is whether the Combine order survives it, and which sensor numbers carry anything at all.

I matched six tracked movement qualities to the same movement in each rookie's own regular-season game tracking, for defensive linemen, offensive linemen, receivers and defensive backs from the 2023 to 2025 classes, holding height, weight, draft class and draft pick fixed. A Combine number has to show up in a player's own game movement before it can win him a snap, so this is the first link of regular-season performance. I test the second link too.

One quality survives in every group. Each 1 mph of tracked Combine top speed goes with +0.53 mph of top speed in games (95% CI 0.39 to 0.67; 232 players). Acceleration, braking and re-acceleration transfer nowhere. Receiver turning is the one open lead. For three of the four groups the official 40 already carries the top-speed signal; offensive line is the possible exception.

![Figure 1](../figures/fig1_hero.png)

*Figure 1. Left: Addison's speed in his two Combine 40s and in his fastest play of one fixed 100-play sample (20.1 mph); his game value, that sample maximum averaged over 100 samples, is 20.5 mph. He was chosen by a fixed rule as a typical receiver. Right: all 57 receivers, adjusted for size, class and pick: +0.50 game mph per Combine mph (95% CI 0.27 to 0.69).*

## Why a team should care

A scout reading a sensor report has to decide which numbers to weight. Getting it wrong means breaking a tie at the same draft slot with a number that never shows up in games.

The draft pick is the price the league paid for everything it could see. I hold it fixed throughout, so every effect below compares players the league valued alike.

## Data and what the tracking adds

The data covers 510 prospects from the 2023 to 2025 classes, each with Combine results, 10 Hz Combine sensor tracking and 10 Hz game tracking. Game tracking holds only these rookies, so I compare each player's Combine drill with his own regular-season movement.

I kept regular-season, non-nullified plays and players with at least 100 of them: 56 to 60 per group for top speed, 63 to 76 for the drill composites. That leaves 232 of the 510 prospects for top speed, so this says nothing about players who never earned snaps. Tight ends (18 to 21) are too few to test.

Three data checks shaped the method. The tracked 40 matches the official time closely (r = 0.96). The vendor distance column is wrong and the acceleration column is unsigned, so I recomputed speed, acceleration and braking from x and y. And an in-game maximum grows with exposure: more snaps give more chances at a peak, and snaps follow draft pick. After the fix below, game top speed correlates with playing time between −0.17 and +0.13.

## Method

Every game value is the best of a random 100-play sample, averaged over 100 draws. The six qualities are defined the same way on both sides and fixed in a pre-registration before the final run. It followed an exploratory pass that had already seen similar links, including the 90th-percentile version.

| quality | Combine source | game value |
|---|---|---|
| top speed | 40-yard dash | best of 100 plays |
| 40-start acceleration (how hard he accelerates from a standstill) | intercept of the acceleration-speed profile | same profile from game frames |
| multi-drill acceleration | z-scored across drills | best of 100 plays |
| re-acceleration at speed | position drills | best of 100 plays |
| braking | position drills | best of 100 plays |
| turning (cutting) | position drills | best of 100 plays |

For each quality and group I report the partial correlation between Combine and game values, controlling for height, weight, draft class, log pick and an undrafted flag. Intervals come from 2,000 player-level bootstraps. The grid has 24 tests, so I correct with Benjamini-Hochberg and report Bonferroni alongside. I also test what tracking adds beyond the matching official test and NGS scores.

One disclosed change. The first run tied each random draw to a row order that a parallel step shuffles, so reruns drew different samples. Across thirty alternative draws, DL and WR top speed reached p < 0.05 every time and DB in 28; OL did in about half. I sorted before every draw, raised the draws from 5 to 100 before running, and kept the result: OL moved from suggestive (q 0.055) to passing (q 0.040). Reruns are now identical; Monte Carlo error is 0.011 to 0.021.

## Findings

### Top speed transfers in every group

![Figure 2](../figures/fig2_transfer_map.png)

*Figure 2. Top speed is the one tracked quality that shows up again in games: DL +0.47, OL +0.37, WR +0.52, DB +0.47.*

Across the 24 cells, five reach p < 0.05 where about 1.2 would by chance, and all five survive Benjamini-Hochberg. The four top-speed cells all pass; three also pass Bonferroni.

![Figure 3](../figures/fig3_scouting_line.png)

*Figure 3. Game top speed against tracked Combine top speed, by group, adjusted for size, class and pick. The slope is positive in every group.*

For receivers, a Combine 23.6 mph instead of 22.6 goes with about half a mph more in games. For comparison, a 0.1 s faster official 40 goes with +0.26 mph (95% CI 0.18 to 0.35).

### Why I believe it

![Figure 4](../figures/fig4_robustness.png)

*Figure 4. The top-speed link under each check, against the shuffled-player null band (about ±0.27).*

Leaving out one draft class at a time, every group stays positive (lowest +0.24, defensive line). A 200-play floor, dropping draft pick, or a role control moves no estimate by more than 0.07. The placebo, Combine top speed against game braking, is near zero everywhere (−0.02 to +0.19, all intervals spanning zero).

Two checks are weak. Using the game 90th percentile instead of the maximum kills the result for linemen and defensive backs (DL +0.12, OL +0.14, DB −0.04). My reading, not a test: the 90th percentile measures how often a player runs fast, which depends on his job, while the maximum measures how fast he can run. Receivers, whose job is to run, hold under both (+0.48). And the 2025 class alone is too small to judge: defensive linemen flip sign there (−0.38, 13 players).

### Acceleration, braking and cutting do not transfer

The 40-start acceleration ranges from −0.05 to +0.15 across groups. Multi-drill acceleration reaches +0.17 for defensive linemen (p = 0.15) and nothing elsewhere. Re-acceleration and braking are null everywhere.

Part of this is measurement. A drill can carry to Sundays only what it carries from one rep to the next, and braking barely agrees with itself at the Combine (test-retest 0.23 to 0.49). There the null mostly reflects a drill that cannot measure braking reliably; it says little about whether braking matters. That excuse has limits: defensive-line acceleration (reliability 0.70) and re-acceleration (0.85) repeat well and still do not reach games.

Receiver turning is the open lead: +0.43 (95% CI 0.16 to 0.63), passing Bonferroni. I did not predict it, and it falls to +0.17 under the 90th percentile and +0.15 in the 2025 class, so I mark it "use with care."

### What tracking adds beyond the stopwatch

![Figure 5](../figures/fig5_tracking_vs_forty.png)

*Figure 5. Tracked top speed vs the official 40 (sign flipped) against game top speed, same players.*

Tracked top speed and the 40 relate to game top speed almost equally for defensive linemen (+0.47 vs +0.46), receivers (+0.52 vs +0.45) and defensive backs (+0.47 vs +0.42). For offensive linemen the 40 is weaker (+0.27), and the tracked number adds +0.30 (95% CI 0.00 to 0.53) beyond the 40, NGS scores, size, class and pick. The interval touches zero and the result does not survive correction, so it is a lead. My untested guess: a lineman's 40 is dominated by the start, where mass matters most, while the sensor reads the flying segment directly.

## How a team can use it

![Table 1](../figures/fig6_trust_table.png)

*Table 1. Which drill numbers to trust. Each cell gives the transfer and the drill's own test-retest reliability.*

For a scout, the useful output is a reading list. Top speed earns trust in every group, and it is cheap: the 40 already carries nearly all of it for defensive linemen, receivers and defensive backs. For offensive linemen, read tracked top speed alongside the 40. A lineman's game top speed comes from screens and pursuit, so I checked a role control; the link holds (+0.35). Treat drill acceleration, braking and re-acceleration as noise until a more reliable drill exists. Receiver turning is a small bet worth watching for another class.

![Figure 6](../figures/fig7_case_studies.png)

*Figure 6. When tracked top speed and the 40 disagree by more than one standard deviation, game top speed sided with tracking for 46 of 68 players (68%, binomial p = 0.005). This restates the top-speed result; it is not separate evidence.*

Isaiah Bond, undrafted in 2025, ran a 4.39 but reached 24.0 mph on the sensors in both attempts; in games he was faster than his 40 implied. Byron Young (DL, pick 77) was faster than his 4.43 implied, at the Combine and over 2,535 snaps. Cole Bishop (DB, pick 60) went the other way: slower on the sensors than his 4.45 implied, and his games agreed. Will Anderson (DL, pick 3) is the counter-case: slow on the sensors for his 40, and his games sided with the 40. When the two disagree by more than one standard deviation, games side with tracking about two times in three: a fair tiebreaker for late-round and undrafted players, not a veto.

## What this cannot claim

The link I can show stops at movement, the first step of performance. I tested one pre-registered chain per group from Combine quality to game quality to a per-snap result: get-off (DL), pressure allowed (OL), separation (WR). All three indirect effects have intervals that include zero; the receiver chain is closest (+0.10, 95% CI −0.05 to +0.27). So Combine speed becomes game speed, but I cannot show it wins more snaps. Defensive backs could not be tested: the data has no coverage outcome.

Other limits. Selection remains even with pick controlled. Opponents are not tracked. Game braking and turning maxima include contact. Outside the named placebo, 11 of 120 mismatched quality pairs reach p < 0.05 (9.2%, against 5% by chance), mostly linemen's speed spilling into other qualities; matched pairs hit at more than twice that rate (5 of 24).

## Next steps

Teams with full tracking can add the opponent and the ball and test whether Combine top speed changes how often an edge rusher wins the corner. Two more draft classes would show whether receiver turning is a skill or a fluke.

## Appendix

Public notebook with code (Apache-2.0), pre-registration and all deviations: [link]. Data stays on Kaggle under the competition license.

Two public 2027 notebooks shaped this one. Candice Williams's [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) found that speed carries and the cut does not for receivers, and Dariush Afshar's [Combine Tracking Audit](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28) flagged data traps fixed here. This entry adds three position groups, the draft-pick control, exposure-corrected game values, a 24-test correction and a head-to-head with the official 40.
