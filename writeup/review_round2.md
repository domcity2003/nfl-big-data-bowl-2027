# Review round 2 (v2 writeup)

2026-10-11, US Central. Reviewer: Claude Opus 5.5 (claude-opus-5-5), acting as a judge panel of NFL team analysts and statisticians.

**Verdict: v2 is a clear improvement in honesty and a small improvement in score (7.05 against Sol's 6.85). It is now a credible, defensible entry. It is not yet a winning one.** The data science gaps Sol named are mostly closed. What remains is a football gap: the paper's main finding is "the stopwatch was already enough", which judges will respect but not reward highly unless the paper gives them a tool they did not have. The best candidate for that tool is already in the paper, under-sold: the snap-count correction for game speed.

Scope: I read writeup.md, all five linked figures (images inspected), Sol's review, writeup_v1.md, rules-summary.md, preregistration.md (incl. Addenda A and B), analysis.md sections 10-13, every `final_*.csv` the writeup quotes, f06_decision.py and f07_exposure.py, and the style guide. I ran read-only Python on the summary CSVs only. I did not run the notebook, did not modify any project file, and read no secrets.

---

## A. Number check

Almost every number matches its source. Mismatches and mislabels:

| # | sentence in writeup.md | problem | correct value / fix |
|---|---|---|---|
| A1 | "52% of 274 pairs (95% CI 41% to 63%)" (finding 2, and again in "The first is a tiebreaker") | `final_tiebreak.csv` hi = 0.6246, which rounds to 62%. analysis.md section 13 also shows 0.63; it is a rounding slip. | 95% CI 41% to 62% |
| A2 | "adds about 1.1 mph to a typical **rookie's season maximum**" (finding 4); Fig 5 caption "a **season maximum** tracks playing time"; Fig 9 "season max, all plays", "rookies with 400+ plays", "all rookies with 100+ plays" | Game data spans three seasons (1,002 games, about 334 per season). A 2023 player contributes up to three seasons (Byron Young has 2,535 REG plays). The raw max is a max over all tracked REG plays, not a season max, and the players are not all rookies. | "a player's all-plays maximum"; "players with 400+ tracked plays (2023-25)" |
| A3 | Fig 9 left-panel labels (+0.7 WR, +1.0 DB, +1.1 DL, +1.5 OL) and writeup caption "rises 0.7 to 1.5 mph" | Labels are the median of per-player gains (`final_exposure_r.csv`), but the plotted lines are the median curves, whose own 100-to-400 rise is WR 0.84, DB 0.99, DL 1.16, OL 1.58 (`final_exposure_curve.csv`). A judge reading the WR line sees +0.84 next to "+0.7". | Either label with the curve gains, or say "median of per-player gains" on the label. Pick one quantity. |
| A4 | "its game value repeats poorly across **halves of a season** in three groups" | Game reliability splits odd vs even games across all seasons, not halves of a season. Values (DL .57, OL .16, WR −.13, DB .18) are right. | "across odd and even games" |
| A5 | "Gray cells in Figure 2 have a 90% interval inside ±0.30" | The number is right (12 cells), but Figure 2 prints the 95% interval in each cell. Four gray cells visibly show a 95% interval crossing ±0.30 while labelled "ruled out": WR a0 [−0.31, +0.35], DB a0 [−0.32, +0.29], OL turning [−0.31, +0.17], DL braking [−0.30, +0.15]. A judge will read that as an error. | Print the 90% interval in non-top-speed cells (from `final_equivalence.csv`), or add a footer line saying the printed interval is 95% and the verdict uses 90%. |
| A6 | "Offensive line gains most: 58% of ties, held-out rank correlation 0.28 to 0.39, and +0.30 beyond the 40 (95% CI 0.00 to 0.53)" | The first two numbers are pick-free (A1, A2). The +0.30 is from the f02 "beyond official" model, which controls for draft pick and NGS scores, inside a section that says "without draft pick". | Label it "(with pick and NGS scores controlled)" or drop it. |
| A7 | "Receiver turning ... adding beyond the 40 and NGS scores" | The add-beyond estimate +0.36 [0.05, 0.61] is nominal (BH q 0.25 within its family). | "adding nominally beyond the 40 and NGS scores (not significant after correction)" |
| A8 | "cross-drill consistency 0.24 to 0.49" | `final_reliability.csv` DB braking is 0.235 at three decimals; v1 printed 0.23. Rounding ambiguity only. | Check the unrounded value; keep whichever it rounds to. |
| A9 | "the receiver pathway is closest (+0.10, 95% CI −0.05 to +0.27)" | Number correct; no unit. It is SD of route-adjusted separation per SD of Combine top speed. | Add the unit (style rule 3). |
| A10 | "it cuts held-out error by 0.01 mph" (finding 2) | Number correct, verb too strong: the 95% CI is −0.01 to +0.03. | "changes held-out error by 0.01 mph (95% CI −0.01 to +0.03)". |

Verified as correct (spot list): +0.53 [0.39, 0.67] n 232; WR +0.50 [0.27, 0.69]; Addison 22.7 / 20.5 / 20.1 mph; dropping pick moves top speed r by at most 0.050; 56-60 and 63-76 per group; 232 of 510; five of 24 pass BH; 0.5 mph = 0.24 yd/s ≈ half a yard over 2 s; WR forty +0.32 [0.14, 0.52]; LOCO min +0.24 DL; floor/no-pick/role max change 0.068 (rounds to 0.07); placebo −0.02 to +0.19; null band about ±0.27; p90 WR +0.48, DL +0.12, OL +0.14, DB −0.04; 2025 DL −0.38 n 13; sensor vs forty DL +0.47/+0.46, WR +0.52/+0.45, DB +0.47/+0.42; 143 of 274; 53% (15 lb) and 52% (0.03 s); Bond 24.03 vs Burden 22.83 (4.41) and K. Williams 22.84 (4.40), game 20.94 vs 20.01 and 21.02; LOO MAE 0.563 → 0.553, +0.010 [−0.009, +0.030]; OL 58% ties, Spearman 0.28 → 0.39; 12 ruled out / 7 inconclusive, list matches; DL multi-drill +0.17 p 0.15; braking ruled out in DL, OL, WR (DB inconclusive); WR turning +0.43 [0.16, 0.63], p90 +0.17, 2025 +0.15; Spearman-Brown 4.2 to 13.0 (correct given the consistency values are already stepped up to two halves); pooled gain +1.07 mph = 2.0 Combine mph at slope 0.53; r raw max vs log plays +0.30 to +0.55, fixed sample −0.16 to +0.19; 11 of 120 (9.2%) vs 5 of 24.

Word count: about 1,925 words excluding image links (1,935 by `wc`). Inside 2,000, but there is almost no room to add text without cuts. Items: 5 figures and 2 markdown tables = 7, under the limit of fewer than 10.

## Code check (f06, f07)

No leakage or bugs that change a quoted number.

- **f06 A1.** Pairs built within group × class, distinct players, ties on sensor dropped. Bootstrap resamples players within strata and rebuilds pairs, which handles the shared-player dependence (this is why the CI is ±11 points, not the ±6 a binomial would give). Game-speed ties count as "wrong"; negligible. Per-group CIs are fine.
- **f06 A2.** Leave-one-player-out OLS with only pre-draft inputs (forty, height, weight, class, sensor). No leakage: the target is the player's own game value, never an input. Leave-one-class-out averages Spearman over three held-out classes, one of which (2025) has 13-16 players, so that secondary metric is noisy; it is quoted only for OL.
- **f06 A3.** Uses the same `design()` (with pick) as f02, so it is consistent with the grid. Failed bootstrap fits are silently skipped and the count is not reported; minor, add a counter.
- **f07.** The exact without-replacement order-statistic formula is correct, and it matches f01's sampler (top-K of uniform ranks = sampling without replacement). The ceiling is applied the same way. The only error is labelling (A2 above: "rookies", "season"). The pooled r (0.09) is confounded by group and is correctly not quoted.
- **A design weakness, not a bug:** A1 counts a pair as a "decision" even when the two sensor speeds differ by a trivial amount (K. Williams 22.837 vs Burden 22.830 mph). Half of all 274 pairs differ by less than 0.27 mph. See D2 for what I checked and what to do about it.

## B. Did v2 resolve Sol's problems?

| Sol # | issue | status | one line |
|---|---|---|---|
| 1 | Nulls stated as absence | **Resolved, with one visible flaw** | Title, "no reliable evidence", A3 equivalence test; but Fig 2's printed 95% CIs contradict four "ruled out" labels (A5), and the ±0.30 bound is post hoc (disclosed). |
| 2 | No decision test beyond the 40 | **Resolved** | A1 and A2 written down before running, pick-free, held out. The answer is negative and the paper says so. The 2025 temporal holdout Sol suggested was not run (acceptable; it is tiny). |
| 3 | 68% tiebreaker overclaimed | **Resolved** | Removed and replaced by the A1 decision test. |
| 4 | Draft pick as "league value" | **Resolved (one slip)** | Called an imperfect proxy, left out of decision tests, ≤0.05 sensitivity given. Slip: OL +0.30 quoted in the pick-free section (A6). |
| 5 | "Same movement", test-retest | **Mostly resolved** | "Cross-drill consistency", "peak sideways acceleration", a named drill example. Game-side reliability is shown only for braking; Fig 2 row still says "Turning (cutting)". |
| 6 | Exposure is play count, not opportunity | **Partly** | "Expected 100-play max" adopted and an exposure curve added. Role, rookie-season-only and ceiling sensitivity not done, and v2 introduces a new mislabel (rookie/season, A2). |
| 7 | Outcome chain framing | **Resolved** | "Exploratory pathway", specific outcomes named, "has to" premise gone. Unit missing (A9). |
| 8 | Smaller claims | **Resolved** | WR +0.32 fixed; Fig 2 footer explains CI vs q; r labelled; "1.2 expected" removed; "specificity check"; "analysis plan frozen after exploration"; trust table and its fragility rule gone. |
| Figures | repetition, trust table, disagreement fig, promote stopwatch, embed width | **Mostly resolved** | Scouting-line fig, trust table and disagreement fig cut; stopwatch promoted to Figure 4. Held-out error difference lives only in a footer; Fig 1 has no football context for the play; four-panel Fig 3 (robustness) is still dense at embed width. |
| Notebook | `[link]` placeholder | **Not resolved** | Still a hard-gate completeness blocker. |

## C. Scores

| component | weight | score /10 | reason |
|---|---:|---:|---|
| Football | 30% | 6.0 | The decision table is honest and usable, and the snap-count point is new practical value. But the headline is a negative result about a trait the 40 already measures, and nothing changes a team's weekly workflow yet. Uniqueness over Candice Williams's notebook is breadth plus rigor, not a new idea. |
| Data science | 30% | 7.5 | Decision tests written down before running, held-out evaluation, equivalence testing, player bootstrap, full disclosure. Loses points for the post hoc ±0.30 bound, an underpowered A1 presented as a headline (see D2), the 90%/95% mismatch, and the rookie/season mislabel. |
| Writeup | 20% | 7.5 | Answer first, ranked findings, plain voice, nearly every estimate has an interval. "Acceleration, braking and cutting" and "The sensor does not beat the stopwatch" are dense; several sentences mix pick-free and pick-adjusted results. |
| Data viz | 20% | 7.5 | Consistent identity and good direct labels. Fig 2 shows a visible contradiction, Fig 5 label/line mismatch, Fig 1's adjusted axes put Addison at 19.6 mph next to a 20.5 mph headline, and Fig 3 is too dense at Kaggle width. |
| **Weighted** | | **7.05** | Sol: 6.85. v2 is +0.2: credibility up, football value about the same. |

My honest read: a 7 is a solid mid-field entry. Open Track finalists in past years read as 8.5+ on Football: a new way to see a play or a player, validated. This entry can reach roughly 7.6-7.9 with the changes below. That makes it competitive for a runner-up place; a finalist place needs the football change in D1 to land well.

## D. Highest-value changes (ranked)

### D1. Make the snap-count correction the football product, and validate it with the Combine (highest value)

**What.** The paper's most usable idea for a team week to week is that any "max speed" number (broadcast leaderboards, internal reports) mixes how fast a player is with how many snaps he got: +1.1 mph from 100 to 400 plays, as much as 2 Combine mph. Right now this is finding 4 of 4. Promote it to a co-headline and add one test that turns it from a curiosity into a validated tool. **Before running anything, add Addendum C:** compare the partial r of Combine top speed with (a) the raw all-plays max and (b) the expected 100-play max, same players, same controls, per group and pooled. Prediction: (b) beats (a), because (a) carries exposure noise. Both values already exist (f07 builds `raw_max` and `e100`; f02 has the controls). One endpoint, one comparison, fixed in advance.

Then show what a team sees: one small panel or table with how many receivers move 5+ places in a ranked list when the raw max is replaced by the fixed-sample max, with one named example (a high-snap starter versus a low-snap rookie with the same 100-play speed). That is descriptive, not a test, and should be labelled so.

**Why judges reward it.** The rubric's first Football question is "usable week to week by teams or the league office". A correction every analytics staff can apply to every game-speed number on Monday is exactly that, and it is the one piece that does not overlap Candice Williams's notebook. The Combine then serves as the external yardstick that proves the correction measures the athlete, which keeps the hard-gate linkage front and centre.

**Risk.** If raw max correlates with the Combine about as well as the fixed sample does, the product claim weakens; report it anyway (the exposure bias remains real as a fairness issue). Words: about 120 extra; pay for it by cutting the p90 paragraph to two sentences and the "What this cannot claim" specificity sentence.

### D2. Lead the "adds little" claim with the tight held-out bound, state A1's power, and explain why the sensor cannot add

**What.** The headline "The stopwatch already knew" rests on two tests of very different strength.
- A2 is strong: the sensor improves held-out error by at most 0.03 mph (upper CI) on a 0.56 mph error, at most about 5%. Lead with that.
- A1 is weak: with a bootstrap SE of about 5.5 points, the test had roughly 80% power only against a true hit rate near 65%. "52% (41% to 62%)" does not rule out a 60% tiebreaker. Say so in one sentence. Otherwise a statistician on the panel will say it for you.
- Explain the mechanism with existing data: the **reliability of the sensor-minus-40 residual** (residualize each attempt's sensor top speed on the official 40 within group, then correlate attempt 1 with attempt 2). If that residual repeats well, the sensor holds real, stable information the stopwatch misses, and that information simply does not reach games: a substantive football finding. If it does not repeat, the sensor is a second reading of the same trait plus noise, which explains A1 and A2 in one sentence. Either answer is honest and closes the loop. One number per group; write it in an addendum before running.

I ran one reviewer check on `final_tiebreak_pairs.csv` (post hoc, do not quote as a test): within stopwatch ties, the sensor gap and the game gap correlate at r = 0.003, and the hit rate does not rise with sensor gap (gap < 0.25 mph: 54% of 132; 0.25-0.5: 49% of 97; 0.5-1.0: 55% of 42). That supports the "same trait" reading and means the A1 null is not just an artifact of trivial gaps. It also means the Bond example illustrates the rule failing as often as working.

**Why judges reward it.** It turns a null into an explained null, which is what the data-science judges credit, and it protects the headline from the obvious power objection.

**Risk.** Low. One new number per group, pre-specified. If the residual reliability is high, the story becomes "the sensor sees something real that games do not use", which is more interesting, not less.

### D3. Fix the three figure problems a judge will see in five seconds

- **Fig 2 (transfer map).** Print the 90% interval in non-top-speed cells, or footnote the 95%/90% split (A5). Rename the row "Turning (peak sideways accel.)". At Kaggle embed width (about 700-800 px) the cell sub-text (interval, n, verdict) will be about 7 px tall; drop "n" from the cells and put the n range in the footer.
- **Fig 5 (exposure, fig9).** Make the curve labels match the lines (A3). Replace "season max, all plays" with "max over all plays", and "rookies" with "players". WR and DB lines nearly overlap and their labels crowd; nudge the DB label below its line. If D1 is adopted, replace the right panel with the D1 comparison (Combine r with raw max vs fixed-sample max): that is the stronger use of the space than the exposure r, which can go in a sentence.
- **Fig 1 (hero).** The right panel's "adjusted" axes place Addison at about 22.2 Combine and 19.6 game mph, next to a left panel that says 22.7 and 20.5. Either plot raw mph with the partial-regression line, or add "(residual + group mean)" to both axis labels. Add one line of football context for the play (route, down) if it is a deep route; otherwise leave it.
- **Fig 3 (robustness, fig4).** Four panels × eight rows does not read at embed width. Keep it, but cut "2025 class alone" (it is described in text and is "too small to judge" by the paper's own words) and shorten the title to "The top-speed link survives every check except p90".
- **Fig 4 (stopwatch, fig8).** The right panel spends 80-100% of its x-axis on nothing; set the axis to 20-90. Promote the held-out result from the footer into the panel (a single row "held-out error change: +0.01 mph, CI −0.01 to +0.03"), since it is the stronger evidence (D2).

**Risk.** None; it is 20% of the score and the fixes are mechanical.

### D4. Correct the wording and number slips in section A

A1-A10 above, in one pass. The rookie/season mislabel (A2) and the pick-adjusted +0.30 in the pick-free section (A6) are the two a careful judge would catch and mark as a correctness error. Also: the paragraph "The second is prediction..." packs four results of different status into three sentences; split it into "pooled: no gain" and "OL: the only group that leans positive, all nominal".

**Risk.** None.

### D5. Give the negative result a concrete team use

**What.** Today's use table says "use the official 40". Make that actionable in two ways that use only fitted models:
1. **A conversion card** from the B0 model (40 + size + class, no pick, no sensor): expected game top speed per group at three 40 times, with an 80% prediction interval in mph. A scout can read it on draft weekend; it is the honest version of the "scouting line" figure that was cut.
2. **Sensor as an audit of the 40.** The tracked 40 matches the official time at r = 0.96; the sensor's practical job is flagging a 40 that disagrees with itself (start glitch, hand-time). Say this in one sentence in the use table instead of "a second reading of the same trait".

**Why.** "Usable week to week" and "actionable" are explicit in the brief; a negative finding scores better when it tells the reader what to do instead.

**Risk.** The card is in-sample per group with n 56-60; label it as such and use the LOO error as the interval width.

### D6. Ship-blockers (not score gains, but zero if missed)

Replace the notebook `[link]`, run the public notebook on Kaggle end to end, and inspect the rendered writeup at Kaggle width before submission. Re-count words in Kaggle's editor (D1 adds about 120 words to a 1,925-word draft, so the cuts named in D1 are required).

### Things I would not do

- Do not expand WR turning. It is the only non-speed signal, but it fails p90 and 2025, and the paper already treats it correctly as a lead. Featuring it would read as cherry-picking.
- Do not add outcome endpoints (coverage, YAC, pressure variants) to find a passing chain. Sol's warning holds.
- Do not re-tune the A1 tie threshold or report the 0.5 mph-gap subgroup (56%); it was looked at post hoc and adds nothing (see D2).

### Claims still louder than the evidence

- "The stopwatch already knew" (finding 2) is supported by A2's tight bound, not by the 52%. Lead with A2 (D2).
- "Most other links are ruled out" uses a bound chosen after seeing top speed; the body discloses this, but the bullet does not. Add "a top-speed-sized link" to the bullet itself: "For 12 of 19 other cells the data rule out a link as strong as top speed's" (already close; keep the qualifier visible).
- "it cuts held-out error" (A10).
- "adding beyond the 40 and NGS scores" for WR turning (A7).
- "This applies to any game-speed number a team reads" (snap-count section): true for maxima; not shown for averages or percentiles. Say "any game-speed maximum".

### Confusing paragraphs

- "Acceleration, braking and cutting", first paragraph: four numbers, two thresholds (±0.30 and 0.37) and a disclosure in four sentences. Lead with "12 of 19 rule out a top-speed-sized link; 7 are inconclusive", then the bound and its post hoc status.
- "The sensor does not beat the stopwatch", last paragraph (see D4).
- Method: "The last finding shows why the sample size must be fixed" points forward to finding 4; one sentence of the reason (more plays, higher max) would save the reader a jump.

## E. Rules and style

**Competition rules.**
- Word limit: OK (about 1,925). Figures and tables: 7, OK.
- **Public notebook link missing: hard-gate failure if submitted as is.**
- Code licence Apache-2.0 is OSI-approved and allows commercial use: OK.
- Data: no raw data in the writeup. `final_tiebreak_pairs.csv` holds player names with derived speeds; fine as a derived output, but keep it out of any public dataset and do not attach raw tracking rows in the notebook output.
- Linkage gate (Combine tracking to regular-season performance): met via movement transfer; D1 strengthens it.

**Style guide.**
- No banned words, no "we/our", no em dashes, no rhetorical questions: clean.
- Rule 3 (unit + interval): missing unit on the pathway estimate (A9); no intervals on the p90 values (+0.48, +0.12, +0.14, −0.04) or the 2025 DL value (−0.38, n 13). The 2025 one is fine as "too small to judge"; the p90 WR +0.48 deserves its interval [0.24, 0.67].
- Rule 11 (claims no louder than evidence): A7, A10, the "stopwatch already knew" bullet.
- "Named players only in the case-study section, with a caution line": Isaiah Bond appears in the findings without a caution line (Addison in the hook is defensible). Add "one pair is an illustration, not evidence" or move Bond to the figure.
- Rule 12 (end sections on a use): "Why I believe it" and "Acceleration, braking and cutting" end on caveats rather than a use; low priority.
