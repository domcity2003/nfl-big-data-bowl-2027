"""Figure 5 (v2.1): game top speed grows with the number of plays, and fixing the play count tracks the athlete better.

Left (Addendum B, descriptive): docs/handoffs/final_exposure_curve.csv, median expected max by n plays sampled, players
with >= 400 tracked REG plays (2023-25 seasons); labels = the plotted curve's rise from 100 to 400 plays (gain_vs_100).
Right (Addendum C1, test): docs/handoffs/final_c1_rawmax.csv (controls == primary): partial r of tracked Combine top
speed with the raw all-plays max vs the expected 100-play max, same players.
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
cur = pl.read_csv("docs/handoffs/final_exposure_curve.csv")
c1 = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_c1_rawmax.csv")
      .filter(pl.col("controls") == "primary").iter_rows(named=True)}
c1n = pl.read_csv("docs/handoffs/final_c1_rawmax.csv").filter(
    (pl.col("controls") == "no pick") & (pl.col("group") == "MEAN4")).row(0, named=True)
slope = pl.read_csv("docs/handoffs/final_scouting.csv").filter(
    (pl.col("line") == "top_speed") & (pl.col("group") == "POOLED")).row(0, named=True)["estimate"]
DY = {"DL": 0, "OL": 0, "WR": 0.35, "DB": -0.35}

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.4), gridspec_kw=dict(width_ratios=[1.2, 1]))
fig.subplots_adjust(left=0.07, right=0.97, top=0.72, bottom=0.24, wspace=0.42)
S.title(fig, "Fix the play count before comparing game speed",
        "Left: expected best play speed in a random sample of n regular-season plays (median player; players with 400+ "
        "tracked plays).\nRight: how closely Combine top speed tracks game top speed when the game value uses all plays "
        "or a fixed 100 (partial r).")
for grp in S.GROUPS:
    s = cur.filter(pl.col("group") == grp).sort("n")
    gain = s.filter(pl.col("n") == 400)["gain_vs_100"][0]
    a1.plot(s["n"], s["median_mph"], "-o", color=S.GAMES, ms=4.5, lw=2)
    a1.text(410, s["median_mph"][-1] + DY[grp], f"{S.GROUP_NAME[grp]}  +{gain:.1f} mph", va="center", fontsize=10,
            color=S.INK2)
a1.axvline(100, color=S.MUTED, lw=0.8, ls=(0, (4, 3)))
a1.text(106, 11.4, "100-play sample\nused in this paper", fontsize=9, color=S.INK2, va="bottom")
a1.set_xlim(0, 600)
a1.set_ylim(11, 21.5)
a1.set_xticks([25, 100, 200, 300, 400])
a1.set_xlabel("plays sampled")
a1.set_ylabel("expected top speed (mph)")
a1.grid(axis="y")
a1.set_title("More plays, higher maximum", fontsize=11.5)
rows = S.GROUPS + ["MEAN4"]
for i, grp in enumerate(rows):
    r = c1[grp]
    a2.plot([0, r["r_raw_max"]], [i - 0.16, i - 0.16], color=S.MUTED, lw=8, solid_capstyle="butt")
    a2.plot([0, r["r_fixed100"]], [i + 0.16, i + 0.16], color=S.GAMES, lw=8, solid_capstyle="butt")
    a2.text(r["r_raw_max"] + 0.015, i - 0.16, f"{r['r_raw_max']:+.2f}", va="center", fontsize=9.5, color=S.INK2)
    a2.text(r["r_fixed100"] + 0.015, i + 0.16, f"{r['r_fixed100']:+.2f}", va="center", fontsize=9.5, color=S.INK2,
            fontweight="bold" if grp == "MEAN4" else "normal")
m = c1["MEAN4"]
a2.text(0.98, -1.0, "max over all plays", color=S.INK2, fontsize=10, ha="right", fontweight="bold",
        transform=a2.get_yaxis_transform())
a2.text(0.98, -0.68, "max of 100 random plays", color=S.GAMES, fontsize=10, ha="right", fontweight="bold",
        transform=a2.get_yaxis_transform())
a2.axhline(len(S.GROUPS) - 0.5, color=S.GRID, lw=1)
a2.axvline(0, color=S.MUTED, lw=0.8)
a2.set_ylim(len(rows) - 0.45, -1.2)
a2.set_yticks(range(len(rows)))
a2.set_yticklabels([S.GROUP_NAME.get(x, "Mean of four") for x in rows], fontsize=10.5)
a2.tick_params(axis="y", length=0)
a2.set_xlim(0, 0.68)
a2.set_xlabel("partial r with Combine top speed")
a2.set_title(f"Fixed sample: +{m['diff']:.2f} (95% CI {m['lo']:+.2f} to {m['hi']:+.2f})", fontsize=11.5)
S.footer(fig, S.SOURCE + " Left: exact expected maximum from each player's own plays.\n"
              f"At +{slope:.2f} game mph per Combine mph, 300 extra plays add about as much as 2 Combine mph. Right: 232 players,\n"
              f"controls height, weight, class and pick; without pick the gain is {c1n['diff']:+.2f} "
              f"(95% CI {c1n['lo']:+.2f} to {c1n['hi']:+.2f}).")
S.save(fig, "fig9_exposure")
