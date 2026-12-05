"""FINAL shared helpers (imported by f02-f05). Plain least squares, partial correlations, bootstrap, BH-FDR.
Controls (pre-registered): height, weight, draft-class dummies, log pick + undrafted dummy (dummy dropped if < 3).
"""
import numpy as np
import polars as pl
from scipy import stats

P = "data/parquet/"
SEED = 2027
NB = 2000
GROUPS4 = ["DL", "OL", "WR", "DB"]
QUALS = ["top_speed", "a0", "accel", "accel_fly", "decel", "cut"]
QNAME = {"top_speed": "top speed", "a0": "40-start acceleration (a0)", "accel": "multi-drill acceleration",
         "accel_fly": "re-acceleration at speed", "decel": "braking", "cut": "turning force"}
# official test each quality most resembles (pre-registered)
OFFICIAL = {"top_speed": "forty", "a0": "ten_yd_split", "accel": "ten_yd_split", "accel_fly": "forty",
            "decel": "short_shuttle", "cut": "three_cone"}
NGS = ["ngs_athleticism_score", "ngs_college_production_score"]
YDS_TO_MPH = 3600 / 1760


def load(stat="g_val", floor=100):
    d = pl.read_parquet(P + "final_player_qualities.parquet").sort("quality", "nfl_id")  # fixed order for bootstraps
    d = d.with_columns(pl.col(stat).alias("y"), pl.col("c_val").alias("x"))
    return d.filter(pl.col("n_plays") >= floor) if floor else d


def design(df, pick=True, size=True, cls=True, extra=()):
    cols = []
    if size:
        cols += [df["combine_height"].to_numpy().astype(float), df["combine_weight"].to_numpy().astype(float)]
    if cls:
        cl = df["draft_class"].to_numpy()
        for c in (2024, 2025):
            if 0 < (cl == c).sum() < len(cl):
                cols.append((cl == c).astype(float))
    if pick:
        cols.append(df["log_pick"].to_numpy().astype(float))
        u = df["undrafted"].to_numpy().astype(float)
        if 3 <= u.sum() < len(u):
            cols.append(u)
    for e in extra:
        cols.append(df[e].to_numpy().astype(float))
    X = np.column_stack([np.ones(df.height)] + cols) if cols else np.ones((df.height, 1))
    keep = np.r_[True, X[:, 1:].std(0) > 1e-12] if X.shape[1] > 1 else np.array([True])
    return X[:, keep]


def resid(y, X):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ b


def pcorr(x, y, X):
    rx, ry = resid(x, X), resid(y, X)
    if rx.std() < 1e-12 or ry.std() < 1e-12:
        return np.nan
    return np.corrcoef(rx, ry)[0, 1]


def p_from_r(r, n, k):
    """two-sided p for a partial r with k controls (excluding intercept)."""
    df = n - 2 - k
    if not np.isfinite(r) or df < 1:
        return np.nan
    t = r * np.sqrt(df / max(1e-12, 1 - r * r))
    return 2 * stats.t.sf(abs(t), df)


def boot_ci(n, fn, rng, nb=NB):
    out = []
    for _ in range(nb):
        i = rng.integers(0, n, n)
        try:
            v = fn(i)
        except Exception:
            continue
        if np.isfinite(v):
            out.append(v)
    return (np.percentile(out, 2.5), np.percentile(out, 97.5)) if len(out) > 100 else (np.nan, np.nan)


def cell_partial(df, xcol="x", ycol="y", rng=None, nb=NB, **kw):
    """partial r with controls, bootstrap CI, t p-value, n, k."""
    x, y = df[xcol].to_numpy().astype(float), df[ycol].to_numpy().astype(float)
    X = design(df, **kw)
    r = pcorr(x, y, X)
    k = X.shape[1] - 1
    lo, hi = boot_ci(len(x), lambda i: pcorr(x[i], y[i], X[i]), rng, nb) if rng is not None else (np.nan, np.nan)
    return dict(r=r, lo=lo, hi=hi, p=p_from_r(r, len(x), k), n=len(x), k=k)


def perm_p(df, rng, nperm=10000, xcol="x", ycol="y", **kw):
    """permutation p: permute the residualised Combine value against the residualised game value."""
    X = design(df, **kw)
    rx, ry = resid(df[xcol].to_numpy().astype(float), X), resid(df[ycol].to_numpy().astype(float), X)
    r0 = np.corrcoef(rx, ry)[0, 1]
    idx = np.argsort(rng.random((nperm, len(rx))), axis=1)
    rp = np.array([np.corrcoef(rx[i], ry)[0, 1] for i in idx])
    return (1 + (np.abs(rp) >= abs(r0)).sum()) / (nperm + 1)


def bh(p):
    p = np.asarray(p, float)
    m = np.isfinite(p).sum()
    order = np.argsort(np.where(np.isfinite(p), p, np.inf))
    q = np.full(len(p), np.nan)
    prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        prev = min(prev, p[i] * m / rank)
        q[i] = prev
    return q
