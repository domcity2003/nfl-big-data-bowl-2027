"""Figure 5: tracked Combine top speed vs the official forty, same players.

Source: docs/handoffs/final_transfer_grid.csv, top_speed rows (official == forty):
- left: r_trk_same (tracked) and -r_off_same with CI -r_off_hi..-r_off_lo (forty, sign flipped so that
  "faster" is positive for both); tracked CI = r_lo..r_hi (same players: n_off == n for top speed).
- right: r_add [r_add_lo, r_add_hi] = what tracked top speed adds beyond forty + NGS scores + controls,
  with q_bh_add (BH over the 24 add-beyond tests).
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
g = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_transfer_grid.csv")
     .filter(pl.col("primary") & (pl.col("quality") == "top_speed")).iter_rows(named=True)}
for r in g.values():
    assert r["official"] == "forty" and r["n_off"] == r["n"]
assert [k for k, r in g.items() if r["beyond_official"] == "adds"] == ["OL"]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw=dict(width_ratios=[1.15, 1]))
fig.subplots_adjust(left=0.14, right=0.97, top=0.72, bottom=0.14, wspace=0.12)
S.title(fig, "For top speed the sensors mostly repeat the stopwatch; offensive line is the one nominal gain",
        "Left: how well each Combine number tracks game top speed (partial r, 95% CI; forty sign-flipped so faster "
        "is positive).\nRight: what tracked top speed adds once the forty, NGS scores, size, class and pick are "
        "already in the model.")
ys = range(len(S.GROUPS))
for i, grp in enumerate(S.GROUPS):
    r = g[grp]
    yt, yf = i - 0.15, i + 0.15
    a1.plot([r["r_lo"], r["r_hi"]], [yt, yt], color=S.COMBINE, lw=2)
    a1.plot([r["r_partial"]], [yt], "o", color=S.COMBINE, ms=9, mec="white", mew=1.5)
    a1.plot([-r["r_off_hi"], -r["r_off_lo"]], [yf, yf], color=S.FORTY, lw=2)
    a1.plot([-r["r_off_same"]], [yf], "s", color=S.FORTY, ms=8, mec="white", mew=1.5)
    if i == 0:
        a1.text(r["r_hi"] + 0.03, yt, f"tracked top speed {r['r_partial']:+.2f}", va="center", fontsize=9.5, color=S.INK)
        a1.text(-r["r_off_lo"] + 0.03, yf, f"official forty {-r['r_off_same']:+.2f}", va="center", fontsize=9.5, color=S.INK)
    else:
        a1.text(r["r_hi"] + 0.03, yt, f"{r['r_partial']:+.2f}", va="center", fontsize=9, color=S.INK2)
        a1.text(-r["r_off_lo"] + 0.03, yf, f"{-r['r_off_same']:+.2f}", va="center", fontsize=9, color=S.INK2)
    adds = r["beyond_official"] == "adds"          # f02: bootstrap CI of the add-beyond r excludes 0
    add_col = S.BLUE_DARK if adds else S.MUTED
    a2.plot([r["r_add_lo"], r["r_add_hi"]], [i, i], color=add_col, lw=2.2)
    a2.plot([r["r_add"]], [i], "o", color=add_col, ms=9, mec="white", mew=1.5)
    a2.text(0.98, i, f"{r['r_add']:+.2f}  (q {r['q_bh_add']:.2f})", transform=a2.get_yaxis_transform(),
            ha="right", va="center", fontsize=9.5, color=S.INK if adds else S.INK2,
            fontweight="bold" if adds else "normal")
for a in (a1, a2):
    a.axvline(0, color=S.MUTED, lw=0.8)
    a.set_ylim(len(S.GROUPS) - 0.5, -0.6)
    a.grid(axis="x")
    a.tick_params(axis="y", length=0)
a1.set_yticks(list(ys))
a1.set_yticklabels([S.GROUP_NAME[x] for x in S.GROUPS], fontsize=11)
a1.set_xlim(-0.2, 1.0)
a1.set_xlabel("partial r with game top speed")
a1.set_title("Tracked vs forty, same players", fontsize=11.5)
a2.set_yticks([])
a2.spines["left"].set_visible(False)
a2.set_xlim(-0.35, 0.95)
a2.set_xlabel("partial r beyond the forty")
a2.set_title("Added beyond the forty", fontsize=11.5)
S.footer(fig, S.SOURCE + " q = BH-adjusted over 24 add-beyond tests; the OL gain is nominal (CI lower bound 0.00), not "
              "multiple-test significant.")
S.save(fig, "fig5_tracking_vs_forty")
