"""Build clean_players and clean_player_outcomes (regular season only) and report filters / snap floors.
Run: .venv/Scripts/python.exe scripts/04_clean_tables.py

Filters (verified 2026-10-10):
- games.season_type has values REG / PRE / POST. Keep REG only (join player_play.game_id -> games.game_id; all ids match).
- Drop plays nullified by penalty (player_play.play_nullified_by_penalty == "Y").
- Dropback = pass_result != "" (empty string = designed run; C, I, S, R (scramble), IN are dropbacks).
Snap definitions per outcome (the denominator, n_den):
- DL pass-rush snap: dropback and blitzing == True (in this data "blitzing" marks a DL who rushed;
  false/null = dropped or not rushing). Pressure = time_to_pressure not null.
- OL pass-block snap: dropback and pressure_allowed not null.
- WR route: dropback and separation_at_pass_forward not null, route_ran != SCREEN.
"""
import numpy as np
import polars as pl

P = lambda n: pl.read_parquet(f"data/parquet/{n}.parquet")
cr, pls, cs, games = P("combine_results"), P("players"), P("player_career_successes"), P("games")
pp = pl.read_parquet("data/parquet/player_play.parquet")

# ---------- clean_players ----------
players = (pls.join(cr, on=["nfl_id", "draft_year"], how="left").join(cs, on="nfl_id", how="left")
           .with_columns(pl.col("draft_overall_pick").is_null().alias("undrafted"),
                         pl.col("draft_year").alias("draft_class"),
                         # log pick for drafted players; undrafted get 0 here and are handled by the undrafted dummy
                         pl.when(pl.col("draft_overall_pick").is_null()).then(0.0)
                           .otherwise(pl.col("draft_overall_pick").log()).alias("log_pick"),
                         pl.col("draft_round").fill_null(8).alias("round_ud8"),        # 8 = undrafted level
                         (pl.col("combine_weight") * 200 / pl.col("forty") ** 4).alias("speed_score")))
print("clean_players:", players.shape, "| undrafted:", players["undrafted"].sum(),
      "| by class:", players.group_by("draft_class").agg(pl.len(), pl.col("undrafted").sum()).sort("draft_class").rows())

# ---------- regular-season play filter ----------
pp = pp.join(games.select("game_id", "season", "season_type", "week"), on="game_id", how="left")
print("\nplayer_play rows by season_type:", pp.group_by("season_type").len().sort("season_type").rows(),
      "| unmatched game_id:", pp["season_type"].null_count())
print("nullified by penalty (REG):", pp.filter((pl.col("season_type") == "REG") & (pl.col("play_nullified_by_penalty") == "Y")).height)
reg = (pp.filter((pl.col("season_type") == "REG") & (pl.col("play_nullified_by_penalty") != "Y"))
       .join(cr.select("nfl_id", "combine_position"), on="nfl_id")
       .with_columns((pl.col("pass_result") != "").alias("dropback")))
print("REG, not nullified:", reg.height, "rows,", reg["nfl_id"].n_unique(), "players")
allp = pp.join(cr.select("nfl_id", "combine_position"), on="nfl_id")
print("players with any player_play row vs any REG row, by group:",
      allp.group_by("combine_position").agg(pl.col("nfl_id").n_unique().alias("any"),
          pl.col("nfl_id").filter(pl.col("season_type") == "REG").n_unique().alias("reg")).sort("combine_position").rows())

reg_tot = reg.group_by("nfl_id").agg(pl.len().alias("reg_plays"), pl.col("game_id").n_unique().alias("reg_games"),
                                     pl.col("season").n_unique().alias("reg_seasons"))
players = players.join(reg_tot, on="nfl_id", how="left").with_columns(pl.col("reg_plays", "reg_games", "reg_seasons").fill_null(0))


def outcome(df, name, value_expr, den_filter, extra=None):
    """Per-player outcome: value over denominator snaps (n_den) and number of non-null values (n_val)."""
    d = df.filter(den_filter)
    aggs = [pl.len().alias("n_den"), value_expr.alias("value")]
    if extra is not None:
        aggs += extra
    return d.group_by("nfl_id").agg(aggs).with_columns(pl.lit(name).alias("outcome"))


dl = reg.filter(pl.col("combine_position") == "DL")
rush = pl.col("dropback") & (pl.col("blitzing") == True)
ol = reg.filter(pl.col("combine_position") == "OL")
block = pl.col("dropback") & pl.col("pressure_allowed").is_not_null()
wr = reg.filter(pl.col("combine_position") == "WR")
route = pl.col("dropback") & pl.col("separation_at_pass_forward").is_not_null() & (pl.col("route_ran") != "SCREEN")

edge = [(pl.col("lined_up_position") == "EDGE").mean().alias("edge_share")]
tackle = [(pl.col("lined_up_position") == "T").mean().alias("tackle_share")]
parts = [
    # DL: mean get-off (s, lower = faster) on pass rushes with a get-off value
    outcome(dl, "dl_getoff_mean", pl.col("player_get_off").mean(), rush,
            edge + [pl.col("player_get_off").count().alias("n_val")]),
    # DL: get-off on every REG snap where it was measured (runs too); larger n
    outcome(dl, "dl_getoff_all", pl.col("player_get_off").mean(), pl.col("player_get_off").is_not_null(),
            edge + [pl.col("player_get_off").count().alias("n_val")]),
    outcome(dl, "dl_pressure_rate", pl.col("time_to_pressure").is_not_null().mean(), rush,
            edge + [pl.col("time_to_pressure").count().alias("n_val")]),
    outcome(dl, "dl_sack_rate", (pl.col("sack").fill_null(0) > 0).mean(), rush, edge + [pl.col("sack").sum().cast(pl.Int64).alias("n_val")]),
    outcome(ol, "ol_pressure_allowed_rate", pl.col("pressure_allowed").cast(pl.Float64).mean(), block,
            tackle + [pl.col("pressure_allowed").sum().cast(pl.Int64).alias("n_val")]),
    outcome(ol, "ol_sack_allowed_rate", (pl.col("sack_allowed").fill_null(0) > 0).mean(), block,
            tackle + [pl.col("sack_allowed").fill_null(0).gt(0).sum().cast(pl.Int64).alias("n_val")]),
    outcome(wr, "wr_sep_mean", pl.col("separation_at_pass_forward").mean(), route,
            [pl.col("separation_at_pass_forward").count().alias("n_val")]),
]
# WR separation by route family (for signal agents; small n per route)
for r in ["GO", "HITCH", "CROSS", "IN", "OUT", "POST", "CORNER", "SLANT"]:
    parts.append(outcome(wr, f"wr_sep_{r}", pl.col("separation_at_pass_forward").mean(),
                         route & (pl.col("route_ran") == r), [pl.col("separation_at_pass_forward").count().alias("n_val")]))

cols = ["nfl_id", "outcome", "value", "n_den", "n_val", "edge_share", "tackle_share"]
out = pl.concat([p.with_columns([pl.lit(None, pl.Float64).alias(c) for c in ("edge_share", "tackle_share") if c not in p.columns]).select(cols).with_columns(pl.col("n_den", "n_val").cast(pl.Int64))
                 for p in parts])
out = out.join(players.select("nfl_id", "combine_position", "draft_class", "undrafted", "reg_plays"), on="nfl_id")

# ---------- snap floors ----------
print("\nplayers per outcome at snap floors (n_den = outcome-specific REG snaps):")
print(out.group_by("outcome").agg(pl.len().alias("any"), *[(pl.col("n_den") >= f).sum().alias(f">={f}") for f in (50, 100, 200, 300, 500)],
                                  pl.col("n_den").median().alias("median_den")).sort("outcome"))
print("\nby draft class at floor 200 (main outcomes):")
main = ["dl_getoff_mean", "dl_pressure_rate", "ol_pressure_allowed_rate", "wr_sep_mean"]
print(out.filter(pl.col("outcome").is_in(main) & (pl.col("n_den") >= 200)).group_by("outcome", "draft_class").len()
      .pivot(on="draft_class", index="outcome", values="len").sort("outcome"))
print("\nundrafted share at floor 200:", out.filter(pl.col("outcome").is_in(main) & (pl.col("n_den") >= 200))
      .group_by("outcome").agg(pl.len(), pl.col("undrafted").sum()).sort("outcome").rows())
print("\noutcome distributions at floor 200:")
print(out.filter(pl.col("outcome").is_in(main) & (pl.col("n_den") >= 200)).group_by("outcome")
      .agg(pl.col("value").mean().alias("mean"), pl.col("value").std().alias("sd"), pl.col("value").min().alias("min"),
           pl.col("value").max().alias("max")).sort("outcome"))

# reliability: split-half (odd vs even game_id) correlation of each player's outcome, Spearman-Brown corrected
print("\nsplit-half reliability (odd/even games, players with >=200 snaps), Spearman-Brown:")
for name, df, den, val in [("dl_getoff_mean", dl, rush, pl.col("player_get_off").mean()),
                           ("dl_pressure_rate", dl, rush, pl.col("time_to_pressure").is_not_null().mean()),
                           ("ol_pressure_allowed_rate", ol, block, pl.col("pressure_allowed").cast(pl.Float64).mean()),
                           ("wr_sep_mean", wr, route, pl.col("separation_at_pass_forward").mean())]:
    h = (df.filter(den).with_columns((pl.col("game_id") % 2).alias("half")).group_by("nfl_id", "half")
         .agg(val.alias("v"), pl.len().alias("n")).pivot(on="half", index="nfl_id", values=["v", "n"]).drop_nulls())
    keep = out.filter((pl.col("outcome") == name) & (pl.col("n_den") >= 200))["nfl_id"]
    h = h.filter(pl.col("nfl_id").is_in(keep.implode()))
    r = np.corrcoef(h["v_0"], h["v_1"])[0, 1]
    print(f"  {name:26s} n={h.height:3d} half r={r:.3f}  full-length reliability={2*r/(1+r):.3f}")

players.write_parquet("data/parquet/clean_players.parquet")
out.write_parquet("data/parquet/clean_player_outcomes.parquet")
print("\nwrote clean_players", players.shape, "clean_player_outcomes", out.shape)
