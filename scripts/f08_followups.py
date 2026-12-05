"""FINAL step 8: pre-registration Addendum C (docs/preregistration.md), follow-ups from review round 2.
Run: .venv/Scripts/python.exe scripts/f08_followups.py   (after f01, f02, f06)
C1 partial r of Combine top speed with the raw all-plays game max vs the expected 100-play max (g_val); rank moves.
C2 attempt-to-attempt repeatability of the sensor top speed residual on the official forty.
C3 40-to-game-speed card from forty + height + weight, with an 80% leave-one-out range.
Outputs: docs/handoffs/final_c1_rawmax.csv, final_c2_residual_rel.csv, final_c3_card.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, YDS_TO_MPH, design, load, pcorr  # noqa: E402

rng = np.random.default_rng(SEED)
d0 = load()
ts = (d0.filter((pl.col("quality") == "top_speed") & pl.col("combine_position").is_in(GROUPS4))
      .drop_nulls(["x", "y", "forty", "combine_height", "combine_weight"])
      .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()).sort("combine_position", "nfl_id"))
assert ts.height == 232
raw = (pl.read_parquet(P + "siga_game_plays.parquet").select("nfl_id", "top_speed")
       .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0))
       .group_by("nfl_id").agg(pl.col("top_speed").max().alias("raw_max")))
ts = ts.join(raw, on="nfl_id", how="left").sort("combine_position", "nfl_id")
assert ts["raw_max"].null_count() == 0

# ---------------- C1 ----------------
rows, boots = [], {}
for pick in (True, False):
    diffs_b = np.zeros((NB, 4))
    for k, g in enumerate(GROUPS4):
        s = ts.filter(pl.col("combine_position") == g)
        x, yb, ya = s["x"].to_numpy(), s["y"].to_numpy(), s["raw_max"].to_numpy()
        X = design(s, pick=pick)
        rb, ra = pcorr(x, yb, X), pcorr(x, ya, X)
        bs = []
        for b in range(NB):
            i = rng.integers(0, len(x), len(x))
            v = pcorr(x[i], yb[i], X[i]) - pcorr(x[i], ya[i], X[i])
            diffs_b[b, k] = v
            bs.append(v)
        # rank moves (descriptive): rank by raw max vs by g_val within group
        r_raw = s["raw_max"].rank("ordinal", descending=True).cast(pl.Int64).to_numpy()
        r_fix = s["y"].rank("ordinal", descending=True).cast(pl.Int64).to_numpy()
        rows.append(dict(controls="primary" if pick else "no pick", group=g, n=len(x), r_raw_max=ra, r_fixed100=rb,
                         diff=rb - ra, lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5),
                         share_move5=float((np.abs(r_raw - r_fix) >= 5).mean()),
                         max_move=int(np.abs(r_raw - r_fix).max())))
    m = np.nanmean(diffs_b, axis=1)
    sub = [r for r in rows if r["controls"] == ("primary" if pick else "no pick")]
    rows.append(dict(controls="primary" if pick else "no pick", group="MEAN4", n=232,
                     r_raw_max=np.mean([r["r_raw_max"] for r in sub]), r_fixed100=np.mean([r["r_fixed100"] for r in sub]),
                     diff=np.mean([r["diff"] for r in sub]), lo=np.nanpercentile(m, 2.5), hi=np.nanpercentile(m, 97.5),
                     share_move5=float(np.mean([r["share_move5"] for r in sub])), max_move=max(r["max_move"] for r in sub)))
c1 = pl.DataFrame(rows)
c1.write_csv("docs/handoffs/final_c1_rawmax.csv", float_precision=4)

# ---------------- C2 ----------------
ca = pl.read_parquet(P + "siga_combine_attempts.parquet").sort("event_id")
glitch = pl.read_parquet(P + "clean_forty_attempts.parquet").select("event_id", "start_glitch")
ca = ca.join(glitch, on="event_id", how="left").with_columns(pl.col("start_glitch").fill_null(False))
f = ca.filter((pl.col("drill") == "FORTY_YARD_DASH") & ~pl.col("start_glitch")).drop_nulls("top_speed")
att = (f.sort("nfl_id", "attempt", "event_id").group_by("nfl_id").agg(pl.col("top_speed").head(2))
       .filter(pl.col("top_speed").list.len() == 2)
       .with_columns(pl.col("top_speed").list.get(0).alias("t1"), pl.col("top_speed").list.get(1).alias("t2")))
a2 = ts.select("nfl_id", "combine_position", "forty").join(att.select("nfl_id", "t1", "t2"), on="nfl_id").sort(
    "combine_position", "nfl_id")
c2rows = []
for g in GROUPS4:
    s = a2.filter(pl.col("combine_position") == g)
    F = np.column_stack([np.ones(s.height), s["forty"].to_numpy()])
    t1, t2 = s["t1"].to_numpy() * YDS_TO_MPH, s["t2"].to_numpy() * YDS_TO_MPH

    def res_r(i):
        e1 = t1[i] - F[i] @ np.linalg.lstsq(F[i], t1[i], rcond=None)[0]
        e2 = t2[i] - F[i] @ np.linalg.lstsq(F[i], t2[i], rcond=None)[0]
        return np.corrcoef(e1, e2)[0, 1]

    idx = np.arange(s.height)
    r = res_r(idx)
    bs = [res_r(rng.integers(0, s.height, s.height)) for _ in range(NB)]
    c2rows.append(dict(group=g, n=s.height, r_resid=r, lo=np.nanpercentile(bs, 2.5), hi=np.nanpercentile(bs, 97.5),
                       sb_mean2=2 * r / (1 + r), r_raw_attempts=np.corrcoef(t1, t2)[0, 1]))
c2 = pl.DataFrame(c2rows)
c2.write_csv("docs/handoffs/final_c2_residual_rel.csv", float_precision=4)

# ---------------- C3 ----------------
c3rows = []
for g in GROUPS4:
    s = ts.filter(pl.col("combine_position") == g)
    y = s["y"].to_numpy() * YDS_TO_MPH
    X = np.column_stack([np.ones(s.height), s["forty"].to_numpy(), s["combine_height"].to_numpy().astype(float),
                         s["combine_weight"].to_numpy().astype(float)])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    loo = np.array([y[i] - X[i] @ np.linalg.lstsq(np.delete(X, i, 0), np.delete(y, i), rcond=None)[0]
                    for i in range(s.height)])
    q10, q90 = np.percentile(loo, [10, 90])
    hm, wm = np.median(X[:, 2]), np.median(X[:, 3])
    for lab, fq in zip(["fast (25th pct)", "median", "slow (75th pct)"], np.percentile(X[:, 1], [25, 50, 75])):
        pred = b @ [1, fq, hm, wm]
        c3rows.append(dict(group=g, n=s.height, forty_label=lab, forty=round(float(fq), 2), pred_mph=pred,
                           lo80=pred + q10, hi80=pred + q90, per_0p1s=-b[1] * 0.1, loo_mae=np.abs(loo).mean()))
c3 = pl.DataFrame(c3rows)
c3.write_csv("docs/handoffs/final_c3_card.csv", float_precision=4)
with pl.Config(tbl_rows=30, tbl_cols=12, float_precision=3, tbl_width_chars=220):
    print(c1)
    print(c2)
    print(c3)
