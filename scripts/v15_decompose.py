"""Figure 5 (v3.2): where repeatable game speed comes from (Addendum G1 and Deviation G-1).

Shares of the season-to-season covariance of equal-snap speed, per group, as the mean of four, and weighted by how much
each group repeats: seen by the official 40 + height + weight, added by the Combine sensor's top speed, seen only in
games. Source: docs/handoffs/final_decompose.csv. The three shares sum to 1 per row (exact OLS identity); group shares
are not bounded by 0 and 1.
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
dc = pl.read_csv("docs/handoffs/final_decompose.csv")
PARTS = [("share seen by 40 + size", "seen by the 40 and size", S.FORTY),
         ("share added by sensor", "added by the Combine sensor", S.COMBINE),
         ("share game-only", "seen only in games", S.GAMES)]


def val(stat, group):
    if group == "WEIGHTED":
        return dc.filter((pl.col("stat") == f"G1w {stat} (covariance-weighted)")).row(0, named=True)
    return dc.filter((pl.col("stat") == f"G1 {stat}") & (pl.col("group") == group)).row(0, named=True)


rows = S.GROUPS + ["MEAN4", "WEIGHTED"]
YPOS = [0, 1, 2, 3, 4.35, 5.35]
fig, ax = plt.subplots(figsize=(12, 6.8))
fig.subplots_adjust(left=0.2, right=0.97, top=0.62, bottom=0.2)
S.title(fig, "Where repeatable game speed is observed",
        "Where a player's equal-snap speed comes from, as a share of what repeats from his first to his second season "
        "(113 players).")
for k, (stat, lab, col) in enumerate(PARTS):
    m, w = val(stat, "MEAN4"), val(stat, "WEIGHTED")
    fig.text(0.2, 0.8 - k * 0.045, f"■ {lab}: {m['est']:.0%} mean of four (95% CI {m['lo']:.0%} to {m['hi']:.0%}); "
             f"{w['est']:.0%} weighted", color=col, fontsize=10.5)
for g, y in zip(rows, YPOS):
    left = 0.0
    big = g in ("MEAN4", "WEIGHTED")
    for stat, lab, col in PARTS:
        v = val(stat, g)["est"]
        ax.barh(y, v, left=left, color=col, height=0.62 if big else 0.5, edgecolor="white", lw=1)
        if v >= 0.06:
            ax.text(left + v / 2, y, f"{v:.0%}", ha="center", va="center", fontsize=10.5 if big else 9.5,
                    color="white", fontweight="bold" if big else "normal")
        left += v
ax.set_yticks(YPOS)
ax.set_yticklabels([S.GROUP_NAME[g] for g in S.GROUPS] + ["Mean of four", "Weighted by repeat"], fontsize=10.5)
ax.set_ylim(5.9, -0.5)
ax.set_xlim(0, 1)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.set_xlabel("share of season-to-season covariance in equal-snap speed")
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)
S.footer(fig, S.SOURCE + " Exact split within group: cov(season 1, season 2) = cov of fitted parts\n"
              "+ cov of residuals, same regressors both seasons. One player without a sensor top speed dropped. Group shares "
              "are not bounded\nby 0 and 100% (OL and WR bootstrap draws often fall outside), so only the pooled rows carry "
              "intervals. 2,000 bootstraps.")
S.save(fig, "fig_v3_decompose")
