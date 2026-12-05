"""SIGNAL-A draft hero image: the transfer map (derived numbers only).
Run: .venv/Scripts/python.exe scripts/a05_figure.py  -> figures/draft_signal_a.png
"""
import matplotlib.pyplot as plt
import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap

t = pl.read_csv("docs/handoffs/signal_a_table.csv")
tm = (pl.read_csv("docs/handoffs/signal_a_table_max.csv").filter(pl.col("quality") == "top_speed")
      .with_columns(pl.lit("top_speed_max").alias("quality")))
t = pl.concat([t, tm.select(t.columns)])
Q = ["top_speed_max", "top_speed", "accel", "accel_fly", "decel", "cut"]
QL = {"top_speed_max": "Top speed: Forty vs\ngame MAX (sensitivity)", "top_speed": "Top speed: Forty\nvs game p90","accel": "Acceleration\n(all drills)", "accel_fly": "Re-acceleration\nat speed > 4 yd/s",
      "decel": "Braking\n(position drills)", "cut": "Turning force\n(position drills)"}
G = ["DL", "OL", "WR", "DB", "TE"]
OFF = {"top_speed_max": "forty", "top_speed": "forty", "accel": "10-yd split", "accel_fly": "forty", "decel": "shuttle", "cut": "3-cone"}

cmap = LinearSegmentedColormap.from_list("div", ["#e34948", "#f0efec", "#2a78d6"])
fig, ax = plt.subplots(figsize=(10, 7.6), dpi=150)
fig.patch.set_facecolor("#fcfcfb"); ax.set_facecolor("#fcfcfb")
for i, q in enumerate(Q):
    for j, g in enumerate(G):
        row = t.filter((pl.col("group") == g) & (pl.col("quality") == q))
        if row.height == 0:
            continue
        r = row.to_dicts()[0]
        val = r["r_sp"]
        col = cmap((np.clip(val, -0.6, 0.6) + 0.6) / 1.2)
        sig = r["r_sp_lo"] > 0 or r["r_sp_hi"] < 0
        te = g == "TE"
        rect = plt.Rectangle((j + 0.04, i + 0.04), 0.92, 0.92, facecolor=col, alpha=0.35 if te else 1.0,
                             edgecolor="#1a1a19" if sig and not te else "none", linewidth=2.2)
        ax.add_patch(rect)
        ink = "#1a1a19" if (abs(val) < 0.45 or te) else "#ffffff"
        ax.text(j + 0.5, i + 0.36, f"{val:+.2f}", ha="center", va="center", fontsize=14, weight="bold", color=ink)
        ax.text(j + 0.5, i + 0.58, f"[{r['r_sp_lo']:+.2f}, {r['r_sp_hi']:+.2f}]  n={r['n']}", ha="center", va="center",
                fontsize=7.5, color=ink)
        if not te:
            ho = {"yes": "2025 holdout: replicates", "direction": "2025 holdout: same sign", "no": "2025 holdout: flips",
                  "n/a": ""}[r["holdout"]]
            bo = f"adds to {OFF[q] if r['official'] != 'forty' else 'forty'}+NGS" if r["beats_official"] == "yes" else ""
            ax.text(j + 0.5, i + 0.76, ho, ha="center", va="center", fontsize=6.8, color=ink)
            if bo:
                ax.text(j + 0.5, i + 0.89, bo, ha="center", va="center", fontsize=6.8, color=ink, weight="bold")
ax.set_xlim(0, len(G)); ax.set_ylim(len(Q), 0)
ax.set_xticks(np.arange(len(G)) + 0.5, ["DL", "OL", "WR", "DB", "TE\n(annotation, n~20)"], fontsize=11)
ax.set_yticks(np.arange(len(Q)) + 0.5, [QL[q] for q in Q], fontsize=9.5)
ax.tick_params(length=0); ax.xaxis.tick_top()
for s in ax.spines.values():
    s.set_visible(False)
fig.suptitle("Which Combine movement shows up again in the same rookie's games?", x=0.02, ha="left", fontsize=14,
             weight="bold", y=0.995)
fig.text(0.02, 0.935, "Correlation of the Combine tracking quality with the same quality in regular-season game tracking (fixed 100 random plays per player),\n"
         "holding height, weight, draft class and draft pick fixed. Blue = carries over. Black outline = 95% CI excludes 0\n"
         "(bootstrap by player). 20 tests pre-specified (rows 2-6); draft figure, 2026-10-10.", fontsize=8.5, color="#55554f", va="top")
plt.subplots_adjust(left=0.17, right=0.99, top=0.81, bottom=0.03)
fig.savefig("figures/draft_signal_a.png", facecolor=fig.get_facecolor())
print("saved figures/draft_signal_a.png")
