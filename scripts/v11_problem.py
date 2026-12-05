"""Figure 2 (v3): the problem. A raw game maximum grows with playing time, so raw leaderboards reward snaps.

Left (Addendum B): median expected max by plays sampled, players with >= 400 REG plays
(docs/handoffs/final_exposure_curve.csv); labels = rise from 100 to 400 plays.
Right (Addendum C1 descriptive): the 60 DBs of the top-speed sample ranked by raw all-plays max (f08 definition) and by
equal-snap speed (g_val, expected 100-play max). Lines coloured by playing time; Jaylon Jones and Kitan Crawford named.
"""
import sys

import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm

sys.path.insert(0, "scripts")
from f00_common import P, load  # noqa: E402
import v00_style as S  # noqa: E402

S.setup()
cur = pl.read_csv("docs/handoffs/final_exposure_curve.csv")
ts = (load().filter((pl.col("quality") == "top_speed") & (pl.col("combine_position") == "DB"))
      .drop_nulls(["x", "y", "forty", "combine_height", "combine_weight"])
      .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()))
raw = (pl.read_parquet(P + "siga_game_plays.parquet").select("nfl_id", "top_speed")
       .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0))
       .group_by("nfl_id").agg(pl.col("top_speed").max().alias("raw_max"), pl.len().alias("plays")))
db = ts.join(raw, on="nfl_id").with_columns(
    pl.col("raw_max").rank("ordinal", descending=True).cast(pl.Int64).alias("r_raw"),
    pl.col("y").rank("ordinal", descending=True).cast(pl.Int64).alias("r_fix"))
assert db.height == 60
jj = db.filter(pl.col("display_name") == "Jaylon Jones").row(0, named=True)
kc = db.filter(pl.col("display_name") == "Kitan Crawford").row(0, named=True)
assert (jj["r_raw"], jj["r_fix"], kc["r_raw"], kc["r_fix"]) == (7, 37, 41, 8), (jj, kc)
rr = pl.read_csv("docs/handoffs/final_exposure_r.csv")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6.6), gridspec_kw=dict(width_ratios=[1.0, 0.85]))
fig.subplots_adjust(left=0.065, right=0.97, top=0.76, bottom=0.17, wspace=0.75)
S.title(fig, "Playing time and top-speed rankings",
        "Left: expected best play speed in a random sample of n regular-season plays (median player with 400+ tracked "
        "plays).\nRight: the 60 defensive backs ranked by their fastest play ever (left axis) and by equal-snap speed, "
        "the expected best of 100 plays (right axis).")
for grp in S.GROUPS:
    s = cur.filter(pl.col("group") == grp).sort("n")
    gain = s.filter(pl.col("n") == 400)["gain_vs_100"][0]
    a1.plot(s["n"], s["median_mph"], "-o", color=S.GAMES, ms=4.5, lw=2)
    dy = {"DL": 0, "OL": 0, "WR": 0.5, "DB": -0.5}[grp]
    a1.text(410, s["median_mph"][-1] + dy, f"{S.GROUP_NAME[grp]}  +{gain:.1f} mph", va="center", fontsize=10,
            color=S.INK2)
a1.axvline(100, color=S.MUTED, lw=0.8, ls=(0, (4, 3)))
a1.text(106, 11.4, "equal-snap\nspeed uses 100", fontsize=9, color=S.INK2, va="bottom")
a1.set_xlim(0, 640)
a1.set_ylim(11, 21.5)
a1.set_xticks([25, 100, 200, 300, 400])
a1.set_xlabel("plays sampled")
a1.set_ylabel("expected top speed (mph)")
a1.grid(axis="y")
lo, hi = rr.filter(pl.col("group") != "POOLED")["r_raw_max_logplays"].min(), \
    rr.filter(pl.col("group") != "POOLED")["r_raw_max_logplays"].max()
a1.set_title("More plays, higher maximum", fontsize=11.5)

cmap = LinearSegmentedColormap.from_list("pl", ["#d9d8d4", "#3d3c39"])
norm = LogNorm(100, 2500)
for r in db.sort("plays").iter_rows(named=True):
    hl = r["nfl_id"] in (jj["nfl_id"], kc["nfl_id"])
    a2.plot([0, 1], [r["r_raw"], r["r_fix"]], color=S.GAMES if hl else cmap(norm(r["plays"])),
            lw=2.6 if hl else 1.0, alpha=1 if hl else 0.8, zorder=3 if hl else 1)
for r, side in ((jj, "Jaylon Jones"), (kc, "Kitan Crawford")):
    a2.text(-0.04, r["r_raw"], f"{side}  {r['r_raw']}\n({r['plays']:,} plays)    ", ha="right", va="center",
            fontsize=10, color=S.INK, fontweight="bold")
    a2.text(1.04, r["r_fix"], f"{r['r_fix']}", ha="left", va="center", fontsize=10, color=S.INK, fontweight="bold")
a2.set_ylim(61, 0)
a2.set_xlim(-0.05, 1.12)
a2.set_xticks([0, 1])
a2.set_xticklabels(["fastest play ever", "equal-snap speed"], fontsize=10.5)
a2.set_yticks([])
for sp in ("left", "bottom"):
    a2.spines[sp].set_visible(False)
a2.tick_params(axis="x", length=0)
a2.set_title("Defensive backs: rank 1 = fastest", fontsize=11.5, loc="center")
cax = fig.add_axes([0.6, 0.075, 0.25, 0.016])
cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
cb.set_ticks([100, 300, 1000, 2500])
cb.set_ticklabels(["100", "300", "1,000", "2,500"])
cb.set_label("tracked plays (gray lines)", fontsize=9.5, color=S.INK2)
cb.outline.set_visible(False)
S.footer(fig, S.SOURCE + f"\nRaw maximum vs log plays: r +{lo:.2f} to +{hi:.2f} by group; equal-snap speed is "
              "exact from each player's own plays.")
S.save(fig, "fig_v3_problem")
