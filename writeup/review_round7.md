# Writeup review, round 7 (v3.2, "Equal-Snap Speed Shows Who Plays Faster Than His 40")

2026-10-11, US Central. Reviewer: Claude Opus 5.5 subagent, round 7. Role: harsh independent judge panel (an NFL front-office analytics director and a tracking-vendor data scientist), Open Track rubric (Football 30, Data science 30, Writeup 20, Visualization 20).

Scope: `writeup/writeup.md` (v3.2), all seven referenced images (the GIF checked at frame 45 and frame 90 of 91), `review_round6.md`, `docs/preregistration.md` (Addenda D to G, deviations), `docs/style/style-guide.md`, the 15 result CSVs in the brief plus `final_scouting.csv` and `final_faster_than_timed_players.csv`, and scripts f09 to f12 and v10 to v15.

I ran one read-only exploratory script in the session scratchpad (`r7_checks.py`, seed 7, 2,000 permutations, 1,000 bootstraps). It reads `docs/handoffs` and `data/parquet/final_player_qualities.parquet` and writes nothing to the project. I did not touch `data/notebook_work` or the notebook files.

## Verdict

v3.2 lands the biggest round-6 upgrade. G1 splits repeatable game speed into three shares and adds a figure for it. The pre-draft rule now has a size in mph, and the sensor survives the 10-yard split. The repeat rates carry intervals and a base rate. The three overreaches from round 6 are gone or replaced by a direct test. Every number I checked in the text matches its CSV at the stated rounding.

What is left is narrower:
1. **The decomposition headline depends on how the four groups are weighted.** It is also missing two disclosures (D1 and D2 in section 3). The mean of group shares gives 58 / 7 / 35. Weighting groups by their covariance gives 65 / 7 / 28. Per-group shares fall outside 0% to 100% in up to 38% of bootstrap draws, and the paper does not say so.
2. **The "+0.53 per Combine mph" sentence still sits under "the official 40 sets the baseline".** It now also sits next to a larger "beyond the 40" slope (+0.57), which reads as a paradox.
3. **"Earlier picks were no faster" overstates a null** whose interval runs to +0.25.
4. **Two figure defects:** the Fig 4 footer is cut off at the right edge, and the GIF draws the two plays at different yard scales.
5. **The season-2 held-out null (F2) is no longer reported.** The sentence that replaced it uses the same-season held-out test (Addendum C).

Score: **8.23 / 10** (round 6: 7.95). Finalist range at the low end. The text-only fixes in section 6 take about an hour and are worth about +0.1 to +0.15.

## 1. Number check (writeup vs CSVs)

**Mismatches and misattributions**

| # | where | text | source | issue / correct |
|---|---|---|---|---|
| M1 | Fig 4 footer (image) | "...Each of seven added controls (role, pick, sensor, season pair, play counts, DB high-safety or d" | v13 render | **The footer runs off the right edge of the PNG.** The range (+0.38 to +0.45) is cut off and cannot be read. Wrap it onto a third line. |
| M2 | Fig 5 subtitle | "(114 players)" | final_decompose.csv n = 113 (29+26+27+31) | Should be **113 players**. The footer says "One player without a tracked 40 dropped". f12 drops on a missing sensor value (`c_mph`), so write "one player without a sensor top speed dropped". |
| M3 | Findings, "What the Combine sees", ¶1 | "Before the draft, the official 40 sets the speed baseline: each mph of Combine top speed goes with +0.53 game mph (95% CI 0.39 to 0.67; 232 players)" | final_scouting.csv POOLED 0.5281 (0.3871 to 0.6658) | The value is right, but it is the slope on **sensor** top speed, pooled, with no 40 in the model. The round-6 attribution problem is half fixed ("Combine top speed" is still ambiguous next to "the official 40"). It is also a POOLED estimate, while the next paragraph's +0.57 is a mean of four (MEAN4) slope *holding the 40 fixed*. A reader sees the sensor worth more after the 40 is held fixed than before. The CSV has the 40's own slope: **+0.26 game mph per 0.1 s faster (95% CI 0.18 to 0.35; 232 players)**. Use that one (text in section 6). |
| M4 | Findings, "Fixed exposure", ¶2 | "r 0.63 vs 0.61; difference 95% CI −0.11 to +0.07" | F4 D1 FIX1 vs p95_1 = −0.0207 (−0.1094 to +0.0682) | The CI is for equal-snap minus p95. The sentence names p95 first, so the reader takes it as p95 minus equal-snap (+0.02, −0.07 to +0.11). Write "equal-snap minus p95: −0.02 (95% CI −0.11 to +0.07)". |
| M5 | "How a team can use it", bullet 2 | "rank ... by equal-snap or 95th-percentile speed ... A gap beyond ±0.5 mph kept its sign for 73% to 81%" | G3 rows | 73% and 81% are for **equal-snap** residuals only. No p95 repeat rate was computed. Either drop "or 95th-percentile" from the sentence that carries the rates, or say the rates are for equal-snap speed. |

**Verified exactly at the stated rounding.**
- **Hook and three tests.** Hook: 4.65 vs 4.45 s; sensor 21.887 vs 21.961 mph (0.07 apart); Kinchens +0.963 / +0.799 ("0.8 to 1.0"); Bishop −1.109 / −0.682 ("0.7 to 1.1"). Test 1 +0.13 (0.02 to 0.22; 232). Test 2 +0.16 (0.07 to 0.24; 136). Test 3 +0.42 (0.23 to 0.59; 114); raw +0.20 (−0.01 to +0.43).
- **G1 shares and the raw-maximum section.** 58% (41% to 83%), 7% (0% to 22%), 35% (7% to 49%). Their sum is 1.000. DB 0.43 and OL 0.51 are the largest game-only shares. Fig 2: gains 0.84 / 0.99 / 1.16 / 1.58 ("0.8 to 1.6"). Exposure r +0.30 to +0.55 vs −0.16 to +0.19. 63% moved five or more places.
- **Fixed exposure.** DB 0.14 → 0.47. No-pick +0.06 (−0.04 to +0.14). D1 mean r 0.59 vs 0.43 (recomputed from the corr rows: 0.592 vs 0.434). Group gains +0.09 / +0.18 / +0.12 / +0.24; DL and OL intervals include zero. Raw target +0.04 (−0.07 to +0.13). p95 0.63 vs 0.61.
- **Repeat.** 114 of 177. E1 groups +0.53 / +0.40 / +0.29 / +0.47. p95 E1 +0.60 (0.44 to 0.74). Seven controls 0.3848 to 0.4450 ("+0.38 to +0.45"). DB high-safety 0.45, deep-zone 0.46. G4 +0.05 (−0.13 to +0.25). G3 73% (54% to 86%) of 26 at +0.56; 81% (63% to 92%) of 27 at −0.53. Base rate 61%. WR 2 of 4.
- **Sensor and card.** G2 +0.57 (0.19 to 0.90) and 0.15 per SD. F1 +0.37 (0.15 to 0.52). Split-held +0.35. Season 2 +0.20 (0.01 to 0.40). Held-out 0.56 → 0.55, CI −0.01 to +0.03 (final_heldout POOLED). Ties 52% (41% to 62%). All 16 card-table values.
- **Transfer map.** 12 ruled out and 7 inconclusive (recounted from final_equivalence). Weakest top-speed link 0.37. WR turning +0.43. Braking 0.24 to 0.49 vs 0.95 to 0.99. p90 WR +0.48, others ≤ 0.14.
- **Data.** 510 prospects. 2,000 bootstraps.

**Limits.** `wc` gives 1,831 words including markdown and the table; prose alone is about 1,700. That is under 2,000 but leaves only about 170 words for additions, so every fix below is written to be word-neutral or to cut. There are six PNGs, one GIF and one table: eight visuals, under the limit of fewer than 10. I found no em dashes, no banned words, no "we" or "our". "Robustness checks" is the allowed named-check use.

## 2. Did the round-6 fixes land?

| round-6 fix | status | note |
|---|---|---|
| 1. Variance split (G1) + figure | **Landed** | Exact identity checked in f12 (`assert abs(f1 + g - c) < 1e-8`). Fig 5 is clear. Weighting and the share bounds are not disclosed (D1, D2). |
| 2. Remove three overreaches | **Landed, one new soft spot** | "Did not price it" was replaced by the direct G4 test. The role bullet now says "this paper does not test which role pays". "A trait, not noise" is gone. "Every confound" became a range. The new G4 sentence, "earlier picks were no faster than their 40 predicted", turns a wide null into a negative claim (O1). |
| 3. Pre-draft size + split | **Landed** | +0.57 mph per sensor mph, 0.15 per SD, +0.35 beyond the split. Missing: the CI on 0.15 (0.05 to 0.21), and what one SD of sensor speed is in mph (about 0.26). |
| 4. p95 in the open | **Mostly landed** | "Teams tracking the gap may prefer that version" is honest. The title still sells equal-snap speed, and Fig 3 has no p95 marker. Acceptable as is. |
| 5. Figure fixes | **Mostly landed** | Hero plays are now in bounds. "Pair chosen by hand" is in the caption and footer. GIF re-rendered at 1,350 px with sensor speeds. Still open: Bishop is the most extreme sensor case (31st of 31 DBs, round-6 overreach 6) and is not disclosed. New: the Fig 4 footer is cut off (M1) and the GIF scales differ (V2). Fig 4 labels are still crowded. |
| 6. Persistence intervals + attributions | **Landed except M3** | Wilson intervals and the 61% base rate are in, and "(114-player sample)" is added. The +0.53 attribution is only half fixed. |
| 7. Weekly use | **Not done** | Still the largest Football gap. |
| 8. End sections on a use | **Not done** | "A raw maximum..." ends on two names. "Fixed exposure..." ends on a measure preference. "Playing faster..." ends on "Receivers are the weak spot". "Why top speed" ends on a p90 fact. |

### Remaining overreach or misleading sentences

- **O1.** "Draft position did not line up with it either: earlier picks were no faster than their 40 predicted (partial r +0.05, 95% CI −0.13 to +0.25)."
  - The CI allows modest pricing (+0.25). The sample is also selected on playing time: only players with 100+ plays in two straight seasons are in it, and few late picks survive that filter. The selection restricts the pick range and weakens any link to pick.
  - Round 6's exploratory version (log pick, undrafted imputed) found WR −0.41, which means earlier picks played faster. G4 (undrafted flag held fixed) finds WR +0.15. The direction depends on how undrafted players are handled.
  - The preregistered reading is "no evidence it was priced", not "not priced".
- **O2.** "A third of repeatable game speed is invisible at the Combine" (Fig 5 title) and "35% ... shows only in games".
  - The split uses three Combine inputs: the 40, size and sensor top speed. Shuttle, cone and the sensor drill qualities are not in it.
  - "Game-only" is the persistent residual. It includes anything that stays fixed from season 1 to season 2: the same team, scheme, coverage role and play-caller. The role controls cover part of this. Team is not controlled.
- **O3.** "Three planned tests decide whether it helps ... 3. It makes 'faster than timed' repeatable."
  - The planned verdict in Addendum E is E1 > 0 on equal-snap speed. The raw-max comparison was a **descriptive contrast**.
  - Fig 3 panel 3 shows that contrast (+0.22, 0.01 to 0.41) under the title "Equal snaps beat the raw maximum on three planned tests". Its lower bound is 0.01.
  - Say "two planned tests and one planned contrast", or keep "three planned comparisons".
- **O4.** "At 0.15 mph per standard deviation, the expected cut in forecast error is a few hundredths of a mph...: held-out error moves from 0.56 to 0.55 mph".
  - That held-out test (Addendum C, 232 players) is a same-season leave-out, not a forecast.
  - The preregistered forecast test, F2 (season 2, 113 players), gives 0.622 vs 0.623 mph, gain −0.001 (95% CI −0.03 to +0.03), and the writeup no longer reports it.
  - Leaving out a preregistered null while keeping a friendlier test is the selective-reporting flag a quant looks for, even when it is accidental. Report both. They agree: the gain is too small to detect.
- **O5.** The hero pair. Bishop has the lowest sensor-beyond-40 reading of the 31 DBs (round-6 finding). "Chosen by hand" is disclosed, but how extreme the pick is, is not. One clause fixes it.

## 3. Statistical attack, round 7 (focus: G1)

Read-only checks in `r7_checks.py` (exploratory, not preregistered).

**Is the exact split interpreted correctly?**
- With OLS on the same regressors in both seasons, cov(FIX1, FIX2) = cov(fit1, fit2) + cov(res1, res2) exactly. The cross terms vanish because each season's residual is orthogonal to X, and the other season's fitted values are linear in X.
- The "added by the sensor" share is the change in fitted covariance between the nested models, so the three parts sum to one by construction.
- Reading cov(FIX1, FIX2) as "what repeats" is right under a trait-plus-independent-season-noise model. In that model the covariance equals the variance of the persistent part, and the shares are shares of persistent variance (ICC-style).
- Two limits to the reading. Season-specific coefficients (b1 ≠ b2) are allowed. Persistent context (O2) counts as "repeat".
- The text gets the core reading right ("of what repeats"). A judge will want the model stated in one clause.

| # | attack | severity | finding | what to do |
|---|---|---|---|---|
| D1 | **Weighting of groups.** MEAN4 is the mean of four group ratios. A group with a small, noisy denominator (OL, r12 = 0.47) carries the same weight as DL (r12 = 0.80). | **Medium-high** | Covariance-weighted shares: **65% / 7% / 28%** vs the reported 58% / 7% / 35%. The "a third" headline sits at the high end of the two weightings. | Text-only. One clause: "(weighting groups by how much they repeat: 65%, 7%, 28%)". Optional: preregister the covariance-weighted version as a sensitivity in a deviation note and rerun f12. |
| D2 | **Shares can be negative or exceed 1 per group, and this is not disclosed.** The point estimates are all inside 0% to 100%, but the bootstraps are not. | **Medium** | Per-group 95% CIs: OL seen −10% to 102%, game-only −8% to 97%. WR seen 40% to 121%, game-only −30% to 54%. Share of bootstrap draws with any share outside 0 to 1: DL 8%, **OL 38%, WR 35%**, DB 11%. Fig 5 shows group bars with no intervals, and the text ranks groups ("DB and OL have the largest game-only shares"). | Text-only. Add to the Fig 5 footer: "Group shares are not bounded by 0 and 100%; OL and WR group intervals run past both ends, so only the mean of four carries an interval." Soften the ranking sentence (section 6). |
| D3 | **Overfitting in an in-sample split (3 to 4 regressors on 26 to 31 players).** In-sample OLS moves part of the correlated residual into "seen". | Low (checked; it holds) | Shuffling the 40 and size jointly within group gives a chance "seen" share of **11% on average** (95th percentile 21%). Cross-fitted (leave-one-out) fitted values give **58% / 6.5% / 35.5%**, almost the same as the reported split. The overfit share is real in principle but small here. | Optional one clause in the notebook: "cross-fitted shares match within 1 point". It answers the quant before the question is asked. |
| D4 | **Is the sensor's 7% above chance?** Any added regressor picks up some residual covariance in-sample. | Low-medium | Permuting the sensor within group: null mean share **1.7%**, 95th percentile 6.1%, observed 6.7%, **permutation p ≈ 0.04**. Cross-fitted sensor share 6.5%. So about 5 points of the 7 are signal. The bootstrap lower bound of 0.2% is not a null test, because the in-sample share is biased above zero. | Text-only option: "7% (95% CI 0% to 22%; about 2 points would appear by chance)". Or keep 7% and lean on F1 for the significance claim, which is the right test. |
| D5 | **The sensor slope paradox (M3).** Pooled +0.53 per sensor mph without the 40, MEAN4 +0.57 with the 40 held fixed. | Medium (confuses a reader) | By group without vs with the 40: DL 0.51 → 0.42, OL 0.46 → 0.80, WR 0.50 → 0.52, DB 0.70 → 0.54. The rise comes from OL (collinearity with the 40), plus mixing POOLED with MEAN4. | Use the 40's slope (+0.26 per 0.1 s) for the baseline sentence and keep +0.57 for the sensor (section 6, fix 2). |
| D6 | **G4 depends on undrafted handling and survivor selection** (O1). | Low-medium | WR flips from earlier-pick-faster (r6 exploratory, −0.41 on log pick) to +0.15 under G4. | Text-only softening (section 6). |
| D7 | **The 0.15 mph per SD has no interval and no mph anchor.** | Low | G2 per-SD CI 0.05 to 0.21. One SD of sensor speed beyond the 40 ≈ 0.146 / 0.569 ≈ **0.26 sensor mph**. | Text-only: "about 0.15 game mph (95% CI 0.05 to 0.21) per 0.26 mph of sensor speed beyond the 40". |
| D8 | **F2 omitted** (O4). | Medium (selective-reporting optics) | F2 MAE 0.622 vs 0.623, gain −0.001 (−0.03 to +0.03), 113 players. | Text-only. Add one clause. |
| D9 | Team and scheme persistence inside "game-only" (O2). | Medium (football) | There is no team column in the E sample, so I could not run a changed-team check. | Text-only now. A check on players who changed teams between seasons is new analysis and probably too small a sample. |

Nothing here overturns D1, E1, F1 or G1. G1 holds up under cross-fitting and a permutation null. The issues are disclosure and weighting, not the identity.

## 4. Story, football value, figures, prose

**Story.** The arc now closes: scout phrase → exposure problem → fixed-exposure fix → the gap repeats → where the repeat comes from (58 / 7 / 35) → card table → uses. Fig 5 is the strongest new piece. The line-13 summary gives three shares with no intervals. Keep it short, but add "(intervals below)" or the 35% CI there.

**Football value (30%).** Better. The pre-draft nudge is now in mph per SD, and the after-season-1 flag carries intervals and a base rate. Still missing:
- **No in-season or weekly use.** The rubric names weekly cadence, and everything here is draft or offseason.
- **No outcome link.** The limits section is honest about it, but a director still asks what +0.5 mph buys a DB.
- **"Game-only" can be team or scheme as well as player** (O2). An analytics director will raise this first, because players rarely change teams between seasons 1 and 2.

**Novelty.** The decomposition makes the contribution clear. The paper now measures how much repeatable game speed the Combine cannot see, which is the "prove it is a skill" pattern past winners used.

**Figures (20%).**

| figure | assessment | fixes |
|---|---|---|
| Fig 1 (hero) | Strong. In-bounds plays, sensor speeds in the titles, "pair chosen by hand" in the footer. | Small layout issues: Bishop's panel title sits right on the top field's lower edge, and the colorbar touches the bottom field. |
| GIF (V2) | 1,350 px, sensor speeds and gaps in the titles, real speed. **The panels use different yard scales.** Kinchens' panel is about 108 px per 10 yards, Bishop's about 72 px. In an animation about speed, equal on-screen motion should mean equal real speed. | Use one yards-per-pixel scale: crop both to the same window size around each play. |
| Fig 2 | Clear. No change needed. | — |
| Fig 3 | Clean. | Panel 3 is a planned descriptive contrast shown under "three planned tests" (O3). Retitle: "Equal snaps beat the raw maximum in all three planned comparisons". |
| Fig 4 | Best evidence plot. | **Footer cut off (M1).** Watts, Suamataia, Battle and Kinchens labels are crowded around (1, 1) to (1.3, 1.5). On the right panel one grey dot (about −1.0, 2.6) sits under the "partial r +0.20" annotation. |
| Fig 5 | Clear, with direct labels and mean-of-four CIs in the legend. | Fix M2 (113 players). Add the share-bounds note (D2). Title: "About a third of repeatable game speed is invisible to the 40, size and sensor" (O2). Optional: whiskers on the mean-of-four bar. |
| Fig 6 | Good audit tile. | The title says "shows up on Sundays" while the caption says "reaches games". Minor. |

**Prose (20%).**
- **Voice rules hold.** "I" throughout, no em dashes, no banned words, answer-first headings.
- **Findings is still dense.** "What the Combine sees" has about 15 estimates in two paragraphs.
- **Rule 12 (end on a use) is still unmet in four sections** (section 2, row 8).
- **Two "not X" contrasts:** "The finding is fixed exposure, not one formula" and "how fast a player gets..., not whether speed wins snaps". Both carry content, so they are acceptable. Do not add a third.
- **Rule 3 gaps (no interval on the estimate):** the line-13 shares, "+0.35 with the official 10-yard split" (CI 0.12 to 0.52), "0.15 mph per SD" (0.05 to 0.21), and the D1 levels 0.59 vs 0.43.

## 5. Scores

| component | weight | round 6 (v3.1) | round 7 (v3.2) | why it moved |
|---|---|---|---|---|
| Football | 30% | 7.7 | **8.0** | The pre-draft rule now has a size in mph, the repeat flag carries intervals, and the split tells a scout how much the Combine can and cannot see. Docked for no weekly use, no outcome link, and team or scheme possibly inside "game-only". |
| Data science | 30% | 7.9 | **8.3** | G1 is exact and holds under cross-fitting and a permutation null. The split survives (G2). The pricing test is direct (G4). Docked for the weighting sensitivity (35% vs 28%), undisclosed share bounds, the omitted F2 null, the POOLED vs MEAN4 slope mix-up, and an overstated G4 reading. |
| Writeup | 20% | 8.3 | **8.4** | One coherent story under the limit, and round-6 overreaches removed. Still dense, four sections end on facts rather than uses, and a few main estimates lack intervals. |
| Visualization | 20% | 8.1 | **8.3** | The new decomposition figure is strong, the hero plays are fixed and the GIF is upgraded. Docked for the truncated Fig 4 footer, mismatched GIF scales, the 114 vs 113 subtitle, and no group intervals on Fig 5. |
| **Weighted** | | **7.95** | **8.23** | 0.3·8.0 + 0.3·8.3 + 0.2·8.4 + 0.2·8.3 |

## 6. Ranked fixes

| rank | fix | type | impact |
|---|---|---|---|
| 1 | **Fig 4 footer (M1) and Fig 5 subtitle and footer (M2, D2, O2).** Re-render: wrap the Fig 4 footer onto three lines. Fig 5 subtitle "(113 players)". Fig 5 footer: "One player without a sensor top speed dropped. Group shares are not bounded by 0 and 100%; OL and WR group intervals run past both ends, so only the mean of four carries an interval." Fig 5 title: "About a third of repeatable game speed is invisible to the 40, size and sensor". | Figure text only | Viz +0.1. A cut-off footer is the first thing a judge sees. |
| 2 | **Replace the baseline sentence (M3, D5).** Replace "Before the draft, the official 40 sets the speed baseline: each mph of Combine top speed goes with +0.53 game mph (95% CI 0.39 to 0.67; 232 players), holding size, class and pick fixed." with: **"Before the draft, the official 40 sets the speed baseline: each 0.1 s faster goes with +0.26 game mph (95% CI 0.18 to 0.35; 232 players), holding size, class and pick fixed."** | Text-only | DS +0.05, Writeup +0.05 |
| 3 | **Disclose weighting and bounds in the G1 sentence (D1, D2).** After "...and 35% (7% to 49%) shows only in games." add: **"Weighting groups by how much they repeat gives 65%, 7% and 28%."** Replace "Defensive backs and offensive linemen have the largest game-only shares." with: **"Group shares are noisy; offensive line and receiver intervals run past 0% and 100%."** | Text-only | DS +0.1 |
| 4 | **Report F2 next to the Addendum C held-out test (O4, D8).** Replace "held-out error moves from 0.56 to 0.55 mph (gain 95% CI −0.01 to +0.03)" with: **"held-out error for game speed moves from 0.56 to 0.55 mph (gain 95% CI −0.01 to +0.03), and for season 2 it stays at 0.62 mph (−0.03 to +0.03)"**. | Text-only | DS +0.05 (selective-reporting risk removed) |
| 5 | **Soften G4 (O1).** Replace "Draft position did not line up with it either: earlier picks were no faster than their 40 predicted (partial r +0.05, 95% CI −0.13 to +0.25)." with: **"Draft position shows no clear sign of pricing it: with the 40 and size fixed, earlier picks played only slightly faster in season 1 (partial r +0.05, 95% CI −0.13 to +0.25)."** | Text-only | DS +0.05 |
| 6 | **Name what "game-only" contains (O2, D9).** In "What this cannot claim", replace "Opponents are not tracked, so play design explains part of any single play's speed." with: **"Opponents are not tracked, and most players stayed on one team for both seasons, so the game-only share mixes the player with his team's scheme and role."** | Text-only | Football +0.1 (pre-empts the director's first question) |
| 7 | **Fix the planned-test framing (O3).** Line 7: "Three planned tests decide whether it helps:" becomes **"Three planned comparisons decide whether it helps:"**. Fig 3 title: "Equal snaps beat the raw maximum in all three planned comparisons". | Text + figure title | DS +0.03 |
| 8 | **Intervals and anchors on the pre-draft size (D7, M4, M5).** "about 0.15 mph per standard deviation" becomes **"about 0.15 game mph (95% CI 0.05 to 0.21) per 0.26 mph of sensor speed beyond the 40"**. "+0.35 with the official 10-yard split also held fixed" becomes **"+0.35 (0.12 to 0.52) with..."**. M4: "difference" becomes **"equal-snap minus p95 −0.02, 95% CI −0.11 to +0.07"**. M5: "rank young players by equal-snap speed minus the 40's prediction (95th-percentile speed repeats even more)". | Text-only | Writeup +0.05 |
| 9 | **GIF on one yard scale (V2)**, plus the Fig 4 label spacing and the right-panel dot under the annotation. | Figure only | Viz +0.1 |
| 10 | **End sections on a use (rule 12).**<br>"A raw maximum..." ends with: "Any leaderboard that mixes 136-play reserves with 2,000-play starters needs a fixed play count before it ranks anyone."<br>"Playing faster..." ends with: "Outside receivers, a ±0.5 mph gap after season 1 is a flag worth carrying into year 2."<br>"Why top speed" ends with: "Combine time is best spent on the sprint; the drill qualities do not carry." | Text-only | Writeup +0.05 |
| 11 | **Disclose the hero extreme (O5).** Add to the Fig 1 caption: "Bishop has the lowest sensor reading beyond his 40 of the 31 defensive backs." | Text-only | Protects credibility |
| 12 | **One in-season use** (first-half vs second-half stability of equal-snap speed, 50-play floor, preregistered). | **New analysis** | Football +0.2 if it holds. The only fix here that needs new analysis. |

**Word budget for fixes 2 to 11:** about +90 words, against roughly 170 available. To stay well clear of the limit, cut "For defensive backs alone, high-safety or deep-zone coverage share leaves their +0.47 at +0.45 and +0.46." (19 words; already in the Fig 4 footer list) and the braking-reliability sentence in "Why top speed" (19 words).

If fixes 1 to 11 land, I expect about **8.35 to 8.45** (Football 8.1, DS 8.5, Writeup 8.5, Viz 8.5). Fix 12 would push Football toward 8.3.

## Notes on what I did and did not do

- **Exploratory script:** `C:\Users\DomBa\AppData\Local\Temp\claude\C--Users-DomBa-DOM-3-Kaggle-nfl-big-data-bowl-2027\962e35c3-d76d-4764-9a68-23f3273cdf45\scratchpad\r7_checks.py`. It covers group weighting, the permutation nulls for the sensor and "seen" shares, cross-fitted shares, and bootstrap share bounds. None of it is preregistered. Numbers from it (65/7/28, the 1.7% null, 38% out-of-bounds draws) need a deviation note and a rerun in project code before they go into the writeup.
- **GIF frames** were saved to the same scratchpad (`r7_gif_mid.png`, `r7_gif_last.png`).
- **Not done:** no Kaggle upload, no CLI, no secrets read, no data copied out of `data/`. This file is the only project file written.
