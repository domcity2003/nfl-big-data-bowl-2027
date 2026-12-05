# NFL Big Data Bowl 2027

Kaggle slug `nfl-big-data-bowl-2027`. Featured **hackathon** (written analysis judged by a rubric, no leaderboard). $100K total, deadline **2027-01-06 23:59 UTC** (5:59 PM US Central). Ninth annual edition, powered by AWS. Joined 2026-10-10 (155 teams that day). Writeup submitted 2026-10-13.

**Task:** link 10 Hz **Combine sensor tracking** to **regular-season NFL game performance** for 510 rookies drafted or signed in 2023-2025. Writeup max 2,000 words and fewer than 10 figures or tables, plus a public Kaggle notebook. A writeup that does not use the tracking data is not scored.

**Track: Open** ($45K: 3 finalists at $10K, 3 runners-up at $5K). The University Track is undergraduates only, so Dominic (CU Boulder MS-CS) is not eligible for it. Finalists present at the 2027 Scouting Combine for an extra $10K Grand Prize.

## Status (2026-10-12, v3.4 after Codex's winner-readiness review)
Writeup `writeup/writeup.md`, 1,937 raw whitespace words, 9 visuals (field figure, GIF, 5 charts, 2 tables; limit is fewer than 10). Title: "Game Speed Beyond the 40 Repeats". Earlier drafts: `writeup_v3_3.md`, `writeup_v3_2.md`, `writeup_v2_final.md`, `writeup_v2_before_review4.md`, `writeup_v1.md`.
Findings: equal-snap speed (expected best of 100 plays) beats the raw maximum on three planned comparisons (Combine link +0.13, next-season forecast +0.16, faster-than-timed repeat +0.42 vs +0.20). Addendum H: a season's 95th-percentile play forecasts held-out speed better (0.06 mph, 0.01 to 0.12), so the writeup recommends p95 for forecasts and keeps equal-snap speed as the top-speed scale; the gap repeats within a season (weeks 1-9 to 10-18, +0.52, 151 players; midseason flag holds 77% vs 66%) and survives role in both periods. Of repeatable game speed, 58% is seen by the 40 and size, 7% added by the sensor, 35% only in games (weighted 65/7/28).
Reviews: rounds 5 to 7 in `writeup/review_round5.md` to `review_round7.md` (7.62, 7.95, 8.23); handoff `docs/handoffs/winner-readiness.md` and editorial review `writeup/review_round8.md` (Codex). v3.4 foregrounds the within-season p95 MAE gain (0.146 mph, 0.084 to 0.205), restricts the checkpoint to week 9, distinguishes early-half from full-season calibration, and narrows the football use to speed evaluation and tape review. Tests pre-registered as Addenda A to H in `docs/preregistration.md` with deviations E-1 and G-1 disclosed.
Notebook: full analytical run 2026-10-12 on v3.3, exit 0, no error cells, 353 of 353 checks pass (adds Addendum H). v3.4 changes prose and Figure 3 labels only; notebook rebuilt, executed copy's prose and regenerated figure synchronized, prior analytical outputs retained. Source CSV values, notebook schema/code syntax and figure paths verified; no new full pipeline run.
SUBMITTED 2026-10-13 to the Open Track: https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/game-speed-beyond-the-40-repeats . Editable until 2027-01-06 17:59 US Central. Notebook stays private until Kaggle publishes it at competition end (or Dominic makes it public).
Decision record: `docs/decision-log.md`. Rebuild the notebook from the scripts with `notebook/build_notebook.py <out.ipynb>`.

Typography (2026-10-12): all locally rendered visuals and the GIF use Times New Roman. Figures 3 and 4 have revised layouts to prevent overlapping headings, labels and statistics; cover labels use leader lines. The full Times New Roman reading copy is `writeup/writeup.html`, rebuilt with `scripts/render_writeup.py`; the competition Markdown inherits its host's body font. The executed notebook's visual outputs are synchronized with the regenerated files; analytical outputs remain from the latest full run.

## Docs (read in this order)
1. `docs/rules-summary.md`: what to submit, judging weights, tracks, rules, open items.
2. `docs/data-notes.md`: tables, joins, and the traps (opponents are not tracked, sample sizes, draft-class exposure, draft-pick confounder).
3. `docs/ideas.md`: three pitches, with a recommendation.

Kaggle pages (render with JavaScript; use a browser, not a plain fetch):
- Overview https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/overview
- Rules .../rules, Data .../data, Writeups .../writeups
- NFL announcement https://www.sportsvideo.org/2026/10/08/nfl-announces-ninth-annual-big-data-bowl-powered-by-aws/

## Setup
- Python 3.12 venv in `.venv/` (polars, pandas, pyarrow, scikit-learn, statsmodels, matplotlib, seaborn, jupyter). Pinned in `requirements.txt`. The system `python` is only a Microsoft Store stub; always use `.venv\Scripts\python.exe`. On Windows set `PYTHONIOENCODING=utf-8` when printing polars tables.
- Data: `data/*.csv` (2.3 GB) and `data/parquet/` (about 400 MB, fast). Both gitignored. License CC BY-NC 4.0: never redistribute or make public.
- Scripts in `scripts/`: `00_to_parquet.py` (one-time CSV to Parquet), `01_profile.py`, `02_profile_depth.py`, then the data-check scripts `03_forty_tracking.py`, `04_clean_tables.py`, `05_baseline.py`, `06_size_adjust.py` (run in that order; they write `data/parquet/clean_*.parquet`). See `docs/handoffs/data-check.md`.
- Re-download: `kaggle competitions download nfl-big-data-bowl-2027 -p data`, unzip with PowerShell `Expand-Archive` (Git Bash `tar` cannot open zips). Kaggle CLI 2.2.4 at `C:\Users\DomBa\.local\bin\kaggle.exe`.

## Rules (from `..\CLAUDE.md`)
- Never submit anything without an explicit go from Dominic.
- Never read, print or copy secrets (`.env`, tokens, `kaggle.json`).
- Datasets are gitignored. Date- and model-stamp reports.

## External-data exploration (2026-10-17, Codex)

Separate research notes: `docs/handoffs/external-data-exploration-2026-10-17.md`; executed companion: `notebook/external-exploration-2026-10-17.ipynb`. Downloaded public nflverse/FTN charting, public Kaggle enrichment and official 2026 Bowl tracking (separate rules accepted with explicit approval). Audited 240,412 joined player-plays; screened 108 broad associations and 20 geometry associations. One exploratory receiver YAC residual lead; no replacement winning thesis established. Existing writeup/submission unchanged.
