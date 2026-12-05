# Sol 6.1 review — fresh review of the revised entry

2026-10-11, US Central. Reviewer: GPT-6.1 Sol (Codex).

**Verdict: substantially improved, credible as an entry, still below the standard I would expect from an Open Track winner. My rubric assessment rises from 6.85 to 7.65/10.** The revision does real analytical work. It answers the stopwatch question, replaces blanket null claims with bounded estimates, and gives the play-count correction a concrete use. Most headline numbers reproduce independently.

The remaining obstacle is competitive value. The entry makes a persuasive case that one sensor feature contributes little beyond a familiar test. It has a less persuasive case that its alternative game-speed measure changes a football decision for the better. That second question is the best place to invest next.

This is a fresh assessment of the current writeup, not an endorsement of the other review rounds. The first review is preserved as [sol 6.1 review - original.md](<C:/Users/DomBa/DOM/3_Kaggle/nfl-big-data-bowl-2027/writeup/sol 6.1 review - original.md>). I changed no writeup, figure, notebook or analysis source.

## What changed my assessment

| Earlier problem | Current judgment |
|---|---|
| No fair test of added sensor value | Addressed for one defined feature and target: actual leave-one-player-out baseline comparisons now exist. |
| The 68% residual agreement sold as a scouting tiebreaker | Addressed. Replaced with an explicit same-class, same-position pair decision, player resampling, and honest uncertainty. |
| Nonsignificance treated as no transfer | Substantially addressed. The ±0.30 benchmark and inconclusive cells are explicit. Individual versus family-wide certainty still needs care. |
| Draft pick treated as identical league value | Addressed in prose. Prospective tests exclude pick; retrospective associations remain conditional rather than causal. |
| Cross-drill agreement called test-retest | Addressed. Current wording distinguishes cross-drill consistency and attempt repeatability. |
| WR stopwatch comparison used a pooled slope | Addressed. The card's WR slope is approximately +0.32 mph per 0.1 s. |
| No concrete use beyond correlations | Improved. A game-speed card and named rank changes exist. Their utility is not yet validated equally across groups. |
| Unclear exploratory status | Improved. Exploration, subsequent addenda and the bug fix are disclosed. These remain analyses developed after seeing related results. |
| Missing public notebook | Unresolved. A locally executed notebook exists; the writeup still contains `[link]`. |

The criticism that there is no held-out comparison no longer applies. The conclusion that football value is the weakest part still does.

## Winning standard and current score

The [2027 competition overview](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview) weights Football and Data Science at 30% each, Writeup and Visualization at 20% each. Practical use, football complexity and uniqueness matter alongside correctness. These criteria were read in the rendered Kaggle overview during the earlier review on the same date; I reuse that source evidence. A fresh plain-web fetch did not provide a useful replacement for the rendered rules.

| Component | Estimate / 10 | Why |
|---|---:|---|
| Football, 30% | 6.5 | Useful measurement advice and examples. Limited role context, no demonstrated improvement in an actual football evaluation, modest novelty of the main speed finding. |
| Data Science, 30% | 8.0 | Baselines, uncertainty, modest models, disclosed exploration and reproducibility work. Some universal wording exceeds model and population scope. |
| Writeup, 20% | 8.5 | Clear hierarchy, concise methods, concrete units and much better honesty. Long title and categorical sentences weaken it. |
| Visualization, 20% | 8.0 | Five distinct figure jobs and consistent styling. Strong full-size readability; dense details need an actual embed check. |
| Weighted assessment | **7.65** | A credible measurement audit with an unfinished case for a winning contribution. |

These are subjective review scores, not judge predictions, placement probabilities or a calibrated ranking against the current field. A few tenths should not drive the research plan.

The [NFL's historical page](https://operations.nfl.com/programs-initiatives/innovation/big-data-bowl) confirms that the 2026 winner, Lucca Ferraz's *Ghostbusters*, evaluates defender movement using hypothetical defender distributions. I re-opened that NFL source for this review. The earlier direct read of [the winning writeup](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/ghostbusters-back-off-man-im-a-data-scientist) showed a concrete coverage situation, model comparisons and held-out evaluation. My inference is that a winner makes a new football judgment possible and shows why to trust it. It does not follow that every winner needs a complex model.

Your strongest reply is now: “Do not treat extra sensor precision as extra scouting information, and do not compare game maxima accumulated over different opportunities.” That is useful. To win, demonstrate what a team gains by following it.

Acknowledging [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) is good. The earlier review directly inspected its speed/cut claims; this review does not claim to have reproduced them or surveyed every new competitor. Adding three groups extends the analysis, but does not by itself make the familiar speed result novel.

## Independent numerical checks

I wrote [review_checks_round2.py](C:/Users/DomBa/DOM/3_Kaggle/nfl-big-data-bowl-2027/writeup/review_checks_round2.py), using NumPy least squares and curated player tables without importing project regression helpers.

| Check | Independent result | Assessment |
|---|---|---|
| Decision sample | 232 players | Matches. |
| Baseline LOO MAE | 0.563438 mph | Matches 0.56. |
| Baseline plus sensor LOO MAE | 0.553190 mph | Matches 0.55. |
| Pooled paired improvement | 0.010248 mph | Matches 0.01. |
| 10,000 resamples of fixed held-out loss differences, independent seed | 95% interval approximately −0.00994 to +0.03015 mph | Agrees with the rounded interval. Checks the implemented uncertainty method, not every source of uncertainty. |
| Stopwatch pair decision | 143 / 274, 52.19% | Matches; position counts also match. |
| Equivalence labels versus saved intervals | 12 bounded, seven inconclusive, five transfer cells | Label logic matches. All 24 bootstrap intervals were not regenerated. |
| Mean of four fixed-versus-raw correlation differences | +0.130078 | Matches; raw maxima recomputed from per-play parquet with the same ceiling. |
| Forty-based card | Four predictions and slopes match | Arithmetic verified. |
| Jones / Crawford ranks | 7 → 37 / 41 → 8 | Matches, including 2,064 and 136 plays. |
| Saved executed notebook | 25 code cells; no error outputs; “142 of 142 checks pass” present | Local execution evidence, not a fresh rerun or Kaggle certification. |
| Source size | 1,943 whitespace-separated words; five figures and two tables | Within local limits; little margin. Kaggle's count still needs checking. |

No demonstrated arithmetic failure overturns the central findings. Unresolved issues concern interpretation, generalization and use.

## Priority 1: narrow the sensor conclusion and its 0.03 mph bound

Location: finding 2, stopwatch section, Figure 4 and use list.

The tested proposition is specific: adding **mean tracked peak speed from clean 40 attempts** to a **linear forty/size/class model** does not produce a clear pooled MAE improvement for **selected players with at least 100 tracked regular-season plays**. That result is credible.

“Whatever the gap holds, it improves held-out game speed by at most 0.03 mph” exceeds that scope. The 0.03 is one pooled confidence endpoint, not a universal limit on sensor information, other features, model forms or positions. OL's upper endpoint is 0.0743 mph; WR's is 0.0535. Neither establishes useful improvement, but neither is bounded by 0.03.

The bootstrap resamples already-computed LOO loss differences. It does not refit both models in each bootstrap or model future-class uncertainty. LOO fits share nearly all training observations, so this uncertainty calculation is an approximation. Reproducing it verifies the arithmetic, not a hard population ceiling.

**Recommended wording:** “In this linear comparison, tracked 40 peak speed lowers pooled MAE by 0.01 mph; its player-bootstrap interval runs from −0.01 to +0.03.” Use “no clear added benefit” in the figure headline. If the upper endpoint drives a deployment claim, assess uncertainty with model refitting and player separation.

“Use the sensor to audit a suspect 40” is a reasonable proposed use, but no audit policy was tested. There is no validated threshold, error-detection rate or adjudicated timing-error comparison. Label it a possible audit aid.

Do not respond by trying many features until one passes. Narrowing the conclusion preserves the value of the test you actually performed.

## Priority 2: demonstrate that the play-count correction improves evaluation

Location: title, finding 3, Figure 5 and exposure section.

This is the best candidate for the entry's distinctive contribution. It demonstrates a mechanical exposure effect, quantifies changed rankings and supplies a reproducible remedy.

The +0.13 result establishes greater association with Combine speed under specified controls. It does **not** establish that corrected ranks are closer to true football speed, better for roster decisions or predictive of an outcome. Combine speed is a relevant external reference, not ground truth for game usefulness.

The draft correctly states that DBs drive the gain and the no-pick result is inconclusive. Keep both qualifications. The explanation “since a raw maximum partly re-measures draft status” is plausible, not a demonstrated mechanism. Conditioning on a downstream variable such as pick can change relationships for several reasons.

**One reliability comparison still misleads.** The paragraph calls the single maximum noisy, then gives 0.17 for one 100-play sample. The code and CSV show 0.17 is the mean odd/even correlation of sampled 100-play maxima, not reliability of the all-plays maximum in the raw-versus-fixed comparison. The parenthetical names the sampled statistic correctly, but the preceding phrase connects it to another statistic. The earlier round-3 review also made that substitution; do not inherit it.

**Fix:** “Among DBs, one 100-play maximum repeats at r = 0.17 between odd/even game pools; averaging 100 draws raises that to 0.37.” Treat reduced raw-maximum instability as a hypothesis unless raw odd/even maxima are directly measured.

Crawford's rank jump is striking, but his 136-play pool contains far less evidence than Jones's 2,064. Sampling that small pool 100 times does not create independent football observations. The statistic equalizes draw counts, not uncertainty in the play distribution or opportunity mix. Attach uncertainty to the rank example; eighth is not a resolved true ranking.

**Highest-value next test:** estimate raw maximum, expected 100-play maximum and one prespecified simple upper-tail comparator in one game period; assess stability or forecast of a defined speed target in a disjoint period. Match role mix where possible, report the sample lost to splitting, and include uncertainty. A forward game split is stronger than odd/even agreement alone.

Choose the target before comparing methods. A later raw maximum also mixes speed with future exposure; standardize or explicitly model that exposure. Test whether equal-play estimation makes evaluation more stable and useful, rather than selecting whichever statistic best resembles the Combine.

## Priority 3: the card needs an ordinary baseline and a future-class check

Location: “How a team can use it.”

The card is a helpful translation into units. Its value differs substantially by group. I independently compared its LOO MAE with a trivial forecast: the mean game speed of the other players in that position.

| Group | Other-players' mean MAE | Card MAE | Approximate reduction |
|---|---:|---:|---:|
| DL | 1.008 mph | 0.659 mph | 35% |
| OL | 0.696 mph | 0.659 mph | 5% |
| WR | 0.504 mph | 0.431 mph | 15% |
| DB | 0.545 mph | 0.524 mph | 4% |

This is descriptive, not a significance test or proof that another comparator could not do better. It shows why “read game speed off the 40” should not sound equally informative across groups. DL is the clearest calibration use; DB gets little extra average accuracy from the card over a position mean.

The card conditions on earning at least 100 tracked plays. It forecasts analyzed survivors, not every prospect on a draft board. State that in the caption. Its 80% band is an empirical LOO residual range, not guaranteed conditional coverage for a particular forty, size or future class.

The primary LOO comparison includes class dummies and trains on peers in the held-out player's class. That is useful historically. It does not mimic a future draft class with no known game outcomes. The secondary leave-class-out errors are centered using held-out outcomes. That is defensible as a declared relative-ranking diagnostic, not absolute future-speed calibration.

I reproduced the distinction. For 2025 OL, baseline MAE is **0.789 mph before centering and 0.557 after**; with the sensor, **0.716 and 0.480**. This is not an accusation of leakage in model fitting. Centered error answers a different question and cannot certify the absolute-speed card.

**Fix:** report absolute leave-class-out performance for the actual card; label existing rank correlation as relative ranking. Describe 2025 as already-inspected temporal evaluation, not a pristine holdout. A planned recheck on 2026 prospects cannot strengthen this submission unless those data become available; they are absent from the supplied data.

## Priority 4: keep bounded nulls bounded

Location: finding 4, Figure 2, braking section and vendor recommendation.

Equivalence analysis is a major improvement. A disclosed post-exploration ±0.30 benchmark can answer a useful limited question.

The twelve intervals are **individual** 90% intervals, not simultaneous evidence that all twelve cells lie inside the benchmark. BH governs positive association discoveries; it does not automatically correct separate equivalence declarations. Add “individual” or a clear figure note and avoid family-wide certainty for negative labels.

“Top-speed-sized” refers to a threshold below the smallest speed **point estimate**, 0.37. That estimate's interval extends below 0.30. You have bounded other observed correlations against a chosen benchmark, not demonstrated that every bounded true effect is smaller than every true speed effect. “Rules out |r| ≥ 0.30 under these definitions” is more precise.

Low cross-drill consistency can reflect different demands as well as measurement error. Spearman-Brown's projection to 4–13 times as many drills assumes comparable measurement properties; it is not an empirical redesign prescription. “The bottleneck is drill design” sounds settled, while game measurement, role mix and construct mismatch remain alternatives.

**Fix:** “These results motivate testing more comparable repeated drills; the Spearman-Brown projection is illustrative.” A vendor recommendation is stronger with one specific segmented drill and evidence that its repeated measure matches a relevant game action.

## Figures and prose

I inspected all five current PNGs. Figure 4 is much improved: the stacked sensor comparison and two decision panels are legible at full size. I do not repeat the old blanket claim that it is unreadable. Kaggle embedding remains unchecked.

| Figure | Fresh judgment |
|---|---|
| 1, Addison | Effective illustration; honest adjusted-axis caption. Add the route or play task if recoverable. Football context would help more than another explanation of the fitted line. |
| 2, grid | Better labels and interval disclosure. Title says speed is “the one” quality while WR turning also transfers. Say “the only quality that transfers across all four groups.” Distinguish individual bounds from BH decisions. |
| 3, robustness | Honest p90 exception. Caption says the link stays clear of the null band under every other check, yet the DL leave-class-out range reaches about +0.24, within the approximate +0.27 band edge. Several intervals also overlap the band. Say associations remain positive and broadly stable; specify the criterion. |
| 4, stopwatch | Best new scientific comparison. Headline/caption should say no clear added gain in this comparison, rather than universal sensor failure. |
| 5, exposure | Strongest practical visual. Consider group-specific paired-difference uncertainty: point bars make three uncertain gains look comparable to the DB gain. The no-pick caveat is correctly present. |

The title carries three conclusions at once. One shorter candidate is **“What the Combine Adds to Game Speed After Accounting for the 40 and Playing Time.”** Better evidence matters more than another title pass.

Preserve the first-page hierarchy. Cut repetition about the 0.03 upper endpoint and precision; spend those words on population, role context and practical validation.

“Half a yard more over a two-second deep route” is a dimensional illustration, not an observed route advantage. It assumes a sustained speed difference and ignores defender, acceleration and timing. Label it illustrative. The outcome section is otherwise appropriately limited and no longer asserts a necessary causal pathway.

## Where to spend the next effort

**For a sound submission:** qualify universal sensor language, fix the reliability comparison and robustness caption, state the card's survivor population, distinguish individual bounds, attach the public notebook, and inspect Kaggle rendering and word count. These prevent avoidable deductions.

**For a stronger attempt to win:** turn the play-count contribution into one evaluated football workflow. DB comparison is a sensible focus because DBs drive the gain and supply memorable rank changes. The current repeatability of only 0.37 also makes the challenge real. Keep CB/safety and special-teams opportunity distinctions visible.

1. State the use, such as selecting a speed discrepancy for film review rather than evaluating overall player value.
2. Specify disjoint game-period evaluation, target and comparator before running. Acknowledge previous exploration.
3. Compare raw maxima, equal-play estimates and one simple tail summary. Show stability/prediction differences and uncertainty.
4. Show one changed evaluation in football context, plus a case where correction is uncertain or unhelpful.
5. Make one evidence card with metric, sample, interval and review trigger. A sorted leaderboard alone does not establish usefulness.

If role restrictions leave too few DBs, report it and narrow the ambition. DL forty-to-game calibration is another sensible route because its baseline improvement is largest; it needs a sharp explanation of why that top-speed calibration matters to a lineman's job.

Stop when the planned comparison is answered. Do not switch positions or endpoints until a favorable effect appears. A negative result can compete when it changes an important decision with convincing scope. A confident headline cannot supply that value.

## Coverage and limitations

Readiness: **Needs revision for submission; substantially stronger than the original.** Narrative/figure review is complete for the current five figures and two tables. Pipeline verification is partial. No P0 arithmetic failure was established. Changes to the paper remain proposed because the request is for a separate review.

| Artifact category | Observed defects / scoped units | Assessment |
|---|---:|---|
| Usefulness/completeness | 2 / 3 use questions | Card calibration and corrected-ranking utility need further validation; explicit sensor comparison is now present. |
| Analytical clarity | 3 / 4 principal finding families | Sensor-bound scope, exposure interpretation and equivalence scope need qualification. |
| Visual meaning | 3 / 5 figures | Grid headline, robustness caption and universal stopwatch wording. All images inspected; live embedding not verified. |

| Analytical category | Observed defects / scoped units | Assessment |
|---|---:|---|
| Source authority | 0 / 3 source families | Same-day rendered competition evidence reused; NFL winner source refreshed; local inputs inspected. No exhaustive fresh competitor survey. |
| Numerical accuracy | 0 / 6 check families | LOO, ties, card, exposure/ranks, equivalence labels and saved execution checked. Not every interval rerun. |
| Within-chart agreement | 2 / 5 figures | Grid title versus turning cell; robustness caption versus range/band. |
| Source completeness | 1 / 1 public notebook reference | Placeholder remains; locally executed notebook exists. |
| Cross-artifact agreement | 1 / 3 new analysis families | Exposure prose connects sampled-max reliability with raw maximum. Sensor/card arithmetic agrees. |
| Data-quality controls | 0 / 4 scoped areas | Selection, exposure, ceilings and definitions inspected. Raw extraction/joins not reconstructed; zero observed failures does not certify them. |
| Conclusion support | 3 / 4 principal finding families | Universal sensor cap, validated-ranking implication and family-wide null reading exceed exact tests. |

Counts are review units, not an accuracy percentage. Independent calculations used bundled Python and existing project packages. I inspected saved notebook outputs, without a fresh raw-to-notebook run or public Kaggle execution. The 142 checks provide consistency against expected outputs, not independent proof of methodology or future validity. Nothing was uploaded or submitted.

**My decision:** keep this revision. It is a meaningful improvement and a defensible base. Before treating it as the final winning attempt, demonstrate that one proposed evaluation change works beyond the same data and proxy that motivated it.
