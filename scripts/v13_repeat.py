"""Figure 4 (v3.3): playing faster or slower than the 40 predicts repeats, across seasons and within a season.

Left: season-1 vs season-2 residual (equal-snap speed minus the 40-plus-size prediction, fitted within group and
season), 114 players, final_faster_than_timed_players.csv. Named: the hero pair and the largest repeaters.
Right (Addendum H): the same repeat for three measures (raw maximum, equal-snap speed, 95th-percentile play) in two
windows: season 1 -> season 2 (114 players) and weeks 1-9 -> weeks 10-18 of one season (151 players); mean of four
group partial r with 95% CI, and the share of +-0.5 mph flags that keep their sign (final_validation.csv).
"""
import sys

import numpy as np
import polars as pl
import matplotlib.pyplot as plt

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, resid  # noqa: E402
import v00_style as S  # noqa: E402

S.setup()
d = pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv").sort("group", "nfl_id")
res = pl.read_csv("docs/handoffs/final_faster_than_timed.csv")
e1 = res.filter((pl.col("stat") == "E1 fixed 100 (primary)") & (pl.col("group") == "MEAN4")).row(0, named=True)
er = res.filter((pl.col("stat") == "contrast: raw max") & (pl.col("group") == "MEAN4")).row(0, named=True)
val = pl.read_csv("docs/handoffs/final_validation.csv")
NAMES = {"Kamren Kinchens": (24, 22), "Cole Bishop": (-18, -22)}

fig = plt.figure(figsize=(13, 8.0))
a1 = fig.add_axes([0.08, 0.26, 0.37, 0.52])
a2 = fig.add_axes([0.66, 0.26, 0.16, 0.52])
at = fig.add_axes([0.85, 0.26, 0.14, 0.52])
at.axis("off")
S.title(fig, "How strongly does the speed gap repeat?",
        "Left: game-speed gaps beyond the 40 and size, in mph. Right: three measures in two validation windows.\n"
        "Intervals are 95%; a held flag retains its sign, not necessarily its original size.")
lim = 2.9
x, y = d["res1"].to_numpy(), d["res2"].to_numpy()
a1.axhline(0, color=S.MUTED, lw=0.8)
a1.axvline(0, color=S.MUTED, lw=0.8)
a1.scatter(x, y, s=34, color=S.GAMES, alpha=0.65, lw=0)
a1.set_xlim(-lim, lim)
a1.set_ylim(-lim, lim)
a1.set_aspect("equal")
a1.grid(True)
a1.set_xlabel("season 1: mph vs the 40's prediction")
a1.set_title("Equal-snap speed: first two seasons", fontsize=12, pad=14)
a1.text(0.03, 0.97, f"partial r {e1['est']:+.2f}\n(95% CI {e1['lo']:+.2f} to {e1['hi']:+.2f})".replace("-", "−"),
        transform=a1.transAxes, va="top", fontsize=10.5, fontweight="bold", color=S.INK)

# right: validation panel
MS = [("raw", "Raw maximum", S.MUTED, "s"), ("fix", "Equal-snap speed", S.GAMES, "o"),
      ("p95", "95th percentile", "#a8431c", "D")]
WIN = [("H1 seasons", "Season 1 → season 2", 114), ("H2 halves", "Weeks 1-9 → weeks 10-18", 151)]
ypos, labels = [], []
yy = 0
for samp, wlab, n in WIN:
    a2.text(-0.65, yy - 0.75, f"{wlab}  ·  n = {n}", fontsize=11, fontweight="bold", color=S.INK,
            transform=a2.get_yaxis_transform(), ha="left", bbox=dict(facecolor="white", edgecolor="none", pad=2))
    for m, lab, col, mk in MS:
        rw = val.filter((pl.col("stat") == f"repeat {m}") & (pl.col("sample") == samp) & (pl.col("group") == "MEAN4")).row(0, named=True)
        fl = val.filter((pl.col("stat") == f"flag {m} either keeps sign") & (pl.col("sample") == samp)).row(0, named=True)
        a2.plot([rw["lo"], rw["hi"]], [yy, yy], color=col, lw=3, solid_capstyle="round")
        a2.plot(rw["est"], yy, mk, color=col, ms=10 if m == "fix" else 8, mec="white", mew=1)
        at.text(0.05, yy, f"{rw['est']:+.2f}".replace("-", "−"), fontsize=11, va="center", ha="left", color=S.INK,
                transform=at.get_yaxis_transform())
        at.text(0.48, yy, f"{fl['est']:.0%} of {fl['n']}", fontsize=11, va="center", ha="left", color=S.INK,
                transform=at.get_yaxis_transform())
        ypos.append(yy)
        labels.append(lab)
        yy += 1
    yy += 1.3
at.text(0.05, -1.55, "r", fontsize=10.5, ha="left", color=S.INK2, transform=at.get_yaxis_transform())
at.text(0.48, -1.55, "Flag holds", fontsize=10.5, ha="left", color=S.INK2, transform=at.get_yaxis_transform())
a2.set_yticks(ypos)
a2.set_yticklabels(labels, fontsize=10)
a2.set_ylim(yy - 1.0, -1.9)
at.set_ylim(a2.get_ylim())
a2.set_xlim(-0.06, 0.86)
a2.set_xticks([0, 0.2, 0.4, 0.6, 0.8])
a2.axvline(0, color=S.MUTED, lw=0.8)
a2.grid(True, axis="x")
a2.tick_params(axis="y", length=0)
a2.spines["left"].set_visible(False)
a2.set_xlabel("partial r", labelpad=7)
fig.text(0.55, 0.805, "Repeatability and flag persistence", fontsize=12, fontweight="bold", color=S.INK)
a1.set_ylabel("season 2: mph vs the 40's prediction")
for nm, off in NAMES.items():
    rw = d.filter(pl.col("display_name") == nm).row(0, named=True)
    a1.plot(rw["res1"], rw["res2"], "o", ms=8, color=S.GAMES, mec=S.INK, mew=1.3, zorder=4)
    a1.annotate(nm, (rw["res1"], rw["res2"]), xytext=off, textcoords="offset points",
                fontsize=10, color=S.INK, ha="left" if off[0] > 0 else "right",
                arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.8),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.9, pad=2))
S.footer(fig, S.SOURCE + " DL, OL, WR, DB with an official 40; prediction fitted within group and period.\n"
              "r = mean of four group partial correlations, 2,000 bootstraps. Within a season: each player's first season "
              "with 100+ plays in each half.\nFlag = leave-one-out gap beyond ±0.5 mph in period 1; holds = same sign "
              "in period 2 (base rates for equal-snap speed: 61% across seasons, 66% within).")
S.save(fig, "fig_v3_repeat")
