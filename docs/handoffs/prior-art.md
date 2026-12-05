# Handoff: prior-art agent

2026-10-10 (US Central), Claude Opus 5.5. Full notes: `docs/prior-art.md`.

## What was done
- Read the 2026 winner and all 4 other finalists (Kaggle Writeups), the 2025 winner and one finalist, and the 2024 and 2023 winners (Kaggle notebooks). Recorded structure, word split, visual counts.
- Searched public research on Combine to NFL outcomes (JSCR papers, arXiv, SumerSports, Kevin Cole, NGS Combine IQ) and for DL 10-yard split, OL lateral quickness, and WR change of direction specifically.
- Read every 2027 Discussion thread with host answers, listed all about 125 public 2027 notebooks, read 9 that overlap our ideas.
- Read only. No posting, sign-in, voting, or accepting. Did not touch secrets. Kaggle CLI used only for a read-only notebook list.

## Key findings
1. Winner template: one real play up top, one process metric, shrinkage/ICC to show it is a skill, named-player leaderboard, a coach-facing use section, a short limits paragraph. 1,250-2,100 words, 7-10 visuals, often one animation. 2026 Grand Prize (Ghostbusters) is about 2,050 words, 7 images + 1 table, mixed model with player random effects.
2. **All three of our signal ideas are already being done publicly, and the careful versions are null or weak:**
   - DL get-off: 10-yard split vs NFL get-off r = 0.67 (n = 54) drops to 0.35 after weight (Afshar). Tracked p90 start acceleration adds a small, not significant gain over the official split on a 2025 holdout of 22; pressure link flips sign across classes (invisiblefire).
   - OL mirror vs pressure: adding mirror features made a frozen 2025 forecast worse than a constant (abhishekd2512). Another notebook's best r = -0.29 came from 45 features on n = 66.
   - WR cut vs separation: no Combine break measure forecasts separation (Candice Williams, pre-registered); braking does not even repeat across drills (r ≈ 0.07).
3. Public research: official tests predict draft slot better than performance; typical r 0.2-0.3, usually without a draft-pick control. No published study uses Combine **sensor tracking** for NFL outcomes, other than this competition.
4. Data traps found by others (data-check agent should verify): tracked first 10 yards vs official 10-yard split only r = 0.28; combine `dis` is wrong (recompute from x, y); `a` is unsigned (use ds/dt for braking); game files hold about 2.6x the documented rows; 2024 backpedal reps truncated; 2025 combine export on a different grid; preseason is 16% of plays.
5. Host rulings: `blitz == True` = the player rushed the passer; NA `time_to_pressure` on a rush = no pressure; preseason/postseason allowed; word/figure limits cover the writeup only.

## Open problems
- Our README's selling point "tracking fills in missing 10-yard splits" is undercut by the r = 0.28 finding. Data-check should test it on our side before we lean on it.
- `combine_results` holds NGS athleticism/production scores. They are an extra baseline we must beat, not only the stopwatch times.
- Noise floor: with n ≈ 50-90 per group, one pre-chosen test needs |r| ≥ 0.25-0.47; a search over many features needs 0.36+. Signal agents should pre-specify 3-6 features and a 2025 holdout, or say how many they tried.
- Could not read: 2019-2022 winners, judges' comments (none public), the Frank et al. 2023 review PDF, 2027 Writeups tab (signed out).

## What the coordinator must decide at Gate 1
1. **Keep the three signal agents as pitched, or redirect them.** My advice: redirect. Running the same three ideas will at best match public notebooks already posted, and judges will see those.
2. **Which gap to aim at** (details in `docs/prior-art.md` section 5):
   - A. Reliability-corrected transfer map: which Combine movement qualities reappear in the same player's game tracking, per position, with 2025 as holdout. Turns the planned fallback into the lead.
   - B. Acceleration-speed profile ("engine curve") fitted from the Combine 40 and from game frames; "capacity used in games" per player. No NFL application found; strong hero image.
   - C. Development: Combine movement vs year-1 to year-2 improvement (2023 and 2024 classes), with a regression-to-the-mean control. Best as a section.
3. **The bar**: official tests + draft pick + the NGS scores in `combine_results`, judged on a 2025 holdout.
4. Whether we cite competitors' public notebooks for data findings we reuse (I recommend yes, briefly).

## Advice for the three signal ideas (if they run anyway)
- **SIGNAL-DL**: Do not use the tracked first-10-yard time; use the official split or the high-tail (p90) acceleration, which repeats for DL (r ≈ 0.65-0.74). Control for weight and alignment (interior vs edge) first, since weight halves the raw link. Rushers = `blitz == True` on dropbacks. Treat get-off as the like-for-like outcome and pressure as a separate, noisier step (a mediation framing, Combine to get-off to pressure, has not been shown publicly). To differ from public work, try the A-S profile (gap B) for DL, or get-off consistency (SD across snaps).
- **SIGNAL-OL**: Expect a null on pressure allowed (two public nulls; only about 57-66 linemen have enough charted snaps). If run, measure the same movement in game tracking (first 1 s lateral speed or pass-set depth from the OL's own frames) and test Combine to in-game movement first (gap A), then movement to pressure. Say how many features were tried.
- **SIGNAL-WR**: The Combine-to-separation link is already shown null publicly, and drill braking is not repeatable. Use `a` only after converting to tangential acceleration (ds/dt). If kept, limit it to what does transfer (top speed, possibly gauntlet speed) or fold into gap A as one row of the map. Not a lead candidate.
