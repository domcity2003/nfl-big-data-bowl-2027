"""SIGNAL-A step 4 (secondary): do the qualities that transfer relate to a per-snap outcome?
Run from the project folder: .venv/Scripts/python.exe scripts/a04_outcomes.py  (after a03_transfer.py)

Pairs tested (chosen from the a03 result: the rows whose size+pick partial r CI excluded 0):
  DL accel -> dl_getoff_mean (s, lower = faster), dl_pressure_rate
  OL accel -> ol_pressure_allowed_rate
  WR top_speed, accel_fly -> wr_sep_mean
For each: partial r (size, class dummies, log pick + undrafted, role share for DL/OL) of (a) the game quality and
(b) the Combine quality with the outcome; outcome floor 100 outcome snaps. Bootstrap by player (2000).
Also: sensitivity of the a03 primary r to a 200-play floor and to the game median (p50) instead of p90.
"""
import numpy as np
import polars as pl

rng = np.random.default_rng(7)
P = "data/parquet/"
pq = pl.read_parquet(P + "siga_player_qualities.parquet")
oc = pl.read_parquet(P + "clean_player_outcomes.parquet")
gp = pl.read_parquet(P + "siga_game_plays.parquet")


def resid(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ b


def pr(df, x, y, role=None):
    cols = [df["combine_height"].to_numpy(), df["combine_weight"].to_numpy().astype(float), df["log_pick"].to_numpy()]
    cl = df["draft_class"].to_numpy()
    cols += [(cl == c).astype(float) for c in (2024, 2025)]
    u = df["undrafted"].to_numpy().astype(float)
    if 3 <= u.sum() < len(u):
        cols.append(u)
    if role:
        cols.append(df[role].to_numpy())
    X = np.column_stack(cols)
    return np.corrcoef(resid(df[x].to_numpy(), X), resid(df[y].to_numpy(), X))[0, 1]


def ci(df, f, nb=2000):
    v = []
    for _ in range(nb):
        b = df[rng.integers(0, df.height, df.height)]
        try:
            v.append(f(b))
        except Exception:
            pass
    v = np.array(v)
    return np.nanpercentile(v, [2.5, 97.5])


pairs = [("DL", "accel", "dl_getoff_mean", "edge_share"), ("DL", "accel", "dl_pressure_rate", "edge_share"),
         ("OL", "accel", "ol_pressure_allowed_rate", "tackle_share"),
         ("WR", "top_speed", "wr_sep_mean", None), ("WR", "accel_fly", "wr_sep_mean", None)]
print("== Secondary: quality -> per-snap outcome (partial r; size, class, pick, role) ==")
for g, q, o, role in pairs:
    out = oc.filter((pl.col("outcome") == o) & (pl.col("n_den") >= 100)).select("nfl_id", pl.col("value").alias("y"),
                                                                                 "edge_share", "tackle_share")
    d = pq.filter((pl.col("combine_position") == g) & (pl.col("quality") == q)).join(out, on="nfl_id")
    dg = d.drop_nulls(["g_val", "y"])
    dc = d.drop_nulls(["c_val", "y"])
    rg = pr(dg, "g_val", "y", role); cg = ci(dg, lambda b: pr(b, "g_val", "y", role))
    rc = pr(dc, "c_val", "y", role); cc = ci(dc, lambda b: pr(b, "c_val", "y", role))
    print(f"{g} {q:9s} -> {o:25s} game: r={rg:+.2f} [{cg[0]:+.2f},{cg[1]:+.2f}] n={dg.height} | "
          f"combine: r={rc:+.2f} [{cc[0]:+.2f},{cc[1]:+.2f}] n={dc.height}")

print("\n== Sensitivity of the primary (size+pick partial) r ==")
cp = pl.read_parquet(P + "clean_players.parquet").select("nfl_id", "combine_position")
for g, q in [("DL", "accel"), ("OL", "accel"), ("WR", "top_speed"), ("WR", "accel_fly"), ("DL", "top_speed")]:
    base = pq.filter((pl.col("combine_position") == g) & (pl.col("quality") == q)).drop_nulls(["c_val", "combine_height"])
    d = gp.drop_nulls(q).filter(pl.col(q).is_finite()).join(cp, on="nfl_id").filter(pl.col("combine_position") == g)
    res = []
    for stat, floor in [("p90", 100), ("p90", 200), ("p50", 100), ("p75", 100)]:
        qq = {"p90": 0.9, "p50": 0.5, "p75": 0.75}[stat]
        gv = d.group_by("nfl_id").agg(pl.col(q).quantile(qq).alias("g2"), pl.len().alias("np")).filter(pl.col("np") >= floor)
        dd = base.drop("g_val").join(gv, on="nfl_id")
        res.append(f"{stat}/floor{floor}: {pr(dd, 'c_val', 'g2'):+.2f} (n{dd.height})")
    print(f"{g} {q:9s} " + " | ".join(res))
