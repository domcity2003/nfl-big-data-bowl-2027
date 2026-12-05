"""FINAL step 6: the three decision tests of pre-registration Addendum A (docs/preregistration.md).
Run: .venv/Scripts/python.exe scripts/f06_decision.py   (after f01_qualities.py and f02_transfer.py)
A1 stopwatch tie: same group + class pairs whose official 40s differ by <= 0.02 s; does the higher tracked top speed
   pick the faster game player? Player bootstrap within group x class.
A2 held-out prediction: game top speed (mph) from forty + size + class (B0) vs B0 + tracked top speed (B1);
   leave-one-player-out MAE (primary) and leave-one-class-out centred MAE + within-class Spearman (secondary).
A3 equivalence: 90% bootstrap CI of the partial r for the 20 non-top-speed cells against |r| = 0.30.
Outputs: docs/handoffs/final_tiebreak.csv, final_tiebreak_pairs.csv, final_heldout.csv, final_equivalence.csv.
"""
import sys

import numpy as np
import polars as pl
from scipy import stats

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, QUALS, SEED, YDS_TO_MPH, design, load, pcorr  # noqa: E402

rng = np.random.default_rng(SEED)
d0 = load()
ts = (d0.filter((pl.col("quality") == "top_speed") & pl.col("combine_position").is_in(GROUPS4))
      .drop_nulls(["x", "y", "forty", "combine_height", "combine_weight"])
      .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan())
      .with_columns((pl.col("x") * YDS_TO_MPH).alias("c_mph"), (pl.col("y") * YDS_TO_MPH).alias("g_mph"))
      .sort("combine_position", "draft_class", "nfl_id"))
print("A-sample n =", ts.height, ts.group_by("combine_position").len().sort("combine_position").rows())

# ---------------- A1 stopwatch tie ----------------
G = ts["combine_position"].to_numpy()
C = ts["draft_class"].to_numpy()
ID = ts["nfl_id"].to_numpy()
F = ts["forty"].to_numpy().astype(float)
WT = ts["combine_weight"].to_numpy().astype(float)
TR = ts["c_mph"].to_numpy()
GM = ts["g_mph"].to_numpy()
strata = [np.where((G == g) & (C == c))[0] for g in GROUPS4 for c in (2023, 2024, 2025)]


def tie_pairs(idx_by_stratum, thr=0.02, wthr=None):
    """all within-stratum pairs (distinct players) with |forty diff| <= thr; returns arrays of (i, j)."""
    I, J = [], []
    for ix in idx_by_stratum:
        if len(ix) < 2:
            continue
        a, b = np.triu_indices(len(ix), 1)
        i, j = ix[a], ix[b]
        m = (ID[i] != ID[j]) & (np.abs(F[i] - F[j]) <= thr + 1e-9) & (TR[i] != TR[j])
        if wthr is not None:
            m &= np.abs(WT[i] - WT[j]) <= wthr
        I.append(i[m]); J.append(j[m])
    return (np.concatenate(I), np.concatenate(J)) if I else (np.array([], int), np.array([], int))


def tie_stats(I, J):
    pick_i = TR[I] > TR[J]
    gap = np.where(pick_i, GM[I] - GM[J], GM[J] - GM[I])   # game mph of the sensor pick minus the other
    return (gap > 0).mean() if len(gap) else np.nan, gap.mean() if len(gap) else np.nan, len(gap)


def a1(thr=0.02, wthr=None, label="primary"):
    I, J = tie_pairs(strata, thr, wthr)
    share, gap, n = tie_stats(I, J)
    grp = G[I]
    boots, bgaps, bgrp = [], [], {g: [] for g in GROUPS4}
    for _ in range(NB):
        rs = [ix[rng.integers(0, len(ix), len(ix))] if len(ix) else ix for ix in strata]
        bi, bj = tie_pairs(rs, thr, wthr)
        s, gp, _ = tie_stats(bi, bj)
        boots.append(s); bgaps.append(gp)
        for g in GROUPS4:
            m = G[bi] == g
            bgrp[g].append(tie_stats(bi[m], bj[m])[0] if m.any() else np.nan)
    rows = [dict(spec=label, group="POOLED", pairs=n, players=len(np.unique(np.r_[ID[I], ID[J]])),
                 correct=int(round(share * n)), share=share, lo=np.nanpercentile(boots, 2.5), hi=np.nanpercentile(boots, 97.5),
                 gap_mph=gap, gap_lo=np.nanpercentile(bgaps, 2.5), gap_hi=np.nanpercentile(bgaps, 97.5))]
    for g in GROUPS4:
        m = grp == g
        s, gp, ng = tie_stats(I[m], J[m])
        rows.append(dict(spec=label, group=g, pairs=ng, players=len(np.unique(np.r_[ID[I[m]], ID[J[m]]])),
                         correct=int(round(s * ng)) if ng else 0, share=s,
                         lo=np.nanpercentile(bgrp[g], 2.5), hi=np.nanpercentile(bgrp[g], 97.5),
                         gap_mph=gp, gap_lo=np.nan, gap_hi=np.nan))
    return rows, (I, J)


t1, (I0, J0) = a1()
t1b, _ = a1(0.02, 15.0, "sens: also within 15 lb")
t1c, _ = a1(0.03, None, "sens: threshold 0.03 s")
tb = pl.DataFrame(t1 + t1b + t1c)
tb.write_csv("docs/handoffs/final_tiebreak.csv", float_precision=4)
pick_i = TR[I0] > TR[J0]
pairs = pl.DataFrame(dict(
    group=G[I0], draft_class=C[I0],
    pick=np.where(pick_i, ts["display_name"].to_numpy()[I0], ts["display_name"].to_numpy()[J0]),
    other=np.where(pick_i, ts["display_name"].to_numpy()[J0], ts["display_name"].to_numpy()[I0]),
    pick_forty=np.where(pick_i, F[I0], F[J0]), other_forty=np.where(pick_i, F[J0], F[I0]),
    pick_tracked_mph=np.where(pick_i, TR[I0], TR[J0]), other_tracked_mph=np.where(pick_i, TR[J0], TR[I0]),
    pick_game_mph=np.where(pick_i, GM[I0], GM[J0]), other_game_mph=np.where(pick_i, GM[J0], GM[I0])))
pairs = pairs.with_columns((pl.col("pick_game_mph") > pl.col("other_game_mph")).alias("sensor_right"))
pairs.write_csv("docs/handoffs/final_tiebreak_pairs.csv", float_precision=3)
with pl.Config(tbl_rows=20, tbl_cols=12, float_precision=3, tbl_width_chars=200):
    print(tb)

# ---------------- A2 held-out prediction ----------------


def X_of(df, sensor, cls=True):
    cols = [df["forty"].to_numpy().astype(float), df["combine_height"].to_numpy().astype(float),
            df["combine_weight"].to_numpy().astype(float)]
    if cls:
        cl = df["draft_class"].to_numpy()
        cols += [(cl == 2024).astype(float), (cl == 2025).astype(float)]
    if sensor:
        cols.append(df["c_mph"].to_numpy())
    return np.column_stack([np.ones(df.height)] + cols)


def fit_pred(Xtr, ytr, Xte):
    b, *_ = np.linalg.lstsq(Xtr, ytr, rcond=None)
    return Xte @ b


loo_rows, lco_rows, err = [], [], []
for g in GROUPS4:
    s = ts.filter(pl.col("combine_position") == g)
    y = s["g_mph"].to_numpy()
    n = s.height
    e = {}
    for sensor in (False, True):
        X = X_of(s, sensor)
        p = np.array([fit_pred(np.delete(X, i, 0), np.delete(y, i), X[i:i + 1])[0] for i in range(n)])
        e[sensor] = np.abs(y - p)
    err.append(pl.DataFrame(dict(group=[g] * n, nfl_id=s["nfl_id"].to_numpy(), e0=e[False], e1=e[True])))
    # leave-one-class-out, centred within held-out class
    cl = s["draft_class"].to_numpy()
    ce, rho = {False: [], True: []}, {False: [], True: []}
    for c in (2023, 2024, 2025):
        tr, te = cl != c, cl == c
        for sensor in (False, True):
            X = X_of(s, sensor, cls=False)
            p = fit_pred(X[tr], y[tr], X[te])
            r = (y[te] - y[te].mean()) - (p - p.mean())
            ce[sensor].append(np.abs(r))
            rho[sensor].append(stats.spearmanr(p, y[te]).statistic)
    lco_rows.append(dict(group=g, n=n, mae_c_b0=np.concatenate(ce[False]).mean(), mae_c_b1=np.concatenate(ce[True]).mean(),
                         rho_b0=np.mean(rho[False]), rho_b1=np.mean(rho[True])))
E = pl.concat(err).sort("group", "nfl_id")
for g in GROUPS4 + ["POOLED"]:
    s = E if g == "POOLED" else E.filter(pl.col("group") == g)
    dlt = s["e0"].to_numpy() - s["e1"].to_numpy()
    bs = [dlt[rng.integers(0, len(dlt), len(dlt))].mean() for _ in range(NB)]
    loo_rows.append(dict(group=g, n=s.height, mae_b0=s["e0"].mean(), mae_b1=s["e1"].mean(), diff=dlt.mean(),
                         lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), share_better=(dlt > 0).mean()))
lco = pl.DataFrame(lco_rows)
# pooled leave-one-class-out (descriptive)
held = pl.DataFrame(loo_rows).join(lco, on="group", how="left", suffix="_lco")
held.write_csv("docs/handoffs/final_heldout.csv", float_precision=4)
with pl.Config(tbl_rows=10, tbl_cols=14, float_precision=3, tbl_width_chars=220):
    print(held)

# ---------------- A3 equivalence ----------------
eq = []
grid = pl.read_csv("docs/handoffs/final_transfer_grid.csv").filter(pl.col("primary"))
for g in GROUPS4:
    for q in QUALS:
        d = d0.filter((pl.col("combine_position") == g) & (pl.col("quality") == q)).drop_nulls(
            ["x", "y", "combine_height", "combine_weight"]).filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan())
        x, y = d["x"].to_numpy(), d["y"].to_numpy()
        X = design(d)
        r = pcorr(x, y, X)
        bs = []
        for _ in range(NB):
            i = rng.integers(0, len(x), len(x))
            try:
                v = pcorr(x[i], y[i], X[i])
            except Exception:
                continue
            if np.isfinite(v):
                bs.append(v)
        lo90, hi90 = np.percentile(bs, 5), np.percentile(bs, 95)
        gr = grid.filter((pl.col("group") == g) & (pl.col("quality") == q)).row(0, named=True)
        if gr["verdict"] == "transfers":
            lab = "transfers"
        elif lo90 > -0.30 and hi90 < 0.30:
            lab = "rules out a top-speed-sized link"
        else:
            lab = "inconclusive"
        eq.append(dict(group=g, quality=q, n=len(x), r_partial=r, lo90=lo90, hi90=hi90, q_bh=gr["q_bh"], label=lab))
eqd = pl.DataFrame(eq)
eqd.write_csv("docs/handoffs/final_equivalence.csv", float_precision=4)
with pl.Config(tbl_rows=30, tbl_cols=10, float_precision=3, tbl_width_chars=200):
    print(eqd)
print(eqd.group_by("label").len())
