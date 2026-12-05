"""Figure 4 (v2.2): the sensor against the stopwatch on top speed. Stacked for readability at Kaggle embed width.

Top: same players, partial r of tracked Combine top speed and of the official forty (sign flipped) with game top
speed; source docs/handoffs/final_transfer_grid.csv (top_speed rows, as v05).
Bottom left: the stopwatch-tie test (pre-registration Addendum A1): share of tie pairs (same group + class, forties
within 0.02 s) where the higher tracked top speed picked the faster game player, 95% player-bootstrap CI;
source docs/handoffs/final_tiebreak.csv (spec == primary).
Bottom right: held-out prediction (A2): leave-one-player-out MAE of B0 (forty + size + class) minus B1 (B0 + sensor),
mph, 95% player-bootstrap CI; source docs/handoffs/final_heldout.csv.
"""
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
g = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_transfer_grid.csv")
     .filter(pl.col("primary") & (pl.col("quality") == "top_speed")).iter_rows(named=True)}
tb = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_tiebreak.csv")
      .filter(pl.col("spec") == "primary").iter_rows(named=True)}
ho = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_heldout.csv").iter_rows(named=True)}
assert tb["POOLED"]["lo"] < 0.5 < tb["POOLED"]["hi"] and ho["POOLED"]["lo"] < 0 < ho["POOLED"]["hi"]

fig = plt.figure(figsize=(11, 9.8))
gs = fig.add_gridspec(2, 2, left=0.15, right=0.97, top=0.79, bottom=0.14, hspace=0.45, wspace=0.1,
                      width_ratios=[1.2, 1])
a1 = fig.add_subplot(gs[0, :])
a2 = fig.add_subplot(gs[1, 0])
a3 = fig.add_subplot(gs[1, 1])
S.title(fig, "No clear predictive gain from adding sensor top speed",
        "Top: how closely each number tracks game top speed, same players (partial r, 95% CI; forty sign-flipped).\n"
        "Bottom left: pairs whose official forties tie (within 0.02 s): how often the sensor's faster player was\n"
        "faster in games. Bottom right: held-out error saved by adding the sensor to forty, size and class.",
        y=0.985)
for i, grp in enumerate(S.GROUPS):
    r = g[grp]
    yt, yf = i - 0.16, i + 0.16
    a1.plot([r["r_lo"], r["r_hi"]], [yt, yt], color=S.COMBINE, lw=2.4)
    a1.plot([r["r_partial"]], [yt], "o", color=S.COMBINE, ms=10, mec="white", mew=1.5)
    a1.plot([-r["r_off_hi"], -r["r_off_lo"]], [yf, yf], color=S.FORTY, lw=2.4)
    a1.plot([-r["r_off_same"]], [yf], "s", color=S.FORTY, ms=9, mec="white", mew=1.5)
    lab_t = f"sensor {r['r_partial']:+.2f}" if i == 0 else f"{r['r_partial']:+.2f}"
    lab_f = f"forty {-r['r_off_same']:+.2f}" if i == 0 else f"{-r['r_off_same']:+.2f}"
    a1.text(r["r_hi"] + 0.02, yt, lab_t, va="center", fontsize=12, color=S.INK if i == 0 else S.INK2)
    a1.text(-r["r_off_lo"] + 0.02, yf, lab_f, va="center", fontsize=12, color=S.INK if i == 0 else S.INK2)
rows = S.GROUPS + ["POOLED"]
for i, grp in enumerate(rows):
    pooled = grp == "POOLED"
    col = S.COMBINE if pooled else S.BLUE_MID
    r = tb[grp]
    a2.plot([r["lo"] * 100, r["hi"] * 100], [i, i], color=col, lw=3 if pooled else 2.2)
    a2.plot([r["share"] * 100], [i], "o", color=col, ms=11 if pooled else 9, mec="white", mew=1.5)
    a2.text(r["hi"] * 100 + 1.5, i, f"{r['share'] * 100:.0f}%", va="center",
            fontsize=12, color=S.INK if pooled else S.INK2, fontweight="bold" if pooled else "normal")
    h = ho[grp]
    a3.plot([h["lo"], h["hi"]], [i, i], color=col, lw=3 if pooled else 2.2)
    a3.plot([h["diff"]], [i], "o", color=col, ms=11 if pooled else 9, mec="white", mew=1.5)
    a3.text(h["hi"] + 0.005, i, f"{h['diff']:+.2f}", va="center", fontsize=12,
            color=S.INK if pooled else S.INK2, fontweight="bold" if pooled else "normal")
a2.axvline(50, color=S.FORTY, lw=1.2, ls=(0, (4, 3)))
a2.text(51, -0.6, "coin flip", ha="left", va="center", fontsize=11, color=S.INK2)
a3.axvline(0, color=S.FORTY, lw=1.2, ls=(0, (4, 3)))
a3.text(0.003, -0.6, "no gain", ha="left", va="center", fontsize=11, color=S.INK2)
for a in (a1, a2, a3):
    a.grid(axis="x")
    a.tick_params(axis="both", length=0, labelsize=12)
a1.axvline(0, color=S.MUTED, lw=0.8)
a1.set_ylim(len(S.GROUPS) - 0.5, -0.6)
a1.set_yticks(range(len(S.GROUPS)))
a1.set_yticklabels([S.GROUP_NAME[x] for x in S.GROUPS], fontsize=13)
a1.set_xlim(-0.1, 0.9)
a1.set_xlabel("partial r with game top speed", fontsize=12)
a1.set_title("Sensor vs forty", fontsize=13.5)
for a in (a2, a3):
    a.set_ylim(len(rows) - 0.4, -0.9)
a2.set_yticks(range(len(rows)))
a2.set_yticklabels(["DL", "OL", "WR", "DB", "All four"], fontsize=13)
a3.set_yticks(range(len(rows)))
a3.set_yticklabels([])
a2.set_xlim(20, 92)
a2.set_xlabel("% of stopwatch ties called right", fontsize=12)
a2.set_title("Breaking stopwatch ties", fontsize=13.5)
a3.set_xlim(-0.07, 0.12)
a3.set_xlabel("held-out error saved (mph)", fontsize=12)
a3.set_title("Held-out prediction", fontsize=13.5)
p = ho["POOLED"]
S.footer(fig, S.SOURCE + "\n95% CIs from 2,000 player bootstraps; no draft pick in the bottom panels. The tie test could "
              "detect\na hit rate of about 65% or more. Held-out error (leave one player out): "
              f"{p['mae_b0']:.2f} mph without the sensor, {p['mae_b1']:.2f} with it.")
S.save(fig, "fig8_stopwatch")
