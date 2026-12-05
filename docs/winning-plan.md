# Plan to win: NFL Big Data Bowl 2027

Written 2026-10-10 (US Central), Claude Sonnet 5.5. Revised the same day: timeline removed, work split into agents. Hard limit: deadline 2027-01-06 5:59 PM Central. One submission per team. Nothing is submitted without Dominic's explicit go.

## 0. What winning means here
Judges are analytics staff from NFL teams and tracking vendors, scoring 0-10 on: Football 30%, Data science 30%, Writeup 20%, Visualization 20%. Prizes go to the top 3 finalists and 3 runners-up in the Open Track, so we need to be top-6 on a rubric with **no weak column**. A brilliant model with a muddy story loses to a clean, true, useful finding.

The five things that win (every agent checks its output against these):
1. **One narrow, football-real question** a scout or position coach would say "huh, I did not know that" about.
2. **A like-for-like linkage** (same skill measured at the Combine and in games), so the claim is believable.
3. **Honest statistics.** Small samples, so confidence intervals, shrinkage, controls for draft pick and exposure, and a plain "what we cannot conclude".
4. **A "so what" a team could use next week:** a screening number, a flag, or a development target. Not just a correlation.
5. **One killer picture** that carries the idea in five seconds.

## 1. How the agents work together

```
                       COORDINATOR  (owns this plan, gates, and the writeup)
                             |
   +-----------+-----------+-+---------+-----------+-----------+
   |           |           |           |           |           |
 PRIOR-ART   STYLE      DATA-CHECK  SIGNAL x3    ANALYSIS      VIZ
  agent      agent       agent       agents       agent       agent
                                                                 |
                                                            NOTEBOOK agent
                                                                 |
                              POLISH + WIN-CHECK agent  (last, reviews everything)
```

**Rules for every agent**
- Read `README.md`, `docs/data-notes.md`, `docs/rules-summary.md` and this file first.
- Write results to a file in `docs/handoffs/<agent-name>.md` (what was done, numbers, open problems, what the next agent needs). The coordinator and later agents read these, not chat.
- Date- and model-stamp every report (US Central).
- Never submit or upload anything on Kaggle. Never read or print secrets (`.env`, tokens, `kaggle.json`).
- Data is CC BY-NC 4.0: never copy it outside `data/`, never put it in a public place. Code only in notebooks.
- Use the repo venv: `.venv\Scripts\python.exe`, `PYTHONIOENCODING=utf-8`, polars + Parquet in `data/parquet/`.
- Report honestly: failing checks and null results go in the handoff, not hidden.
- Stay in your lane. If you find something that changes another agent's task, say so in your handoff; the coordinator routes it.

**Order is by dependency, not by date.** Agents that do not depend on each other run in parallel. Gates are decision points the coordinator owns.

```
Wave 1 (parallel):  PRIOR-ART, STYLE, DATA-CHECK
        |
Gate 1: coordinator reads the three handoffs, confirms data is usable, sets the bar
        |
Wave 2 (parallel):  SIGNAL-DL, SIGNAL-OL, SIGNAL-WR   (one agent per idea)
        |
Gate 2: coordinator locks ONE question (or the fallback), tells everyone
        |
Wave 3:             ANALYSIS  ->  VIZ + NOTEBOOK (in parallel once results exist)
        |
Gate 3: results freeze (no new analyses, only fixes)
        |
Wave 4:             COORDINATOR writes the writeup from the handoffs + style file
        |
Wave 5:             POLISH + WIN-CHECK agent reviews and sends back fixes; loop until it passes
        |
Gate 4: Dominic reads it, says go, submits
```

## 2. The agents

### Coordinator
- **Owns:** this plan, the gates, the handoff folder, and **the writeup itself** (it has the full picture and writes in the style file's voice).
- **Does:** launches each wave, reads every handoff, resolves conflicts between agents, decides at gates, keeps `README.md` status current, keeps a running `docs/decision-log.md` (what was chosen, why, what was dropped).
- **Gate 1:** all three Wave-1 handoffs in; are the data checks clean; what is the bar to beat (the plain official measures' predictive power); what did prior art say we must avoid.
- **Gate 2 (lock the question):** pick the idea with the best mix of (a) real signal beyond the official measures, (b) like-for-like story, (c) a usable output, (d) a self-explaining image. Tie goes to the more football-intuitive one. **If no idea shows signal, use the fallback:** lead with the measurement contribution (tracking fixes missing or biased official times, validated against NFL outcomes), written as an honest null-with-a-twist. Decide here, not later.
- **Gate 3:** freeze results; anything not finished is cut, not rushed.
- **Writes the writeup** (see Wave 4 below).
- **Never:** submit. It hands the final file to Dominic.

### Prior-art agent
- Read the 2025 and 2026 finalist and winner writeups and past Big Data Bowl winners. Note structure, word split, figure types, what judges' comments rewarded, what everyone did (so we avoid it).
- Search for public work linking Combine data to NFL outcomes, so we are not rerunning "40 time predicts nothing".
- Output `docs/prior-art.md`: patterns of winners, what to avoid, three gaps we can use. Rule from CLAUDE.md: survey before building.

### Style agent
Goal: a reusable style guide so the writeup reads clean, human and distinctive, not like generic AI prose. Dominic's call (2026-10-10): it does not have to be his exact voice.
- **Three layers, with a personality dial (0 = plain, 3 = full flavor):**
  1. **Base: "clear analyst."** Concise, answer-first, numbers with intervals, no AI tells. This is what the judges score.
  2. **Dominic's thinking habits,** mined from his prompts in the session transcripts under `C:\Users\DomBa\.claude\projects\` (patterns only: leads with the plain answer, finance analogies, blunt about uncertainty, dislikes padding). Do not quote or store his messages, and skip anything sensitive. His informal register is not copied.
  3. **Optional character seasoning,** light: a cadence or framing used in the intro and figure captions only. Described as traits, never copied dialogue. Character choice is Dominic's (none picked yet; skip this layer until he does).
- **Deliverable:** `docs/style/style-guide.md`: voice in one paragraph, 10-15 do/don't rules with examples, a banned list of AI tells ("delve", "landscape", "it's important to note", stacked triplets, em-dash overuse, tidy "not X but Y" closers), three before/after rewrites, and the dial settings with sample paragraphs.
- **Test:** write one paragraph of the future writeup at dial 0, 1 and 2. The coordinator puts them in front of Dominic to pick. Voice must never cost clarity (Writeup is 20%).
- A general copy goes where Dominic chooses (suggested `1_Strategy\context\` or `0_Architect`) so other projects can reuse it.
- Optional helpers if installed: the Writing Skills, writing-quality and dataink plugins.

### Data-check agent
Finish what `docs/data-notes.md` lists as unchecked.
- Rebuild 40-yard time and 10-yard split from `combine_tracking`; compare to official `forty` and `ten_yd_split`. Fix coordinate frames and the run-in/run-out in the clip. This validates the tracking and is a selling point ("tracking fills in missing official times").
- Combine-to-NFL baseline: how well do the simple official measures (forty, 10-yd split, three-cone, vertical, size) predict each candidate outcome after controlling for draft pick? That is the bar tracking has to beat.
- Fix the player filters: regular season only (decision), snap floor, undrafted handling, preseason and playoffs.
- Size adjustment (height, weight) for speed and acceleration.
- Finish `scripts/02_profile_depth.py` (it crashes at `pl.col("len").describe()`).
- Output `docs/handoffs/data-check.md` plus reusable cleaned tables in `data/parquet/` (gitignored).

### Signal agents (three, one per idea, same protocol)
Idea files: `docs/ideas.md` (DL get-off, OL pass-block footwork, WR cut sharpness).
1. Build 3-6 interpretable tracking features from the Combine drills for that position group.
2. Build the NFL outcome as a per-play, opponent-adjusted rate with a shrunken player estimate (mixed model or empirical Bayes). Opponents are not in game tracking, so use the `player_play` NGS fields.
3. Test the link with draft pick, exposure and season as controls. Report effect size with a confidence interval, and stability across draft classes (2023 vs 2024 vs 2025 is a built-in replication).
4. Say plainly whether tracking adds anything beyond the official measures.
- Time-boxed: a cheap version, not the final analysis. Output `docs/handoffs/signal-<dl|ol|wr>.md` with one comparable summary table (effect, interval, n, beats-baseline yes/no) plus a draft of the hero image idea.

### Analysis agent
Runs after the question is locked.
- Final feature set, final outcome, final model. Simple and explainable first (regularized regression, or mixed model with player-level shrinkage). One more advanced model only if it adds something judges can see (for example a curve summary of the movement), not a black box.
- **Robustness section (this separates Data Science scores):** leave-one-draft-class-out, alternative snap floors, with and without draft pick, permutation test, bootstrapped intervals, sensitivity to missing combine data, and a placebo (a drill that should not predict the outcome).
- **Make it usable:** a one-line scouting tool with an uncertainty range, in football units (pressures, separation, yards), plus 2-3 named case studies (a surprise success a scout would have missed, a bust the metric would have flagged), shown with caution.
- Output `docs/handoffs/analysis.md`: every number the writeup will quote, with where it comes from.

### Viz agent
Fewer than 10 figures and tables in total; plan **6-7** and make each earn its place.
1. Hero figure: the combine movement and the NFL movement for the same player, side by side ("same skill, measured twice").
2. The core relationship with intervals, plus the draft-pick-adjusted version.
3. Tracking vs official measure (validation, and where tracking adds).
4. Replication by draft class.
5. The effect in football units.
6. Case-study panel.
7. One compact model and robustness table.
- Consistent palette, direct labels (no legend hunting), colorblind safe, readable at thumbnail size, a cover image for the Writeup. Static images for the writeup; one interactive in the notebook only if cheap.
- Output: image files in `figures/` (derived plots only, no raw data), plus `docs/handoffs/viz.md` with the caption and the one-sentence takeaway for each.

### Notebook agent
- A public Kaggle notebook that runs top to bottom on the competition data: clean sections, short comments, fixed seeds, reasonable runtime, no private paths.
- It reproduces **every number and figure** in the writeup. Fresh-run it to confirm.
- Code under an OSI-approved license (required for winners). Data stays inside Kaggle.
- Output `notebook/` plus `docs/handoffs/notebook.md`. The agent prepares it; publishing is Dominic's go.

### Writeup (Wave 4, written by the coordinator)
2,000 words is a hard cap. Budget:

| section | words | job |
|---|---|---|
| Hook and question | 150 | one concrete scene or number, then the question |
| Why it matters to a team | 150 | who uses it, when, how |
| Data and what tracking adds | 250 | honest about sample, joins, limits |
| Method | 350 | plain English first, math in the notebook |
| Findings | 600 | the hero figure, effect sizes, replication |
| Football use | 250 | screening rule, development target, case studies |
| Limits and what we do not claim | 150 | selection, small N, draft confounder |
| Next steps | 100 | what teams with full data could test |
| Reserve | 0-100 | trimming room |

Rules: answer first, claims on the first screen, numbers with intervals, every figure referenced in the text, no filler. Draft in the style guide's voice (the dial setting Dominic picked), then cut 10%. Every number must trace to `docs/handoffs/analysis.md`.

### Polish + win-check agent (last; reviews everything)
Fresh eyes, no loyalty to the draft. It reviews the writeup, figures and notebook and **sends back a fix list**; the owners fix; it re-checks until it passes.
- **Hard checks:** under 2,000 words, under 10 figures and tables, uses the tracking data explicitly, links Combine to regular-season NFL performance, notebook attached and public, title, subtitle, cover image set.
- **Rubric self-score:** score the draft 0-10 on each of the four judging parts, using the Overview's own questions. Fix the lowest first. Pass bar: no part below 8, and it must say what would make it a 10.
- **Stats attack:** leakage, multiple comparisons, selection by snap count, feature-choice double-dipping, overclaiming. Fix or disclose.
- **Football-sense check:** terminology, plausibility, "would an NFL analyst believe this?", and does the finding change a decision.
- **Style pass:** AI tells from the banned list, repeated structure, filler, claims louder than the evidence; read-aloud test.
- **Competitor test:** compare against the prior-art winners' writeups. What do they have that we lack?
- **Cold read:** summarize the finding from only the first 150 words and the hero figure. If that summary is wrong, rewrite the top.
- Output `docs/handoffs/polish.md`: scores, fix list, pass/fail.

## 3. Risks and how the plan handles them
| risk | response |
|---|---|
| No signal in any idea | Fallback at Gate 2: lead with the measurement contribution, honest-null framing |
| Tiny samples, overfit | Simple models, shrinkage, replication across draft classes, show the intervals |
| Draft pick explains everything | Report it up front; show what tracking adds beyond it; if nothing, say so |
| Opponents not in tracking | Use `player_play` NGS fields for opponent-relative outcomes; state it as a data limit |
| Writing sounds like AI | Style guide, banned list, polish agent's style pass, Dominic's read-aloud |
| Agents disagree or drift | Coordinator arbitrates; handoff files are the record; `docs/decision-log.md` |
| Numbers in the writeup do not match the notebook | Every number traced to `analysis.md`; notebook agent reproduces them; polish agent re-checks |
| Word or figure limits | Budget above; polish agent hard-checks |
| Running out of time | Gates freeze scope; unfinished work is cut, not rushed. Dominic sets pace. The hard limit is 2027-01-06 5:59 PM Central, and leave buffer for the polish loop |

## 4. What only Dominic can do
- Pick the character for the style layer (or skip it) and choose the dial setting from the test paragraphs.
- Press "Join Hackathon" if not done; check on the Writeups tab how drafts and Submit work, whether a video or cover image is needed, and whether a submitted writeup can be edited.
- Approve the question at Gate 2 if he wants a say.
- Find one football-literate reader for the final draft (optional but valuable).
- Read the final writeup, give the explicit go, and submit. Optional teammate (max 5) must merge before anything is submitted.

## 5. First actions
1. Coordinator launches Wave 1: prior-art, style and data-check agents.
2. Dominic installs the writing plugins he wants (optional) and picks the character, if any.
