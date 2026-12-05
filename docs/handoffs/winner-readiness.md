# What would make this entry a stronger finalist candidate

2026-10-12, US Central. Author: Codex, GPT-6. Starting point: v3.2, “Equal-Snap Speed Shows Who Plays Faster Than His 40.” This is a recommendation handoff, not a new analysis or approval to submit.

## Judgment

The entry has improved enough to justify a focused final push. Its strongest result is that controlling exposure reveals a repeatable gap between timed speed and game speed. The remaining gap is decision value: a team needs to know when the signal becomes usable, what it adds to a simpler measure, and which football decision it supports.

Gemini's 7.4 review targeted v2, before the next-season tests. Claude's later scores rose from 7.62 to 7.95 to 8.23. These are subjective assessments, not estimates of award probability. The executed v3.2 notebook has no error outputs and reports 294 of 294 checks passing. The current draft counts 1,955 whitespace-delimited words, leaving little room for additions.

I would keep the current direction. A new search across drills would spend the remaining effort on discovery when the entry needs validation and a usable decision.

## Evidence worth preserving

| finding | evidence | boundary |
|---|---|---|
| Fixed exposure improves next-season speed association over a raw maximum | Mean gain in r +0.16, 95% CI 0.07 to 0.24; 136 players | Correlation gain does not establish a reduction in forecast error |
| The gap from the 40 repeats | Partial r +0.42, 95% CI 0.23 to 0.59; 114 players | Role and team persistence contribute to the repeat |
| The sensor previews some of the gap | Season-1 partial r +0.37, 95% CI 0.15 to 0.52; 114 players | The season-2 association is weaker; held-out error does not improve clearly |
| Much repeatable speed remains after Combine measures | Game-only share 35%, 95% CI 7% to 49%, averaging groups; covariance-weighted share 28%, 95% CI 12% to 38%; 113 players | These are covariance shares, not percentages of talent or causal contributions |

## 1. Beat the strongest practical comparator

The next evaluation should compare equal-snap speed with p95, not only the raw maximum. Existing results already show p95 forecasts about as well and makes the gap repeat more strongly: r +0.60, 95% CI 0.44 to 0.74, versus +0.42, 95% CI 0.23 to 0.59, on the 114-player sample. That is a serious alternative a team can compute easily.

Use identical players, seasonal windows and controls. Compare a 40-plus-size baseline with models adding each season-1 game measure. Score held-out season-2 speed in mph, alongside rank correlation and a fixed faster/slower flag. Fit every baseline and threshold-dependent calculation using training data only. Report paired player-bootstrap uncertainty and group sample counts.

Choose the primary target before running. Retain a second target such as a fixed percentile so the comparison does not merely reward a measure for predicting its own definition. Disclose that p95's strength is already known.

If equal-snap speed cannot beat p95, the paper should recommend the measure that works best for each task. Equal-snap speed can still earn its place through interpretable mph units and explicit opportunity control. It should not claim unique predictive superiority.

## 2. Establish when a team can act

The biggest untested operational claim is using the signal during a season. The current evidence requires two sufficiently exposed seasons and mainly supports offseason evaluation.

A focused chronological check could close this gap. Fix a season midpoint before looking at results; use only the earlier games to estimate speed and the later games as the target. Start with the existing 100-play floor in each period. Report how many players qualify, when they qualify, and whether the sample still includes reserves. Do not switch to 50 plays to rescue sample size without a separate measurement justification.

Compare equal-snap speed, p95 and the raw maximum on the same players. Keep ±0.5 mph as the existing flag rather than searching for a better cutoff. Baseline models must use information available at the decision date. Cluster uncertainty by player if a player contributes more than one season.

The useful output is a sentence a team can act on: after a stated amount of exposure, a speed gap has a measured chance of persisting into later games. If the sample is too small or the signal fails, retain the offseason use and say so. A weekly dashboard does not create weekly evidence.

## 3. Separate a player signal from a stable job

The writeup now discloses that 109 of 114 players stayed on the same main team. That substantially limits a “hidden athletic trait” interpretation. Five team changers cannot support a persuasive transfer study.

Use the role fields already available. Predefine a compact adjustment for position alignment and the relevant assignment, such as coverage role for defensive backs or route mix for receivers. Test whether the gap persists after accounting for observed role in both periods, preferably on the same chronological sample as priority 2. Show uncertainty and missingness; avoid many small subgroup searches.

The existing one-at-a-time controls are useful checks, but do not isolate player ability. Describe any surviving result as repeatable game speed conditional on observed role. Unmeasured scheme and opponent context remain.

## 4. Show one concrete football decision

Convert the strongest validated result into a small evaluation card. Include exposure, the 40-based expectation, the observed gap, uncertainty, and a context check. Its action should be a review of tape or speed expectations, unless a stronger decision has actually been tested.

Use a transparent rule to select illustrations, and include an example where the flag fails. The Kinchens/Bishop pair is memorable, but hand selection and Bishop's extreme sensor residual must stay disclosed. A representative failure tells a team how to use the tool responsibly.

Remove extension-talk language unless there is evidence connecting the measure to that decision. The three tested outcome pathways are null. Do not reopen a broad search for pressures, separation or coverage wins just to find a positive endpoint. A narrow outcome test is worth adding only if its mechanism, available data and sample size justify it before execution.

## 5. Keep the Combine contribution proportional

The sensor association is useful evidence for the competition's central linkage. The held-out prediction tests still do not justify an automatic pre-draft numerical adjustment as a proven improvement.

Prefer “the sensor flags prospects for a closer speed review” over prescribing a board adjustment. Keep the 7% sensor share and the forecast-error null together. Explain that the 28% to 35% game-only component includes scheme and role, and that covariance shares are sensitive to weighting and estimation.

One sentence should connect the whole paper: the Combine establishes a speed expectation, fixed exposure makes the game comparison fairer, and observed game speed updates that expectation. That is the defensible product.

## 6. Make room for the evidence that changes a decision

Aim for roughly 1,800 to 1,850 words before the Kaggle editor count. Cut repeated rank-mover prose, move detailed decomposition sensitivities to the notebook, and compress the broad six-quality audit. Preserve attribution and the most consequential limits.

Retain the field illustration, a compact validation figure and a decision card. A new operational figure should replace an existing item. Check GIF motion at real speed and equal yard scales, all captions at actual embed width, and figure/table counting in Kaggle.

## Recommended next pass

Write one short addendum covering the comparator and chronological validation before either runs. Record what reviewers have already seen. Share the same sample and feature definitions across both evaluations, report every planned result, and keep model selection inside training folds.

If these tests establish a usable date and a reliable flag against p95, rewrite around that decision. If they do not, finish the current offseason framework with narrower recommendations. Both outcomes are stronger than another round of optimistic framing.

For release, complete the private Kaggle run, replace the public-notebook placeholder, confirm the license name and cover, and verify the editor word count. Publication and submission still require Dominic's explicit instruction.

My highest-value next investment is evidence that a team can recognize the gap early enough to use it, against the best simple comparator. Additional polish can improve the presentation; it cannot supply that missing decision evidence.
