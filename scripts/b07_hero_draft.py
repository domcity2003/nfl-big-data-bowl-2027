"""SIGNAL-B hero image draft (derived summaries only, no raw rows). Writes figures/draft_signal_b.png.
Run: .venv/Scripts/python.exe scripts/b07_hero_draft.py
Left: median engine curve per group, Combine 40 (solid) vs games (dashed), DL and WR.
Right: does each part of the curve transfer? partial r (size + draft controlled) with 95% CI, by group.
"""
import os
import numpy as np
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

P = "data/parquet/"
prof = pl.read_parquet(P + "sigb_profiles.parquet")
link = pl.read_parquet(P + "sigb_link.parquet").filter(pl.col("sample") == "all")
BLUE, ORANGE, INK, MUTED, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#fcfcfb"
os.makedirs("figures", exist_ok=True)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), facecolor=SURF, gridspec_kw={"width_ratios": [1.2, 1]})
for ax in (ax1, ax2):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED)

for grp, col in (("DL", BLUE), ("WR", ORANGE)):
    d = prof.filter((pl.col("combine_position") == grp)).drop_nulls(["c_a0", "g_a0"])
    ca0, cv0 = d["c_a0"].median(), d["c_v0"].median()
    ga0, gv0, gtop = d["g_a0"].median(), d["g_v0"].median(), d["g_vtop"].median()
    v = np.linspace(0, cv0, 50)
    ax1.plot(v, ca0 * (1 - v / cv0), color=col, lw=2)
    vg = np.linspace(0, gtop, 50)
    ax1.plot(vg, ga0 * (1 - vg / gv0), color=col, lw=2, ls="--")
    ax1.text(cv0 * 0.62, ca0 * (1 - 0.62) + 0.35, f"{grp}, Combine 40", color=INK, fontsize=9)
    ax1.text(gtop * 0.55, ga0 * (1 - gtop * 0.55 / gv0) - 0.9, f"{grp}, games", color=INK, fontsize=9)
ax1.set_xlabel("speed (yd/s)", color=INK)
ax1.set_ylabel("best acceleration at that speed (yd/s²)", color=INK)
ax1.set_title("The engine curve, measured twice (median player)", color=INK, loc="left", fontsize=11)
ax1.set_xlim(0, 12.5); ax1.set_ylim(0, 11)

groups = ["DB", "DL", "OL", "WR"]
for k, (pair, col, lab) in enumerate((("c_a0~g_a0", BLUE, "max acceleration (a0)"),
                                      ("c_smax~g_v0", ORANGE, "top speed"))):
    for i, g in enumerate(groups):
        r = link.filter((pl.col("group") == g) & (pl.col("pair") == pair)).row(0, named=True)
        y = i + (0.15 if k == 0 else -0.15)
        ax2.plot([r["ci_lo"], r["ci_hi"]], [y, y], color=col, lw=2)
        ax2.plot(r["r_partial"], y, "o", color=col, ms=8, mec=SURF, mew=2, label=lab if i == 0 else None)
ax2.axvline(0, color=MUTED, lw=1)
ax2.set_yticks(range(len(groups))); ax2.set_yticklabels(groups, color=INK)
ax2.set_xlim(-0.6, 1.0)
ax2.set_xlabel("Combine-to-game partial r (size + draft controlled), 95% CI", color=INK, labelpad=2)
ax2.set_title("Top speed carries over; acceleration does not", color=INK, loc="left", fontsize=11)
ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, labelcolor=INK)
fig.text(0.01, 0.01, "Draft, 2026-10-10. Rookies 2023-25, REG season, fixed 100-play game profiles. "
         "Data: NFL Big Data Bowl 2027 (CC BY-NC 4.0).", fontsize=8, color=MUTED)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig("figures/draft_signal_b.png", dpi=130, facecolor=SURF)
print("saved figures/draft_signal_b.png")
