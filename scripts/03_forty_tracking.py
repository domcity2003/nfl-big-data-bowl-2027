"""Rebuild 40-yard dash times from combine tracking and validate against official forty / ten_yd_split.
Run: .venv/Scripts/python.exe scripts/03_forty_tracking.py
Writes data/parquet/clean_forty_attempts.parquet (per attempt) and clean_forty_tracking.parquet (per player).

Geometry (found in data-check, 2026-10-10): the forty clip is in a stadium field frame, same in all years.
Start line is x=10, finish line x=50, run in +x along y ~ -0.7. The clip starts just after motion onset
(first-frame speed ~0.6 yd/s) and ends just past x=50, so there is no long run-in/run-out to trim.
The sensor sits ~0.3-1.0 yd ahead of the start line in stance, so the 10/20/40 marks are the x=20/30/50
line crossings (like the lasers), not displacement from the first frame.
Start = first time speed reaches START_SPEED (2 yd/s), interpolated. That rule beat first-frame,
back-extrapolated onset and displacement thresholds in the check (see docs/handoffs/data-check.md).
"""
import numpy as np
import polars as pl

START_SPEED = 2.0          # yd/s; start of the timed run (pre-specified, sensitivity at 1.5/2.5 in handoff)
LINES = {"t10": 20.0, "t20": 30.0, "t40": 50.0}   # x of the 10, 20, 40 yard lines
rng = np.random.default_rng(2027)


def cross(t, arr, level):
    """Interpolated first time arr reaches level (arr roughly increasing). NaN if never."""
    if np.nanmax(arr) < level:
        return np.nan
    i = int(np.argmax(arr >= level))
    if i == 0:
        return t[0]
    return t[i - 1] + (level - arr[i - 1]) / (arr[i] - arr[i - 1]) * (t[i] - t[i - 1])


def attempt_features(g):
    x, s, a = g["x"].to_numpy(), g["s"].to_numpy(), g["a"].to_numpy()
    t = np.arange(len(x)) * 0.1                       # all clips are exactly 0.1 s spaced (checked)
    t0 = cross(t, s, START_SPEED)
    out = dict(event_id=g["event_id"][0], nfl_id=g["nfl_id"][0], draft_year=g["draft_year"][0],
               attempt=g["attempt"][0], frames=len(x), x_first=x[0], s_first=s[0], t_start=t0)
    for k, line in LINES.items():
        out[k] = cross(t, x, line) - t0
    out["fly30"] = out["t40"] - out["t10"]              # 10->40 split, independent of the start rule
    early = (t >= t0) & (t <= t0 + 1.0)
    out["peak_accel_1s"] = float(a[early].max()) if early.any() else np.nan   # yd/s^2, first second
    out["peak_accel"] = float(a[: int(np.argmax(x >= 30)) + 1].max())        # before the 20-yd line
    out["max_speed"] = float(s.max())                                      # yd/s
    out["start_flag"] = bool(x[0] > 12 or t0 > 1.0)                        # odd clip start
    return out


def boot_ci(f, *arrs, n=2000):
    idx = rng.integers(0, len(arrs[0]), (n, len(arrs[0])))
    vals = [f(*[a[i] for a in arrs]) for i in idx]
    return np.percentile(vals, [2.5, 97.5])


def agreement(track, off, label):
    """Correlation, bias, MAE, Bland-Altman limits, with bootstrap CIs."""
    m = ~(np.isnan(track) | np.isnan(off))
    tr, of = track[m], off[m]
    d = tr - of
    r = np.corrcoef(tr, of)[0, 1]
    r_ci = boot_ci(lambda a, b: np.corrcoef(a, b)[0, 1], tr, of)
    b_ci = boot_ci(np.mean, d)
    loa = (d.mean() - 1.96 * d.std(ddof=1), d.mean() + 1.96 * d.std(ddof=1))
    dc = d - d.mean()                                      # after removing the constant bias
    ba_slope = np.polyfit((tr + of) / 2, d, 1)[0]          # proportional bias check
    print(f"{label:34s} n={m.sum():3d} r={r:.3f} [{r_ci[0]:.3f},{r_ci[1]:.3f}] bias={d.mean():+.3f} "
          f"[{b_ci[0]:+.3f},{b_ci[1]:+.3f}] sd={d.std(ddof=1):.3f} MAE={np.abs(d).mean():.3f} "
          f"MAE_debiased={np.abs(dc).mean():.3f} LoA=[{loa[0]:+.3f},{loa[1]:+.3f}] BA_slope={ba_slope:+.3f}")
    return d


if __name__ == "__main__":
    ct = (pl.scan_parquet("data/parquet/combine_tracking.parquet")
          .filter((pl.col("drill_name") == "FORTY_YARD_DASH") & (pl.col("entity_type") == "PLAYER"))
          .sort("event_id", "time").collect())
    cr = pl.read_parquet("data/parquet/combine_results.parquet")
    att = pl.DataFrame([attempt_features(g) for _, g in ct.group_by("event_id", maintain_order=True)])
    print("attempts:", att.height, "players:", att["nfl_id"].n_unique(),
          "| missing a line crossing:", att.select(pl.col("t40").is_nan().sum()).item(),
          "| odd starts:", att["start_flag"].sum())

    # Start-glitch flag: some clips (mostly 2024) start late, giving 10-yd splits near 1.2 s (impossible).
    # The 10->40 part is clean, so flag attempts whose t10 is far from what their fly30 predicts (> 3 robust SD).
    beta = np.polyfit(att["fly30"].to_numpy(), att["t10"].to_numpy(), 1)
    res = att["t10"].to_numpy() - np.polyval(beta, att["fly30"].to_numpy())
    mad = 1.4826 * np.median(np.abs(res - np.median(res)))
    att = att.with_columns(pl.Series("start_glitch", np.abs(res - np.median(res)) > 3 * mad))
    print(f"t10 ~ fly30 fit {beta.round(3)}, robust sd {mad:.3f}s; glitch-flagged attempts:",
          att["start_glitch"].sum(), "by year:", att.filter("start_glitch")["draft_year"].value_counts().sort("draft_year").rows())

    # best attempt per player = fastest tracked 40 among clean attempts (official forty is the best attempt)
    best = (att.sort("start_glitch", "t40").group_by("nfl_id")
            .agg(pl.all().first(), pl.len().alias("n_attempts"), pl.col("start_glitch").all().alias("all_glitch"))
            .join(cr.select("nfl_id", "combine_position", "combine_weight", "forty", "ten_yd_split"), on="nfl_id"))
    # sensitivity: the attempt whose 40 is closest to the official one (uses the official time, so optimistic)
    bias40 = (best["t40"] - best["forty"]).mean()
    match = (att.join(cr.select("nfl_id", "forty", "ten_yd_split"), on="nfl_id")
             .with_columns((pl.col("t40") - bias40 - pl.col("forty")).abs().alias("gap"))
             .sort("gap").group_by("nfl_id").first())

    print("players whose every attempt is glitch-flagged:", best["all_glitch"].sum())
    print("\n== Agreement, fastest clean attempt (primary) ==")
    for yr in (None, 2023, 2024, 2025):
        b = best if yr is None else best.filter(pl.col("draft_year") == yr)
        tag = "all" if yr is None else str(yr)
        agreement(b["t40"].to_numpy(), b["forty"].to_numpy(), f"40 yd  {tag}")
        agreement(b["t10"].to_numpy(), b["ten_yd_split"].to_numpy(), f"10 yd  {tag}")
        agreement(b["fly30"].to_numpy(), (b["forty"] - b["ten_yd_split"]).to_numpy(), f"10-40 fly30 {tag}")
    print("\n== Agreement, attempt matched to official (sensitivity) ==")
    agreement(match["t40"].to_numpy(), match["forty"].to_numpy(), "40 yd matched")
    agreement(match["t10"].to_numpy(), match["ten_yd_split"].to_numpy(), "10 yd matched")

    # start-rule sensitivity: other speed thresholds (does not change the saved table)
    print("\n== Start-speed sensitivity (fastest attempt) ==")
    for thr in (1.0, 1.5, 2.5, 3.0):
        rows = []
        for _, g in ct.group_by("event_id", maintain_order=True):
            x, s = g["x"].to_numpy(), g["s"].to_numpy(); t = np.arange(len(x)) * 0.1
            t0 = cross(t, s, thr)
            rows.append(dict(nfl_id=g["nfl_id"][0], t40=cross(t, x, 50) - t0, t10=cross(t, x, 20) - t0))
        b = (pl.DataFrame(rows).sort("t40").group_by("nfl_id").first()
             .join(cr.select("nfl_id", "forty", "ten_yd_split"), on="nfl_id").drop_nulls())
        print(f"start at {thr} yd/s: r40={np.corrcoef(b['t40'], b['forty'])[0,1]:.3f} "
              f"sd40={(b['t40']-b['forty']).std():.3f}  r10={np.corrcoef(b['t10'], b['ten_yd_split'])[0,1]:.3f} "
              f"sd10={(b['t10']-b['ten_yd_split']).std():.3f}")

    # outliers: residual beyond 3 SD after removing bias
    best = best.with_columns((pl.col("t40") - pl.col("forty")).alias("res40"),
                             (pl.col("t10") - pl.col("ten_yd_split")).alias("res10"))
    for c in ("res40", "res10"):
        z = best.drop_nulls(c)
        mu, sd = z[c].mean(), z[c].std()
        out = z.filter((pl.col(c) - mu).abs() > 3 * sd)
        print(f"\noutliers {c} (|res-bias|>3sd={3*sd:.3f}s): {out.height}")
        print(out.select("nfl_id", "draft_year", "combine_position", "n_attempts", "t40", "forty", "t10",
                         "ten_yd_split", "x_first", "s_first", "start_flag"))

    # size of the "tracking fills gaps" pool
    gaps40 = best.filter(pl.col("forty").is_null()); gaps10 = best.filter(pl.col("ten_yd_split").is_null())
    print("\nplayers with tracked 40 but no official forty:", gaps40.height, "| no official ten split:", gaps10.height)
    print(gaps40.group_by("combine_position").len().sort("combine_position"))
    print("players with neither tracked nor official 40:", cr.filter(pl.col("forty").is_null() & ~pl.col("nfl_id").is_in(best["nfl_id"].implode())).height,
          "| official only (no tracking):", cr.filter(pl.col("forty").is_not_null() & ~pl.col("nfl_id").is_in(best["nfl_id"].implode())).height)

    # calibrated times: add the constant bias so tracked values sit on the official scale (one constant, all years)
    b40, b10 = best["res40"].mean(), best["res10"].mean()
    clean = best.with_columns((pl.col("t40") - b40).alias("t40_cal"), (pl.col("t10") - b10).alias("t10_cal"),
                              (pl.col("t20") - (b40 + b10) / 2).alias("t20_cal"),
                              pl.coalesce("forty", pl.col("t40") - b40).alias("forty_filled"),
                              pl.coalesce("ten_yd_split", pl.col("t10") - b10).alias("ten_filled"),
                              pl.col("forty").is_null().alias("forty_was_missing"),
                              # per-year calibration (bias differs: 2025 is ~0.07 s closer than 2023/2024)
                              (pl.col("t40") - pl.col("res40").mean().over("draft_year")).alias("t40_cal_yr"),
                              (pl.col("t10") - pl.col("res10").mean().over("draft_year")).alias("t10_cal_yr"))
    print(f"\ncalibration constants: 40 {b40:+.3f}s, 10 {b10:+.3f}s")
    att.write_parquet("data/parquet/clean_forty_attempts.parquet")
    clean.drop("combine_position", "combine_weight").write_parquet("data/parquet/clean_forty_tracking.parquet")
    print("wrote clean_forty_attempts", att.shape, "clean_forty_tracking", clean.shape)
