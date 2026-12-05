# Writeup review, round 6 (v3.1, "Equal-Snap Speed Shows Who Plays Faster Than His 40")

2026-10-11, US Central. Reviewer: Claude Opus 5.5 subagent, round 6. Role: harsh independent judge panel (an NFL front-office analytics director and a tracking-vendor data scientist), Open Track rubric. Scope: `writeup/writeup.md` (v3.1), all six referenced images (the GIF checked at its middle and last frames), `review_round5.md`, `docs/preregistration.md` (deviations, Addenda D to F), `docs/rules-summary.md`, `docs/prior-art.md`, `docs/style/style-guide.md`, the 15 result CSVs listed in the brief, and scripts f09 to f11 and v10 to v14. I ran read-only exploratory checks in the session scratchpad (`r6_checks.py`, 1,000 bootstraps, seed 6). They wrote nothing to the project and copied no data out of `data/`. I did not touch `data/notebook_work` or the notebook files.

## Verdict

v3.1 fixes almost everything round 5 asked for. The sensor now answers the host's question with a qualified yes (F1). The strawman comparator is acknowledged (F4). The confound checks fit in one sentence. The v2 audit figures are gone, and a GIF has been added. Every number I checked matches its CSV except one figure footer.

What remains is mostly about claims, not arithmetic:
1. One sentence claims more than the test shows: "the draft did not price it".
2. One recommendation was never tested: the deep-safety role bullet.
3. One line is wrong as written: "that spread is a trait, not noise".
4. A sharp quant will say E1 is largely implied by D1. Game speed repeats at r 0.47 to 0.80, and the 40 explains only 20% to 67% of it, so the residual has to repeat. The paper has the material to turn this from a weakness into its strongest exhibit: a variance split of repeatable game speed into what the 40 sees, what the sensor adds, and what shows only in games.

Score: **7.95 / 10** (round 5: 7.62). Strong runner-up range, at the edge of finalist range. Fixes 1 to 3 below are what separate it from the finalists.

## 1. Number check (writeup vs CSVs)

**Mismatches**

| # | where | text | source | correct |
|---|---|---|---|---|
| 1 | Figure 4 footer | "With role, pick, sensor or play-count controls: +0.39 to +0.45" | final_sensor_checks.csv, F3 E1 + sensor MEAN4 0.3848 | **+0.38 to +0.45** (the body text says +0.38, so text and figure disagree). The footer also leaves out the season-pair control (0.40) that the text lists. |

**Wording that misattributes a number (the value itself is right)**
- "Before the draft, the official 40 sets the speed baseline. Each Combine mph goes with +0.53 game mph (95% CI 0.39 to 0.67; 232 players)". The 0.53 is the slope on **tracked sensor** top speed (final_scouting.csv, POOLED 0.5281, 0.3871 to 0.6658), not on the 40. Placed straight after a sentence about the 40, it reads as the 40's slope. Write "Each mph of sensor top speed goes with...".
- "A season's 95th-percentile play forecasts as well (r 0.63 vs 0.61...)". These come from the 114-player E sample (F4). The sentence just before it gives 0.59 on 136 players, so equal-snap speed shows as 0.59 and then 0.61 two sentences apart. Add "(114 players with an official 40)".

**Verified exactly at the stated rounding.** Test 1 +0.13 (0.02 to 0.22; 232). Test 2 +0.16 (0.07 to 0.24; 136). Test 3 +0.42 (0.23 to 0.59; 114) and raw +0.20 (−0.01 to +0.43). Sensor partial r +0.37 (0.15 to 0.52). Exposure r +0.30 to +0.55 vs −0.16 to +0.19. 63% moved five or more places. Jones 7→37 with 2,064 plays and Crawford 41→8 with 136 plays (play counts checked in final_player_qualities). Fig 2 gains of 0.8 to 1.6 mph (final_exposure_curve at n = 400: WR 0.84, DB 0.99, DL 1.16, OL 1.58). DB raw 0.14 → 0.47. No-pick +0.06 (−0.04 to +0.14). D1 group-mean r 0.59 vs 0.43; groups +0.09, +0.18, +0.12, +0.24; DL and OL intervals include zero. Raw-target +0.04 (−0.07 to +0.13). p95 r 0.63 vs 0.61, difference CI −0.11 to +0.07. 114 of 177 (I recounted 177). E1 groups +0.53, +0.40, +0.29, +0.47. p95 E1 +0.60 (0.44 to 0.74). Confound range +0.38 to +0.45. DB high-safety 0.45 and deep-zone 0.46. LOO 73% of 26 at +0.56 mph and 81% of 27 at −0.53 mph. WR 2 of 4. F5 +0.24 (0.09 to 0.36). F1 season 2 +0.20 (0.01 to 0.40). Held-out MAE 0.56 → 0.55, CI −0.01 to +0.03. Season-2 MAE 0.62. Ties 143 of 274, 52% (41% to 62%). All 16 card-table values and the 1.6 mph span. Equivalence counts 12 and 7. Weakest top-speed link 0.37. Braking 0.24 to 0.49 vs 0.95 to 0.99, now on the same footing. p90 WR +0.48. Hero: 4.65 vs 4.45 s; sensor 21.89 vs 21.96 mph (0.07 apart); Kinchens +0.96/+0.80, Bishop −1.11/−0.68. Bootstraps 2,000 (NB in f00). 510 prospects.

**Limits.** About 1,670 to 1,730 words depending on how image and link syntax is counted, under the 2,000 limit. Six images and one table make seven visuals, under the limit of fewer than 10. I found no em dashes and no banned words. "Robustness checks" is the allowed named-check use.

## 2. Did the round-5 fixes land?

| round-5 fix | status | note |
|---|---|---|
| 1. Addendum F: sensor previews the gap; reframe the pre-draft section; sensor speeds in Fig 1 | **Landed** | F1 is reported with CIs and F2's null is stated honestly. Fig 1 titles now carry 21.9 and 22.0 mph. "Followed an outside reviewer's exploratory look" is disclosed. |
| 2. Replace the strawman (p95) | **Landed in text, not in Fig 3** | "The formula matters less than the fixed exposure" matches the reading F4 fixed in advance. However, p95 also **beats** equal-snap speed on the flagship trait test (0.60 vs 0.42). The paper reports this in one clause and does not deal with it (see S2). |
| 3. Confound checks in one sentence; coverage assignment replaces the stated limit | **Landed** | Then extended one step too far: "so the draft did not price it" (see S1). |
| 4. Cut the v2 audit; name decisions; WR caveat | **Landed** | The stopwatch and robustness figures are gone and "Why top speed" is short. The WR caveat (2 of 4) is in. The named-player decision bullet is untested (see section 3). |
| 5. Fix Fig 1 and add motion | **Mostly landed** | GIF added (70 frames, 8.5 s, real speed). Both plays still end several yards past the sideline. The caption now says "a path can run past the sideline", which reads as a data problem unless explained (see figures). |
| 6. Number and wording mismatches; soften "trust" | **Landed** | All four round-5 mismatches are fixed. |
| 7. State the sample plainly | **Landed** | "114 of the 177 players from the 2023 and 2024 classes". |

### Claims that overreach

1. **"Draft pick does not explain it, so the draft did not price it."** The logic does not hold. Adding pick as a control in the season-1 vs season-2 partial r shows only that pick does not carry the *persistence*. Pricing means pick correlates with the gap, or with its pre-draft preview. The season-1 gap cannot be priced at the draft in any case, because it does not exist yet. My direct check, exploratory: partial r of log pick with the season-1 gap given 40 and size is **−0.13 (95% CI −0.33 to +0.06)**, and WR alone is **−0.41**. Negative means earlier picks, so teams may partly price long speed in receivers. Sensor-beyond-40 vs log pick: +0.08 (−0.14 to +0.29), with no sign that the draft rewards the sensor's extra signal. **Fix:** cut the clause, or replace it with a preregistered direct test, reported as "the draft shows no clear sign of pricing the sensor's preview".
2. **"Second-year roles: a safety who keeps beating his 40, like Kinchens, is a case for deep range duties."** This was never tested. The paper's own limits section says no speed-to-outcome link was found. Kinchens already lines up at high safety on 86% of snaps (Bishop 66%), so the bullet recommends what already happened. A deep role also produces long sprints, so the arrow can run from role to speed (the high-safety control only partly covers this). **Fix:** "a gap that persists is a reason to put deep-range reps on film, not a role decision on its own", or cut it.
3. **"Figure 4 shows that spread is a trait, not noise."** It is wrong as written. With a season-to-season partial r of 0.42, roughly 40% of the gap variance repeats and the rest is season-specific. **Fix:** "about two-fifths of that spread repeats from one season to the next". This also removes a "not X but Y" closer that the style guide bans.
4. **"It survives every confound I tested."** True for the seven controls run, and the sentence lists them. A judge will read "every" as a robustness boast. **Fix:** "It stays between +0.38 and +0.45 under each of seven added controls".
5. **"The sensor previews part of the gap" alongside F2 = no forecast gain.** I accept it. F1's season-1 and season-2 CIs both exclude zero, and the text says plainly that the gain in mph is too small to measure. The two are consistent: a partial r of 0.24 implies about a 3% RMSE gain, roughly 0.02 mph, below what F2 can detect. Add that one-line reconciliation so a quant does not read the pair as contradictory.
6. **The hero pair is the most extreme sensor case.** Among 31 DBs, Bishop's sensor top speed beyond the 40 and size is the **lowest (−0.73 mph, rank 31 of 31)**, and Kinchens' is +0.17 (rank 11). v10 picks the pair by hand. The example is fair and vivid, but it is the tail of an r = 0.37 relation. Say "chosen by hand to illustrate; Bishop has the lowest sensor-beyond-40 reading of the 31 DBs" before a judge finds it.

## 3. Statistical attack, round 6

Exploratory checks only (scratchpad `r6_checks.py`; the E sample of 114; mean of four groups; 1,000 bootstraps). None of this is preregistered, and nothing should go into the writeup without an addendum and a rerun in project code.

| # | attack | severity | finding | what to do |
|---|---|---|---|---|
| S1 | "Not priced by the draft" is inferred from a control, not tested | **High (credibility)** | See overreach 1: −0.13 (−0.33 to +0.06); WR −0.41. | Text-only cut now. Optional preregistered direct test. |
| S2 | **The headline measure loses the headline test to p95.** E1 on p95 is 0.60 vs 0.42 on equal-snap speed. The difference is +0.18 (−0.01 to +0.37); by group DL +0.23, OL −0.03, WR +0.42, DB +0.12. | **Medium-high (novelty, DS)** | The title sells equal-snap speed. A quant will ask why the paper leads with the measure that repeats less. The "keeps the max scale" argument is thin, because p95 is also in mph. | Say it directly. Fixed exposure is the finding. p95 is the steadier tracker; equal-snap speed is the one on the scale scouts quote. Consider retitling around "fixed-exposure game speed" or "faster than his 40". Text-only. |
| S3 | **E1 is largely implied by D1.** If game speed repeats at r12 and the 40-plus-size model explains R², the residual partial r is close to (r12 − R²)/(1 − R²) whenever the explained part is stable. | **Medium (novelty of the "trait" claim)** | Implied vs observed: DL 0.48 vs 0.53, OL 0.18 vs 0.40, WR 0.29 vs 0.29, DB 0.45 vs 0.47. R² of 40 + size on equal-snap speed is only 0.20 to 0.67. The "trait" mostly restates "game top speed is stable and the 40 sees about half of it". OL is the exception, where the gap repeats more than stability alone implies. | Reframe as a variance split, the ICC-style evidence that past winners used (prior-art.md, pattern 3). Stack the shares of repeatable game speed explained by (a) the 40 and size, (b) the sensor beyond them, (c) game-only. New analysis; this is the single biggest upgrade available. |
| S4 | **Does the official 10-yard split already contain the sensor's signal?** The 40 minus the split approximates a flying-30 time (Afshar: tracked and official 10-to-40 r 0.95). | Medium (the NGS judge will ask) | **No. The sensor survives.** F1 season 1 with the split added: **+0.36 (0.14 to 0.52)**; season 2 +0.20 (−0.01 to +0.41). E1 with the split: 0.43, with split and sensor: 0.40. | Preregister and report one clause: "beyond the 40 *and* the 10-yard split". It turns the sensor claim from "tracking beats the stopwatch" into "tracking beats every official split". New (cheap) analysis. |
| S5 | **The pre-draft rule has no magnitude.** "Expect the player to lean faster" gives a team nothing to act on. | Medium (football usability) | Slope of season-1 equal-snap speed on the sensor beyond 40 and size: mean **0.85 game mph per sensor mph** (DL 1.24, OL 0.99, WR 0.43, DB 0.73); season 2: 0.51. The sensor residual SD is about 0.24 to 0.32 mph, so one SD is about 0.25 game mph, against a gap SD of about 0.6. | Add one line in mph per sensor mph with a CI, and say what one SD means. New (cheap) analysis. |
| S6 | Persistence percentages have no intervals and no base rate | Low-medium (style rule: intervals on estimates) | 19 of 26: Clopper-Pearson 52% to 88%. 22 of 27: 62% to 94%. WR 2 of 4: 7% to 93%. Sign agreement across all 114: 61%. | Add the intervals and the 61% base rate. Text-only. The use bullet "73% to 81%" should carry them too. |
| S7 | Shared error in the 40 inflates E1. A mistimed 40 puts the same error into both seasons' residuals. | Low | 40 reliability is 0.95 to 0.99, and adding the sensor and the split moves E1 only 0.42 → 0.40. Not a real threat. | One clause if space allows: "neither the sensor nor the 10-yard split explains it". |
| S8 | Test 1 depends on the pick control and on DBs | Low (already disclosed) | No-pick +0.06 (−0.04 to +0.14) is in the text. DB carries the mean (+0.33; the other groups include zero). | Already handled. Optionally write "mostly defensive backs" in the headline list. |
| S9 | Multiplicity and order of the addenda | Low | D, E and F were written after earlier results were seen, and F is openly not blind. The plan records this honestly. | Nothing more is needed. Keep "planned" rather than "pre-registered" in the titles. |

Nothing here overturns D1, E1 or F1. The remaining risks are interpretation (S1 to S3) and actionability (S5).

## 4. Story, football value, novelty, figures, prose

**Story.** The arc runs from a scout's phrase to a fixed-exposure fix, three tests, a repeatable trait, a pre-draft preview, a card table and uses. It is now coherent and short, and the hero pair carries both the trait and the sensor story. The weak spot is the turn from "equal-snap speed" (the title) to "the formula matters less than the fixed exposure" (Findings). The paper undercuts its own title in the middle. Lead with the trait and treat the measure as a tool.

**Football value (30%).** Better than round 5. The pre-draft half now says yes, and the paper names its uses: second-contract and trade comparisons on equal snaps, and a ±0.5 mph flag after season 1. Still weak:
- The weekly cadence the rubric asks about is absent. Everything here is draft or offseason. One in-season use would score, for example first-half vs second-half stability so a staff can watch a player's equal-snap speed after an injury return. That needs new analysis.
- The role bullet is untested (overreach 2), and there is no outcome link. The limits section says so honestly, but a director will ask "so what does a +0.5 mph DB win?"
- "Plays faster than he times" sits close to the crowded "Beyond the 40" framing (prior-art.md lists at least eight such titles). The game-residual angle is different, but the title has to make that obvious at a glance.

**Novelty.** An exposure-corrected maximum by order statistics is a known idea. The novel parts are the season-to-season trait test against the 40, and the sensor beyond the 40 (and, once S4 is reported, beyond the split) previewing it. The variance split (S3) would make the novelty unmistakable and match the winner pattern of "prove it is a skill".

**Figures (20%).**
- Fig 1 (hero field): strong, and it now carries the sensor numbers. Both plays end about 5 to 6 yards past the sideline. My coordinate check: Kinchens starts between the hashes and runs about 33 yards laterally and about 15 yards downfield. That is plausible pursuit out of bounds, but "a path can run past the sideline" sounds like a data glitch. Pick the closest in-bounds play, or label it "chased the carrier out of bounds". Add "pair chosen by hand" (overreach 6).
- GIF: works and runs at real speed, but it is small (900×486), so text will be soft on Kaggle. It shows only the 40 and the gap, not the sensor numbers, which are the paper's pre-draft point. Re-render at 1,350 px wide with the sensor speed in each title.
- Fig 2: clear. The slopegraph does its job.
- Fig 3: clean but abstract (gain in r). Panel 3 shows the difference (+0.22) while the text leads with levels (0.42 vs 0.20). That is fine, but a p95 marker in panel 2 would show the F4 comparison honestly.
- Fig 4: the best evidence figure. Fix the "+0.39" footer. The Eric Watts and Jordan Battle labels still sit off their dots.
- Fig 5 (transfer map): good audit tile. The title says "shows up on Sundays" and the caption says "reaches games". Pick one.
- There is no variance-split visual yet. That is the missing figure (S3).

**Prose (20%).** The voice rules hold: "I", no em dashes, no banned words, intervals on most estimates, answer-first headings. Problems:
- Findings is still number-dense. The "Playing faster" section carries about 20 estimates in four paragraphs.
- Three sentences overreach (section 2, items 1 to 3), and one is a banned "not X but Y" closer.
- The "Before the draft... Each Combine mph" sentence misleads (section 1).
- "The sensor adds a modest, consistent signal" is good. Add its size in mph (S5).
- Sections do not all end on a use (style rule 12). "Why top speed" ends on a p90 fact, and "A raw maximum rewards playing time" ends on two names.

## 5. Scores

| component | weight | round 5 (v3) | round 6 (v3.1) | why it moved |
|---|---|---|---|---|
| Football | 30% | 7.2 | **7.7** | The sensor now answers the host's question, the uses are named and the confounds are checked. Docked for the untested role bullet, no weekly use, no outcome link, and an unquantified pre-draft rule. |
| Data science | 30% | 7.6 | **7.9** | F1 to F5 preregistered (not blind, disclosed), p95 comparator reported, LOO persistence. Docked for the "did not price" inference, p95 beating the headline measure on E1 without discussion, E1 being largely implied by D1 and not framed as a variance split, and no intervals on the persistence percentages. |
| Writeup | 20% | 8.0 | **8.3** | Shorter (about 1,700 words), one story, sample stated plainly. Still dense in Findings, with three overreaching lines and one misleading attribution. |
| Visualization | 20% | 7.7 | **8.1** | GIF added, sensor numbers on the hero, audit figures cut. Off-field paths, a low-res GIF, one footer mismatch, and no variance-split figure. |
| **Weighted** | | **7.62** | **7.95** | 0.3·7.7 + 0.3·7.9 + 0.2·8.3 + 0.2·8.1 |

## 6. Ranked fixes to win

| rank | fix | type | expected impact |
|---|---|---|---|
| 1 | **Variance split of repeatable game speed** (S3). Per group: share of season-to-season stable variance in equal-snap speed explained by 40 + size, added by the sensor (and the split), and left game-only, with bootstrap CIs. Draw it as one stacked bar per group, replacing or joining Fig 3. Preregister first (Addendum G). It turns "the residual repeats" from a near-mechanical result into a measured share of skill the Combine cannot see, which is the winning pattern. | **New analysis** + one figure | DS +0.3, Football +0.2, Viz +0.2 (about +0.2 overall) |
| 2 | **Remove the three overreaches** (section 2, items 1 to 3). Cut "so the draft did not price it", recast the role bullet as a film flag, and change "a trait, not noise" to "about two-fifths of that spread repeats". Also "every confound" → "each of seven added controls". | **Text-only** | DS +0.15, Football +0.1. Cheap, and protects against the first thing a director and a quant would mark. |
| 3 | **Give the pre-draft rule a size and pass the split test** (S4, S5). Report the game mph per sensor mph beyond the 40 (exploratory 0.85 in season 1) with a CI and the one-SD meaning (about 0.25 mph), and show that F1 holds beyond the 10-yard split (exploratory +0.36, 0.14 to 0.52). Preregister in the same addendum as fix 1. | **New analysis (cheap)** + 2 sentences | Football +0.3 (the use section becomes actionable), DS +0.1 |
| 4 | **Deal with p95 in the open** (S2). One sentence: p95 repeats more (0.60 vs 0.42); fixed exposure is the finding; equal-snap speed is kept for the max scale. Consider a title that leads with the trait, for example "Who Plays Faster Than His 40, and What the Combine Sensor Already Saw". Add a p95 marker to Fig 3 panel 2. | **Text-only** (figure tweak optional) | DS +0.1, Writeup +0.1 |
| 5 | **Figure and footer fixes.** Fig 4 footer +0.39 → +0.38 and list all controls. Fig 1: pick in-bounds plays or label "chased the carrier out of bounds". Disclose the hand-picked pair (Bishop is 31st of 31 on the sensor beyond the 40). Re-render the GIF at about 1,350 px with sensor speeds. Fix the Fig 4 label positions. | **Text/figure only** | Viz +0.2 |
| 6 | **Intervals and base rate on persistence** (S6): 73% (52% to 88%), 81% (62% to 94%), base rate 61%. Fix the "+0.53 per Combine mph" attribution and add "(114 players)" to the p95 line. | **Text-only** | DS +0.05, Writeup +0.05 |
| 7 | **One week-to-week use.** Within-season stability of equal-snap speed (first vs second half, 50-play floor) so staffs can watch speed after injury or with workload. Preregister. | **New analysis** | Football +0.2 if it holds |
| 8 | **End each section on a use** (style rule 12) and thin out Findings: move about five secondary estimates (group-level values, the DB high-safety and deep-zone numbers) to the notebook. | **Text-only** | Writeup +0.1 |

If fixes 1 to 6 land cleanly, I expect about 8.3 to 8.5 (Football 8.1, DS 8.4, Writeup 8.5, Viz 8.4), which is finalist range.

## Notes on what I did and did not do

- Exploratory script: `C:\Users\DomBa\AppData\Local\Temp\claude\C--Users-DomBa-DOM-3-Kaggle-nfl-big-data-bowl-2027\962e35c3-d76d-4764-9a68-23f3273cdf45\scratchpad\r6_checks.py`. It reads `docs/handoffs` CSVs and `data/parquet/final_player_qualities.parquet` and writes nothing. GIF frames were extracted to the same scratchpad (`gif_mid.png`, `gif_last.png`).
- Its numbers (split control, pick vs gap, implied E1, sensor slope, binomial intervals, p95 minus equal-snap E1, hero sensor ranks) are not preregistered. They must not go into the writeup without a written addendum and a rerun in project code.
- No Kaggle upload, no CLI, no secrets read. This file is the only project file written.
