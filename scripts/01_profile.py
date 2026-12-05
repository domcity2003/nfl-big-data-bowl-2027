"""Profile the data for docs/data-notes.md. Run: .venv/Scripts/python.exe scripts/01_profile.py"""
import polars as pl
pl.Config.set_tbl_rows(60); pl.Config.set_tbl_cols(30); pl.Config.set_fmt_str_lengths(40)
P = lambda n: pl.read_parquet(f"data/parquet/{n}.parquet")
cr, pl_, cs, g = P("combine_results"), P("players"), P("player_career_successes"), P("games")
ct = pl.scan_parquet("data/parquet/combine_tracking.parquet")
gt = pl.scan_parquet("data/parquet/game_tracking_*.parquet")
pp = pl.scan_parquet("data/parquet/player_play.parquet")

print("combine_results rows/unique nfl_id:", cr.height, cr["nfl_id"].n_unique())
print(cr.group_by("draft_year","combine_position").len().pivot(on="draft_year", index="combine_position", values="len").sort("combine_position"))
print("null counts:\n", cr.null_count())
print("players nfl_position x draft_year:\n", pl_.group_by("nfl_position").len().sort("len", descending=True))
print("players draft_round:\n", pl_.group_by("draft_round").len().sort("draft_round"))
print("join sets equal? results-players:", set(cr["nfl_id"])==set(pl_["nfl_id"]), "successes:", set(cs["nfl_id"])==set(cr["nfl_id"]))
print("career_successes describe:\n", cs.describe())
print("career_successes by draft_year (join players):\n", cs.join(pl_, on="nfl_id").group_by("draft_year").agg(
    pl.col("career_games_active").mean().alias("g_active"), pl.col("career_offensive_snaps").mean().alias("off"),
    pl.col("career_defensive_snaps").mean().alias("def"), pl.col("pro_bowl_original_ballot").sum().alias("pb"), pl.col("ap_all_pro_1st_team").sum().alias("ap1")).sort("draft_year"))

print("\ncombine_tracking schema:", ct.collect_schema())
print(ct.group_by("draft_year","drill_type").agg(pl.col("nfl_id").n_unique().alias("players"), pl.col("event_id").n_unique().alias("events"), pl.len().alias("rows")).sort("draft_year","drill_type").collect())
print(ct.group_by("drill_type","drill_name").agg(pl.col("nfl_id").n_unique().alias("players"), pl.col("event_id").n_unique().alias("events")).sort("drill_type","drill_name").collect())
print("entity_type:", ct.group_by("entity_type").len().collect())
print("combine_tracking players:", ct.select(pl.col("nfl_id").n_unique()).collect().item(), "| in results:", ct.select(pl.col("nfl_id").unique()).collect()["nfl_id"].is_in(cr["nfl_id"]).sum())
print("sample rate check (dt between rows, sec):", ct.filter(pl.col("event_id")==ct.select("event_id").first().collect().item()).select(pl.col("time").str.to_datetime().diff().dt.total_milliseconds().value_counts()).collect().head())

print("\ngame_tracking schema:", gt.collect_schema())
print("game_tracking players:", gt.select(pl.col("nfl_id").n_unique()).collect().item(), "games:", gt.select(pl.col("game_id").n_unique()).collect().item())
gp = gt.select("nfl_id").unique().collect()["nfl_id"]
print("game-tracked players in combine set:", gp.is_in(cr["nfl_id"]).sum(), "of", gp.len())
print("games by season/type:\n", g.group_by("season","season_type").len().sort("season","season_type"))
print("player_play cols (null share):", pp.select(pl.all().null_count()).collect().transpose(include_header=True, column_names=["nulls"]).filter(pl.col("nulls")>0).height, "cols w/ nulls")
print("player_play rows:", pp.select(pl.len()).collect().item(), "players:", pp.select(pl.col("nfl_id").n_unique()).collect().item())
print("player_play lined_up_position:", pp.group_by("lined_up_position").len().sort("len",descending=True).collect())
print("player_play (play,player) in combine set:", pp.filter(pl.col("nfl_id").is_in(cr["nfl_id"].implode())).select(pl.len()).collect().item())
