"""Figure 3: the scouting line. Tracked Combine top speed vs in-game top speed, one panel per group.

Sources
- data/parquet/final_player_qualities.parquet via f00_common.load() (top speed, floor 100 REG plays,
  size known): the same 232 players as f05's scouting lines.
- docs/handoffs/final_scouting.csv: slopes and 95% bootstrap CIs (per group and pooled), and the
  forty-equivalent slope.
Dots are adjusted values (added-variable plot): Combine and game top speed are each residualised on
the f00 controls (height, weight, draft class, log pick, undrafted) and the group mean is added back,
so the fitted slope through the dots equals the reported coefficient exactly (Frisch-Waugh-Lovell).
Every panel spans the same number of mph on each axis, so slopes are comparable by eye.
"""
import sys

import numpy as np
import polars as pl
import matplotlib.pyplot as plt

sys.path.insert(0, "scripts")
from f00_common import design, load  # noqa: E402
import v00_style as S  # noqa: E402

S.setup()
sc = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_scouting.csv")
      .filter(pl.col("line") == "top_speed").iter_rows(named=True)}
ts = load().filter(pl.col("quality") == "top_speed").drop_nulls(["x", "y", "combine_height", "combine_weight"])


def adjusted(d):
    X = design(d)
    x = d["x"].to_numpy() * S.YDS_TO_MPH
    y = d["y"].to_numpy() * S.YDS_TO_MPH
    bx, *_ = np.linalg.lstsq(X, x, rcond=None)
    by, *_ = np.linalg.lstsq(X, y, rcond=None)
    return x - X @ bx + x.mean(), y - X @ by + y.mean()


panels = {}
for g in S.GROUPS:
    d = ts.filter(pl.col("combine_position") == g)
    assert d.height == sc[g]["n"], (g, d.height, sc[g]["n"])
    xa, ya = adjusted(d)
    b = np.polyfit(xa - xa.mean(), ya, 1)[0]
    assert abs(b - sc[g]["estimate"]) < 1e-3, (g, b, sc[g]["estimate"])
    panels[g] = (xa, ya)
assert sum(len(v[0]) for v in panels.values()) == sc["POOLED"]["n"]

hx = max(np.abs(v[0] - v[0].mean()).max() for v in panels.values()) + 0.15
hy = max(np.abs(v[1] - v[1].mean()).max() for v in panels.values()) + 0.15

fig, axes = plt.subplots(1, 4, figsize=(14, 5.4))
fig.subplots_adjust(left=0.05, right=0.99, top=0.75, bottom=0.14, wspace=0.28)
P_ = sc["POOLED"]
S.title(fig, "Each 1 mph of Combine top speed goes with about half a mph on Sundays",
        f"Pooled: +{P_['estimate']:.2f} game mph per Combine mph (95% CI {P_['lo']:.2f} to {P_['hi']:.2f}; "
        f"n {P_['n']}), after height, weight, draft class and pick. One dot per player, adjusted for the same "
        "controls.\nBlack line = fitted slope, band = 95% bootstrap CI. Axes span the same mph in every panel.")
for ax, g in zip(axes, S.GROUPS):
    xa, ya = panels[g]
    r = sc[g]
    xm, ym = xa.mean(), ya.mean()
    ax.scatter(xa, ya, s=26, color=S.GAMES, alpha=0.55, lw=0)
    xx = np.linspace(xm - hx, xm + hx, 50)
    ax.fill_between(xx, ym + r["lo"] * (xx - xm), ym + r["hi"] * (xx - xm), color=S.GAMES, alpha=0.12, lw=0)
    ax.plot(xx, ym + r["estimate"] * (xx - xm), color=S.INK, lw=1.6)
    ax.set_xlim(xm - hx, xm + hx)
    ax.set_ylim(ym - hy, ym + hy)
    ax.grid(True)
    ax.set_title(f"{S.GROUP_NAME[g]} (n {r['n']})", fontsize=11.5)
    ax.text(0.03, 0.97, f"+{r['estimate']:.2f} mph per mph\n[{r['lo']:.2f}, {r['hi']:.2f}]",
            transform=ax.transAxes, va="top", fontsize=10.5, color=S.INK, fontweight="bold")
    ax.text(0.97, 0.03, f"Forty: +{r['official_estimate']:.2f} mph\nper 0.1 s faster",
            transform=ax.transAxes, va="bottom", ha="right", fontsize=9, color=S.INK2)
    ax.set_xlabel("Combine top speed, tracked (mph)")
axes[0].set_ylabel("Game top speed (mph)")
S.footer(fig, S.SOURCE + " Game top speed = max over 100 random plays (mean of 100 draws). "
              "Group levels differ by role.")
S.save(fig, "fig3_scouting_line")
