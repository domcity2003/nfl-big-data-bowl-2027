# Sol 6.1 review

2026-10-11, US Central. Reviewer: GPT-6.1 Sol (Codex).

**Verdict: revise before submission. The draft contains a credible movement association, but I would not currently back it to win the Open Track.** Its statistical care is stronger than its football contribution. The central finding is familiar, most of it duplicates the official 40, and the proposed scouting advice goes beyond the validation. A better title and another polish pass will not close that gap.

I would preserve this as a defensible fallback entry. For a serious attempt to win, the next investment should establish where sensor information changes a decision beyond an ordinary baseline. If that gain is absent, the honest contribution is a measurement audit with bounded conclusions.

## What the competition actually rewards

I read the current [2027 Kaggle Overview](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview) in a rendered browser on October 11. The rubric is Football 30%, Data Science 30%, Writeup 20%, and Data Visualization 20%. Football explicitly includes practical weekly use, football complexity, and uniqueness. Data Science includes innovative applications alongside correctness. The brief invites a narrow movement aspect, position group, or drill; breadth earns no automatic credit.

There are three Open Track finalist places and three runner-up places. The six finalists across both tracks can compete for the additional Grand Prize at the Combine. Becoming a finalist and winning the presentation are separate hurdles. I cannot estimate a credible probability of either from the current field, and the scores below are my assessment rather than a forecast of judges' scores.

The live rules specify no more than 2,000 words, fewer than 10 figures or tables, explicit Combine-to-regular-season linkage, and an attached public Kaggle notebook. This draft has 1,927 whitespace-separated words and eight analytical items: seven images and one markdown table. That is within the stated limits, though Kaggle's rendered count needs checking. The notebook placeholder remains a completeness blocker.

Movement translation plausibly meets the linkage requirement: the brief explicitly permits drill translation and comparisons across groups. I would not call this entry disqualified because the outcome chain is null. The larger problem is competitive value after that gate is passed.

## What recent winners suggest

The [2026 Grand Prize entry, Ghostbusters](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/ghostbusters-back-off-man-im-a-data-scientist), was directly readable in the browser. It begins with a specific coverage play, compares catch models against a simple baseline on held-out weeks, and evaluates positioning relative to plausible alternative defenders. Its player estimates distinguish persistent player effects from noise. The [NFL confirms its winner status](https://operations.nfl.com/programs-initiatives/innovation/big-data-bowl). My inference: the entry gives a football evaluator a new way to judge a play and a player, with validation attached.

The 2024 winner's [public repository](https://github.com/mpchang/uncovering-missed-tackle-opportunities) defines opportunities that conventional made/missed tackle counts omit. It describes a train/test split and turns the model into identifiable missed opportunities. The [NFL's winner listing](https://operations.nfl.com/gameday/analytics/big-data-bowl/2024-big-data-bowl-winner-and-finalists/) was available through indexed search, although opening that historical URL returned a 404. The repository is the primary source for the methodological comparison.

These examples do not prove that a new metric or animation is mandatory. They suggest a useful standard: can a judge see something football-relevant that their current workflow misses? Here the likely reaction is, “Fast prospects tend to remain fast; the stopwatch already tells me most of that.” The review must address that reaction directly.

There is immediate prior art. I opened [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut), version 7, and read its introductory claims and break-extraction method. It already claims speed translation, absent cut translation, and no Combine forecast of separation. It measures comparable route breaks and also examines in-game cut force against man coverage and weekly use. I did not independently validate its results. It nevertheless narrows the novelty available to this entry. Adding three position groups, exposure standardization, and multiplicity correction is a useful extension; it is not yet a clearly new football decision.

## My rubric assessment

| Component | Current estimate / 10 | Assessment |
|---|---:|---|
| Football, 30% | 5.5 | The use case is understandable, but incremental sensor value and outcome relevance remain unestablished. The tiebreaker is narrower than advertised. |
| Data Science, 30% | 7.0 | Good controls, uncertainty, reproducibility disclosure, and multiplicity handling. Null interpretation, measurement equivalence, selection, and prospective validation need work. |
| Writeup, 20% | 7.5 | Clear structure and concrete units. The headline and recommendations overclaim; several compressed explanations conceal important distinctions. |
| Visualization, 20% | 8.0 | Consistent and readable at full resolution. Too much repetition, limited football context, and some labels imply stronger validation than exists. |
| Weighted assessment | **6.85** | A serious analysis with a plausible submission, but a weak current case for a winning contribution. |

The earlier internal review's 8.5 is too generous for a win-oriented assessment. It credits methodological machinery heavily and treats wording changes as improvements in football value. Disclosure is valuable, but it cannot make a redundant signal actionable. I disagree especially with the premise that the statistical machinery is already at “10 level.”

## The strongest findings survive independent spot checks

I independently recomputed the four top-speed partial correlations and pooled slope from `final_player_qualities.parquet`, using a separate NumPy least-squares calculation rather than importing the analysis helpers. Results match the reported values:

| Group | Players | Partial r |
|---|---:|---:|
| DL | 59 | 0.4688 |
| OL | 56 | 0.3690 |
| WR | 57 | 0.5191 |
| DB | 60 | 0.4701 |

The pooled slope is 0.5281 game mph per Combine mph. Recomputing Benjamini-Hochberg from the rounded summary p-values reproduces the same five passing cells: four top-speed cells and WR turning. Tiny differences in adjusted p-values are consistent with CSV rounding.

This is real evidence of association in the selected sample. Keep it. The 232 observations are players, not millions of independent frames. The paper correctly uses player-level resampling rather than treating frames as independent prospects.

## Prioritized problems and proposed fixes

### 1. The headline converts failure to detect into proof of absence

Location: title, opening, “Acceleration, braking and cutting do not transfer,” and the trust table.

“Do not transfer,” “transfer nowhere,” and “treat … as noise” exceed the tests. For example, OL start acceleration has an interval of approximately −0.10 to +0.41; WR re-acceleration has −0.22 to +0.33. Those intervals allow positive associations large enough to matter. Statistical non-significance does not establish practical equivalence to zero.

The title also says cutting does not transfer while WR turning is a Bonferroni-significant finding. Its sensitivity failures warrant caution, not an unconditional negative headline.

**Fix proposed:** use “Combine Top Speed Tracks Game Speed; Other Movement Signals Remain Uncertain.” Replace negative verdicts with “no reliable evidence under these definitions.” Separate unreliable measurement from a well-measured trait with an inconclusive transfer estimate. To claim negligible transfer, define a smallest useful effect in advance and perform an equivalence analysis with appropriate uncertainty. The present results may be too imprecise to support that claim.

### 2. The entry has not demonstrated that tracking improves a football decision

Location: “Why a team should care,” “What tracking adds,” and “How a team can use it.”

The pooled association answers whether Combine and game speed covary. It does not answer whether sensors improve evaluation beyond the official 40. The add-beyond estimates are uncertain and none of the four top-speed additions passes the reported 24-test correction. Figure 5 gives OL q = 0.39. Its point estimate is a lead, not a deployment result.

A draft tie requires an objective: faster game movement, better pass protection, more separation, or better player value. The paper validates the first association and recommends a decision that implies the last. Those objectives are different.

**Fix proposed:** compare a simple baseline with that same model plus one clearly specified sensor feature. Use player-separated, class-separated evaluation; fit scaling, feature selection, and any shrinkage inside training data. Report paired held-out error differences in football units and their uncertainty. If the objective remains game speed, explicitly restrict the tool to forecasting game speed and selecting clips for further review. Do not call it a validated draft tiebreaker.

### 3. The 68% tiebreaker does not hold across groups and does not measure predictive victory

Location: Figure 6 caption, case-study paragraph, and `f05_usable.py` case pool.

The reported arithmetic is correct: 46 of 68 players have matching residual signs, 67.6%, with a conventional two-sided binomial p = 0.00490. A conventional exact 95% interval is approximately 55.2% to 78.5%. But the group breakdown is materially different:

| Group | Matching signs | Rate |
|---|---:|---:|
| DL | 9 / 20 | 45% |
| OL | 10 / 13 | 77% |
| WR | 11 / 15 | 73% |
| DB | 16 / 20 | 80% |

These small subgroups do not establish differences between positions. They do show why a pooled “two times in three” should not support a generic rule, particularly when a DL is a featured success case.

The calculation fits tracked speed against forty time and class, and game speed against forty time plus the other controls, on the same evaluation players. It counts whether those two residuals have the same sign. It does not compare the errors of two held-out forecasts. Tracking can match the residual sign and still offer no useful improvement in magnitude. The two residualizations also use different controls.

The binomial calculation treats the signs as independent Bernoulli trials with a 50% null. Fitted residuals and subgroup selection make that a simplifying assumption. Its p-value is not a calibrated test of a scouting policy.

**Fix proposed:** rename the result “residual direction agrees in 46 of 68 cases.” Show the subgroup counts and label the figure exploratory. Evaluate an actual tiebreaker using predictions formed without the held-out player, with a training-defined disagreement threshold. Assess it by position and by the intended decision population. Retain the counter-case; it is useful.

### 4. Draft pick is an imperfect adjustment and an unavailable input for some proposed uses

Location: “The draft pick is the price … every effect below compares players the league valued alike.”

Controlling for log pick does not compare players of identical league value. It adjusts a linear model for one proxy. Pick follows the Combine and can be influenced by Combine traits, scouting information, and team needs. Conditioning on it may remove part of a relationship or introduce bias through common causes. This is an observational conditional association, not a clean isolation of sensor information from everything the league knew.

Actual draft pick is also unknown when a team is choosing among prospects before the draft. It can be appropriate for a retrospective question or a post-draft development tool, but not silently used in a prospective pre-draft prediction.

**Fix proposed:** write “adjusted for draft capital, an imperfect proxy for league evaluation.” Distinguish the descriptive model from the deployment model. Show size/class-adjusted and pick-adjusted estimates together. For pre-draft evaluation, use inputs available at decision time and define how a prospect is compared with others.

### 5. Some “same movement” and “test-retest” claims are stronger than the construction

Location: method, reliability paragraph, and Table 1.

The composite Combine measures average standardized peaks across heterogeneous drills. The game measures take maxima across heterogeneous plays. The underlying physics may be shared, but the distributions and opportunities differ. The implementation measures turning through normal acceleration; it is not a direct test of route-cut effectiveness, technique, or change-of-direction skill. Contact and job assignment can drive the game maximum.

For the composites, the documented reliability calculation correlates alphabetically alternating drill sets and applies Spearman-Brown. That is split-half cross-drill consistency, not repeated execution of the same test. Low agreement may reveal different drill demands as well as noise. Conversely, good agreement need not validate the game construct. The table displays Combine reliability while the relevant game measure can be much less reliable: DL multi-drill acceleration has reported game reliability about 0.31 and re-acceleration about 0.32 under the conservative definition.

**Fix proposed:** label repeatability precisely and show both sides where they influence interpretation. Name the actual constructed metric, such as “peak normal acceleration.” A stronger focused study would compare a drill segment with a homologous game segment, aligned to an event and a football role. Do not infer that an athletic quality is useless because this composite fails.

### 6. Sampling standardizes play count, not all exposure or opportunity

Location: data checks, maximum-versus-p90 interpretation, and limits.

Averaging the maximum from 100 sampled plays is sensible for reducing the mechanical advantage of having more plays. It remains an estimate from each player's available play mix. It does not equalize play duration, route depth, special-teams participation, games, injuries, age, or opportunities to open up. A 2023 prospect contributes a longer and potentially more developed career than a 2025 prospect. Class dummies do not necessarily absorb changes in within-class relationships or instrument scale.

The p90 explanation is labeled as a reading, which is good. But p90 of per-play peaks is not literally “how often a player runs fast.” It is an upper quantile of play maxima. Differences can reflect opportunity, noise, or how the phenotype was defined.

**Fix proposed:** describe the primary statistic as an expected 100-play maximum, not pure athletic capacity. Audit the highest contributing plays and their roles. Compare rookie-season-only values, role-restricted values, and reasonable alternative upper-tail summaries without selecting the one that produces the best result. Sensitivity choices must remain visible.

The documented ceilings reject an entire play's metric when its peak exceeds a threshold. That is an understandable spike rule, but it deserves a sensitivity check: removal can change tails differently across traits. I have not established that it biases the result.

### 7. The outcome section tests a limited chain and does not measure winning snaps

Location: opening's “first link,” “What this cannot claim,” and `f04_mediation.py`.

A trait need not first predict the same whole-play maximum to influence football performance. Braking technique could affect a route break or block without predicting the largest braking event in a player's games. The “has to” premise should be removed.

The registered DL and OL chains use acceleration, not the surviving top-speed trait. WR separation is measured at pass release, not directly as snaps earned or player value. Thus the null chains do not establish that Combine top speed has no useful outcome relationship in every group. They also do not validate speed-based scouting advice. With observational confounding, the product of fitted coefficients is not automatically a causal mediation effect.

**Fix proposed:** call these exploratory pathway estimates and state their specific outcomes. Use “these tests did not establish outcome value” instead of “cannot show it wins more snaps.” If investigating outcomes further, choose a defensible football endpoint and baseline before running it. Avoid searching endpoints until one passes. Full opponent tracking would help some questions, but its absence does not prevent every use of the supplied outcome fields.

### 8. A few smaller claims need correction or clearer statistical labeling

The WR paragraph compares a 1 mph Combine difference with +0.26 game mph per 0.1-second faster forty. The +0.26 interval [0.18, 0.35] is the pooled estimate in `final_scouting.csv`. The WR estimate is +0.3168, interval [0.1413, 0.5198]. Use approximately +0.32 [0.14, 0.52], or label the current comparison pooled.

Figure 2 reports 95% bootstrap intervals and BH-adjusted verdicts. Those intervals are not multiplicity-adjusted. DL acceleration's displayed interval excludes zero by a small amount while its parametric p is 0.15 and permutation p about 0.13. Different inference procedures need not agree, but a judge deserves an explanation and a coherent primary decision rule. Removing the interval from prose did not remove the visible disagreement.

The Figure 2 caption's four +0.47/+0.37/+0.52/+0.47 values are partial correlations, not mph slopes. Figure 3's slopes are different. Explicitly label r in the caption.

The “five hits versus 1.2 expected” sentence counts discoveries across correlated traits and positions. It is descriptive, not additional proof. Off-diagonal movement pairs are not all valid nulls; athletic traits can have real cross-quality associations. Call that a specificity check rather than a universal placebo distribution.

The pre-registration followed exploration of similar links. Describe it as an analysis plan frozen after exploration, with deviations. The deterministic sampling fix is sensible; it does not produce untouched confirmatory evidence. The top-speed exemption from the p90 downgrade rule is particularly exposed to criticism because it was justified after observing contrasting results. Preserve the disclosure and avoid presenting the trust labels as an objective decision policy.

## Figures and writing

I visually inspected all seven current analytical images. They use direct labels, uncertainty, and consistent colors well. There is no need to rebuild the visual identity.

| Item | Judgment and recommended change |
|---|---|
| Figure 1, Addison | Good concrete opening. Peaks are understandable; the two time origins differ and the footer correctly limits comparison. Add the play's football context if it supports a use. Being chosen close to the fitted line makes him an illustration, not validation. |
| Figure 2, transfer grid | Effective overview, but dense. Clarify ordinary CIs versus corrected decisions. Replace blanket negative language. |
| Figure 3, scouting lines | Strong units and sensible uncertainty. Substantially repeats Figure 1 and Figure 2. Keep if it becomes the main quantitative result. |
| Figure 4, robustness | Useful and honest about p90 and the small 2025 sample. A leave-class-out range is not an out-of-sample prediction result. Keep that distinction explicit. |
| Figure 5, stopwatch | Strategically the most important figure: it asks what the sensors add. Promote it. Replace with held-out baseline-versus-sensor error differences if those become available. |
| Table 1, trust | Overlaps the transfer grid and overstates deployment readiness. Rename as evidence status and include both measurement reliabilities, or move it to the notebook. |
| Figure 6, disagreement | Potentially memorable but currently overinterpreted. Add group counts, narrower wording, and held-out evaluation before making it the product. |

At normal embedded width, the wide four-panel charts and long subtitles will be harder to read than at full-resolution inspection. Check them in Kaggle before submission. The figure limits are not a target to fill. Five figures with distinct jobs could tell this story better than eight analytical items.

The prose is generally clear. Its weak moments are categorical claims backed by qualified paragraphs later. Change the claims first. Avoid defending the same limitation in several sections; give the limitation beside its finding, with detail in the notebook. The method table needs one named example of a position drill and its corresponding game action. The title should tell the truth even when detached from the rest of the paper.

## The best next route toward a winning entry

**First, test one narrow incremental-information question.** A sensible candidate is whether a tracked late-40 speed feature improves prediction of a clearly defined game-speed phenotype beyond forty time, size, and class. OL is the suggested hypothesis, but the small and fragile incremental result means it should not be declared the winner in advance. WR offers a clearer running task; either choice needs an explicit rationale.

1. Write a short prospective analysis addendum specifying the population, baseline, sensor feature, football task, split, primary metric, and useful gain. Acknowledge what has already been seen.
2. Use 2023–24 for development and 2025 as a transparent temporal evaluation, acknowledging that 2025 associations have already been inspected. Also report leave-class-out prediction errors. Neither should be advertised as a pristine holdout.
3. Compare baseline, sensor-only, and baseline-plus-sensor models. Favor simple regularized models; the available player counts do not support a feature kitchen sink. Report paired MAE or RMSE differences in mph and uncertainty by player.
4. Inspect the game segments behind success and failure. Use one trace or play illustration to show what the feature captures and why a team should care. Do not infer opponents' geometry from absent tracking.
5. If useful gain survives, build a modest prospect evidence card: baseline estimate, sensor update, uncertainty, and the clips or traits to review. Validate what that update accomplishes. A decorative leaderboard is not enough.

**Decision rule:** if the sensor addition does not improve held-out error enough to matter, stop pursuing a predictive tool. Submit the audit as a bounded negative-result contribution, with measurement recommendations. For example, identify which drill/segment measurements should be redesigned and why, using same-drill repeatability and matched game actions. That could be useful to a tracking vendor, but it needs more than “ignore these numbers.”

Do not widen the search to dozens of endpoints, add model complexity for appearance, or invent an overall talent score. Those changes would make the current sample and multiplicity problems worse.

## Minimum revision package if the question stays fixed

- Correct the title, null wording, trust labels, and draft-pick interpretation.
- Correct the WR forty comparison and clarify r versus mph slopes.
- Show the disagreement breakdown and remove its generic draft-policy claim.
- Distinguish cross-drill consistency from test-retest reliability; mention game reliability.
- Bring the stopwatch comparison earlier and state exactly what remains incremental and uncertain.
- Explain the inferential mismatch visible in Figure 2 and the post-exploration status of the analysis plan.
- Cut repeated figures or paragraphs to leave space for the actual football use and limits.
- Replace the notebook placeholder, test the public Kaggle execution, and inspect the rendered writeup before any submission.

That package improves credibility and prevents avoidable deductions. It does not by itself create a winning contribution. The strongest opportunity is to show one useful sensor update that the stopwatch misses, with a fair test and a football example.

## Review coverage and limitations

Assessment: **Needs revision.** Coverage is complete for the requested writeup narrative and seven referenced figures, but partial for pipeline execution and raw-data validation. I preserved the submitted draft and analysis files; this review proposes revisions rather than silently implementing a different paper.

The tables below count scoped review units, not verified passes. “Observed defects” includes demonstrated interpretation or presentation problems; unverified computations are described separately.

| Artifact quality category | Observed defects | Assessment |
|---|---:|---|
| Usefulness and completeness | 2 / 2 | No validated incremental scouting decision; public notebook placeholder remains. |
| Analytical clarity | 4 / 10 sections | Headline/null framing, method equivalence, decision advice, and outcome interpretation need revision. |
| Visual consistency | 2 / 7 figures | Trust-table policy and disagreement headline exceed their evidence. All seven images were inspected; live embedded rendering was not. |

| Analytical category | Observed defects | Assessment |
|---|---:|---|
| Source authority and confidence | 0 / 3 source families | Live current rubric, prior winners, and local evidence distinguished. External competitors' statistical claims were not reproduced. |
| Numerical accuracy | 1 / 4 check families | Four top-speed cells, pooled slope, and disagreement arithmetic checked independently. WR forty comparison uses the wrong scope. Bootstrap intervals were not fully rerun. |
| Within-chart agreement | 0 / 7 figures | No numeric mislabeling established. Different CI and p procedures in Figure 2 require explanation; it is not proven arithmetic failure. |
| Source details | 1 / 1 notebook reference | Public notebook link is missing. No live Kaggle run of this entry was performed. |
| Cross-artifact consistency | 1 / 3 comparison families | WR prose conflicts with WR figure/CSV estimate. Checked speed grid and disagreement numbers agree. |
| Data-quality controls | 0 / 4 scoped areas | Reviewed eligibility, sampling, kinematics, and ceilings from code/docs; did not reconstruct raw joins or prove raw-data correctness. Measurement risks remain. |
| Conclusion support | 4 / 5 claim families | Null verdicts, deployment advice, exact-value draft-pick language, and necessary-pathway framing exceed support. Top-speed association survives spot checks. |

Supporting checks are retained in [review_checks.py](C:/Users/DomBa/DOM/3_Kaggle/nfl-big-data-bowl-2027/writeup/review_checks.py). The project venv points to a missing Python interpreter. I executed the read-only checks with bundled Python 3.12 and the existing venv packages; I did not repair the environment or claim the notebook is reproducible on Kaggle. Recomputing from curated player tables validates downstream numbers, not the upstream extraction. This was a substantive review, not a fresh end-to-end analysis run.
