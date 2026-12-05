"""FINAL step 4: the one pre-registered outcome test (docs/preregistration.md section 7).
Run: .venv/Scripts/python.exe scripts/f04_mediation.py   (after f01)
Chain per group: Combine quality -> same quality in games -> one per-snap outcome.
  DL: multi-drill acceleration -> game max acceleration -> get-off (s, lower = faster), pass rushes
      (dropback and blitzing == True, host ruling).
  OL: multi-drill acceleration -> game max acceleration -> pressure-allowed rate on pass-block snaps.
  WR: top speed -> game top speed -> route-adjusted separation at pass forward (screens excluded).
  DB: dropped (no defender-side coverage outcome in player_play).
REG only, not nullified. Outcome floor 100 outcome snaps (sensitivity 50). Empirical-Bayes shrinkage within group:
beta-binomial (method of moments) for the rate; normal-normal with each player's sampling variance for means.
Models (all standardised within group): a: game ~ combine + controls; b: outcome ~ game + combine + controls + role;
total c: outcome ~ combine + controls + role. Indirect = a*b, player bootstrap (2,000).
Outputs: data/parquet/final_outcomes.parquet (per-player shrunk outcomes), docs/handoffs/final_mediation.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import P, SEED, design, load  # noqa: E402

rng = np.random.default_rng(SEED + 4)
games = pl.read_parquet(P + "games.parquet").filter(pl.col("season_type") == "REG").select("game_id")
pp = (pl.read_parquet(P + "player_play.parquet").join(games, on="game_id", how="semi")
      .filter(pl.col("play_nullified_by_penalty") != "Y")
      .join(pl.read_parquet(P + "clean_players.parquet").select("nfl_id", "combine_position"), on="nfl_id")
      .with_columns((pl.col("pass_result") != "").alias("dropback")))

# ---------- per-player raw outcomes ----------
dl = (pp.filter((pl.col("combine_position") == "DL") & pl.col("dropback") & (pl.col("blitzing") == True)  # noqa: E712
                & pl.col("player_get_off").is_not_null())
      .group_by("nfl_id").agg(m=pl.col("player_get_off").mean(), v=pl.col("player_get_off").var(), n=pl.len())
      .with_columns(outcome=pl.lit("dl_getoff")))
ol = (pp.filter((pl.col("combine_position") == "OL") & pl.col("dropback") & pl.col("pressure_allowed").is_not_null())
      .group_by("nfl_id").agg(k=pl.col("pressure_allowed").cast(pl.Float64).sum(), n=pl.len())
      .with_columns(outcome=pl.lit("ol_pressure_allowed")))
routes = pp.filter(pl.col("dropback") & pl.col("separation_at_pass_forward").is_not_null()
                   & pl.col("route_ran").is_not_null() & (pl.col("route_ran") != "SCREEN"))
routes = routes.with_columns((pl.col("separation_at_pass_forward")
                              - pl.col("separation_at_pass_forward").mean().over("route_ran")).alias("sep_adj"))
wr = (routes.filter(pl.col("combine_position") == "WR").group_by("nfl_id")
      .agg(m=pl.col("sep_adj").mean(), v=pl.col("sep_adj").var(), n=pl.len()).with_columns(outcome=pl.lit("wr_separation")))


def eb_mean(d, floor):
    """normal-normal: tau2 = var(means) - mean(sampling var); shrink each mean toward the grand mean."""
    s = d.filter(pl.col("n") >= floor)
    m, se2 = s["m"].to_numpy(), (s["v"] / s["n"]).to_numpy()
    mu = np.average(m, weights=1 / se2)
    tau2 = max(np.var(m, ddof=1) - se2.mean(), 1e-9)
    w = tau2 / (tau2 + se2)
    return s.with_columns(pl.Series("raw", m), pl.Series("shrunk", mu + w * (m - mu)), pl.Series("weight", w)), tau2


def eb_rate(d, floor):
    """beta-binomial method of moments."""
    s = d.filter(pl.col("n") >= floor)
    k, n = s["k"].to_numpy(), s["n"].to_numpy()
    p = k / n
    mu = k.sum() / n.sum()
    var_between = max(np.var(p, ddof=1) - np.mean(mu * (1 - mu) / n), 1e-9)
    ab = mu * (1 - mu) / var_between - 1
    a, b = mu * ab, (1 - mu) * ab
    return s.with_columns(pl.Series("raw", p), pl.Series("shrunk", (k + a) / (n + a + b)),
                          pl.Series("weight", n / (n + a + b))), ab


q = load()
chains = [("DL", "accel", dl, "edge_share", "mean"), ("OL", "accel", ol, "tackle_share", "rate"),
          ("WR", "top_speed", wr, "slot_share", "mean")]


def z(a):
    return (a - a.mean()) / a.std()


def coef(y, X, j):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b[j]


rows, outs = [], []
for floor in (100, 50):
    for g, qual, od, role, kind in chains:
        s, prior = eb_mean(od, floor) if kind == "mean" else eb_rate(od, floor)
        outs.append(s.select("nfl_id", "outcome", "n", "raw", "shrunk", "weight").with_columns(floor=pl.lit(floor)))
        d = (q.filter((pl.col("combine_position") == g) & (pl.col("quality") == qual))
             .drop_nulls(["x", "y", "combine_height", "combine_weight", role])
             .join(s.select("nfl_id", "shrunk"), on="nfl_id").sort("nfl_id"))
        n = d.height
        x, y, o = z(d["x"].to_numpy()), z(d["y"].to_numpy()), z(d["shrunk"].to_numpy())
        C = design(d, extra=(role,))       # controls + role (role in a-path too: harmless, keeps one design)
        Xa = np.column_stack([C, x])
        Xb = np.column_stack([C, y, x])

        def est(i):
            a = coef(y[i], Xa[i], -1)
            b = coef(o[i], Xb[i], -2)
            c = coef(o[i], Xa[i], -1)
            cp_ = coef(o[i], Xb[i], -1)
            return a, b, c, cp_, a * b

        pt = est(np.arange(n))
        bs = []
        for _ in range(2000):
            i = rng.integers(0, n, n)
            try:
                bs.append(est(i))
            except Exception:
                pass
        bs = np.array(bs)
        lo, hi = np.percentile(bs, 2.5, axis=0), np.percentile(bs, 97.5, axis=0)
        lo3, hi3 = np.percentile(bs, 100 * 0.05 / 6, axis=0), np.percentile(bs, 100 - 100 * 0.05 / 6, axis=0)
        names = ["a_combine_to_game", "b_game_to_outcome", "c_total", "c_direct", "indirect"]
        row = dict(group=g, quality=qual, outcome=od["outcome"][0], floor=floor, n=n,
                   outcome_mean_raw=float(s["raw"].mean()), outcome_sd_shrunk=float(d["shrunk"].std()),
                   mean_shrink_weight=float(s["weight"].mean()))
        for j, nm in enumerate(names):
            row[nm], row[nm + "_lo"], row[nm + "_hi"] = pt[j], lo[j], hi[j]
        row["indirect_bonf_lo"], row["indirect_bonf_hi"] = lo3[4], hi3[4]
        rows.append(row)
        print(f"floor {floor} {g} {qual}->{row['outcome']} n={n}: a={pt[0]:+.2f} [{lo[0]:+.2f},{hi[0]:+.2f}] "
              f"b={pt[1]:+.2f} [{lo[1]:+.2f},{hi[1]:+.2f}] c={pt[2]:+.2f} [{lo[2]:+.2f},{hi[2]:+.2f}] "
              f"ab={pt[4]:+.3f} [{lo[4]:+.3f},{hi[4]:+.3f}]  shrink w={row['mean_shrink_weight']:.2f}")
pl.concat(outs).sort("floor", "outcome", "nfl_id").write_parquet(P + "final_outcomes.parquet")
pl.DataFrame(rows).write_csv("docs/handoffs/final_mediation.csv", float_precision=4)
