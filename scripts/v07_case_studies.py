"""Figure 6 in the writeup (file name fig7_case_studies kept): when the sensors and the stopwatch disagree, which one do games side with?

Sources
- data/parquet/final_case_pool.parquet (f05): 232 top-speed players with
  z_track_vs_forty = tracked Combine top speed beyond what the forty implies (after class), in SD;
  z_game_vs_forty  = game top speed beyond forty + size + class + pick, in SD.
- docs/handoffs/final_case_studies.csv: the three pre-ruled case studies (currently Bond, Young, Bishop; names are read from the CSV).
- Counter-case: Will Anderson (first in analysis.md's counter-case list, games sided with the forty).
Only derived values are plotted (z-scores and the per-player summaries quoted in analysis.md section 8).
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
import v00_style as S

S.setup()
pool = pl.read_parquet("data/parquet/final_case_pool.parquet")
cases = pl.read_csv("docs/handoffs/final_case_studies.csv")
COUNTER = "Will Anderson"
x = pool["z_track_vs_forty"].to_numpy()
y = pool["z_game_vs_forty"].to_numpy()
dis = np.abs(x) > 1
agree = dis & (np.sign(x) == np.sign(y))
n_dis, n_agree = int(dis.sum()), int(agree.sum())
assert (n_dis, n_agree) == (int(cases["pool_disagree_n"][0]), int(cases["pool_games_sided_tracking"][0]))

fig = plt.figure(figsize=(13, 6.6))
S.title(fig, f"When sensors and stopwatch disagree, games side with the sensors {n_agree} times in {n_dis}",
        "Each dot is a player. Across: how much faster (or slower) his tracked Combine top speed was than his forty "
        "implies.\nUp: how much faster his game top speed was than the forty and his draft profile predict. "
        "Shaded = the two Combine numbers agree (within 1 SD).")
ax = fig.add_axes([0.06, 0.13, 0.5, 0.65])
ax.axvspan(-1, 1, color=S.NEUTRAL, lw=0, zorder=0)
ax.axhline(0, color=S.MUTED, lw=0.8)
ax.axvline(0, color=S.MUTED, lw=0.8)
ax.scatter(x[~dis], y[~dis], s=16, color=S.MUTED, alpha=0.45, lw=0)
ax.scatter(x[agree], y[agree], s=34, color=S.COMBINE, lw=0, alpha=0.85)
ax.scatter(x[dis & ~agree], y[dis & ~agree], s=34, facecolor="white", edgecolor=S.FORTY, lw=1.3)
ax.set_xlim(-4.2, 4.2)
ax.set_ylim(-3.4, 3.4)
ax.set_xlabel("Tracked Combine top speed vs what the forty implies (SD)")
ax.set_ylabel("Game top speed vs what the forty predicts (SD)")
ax.grid(True)
ax.text(2.4, -3.2, "filled: games sided\nwith tracking", fontsize=9, color=S.INK2, ha="center", va="bottom")
ax.text(-2.4, 3.25, "hollow: games sided\nwith the forty", fontsize=9, color=S.INK2, ha="center", va="top")

names = list(cases["display_name"]) + [COUNTER]
assert names == ["Isaiah Bond", "Byron Young", "Cole Bishop", COUNTER], names
an = pool.filter(pl.col("display_name") == COUNTER).row(0, named=True)   # values reported to analysis.md section 8
assert (an["combine_position"], an["draft_class"], an["draft_overall_pick"], an["n_plays"]) == ("DL", 2023, 3, 1786), an
assert abs(an["forty"] - 4.60) < 1e-9 and round(an["combine_top_mph"], 1) == 21.3 and round(an["game_top_mph"], 1) == 17.2, an
print(f"{COUNTER}: forty {an['forty']:.2f} s, tracked {an['combine_top_mph']:.2f} mph, game {an['game_top_mph']:.2f} mph, "
      f"{an['n_plays']} plays, z_track {an['z_track_vs_forty']:+.2f}, z_game {an['z_game_vs_forty']:+.2f}")
offs = {"Isaiah Bond": (-0.3, 0.55), "Byron Young": (-1.6, 0.55), "Cole Bishop": (-1.9, -0.9),
        COUNTER: (-1.7, 0.8)}
for nm in names:
    r = pool.filter(pl.col("display_name") == nm).row(0, named=True)
    ax.plot(r["z_track_vs_forty"], r["z_game_vs_forty"], "o", ms=11, mfc="none", mec=S.INK, mew=1.6, zorder=5)
    dx, dy = offs[nm]
    ax.annotate(nm, (r["z_track_vs_forty"], r["z_game_vs_forty"]),
                xytext=(r["z_track_vs_forty"] + dx, r["z_game_vs_forty"] + dy), fontsize=10, color=S.INK,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.8))

# right: the four players in numbers
tx = fig.add_axes([0.6, 0.13, 0.39, 0.65])
tx.axis("off")
tx.set_xlim(0, 1)
tx.set_ylim(5.35, -0.3)
cols = [(0.0, "Player"), (0.5, "Forty"), (0.66, "Combine\ntop speed"), (0.85, "Game\ntop speed")]
for cx, lab in cols:
    tx.text(cx, 0, lab, fontsize=10.5, fontweight="bold", va="center")
rows = []
for nm in names:
    r = pool.filter(pl.col("display_name") == nm).row(0, named=True)
    pick = "undrafted" if r["draft_overall_pick"] is None else f"pick {r['draft_overall_pick']}"
    rows.append((nm, f"{r['combine_position']}, {r['draft_class']}, {pick}", r["forty"], r["combine_top_mph"],
                 r["game_top_mph"], r["n_plays"]))
for i, (nm, sub, forty, cmph, gmph, nplays) in enumerate(rows, start=1):
    yy = i * 0.95 + 0.1
    tag = "counter-case" if nm == COUNTER else ""
    tx.text(0.0, yy - 0.15, nm, fontsize=11, fontweight="bold", va="center")
    tx.text(0.0, yy + 0.2, f"{sub}; {nplays:,} plays" + (f"  ({tag})" if tag else ""), fontsize=9, color=S.INK2,
            va="center")
    tx.text(0.5, yy, f"{forty:.2f} s", fontsize=10.5, va="center")
    tx.text(0.66, yy, f"{cmph:.1f} mph", fontsize=10.5, va="center")
    tx.text(0.85, yy, f"{gmph:.1f} mph", fontsize=10.5, va="center")
    tx.plot([0, 1], [yy + 0.47, yy + 0.47], color=S.GRID, lw=0.8)
tx.text(0.0, 5.3, "Anderson's tracked top speed looked slow for his forty; his games did not.\n"
        "The forty can be right when the sensors disagree. " f"{n_agree} of {n_dis} restates the\ntop-speed result; it is not "
        "new evidence.", fontsize=9.5, color=S.INK2, va="bottom", style="italic")
S.footer(fig, S.SOURCE + " Game top speed = max over 100 random plays (mean of 100 draws). "
              "\nPlayers chosen by a fixed rule (largest agreeing disagreement per group, at least 200 plays).")
S.save(fig, "fig7_case_studies")
