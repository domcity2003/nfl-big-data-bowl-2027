"""FINAL step 11 (pre-registration Addendum F; not blind, see the addendum): does the Combine sensor preview
"faster than timed", plus the round-5 confound checks and comparators.
Run: .venv/Scripts/python.exe scripts/f11_sensor_and_checks.py   (after f09 and f10)
F1 partial r(sensor top speed, FIX1 / FIX2 | 40, height, weight). F2 leave-one-out MAE for FIX2, 40+size vs +sensor.
F3 E1 with extra controls one at a time; leave-one-out residual persistence. F4 p95 comparators for D1 and E1.
F5 232-player sample: partial r(sensor, game value | 40 + primary controls).
Outputs: docs/handoffs/final_sensor_checks.csv, final_sensor_checks_players.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, YDS_TO_MPH, design, load, pcorr, resid  # noqa: E402

rng = np.random.default_rng(SEED)
d = pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv").sort("group", "nfl_id")
q = (pl.read_parquet(P + "final_player_qualities.parquet").filter(pl.col("quality") == "top_speed")
     .select("nfl_id", "c_val", "combine_height", "combine_weight", "log_pick", "undrafted"))
d = d.join(q, on="nfl_id", how="left").with_columns((pl.col("c_val") * YDS_TO_MPH).alias("c_mph"))

# per-season play data: p95 and deep-zone coverage share
gp = (pl.read_parquet(P + "siga_game_plays.parquet").select("nfl_id", "season", "game_id", "play_id", "top_speed")
      .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0)))
p95 = gp.group_by("nfl_id", "season").agg((pl.col("top_speed").quantile(0.95, "linear") * YDS_TO_MPH).alias("p95"))
cov = (pl.read_parquet(P + "player_play.parquet").select("game_id", "play_id", "nfl_id", "coverage_assignment")
       .join(gp.select("game_id", "play_id", "nfl_id", "season"), on=["game_id", "play_id", "nfl_id"])
       .filter(pl.col("coverage_assignment").is_not_null() & (pl.col("coverage_assignment") != "NO_ASSIGNMENT"))
       .group_by("nfl_id", "season").agg(pl.col("coverage_assignment").str.contains("DEEP|QUARTERS").mean().alias("deep")))
for k in (1, 2):
    d = (d.with_columns((pl.col("season1") + k - 1).alias("_s"))
         .join(p95.rename({"season": "_s", "p95": f"p95_{k}"}), on=["nfl_id", "_s"], how="left")
         .join(cov.rename({"season": "_s", "deep": f"deep_{k}"}), on=["nfl_id", "_s"], how="left").drop("_s"))
d = d.sort("group", "nfl_id")
assert d.height == 114 and d["p95_1"].null_count() == 0 and d["c_mph"].null_count() == 1   # one player has no clean tracked 40
print("sensor missing:", d["c_mph"].null_count(), "| DB deep share missing:",
      d.filter(pl.col("group") == "DB")["deep_1"].null_count(), d.filter(pl.col("group") == "DB")["deep_2"].null_count())
idx = {g: np.where(d["group"].to_numpy() == g)[0] for g in GROUPS4}
A = {c: d[c].to_numpy().astype(float) for c in ["fix1", "fix2", "raw1", "raw2", "p95_1", "p95_2", "forty", "combine_height",
                                               "combine_weight", "c_mph", "log_pick", "undrafted", "n1", "n2",
                                               "season1", "deep_1", "deep_2"]}


def X(ix, *extra):
    cols = [np.ones(len(ix)), A["forty"][ix], A["combine_height"][ix], A["combine_weight"][ix]]
    for e in extra:
        v = A[e][ix].copy()
        v[~np.isfinite(v)] = np.nanmean(v)
        if v.std() > 1e-12:
            cols.append(v)
    return np.column_stack(cols)


def loo_mae_diff(ix):
    y = A["fix2"][ix]
    e = {}
    for sens in (False, True):
        Xm = X(ix, "c_mph") if sens else X(ix)
        p = np.empty(len(ix))
        for i in range(len(ix)):
            m = np.arange(len(ix)) != i
            b, *_ = np.linalg.lstsq(Xm[m], y[m], rcond=None)
            p[i] = Xm[i] @ b
        e[sens] = np.abs(y - p)
    return e[False], e[True]


r = lambda a, b: np.corrcoef(a, b)[0, 1]
fs = lambda ix: ix[np.isfinite(A["c_mph"][ix])]   # sensor statistics drop the player without a tracked 40
FN = {
    "F1 sensor vs FIX1 | 40+size": lambda ix: (lambda j: pcorr(A["c_mph"][j], A["fix1"][j], X(j)))(fs(ix)),
    "F1 sensor vs FIX2 | 40+size": lambda ix: (lambda j: pcorr(A["c_mph"][j], A["fix2"][j], X(j)))(fs(ix)),
    "F3 E1 + sensor": lambda ix: (lambda j: pcorr(A["fix1"][j], A["fix2"][j], X(j, "c_mph")))(fs(ix)),
    "F3 E1 + pick": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, "log_pick", "undrafted")),
    "F3 E1 + season pair": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, "season1")),
    "F3 E1 + log plays": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, "n1", "n2")),
    "F4 D1 FIX1 vs p95_1 (target FIX2)": lambda ix: r(A["fix1"][ix], A["fix2"][ix]) - r(A["p95_1"][ix], A["fix2"][ix]),
    "F4 r p95_1 vs FIX2": lambda ix: r(A["p95_1"][ix], A["fix2"][ix]),
    "F4 r FIX1 vs FIX2": lambda ix: r(A["fix1"][ix], A["fix2"][ix]),
    "F4 E1 with p95": lambda ix: pcorr(A["p95_1"][ix], A["p95_2"][ix], X(ix)),
}
A["n1"], A["n2"] = np.log(A["n1"]), np.log(A["n2"])
boot = {k: {g: [] for g in GROUPS4} for k in FN}
bmae = []
for _ in range(NB):
    bix = {g: ix[rng.integers(0, len(ix), len(ix))] for g, ix in idx.items()}
    for k, fn in FN.items():
        for g in GROUPS4:
            boot[k][g].append(fn(bix[g]))
out = []
for k, fn in FN.items():
    pt = {g: fn(idx[g]) for g in GROUPS4}
    bm = np.nanmean(np.array([boot[k][g] for g in GROUPS4]), axis=0)
    out.append(dict(stat=k, group="MEAN4", n=d.height, est=np.mean(list(pt.values())),
                    lo=np.nanpercentile(bm, 2.5), hi=np.nanpercentile(bm, 97.5)))
    for g in GROUPS4:
        b = np.array(boot[k][g])
        out.append(dict(stat=k, group=g, n=len(idx[g]), est=pt[g], lo=np.nanpercentile(b, 2.5), hi=np.nanpercentile(b, 97.5)))

# F3 DB deep-zone coverage share (DB only; one value, player bootstrap)
db = idx["DB"]
fdb = lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, "deep_1", "deep_2"))
bb = [fdb(db[rng.integers(0, len(db), len(db))]) for _ in range(NB)]
out.append(dict(stat="F3 E1 DB + deep-zone share (both seasons)", group="DB", n=len(db), est=fdb(db),
                lo=np.nanpercentile(bb, 2.5), hi=np.nanpercentile(bb, 97.5)))
out.append(dict(stat="F3 E1 DB without (reference)", group="DB", n=len(db),
                est=pcorr(A["fix1"][db], A["fix2"][db], X(db)), lo=np.nan, hi=np.nan))

# F2 leave-one-out MAE for season 2 (pooled over groups)
e0, e1 = [], []
for g, ix in idx.items():
    a, b = loo_mae_diff(fs(ix))
    e0.append(a), e1.append(b)
    out.append(dict(stat="F2 LOO MAE diff (B0 - B1, mph)", group=g, n=len(ix), est=(a - b).mean(), lo=np.nan, hi=np.nan))
e0, e1 = np.concatenate(e0), np.concatenate(e1)
dl = e0 - e1
bs = [dl[rng.integers(0, len(dl), len(dl))].mean() for _ in range(NB)]
out.append(dict(stat="F2 LOO MAE diff (B0 - B1, mph)", group="POOLED", n=len(dl), est=dl.mean(),
                lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)))
out.append(dict(stat="F2 LOO MAE B0 (mph)", group="POOLED", n=len(dl), est=e0.mean(), lo=np.nan, hi=np.nan))
out.append(dict(stat="F2 LOO MAE B1 (mph)", group="POOLED", n=len(dl), est=e1.mean(), lo=np.nan, hi=np.nan))

# F3 leave-one-out residual persistence
lr1, lr2 = np.full(d.height, np.nan), np.full(d.height, np.nan)
for g, ix in idx.items():
    Xg = X(ix)
    for k, (src, dst) in enumerate((("fix1", lr1), ("fix2", lr2))):
        y = A[src][ix]
        for i in range(len(ix)):
            m = np.arange(len(ix)) != i
            b, *_ = np.linalg.lstsq(Xg[m], y[m], rcond=None)
            dst[ix[i]] = y[i] - Xg[i] @ b
fast, slow = lr1 > 0.5, lr1 < -0.5
out += [dict(stat="F3 LOO fast (>+0.5) stays positive", group="ALL", n=int(fast.sum()), est=(lr2[fast] > 0).mean(), lo=np.nan, hi=np.nan),
        dict(stat="F3 LOO slow (<-0.5) stays negative", group="ALL", n=int(slow.sum()), est=(lr2[slow] < 0).mean(), lo=np.nan, hi=np.nan),
        dict(stat="F3 LOO fast season-2 mean (mph)", group="ALL", n=int(fast.sum()), est=lr2[fast].mean(), lo=np.nan, hi=np.nan),
        dict(stat="F3 LOO slow season-2 mean (mph)", group="ALL", n=int(slow.sum()), est=lr2[slow].mean(), lo=np.nan, hi=np.nan)]
for g, ix in idx.items():
    f = fast[ix]
    out.append(dict(stat="F3 LOO fast stays positive, by group", group=g, n=int(f.sum()),
                    est=(lr2[ix][f] > 0).mean() if f.any() else np.nan, lo=np.nan, hi=np.nan))

# F5 pre-draft context on the 232-player sample
ts = (load().filter((pl.col("quality") == "top_speed") & pl.col("combine_position").is_in(GROUPS4))
      .drop_nulls(["x", "y", "forty", "combine_height", "combine_weight"])
      .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()).sort("combine_position", "nfl_id"))
assert ts.height == 232
f5 = {}
for g in GROUPS4:
    s = ts.filter(pl.col("combine_position") == g)
    x, y, Xd = s["x"].to_numpy(), s["y"].to_numpy(), design(s, extra=("forty",))
    f5[g] = (pcorr(x, y, Xd), [])
    for _ in range(NB):
        i = rng.integers(0, len(x), len(x))
        f5[g][1].append(pcorr(x[i], y[i], Xd[i]))
bm = np.nanmean(np.array([f5[g][1] for g in GROUPS4]), axis=0)
out.append(dict(stat="F5 sensor vs game | 40 + primary controls", group="MEAN4", n=232,
                est=np.mean([f5[g][0] for g in GROUPS4]), lo=np.nanpercentile(bm, 2.5), hi=np.nanpercentile(bm, 97.5)))
for g in GROUPS4:
    out.append(dict(stat="F5 sensor vs game | 40 + primary controls", group=g, n=None, est=f5[g][0],
                    lo=np.nanpercentile(f5[g][1], 2.5), hi=np.nanpercentile(f5[g][1], 97.5)))

res = pl.DataFrame(out, infer_schema_length=None)
res.write_csv("docs/handoffs/final_sensor_checks.csv", float_precision=4)
d.select("nfl_id", "display_name", "group", "forty", "c_mph", "fix1", "fix2", "p95_1", "p95_2", "deep_1", "deep_2") \
    .write_csv("docs/handoffs/final_sensor_checks_players.csv", float_precision=3)
with pl.Config(tbl_rows=80, float_precision=3, tbl_width_chars=200, fmt_str_lengths=60):
    print(res)
    print(d.filter(pl.col("display_name").is_in(["Kamren Kinchens", "Cole Bishop"])).select("display_name", "forty", "c_mph", "fix1", "fix2"))
