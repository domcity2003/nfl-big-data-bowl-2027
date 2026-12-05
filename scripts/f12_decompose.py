"""FINAL step 12 (pre-registration Addendum G; partly not blind, see the addendum).
Run: .venv/Scripts/python.exe scripts/f12_decompose.py   (after f10 and f11)
G1 split cov(FIX1, FIX2) into: seen by 40 + size, added by the sensor, game-only (exact OLS identity).
G2 game mph per sensor mph beyond the 40 (232 players), per 1 SD; F1 with the 10-yard split also held fixed.
G3 Wilson intervals for leave-one-out repeat shares and the sign-agreement base rate.
G4 partial r of earlier pick with the season-1 gap.
Output: docs/handoffs/final_decompose.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, YDS_TO_MPH, design, load, pcorr, resid  # noqa: E402

rng = np.random.default_rng(SEED)
d = (pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv")
     .join(pl.read_parquet(P + "final_player_qualities.parquet").filter(pl.col("quality") == "top_speed")
           .select("nfl_id", "c_val", "combine_height", "combine_weight", "log_pick", "undrafted", "ten_yd_split"),
           on="nfl_id", how="left")
     .with_columns((pl.col("c_val") * YDS_TO_MPH).alias("c_mph")).sort("group", "nfl_id"))
assert d.height == 114
A = {c: d[c].to_numpy().astype(float) for c in ["fix1", "fix2", "forty", "combine_height", "combine_weight", "c_mph",
                                               "log_pick", "undrafted", "ten_yd_split"]}
idx = {g: np.where(d["group"].to_numpy() == g)[0] for g in GROUPS4}
idxS = {g: ix[np.isfinite(A["c_mph"][ix])] for g, ix in idx.items()}


def X(ix, *extra):
    return np.column_stack([np.ones(len(ix)), A["forty"][ix], A["combine_height"][ix], A["combine_weight"][ix]]
                           + [A[e][ix] for e in extra])


def fitted(y, Xm):
    b, *_ = np.linalg.lstsq(Xm, y, rcond=None)
    return Xm @ b


def shares(ix):
    y1, y2 = A["fix1"][ix], A["fix2"][ix]
    c = np.cov(y1, y2)[0, 1]
    X0, X1 = X(ix), X(ix, "c_mph")
    f0 = np.cov(fitted(y1, X0), fitted(y2, X0))[0, 1]
    f1 = np.cov(fitted(y1, X1), fitted(y2, X1))[0, 1]
    g = np.cov(y1 - fitted(y1, X1), y2 - fitted(y2, X1))[0, 1]
    assert abs(f1 + g - c) < 1e-8
    return np.array([f0 / c, (f1 - f0) / c, g / c])


def g4(ix):
    j = ix[np.isfinite(A["log_pick"][ix])]
    u = A["undrafted"][j]
    Xm = X(j, "undrafted") if 0 < u.sum() < len(u) else X(j)
    return pcorr(-A["log_pick"][j], A["fix1"][j], Xm)


def f1_split(ix):
    j = ix[np.isfinite(A["c_mph"][ix]) & np.isfinite(A["ten_yd_split"][ix])]
    return pcorr(A["c_mph"][j], A["fix1"][j], X(j, "ten_yd_split"))


out = []
pt = {g: shares(ix) for g, ix in idxS.items()}
bs = {g: [] for g in GROUPS4}
b4, bsp = {g: [] for g in GROUPS4}, {g: [] for g in GROUPS4}
for _ in range(NB):
    for g in GROUPS4:
        ix, ixa = idxS[g], idx[g]
        bs[g].append(shares(ix[rng.integers(0, len(ix), len(ix))]))
        bi = ixa[rng.integers(0, len(ixa), len(ixa))]
        b4[g].append(g4(bi))
        bsp[g].append(f1_split(bi))
names = ["G1 share seen by 40 + size", "G1 share added by sensor", "G1 share game-only"]
for k, nm in enumerate(names):
    bm = np.nanmean(np.array([[b[k] for b in bs[g]] for g in GROUPS4]), axis=0)
    out.append(dict(stat=nm, group="MEAN4", n=sum(len(v) for v in idxS.values()), est=np.mean([pt[g][k] for g in GROUPS4]),
                    lo=np.nanpercentile(bm, 2.5), hi=np.nanpercentile(bm, 97.5)))
    for g in GROUPS4:
        b = np.array([x[k] for x in bs[g]])
        out.append(dict(stat=nm, group=g, n=len(idxS[g]), est=pt[g][k], lo=np.nanpercentile(b, 2.5), hi=np.nanpercentile(b, 97.5)))
for nm, fn, bb in (("G4 earlier pick vs season-1 equal-snap speed | 40+size", g4, b4),
                   ("G2 F1 season-1 gap with 10-yard split held fixed", f1_split, bsp)):
    p_ = {g: fn(idx[g]) for g in GROUPS4}
    bm = np.nanmean(np.array([bb[g] for g in GROUPS4]), axis=0)
    out.append(dict(stat=nm, group="MEAN4", n=d.height, est=np.mean(list(p_.values())), lo=np.nanpercentile(bm, 2.5),
                    hi=np.nanpercentile(bm, 97.5)))
    for g in GROUPS4:
        out.append(dict(stat=nm, group=g, n=len(idx[g]), est=p_[g], lo=np.nanpercentile(bb[g], 2.5), hi=np.nanpercentile(bb[g], 97.5)))

# G2 mph per sensor mph beyond the 40 (232-player sample)
ts = (load().filter((pl.col("quality") == "top_speed") & pl.col("combine_position").is_in(GROUPS4))
      .drop_nulls(["x", "y", "forty", "combine_height", "combine_weight"])
      .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()).sort("combine_position", "nfl_id"))
assert ts.height == 232


def slope(x, y, Xd):
    rx, ry = resid(x, Xd), resid(y, Xd)
    return (rx @ ry) / (rx @ rx), (rx @ ry) / (rx @ rx) * rx.std()


g2 = {}
for g in GROUPS4:
    s = ts.filter(pl.col("combine_position") == g)
    x, y, Xd = s["x"].to_numpy() * YDS_TO_MPH, s["y"].to_numpy() * YDS_TO_MPH, design(s, extra=("forty",))
    g2[g] = (slope(x, y, Xd), [])
    for _ in range(NB):
        i = rng.integers(0, len(x), len(x))
        g2[g][1].append(slope(x[i], y[i], Xd[i]))
for k, nm in enumerate(["G2 game mph per sensor mph beyond the 40", "G2 game mph per 1 SD of sensor beyond the 40"]):
    bm = np.mean(np.array([[b[k] for b in g2[g][1]] for g in GROUPS4]), axis=0)
    out.append(dict(stat=nm, group="MEAN4", n=232, est=np.mean([g2[g][0][k] for g in GROUPS4]),
                    lo=np.percentile(bm, 2.5), hi=np.percentile(bm, 97.5)))
    for g in GROUPS4:
        b = np.array([x[k] for x in g2[g][1]])
        out.append(dict(stat=nm, group=g, n=None, est=g2[g][0][k], lo=np.percentile(b, 2.5), hi=np.percentile(b, 97.5)))

# G3 Wilson intervals on leave-one-out repeat shares


def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


lr1, lr2 = np.full(d.height, np.nan), np.full(d.height, np.nan)
for g, ix in idx.items():
    Xg = X(ix)
    for src, dst in (("fix1", lr1), ("fix2", lr2)):
        y = A[src][ix]
        for i in range(len(ix)):
            m = np.arange(len(ix)) != i
            b, *_ = np.linalg.lstsq(Xg[m], y[m], rcond=None)
            dst[ix[i]] = y[i] - Xg[i] @ b
for nm, m, ok in (("G3 fast (>+0.5) stays positive", lr1 > 0.5, lr2 > 0),
                  ("G3 slow (<-0.5) stays negative", lr1 < -0.5, lr2 < 0),
                  ("G3 base rate: same sign, all players", np.ones(d.height, bool), np.sign(lr1) == np.sign(lr2))):
    k, n = int((m & ok).sum()), int(m.sum())
    p, lo, hi = wilson(k, n)
    out.append(dict(stat=nm, group="ALL", n=n, est=p, lo=lo, hi=hi))
res = pl.DataFrame(out, infer_schema_length=None)
res.write_csv("docs/handoffs/final_decompose.csv", float_precision=4)
with pl.Config(tbl_rows=80, float_precision=3, tbl_width_chars=200, fmt_str_lengths=70):
    print(res)

# Deviation G-1 (post hoc, after round-7 review): covariance-weighted shares and out-of-bounds draws (appended last so the
# random draws above are unchanged)


def parts(ix):
    y1, y2 = A["fix1"][ix], A["fix2"][ix]
    X0, X1 = X(ix), X(ix, "c_mph")
    f0 = np.cov(fitted(y1, X0), fitted(y2, X0))[0, 1]
    f1 = np.cov(fitted(y1, X1), fitted(y2, X1))[0, 1]
    return np.array([f0, f1 - f0, np.cov(y1, y2)[0, 1] - f1])


pw = sum(parts(ix) for ix in idxS.values())
bw, oob = [], {g: 0 for g in GROUPS4}
for _ in range(NB):
    tot = np.zeros(3)
    for g in GROUPS4:
        ix = idxS[g]
        pp = parts(ix[rng.integers(0, len(ix), len(ix))])
        tot += pp
        sh = pp / pp.sum()
        oob[g] += int(((sh < 0) | (sh > 1)).any())
    bw.append(tot / tot.sum())
bw = np.array(bw)
extra = [dict(stat=f"G1w {nm[3:]} (covariance-weighted)", group="WEIGHTED", n=113, est=pw[k] / pw.sum(),
              lo=np.percentile(bw[:, k], 2.5), hi=np.percentile(bw[:, k], 97.5)) for k, nm in enumerate(names)]
extra += [dict(stat="G1 share of draws with a group share outside 0-1", group=g, n=NB, est=oob[g] / NB, lo=None, hi=None)
          for g in GROUPS4]
res = pl.concat([res, pl.DataFrame(extra, schema=res.schema)])
res.write_csv("docs/handoffs/final_decompose.csv", float_precision=4)
with pl.Config(tbl_rows=20, float_precision=3, tbl_width_chars=200, fmt_str_lengths=70):
    print(res.tail(len(extra)))
