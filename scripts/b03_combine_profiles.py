"""SIGNAL-B step 2b: Combine A-S profile ("capacity") from the 40-yard dash tracking.
Run: .venv/Scripts/python.exe scripts/b03_combine_profiles.py
Writes data/parquet/sigb_combine_profiles.parquet (per player) and sigb_combine_attempts.parquet (per attempt).

Per attempt: speed = vendor `s` smoothed by a centred 3-frame mean (b01: `s` matches x,y speed, r 0.999);
tangential a = centred ds/dt over 0.2 s (vendor `a` is unsigned, `dis` is ~ the squared step: not used).
Accelerating phase = frames from first reaching the group's V_LO up to the frame of max speed.
In-situ line (same fit as games, b00): per 0.2 yd/s bin the max a; pooled over the player's clean attempts
for the player profile, and per attempt for test-retest. Robustness: Samozino mono-exponential fit of
v(t) = vmax (1 - exp(-(t - td)/tau)), a0 = vmax / tau, per attempt.
Start-glitch attempts (data-check flag) are dropped.
"""
import sys
import numpy as np
import polars as pl
from scipy.optimize import curve_fit

sys.path.insert(0, "scripts")
from b00_asprofile import V_LO, fit_line

P = "data/parquet/"
BIN = 0.2

cp = pl.read_parquet(P + "clean_players.parquet").select("nfl_id", "combine_position")
glitch = pl.read_parquet(P + "clean_forty_attempts.parquet").select("event_id", "start_glitch")
ct = (pl.scan_parquet(P + "combine_tracking.parquet")
      .filter((pl.col("drill_name") == "FORTY_YARD_DASH") & (pl.col("entity_type") == "PLAYER"))
      .sort("event_id", "time").collect()
      .join(glitch, on="event_id", how="left").filter(~pl.col("start_glitch").fill_null(False))
      .join(cp, on="nfl_id", how="left")
      .with_columns(ss=pl.col("s").rolling_mean(3, center=True).over("event_id"))
      .with_columns(a_tan=((pl.col("ss").shift(-1) - pl.col("ss").shift(1)) / 0.2).over("event_id")))


def mono_exp(t, vmax, tau, td):
    return np.where(t > td, vmax * (1 - np.exp(-(t - td) / tau)), 0.0)


def accel_points(g, vlo):
    ss, a = g["ss"].to_numpy(), g["a_tan"].to_numpy()
    ok = np.isfinite(ss) & np.isfinite(a)
    imax = int(np.nanargmax(np.where(ok, ss, -1)))
    idx = np.arange(len(ss))
    keep = ok & (idx <= imax) & (ss >= vlo)
    return ss[keep], a[keep]


def binned_max(v, a):
    b = np.floor(v / BIN).astype(int)
    vb, ab = [], []
    for k in np.unique(b):
        m = b == k
        vb.append((k + 0.5) * BIN)
        ab.append(a[m].max())
    return np.array(vb), np.array(ab)


rows, prow = [], []
for (eid,), g in ct.group_by("event_id", maintain_order=True):
    pos = g["combine_position"][0]
    vlo = V_LO.get(pos, 2.5)
    v, a = accel_points(g, vlo)
    f = fit_line(*binned_max(v, a), min_pts=5) or {}
    s = g["s"].to_numpy()
    t = np.arange(len(s)) * 0.1
    try:
        (vm, tau, td), _ = curve_fit(mono_exp, t, s, p0=[s.max(), 1.0, -0.3], maxfev=5000)
        ex = dict(exp_vmax=vm, exp_tau=tau, exp_a0=vm / tau)
    except Exception:
        ex = dict(exp_vmax=np.nan, exp_tau=np.nan, exp_a0=np.nan)
    rows.append(dict(event_id=eid, nfl_id=g["nfl_id"][0], draft_year=g["draft_year"][0], attempt=g["attempt"][0],
                     combine_position=pos, a0=f.get("a0", np.nan), v0=f.get("v0", np.nan),
                     slope=f.get("slope", np.nan), npts=f.get("n", 0), r2=f.get("r2", np.nan),
                     smax=float(np.nanmax(g["ss"].to_numpy())), **ex))
att = pl.DataFrame(rows)
att.write_parquet(P + "sigb_combine_attempts.parquet")
print("attempts:", att.height, "fit ok:", att["a0"].is_not_nan().sum(), "median r2:", att["r2"].median())

# per-player pooled fit
for (pid,), g in ct.group_by("nfl_id", maintain_order=True):
    pos = g["combine_position"][0]
    vlo = V_LO.get(pos, 2.5)
    vs, as_ = [], []
    for (_,), ga in g.group_by("event_id"):
        v, a = accel_points(ga, vlo)
        vs.append(v); as_.append(a)
    vb, ab = binned_max(np.concatenate(vs), np.concatenate(as_))
    f = fit_line(vb, ab, min_pts=5) or {}
    prow.append(dict(nfl_id=pid, combine_position=pos, c_a0=f.get("a0", np.nan), c_v0=f.get("v0", np.nan),
                     c_slope=f.get("slope", np.nan), c_npts=f.get("n", 0), c_r2=f.get("r2", np.nan),
                     c_smax=float(np.nanmax(g["ss"].to_numpy())), c_vlo=vlo, c_n_att=g["event_id"].n_unique()))
prof = pl.DataFrame(prow)
ex = att.group_by("nfl_id").agg(c_exp_a0=pl.col("exp_a0").mean(), c_exp_vmax=pl.col("exp_vmax").mean())
prof = prof.join(ex, on="nfl_id", how="left")
prof.write_parquet(P + "sigb_combine_profiles.parquet")
print("players:", prof.height, "fit ok:", prof["c_a0"].is_not_nan().sum())

# test-retest across attempts
a2 = (att.filter(pl.col("a0").is_not_nan()).sort("nfl_id", "attempt")
      .group_by("nfl_id").agg(pl.all().head(2)).filter(pl.col("a0").list.len() == 2))
print("\nAttempt-to-attempt reliability (n players with 2 fitted attempts =", a2.height, ")")
for c in ["a0", "v0", "slope", "exp_a0", "exp_vmax", "smax"]:
    x = np.array(a2[c].to_list(), float)
    m = np.isfinite(x).all(1)
    r = np.corrcoef(x[m, 0], x[m, 1])[0, 1]
    print(f"  {c:9s} r={r:.3f}  mean of two attempts SB rel={2 * r / (1 + r):.3f}  n={m.sum()}")
print("\nBy group (pooled profile): median a0, v0, smax")
print(prof.group_by("combine_position").agg(pl.len(), pl.col("c_a0").median(), pl.col("c_v0").median(),
                                            pl.col("c_smax").median(), pl.col("c_r2").median(),
                                            pl.col("c_exp_a0").median()).sort("combine_position"))
print("corr c_a0 vs exp a0:", np.corrcoef(*prof.select("c_a0", "c_exp_a0").drop_nans().drop_nulls().to_numpy().T)[0, 1])
