# Tests needed to complete the pre-throw draft

October 17, 2026 · Codex · Proposed work, not completed analysis

This local draft is independent of `writeup/writeup.md` and the submitted Kaggle writeup. Its candidate question is whether Combine acceleration through a route break adds information about pre-throw space creation against coverage.

## Establish feasibility first

1. Audit event alignment across all 18 weeks, field direction, units and available input-window lengths. Do not infer that each input contains the snap or a complete route.
2. Produce a receiver-by-route coverage table. Count usable approaches, breaks and exits, repeated Combine drill attempts, targeted routes and untargeted routes. Report attrition from the available 30 WRs and 5,338 rows at each step.
3. Specify the break detector, smoothing, minimum heading change and measurement windows without looking at sensor/outcome correlations. Check detection on a sampled set of trajectories. Record disagreements and missing windows.
4. Audit nearest-defender switches and missing coverage defenders. Test whether a fixed starting defender gives a materially different description. Restrict any assigned-defender language to independently verified assignments.

If usable route breaks or repeated drill measures are too sparse, stop this candidate before building a more elaborate model. A descriptive spacing study could still be useful, but would need a demonstrated Combine link to replace this competition submission.

## Freeze a narrow specification

Write a dated analysis specification after feasibility, before testing the primary association. Feasibility choices are informed by data availability and should be disclosed as such. This is not a retroactive preregistration of the already completed exploration.

The candidate primary sensor measure is acceleration over a fixed interval after the detected Combine route break. The candidate primary outcome is nearest tracked coverage-defender distance at the exit minus its distance at the approach. Exact windows, matched route families, eligibility thresholds and one practical improvement threshold must be fixed before estimation. Avoid choosing these values to maximize a correlation.

Benchmark against official sprint times, size and draft status. Separate models with and without draft status answer different questions because draft investment partly reflects observed athleticism. Treat route context as a conditional descriptive comparison, not a causal adjustment. Do not automatically control for later target selection, catchability, pressure or QB movement. Resolve charting definitions before using read codes.

## Test reliability and added information

Estimate repeatability across games or season halves, with player counts and uncertainty. Compare the primary sensor measure with the established broad traits; report every attempted comparison. Use player-level evaluation so one receiver's routes cannot enter both sides of an out-of-player test. Fit preprocessing and any tuning within training folds.

Report the change in prediction error in yards with uncertainty that accounts for refitting where feasible. Show sensitivity to individual players, route families and defender switches. Treat secondary associations as an explicitly counted exploratory family. No inspected class or selected result becomes an independent confirmation sample by relabeling it.

## Build visuals only after the measurement works

Use Times New Roman throughout. Start with one synchronized receiver/defender trajectory and distance trace, sharing an explicit clock. Label units outside paths. Include an unsuccessful example and explain any defender switch. A second figure should show receiver-level repeatability; a third should compare excluded-player prediction errors with uncertainty. Use actual estimates only. Do not fill the draft with illustrative correlations or simulated success cases.

The YAC residual result stays a secondary measurement investigation. It needs common-catch comparisons, stability checks and catch/route geometry before a claim about model calibration. Its currently inspected results are exploratory.

## Decision

Advance the draft only if measurement reliability, incremental prediction and film interpretation support the same conclusion. A null result, unstable player ranking or dependence on a handful of prospects is grounds to retain the current submission. More overlapping seasons would help, but their availability and reuse terms still need verification.
