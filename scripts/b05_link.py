"""SIGNAL-B step 3: like-for-like link, Combine engine curve vs game engine curve, per position group.
Run: .venv/Scripts/python.exe scripts/b05_link.py
Reads sigb_profiles (b04), sigb_combine_attempts (b03). Writes docs-ready summary to stdout and
data/parquet/sigb_link.parquet (one row per group x measure x sample).

For each group and each measure pair (c_a0 vs g_a0, c_v0 vs g_v0, plus combine max speed vs game v0):
- raw r, and partial r controlling height, weight, log_pick, undrafted, draft class dummies (residualise both).
- bootstrap 95% CI (2000 resamples) for the partial r.
- disattenuated partial r = partial r / sqrt(rel_combine * rel_game), reliabilities from b03/b04 (per group).
- samples: all classes, 2023-24 only, 2025 only (holdout / replication).
"""
import numpy as np
import polars as pl

P = "data/parquet/"
rng = np.random.default_rng(2027)
prof = pl.read_parquet(P + "sigb_profiles.parquet")
att = pl.read_parquet(P + "sigb_combine_attempts.parquet")
GROUPS = ["DB", "DL", "OL", "TE", "WR"]
PAIRS = [("c_a0", "g_a0", "a0", "a0"), ("c_v0", "g_v0", "v0", "v0"), ("c_smax", "g_v0", "smax", "v0")]


def comb_rel(grp, col):
    """Reliability of the mean of the player's attempts (Spearman-Brown of attempt-to-attempt r)."""
    a = (att.filter(pl.col("combine_position") == grp).sort("nfl_id", "attempt").group_by("nfl_id")
         .agg(pl.col(col).head(2)).filter(pl.col(col).list.len() == 2))
    x = np.array(a[col].to_list(), float)
    x = x[np.isfinite(x).all(1)]
    r = np.corrcoef(x[:, 0], x[:, 1])[0, 1]
    return 2 * r / (1 + r)


def game_rel(grp, c):
    d = prof.filter(pl.col("combine_position") == grp).select(f"h0_{c}", f"h1_{c}").drop_nulls().to_numpy()
    return np.corrcoef(d[:, 0], d[:, 1])[0, 1]


def controls(d, with_class=True):
    cols = [d["combine_height"].to_numpy(), d["combine_weight"].to_numpy().astype(float),
            d["log_pick"].to_numpy(), d["undrafted"].cast(pl.Float64).to_numpy()]
    if with_class:
        for yr in (2024, 2025):
            cols.append((d["draft_class"] == yr).cast(pl.Float64).to_numpy())
    X = np.column_stack([np.ones(d.height)] + cols)
    keep = X.std(0) > 0
    keep[0] = True
    return X[:, keep]


def resid(y, X):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ b


def partial_r(x, y, X):
    return np.corrcoef(resid(x, X), resid(y, X))[0, 1]


rows = []
for grp in GROUPS:
    for cc, gc, ca, ga in PAIRS:
        rc = comb_rel(grp, {"c_a0": "a0", "c_v0": "v0", "c_smax": "smax"}[cc])
        rg = game_rel(grp, ga)
        for samp in ("all", "2023-24", "2025"):
            d = prof.filter((pl.col("combine_position") == grp)).drop_nulls([cc, gc, "combine_height", "combine_weight"])
            if samp == "2023-24":
                d = d.filter(pl.col("draft_class") < 2025)
            elif samp == "2025":
                d = d.filter(pl.col("draft_class") == 2025)
            n = d.height
            if n < 8:
                rows.append(dict(group=grp, pair=f"{cc}~{gc}", sample=samp, n=n)); continue
            x, y = d[cc].to_numpy(), d[gc].to_numpy()
            X = controls(d, with_class=(samp != "2025"))
            pr = partial_r(x, y, X)
            boots = []
            for _ in range(2000):
                i = rng.integers(0, n, n)
                try:
                    boots.append(partial_r(x[i], y[i], X[i]))
                except Exception:
                    pass
            lo, hi = np.nanpercentile(boots, [2.5, 97.5])
            rel = np.sqrt(max(rc, 0.05) * max(rg, 0.05))
            rows.append(dict(group=grp, pair=f"{cc}~{gc}", sample=samp, n=n, r_raw=np.corrcoef(x, y)[0, 1],
                             r_partial=pr, ci_lo=lo, ci_hi=hi, rel_combine=rc, rel_game=rg,
                             r_disatt=pr / rel, ci_lo_dis=lo / rel, ci_hi_dis=hi / rel))
res = pl.DataFrame(rows)
res.write_parquet(P + "sigb_link.parquet")
with pl.Config(tbl_rows=100, tbl_cols=20, float_precision=2, tbl_width_chars=250):
    print(res)
