"""SIGNAL-A step 2: the same movement qualities computed the same way on both sides.
Run from the project folder: .venv/Scripts/python.exe scripts/a02_features.py

Kinematics (identical filter on Combine and game frames; provider s/a/dis are NOT used):
  x, y smoothed with a centered 5-frame (0.5 s) moving average, per attempt / per player-play.
  velocity = central difference of smoothed x, y over 0.2 s; speed = |v|.
  acceleration vector = central difference of v over 0.2 s.
  tangential a_t = (v . a)/|v| (signed: + speeding up, - braking); normal a_n = |v x a|/|v| (turning force).
Pre-specified qualities (5; none added later), each = max over the attempt / play of:
  top_speed  speed (yd/s)
  accel      a_t (yd/s2, positive part)
  decel      -a_t (yd/s2, braking)
  cut        a_n where speed > 1 yd/s (yd/s2; change of direction at speed)
  accel_fly  a_t where speed > 4 yd/s (re-acceleration while already moving; sidesteps the start)
Game frames: REG season, play not nullified, from the ball_snap frame onward.
Outputs: data/parquet/siga_combine_attempts.parquet, data/parquet/siga_game_plays.parquet
"""
import polars as pl

P = "data/parquet/"
DT = 0.1
DRILL_MERGE = {"OVER_THE_SHOULDER_ADJUST": "OVER_SHOULDER_ADJUST", "PASS_PRO-MIRROR_DRILL": "PASS_PRO_MIRROR_DRILL",
               "SPEED_OUT_LEFT": "SPEED_OUT_ROUTE_LEFT", "LINE": "LINE_DRILL"}


def kin(df, keys):
    """Add smoothed kinematics; df sorted by keys + time."""
    sm = lambda c: pl.col(c).rolling_mean(5, center=True).over(keys)
    df = df.with_columns(sm("x").alias("xs"), sm("y").alias("ys"))
    cd = lambda c: ((pl.col(c).shift(-1) - pl.col(c).shift(1)) / (2 * DT)).over(keys)
    df = df.with_columns(cd("xs").alias("vx"), cd("ys").alias("vy"))
    df = df.with_columns(cd("vx").alias("ax"), cd("vy").alias("vy_d"))
    sp = (pl.col("vx") ** 2 + pl.col("vy") ** 2).sqrt()
    df = df.with_columns(sp.alias("spd"))
    ok = pl.col("spd") > 0.3  # direction undefined when (almost) standing still
    df = df.with_columns(
        pl.when(ok).then((pl.col("vx") * pl.col("ax") + pl.col("vy") * pl.col("vy_d")) / pl.col("spd")).alias("a_t"),
        pl.when(ok).then((pl.col("vx") * pl.col("vy_d") - pl.col("vy") * pl.col("ax")).abs() / pl.col("spd")).alias("a_n"))
    return df


def agg_q(keys):
    return [pl.col("spd").max().alias("top_speed"),
            pl.col("a_t").max().alias("accel"),
            (-pl.col("a_t")).max().alias("decel"),
            pl.col("a_n").filter(pl.col("spd") > 1).max().alias("cut"),
            pl.col("a_t").filter(pl.col("spd") > 4).max().alias("accel_fly"),
            pl.len().alias("frames")]


# ---------------- Combine ----------------
ct = (pl.scan_parquet(P + "combine_tracking.parquet").filter(pl.col("entity_type") == "PLAYER")
      .with_columns(pl.col("time").str.to_datetime().alias("t"),
                    pl.col("drill_name").replace(DRILL_MERGE).alias("drill"))
      .sort("event_id", "t").collect())
ct = kin(ct, ["event_id"])
ca = (ct.group_by("event_id", "nfl_id", "draft_year", "drill_type", "drill", "attempt")
      .agg(agg_q(None)).sort("nfl_id", "drill", "event_id"))
ca = ca.join(pl.read_parquet(P + "combine_results.parquet").select("nfl_id", "combine_position"), on="nfl_id")
ca.write_parquet(P + "siga_combine_attempts.parquet")
print("combine attempts:", ca.shape, "| players:", ca["nfl_id"].n_unique())

# ---------------- Game ----------------
games = pl.read_parquet(P + "games.parquet").select("game_id", "season", "season_type", "week")
pp = (pl.read_parquet(P + "player_play.parquet")
      .select("game_id", "play_id", "nfl_id", "play_nullified_by_penalty", "pass_result", "lined_up_position"))
out = []
for yr in (2023, 2024, 2025):
    gt = pl.read_parquet(P + f"game_tracking_{yr}.parquet").unique(subset=["game_id", "play_id", "nfl_id", "time"])
    gt = (gt.join(games, on="game_id").filter(pl.col("season_type") == "REG")
          .join(pp, on=["game_id", "play_id", "nfl_id"], how="inner")
          .filter(pl.col("play_nullified_by_penalty") != "Y")
          .with_columns(pl.col("time").str.to_datetime().alias("t")).sort("game_id", "play_id", "nfl_id", "t"))
    k = ["game_id", "play_id", "nfl_id"]
    gt = kin(gt, k)
    # keep frames from the snap on (plays without a snap event are dropped)
    gt = gt.with_columns(pl.when(pl.col("event") == "ball_snap").then(pl.col("t")).otherwise(None)
                         .min().over(k).alias("t_snap")).filter(pl.col("t") >= pl.col("t_snap"))
    gp = gt.group_by(k + ["season", "week", "pass_result", "lined_up_position"]).agg(agg_q(None))
    print(yr, "REG player-plays with a snap:", gp.height)
    out.append(gp)
gp = pl.concat(out).with_columns((pl.col("pass_result") != "").alias("dropback")).drop("pass_result")
gp.write_parquet(P + "siga_game_plays.parquet")
print("game player-plays:", gp.shape, "| players:", gp["nfl_id"].n_unique())
print(gp.select("top_speed", "accel", "decel", "cut", "accel_fly").describe())
