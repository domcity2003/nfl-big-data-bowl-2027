"""Second profile: snap depth by group, tracking-vs-official 40 times. Run: .venv/Scripts/python.exe scripts/02_profile_depth.py"""
import polars as pl
pl.Config.set_tbl_rows(60); pl.Config.set_tbl_cols(30); pl.Config.set_fmt_str_lengths(30)
P = lambda n: pl.read_parquet(f"data/parquet/{n}.parquet")
cr, pls, cs = P("combine_results"), P("players"), P("player_career_successes")
pp = pl.scan_parquet("data/parquet/player_play.parquet")
gt = pl.scan_parquet("data/parquet/game_tracking_*.parquet")
games = P("games")

# snaps in the provided tracking, per combine position group
n = (pp.group_by("nfl_id").agg(pl.len().alias("plays")).collect()
     .join(cr.select("nfl_id","combine_position","draft_year"), on="nfl_id"))
print("player-play rows per player, by combine group:\n", n.group_by("combine_position").agg(
    pl.len().alias("players"), pl.col("plays").median().alias("med"), pl.col("plays").quantile(.25).alias("p25"),
    (pl.col("plays")>=200).sum().alias("n>=200"), (pl.col("plays")>=500).sum().alias("n>=500")).sort("combine_position"))
print("players with NO game tracking:", 510 - n.height)
print("missing by group:", cr.filter(~pl.col("nfl_id").is_in(n["nfl_id"].implode())).group_by("combine_position").len())

# who is in game tracking: rows per play (are opponents tracked?)
per_play = gt.group_by("game_id","play_id").agg(pl.col("nfl_id").n_unique().alias("tracked")).collect()
print("tracked players per play:", per_play["tracked"].describe())
print("tracking frames/play (median rows per player-play):", gt.group_by("game_id","play_id","nfl_id").len().select(pl.col("len").median()).collect().item())
print("event values:", gt.group_by("event").len().sort("len",descending=True).head(15).collect())

# dropped analysis: pass vs run snaps for target-ish metrics
print("player_play: target/separation populated:", pp.select(pl.col("target").sum(), pl.col("separation_at_pass_forward").count(), pl.col("player_get_off").count(), pl.col("pressure_allowed").count(), pl.col("pass_rushers_encountered").count(), pl.col("coverage_assignment").count()).collect())
print("route_ran:", pp.group_by("route_ran").len().sort("len",descending=True).head(12).collect())

# tracking-derived 40 time vs official
ct = pl.scan_parquet("data/parquet/combine_tracking.parquet").filter((pl.col("drill_name")=="FORTY_YARD_DASH")&(pl.col("entity_type")=="PLAYER")).collect()
ct = ct.with_columns(pl.col("time").str.to_datetime())
best = (ct.sort("event_id","time").group_by("event_id","nfl_id","attempt", maintain_order=True)
        .agg(pl.col("x").first().alias("x0"), pl.col("x").last().alias("x1"), pl.col("s").max().alias("vmax"),
             pl.len().alias("frames"), ((pl.col("time").last()-pl.col("time").first()).dt.total_milliseconds()/1000).alias("secs")))
print("40yd events:", best.height, "| frames median:", best["frames"].median(), "| vmax median mph(yd/s):", best["vmax"].median(), "| secs median:", best["secs"].median())
print("attempts per player (describe is a Series method, not an expression):", best.group_by("nfl_id").len()["len"].describe())
print(best.head(6))
print("official forty describe:", cr["forty"].describe())
print("games REG tracked per season:", gt.select("game_id").unique().collect().join(games, on="game_id").group_by("season","season_type").len().sort("season","season_type"))
