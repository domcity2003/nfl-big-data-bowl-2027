"""SIGNAL-C step 1: per player x NFL season (career year) outcome counts and in-game movement.
Run: .venv/Scripts/python.exe scripts/c01_season_tables.py   (from the project folder)

REG only, nullified plays dropped (same filters as 04_clean_tables.py).
Outputs (data/parquet, gitignored):
  sigc_season_outcomes.parquet  player x season x outcome: n, sum, sumsq (for EB shrinkage), career_year
  sigc_season_movement.parquet  player x season: in-game top speed and tangential acceleration
Also prints the trap checks: game `a` vs signed ds/dt, combine `dis` vs step distance from x,y.
"""
import numpy as np
import polars as pl

P = lambda n: pl.read_parquet(f"data/parquet/{n}.parquet")
games, cr = P("games"), P("combine_results")
pp = pl.read_parquet("data/parquet/player_play.parquet")
reg = (pp.join(games.select("game_id", "season", "season_type"), on="game_id")
       .filter((pl.col("season_type") == "REG") & (pl.col("play_nullified_by_penalty") != "Y"))
       .join(cr.select("nfl_id", "draft_year", "combine_position"), on="nfl_id")
       .with_columns((pl.col("season") - pl.col("draft_year") + 1).alias("career_year"),
                     (pl.col("pass_result") != "").alias("dropback")))
print("REG rows:", reg.height, "| career_year counts:", reg.group_by("career_year").len().sort("career_year").rows())

# route-adjusted separation: separation minus the pooled mean for that route (all tracked WR routes, REG)
route_mask = pl.col("dropback") & pl.col("separation_at_pass_forward").is_not_null() & (pl.col("route_ran") != "SCREEN")
wr = reg.filter((pl.col("combine_position") == "WR") & route_mask)
rmean = wr.group_by("route_ran").agg(pl.col("separation_at_pass_forward").mean().alias("rmean"))
wr = wr.join(rmean, on="route_ran", how="left").with_columns(
    (pl.col("separation_at_pass_forward") - pl.col("rmean").fill_null(wr["separation_at_pass_forward"].mean())).alias("sep_adj"))

dl = reg.filter((pl.col("combine_position") == "DL") & pl.col("dropback") & (pl.col("blitzing") == True))
ol = reg.filter((pl.col("combine_position") == "OL") & pl.col("dropback") & pl.col("pressure_allowed").is_not_null())

def agg(df, name, v):
    d = df.with_columns(v.cast(pl.Float64).alias("_v")).filter(pl.col("_v").is_not_null())
    return (d.group_by("nfl_id", "season", "career_year")
            .agg(pl.len().alias("n"), pl.col("_v").sum().alias("sum"), (pl.col("_v") ** 2).sum().alias("sumsq"))
            .with_columns(pl.lit(name).alias("outcome")))

out = pl.concat([
    agg(dl, "dl_getoff", pl.col("player_get_off")),                      # s, lower = faster; rushes with a value
    agg(dl, "dl_pressure", pl.col("time_to_pressure").is_not_null()),     # rate; NA on a rush = no pressure
    agg(ol, "ol_pressure_allowed", pl.col("pressure_allowed")),           # rate, lower = better
    agg(wr, "wr_sep_adj", pl.col("sep_adj")),                             # yd over route mean
])
out.write_parquet("data/parquet/sigc_season_outcomes.parquet")
print("\nplayers with >=50 snaps per outcome x career year:")
print(out.filter(pl.col("n") >= 50).group_by("outcome", "career_year").len().sort("outcome", "career_year")
      .pivot(on="career_year", index="outcome", values="len"))

# ---------------- in-game movement ----------------
keys = reg.select("game_id", "play_id", "nfl_id", "season", "career_year", "combine_position").unique()
mv_parts, trap = [], []
for y in (2023, 2024, 2025):
    gt = (pl.scan_parquet(f"data/parquet/game_tracking_{y}.parquet")
          .select("game_id", "play_id", "nfl_id", "time", "x", "y", "s", "a", "event")
          .join(keys.lazy(), on=["game_id", "play_id", "nfl_id"], how="inner")
          .with_columns(pl.col("time").str.to_datetime("%Y-%m-%dT%H:%M:%S%.f"))
          .sort("game_id", "play_id", "nfl_id", "time").collect())
    k = ["game_id", "play_id", "nfl_id"]
    gt = gt.with_columns(
        (pl.col("time").diff().over(k).dt.total_milliseconds() / 1000).alias("dt"),
        pl.col("s").diff().over(k).alias("ds"),
        (pl.col("event") == "ball_snap").fill_null(False).cast(pl.Int32).cum_sum().over(k).alias("post"),
    )
    # tangential (signed) acceleration: central difference of speed over 0.2 s
    gt = gt.with_columns(((pl.col("s").shift(-1).over(k) - pl.col("s").shift(1).over(k)) / 0.2).alias("at"))
    ok = gt.filter((pl.col("dt") - 0.1).abs() < 0.011)
    trap.append(ok.select(pl.corr("a", "at").alias("r_a_signed"), pl.corr("a", pl.col("at").abs()).alias("r_a_abs"),
                          (pl.col("a") >= 0).mean().alias("share_a_nonneg"), (pl.col("at") < 0).mean().alias("share_at_neg"))
                .with_columns(pl.lit(y).alias("file")))
    post = gt.filter(pl.col("post") >= 1)
    per_play = post.group_by(k + ["season", "career_year", "combine_position"]).agg(
        pl.col("s").filter(pl.col("s") < 12.5).max().alias("smax"),
        pl.col("at").filter(pl.col("at").abs() < 12).max().alias("amax"),
        pl.len().alias("frames"))
    mv_parts.append(per_play)
    print(f"tracking {y}: frames kept {gt.height}, plays {per_play.height}")

print("\nTRAP CHECK game `a` vs tangential ds/dt (central diff):")
print(pl.concat(trap))
per_play = pl.concat(mv_parts).filter(pl.col("frames") >= 10)
mv = per_play.group_by("nfl_id", "season", "career_year", "combine_position").agg(
    pl.len().alias("n_plays"),
    pl.col("smax").quantile(0.95).alias("top_speed_p95"),    # yd/s: 95th pct of per-play peak speed
    pl.col("amax").quantile(0.90).alias("accel_p90"),         # yd/s2: 90th pct of per-play peak tangential accel
)
mv.write_parquet("data/parquet/sigc_season_movement.parquet")
per_play.write_parquet("data/parquet/sigc_play_movement.parquet")

# Exposure fix (coordinator note from SIGNAL-B): maxima/percentiles grow with snap count, and year-2 snaps differ
# from year-1. So recompute each player-season's quantiles from a FIXED sample of NFIX random plays, averaged
# over 5 draws. Player-seasons with fewer than NFIX plays get null (flagged via n_plays).
NFIX, DRAWS = 50, 5
draws = []
for dseed in range(DRAWS):
    smp = (per_play.with_columns(pl.int_range(pl.len()).shuffle(seed=100 + dseed).over("nfl_id", "season").alias("_r"))
           .filter(pl.col("_r") < NFIX)
           .group_by("nfl_id", "season").agg(pl.col("smax").quantile(0.95).alias("ts"), pl.col("amax").quantile(0.90).alias("ac"), pl.len().alias("k"))
           .filter(pl.col("k") == NFIX))
    draws.append(smp)
fix = pl.concat(draws).group_by("nfl_id", "season").agg(pl.col("ts").mean().alias("top_speed_p95"), pl.col("ac").mean().alias("accel_p90"))
mv = (mv.rename({"top_speed_p95": "top_speed_p95_raw", "accel_p90": "accel_p90_raw"})
      .join(fix, on=["nfl_id", "season"], how="left"))
mv.write_parquet("data/parquet/sigc_season_movement.parquet")
e = mv.filter(pl.col("n_plays") >= NFIX).with_columns(pl.col("n_plays").log().alias("ln"))
for grp in ["DB", "DL", "OL", "TE", "WR"]:
    g = e.filter(pl.col("combine_position") == grp)
    print(f"exposure bias {grp} (n={g.height}): r(log plays, top speed) raw {np.corrcoef(g['ln'], g['top_speed_p95_raw'])[0,1]:+.2f} -> fixed-{NFIX} {np.corrcoef(g['ln'], g['top_speed_p95'])[0,1]:+.2f}; "
          f"accel raw {np.corrcoef(g['ln'], g['accel_p90_raw'])[0,1]:+.2f} -> fixed {np.corrcoef(g['ln'], g['accel_p90'])[0,1]:+.2f}")

print("\nmovement player-seasons with >=50 plays by group x career year:")
print(mv.filter(pl.col("n_plays") >= 50).group_by("combine_position", "career_year").len()
      .pivot(on="career_year", index="combine_position", values="len").sort("combine_position"))

# split-half reliability of season movement (odd/even play_id within season), players-seasons >=100 plays
pp2 = per_play.with_columns((pl.col("play_id") % 2).alias("h"))
h = pp2.group_by("nfl_id", "season", "h").agg(pl.col("smax").quantile(0.95).alias("sp"), pl.col("amax").quantile(0.9).alias("ac"), pl.len().alias("n"))
h = h.pivot(on="h", index=["nfl_id", "season"], values=["sp", "ac", "n"]).drop_nulls().filter((pl.col("n_0") >= 50) & (pl.col("n_1") >= 50))
for c in ("sp", "ac"):
    r = np.corrcoef(h[f"{c}_0"], h[f"{c}_1"])[0, 1]
    print(f"split-half {c}: n={h.height} r={r:.3f} SB={2*r/(1+r):.3f}")

# ---------------- combine `dis` trap check ----------------
ct = (pl.read_parquet("data/parquet/combine_tracking.parquet").filter(pl.col("entity_type") == "PLAYER")
      .with_columns(pl.col("time").str.to_datetime("%Y-%m-%dT%H:%M:%S%.f", strict=False))
      .sort("event_id", "nfl_id", "time"))
ct = ct.with_columns(((pl.col("x").diff() ** 2 + pl.col("y").diff() ** 2).sqrt()).over("event_id", "nfl_id").alias("step"),
                     (pl.col("s") * 0.1).alias("s_dt"))
print("\nTRAP CHECK combine dis vs step distance from x,y, by year:")
print(ct.drop_nulls("step").group_by("draft_year").agg(pl.corr("dis", "step").alias("r_dis_step"), pl.corr("s_dt", "step").alias("r_s*0.1_step"),
      (pl.col("dis") / pl.col("step")).median().alias("median_dis_over_step")).sort("draft_year"))
