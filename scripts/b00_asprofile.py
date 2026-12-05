"""SIGNAL-B shared helpers: acceleration-speed (A-S) profile fit, Morin et al. 2021 in-situ style.
a = a0 - (a0 / v0) * v, fitted to the top accelerations per speed bin; outliers outside the 95% band are
dropped and the line refitted once. Units: yd/s and yd/s^2.
"""
import numpy as np

V_LO = {"OL": 2.0, "DL": 2.0, "TE": 2.5, "WR": 3.0, "DB": 3.0}   # lower edge of the fit window (yd/s)


def fit_line(v, a, min_pts=6):
    """Return dict(a0, v0, slope, n, r2) or None. v, a: arrays of envelope points."""
    v, a = np.asarray(v, float), np.asarray(a, float)
    m = np.isfinite(v) & np.isfinite(a)
    v, a = v[m], a[m]
    if len(v) < min_pts:
        return None
    for it in range(2):
        b, c = np.polyfit(v, a, 1)                    # a = b*v + c
        res = a - (b * v + c)
        if it == 0:
            keep = np.abs(res) <= 1.96 * res.std(ddof=2) if len(v) > 3 else np.ones(len(v), bool)
            if keep.sum() >= min_pts:
                v, a = v[keep], a[keep]
    if b >= 0 or c <= 0:
        return dict(a0=np.nan, v0=np.nan, slope=b, n=len(v), r2=np.nan)
    r2 = 1 - ((a - (b * v + c)) ** 2).sum() / ((a - a.mean()) ** 2).sum()
    return dict(a0=c, v0=-c / b, slope=b, n=len(v), r2=r2)


def auc(a0, v0, lo, hi):
    """Area under a = a0 (1 - v/v0), clipped at 0, between speeds lo and hi."""
    if not np.isfinite(a0) or not np.isfinite(v0) or hi <= lo:
        return np.nan
    hi_ = min(hi, v0)
    if hi_ <= lo:
        return 0.0
    f = lambda v: a0 * (v - v * v / (2 * v0))
    return f(hi_) - f(lo)
