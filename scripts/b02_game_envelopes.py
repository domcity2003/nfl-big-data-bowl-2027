"""SIGNAL-B step 2a: per-player, per-game acceleration envelopes from game tracking.
Run: .venv/Scripts/python.exe scripts/b02_game_envelopes.py
Writes data/parquet/sigb_game_bins.parquet: one row per (nfl_id, game_id, play_id, speed bin) with the two highest
tangential accelerations seen in that bin on that play (a2 null if one frame), plus frame count. Downstream scripts build the
in-situ A-S profile (Morin et al. 2021) from these for any subset of plays (fixed-size random play samples, disjoint halves).

Choices (pre-specified):
- Regular season only, plays not nullified by penalty (same filter as clean tables), frames from ball_snap on.
- Speed: vendor `s` (b01: matches centred speed from x,y at r 0.997-0.998). Smoothed by a centred 3-frame mean.
- Acceleration: tangential a = ds/dt, centred difference over 0.2 s of the smoothed speed. Vendor `a` is the
  unsigned total acceleration (b01), so it is not used.
- Plausibility: keep 0 <= s <= 12.5 yd/s and |a| <= 15 yd/s^2 (drops tracking spikes).
- Bins of 0.2 yd/s (Morin used 0.2 m/s).
"""
import polars as pl

P = "data/parquet/"
BIN = 0.2

games = pl.read_parquet(P + "games.parquet").filter(pl.col("season_type") == "REG").select("game_id")
pp = (pl.scan_parquet(P + "player_play.parquet")
      .filter(pl.col("play_nullified_by_penalty").fill_null("N") != "Y")
      .select("game_id", "play_id", "nfl_id").unique().collect()
      .join(games, on="game_id", how="semi"))
print("REG non-nullified player-plays:", pp.height)

out = []
for yr in (2023, 2024, 2025):
    k = ["game_id", "play_id", "nfl_id"]
    d = (pl.scan_parquet(P + f"game_tracking_{yr}.parquet")
         .join(pp.lazy(), on=k, how="semi")
         .select(k + ["time", "s", "event"])
         .with_columns(t=pl.col("time").str.to_datetime())
         .sort(k + ["t"])
         .with_columns(snap=pl.col("t").filter(pl.col("event") == "ball_snap").min().over(k))
         .with_columns(ss=pl.col("s").rolling_mean(3, center=True).over(k))
         .with_columns(a_tan=((pl.col("ss").shift(-1) - pl.col("ss").shift(1)) / 0.2).over(k))
         .filter(pl.col("snap").is_not_null() & (pl.col("t") >= pl.col("snap")))
         .filter(pl.col("a_tan").is_not_null() & (pl.col("ss") <= 12.5) & (pl.col("a_tan").abs() <= 15))
         .with_columns(bin=(pl.col("ss") / BIN).floor().cast(pl.Int16))
         .group_by("nfl_id", "game_id", "play_id", "bin")
         .agg(n=pl.len(), a1=pl.col("a_tan").max(), a2=pl.col("a_tan").top_k(2).min())
         .with_columns(a2=pl.when(pl.col("n") >= 2).then(pl.col("a2")))
         .collect())
    print(yr, "bins rows:", d.height, "players:", d["nfl_id"].n_unique(), "games:", d["game_id"].n_unique())
    out.append(d.with_columns(season=pl.lit(yr)))

res = pl.concat(out)
res.write_parquet(P + "sigb_game_bins.parquet")
print("written", res.height)
