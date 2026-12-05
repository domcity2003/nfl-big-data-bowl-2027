"""Figure 4: robustness of the top-speed transfer, one panel per position group.

Sources (all top_speed rows)
- docs/handoffs/final_transfer_grid.csv: primary partial r and 95% CI.
- docs/handoffs/final_robustness.csv: leave-one-class-out min/max, floor 200, no pick, role control,
  p90, 2025-class-only, and the class-stratified shuffled-player null band (shuffle_null_lo/hi).
- docs/handoffs/final_placebo_matrix.csv: placebo = Combine top speed vs game braking.
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
grid = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_transfer_grid.csv")
        .filter(pl.col("primary") & (pl.col("quality") == "top_speed")).iter_rows(named=True)}
rob = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_robustness.csv")
       .filter(pl.col("quality") == "top_speed").iter_rows(named=True)}
plc = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_placebo_matrix.csv")
       .filter((pl.col("combine_quality") == "top_speed") & (pl.col("game_quality") == "decel")).iter_rows(named=True)}


def rows(g):
    G, R, Q = grid[g], rob[g], plc[g]
    return [  # label, r, lo, hi, kind, note
        ("Primary", G["r_partial"], G["r_lo"], G["r_hi"], "main", f"n {G['n']}"),
        ("Leave one class out (range)", None, R["loco_min"], R["loco_max"], "range", "3 fits"),
        ("200-play floor", R["r_floor200"], R["lo_floor200"], R["hi_floor200"], "check", f"n {R['n_floor200']}"),
        ("Without draft pick", R["r_nopick"], R["lo_nopick"], R["hi_nopick"], "check", ""),
        ("Role-share control", R["r_role"], R["lo_role"], R["hi_role"], "check", ""),
        ("p90 instead of max", R["r_p90"], R["lo_p90"], R["hi_p90"], "check", ""),
        ("Placebo: top speed vs braking", Q["r"], Q["lo"], Q["hi"], "placebo", ""),
    ]


labels = [r[0] for r in rows("DL")]
fig, axs = plt.subplots(2, 2, figsize=(12, 8.6), sharey=True)
axes = axs.ravel()
fig.subplots_adjust(left=0.22, right=0.98, top=0.82, bottom=0.095, wspace=0.08, hspace=0.32)
S.title(fig, "Top-speed transfer holds across exposure and control checks",
        "Partial r between Combine and game top speed (95% CI) under each check. Gray band = shuffled-player null.\n"
        "p90 = the 90th percentile of play maxima (untested reading: it depends on how often a player's job asks for full speed).",
        y=0.975)
for ax, g in zip(axes, S.GROUPS):
    R = rob[g]
    n = len(labels)
    ax.axvspan(R["shuffle_null_lo"], R["shuffle_null_hi"], color=S.NEUTRAL, lw=0, zorder=0)
    ax.axvline(0, color=S.MUTED, lw=0.8)
    for i, (lab, r, lo, hi, kind, note) in enumerate(rows(g)):
        y = i
        if kind == "range":
            ax.plot([lo, hi], [y, y], color=S.COMBINE, lw=6, solid_capstyle="round", alpha=0.85)
        else:
            col = S.MUTED if kind == "placebo" else (S.BLUE_DARK if kind == "main" else S.COMBINE)
            ax.plot([lo, hi], [y, y], color=col, lw=2.2, solid_capstyle="round")
            ax.plot([r], [y], "o", color=col, ms=9 if kind == "main" else 7, mec="white", mew=1.5, zorder=4)
        if kind == "main":
            ax.text(0.98, y, note, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=10, color=S.INK2)
    ax.axhline(0.5, color=S.GRID, lw=1)
    ax.axhline(n - 1.5, color=S.GRID, lw=1)
    ax.set_xlim(-0.6, 1.0)
    ax.set_ylim(n - 0.5, -0.6)
    ax.set_xticks([-0.5, 0, 0.5])
    ax.set_title(f"{S.GROUP_NAME[g]}", fontsize=12.5)
    ax.text(R["shuffle_null_lo"] + 0.02, -0.45, "null", fontsize=9, color=S.MUTED, va="center")
    ax.tick_params(axis="y", length=0)
for ax in axes[2:]:
    ax.set_xlabel("partial r")
for ax in (axes[0], axes[2]):
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=11.5)
    ax.get_yticklabels()[0].set_fontweight("bold")
S.footer(fig, S.SOURCE + " Controls: height, weight, draft class, pick.")
S.save(fig, "fig4_robustness")
