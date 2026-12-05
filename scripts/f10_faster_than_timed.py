"""FINAL step 10 (pre-registration Addendum E): is playing faster or slower than the 40 predicts a repeatable trait?
Run: .venv/Scripts/python.exe scripts/f10_faster_than_timed.py   (after f09_next_season.py)
Sample: f09's player table (first two consecutive seasons with >= 100 plays each) with official 40, height, weight.
E1: per group partial r(FIX1, FIX2 | forty, height, weight); mean of four, player bootstrap within group.
Contrast: same with RAW1, RAW2. Sensitivity: + role share. Descriptive: persistence of "faster than timed" (> +0.5 mph).
Outputs: docs/handoffs/final_faster_than_timed.csv, final_faster_than_timed_players.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, pcorr, resid  # noqa: E402

rng = np.random.default_rng(SEED)
ROLE = {"DL": "edge_share", "OL": "tackle_share", "WR": "slot_share", "DB": "cb_share"}
d = (pl.read_csv("docs/handoffs/final_next_season_players.csv")
     .join(pl.read_parquet(P + "final_roles.parquet").select("nfl_id", *ROLE.values()), on="nfl_id", how="left")
     .drop_nulls(["forty", "combine_height", "combine_weight"]).sort("group", "nfl_id"))
d = d.with_columns(pl.struct("group", *ROLE.values()).map_elements(lambda s: s[ROLE[s["group"]]], return_dtype=pl.Float64)
                   .alias("role"))
# deviation (added after E1 ran, before writing): DB role as high-safety share of tracked plays, since slot corners and
# deep safeties get different chances to run fast and cb_share cannot tell them apart
hs = (pl.read_parquet(P + "siga_game_plays.parquet").group_by("nfl_id")
      .agg((pl.col("lined_up_position") == "HIGH_SAFETY").mean().alias("hs_share")))
d = d.join(hs, on="nfl_id", how="left").with_columns(
    pl.when(pl.col("group") == "DB").then(pl.col("hs_share")).otherwise(pl.col("role")).alias("role_dev"))
print(d.group_by("group").len().sort("group"), "role missing:", d["role"].null_count())
idx = {g: np.where(d["group"].to_numpy() == g)[0] for g in GROUPS4}
A = {c: d[c].to_numpy().astype(float) for c in ["fix1", "fix2", "raw1", "raw2", "forty", "combine_height",
                                               "combine_weight", "role", "role_dev"]}


def X(ix, role=False):
    cols = [np.ones(len(ix)), A["forty"][ix], A["combine_height"][ix], A["combine_weight"][ix]]
    if role:
        rc = "role_dev" if role == "dev" else "role"
        cols.append(np.nan_to_num(A[rc][ix], nan=np.nanmean(A[rc][ix])))
    return np.column_stack(cols)


fns = {"E1 fixed 100 (primary)": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix)),
       "contrast: raw max": lambda ix: pcorr(A["raw1"][ix], A["raw2"][ix], X(ix)),
       "sens: + role share": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, True)),
       "dev: + role, DB = high-safety share": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix, "dev")),
       "diff fixed - raw": lambda ix: pcorr(A["fix1"][ix], A["fix2"][ix], X(ix)) - pcorr(A["raw1"][ix], A["raw2"][ix], X(ix))}
boot = {k: {g: [] for g in GROUPS4} for k in fns}
for _ in range(NB):
    bix = {g: ix[rng.integers(0, len(ix), len(ix))] for g, ix in idx.items()}
    for k, fn in fns.items():
        for g in GROUPS4:
            boot[k][g].append(fn(bix[g]))
out = []
for k, fn in fns.items():
    pt = {g: fn(idx[g]) for g in GROUPS4}
    bm = np.nanmean(np.array([boot[k][g] for g in GROUPS4]), axis=0)
    out.append(dict(stat=k, group="MEAN4", n=d.height, est=np.mean(list(pt.values())),
                    lo=np.nanpercentile(bm, 2.5), hi=np.nanpercentile(bm, 97.5)))
    for g in GROUPS4:
        b = np.array(boot[k][g])
        out.append(dict(stat=k, group=g, n=len(idx[g]), est=pt[g], lo=np.nanpercentile(b, 2.5), hi=np.nanpercentile(b, 97.5)))

# residuals (mph vs the 40-plus-size expectation, fitted within group and season)
res1, res2 = np.full(d.height, np.nan), np.full(d.height, np.nan)
for g, ix in idx.items():
    res1[ix], res2[ix] = resid(A["fix1"][ix], X(ix)), resid(A["fix2"][ix], X(ix))
d = d.with_columns(pl.Series("res1", res1), pl.Series("res2", res2))
fast = d.filter(pl.col("res1") > 0.5)
slow = d.filter(pl.col("res1") < -0.5)
out.append(dict(stat="persist: faster (>+0.5) stays positive", group="ALL", n=fast.height,
                est=(fast["res2"] > 0).mean(), lo=np.nan, hi=np.nan))
out.append(dict(stat="persist: slower (<-0.5) stays negative", group="ALL", n=slow.height,
                est=(slow["res2"] < 0).mean(), lo=np.nan, hi=np.nan))
out.append(dict(stat="mean season-2 residual of the faster group (mph)", group="ALL", n=fast.height,
                est=fast["res2"].mean(), lo=np.nan, hi=np.nan))
out.append(dict(stat="mean season-2 residual of the slower group (mph)", group="ALL", n=slow.height,
                est=slow["res2"].mean(), lo=np.nan, hi=np.nan))
res = pl.DataFrame(out)
res.write_csv("docs/handoffs/final_faster_than_timed.csv", float_precision=4)
d.select("nfl_id", "display_name", "group", "season1", "n1", "n2", "forty", "fix1", "fix2", "raw1", "raw2", "res1", "res2", "role", "role_dev") \
    .write_csv("docs/handoffs/final_faster_than_timed_players.csv", float_precision=3)
with pl.Config(tbl_rows=40, float_precision=3, tbl_width_chars=200, fmt_str_lengths=60):
    print(res)
    print(d.sort("res1", descending=True).select("display_name", "group", "forty", "n1", "n2", "res1", "res2").head(12))
    print(d.sort("res1").select("display_name", "group", "forty", "n1", "n2", "res1", "res2").head(8))
