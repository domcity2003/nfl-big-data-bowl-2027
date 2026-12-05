# Handoff: NOTEBOOK agent (Wave 3b)

First version 2026-10-10. **Updated 2026-10-11 (US Central)** after the determinism fix (Deviation 7) and polish round 1 (F20, F21). Claude Opus 5.5. Nothing uploaded, published or pushed. No secrets read. Data stayed in `data/`.

## The plain answer
- `notebook/nfl-bdb-2027.ipynb` runs end to end from the competition CSVs. Local fresh run: **9.1 min** inside the kernel (9.3 min wall), peak memory **7.1 GB**.
- **All 83 reproducibility checks pass** against `analysis.md` section 10 (2026-10-11).
- **All 8 summary CSVs are byte-identical** to `docs/handoffs/final_*.csv`.
- All upstream tables are identical to the stored `data/parquet/` tables.
- The 7 writeup images and the cover render. Each figure asserts its own numbers against the tables.

## Files
- `notebook/nfl-bdb-2027.ipynb`: the source (38 cells). Attach this, or the executed copy, on Kaggle.
- `notebook/nfl-bdb-2027.executed.ipynb`: the local fresh run with outputs (1.5 MB). It holds summary stats, the case-study and hero names, and figures. No raw rows and no local paths.
- `notebook/LICENSE`: the Apache-2.0 text, plus a note that the competition data (CC BY-NC 4.0) are not covered or included. The copyright line reads "The nfl-bdb-2027 notebook authors"; Dominic may want his name there.
- Local derived tables and figures go to `data/notebook_work/` (gitignored).

## How the port is kept exact
- **f00–f05 are generated from the current scripts at build time.** The build drops the module docstring, the `sys.path` line and the project imports. It then makes these substitutions:
  - `P = W`: derived tables live in the notebook working folder.
  - `docs/handoffs/` → `W`.
  - Raw tables → the in-memory copies read in sections 1–2 (`games`, `player_play`, `combine_tracking`).
  - The polars `list.explode(keep_nulls=…, empty_as_null=…)` call → a helper that falls back on older polars.
  - Nothing else changes.
- My earlier `DETERMINISTIC` patch is removed. The scripts' own sorts (f00 `load`, f01, f03, f04) now do that job.
- **Viz v00–v07 are generated the same way** from the latest scripts (viz.md 2026-10-11, the polish F15–F18 versions):
  - v00 is inlined into a function that returns the namespace `S`.
  - `save()` writes to `WORK/figures` and shows each figure inline.
  - Raw scans in the new v01 go through the notebook's `scan()`, so on Kaggle they read the competition CSVs.
  - One clash fixed: v02 uses `W` as a plot variable. The figure and check cells read the path alias `WORKDIR` instead.
- Upstream code (03, 04, a02, b02, b03, b04) is hand-ported as before, and its outputs are verified identical to `data/parquet`.

## Sections
0. **Setup.**
   - Data path auto-detected: on Kaggle, `/kaggle/input/**/games.csv`; locally, `data/`.
   - Working folder: `/kaggle/working/derived` on Kaggle, `data/notebook_work` locally.
   - Env switches: `NB_FORMAT=parquet` (local only), `NB_DATA_DIR`, `NB_WORK_DIR`.
1. **Clean tables:**
   - 03: Forty attempts, start-glitch flag, tracked vs official 40 r = 0.956.
   - 04: `clean_players`.
2. **Movement features (a02 + b02):** one pass per season.
3. **Engine curves (b00, b03, b04).**
   - F20 done: a markdown note before the b04 cell says it now feeds only the hero's all-plays reference line. Game a0 comes from f01 with 100 draws.
   - The cell comment is renamed too.
4. **f01:** 100 draws, sorted.
5. **f00 helpers, then f02.**
6. **f03.**
7. **f04.**
8. **f05.**
9. **Figures:** v00–v07, 8 images including the cover.
10. **Reproducibility check:** 83 rows, ending in an assert. Then a runtime/memory summary with a final assert.

The header summary is updated to the 2026-10-11 numbers. The prose uses first person singular. The writeup link is still a placeholder.

## Reproducibility check (F21)
- **83 of 83 pass.**
- Tolerances: ±0.005 for two-decimal values, ±0.0005 for three-decimal values, and counts exact. The run is deterministic, so CI ends are held to the same tolerance.
- Coverage:
  - Top-speed r and CIs for all four groups.
  - Grid: 24 tests, 5 at p < .05, 5 BH, 4 Bonferroni.
  - MC SE range .011–.021.
  - Scouting line +0.53 [0.39, 0.67], n 232; forty equivalent +0.26 [0.18, 0.35].
  - WR head-to-head +.52 vs −.45.
  - OL adds +.30 [.00, .53], q .39.
  - WR turning: r, CI, q .006, Bonferroni .022, p90 +.17, 2025 +.15, adds +.36 [.05, .61].
  - DL acceleration: +.17 [.01, .40], p .15, p90 +.31 [.10, .48].
  - a0 for all four groups.
  - Placebo top speed → braking: −.02 to +.19, all CIs span 0.
  - Off-diagonal 11/120; diagonal 5/24.
  - LOCO ranges.
  - Game reliability, draw-mean and single sample.
  - Combine reliability .95–.99.
  - Mediation indirect effects, and all their CIs span 0.
  - 46 of 68 disagreements; hero Jordan Addison.
- Beyond section 10, the 8 summary CSVs are byte-identical to `docs/handoffs`. That includes the DB official forty r of −0.4249, which analysis.md now rounds to −.42.

## Runtime and memory (local, 16 cores, Windows, CSV input)

| stage | s |
|---|---|
| 1–3 clean tables, features, engine curves | 67 |
| 4 f01 (100 draws; engine-curve fits dominate) | 272 |
| 5 f02 | 75 |
| 6 f03 | 95 |
| 7–8 f04, f05 | 12 |
| 9 figures (v01 rescans one game-tracking CSV) | 29 |
| **total** | **548 s (9.1 min)** |

- Peak memory is 7.1 GB, reached in the 2025 game season. Kaggle allows about 30 GB.
- Kaggle has 4 CPUs, so expect roughly 25–40 minutes, well inside the 12-hour limit. The header says 30–45 minutes.
- Timings varied by up to 50% between my local runs because other agents were running on the same machine.

## Kaggle-specific risks
1. **polars version.**
   - Built on polars 2.0.0. The APIs used (`replace_strict`, `pivot(on=)`, `join(how="full", coalesce=True)`, `partition_by(as_dict=True)`, `top_k` in aggregations, `rank("ordinal")`, `unpivot`-free) have all existed since polars 1.0. The explode keyword arguments have a fallback.
   - If the image lacks polars or has an old version, the notebook fails at import. The fix is `pip install polars`, which needs internet.
   - **Needs one Kaggle run before publishing.**
2. **Input path** auto-detection is untested on Kaggle. It handles both the flat and the nested `/kaggle/input` layouts.
3. **CSV schema inference** uses the same options as `00_to_parquet.py`. Locally it reproduced every parquet table exactly. A different polars version could infer types differently; the check cell would catch that.
4. **Float summation order.** Analysis saw differences of ≤2.2e-16 in two parquets across runs. They do not reach any rounded number.
5. **Fonts.** The figures use DejaVu Sans, matplotlib's default, including the ✓ and ✗ glyphs. It is present on Kaggle.

## Open items
- Run once on Kaggle with the competition data attached and internet off: confirm polars, the path detection and the runtime. Dominic's go.
- Attach the executed version publicly, then put the link into the writeup appendix and the notebook header cell.
- LICENSE copyright name.
- If the viz agent changes v0x again, rebuild the notebook. The builder regenerates the figure cells from the scripts, so the figure cells pick up the new versions without hand edits. Then rerun.
  - The builder (`build_nb.py`) is in my session scratchpad, not in the repo. Move it to `notebook/` if more rebuilds are expected.
