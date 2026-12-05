# Handoff: SIGNAL-C (Gap C, development, not snapshot)

2026-10-10 (US Central), Claude Opus 5.5. Time-boxed cheap version.
Scripts: `scripts/c01_season_tables.py`, `c02_combine_traits.py`, `c03_development.py` (run in that order; `c03_development.py 100` gives the floor-100 sensitivity run).
Derived tables (gitignored): `data/parquet/sigc_season_outcomes`, `sigc_season_movement`, `sigc_play_movement`, `sigc_combine_traits`, `sigc_dev_panel`.
Summary numbers (no raw data): `docs/handoffs/signal_c_results.csv` (floor 50) and `signal_c_results_floor100.csv`. Figure draft: `figures/draft_signal_c.png`.

## The plain answer
**No Combine tracking trait reliably predicts who improves from year 1 to year 2.** I pre-specified 4 traits and tested them on 6 outcomes (24 tests). 4 tests have a 95% CI that excludes 0, against about 1.2 expected by chance. Two of the 4 are really the same signal, because top speed and the 10-40 segment correlate at r = -0.95. None of the 4 holds once the official measures are added to the model. None repeats from year 2 to year 3 in the 2023 class. The outcome samples are tiny: 25-37 players per position outcome. The one trait with a believable direction, faster Combine top speed going with a bigger year-2 DL pressure gain, is matched exactly by the official forty. **Verdict: drop as a lead. At most, use one honest-null sentence or a robustness paragraph inside the lead story.**

## Summary table (floor 50 outcome snaps in both seasons, REG only)
Effect = change in the year-2 level per +1 within-group SD of the trait, holding the year-1 level fixed (both levels empirical-Bayes shrunk). Controls: year-1 level, log pick + undrafted, weight, height, class, plus role share (DL edge, OL tackle) or group dummies (movement outcomes). The CI is a player bootstrap with 2,000 resamples. "Beats baseline" means the LOO-CV R2 of the change goes up AND the CI excludes 0. "Replicates" means the same sign in the 2023 and 2024 classes, fitted separately with lean controls, and the CI excludes 0. "y2->y3" is the 2023 class, year 2 to year 3.

| trait (Combine tracking) | outcome change | effect [95% CI] | n (2023/2024) | beats baseline | beyond official measures | replicates across classes | y2->y3 |
|---|---|---|---|---|---|---|---|
| Top speed (40) | DL pressure rate | +1.2 pp [+0.0, +3.3] | 27 (12/15) | yes (barely; dCV +0.016) | **no**: -0.0 pp [-9.1, +8.4] | same sign; borderline | -0.2 pp (n 11) |
| 10-40 segment (lower = faster) | DL pressure rate | -1.5 pp [-3.9, -0.4] | 27 (12/15) | yes (dCV +0.040) | **no**: [-19.6, +12.6] | same sign; yes | 0.0 (n 11) |
| Rep inconsistency | DL pressure rate | -0.6 pp [-2.3, -0.1] | 31 (15/16) | no (dCV -0.20) | no | same sign; yes | reverses, +1.9 pp |
| Rep inconsistency | WR separation (route-adj) | +0.039 yd [+0.011, +0.085] | 34 (19/15) | yes (dCV +0.036) | **no**: +0.010 [-0.110, +0.094] | same sign; yes | +0.024 (n 14) |
| Top speed (40) | In-game top speed (fixed 50 plays) | +0.047 yd/s [-0.008, +0.107] | 142 (68/74) | no | no | same sign, CI includes 0 | +0.051 |
| Accel p90 (ds/dt) | In-game accel | +0.034 yd/s2 [-0.017, +0.087] | 142 (68/74) | no | no | same sign, CI includes 0 | -0.018 |
| all other 18 trait x outcome cells | DL get-off, OL pressure allowed, WR sep., in-game speed/accel | all CIs include 0 | 25-161 | no | no | mixed | mixed |

For comparison, the official measures run through the same model (not pre-specified; descriptive only):
- **In-game acceleration change:** vertical +0.086 yd/s2 [+0.032, +0.137], n 145, same sign in both classes. NGS athleticism score +0.063 [+0.011, +0.111]. Short shuttle -0.107 [-0.190, -0.018], n 68. Three-cone -0.070 [-0.153, +0.019].
- **DL pressure change:** official forty -1.4 pp [-3.5, -0.3], the same as tracked top speed. NGS athleticism +1.0 pp [+0.2, +1.8].
- **WR separation change:** broad jump +0.065 yd [+0.009, +0.140].
- **DL get-off change:** NGS athleticism -0.023 s [-0.044, -0.001].

None of these official signals carries over from year 2 to year 3 either. The pattern worth passing on: **jump-type explosiveness, which tracking does not measure, lines up with in-game acceleration gains, but the tracked 40's acceleration does not.**

Floor-100 sensitivity: 3 of 24 trait CIs exclude 0 (DL pressure x rep inconsistency, WR separation x rep inconsistency, OL pressure allowed). n drops to 20-29 per position outcome and 113-135 for movement. Same picture, wider intervals.

## What was built (protocol)
1. **Outcomes by season of career** (`career_year = season - draft_year + 1`; REG only; nullified plays dropped):
   - DL get-off: mean `player_get_off` on rushes, where a rush is a dropback with `blitzing == True` (host ruling).
   - DL pressure rate: a missing `time_to_pressure` on a rush counts as no pressure.
   - OL pressure-allowed rate.
   - WR separation at pass forward minus the pooled route mean (route-adjusted; screens excluded).
   - In-game top speed: p95 of per-play post-snap peak `s`.
   - In-game acceleration: p90 of per-play peak **tangential** acceleration, computed from the central difference ds/dt.
2. **Trap checks** (all confirmed):
   - Game `a` is unsigned: 100% of values are >= 0, while ds/dt is negative on 42% of frames. r(a, signed ds/dt) is about 0 and r(a, |ds/dt|) is 0.67-0.72. The script uses ds/dt.
   - Combine `dis` is wrong: the median of `dis` divided by the step computed from x,y is 0.43-0.47, i.e. about half, in all 3 years. Speed `s` times 0.1 s matches the step at r 0.998. `dis` is not used.
   - No duplicate frames.
3. **Exposure** (coordinator note from SIGNAL-B): the movement measures are recomputed from a **fixed random sample of 50 REG plays per player-season, averaged over 5 draws**. Player-seasons with fewer than 50 plays are null and excluded. My quantile-of-per-play-peaks measures were already close to exposure-neutral: r(log plays, measure) within group was -0.13 to +0.14 raw, except TE top speed at +0.39, and stays at -0.19 to +0.26 after the fix. Conclusions did not change; the fixed-sample columns are now the main ones (`*_raw` kept). Season split-half reliability (odd/even plays, 5 groups pooled) is 0.99. Within a group, year-1 to year-2 stability is much lower: in-game accel r = 0.11 (WR) to 0.85 (DL).
4. **Regression to the mean:**
   - The rate outcomes are empirical-Bayes shrunk within outcome x career year: beta-binomial-style variance for rates, pooled within-player variance for means.
   - The question is asked as y2 ~ shrunk y1 + controls + trait, so the trait effect is "who gains more than his year-1 level predicts".
   - RTM is strong for the noisy outcomes. Correlation of shrunk y1 with the change: DL pressure -0.55, OL pressure allowed -0.65, WR separation -0.66, in-game accel -0.59. It is weak for DL get-off (-0.10) and in-game top speed (-0.19). The y2-on-y1 slope ranges from 0.22 (DL pressure) to 0.74 (get-off).
5. **Traits** were pre-specified before any outcome-change test (4 tried, listed in `c02` docstring):
   - **Top speed:** tracked max speed in the 40. Repeatability 0.99.
   - **10-40 segment:** repeatability 0.99. Collinear with top speed (r -0.95).
   - **Accel p90:** tangential ds/dt inside the 40, averaged over attempts. Test-retest r = 0.60, so it is noisy.
   - **Rep inconsistency:** |log ratio| of peak speed between attempt 1 and attempt 2, averaged over the 40 and the group's repeated position drill. **This is not a stable trait:** its forty part and its drill part correlate at r = 0.05 (n 338).
   - All traits are z-scored within the combine position group.
6. **Consistency angle** (rookie year, >= 50 snaps, controlling for mean level and log snaps). Combine rep inconsistency does not predict in-game play-to-play variability:
   - DL get-off SD: -0.0007 s per SD [-0.0086, +0.0034], n 62.
   - WR separation SD: -0.015 yd [-0.062, +0.019], n 59.
   - Since the Combine measure itself does not repeat across drills, this null is expected.

## Sample sizes (honest)
Players with >= 50 outcome snaps in both year 1 and year 2:

| outcome | n | 2023 class | 2024 class | 2023 class, y2 -> y3 |
|---|---|---|---|---|
| DL (get-off, pressure) | 32 | 16 | 16 | 15 |
| OL pressure allowed | 30 | 15 | 15 | 16 |
| WR separation | 37 | 22 | 15 | 17 |
| In-game movement (5 groups pooled) | 166 | 80 | 86 | 79 |

A Combine 40 trait loses about 15% more, because 92 players have no tracked 40.

- Per-class fits have 12-22 players. They use lean controls (y1, pick, trait), so "replicates" is weak evidence either way.
- The beyond-official model (forty, vertical, broad, NGS athleticism with missing flags) cannot be estimated for the OL position outcomes and is badly unstable for DL and WR, where n is about 2x the parameter count. Its CIs are reported. Its LOO-CV gains for the small groups are numerically meaningless (near-singular hat matrix) and should not be quoted.
- What survives the sample size: only the pooled in-game movement analysis (n 142-166) has real power. There, every tracking trait is null, and the 95% CIs rule out effects larger than about 0.3 SD of the year-to-year change.

## Does tracking add beyond the official measures?
**No.**
- Every tracking-trait signal shrinks to about 0 with a wide CI once forty, vertical, broad and NGS athleticism are in the model.
- Where an official measure and a tracking trait describe the same thing (40 speed and DL pressure gain), they give the same answer.
- Where something does show up for development (in-game acceleration gains), it is the official jump and agility measures, plus the NGS athleticism score that is built from them. The tracked acceleration does not show it.

## Open problems
- n is the binding limit. The 2025 class will not have a year 2 inside this data, so there is no holdout for development questions.
- The in-game movement measures are not opponent- or role-adjusted. Year-2 role changes (snap share, alignment, edge vs interior) are only partly controlled (role share comes from all REG snaps, not per season).
- The beyond-official model needs a lower-dimensional official block for the small groups (for example, NGS athleticism alone) to be estimable.
- The bootstrap CIs for the borderline cells move by about 0.0005 between runs (seeded, but sensitive to the run order). Treat "barely excludes 0" as "does not".
- Not done: a mixed model over all seasons with player random slopes (the more elegant version), and route-by-route WR separation.

## Verdict: drop as a lead; optional short section
- It does not work as a lead. It is a null at small n, with no tracking-specific signal.
- It could be one paragraph inside the Gap A/B story: "We also asked whether Combine movement predicts who improves in year 2. With 30-37 players per position outcome and 166 overall for in-game speed and acceleration, no tracking trait predicts improvement beyond the year-1 level and the official tests."
- The by-products other agents can reuse:
  - The confirmed traps: `a` is unsigned, `dis` is about half the true step.
  - The exposure-fixed in-game movement measures in `sigc_season_movement`.
  - The finding that Combine "consistency" is not a repeatable trait.
  - The observation that official jump measures, not tracked 40 acceleration, line up with in-game acceleration growth. This could be a useful contrast row for SIGNAL-B's engine curve.

## Figure draft
`figures/draft_signal_c.png` (derived data only). Left: forest plot of trait effects in SD of year-to-year change, signed so that + means more improvement, by outcome, with the official forty and NGS athleticism shown for reference. Right: in-game top speed, year-1 level vs change, colored by Combine top speed. There is no visible color pattern; the scatter is the null made visible. It is not a hero image.
