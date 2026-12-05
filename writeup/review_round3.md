# Review round 3 (v2.1 writeup)

2026-10-11, US Central. Reviewer: Claude Opus 5.5 (claude-opus-5-5), acting as a judge panel of NFL team analysts and statisticians. Fresh read.

**Verdict: v2.1 is cleaner and more honest than v2, and the play-count correction is now a validated tool, not a curiosity. Score 7.35 (round 2: 7.05).** Almost every number checks out. What holds it back now is not correctness. Two of the new v2.1 claims (C1 and C2) are worded a notch louder than their evidence. Figure 4 is unreadable at embed width. And the paper still sells itself as a negative result.

Scope: I read writeup.md and all five linked PNGs (opened and inspected), review_round2.md, rules-summary.md, preregistration.md (Addenda A-C), analysis.md sections 13-14, the style guide, f06/f07/f08, and every `final_*.csv` the writeup quotes. I also checked f00_common.py and f01_qualities.py (ceiling, sampling, reliability step-up) and data-check.md (r 0.956). I ran read-only Python on the summary CSVs only. I did not run the notebook, changed no project file, and read no secrets or raw data.

---

## 1. Number check

Word count: 1,949 by `wc` excluding image lines. Items: 5 figures + 2 tables = 7 (limit: fewer than 10).

### Mismatches and mislabels

| # | line | sentence | problem | fix |
|---|---|---|---|---|
| N1 | 95 | "The 40's top speed repeats at 0.95 to 0.99 between attempts." | `final_reliability.csv` `rel_combine` (0.947-0.988) is Spearman-Brown stepped up to the **mean of two attempts** (f01 line 74, `sb(r)`). The single-attempt r is 0.90 to 0.98 (r = rel/(2−rel); C2's `r_raw_attempts` on its subsample: 0.90, 0.93, 0.92, 0.98). Line 79 compares this with C2's residual r 0.66-0.74, which is **single-attempt**, so the two sentences use different scales. | "repeats at 0.90 to 0.98 from one attempt to the next" (or keep 0.95-0.99 and say "for the mean of two attempts", then quote C2's `sb_mean2` 0.80-0.85 in line 79 for a like-for-like comparison). |
| N2 | 10 | "sensor top speed changes held-out error by +0.01 mph (95% CI −0.01 to +0.03)" | The number is right, but the sign reads backwards. The CSV `diff` is MAE(B0) − MAE(B1), so +0.01 means error **falls**. "Changes error by +0.01" tells a reader that error rises. | "lowers held-out error from 0.56 to 0.55 mph (difference 0.01, 95% CI −0.01 to +0.03)". |
| N3 | 81 | "held-out rank correlation 0.28 to 0.39" | This is a before/after (LCO Spearman B0 0.28 → B1 0.39), not a range. | "held-out rank correlation rises from 0.28 to 0.39 with the sensor". |
| N4 | 73 | "Sensor top speed and the 40 track game top speed almost equally (DL +0.47 vs +0.46, WR +0.52 vs +0.45, DB +0.47 vs +0.42)" | Correct values, but OL is left out (+0.37 vs +0.27, the largest gap). Fig 4 shows it, so a judge sees the omission. In all four groups the sensor is numerically ahead. | Add "OL +0.37 vs +0.27". Then the A2 bound does the work: "ahead in all four groups, but held out the gain is at most 0.03 mph". |
| N5 | 11 / Fig 5 | "rises about 1 mph from 100 to 400 plays" vs caption "0.8 to 1.6 mph" | Both correct but different statistics: 1.07 is the pooled median of per-player gains, and 0.84-1.58 are the median-curve gains. Fine as is. If challenged, the footnote should say which is which. | Optional: "about 1 mph (median player)". |

### Verified correct

Addison 22.7 / 20.5 / 20.1 / 19.6 mph. Pooled slope +0.528 [0.387, 0.666], n 232. WR slope +0.495 [0.271, 0.695]. 510 / 232 / 56-60 / 63-76. Tracked 40 r 0.956. Five of 24 pass BH. Dropping pick moves top-speed r by at most 0.050. LOCO min +0.237 (DL). Floor/no-pick/role max change 0.068. Placebo −0.019 to +0.194, all CIs span 0. Null band −0.30 to +0.29 ("about ±0.27" is acceptable). p90 WR +0.483 [0.238, 0.672], others ≤ 0.136. Tie test 143/274, 52% [41.2%, 62.5%], 15 lb 53%, 0.03 s 52%. LOO MAE 0.563 → 0.553, +0.010 [−0.009, +0.030], 0.030/0.563 = 5.3%. Bond / Burden / K. Williams. C2 0.66-0.74. OL 58% of ties. C1 primary .33 → .46, +0.130 [0.020, 0.216], DB .14 → .47, no pick +0.057 [−0.043, +0.139], 63% move 5+ places. Exposure r +0.30 to +0.55 vs −0.16 to +0.19. Fig 5 curve labels 0.84 / 0.99 / 1.16 / 1.58. 12 ruled out / 7 inconclusive (list matches `final_equivalence.csv`), 3 inconclusive in DL. DL multi-drill +0.17, p 0.152. Braking consistency 0.235-0.493, game reliability odd/even DL .57, OL .16, WR −.13, DB .18. Spearman-Brown factor 4.1-13.0. WR turning +0.427 [0.156, 0.630], Bonferroni p 0.022, p90 +0.17, 2025 +0.15. Mediation WR +0.098 [−0.052, +0.269]. Card: all 12 numbers match `final_c3_card.csv`. Fig 2 now prints the 90% CIs from `final_equivalence.csv`.

---

## 2. Round 2 items

### Section A

| # | status | one line |
|---|---|---|
| A1 | addressed | 41% to 62%. |
| A2 | addressed | "season" and "rookies" gone from writeup and Fig 5 ("players with 400+ tracked plays"). Addendum B text still says rookies, which is fine as a historical record. |
| A3 | addressed | Fig 5 labels are now the curve gains (+0.8 to +1.6), and the caption matches. |
| A4 | addressed | "between odd and even games". |
| A5 | addressed | Fig 2 prints 90% CIs, and the subtitle and footer say so. |
| A6 | addressed | OL +0.30 dropped from the pick-free section. |
| A7 | addressed | WR turning add-beyond claim dropped. |
| A8 | addressed | 0.24 kept (0.235 at 3 dp; unresolvable from the CSV, acceptable). |
| A9 | addressed | "SD of separation per SD of Combine top speed". |
| A10 | partly | The interval is added, but the new wording "+0.01" reads as an increase (N2). |

### Section D

| # | status | one line |
|---|---|---|
| D1 | mostly | Addendum C1 was written down before running, and it passed, so the result is now finding 3 with Fig 5's right panel. Two gaps: no named example of a rank move, and it is still not a co-headline (the title is the negative result). |
| D2 | mostly | A2 leads, the tie test's power is stated, and C2 was run. The C2 shared-error caveat is too soft (see section 3). |
| D3 | mostly | Fig 2: done (90% CIs, row renamed, n moved to the footer). Fig 3: 2025 row cut, title changed. Fig 4: axis fixed, held-out panel added. Fig 5: done. Fig 1 is still on adjusted axes: the caption explains y (19.6) but not x (about 22.2 vs 22.7 in the left panel), and there is no football context for the play beyond "week 3, 2023". |
| D4 | addressed | Slips fixed and the OL paragraph separated. Two new wording slips (N2, N3). |
| D5 | addressed | Card added (C3, pick-free, 80% LOO range). The "audit a suspect 40" use is in the use list. |
| D6 | not yet | The notebook `[link]` is still a placeholder (hard gate). Rendering at Kaggle width and the Kaggle word count are unchecked. |

---

## 3. f08_followups.py: code and honesty

**Bugs or leakage: none that change a number.**
- **Raw max (C1).** It drops plays above 12.0 yd/s. f01 sets those values to null, which gives the same maximum. Same REG, non-nullified, post-snap play table (a02) as f01. Same 232 players and same `design()` controls as f02.
- **C1 bootstrap.** Resamples players within group, and the mean of four is taken per replicate, as Addendum C specifies. `X[i]` resampled with the rows, so it is correct.
- **C1 descriptive rank move.** The "MEAN4" `share_move5` is the mean of the group shares, not a pooled share. Harmless; the writeup says "63% of players", which is close enough.
- **C2.** First two clean attempts per player, ordered as in f01; glitch starts excluded. The residual regression is refit inside each bootstrap replicate, which is correct. No leakage: games are not touched.
- **C3.** In-sample point prediction plus the 10th-90th percentile of LOO residuals. This is a reasonable 80% prediction range. No class term, as Addendum C specifies.

**C1 wording: louder than the evidence in two ways.**
1. **The headline bullet hides the failed sensitivity.** Finding 3 says "+0.13 in partial r, 95% CI 0.02 to 0.22" with no qualifier. Without pick it is +0.06 (−0.04 to +0.14), and the body says so. The pick control is defensible here, and the paper should say why: the game value is used after the draft, when pick is known. That differs from the pre-draft decision tests, where the paper drops pick. Say it in one clause; otherwise a judge sees pick in one test and not the other and calls it convenient.
2. **The mechanism is mis-attributed, and DB carries the result.** The four group differences are DL +0.07, OL +0.03, WR +0.09 (all CIs span 0) and DB +0.33. The DB raw maximum has the **weakest** link to playing time (r with log plays +0.30, against +0.52 to +0.55 elsewhere), yet DB gains the most. The DB raw maximum is also the noisiest statistic in the table: split-half reliability 0.17, against 0.37 for the fixed-sample value (`final_reliability.csv`). So most of the gain looks like averaging out one freak play, not equalizing snaps. Both are reasons a team should use the fixed sample. The writeup should name both and say the gain comes mostly from defensive backs. Suggested sentence: "The fixed sample does two jobs: it equalizes snaps, and it averages away a single outlier play. The second matters most for defensive backs, whose all-plays maximum barely repeats between odd and even games (0.17)."

**C2 caveat: not adequate yet.** Writeup line 79: "The sensor is not simply noisy: the part of its top speed the 40 does not explain repeats between attempts (r 0.66 to 0.74). That gap likely reflects how a 40 splits between start and top end, plus any error in the official time. Either way, it does not reach game top speed."
- Both attempt residuals subtract the **same** official time. Any error in that time enters both residuals identically and inflates their correlation mechanically. So the 0.66-0.74 cannot separate real top-end information from stopwatch error. "Plus any error in the official time" mentions the source but not the mechanism. A statistician will read "the sensor is not simply noisy" as a claim that C2 does not support on its own. What C2 does support: a single sensor reading is precise (single-attempt r 0.90-0.98), and its departure from the 40 is consistent.
- "Either way, it does not reach game top speed" is louder than A2 allows. The sensor is numerically ahead of the 40 in all four groups (N4), and the A2 bound allows up to 0.03 mph of held-out gain. Game top speed is itself only moderately reliable (fixed-sample split-half 0.37 to 0.79; DB 0.37), which caps any detectable increment.
- Suggested rewrite (about the same length): "A single sensor reading is precise, and its gap from the 40 repeats between attempts (r 0.66 to 0.74). Part of that repeat is the official time's own error, which both readings share, so this does not prove the sensor sees extra speed. Whatever the gap holds, it improves held-out game speed by at most 0.03 mph."
- An optional check that is not new endpoint fishing: residualize each attempt on **its own** tracked 40 time instead of the shared official time. The two residuals would then share no timing error. Post hoc, so label it as such. Only worth doing if the author wants to keep "not simply noisy"; the rewrite above makes it unnecessary.

---

## 4. Scores

| component | weight | score | one-line reason |
|---|---:|---:|---|
| Football | 30% | 6.5 | The play-count correction (validated against the Combine) and the 40-to-game card are real Monday tools, up from 6.0. The headline and title still lead with "adds little", and the C1 product rests mostly on DBs. |
| Data science | 30% | 7.8 | Three pre-registered addenda, held-out tests, equivalence bounds, and honest disclosure. Docked for the C2 inference, the C1 mechanism, and N1 (mean-of-two vs single-attempt reliability on one page). |
| Writeup | 20% | 7.7 | Answer first, ranked, nearly every estimate has a unit and interval, and it is clean on the style guide. Docked for two sign/range-confusing sentences (N2, N3), a thin "Why a team should care", and 1,949 words with no margin. |
| Data viz | 20% | 7.5 | Fig 2 and Fig 5 are now strong. Fig 4 text is about 6.5-7.5 px at an 800 px embed. Fig 1's adjusted x-axis is still unexplained, and Fig 3's title contradicts itself. |
| **Weighted** | | **7.35** | Round 2: 7.05. |

Realistic ceiling with the changes below: about 7.7-7.9. That is runner-up range. A finalist place needs the football framing (item 5) to land.

---

## 5. Remaining changes, ranked (each a few hours at most, existing data only)

1. **Rewrite the C2 paragraph (line 79) and fix N1.** Name the shared-error mechanism, drop "not simply noisy" or soften it, and replace "does not reach game top speed" with the A2 bound. Put both reliability numbers on one scale. 30 min. This is the single most attackable sentence for the statistician judges.
2. **Make C1 honest and sharper (finding 3, lines 11 and 89).** Add "(+0.06 without pick, not significant)" to the bullet, plus one clause on why pick is a fair control after the draft. Say the gain is mostly DB. Name both jobs of the fixed sample (snaps and single-play outliers), citing DB raw-max reliability 0.17 vs 0.37. 1 h. This turns a vulnerability into a second, better reason for the tool.
3. **Fix Fig 4 (fig8_stopwatch) for embed width.** It is 14.5 in wide with 9.5-10 pt text, so text is about 7 px at 800 px. Drop to about 11 in, or stack the panels as 2+1, and raise annotations to at least 11 pt. Raise all figure footers from 8.5 pt to at least 10 pt (they are about 6.5-8 px today in every figure). Rough embed heights at 800 px for 10 pt text: Fig 1 8.5 px, Fig 2 10 px, Fig 3 9.3 px, Fig 4 7.7 px, Fig 5 8.9 px. 1-2 h.
4. **Fix the three confusing sentences.** N2 (+0.01 sign), N3 (0.28 to 0.39), and add the CI to the 52% in finding 2 (style rule 3). Add OL to line 73 (N4). 15 min.
5. **Lead with the tool, not the null.** Retitle so the play-count correction and the 40 card share the headline, e.g. "Combine Top Speed Carries Into Games: Read It Off the 40, and Fix the Play Count". Add the D1 named example from existing C1 ranks: one high-snap player and one low-snap player whose ranks swap, labelled descriptive, in one sentence or in the Fig 5 footer. Replace the generic first paragraph of "Why a team should care" with the Monday use: every leaderboard maximum mixes speed with snaps. 1-2 h. This is the biggest Football lever left.
6. **Fig 1.** Either plot raw mph with the partial-regression slope, or add "x and y adjusted (residual + group mean)" to the axis labels so 22.2 vs 22.7 is explained. One line of play context (route or down) if it is a deep route. 1 h.
7. **Fig 3 title and caption.** Title: "The top-speed link survives every check except p90". The writeup caption lacks a takeaway sentence (style rule 13). 15 min.
8. **Word budget.** At 1,949 words, items 1-5 must be net zero. Candidate cuts: the p90 paragraph to one sentence (about 25 words); line 22's second sentence is repeated in line 73 ("without draft pick"); the appendix's last sentence (about 30 words; the notebook carries it); the "What this cannot claim" sentence about defensive backs (about 10 words).
9. **Optional, one sentence:** an attenuation note. Game top-speed split-half reliability is 0.37 (DB) to 0.79 (DL), which caps how much any Combine number can add. It explains the null without new analysis.

### Claims louder than the evidence
- "Fixing the count tracks the Combine better (+0.13 ...)" without the no-pick failure or the DB concentration (item 2).
- "The sensor is not simply noisy" and "it does not reach game top speed" (item 1).
- "a maximum over all plays rewards playing time", offered as the reason for the C1 gain. It is true descriptively, but the DB result says noise reduction is doing most of the work (item 2).

### Confusing sentences
- Line 10 "+0.01" (N2). Line 81 "0.28 to 0.39" (N3).
- Line 77: the tie paragraph packs five results and the Bond example into six sentences. It is readable, but it is the densest paragraph left.
- Line 63: "The placebo ... is near zero (−0.02 to +0.19 ...)". OL +0.19 is not near zero; say "small, all intervals spanning zero".

### Figure text at about 800 px
- Fig 4 (fig8): all annotation and tick text about 7-7.7 px, footer about 6.5 px. Unreadable.
- Every footer: about 6.5-8.6 px. The footers carry real content (Fig 2's verdict rule, Fig 5's no-pick result), so they need to be readable.
- Fig 2 cell intervals (10.5 pt) about 10.6 px. Acceptable.
- Fig 5 right-panel value labels (9.5 pt) about 8.4 px. Borderline.

### Style guide
- "I" throughout, no "we/our", no banned words (grep clean; "robust" appears only in a filename), no em dashes.
- Rule 3: the 52% in finding 2 lacks its CI in the bullet. p90 values other than WR lack intervals (acceptable as a range).
- Rule 13: the Fig 3 caption has no takeaway sentence.
- Rule 12: "Why I believe it" and "Acceleration, braking and cutting" still end on caveats (low priority).
- Named players: Bond now carries "One illustration, not evidence". OK.

### Competition-rule risks
- **Hard gate: the public notebook `[link]` is a placeholder.** The entry is not scored without it. Also confirm the notebook runs end to end on Kaggle and prints no raw tracking rows (CC BY-NC).
- **Word limit:** 1,949 by `wc`. Kaggle's counter may count the title, table cells and captions differently. Re-count in the Kaggle editor and keep a margin of at least 50 words.
- Figures/tables 7 (OK). Apache-2.0 (OSI, commercial use OK). Linkage gate met (Combine tracking → regular-season game speed). `final_tiebreak_pairs.csv` (names plus derived speeds) must stay out of any public dataset.
