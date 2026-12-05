"""Figure 3 (v3): equal-snap speed beats the raw maximum on three pre-registered tests.

Each panel: gain in correlation (equal-snap minus raw maximum), four groups (dots, 95% CI) and their mean (bold).
1. Tracks the Combine (Addendum C1): partial r with tracked Combine top speed, final_c1_rawmax.csv (primary controls).
2. Forecasts next season (Addendum D1): r(season-1 measure, season-2 equal-snap speed), final_next_season.csv.
3. Faster-than-timed repeats (Addendum E): partial r of season 1 and season 2 given 40 + size, equal-snap minus raw,
   final_faster_than_timed.csv ("diff fixed - raw").
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
c1 = (pl.read_csv("docs/handoffs/final_c1_rawmax.csv").filter(pl.col("controls") == "primary")
      .select("group", pl.col("diff").alias("est"), "lo", "hi"))
d1 = pl.read_csv("docs/handoffs/final_next_season.csv").filter(pl.col("stat") == "D1 fix2").select("group", "est", "lo", "hi", "n")
e1 = (pl.read_csv("docs/handoffs/final_faster_than_timed.csv").filter(pl.col("stat") == "diff fixed - raw")
      .select("group", "est", "lo", "hi", "n"))
panels = [("Tracks the Combine", "vs Combine top speed,\nsame season (232 players)", c1),
          ("Next-season correlation", "season 1 vs season 2\n(136 players)", d1),
          ("Faster-than-timed repeats", "season 1 vs season 2, beyond\nthe 40 and size (114 players)", e1)]

fig, axes = plt.subplots(1, 3, figsize=(13, 6.8), sharey=True)
fig.subplots_adjust(left=0.14, right=0.97, top=0.64, bottom=0.29, wspace=0.28)
S.title(fig, "Equal-snap speed versus the raw maximum",
        "Gain in correlation: expected best of 100 plays versus the raw maximum.\n"
        "Points and lines show estimates and 95% intervals; highlighted points mark the mean of four groups.")
rows = S.GROUPS + ["MEAN4"]
for ax, (head, sub, d) in zip(axes, panels):
    for i, g in enumerate(rows):
        r = d.filter(pl.col("group") == g).row(0, named=True)
        y = i if g != "MEAN4" else i + 0.4
        bold = g == "MEAN4"
        ax.plot([r["lo"], r["hi"]], [y, y], color=S.GAMES if bold else S.MUTED, lw=4 if bold else 1.6,
                solid_capstyle="butt")
        ax.plot(r["est"], y, "o", ms=11 if bold else 7, color=S.GAMES if bold else S.INK2, zorder=3)
        if bold:
            ax.text(0.5, -0.25, f"Mean gain {r['est']:+.2f}\n95% CI {r['lo']:+.2f} to {r['hi']:+.2f}",
                    transform=ax.transAxes, ha="center", va="top", fontsize=11, color=S.INK)
    ax.axvline(0, color=S.INK2, lw=0.9)
    ax.set_xlim(-0.45, 0.9)
    ax.grid(axis="x")
    ax.text(0.5, 1.40, head, transform=ax.transAxes, fontsize=12, fontweight="bold",
            color=S.INK, va="top", ha="center")
    ax.text(0.5, 1.25, sub, transform=ax.transAxes, fontsize=10.5, color=S.INK2, va="top", ha="center")
    ax.set_xlabel("gain in r", labelpad=7)
axes[0].set_yticks([0, 1, 2, 3, 4.4])
axes[0].set_yticklabels([S.GROUP_NAME[g] for g in S.GROUPS] + ["Mean of four"], fontsize=10.5)
axes[0].set_ylim(5.0, -0.7)
axes[0].tick_params(axis="y", length=0)
S.footer(fig, S.SOURCE + " Bootstrap CIs (2,000 player resamples within group). Each test was written into the "
              "analysis plan\nbefore it ran. Panel 1 controls height, weight, class and pick; without pick its mean is "
              "+0.06 (−0.04 to +0.14).")
S.save(fig, "fig_v3_proof")
