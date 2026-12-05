# Handoff: POLISH + WIN-CHECK agent (Wave 5, round 1)

2026-10-11 (US Central), Claude Opus 5.5. Reviewed: `writeup/writeup.md` (draft 1), `figures/fig1..fig7` and `cover.png`, the notebook source (static only; its reproducibility run is **pending**, another agent is re-running it). Numbers checked against `docs/handoffs/analysis.md` and the `final_*.csv` files it cites. I edited nothing except this file. Nothing submitted or uploaded; no secrets read.

## Verdict: FAIL (round 1). Three components score below 8. All fixes are text or display changes; no new analysis is needed.

| component | weight | score now | after the fixes below | the main thing holding it back |
|---|---|---|---|---|
| Football | 30% | **7** | 8-9 | "Performance" is in-game movement, not an outcome; for DL/WR/DB the finding is "the 40 already has it"; the headline split (speed yes, cut no) was already published for WR in a public 2027 notebook that the writeup does not name |
| Data science | 30% | **7** | 9 | Methods are strong, but three forking paths are under-disclosed (pre-registration followed exploration; Deviation 7 was chosen after a 30-draw spread was seen and it flipped OL top speed; p90 explanation is stated as fact); one CI/p mismatch is left unexplained; the 510 → 232 selection is not quantified |
| Writeup | 20% | **7** | 9 | Abstract opening with no real player; numbering skips Figure 6; five "X, not Y" contrasts; number-dense Findings; 1,848-1,930 words leaves no room for the disclosures |
| Data visualization | 20% | **8** | 9 | Fig 1 hero leads with an acceleration chart for a speed story and its right panel contradicts "typical receiver"; Fig 4 title overclaims; cover reads as "speed is lost" |
| **weighted** | | **7.2** | ~8.8 | |

Pass bar: no component below 8. Fix lowest first: Football and Data science (both 30%), then Writeup, then Viz.

---

## 1. Hard checks

| check | result | note |
|---|---|---|
| Word count < 2,000 | **PASS, tight** | 1,848 body words counting text, captions and both markdown tables (image markup excluded); a raw `wc -w` on the .md gives 1,930. Kaggle's counter is unknown, so assume ~1,930: **within 70 of the cap**. Every fix below must be word-neutral; cuts are listed in F14. |
| Figures + tables < 10 | **PASS, at the edge** | 7 images (fig1-5, Table 1 image, fig7) + 2 markdown tables (method table, top-speed table) = 9. Cut the top-speed markdown table (it duplicates Figure 2's top row) → 8, which also frees ~45 words. |
| Uses tracking data explicitly | PASS | Combine 10 Hz tracking on one side, game tracking on the other, both stated. |
| Links Combine to REGULAR-SEASON NFL performance | **PARTIAL: biggest strategic risk** | "Regular-season" is explicit. "Performance" is in-game top speed etc., and the outcome chain (get-off, pressure, separation) is null. See F1 for the strongest honest framing. |
| Notebook attached and public | **PENDING** | Writeup Appendix still says `[link]`; notebook cell 0 says "link to be added". Re-run in progress. Static check: Apache-2.0 LICENSE present, one `/kaggle/input` path, no absolute local paths, no secrets, no `pip install`. See F20-F21. |
| Title, subtitle, cover | PASS with fixes | Title "Speed Survives the Trip" is good. Subtitle says "which are noise", which the text itself contradicts (DL acceleration repeats at 0.70 and still does not transfer). Cover message and size: see F17. |

---

## 2. Number audit (writeup vs analysis.md / final_*.csv)

Every number in the writeup was traced. All match except the items below.

| # | writeup text | issue | source value | fix |
|---|---|---|---|---|
| N1 | "defensive backs (+0.47 vs +0.43)" (Findings, tracking vs 40) | **Rounding error**, inherited from analysis.md | `final_transfer_grid.csv` DB `r_off_same` = −0.4249 → **0.42**. Figure 5 already shows +0.42 (correct). analysis.md section 3 "Beyond official" and plain answer 3 print −.43 (wrong). | Writeup: "+0.47 vs +0.42". Coordinator: correct analysis.md to −.42 in both places. |
| N2 | "Multi-drill acceleration reaches +0.17 for defensive linemen (95% CI 0.01 to 0.40, uncorrected p = 0.15)" | Numbers match, but the **bootstrap CI excludes 0 while p = 0.15** (permutation p 0.14). A judge reads that as an error. CSV: r .1732, CI [.0059, .3951], p .1517. | | Drop the CI here: "+0.17 for defensive linemen (p = 0.15; permutation p = 0.14)". Same pattern, smaller: OL "adds" +0.30 has p .038 and CI lower bound .002 (fine); WR "adds" p .049 with CI spanning 0 is not quoted (keep it that way). |
| N3 | "Across the 24 cells, five pass where about 1.2 would by chance." | **Mixes two thresholds.** 1.2 = 24 × 0.05 is the expectation at p < 0.05, not under BH. | 5 at p < .05; 5 BH; 4 Bonferroni | "Across the 24 cells, five reach p < 0.05 where about 1.2 would by chance, and all five survive Benjamini-Hochberg." |
| N4 | "The tracked 40 matches the official time closely (r = 0.96)." | **Not in analysis.md.** Source is data-check.md (r = 0.956) and decision-log Gate 1. | 0.956 | OK to keep; coordinator should add it to analysis.md section 10 so the "only source" rule holds. |
| N5 | "Combine sensors now turn every drill into a dozen numbers" | **No source.** | n/a | Cut (see the rewrite of the top, section 8). |
| N6 | "The data covers 510 prospects" | In preregistration.md, not analysis.md. Fine, but quote the selection: 232 of 510 in the top-speed sample. | 510; n 232 | See F5. |
| N7 | Fig 7 Will Anderson: 4.60 s, 21.3 mph, 17.2 mph, 1,786 plays | **Not in analysis.md** (only his name as a counter-case). Read from `final_case_pool.parquet` by v07. Not quoted in the writeup text, so low risk. | parquet | Viz: confirm v07 asserts these from the parquet; coordinator: add one line to analysis.md section 8. |
| N8 | Method table: game value "max over 100 plays, mean of 100 draws" for top speed, but only "max over 100 plays" for the other four | **Inconsistent / incomplete.** Every game value is the mean of 100 draws (Deviation 7). a0 is the engine-curve intercept on the same design. | analysis.md section 1 | Put the design once above the table ("every game value: best of a random 100-play sample, averaged over 100 draws") and shorten each cell to "best play" / "same profile from game frames". Saves words. |
| N9 | "a 200-play floor, dropping draft pick, or a role control moves no estimate by more than 0.07" | Correct but at the edge: DL role control moves .4688 → .4010 (Δ −0.068). | CSV | Keep. |
| N10 | "between −0.17 and +0.13" exposure | Matches (DB −.17, WR +.13). | | none |

**Football-unit example check.** "A receiver who runs 23.6 mph at the Combine instead of 22.6 should top out about half a mph faster in games." WR slope = 0.4951 → 1 mph × 0.495 = **0.50 mph. Arithmetic correct.** Two caveats:
- 1 mph is 1.6 WR SDs (WR Combine SD 0.61 mph); 23.6 is near the top of the WR sample (max ≈ 24.0). Legal but extreme. A one-SD example reads more natural: "a receiver 0.6 mph faster at the Combine (one SD) tops out about 0.3 mph faster" (0.61 × 0.495 = 0.30).
- "The gap halves on the way to Sundays" holds for DL/OL/WR (0.46-0.51) but not DB (0.70). Say "roughly halves" or scope it to receivers.
- Optional scout translation (derived arithmetic, no new data; coordinator to approve): 0.5 mph = 0.24 yd/s, so about **half a yard over two seconds at full speed**. This answers "does half a mph matter?" in the units a coach uses.
- The 40 comparison is consistent: pooled +0.26 mph per 0.1 s faster 40 (CSV .2581 [.1768, .3460]).

---

## 3. Stats attack

| issue | severity | status in draft | fix |
|---|---|---|---|
| **Pre-registration followed exploration** | high | Writeup says qualities were "fixed in a pre-registration before the final run". It does not say Wave 2 had already seen combine-to-game links, including both the max and p90 versions (Signal-A: top speed transferred in all four groups under max, fewer under p90). preregistration.md has an honesty note; the writeup drops it. | Add to Method (F3): "The pre-registration came after an exploratory pass that had already looked at these links with slightly different definitions, including the 90th percentile. It froze the statistic, the 24-test grid, the correction and the checks before the final run." |
| **Deviation 7 under-disclosed** | high | "I fixed the order and raised the draws from 5 to 100 before seeing new results. Top speed got slightly stronger; the offensive-line 'beyond the 40' result got weaker." This omits that (a) a 30-draw spread had already been seen, showing OL top speed significant in only ~53% of draws, and (b) the fix moved OL top speed from suggestive (BH q .055) to transfers (q .040) and moved WR turning past Bonferroni. Averaging 100 draws is the right fix and is not draw-picking, but "before seeing new results" is only half the story. | Replace the paragraph (F2). OL top speed should also carry its fragility where it is quoted: q 0.040 with MC SE 0.020 is the weakest of the four. |
| **p90 vs max** | medium | Explanation ("p90 measures how often a player runs fast... that is assignment, not ability") is stated as fact. It is a post-hoc reading. | Prefix "My reading, not a test:" and add the partial support: the role-share control moves no top-speed estimate by more than 0.07, and receivers, whose job is to run fast, hold under both (+0.48). (F4) |
| **Selection by snap floor** | medium | "Players with at least 100" plays; the limits paragraph says "favors players who earned snaps". The size of the cut is not given. | Quantify: 232 of 510 prospects in the top-speed sample (279 for the drill composites). State the consequence plainly: the sample cannot say anything about who busts or never plays, which is one of the brief's named goals. (F5) |
| **Multiple comparisons** | low | 24-test grid with BH and Bonferroni; placebo 11/120; beyond-official BH; mediation 3 tests. Good. | N3 wording only. |
| **CI vs p mismatch** | medium | N2. | Drop the CI for DL multi-drill acceleration. |
| **Leakage** | none | No predictive model, so no train/test leakage. Draft pick is post-Combine and partly caused by Combine speed; controlling for it removes the priced part on purpose, and the no-pick fit is reported. | Optional half-sentence in "Why a team should care": "dropping pick changes no top-speed estimate by more than 0.05". |
| **2025 holdout** | low | Correctly called a direction check; DL flip (−0.38, n 13) disclosed. WR turning 2025 +0.15 disclosed. | none |
| **Disattenuation** | low | Not quoted as a result (correct per analysis.md section 11); used only for the reliability ceiling argument. The ceiling depends on game reliability too (game braking draw-mean reliability for WR is −.13). | Optional: "and game braking barely agrees with itself either" after the Combine reliability clause. |
| **Overclaiming** | medium | "is worth +0.53 mph" (causal tone; style rule 11); "tracking is right about two times in three" (games side with tracking; that is not "right"); "There the null says the drill cannot measure the quality" (too strong); subtitle "which are noise" (DL acceleration and re-acceleration repeat well, the text says so). | F9-F11. |
| **Fig 7 binomial p** | low | Correctly labelled "restates the top-speed result; not separate evidence". | none |

---

## 4. Football-sense check

- **Terminology** is right: get-off, 40, re-acceleration, separation, pressure allowed, Sundays. "Turning (cutting)" is fine. "Snaps" vs "plays" is used interchangeably (Byron Young "2,535 snaps" = REG plays): fine.
- **Plausibility.** Game top speeds (DL 16.3, OL 13.6, WR 19.9, DB 19.4 mph) and Combine tracked (19.3-22.6 mph) are plausible. Named players check out against public draft records (Addison pick 23 2023; Anderson pick 3 2023; Byron Young pick 77 2023; Bishop pick 60 2024; Bond undrafted 2025, 4.39).
- **The analyst's first objection to OL:** when does an offensive lineman reach top speed in a game? Screens, pulls, chasing a turnover. That is partly role. The role-share (tackle share) control covers some of it. Add one clause where OL is discussed: "an offensive lineman's game top speed comes from screens and pursuit, so I checked a role control (+0.35, n 56)". Uses an existing number.
- **Would an NFL analyst believe it?** Yes for top speed; the effect size (about half a mph per mph) and the regression toward the mean are what a sports scientist expects. The nulls for drill braking and acceleration are believable and useful because of the reliability evidence.
- **Does it change a decision?** Modestly, and the draft undersells the part that does:
  1. Stop weighting sensor acceleration, braking and re-acceleration drill numbers (a real, negative, actionable result).
  2. For OL, read tracked top speed next to the 40 (nominal).
  3. When the 40 and tracked top speed disagree by more than 1 SD, games side with tracking about 2 times in 3 (46/68), so the tracked number is a fair tiebreaker for undrafted and late-round evaluation. Isaiah Bond is the concrete example. Make this the third bullet of the use section; it is the closest thing to a week-to-week or draft-day tool.
- **Uniqueness risk.** Candice Williams's public notebook "The Combine Can't See the Cut" (2027) already reports "speed carries from Combine to games, the cut does not" for receivers; Afshar's audit flagged the data traps. Judges may have read both. The writeup must name them and say what is new: four position groups, draft pick held fixed, exposure-corrected game values, a 24-test correction, reliability ceilings, the tracked-vs-40 head-to-head, and the outcome-chain test. (F6)

---

## 5. Style pass

- **Banned-list grep:** clean. Zero em dashes. No "we/our". First person singular throughout. Good.
- **Audacious lines:** one per section at most. "The draft pick is the price the league paid for everything it could see" earns its place. "In football units the gap halves on the way to Sundays" is fine if scoped (see N-check).
- **Repeated structure:** five "X, not Y" contrasts: "a typical receiver, not a standout"; "that is assignment, not ability"; "the drill cannot measure the quality, not that the quality is irrelevant"; "a reading list, not a model"; "it is not separate evidence". The style guide caps this pattern. Keep two (the Fig 7 "not separate evidence" and the Addison caveat); rewrite the others (F10).
- **Repeated phrase:** "reading list" appears in "Why a team should care" and again in "How a team can use it". Keep the second.
- **Claims louder than evidence:** "a number that does not even repeat" (DL acceleration repeats at 0.70); "tracking is right"; "worth" (causal); subtitle "noise".
- **Filler / density:** the leave-one-class-out sentence lists four ranges already shown in Figure 4. Replace with the lowest value (F14). "Why a team should care" first paragraph can lose a sentence.
- **Opening:** "Combine sensors now turn every drill into a dozen numbers" is a general claim, not a concrete fact (the voice card's rule: open on a concrete, plainly stated fact). See section 8.
- **Read-aloud:** passes except the Method table's terse cells and "40-start acceleration | intercept of the acceleration-speed profile", which a coach will not parse. Add "(how hard he accelerates from a standstill)" once.

---

## 6. Competitor test (vs prior-art winners)

| winners have | this draft | gap and fix |
|---|---|---|
| One real play with named players up top | Opens abstract; Addison appears only in the Figure 1 caption | Open on Addison's two numbers (section 8). Optional viz upgrade: left panel of Fig 1 becomes his Combine 40 speed trace next to his fastest sampled game play, speed vs time (F15). |
| A named leaderboard | Four named case players in Fig 7 | Optional: a ranked "tracked faster than his 40" list for the 2025 class from `final_case_pool` (display of existing values only; coordinator decides under the Gate 3 freeze). Would use the 9th slot only if the top-speed markdown table is cut. |
| Proof it is a skill (ICC, shrinkage) | Reliability, test-retest, MC SE, placebo, shuffles | **Ahead of most winners.** Say so in one line: reliability is the backbone of the method. |
| Builds on cited public work | Appendix: "Public 2027 notebooks found weak or null..." with no names | Name and link Williams and Afshar (F6). |
| A use section for a coach or scout | Present, good | Add the disagreement rule as the third use (section 4). |
| One animation | None | Not required. Only if it explains something a still cannot; skip unless time allows. |
| 1,250-2,100 words, 7-10 visuals | ~1,930, 9 items | On target. |

---

## 7. Figures

| fig | accuracy vs analysis.md / CSV | thumbnail | colorblind | caption vs text | fix |
|---|---|---|---|---|---|
| 1 hero | 22.7 / 20.5 mph, WR +0.50 [0.27, 0.69], n 57: correct | Left panel reads as "two descending lines"; the speed message is not visible at thumbnail | blue/orange OK | Caption says Addison is "a typical receiver, not a standout", but in the right panel his raw dot sits about +0.5 mph **above** the drawn line, while analysis.md gives his adjusted residual as **−0.17 SD**. The panel mixes raw dots with an adjusted slope, so a judge sees a standout. | **Viz (high):** use added-variable (adjusted) dots as in Fig 3, or drop the "typical" claim from the caption. Consider making the right panel the hero and shrinking or replacing the engine-curve panel: an acceleration chart leads a paper whose finding is that acceleration does not transfer. Title "measured twice, carries" is fine. |
| 2 transfer map | All 24 cells match CSV; q values match | Excellent; the one lit row reads at thumbnail | words in every cell | Matches | none |
| 3 scouting line | Slopes, CIs, forty equivalents match `final_scouting.csv` | Good | single hue | Matches | none |
| 4 robustness | LOCO, floor, no-pick, role, p90, 2025, placebo match CSV | Small text at thumbnail; acceptable | OK | Title "holds through every class split, play floor and control" overclaims: the same panel shows p90 failing for 3 groups and DL flipping in 2025 | **Viz:** retitle "The top-speed link survives class splits, a 200-play floor, no pick and a role control; p90 is the weak check". |
| 5 tracking vs 40 | DB forty +0.42 is correct (writeup says +0.43, see N1) | Good | squares vs circles | OK | none (writeup fix only) |
| Table 1 | Trust verdicts and reliabilities match | Good | ✓ / ✗ / ~ | OK | none |
| 7 cases | 46/68, names, values match `final_case_studies.csv`; Anderson's values not in analysis.md (N7) | Busy but readable | filled vs hollow + colour | Writeup calls it "Figure 7" right after "Table 1": **numbering skips Figure 6** | **Coordinator:** relabel "Figure 6" in the writeup (file name can stay). |
| cover | 22.7 / 20.5 correct | The picture shows the game line ending lower, so at a glance it says "speed is lost on Sundays", the opposite of the title | OK | Subtitle "acceleration, braking and cutting numbers do not" ignores the WR turning lead | **Viz:** subtitle "Its acceleration and braking numbers do not."; either annotate "+0.5 mph on Sundays for every mph at the Combine" on the image or use the Fig 3 four-panel slopes / Fig 2 top row as the cover. Dominic: check the cover size in the Kaggle Writeup form (1800×945 unverified). |

---

## 8. Cold read (first 150 words + Figure 1)

**What I get from the top alone:** "Of six movement qualities measured by Combine sensors, only top speed reappears in rookies' regular-season game tracking, about +0.5 mph per Combine mph in all four groups; acceleration, braking and re-acceleration do not; the official 40 already carries the speed signal except perhaps for linemen." That is **correct**, and the +0.53 sentence lands by about word 115. Good.

**Weak:** the first sentence is abstract; no player; "performance" never appears; Figure 1's left panel (acceleration curves, Addison slower in games) pulls the eye to the wrong idea.

**Proposed top (replaces the first two paragraphs of "The question"; about the same length):**

> At the 2023 Combine the sensors clocked Jordan Addison at 22.7 mph in the 40. In his regular-season games his best sprint in a random 100 plays averages 20.5 mph. Every receiver loses speed on the trip; the question is whether the Combine order survives it, and which of the dozen sensor numbers carry anything at all.
>
> I matched six tracked movement qualities to the same movement in each rookie's own regular-season game tracking, for defensive linemen, offensive linemen, receivers and defensive backs from the 2023 to 2025 classes, holding height, weight, draft class and draft pick fixed. A Combine number has to show up in a player's own game movement before it can win him a snap, so this is the first link of regular-season performance, and I test the second link too.
>
> One quality survives in every group. Each 1 mph of tracked Combine top speed goes with +0.53 mph of top speed in games (95% CI 0.39 to 0.67; 232 players), about half a yard over two seconds at full speed. Acceleration, braking and re-acceleration transfer nowhere. Receiver turning is the one open lead. For three of the four groups the official 40 already carries the top-speed signal; offensive line is the possible exception.

(Coordinator: "half a yard over two seconds" is derived arithmetic, 0.5 mph = 0.24 yd/s; keep it only if you accept that. "A dozen sensor numbers" stays vague on purpose; drop it if you want no unsourced count.)

---

## 9. Prioritized fix list

Owner key: **C** = coordinator (writeup), **V** = viz, **N** = notebook. Word deltas are approximate; the budget must end at or below today's count.

### Priority 1: Football and Data science (30% each)

**F1 (C) Performance framing.** Replace the top with the section 8 rewrite. Also change the subtitle:
- now: "Which Combine sensor numbers show up again on Sundays, and which are noise"
- new: "Which Combine sensor numbers show up again in regular-season games, and which do not"
In "What this cannot claim", first line, now: "The link stops at movement." → new: "The link I can show stops at movement, the first step of performance." (+5)

**F2 (C) Deviation 7 disclosure.** Replace the whole "One disclosed change" paragraph with:
> One disclosed change. The first run tied each play's random draw to row order, which a parallel step shuffles, so the same seed drew different samples on each run. Thirty alternative draws showed the defensive-line, receiver and defensive-back results holding on every draw, but offensive-line top speed reached p < 0.05 in only about half. I sorted before every draw and raised the draws from 5 to 100, fixed that number before running it, and kept the result. Offensive-line top speed moved from suggestive (q 0.055) to passing (q 0.040), and receiver turning now passes Bonferroni. Three full reruns give identical outputs; the Monte Carlo error of each headline correlation is 0.011 to 0.021.
(+60 words; offset by F14.) Sources: preregistration Deviation 7; analysis.md "Changed after the determinism fix".

**F3 (C) Pre-registration honesty.** In Method, after "fixed in a pre-registration before the final run", add:
> The pre-registration followed an exploratory pass that had already looked at these links with slightly different definitions, including the 90th percentile; it froze the statistic, grid, correction and checks before the final numbers. (+33)

**F4 (C) p90 explanation as a reading.** Now: "The 90th percentile measures how often a player runs fast, which depends on his job; the maximum measures how fast he can run. An interior lineman rarely opens up, and that is assignment, not ability." → new:
> My reading, not a test: the 90th percentile measures how often a player runs fast, which depends on his job, while the maximum measures how fast he can run. Receivers, whose job is to run, hold under both (+0.48), and the role control moves no estimate by more than 0.07.

**F5 (C) Selection.** In Data, after the floor sentence, add: "That leaves 232 of the 510 prospects for top speed, so this says nothing about players who never earned snaps." (+20) In Limits, shorten the selection sentence accordingly.

**F6 (C) Credit prior work and state novelty.** Replace the Appendix's last sentence with:
> Two public 2027 notebooks shaped this one: Candice Williams's "The Combine Can't See the Cut" found the same speed-yes, cut-no split for receivers, and Dariush Afshar's tracking audit flagged the distance and acceleration traps fixed here. This entry extends the test to four position groups with draft pick held fixed, exposure-corrected game values, a 24-test correction, reliability ceilings and a head-to-head with the official 40.
(Add the two links. +35.)

**F7 (C) DL acceleration CI.** "(95% CI 0.01 to 0.40, uncorrected p = 0.15)" → "(p = 0.15)". (−6)

**F8 (C) Grid sentence.** "Across the 24 cells, five pass where about 1.2 would by chance." → "Across the 24 cells, five reach p < 0.05 where about 1.2 would by chance, and all five survive Benjamini-Hochberg." (+8)

**F9 (C) Number fix.** "defensive backs (+0.47 vs +0.43)" → "(+0.47 vs +0.42)". Coordinator also corrects analysis.md DB official r to −.42 (section 3 table and plain answer 3).

**F10 (C) Use section: add the disagreement rule and the OL role clause.**
- After "For offensive linemen, read tracked top speed alongside the 40." add: "A lineman's game top speed comes from screens and pursuit, so I checked a role control; the link holds (+0.35)." (+20)
- Last sentence of the case-study paragraph, now: "When the numbers disagree, tracking is right about two times in three, so neither should overrule the other alone." → new: "When the two disagree by more than one standard deviation, games side with tracking about two times in three: a fair tiebreaker for late-round and undrafted players, not a veto."

### Priority 2: Writeup (20%)

**F11 (C) Overclaims.**
- "is worth +0.53 mph" (The question) → "goes with +0.53 mph" (also in Fig 1 caption: "is worth +0.50" → "goes with +0.50").
- "with a number that does not even repeat" → "with a number that never shows up in games".
- "There the null says the drill cannot measure the quality, not that the quality is irrelevant." → "There the null mostly reflects a drill that cannot measure braking reliably; it says little about whether braking matters."

**F12 (C) Contrast pattern.** Cut to two "X, not Y" constructions: rewrite "For a scout, the useful output is a reading list, not a model." → "For a scout, the useful output is a reading list." The p90 one is gone via F4; the braking one via F11.

**F13 (C) Numbering.** "Figure 7" (image alt and caption) → "Figure 6". The method table says "40-start acceleration"; add once "(how hard he accelerates from a standstill)".

**F14 (C) Cuts to stay under 2,000 (target ≥ 130 words saved):**
- Delete the top-speed markdown table and the line that introduces it; Figure 2 already shows the four values (−45; items 9 → 8).
- LOCO sentence → "Leaving out one draft class at a time, every group stays positive (lowest +0.24, defensive line)." (−20)
- Method table: state "every game value is the best of a random 100-play sample, averaged over 100 draws" once above it; shorten cells (−15, also fixes N8).
- "Why a team should care": delete "This writeup gives that scout a reading list: which tracked qualities reappear in the same player's game movement, by how much, and where tracking adds to the stopwatch." (−30)
- Data paragraph: "a player with 1,500 snaps has more chances to hit a peak than one with 150, and snaps follow draft pick" → "more snaps give more chances at a peak, and snaps follow draft pick" (−10).
- Fig 3 caption: drop the slope list if it duplicates the panel labels (−12).
After F1-F14 the net change should be about zero or slightly negative. Recount after editing (count captions and tables).

### Priority 3: Data visualization (20%)

**F15 (V) Fig 1.** Fix the raw-dot vs adjusted-line mismatch (use adjusted dots, as in Fig 3, with Addison highlighted), or remove "typical receiver" from the caption. Strongly consider leading with the speed story: either enlarge the right panel and shrink the engine curve, or replace the left panel with Addison's Combine 40 speed trace vs his fastest sampled game play (speed vs time, display of existing data). The engine curve's message is acceleration, which the paper says does not transfer.

**F16 (V) Fig 4 title.** → "The top-speed link survives class splits, a 200-play floor, no pick and a role control; p90 is the weak check".

**F17 (V) Cover.** Subtitle → "Its acceleration and braking numbers do not." Add an on-image annotation "+0.5 mph on Sundays for every Combine mph", or switch the cover to the Fig 3 slopes / Fig 2 top row so it does not read as "speed is lost". Dominic to check the cover dimensions in the Writeup form.

**F18 (V) Fig 7 values.** Confirm v07 asserts Anderson's 4.60 s / 21.3 / 17.2 mph / 1,786 plays from the parquet. (C: add them to analysis.md section 8.)

### Priority 4: Notebook (gate item, pending re-run)

**F19 (C) Links.** Replace `[link]` in the Appendix and "link to be added" in notebook cell 0 once both are public. Writeup must attach the public notebook.

**F20 (N) Legacy cell 13** ("Game profiles: fixed 100 plays x 5 draws", R = 5). It is the b04 port that writes `sigb_profiles`, used only for the all-plays reference line in the hero; game a0 now comes from f01 with 100 draws. Add one markdown line saying so, or a reader will think Deviation 7 was not applied. Also delete the dead "Sydney Brown" offset key in cell 33 (harmless).

**F21 (N) After the re-run:** confirm the section-10 check cells pass against the 2026-10-11 values (all 8 CSVs), the run time fits Kaggle's limit (est. 20-25 min), and the executed copy is the one attached. Static check otherwise clean: Apache-2.0, no secrets, no local paths.

---

## 10. What would make each component a 10

- **Football (10):** a judge finishes the first screen knowing which sensor numbers to ignore on draft day and why game top speed counts as performance; the novelty over Williams/Afshar is stated in one sentence; the disagreement rule is presented as a tool with Bond as the worked example; OL's game top speed is explained in football terms. Ceiling note: a true 10 would also tie top speed to an outcome, which this data cannot (mediation null, DB untestable). Being plain about that is worth more than stretching.
- **Data science (10):** every forking path disclosed where it occurs (pre-registration after exploration; Deviation 7 with the 30-draw spread and the OL verdict change; p90 as a reading); no CI/p contradictions in the text; the selection quantified; OL top speed's q 0.040 and MC SE 0.020 named as the weakest of the four. The machinery (pre-registration, BH plus Bonferroni, reliability ceilings, placebo matrix, shuffles, three identical reruns) is already at 10 level.
- **Writeup (10):** a concrete player in sentence one; correct figure numbering; at most two "X, not Y" contrasts; one main number per sentence in Findings; under 2,000 words with margin; every section ends on a use.
- **Data visualization (10):** a hero that shows the speed finding at thumbnail size with no raw/adjusted mismatch; titles no louder than their panels (Fig 4); a cover that says what the title says; optionally one ranked list or a real-play trace in the free slot.

## 11. For the next polish round
Re-check after the owners finish: word count (target ≤ 1,900 by `wc`), item count (8), N1-N3 fixed, F2-F5 present, Fig 1 dots, Fig 4 title, cover, notebook links and check cells. Then re-score.

---

# Round 2

2026-10-11 (US Central), Claude Opus 5.5. What I re-reviewed:
- `writeup/writeup.md` after the coordinator's F1-F14.
- The regenerated figures: fig1, fig3, fig4, fig7 and the cover. fig2, fig5 and Table 1 are unchanged.
- `docs/handoffs/viz.md`, section "Polish round 1".
- analysis.md: DB official r is now −.42, and Anderson's values are in section 8.

The notebook re-run is still in progress, so F19-F21 stay open. I edited nothing except this file.

## Verdict: PASS on content, conditional

Submission stays blocked until two things clear:
- The notebook gate: public notebook linked, check cells pass.
- R1 below: a one-line factual correction.

| component | round 1 | round 2 | why it moved / what still caps it |
|---|---|---|---|
| Football (30%) | 7 | **8** | Gains: the concrete Addison opening, the "first link of performance" framing, credit to prior work with a clear novelty line, the disagreement rule as a late-round/undrafted tiebreaker, and the OL role clause. Capped by the null outcome chain, which no rewording fixes. |
| Data science (30%) | 7 | **9** | Now disclosed: the pre-registration came after exploration; Deviation 7 (the 30-draw spread, OL q .055 → .040); p90 as "my reading"; the selection (232 of 510). The CI/p mismatch and the grid wording are fixed. One misstatement left (R1). |
| Writeup (20%) | 7 | **8** | Gains: a plain, concrete opening; figure numbering fixed; the "X, not Y" pattern down to two; overclaims gone. Capped by a tight word count and a few dense number sentences. |
| Data visualization (20%) | 8 | **9** | The new Fig 1 (speed-over-time traces plus adjusted dots, Addison "close to the line") reads at thumbnail and matches its caption. Fig 4 title fixed. The cover now states the finding. Three small text fixes left (R3-R5). |
| **weighted** | 7.2 | **8.5** | No component below 8. |

## Hard checks

| check | result |
|---|---|
| Word count | Raw `wc -w`: **1,962**. Body words without image and link markup: **1,899**. Kaggle probably counts rendered text, so expect about 1,900-1,960. **That is under the ~1,980 flag, but only 38 words from 2,000 by raw count.** R6 gives about 40 words of safety cuts. |
| Figures + tables | 7 images + 1 markdown table = **8** (limit: fewer than 10). PASS. |
| Tracking explicit | PASS. |
| Link to regular-season performance | PASS, with the strongest honest framing available: "a Combine number has to show up in a player's own game movement before it can win him a snap, so this is the first link of regular-season performance. I test the second link too." The limits section opens with "the first step of performance". |
| Notebook attached and public | **PENDING.** The Appendix still says `[link]`. F19-F21 are open. |
| Title / subtitle / cover | PASS. The subtitle now says "regular-season games". The cover headline "+0.5 mph on Sundays for every Combine mph" matches the pooled +0.53. The cover subtitle needs R4. Cover size (1800×945) is still unchecked against the Kaggle form; Dominic needs to look. |

## Number re-audit

I traced every number again to analysis.md or the CSVs. All match except these:

| # | writeup text | issue | source |
|---|---|---|---|
| R1 | "Across thirty alternative draws, DL, WR and DB held every time; OL top speed reached p < 0.05 in about half." | **Wrong for DB.** In the 30 draws, the share reaching p < .05 was DL 100%, WR 100%, **DB 93%** (28 of 30), OL 53%. DB's r stayed positive on every draw (range .22-.55), but "held" next to "p < 0.05" reads as significance. preregistration.md Deviation 7 has the same error ("held on every draw"). | notebook.md line 67; decision-log 2026-10-10 |
| R2 | "Every receiver loses speed on the trip." Fig 1 caption: "fastest play of one fixed 100-play sample (20.1 mph)" | **True, but not in analysis.md.** I checked `final_player_qualities.parquet`: game top speed is below Combine top speed for 57 of 57 WR, and for every player in every group. The 20.1 mph is in viz.md (v01 asserts it), not in analysis.md. | parquet; viz.md round 1 |
| ok | DB +0.47 vs +0.42 | Fixed. Matches CSV −0.4249 and Fig 5. | |
| ok | DL multi-drill +0.17 (p = 0.15); grid sentence "five reach p < 0.05 where about 1.2 would by chance, and all five survive BH" | Fixed. | |
| ok | OL q 0.055 → 0.040; MC error 0.011-0.021; 232 of 510; role control +0.35; receivers p90 +0.48; Anderson counter-case | All match. | |
| ok | "23.6 instead of 22.6 goes with about half a mph more" | 1 × 0.495 = 0.50. Correct. | |

## Figures, round 2

| fig | status | remaining issue |
|---|---|---|
| 1 hero | Much improved. Left: two Combine 40 traces against one game play, with dashed reference lines at 22.7 and 20.5 mph. Right: adjusted dots, Addison on the line, +0.50 [0.27, 0.69]. Matches the caption. | Optional: the two time axes start differently. The Combine clip starts at about 3 mph; the game play starts at the snap at 0. That invites an acceleration comparison the paper says is unreliable (R7). |
| 3 | Title now says "goes with". Numbers match. | none |
| 4 | Title fixed. | **R3:** the subtitle still states the p90 explanation as fact. The writeup now calls it a reading. |
| 7 | Anderson's values are asserted from the parquet. | **R5:** the footer cites "analysis.md section 8", which judges cannot see. |
| cover | States the finding. | **R4:** the subtitle "Its acceleration and braking numbers do not." has lost its antecedent, because the headline now starts with "+0.5 mph". |
| 2, 5, Table 1 | Unchanged and correct. | none |

## Round-2 fix list

| # | owner | now | replace with |
|---|---|---|---|
| **R1** (blocking) | C | "Across thirty alternative draws, DL, WR and DB held every time; OL top speed reached p < 0.05 in about half." | "Across thirty alternative draws, DL and WR top speed reached p < 0.05 every time and DB in 28; OL did in about half." Also fix the preregistration.md Deviation 7 bullet "DL, WR and DB top speed held on every draw" → "DL and WR top speed were significant on every draw, DB on 28 of 30 (93%)." |
| R2 | C | (analysis.md) | Add to analysis.md section 9: "Game top speed is below Combine top speed for every player in the sample (57 of 57 WR). The Fig 1 example play (week 3, 2023) peaks at 20.1 mph; it is the fastest play in draw 0." |
| R3 | V | Fig 4 subtitle: "The p90 statistic measures how often a player runs fast, which depends on his job, so DL, OL and DB drop there." | "DL, OL and DB drop under p90. My reading: p90 measures how often a player runs fast, which depends on his job." |
| R4 | V | Cover subtitle: "Its acceleration and braking numbers do not." | "The Combine's acceleration and braking numbers do not carry over." |
| R5 | V | Fig 7 footer: "Case players chosen by a fixed rule (analysis.md section 8)." | "Case players chosen by a fixed rule (see notebook): largest agreeing disagreement per group, at least 200 plays." |
| R6 | C | Word-count safety cuts (about 40 words) | (a) Fig 5 caption → "Figure 5. Tracked top speed vs the official 40 (sign flipped) against game top speed, same players." (−8)<br>(b) Delete "Five of six qualities fail." The heading already says it, and the sentence clashes with the WR turning lead. (−5)<br>(c) Limits: delete "The 2025 class supports direction only." It is already said under Fig 4. (−7)<br>(d) Data: "Game tracking contains only these rookies, not opponents or the ball, so I compare movement with movement: the player's Combine drill against his own regular-season snaps." → "Game tracking holds only these rookies, so I compare each player's Combine drill with his own regular-season movement." (−12)<br>(e) Method: "A second comparison asks what the tracked number adds beyond the matching official test and the NGS scores." → "I also test what tracking adds beyond the matching official test and NGS scores." (−5)<br>(f) Fig 2 caption: drop "in every group"; the figure title says it. (−3) |
| R7 | V (optional) | Fig 1 footer | Append: "Compare peaks only: the Combine clip starts after the first step." |
| F19-F21 | C / N | Notebook (open from round 1) | Replace `[link]` with the public notebook URL and attach the notebook. Mark legacy cell 13 (5 draws) as feeding the reference line only. Confirm the check cells pass on the re-run and that the run fits Kaggle's time limit. |

## Gate to Dominic
Ready for Dominic's read once R1 is fixed and F19-F21 clear. R2-R7 are polish and can go in the same pass. A third polish round is needed only if the notebook re-run changes a number the writeup quotes.
