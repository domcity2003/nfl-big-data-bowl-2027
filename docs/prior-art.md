# Prior art: Big Data Bowl winners, Combine research, and the 2027 field so far

2026-10-10 (US Central), Claude Opus 5.5 (prior-art agent). Read only. Nothing posted, signed in to, or accepted anywhere. Kaggle cookie banner left alone (it only offers "OK, Got it"; not clicked).

## The answer in five lines
1. Recent winners share one shape: a vivid single play up top, one new process metric, shrinkage or variance decomposition to prove it is a skill, a named-player leaderboard, and about 2,000 words with 7-10 visuals.
2. The 2027 field is already crowded on **all three of our pitched ideas** (DL get-off, OL mirror vs pressure, WR cut vs separation). Four days in there are about 125 public notebooks, and the careful ones report **nulls or small gains** for exactly our ideas.
3. Public research says official Combine tests predict draft slot better than NFL performance; correlations with NFL outcomes are mostly r = 0.2-0.3, before controlling for draft pick. "The 40 predicts nothing" is old news and should not be our finding.
4. Public notebooks already show the tracking data has traps: the tracked first 10 yards do not match the official 10-yard split (r = 0.28), WR braking does not repeat from drill to drill, `dis` in combine tracking is wrong, `a` is unsigned, and 2024/2025 exports differ.
5. Best openings: (a) a reliability-corrected "transfer map" of which Combine movement qualities show up in the same player's game tracking, (b) a physics acceleration-speed profile ("engine curve") measured in both places, (c) development: which Combine movement predicts who improves from rookie year to year two.

---

## 1. What the winners looked like

Word counts are my counts of body text by section (lists included, code and captions excluded), so treat them as roughly ±10%. Figure counts are rendered images over 250 px, plus tables.

### 2026 (Kaggle Writeups format, 2,000-word cap; theme: player movement while the ball is in the air)
Winners page: https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/hackathon-winners. Tracks: University (3 finalists), Broadcast Visualization (2 finalists), one Grand Prize.

| entry | track / result | question | structure and words | visuals | why it worked (my read) |
|---|---|---|---|---|---|
| [Ghostbusters](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/ghostbusters-back-off-man-im-a-data-scientist) (Lucca Ferraz, Rice) | University finalist, **Grand Prize** | Regardless of the catch result, did the defender put himself in the best spot while the ball was in the air? | Intro 324 (opens on one Burrow-to-Higgins play) / Method 880 (ghost defenders, catch-prob model, credit, mixed model) / Results 610 (ICC table, leaderboard, team plot) / Discussion 254 incl. limits. About 2,050 total | 6 static figures + 1 GIF + 1 table | Built on published work (Yurko et al. "NFL Ghosts"), separates process from outcome, uses a **mixed model with player random effects** and reports how much variance is skill (ICC), names real players on the leaderboard, admits limits in a short paragraph. Playful acronyms (SLIME, ECTOPLASM) but the stats are serious. |
| [Visualizing Contested Space](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/new-writeup-1763346815984) (aVelank) | University finalist | How much (not just who) owns each patch of field after the throw? | Abstract 45 / Intro 288 / Method about 1,000 across physics time-to-reach, tackle-probability fields, YAC / Coaching uses 490 / Conclusion 142. About 2,000 | 9 figures, numbered and captioned | Physics-based motion model, a new diagram type, and a dedicated "for coaching" section (failure diagnosis, alignment, ball-in-air decisions). |
| [Path Against The Pass](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/new-writeup-1765813974702) (DotData) | University finalist | What if the defender had taken the straight line to the ball? | Seven numbered sections: Intro 163 / Data 482 / Model 244 / Results 174 / Viz 424 / Player eval 374 / Conclusion 204. About 2,100 | 7 figures + 2 GIFs | Simple counterfactual anyone can picture; player evaluation section. |
| [The Decision Point](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/the-decision-point) (Csthompsos; BYU team) | Broadcast Viz finalist | Where should the DB have gone once the ball was thrown? | Intro 293 / Methods 377 / Results 319 / Conclusion 288. About 1,300 (well under cap) | 10 visuals incl. interactive/animated | One reusable visual, narrow scope (only out routes), reuses Burris (BDB 2019) reachable-region physics. |
| [Dynamic Completion Probability](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/writeups/new-writeup-1766008515218) (Aditya Palepu) | Broadcast Viz finalist | How does completion probability change from release to catch? | Abstract 118 / Intro 157 / Methods 360 / Case study 238 / Applications 110 / Conclusion 126. About 1,250 | 7 figures + 2 tables | Graph attention network, but explained through one Josh Allen throw; reports AUC with a temporal split. |

No public judges' comments for 2026. The NFL page only lists the winner and that club analytics staff judge.

### 2025 (Kaggle notebook format; theme: pre-snap behavior)
Source of finalist list: NFL release reposted at https://www.webwire.com/ViewPressRel.asp?aId=334373. Winner per NYU and SumerSports: Bajaj and Sandwar.

| entry | track | structure and words | visuals | why it worked |
|---|---|---|---|---|
| [Exposing Coverage Tells in the Presnap](https://www.kaggle.com/code/smitbajaj/exposing-coverage-tells-in-the-presnap) (Bajaj, Sandwar, NYU) | Undergrad, **overall winner** | Intro (one Rodgers play, a QB quote) / Model and accuracy, benchmarked against the Amazon-NFL model / An interactive "digital whiteboard" / Team-specific tells / Conclusion / Future work / Appendix. About 2,100 words | 3 static + embedded video/animations + an interactive tool | Built directly on public prior work (SumerSports framework, Amazon-NFL paper), turned the model into **a tool a QB or coach would use in film study**, and broke results down by team. |
| [Safety Entropy](https://www.kaggle.com/code/colejacobson/safety-entropy) (Brill, Jacobson, Lipitz, Pipping) | Metric finalist | Motivation from a talk with an ex-NFL QB / careful data filters / model, validation / entropy metric / film study / featurized tells / conclusion. About 2,000 | 10 figures | One clear football question (can the QB read the safeties?), sound validation, film study to confirm. |
| TendenciQ (Steinberg, Fleishman, Soriano, Ferraz), Under Cover 2 (Sarah Pollack), Ben Wendel (coaching) | finalists | not read in full | | |

Ron Yurko's review of 2025 entries (https://statthinksportsanalytics.substack.com/p/thoughts-on-big-data-bowl-2025) is the closest thing to public judging criteria. His recurring complaints: no base rates, no simple baseline (e.g., lasso logistic), no uncertainty (no SEs across folds), overclaiming from small, non-independent samples, pointless 3-D graphics. What he praised: what the entry **does** with the model, not its accuracy.

### Earlier winners (one line each)
- **2024 (tackling)**: [Uncovering Missed Tackle Opportunities](https://www.kaggle.com/code/matthewpchang/uncovering-missed-tackle-opportunities) (Chang, Dai, Jiang, Cheng). Defined a new mistake class ("missed tackle opportunity") from a 9-feature XGBoost tackle probability; per-play probability-over-time chart; leaderboard. About 2,870 words, 9 figures, 2 tables. Other finalists: Momentum-Based Fractional Tackles (Nguyen, Jiang, Ellingwood, Yurko), Pull the Plug, No Edge No Chance, Set a Framework to Evaluate Edge Setters. List: https://www.nfl.com/news/nfl-announces-finalists-for-sixth-annual-big-data-bowl
- **2023 (linemen, pass rush and pass block; the most relevant theme for us)**: [Between the Lines: How Do We Measure Pressure?](https://www.kaggle.com/code/hassaaninayatali/between-the-lines-how-do-we-measure-pressure) (Inayatali, White, Hocevar, Toronto). Continuous pocket pressure per frame, survival analysis for pocket "life expectancy", surplus pressure per DL. About 1,900 words, 7 figures, animated heatmaps. Finalists included STRAIN (Nguyen, Matthews; later published in *The American Statistician*, https://arxiv.org/abs/2305.10262), IDPI, XPassRush, Open Space. Source: https://www.allaccessfootball.com/p/champions-have-been-crowned-for-the
- **2019-2022**: not re-read; known reference points are Burris's 2019 reachable-region physics (reused by a 2026 finalist) and the "ghosts" line of work.

### Patterns across winners
1. **Open on one real play with named players**, then state the question in one sentence. Every winner I read does this.
2. **One new, process-based metric** that removes outcome noise (positioning vs catch, opportunity vs tackle, pressure per frame vs sacks).
3. **Prove it is a skill, not noise**: random-effects shrinkage, ICC/variance split, stability checks. This is where the Data Science score is earned.
4. **Build on cited public work** (Ghosts, Burris, SumerSports, Amazon-NFL) instead of from scratch. Judges know these papers.
5. **A use section** written for a coach or scout (film-study tool, coaching diagnosis, leaderboard).
6. **Length and visuals**: 1,250-2,100 words, 7-10 visuals, usually one animation. Limits stated in one short paragraph, not hidden.
7. Catchy names help memory but never replace clear stats.

---

## 2. Overused angles (avoid, or do differently)

**From the 2027 public notebooks so far** (about 125 as of 2026-10-10; list via `kaggle kernels list --competition nfl-big-data-bowl-2027`):
- "Beyond the 40 / Beyond the Stopwatch / Why the 40 lies" framing. At least eight titles. The point is already conceded by everyone.
- **DL burst/get-off/bend vs pressure**: at least six notebooks (A Burst Not a Finish, Bend Before Sacks, Bending the Edge, Bend the hoop drill, Arc Bend and Burst, Combine speed and pass-rush value).
- **OL mirror/wave/3-cone vs pressure allowed**: at least five (Beyond the 40 OL, Relative Mirror Recovery, OL plant gap, OL Wave Drill, Beyond Straight-Line Testing OL).
- **WR cut/break/braking vs separation**: at least ten (The Combine Can't See the Cut, Cut Recovery vs Separation, Curl Braking, Cut Force, Cut Speed Retention, Break burst fingerprint, Before the Break, Decoupling Point, Combine to Sunday...).
- Composite "readiness/athleticism scores" with hand-picked weights, and **4-quadrant "hidden gem vs bust" plots of draft capital vs a score**.
- Predicting **career snaps or longevity** with LightGBM on everything (mostly draft position in disguise).

**From BDB history**: XGBoost "probability over expected" metrics with a top-5 leaderboard, Voronoi/space control, animated play GIFs. Fine as tools, not as the idea.

**From public research**: "Combine tests barely predict NFL success" is well established (Kuzmits and Adams 2008; Vincent et al. 2019 in JSCR, modest predictors, broad jump stands out for DE/DT; Szekely et al. 2023, https://arxiv.org/abs/2303.05774, predicts making the NFL at 83% accuracy but snap totals only at R² 0.17; SumerSports position study, most drills r ≈ 0.2-0.3, draft pick not controlled, https://sumersports.com/the-zone/nfl-combine-by-position-how-do-the-40-yard-dash-and-other-drills-predict-nfl-success; Kevin Cole's Unexpected Points work: drills predict draft slot better than performance).

---

## 3. What is already known about our three ideas (2027 notebooks, read 2026-10-10)

These are other competitors' public results, unverified by us. They set the bar.

**Data audit** ([Combine Tracking Audit, Dariush Afshar](https://www.kaggle.com/code/dariushafshar/combine-tracking-audit-speed-r-0-95-start-r-0-28), 35 votes, the most rigorous public work so far):
- Tracked 10-to-40 split matches official at r = 0.95; tracked **first 10 yards vs official 10-yard split only r = 0.28** (interval includes zero for WR, TE, DB). So "tracking fills in missing 10-yard splits" is weak.
- Top speed repeats across 40 attempts (r 0.89-0.98). Peak start acceleration repeats only for DL (0.65); WR 0.02, DB 0.26.
- Real n: 243 players with a tracked 40 and 100+ regular-season plays (18 TE to 62 DB). Single pre-chosen test needs |r| 0.25-0.47 for p < 0.05; searching 18 metrics needs 0.36-0.68.
- DL 10-yard split vs median NFL get-off: r = 0.67 (n = 54), falls to 0.35 holding weight fixed, 0.34 adding alignment.
- WR braking does not repeat across position drills (mean r 0.07; DB 0.00); WR braking vs separation r = 0.01 (n = 59).
- Speed and rookie snaps: r 0.25, but 0.04 once draft position is held fixed.
- File traps: preseason is 16% of tracked plays; game files hold about 2.6x the documented rows; combine `dis` behaves like the squared step (recompute from x, y).

**DL get-off** ([A Burst, Not a Finish](https://www.kaggle.com/code/invisiblefire/a-burst-not-a-finish-tracking-rookie-get-off)): high-tail (p90) acceleration in the 40 repeats (ρ 0.735, 63 front-seven players) and goes with faster get-off, replicating in a 2025 holdout. Beyond official split and weight, it cuts 2025 RMSE from 0.104 s to 0.098 s, but the bootstrap interval includes zero (holdout n = 22). Link to pressure rate flips sign between classes. [Bend Before Sacks](https://www.kaggle.com/code/agileteam/bend-before-sacks-dl-combine-tracking) builds an in-game rush signature (bend speed, depth toward QB) with pressure over expected and a "Trench Burst Index"; claims a link for interior linemen.

**OL mirror vs pressure**: [Relative Mirror Recovery](https://www.kaggle.com/code/abhishekd2512/relative-mirror-recovery-and-rookie-protection) froze a 2025 test (19 rookies): adding mirror features made Brier score worse; a constant forecast won. Only 57 of 121 OL had enough charted snaps. [Beyond the 40 OL](https://www.kaggle.com/code/nathanjacob/nfl-bdb-2027-beyond-the-40-ol-pass-protection) reports wave-drill peak acceleration r = -0.29 (p = 0.02) with pressure rate, but out of 45 features on n = 66, which does not clear the multiple-testing floor above.

**WR cut vs separation**: [The Combine Can't See the Cut](https://www.kaggle.com/code/candiceevawilliams/the-combine-can-t-see-the-cut) is a full, pre-registered study: speed carries over from Combine to games, the cut does not; in-game cut force does buy separation against man coverage (within-player); no Combine measure forecasts separation (permutation test, mixed model, season replication). Also notes `a` is an unsigned magnitude, so braking must come from ds/dt.

**DB drills** ([DB Drills Decoded](https://www.kaggle.com/code/yumekohata/db-drills-decoded-cb-s-tracking-2024-data-trap)): 2024 backpedal reps stop before the break; 2025 coordinates are on a different grid (not quantized) and slightly slower. Center drill metrics by drill and year before pooling classes.

**Host answers in Discussion (official, Tom Bliss)**:
- `blitz == True` means the player rushed the passer (it is the pass-rush flag, not a called blitz). Rushing with `time_to_pressure` NA means no pressure. `quick_pressure == False` means a pressure that was not quick (< 2.5 s). `player_get_off` is NA if the rusher never crossed the line. Dropbacks: `pass_result != ""`. (https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/discussion/746678, /747443)
- Preseason and postseason outcomes may be used. Word and figure limits apply to the writeup only, not the notebook appendix. Finalists who do not travel can still win the track prize but not the Grand Prize. (/746425)
- BALL rows in combine tracking carry the drilling player's `nfl_id`; filter `entity_type == "PLAYER"`. The 13 players with no game rows never reached the field. `lined_up_position` "NA" = play killed by a pre-snap penalty. (/747108)
- A missing attempt number means that attempt's data had a problem and was dropped. (/747187)

---

## 4. Public work on Combine to NFL (outside Kaggle)

| source | finding | relevance |
|---|---|---|
| Kuzmits and Adams 2008 (JSCR), QB/RB/WR 1999-2004 | No consistent link from Combine tests to NFL performance, except sprints for RBs | The classic "Combine predicts nothing" |
| Vincent, Blissmer, Hatfield 2019 (JSCR 33(1):104-111), https://digitalcommons.uri.edu/kinesiology_facpubs/89 | Modest predictors; broad jump stood out for DE and DT; shuttle weak | Explosiveness (not 10-yard split) is the DL lead in public research |
| Frank, King, Dennard, Macnamara 2023, *Journal of Expertise* 6(2), https://www.journalofexpertise.org/articles/volume6_issue2/JoE_6_2_Frank_etal.pdf | Billed as the largest study; reviews by position | PDF could not be parsed here; read before citing |
| Szekely et al. 2023, https://arxiv.org/abs/2303.05774 | Combine predicts making the NFL (83%) but not snap totals (R² 0.17) | Confirms outcome choice matters |
| Ryan et al., Combine measurables vs playing time in the 2024 rookie class, https://thesportjournal.org/article/relationship-between-the-national-football-league-nfl-combine-measurables-and-playing-time-in-the-2024-nfl-rookie-class/ | Playing-time outcome | Same cohort type as ours; not read in full |
| SumerSports by position (link above) | DE: 40 beats the 10-yard split for sacks; OT: 3-cone and 40 useful (r ≈ 0.2-0.3); IOL: 20-yd shuttle; WR: nothing reaches 0.30; suggests gauntlet tracking speed | Draft pick not controlled |
| Kevin Cole, Unexpected Points (via https://jetsxfactor.com/2024/02/29/ny-jets-scout-combine-drills-most-valuable/) | Drills predict draft slot more than performance; for tackles, 40, 10-yd split and 3-cone predict future performance; RBs: 3-cone | Original article not accessed |
| NGS "Combine IQ" (2025), e.g. https://www.click2houston.com/tech/2025/02/27/nfl-nextgen-stats-team-unveils-new-tool-to-help-fans-better-understand-combine-results/ | NGS athleticism/production/draft scores (50-99) from Combine sensors plus college production; claims correlation with becoming a starter or Pro Bowler | Formula not public. `combine_results` already contains NGS scores, so "NGS score" is a second baseline to beat |
| Nguyen and Yurko 2025, circular mixed model of turn angles, https://arxiv.org/abs/2507.06122 | Player-level "shiftiness" from game tracking with random effects | Method we could borrow for in-game change of direction |
| Morin et al. 2021, "Individual acceleration-speed profile in-situ" (J. Biomechanics, soccer GPS), https://lida.sport-iat.de/ta/Record/4070585 (a related open-access A-S paper surfaced at https://pmc.ncbi.nlm.nih.gov/articles/PMC9649751, not read) | A linear A-S profile from match data alone, R² > 0.98, reliable two weeks apart | **No NFL application found**; see gap B |

Specific searches for DL 10-yard split vs NFL pressure, OL lateral quickness vs pressure allowed, and WR change of direction vs separation found **no peer-reviewed study** that uses tracking for any of them. Public support is opinion (ex-scouts on the 10-yard split for edge rushers) or blog-level correlations. The only rigorous tests are the 2027 Kaggle notebooks above, and they mostly come out null or small.

No public study using Combine sensor tracking (as opposed to stopwatch results) to predict NFL outcomes was found, other than this competition.

---

## 5. Three gaps we can use

### Gap A: a reliability-corrected "transfer map" (what Combine movement shows up in games)
Most entries jump from a Combine metric straight to an outcome (pressure, separation) and hit noise. Nobody has published a systematic map of **which Combine movement qualities reappear in the same player's game tracking**, per position, corrected for each measure's own reliability (disattenuated correlation), with the 2025 class as a holdout. Candice Williams did this for WR speed and cuts only; Afshar did reliability but not transfer. A team could use the map directly: "trust the tracked top speed and DL start acceleration, ignore WR drill braking." It is the measurement contribution the plan's fallback wants, made into the lead. The football framing is "which drills are worth timing."

### Gap B: the acceleration-speed profile ("engine curve") measured twice
Sports science has a cheap, robust in-game method (Morin's in-situ A-S profile: the best acceleration a player produces at each speed, fitted as a line) that no one has applied to NFL tracking. Fit it from the Combine 40 (capacity) and from each rookie's game frames (what he actually uses). Outputs per player: max acceleration intercept, top-speed intercept, and **capacity used in games** (game profile divided by Combine profile). This sidesteps the unreliable first-10-yard timing (it uses all frames, not a start), works for every position, is physics a strength coach recognizes, and makes a self-explaining hero image (two lines per player). Then test whether "capacity used" or the profile slope relates to outcomes. Risk: game frames of linemen rarely reach high speed; restrict the speed range by position.

### Gap C: development, not snapshot
The brief asks for "position-specific development," but nearly every notebook predicts a level (snaps, pressure rate). The 2023 class has three seasons and 2024 has two. A question like "which Combine movement trait predicts **who improves** from rookie year to year two (e.g., in get-off, separation over expected, or pressure allowed)" is open. Use within-player change with shrinkage; regression to the mean must be handled (compare against a model that predicts change from the rookie level alone). Smaller n, so this works best as a section inside Gap A or B, not alone. A related untested angle: rep-to-rep **consistency** at the Combine vs play-to-play consistency in games.

---

## 6. What this means for our writeup (checklist from the winners)
- Opening: one real rookie, one play, one number. Then the question in a sentence.
- Name the bar: official measures plus draft pick, and the NGS scores already in `combine_results`.
- Show reliability before prediction (rep-to-rep r, ICC). Judges reward "this is a skill, not noise."
- Mixed model or empirical Bayes shrinkage; 2025 as a holdout class; intervals everywhere; state multiple-testing exposure.
- A use section for a scout or position coach; a short limits paragraph.
- 1,600-2,000 words; 6-8 visuals; one animation only if it explains something a still cannot.
- Cite and build on public prior work, including competitors' public notebooks where we use their data findings (credit them).

## 7. What I could not access
- 2025 full finalist write-ups other than the winner and Safety Entropy; 2019-2022 winners not re-read.
- NFL Football Operations finalist pages for 2023-2025 return 404 now; used news reposts instead.
- No public judges' comments for any year beyond Yurko's (non-judge) review.
- The 2027 Writeups tab shows nothing while signed out (I did not sign in).
- Frank et al. 2023 PDF could not be parsed; Kevin Cole's original article not reached.
- The 2027 Code tab does not render signed out; I listed notebooks with the Kaggle CLI (read-only list call) and read 9 of about 125.

## 8. Fresh scan of the 2027 field (2026-10-12, US Central, Claude Opus 5.5)

Read only: Kaggle CLI notebook listing (150 public notebooks, about 46 created since 2026-10-10) and 12 notebooks pulled to a scratch folder and read as text, never run. Nothing posted, voted or signed in to.

- **Closest neighbor: Amer Alkhalili, [BDB27 Speed Realization](https://www.kaggle.com/code/ameralkhalili/bdb27-speed-realization).** A "Speed Realization Index": game top speed (mean of the 5 fastest plays) minus what position and Combine sprint-fit vmax predict; odd/even-game split-half reliability, a reliability-by-plays curve, a team-effect permutation test ("overwhelmingly a player-level trait"), and cross-fitted tests against separation and pressure. No fixed exposure, no season-to-season test, no 40-based expectation. Now cited in the writeup appendix.
- **Same family, weaker:** Samar Talwar, Combine vs Game Speed (mean of 3 fastest plays minus sensor top speed; odd/even split-half; notes the max grows with plays but does not fix it); rainy-cloudss, Speed in the Bank (game p99 vs Combine vmax; residual "utilisation" after position, weight, pick and playing time; game-halves reliability); Harsha, Measured in Indianapolis (role-adjusted in-game traits, split-half 0.65 to 0.94).
- **Strong but different questions:** ethain, The Speed Tax (receivers only; share of own 40 curve reached at the throw; Bayesian, a facts ledger and a "trust-the-tape" card fitted on earlier classes and checked on 2025); Anton Praf, Reading the Trigger (edge-rusher get-off, stabilization counts, early-career forecasts); doğukan turan, Speed Travels (interior DL top speed vs pressure, GEE).
- **What this means:** residual "plays faster than his speed" ideas are now common, and split-half reliability is the standard check. Nobody found fixes exposure to equal snaps, tests the gap from season 1 to season 2, compares against a 95th-percentile alternative, or splits repeatable speed between the Combine and games. Two good entries publish "when to trust the tape" cards, so the midseason result (Addendum H2) closes a gap a judge would otherwise notice.
