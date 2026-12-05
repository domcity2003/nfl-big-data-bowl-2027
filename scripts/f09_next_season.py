"""FINAL step 9 (pre-registration Addendum D): does the fixed play count forecast next season better than the raw maximum?
Run: .venv/Scripts/python.exe scripts/f09_next_season.py
Each DL/OL/WR/DB player's first two consecutive seasons with >= 100 plays each. Season 1: raw max (RAW1) and exact
expected 100-play max (FIX1). Season 2 targets: FIX2 (primary), p90 (secondary), raw max (biased toward RAW1).
D1: mean over groups of r(FIX1, Y2) - r(RAW1, Y2). D2: partial r of Combine top speed / official 40 with FIX2 given FIX1.
Outputs: docs/handoffs/final_next_season.csv, final_next_season_players.csv.
"""
import sys

import numpy as np
import polars as pl
from scipy import stats

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, YDS_TO_MPH, pcorr  # noqa: E402
from scipy.special import gammaln  # noqa: E402


def emax(v, n):
    """exact expected max of n plays drawn without replacement (same as f07)."""
    v = np.sort(v)
    N = len(v)
    k = np.arange(1, N + 1)
    w = np.zeros(N)
    ok = k >= n
    lw = gammaln(k[ok]) - gammaln(n) - gammaln(k[ok] - n + 1) - (gammaln(N + 1) - gammaln(n + 1) - gammaln(N - n + 1))
    w[ok] = np.exp(lw)
    return float((w * v).sum())


rng = np.random.default_rng(SEED)
q = pl.read_parquet(P + "final_player_qualities.parquet")
info = (q.filter(pl.col("quality") == "top_speed")
        .select("nfl_id", "display_name", "combine_position", "c_val", "forty", "combine_height", "combine_weight"))
gp = (pl.read_parquet(P + "siga_game_plays.parquet").select("nfl_id", "season", "game_id", "play_id", "top_speed")
      .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0))
      .join(info.select("nfl_id", "combine_position"), on="nfl_id")
      .filter(pl.col("combine_position").is_in(GROUPS4)).sort("nfl_id", "season", "game_id", "play_id"))

rows = []
for (nid,), s in gp.group_by(["nfl_id"], maintain_order=True):
    by = {k[0]: v["top_speed"].to_numpy() * YDS_TO_MPH for k, v in s.group_by(["season"], maintain_order=True)}
    for s1 in (2023, 2024):
        v1, v2 = by.get(s1), by.get(s1 + 1)
        if v1 is not None and v2 is not None and len(v1) >= 100 and len(v2) >= 100:
            rows.append(dict(nfl_id=nid, season1=s1, n1=len(v1), n2=len(v2), raw1=v1.max(), fix1=emax(v1, 100),
                             raw2=v2.max(), fix2=emax(v2, 100), p90_2=np.percentile(v2, 90)))
            break
d = (pl.DataFrame(rows).join(info, on="nfl_id").rename({"combine_position": "group"})
     .with_columns((pl.col("c_val") * YDS_TO_MPH).alias("c_mph")).sort("group", "nfl_id"))
print(d.group_by("group").len().sort("group"))
d.write_csv("docs/handoffs/final_next_season_players.csv", float_precision=3)

TARGETS = {"fix2": "season-2 fixed 100 (primary)", "p90_2": "season-2 p90 (secondary)",
           "raw2": "season-2 raw max (favours raw)"}
idx = {g: np.where(d["group"].to_numpy() == g)[0] for g in GROUPS4}
A = {c: d[c].to_numpy().astype(float) for c in ["raw1", "fix1", "raw2", "fix2", "p90_2", "c_mph", "forty",
                                               "combine_height", "combine_weight", "n1", "n2"]}


def r(a, b):
    return np.corrcoef(a, b)[0, 1]


def d1(ix, t, f=r):
    return f(A["fix1"][ix], A[t][ix]) - f(A["raw1"][ix], A[t][ix])


def d2(ix, x, sign=1.0):
    m = np.isfinite(A[x][ix])
    ii = ix[m]
    X = np.column_stack([np.ones(len(ii)), A["fix1"][ii], A["combine_height"][ii], A["combine_weight"][ii]])
    return sign * pcorr(A[x][ii], A["fix2"][ii], X)


def sp(a, b):
    return stats.spearmanr(a, b).statistic


stats_fns = {f"D1 {t}": (lambda ix, t=t: d1(ix, t)) for t in TARGETS}
stats_fns["D1 fix2 spearman"] = lambda ix: d1(ix, "fix2", sp)
stats_fns["D2 combine top speed | FIX1"] = lambda ix: d2(ix, "c_mph")
stats_fns["D2 official 40 (faster +) | FIX1"] = lambda ix: d2(ix, "forty", -1.0)

boot = {k: {g: [] for g in GROUPS4} for k in stats_fns}
for _ in range(NB):
    bix = {g: ix[rng.integers(0, len(ix), len(ix))] for g, ix in idx.items()}
    for k, fn in stats_fns.items():
        for g in GROUPS4:
            boot[k][g].append(fn(bix[g]))

out = []
for k, fn in stats_fns.items():
    pt = {g: fn(idx[g]) for g in GROUPS4}
    bm = np.nanmean(np.array([boot[k][g] for g in GROUPS4]), axis=0)
    out.append(dict(stat=k, group="MEAN4", n=d.height, est=np.mean(list(pt.values())),
                    lo=np.nanpercentile(bm, 2.5), hi=np.nanpercentile(bm, 97.5)))
    for g in GROUPS4:
        b = np.array(boot[k][g])
        out.append(dict(stat=k, group=g, n=len(idx[g]), est=pt[g], lo=np.nanpercentile(b, 2.5),
                        hi=np.nanpercentile(b, 97.5)))
# the raw correlations behind D1, and exposure persistence
for g in GROUPS4 + ["ALL"]:
    ix = idx[g] if g != "ALL" else np.arange(d.height)
    rec = dict(stat="corr", group=g, n=len(ix))
    for t in TARGETS:
        rec[f"r_fix1_{t}"], rec[f"r_raw1_{t}"] = r(A["fix1"][ix], A[t][ix]), r(A["raw1"][ix], A[t][ix])
    rec["r_logplays_1_2"] = r(np.log(A["n1"][ix]), np.log(A["n2"][ix]))
    rec["r_raw1_logplays1"] = r(A["raw1"][ix], np.log(A["n1"][ix]))
    rec["r_fix1_logplays1"] = r(A["fix1"][ix], np.log(A["n1"][ix]))
    out.append(rec)
res = pl.DataFrame(out, infer_schema_length=None)
res.write_csv("docs/handoffs/final_next_season.csv", float_precision=4)
with pl.Config(tbl_rows=60, tbl_cols=20, float_precision=3, tbl_width_chars=250):
    print(res.filter(pl.col("stat") != "corr").select("stat", "group", "n", "est", "lo", "hi"))
    print(res.filter(pl.col("stat") == "corr").drop("est", "lo", "hi", "stat"))
