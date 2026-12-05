"""Figure 1 (hero) and the Writeup cover.

Figure 1, left: Jordan Addison's speed over time, measured twice.
- Combine: his two clean 40-yard-dash attempts (combine_tracking, entity PLAYER), speed from smoothed x, y exactly as
  in a02 (5-frame centred mean, 0.2 s central difference). Their peaks average to his Combine value c_val (22.7 mph).
- Games: his fastest play inside ONE fixed 100-play sample, the sample f01 draws first (draw 0): his REG plays from
  siga_game_plays sorted by (nfl_id, game_id, play_id), uniform numbers from numpy default_rng(2027) attached by row
  position over every player with >= 100 plays, lowest 100 ranks kept. Speed from the snap on, same kinematics.
  The script asserts that this play's peak equals f01's draw-0 value in final_game_draws, and that the 100-draw mean
  equals g_val (20.5 mph), the number the analysis uses. Both are labelled.
Figure 1, right: added-variable plot for all 57 receivers (as Figure 3), Addison highlighted; slope from
final_scouting.csv (WR +0.50 [0.27, 0.69]).
Cover: pooled added-variable plot (232 players, group dummies added to the controls, as f05's pooled line).
Display only: nothing here is written to disk except the images.
"""
import sys

import numpy as np
import polars as pl
import matplotlib.pyplot as plt

sys.path.insert(0, "scripts")
from f00_common import design, load  # noqa: E402
import v00_style as S  # noqa: E402

S.setup()
P = "data/parquet/"
HERO_ID = 55887
SEED, K = 2027, 100
KEYS = ["nfl_id", "game_id", "play_id"]
DT = 0.1
M = S.YDS_TO_MPH

sc = {r["group"]: r for r in pl.read_csv("docs/handoffs/final_scouting.csv")
      .filter(pl.col("line") == "top_speed").iter_rows(named=True)}
ts = load().filter(pl.col("quality") == "top_speed").drop_nulls(["x", "y", "combine_height", "combine_weight"])
hero = ts.filter(pl.col("nfl_id") == HERO_ID).row(0, named=True)
name = hero["display_name"]
c_val, g_val = hero["x"] * M, hero["y"] * M                       # 22.7 / 20.5 mph


def kin(df, keys):
    """Speed exactly as scripts/a02_features.py: 5-frame centred mean of x, y, then 0.2 s central difference."""
    sm = lambda c: pl.col(c).rolling_mean(5, center=True).over(keys)
    df = df.with_columns(sm("x").alias("xs"), sm("y").alias("ys"))
    cd = lambda c: ((pl.col(c).shift(-1) - pl.col(c).shift(1)) / (2 * DT)).over(keys)
    df = df.with_columns(cd("xs").alias("vx"), cd("ys").alias("vy"))
    return df.with_columns((pl.col("vx") ** 2 + pl.col("vy") ** 2).sqrt().alias("spd"))


# ---- Combine 40 traces (clean attempts only, as f01) ----
clean = pl.read_parquet(P + "clean_forty_attempts.parquet").filter(
    (pl.col("nfl_id") == HERO_ID) & ~pl.col("start_glitch")).select("event_id", "attempt")
ct = (pl.scan_parquet(P + "combine_tracking.parquet")
      .filter((pl.col("nfl_id") == HERO_ID) & (pl.col("entity_type") == "PLAYER"))
      .with_columns(pl.col("time").str.to_datetime().alias("t")).collect()
      .join(clean, on=["event_id", "attempt"]).sort("event_id", "t"))
ct = kin(ct, ["event_id"]).with_columns(
    ((pl.col("t") - pl.col("t").min().over("event_id")).dt.total_milliseconds() / 1000).alias("sec"))
combine_traces = [(a, g.sort("sec")) for (a,), g in ct.group_by(["attempt"], maintain_order=True)]
combine_traces.sort(key=lambda z: z[0])
peaks = [float(g["spd"].max()) for _, g in combine_traces]
assert len(peaks) == 2 and abs(np.mean(peaks) - hero["x"]) < 1e-6, (peaks, hero["x"])

# ---- the fixed 100-play sample (f01 draw 0) and its fastest play ----
gp = pl.read_parquet(P + "siga_game_plays.parquet").sort(KEYS)
gp = gp.with_columns(pl.when(pl.col("top_speed") <= 12.0).then(pl.col("top_speed")).alias("top_speed"))
nplays = gp.group_by("nfl_id").len()
gk = gp.join(nplays.filter(pl.col("len") >= K), on="nfl_id", how="semi").sort(KEYS)
rng = np.random.default_rng(SEED)
samp = (gk.with_columns(pl.Series("u", rng.random(gk.height)))
        .with_columns(pl.col("u").rank("ordinal").over("nfl_id").alias("rk"))
        .filter((pl.col("rk") <= K) & (pl.col("nfl_id") == HERO_ID)))
best = samp.sort("top_speed", descending=True, nulls_last=True).row(0, named=True)
draw0 = pl.read_parquet(P + "final_game_draws.parquet").filter(
    (pl.col("nfl_id") == HERO_ID) & (pl.col("quality") == "top_speed"))
assert abs(best["top_speed"] - draw0.filter(pl.col("draw") == 0)["value"][0]) < 1e-9
assert abs(draw0["value"].mean() - hero["y"]) < 1e-9 and draw0.height == 100
gt = (pl.scan_parquet(P + f"game_tracking_{best['season']}.parquet")
      .filter((pl.col("game_id") == best["game_id"]) & (pl.col("play_id") == best["play_id"])
              & (pl.col("nfl_id") == HERO_ID))
      .collect().unique(subset=["time"]).with_columns(pl.col("time").str.to_datetime().alias("t")).sort("t"))
gt = kin(gt, ["nfl_id"])
t_snap = gt.filter(pl.col("event") == "ball_snap")["t"].min()
gt = gt.filter(pl.col("t") >= t_snap).with_columns(
    ((pl.col("t") - t_snap).dt.total_milliseconds() / 1000).alias("sec"))
assert abs(gt["spd"].max() - best["top_speed"]) < 1e-9
play_peak = best["top_speed"] * M
print(f"{name}: Combine attempts {[round(p * M, 2) for p in peaks]} mph (mean {c_val:.2f}); "
      f"fastest sampled play {play_peak:.2f} mph (week {best['week']} {best['season']}); 100-draw value {g_val:.2f}")


def adjusted(d, extra=()):
    X = design(d, extra=extra)
    x, y = d["x"].to_numpy() * M, d["y"].to_numpy() * M
    bx, *_ = np.linalg.lstsq(X, x, rcond=None)
    by, *_ = np.linalg.lstsq(X, y, rcond=None)
    return x - X @ bx + x.mean(), y - X @ by + y.mean()


# ================= Figure 1 =================
fig = plt.figure(figsize=(13, 6.4))
S.title(fig, "Top speed, measured twice, carries from the Combine to Sundays",
        f"Left: {name}'s speed in his two Combine 40s and in his fastest play of a fixed 100-play sample. "
        "Right: all 57 receivers, adjusted for\nsize, draft class and pick. Faster at the Combine goes with "
        f"faster in games: +{sc['WR']['estimate']:.2f} mph per mph (95% CI {sc['WR']['lo']:.2f} to "
        f"{sc['WR']['hi']:.2f}).")

ax = fig.add_axes([0.055, 0.17, 0.5, 0.61])
for i, (att, g) in enumerate(combine_traces):
    ax.plot(g["sec"], g["spd"] * M, color=S.COMBINE, lw=2.4, alpha=1.0 if i == 0 else 0.55)
ax.plot(gt["sec"], gt["spd"] * M, color=S.GAMES, lw=2.6)
ax.axhline(c_val, color=S.COMBINE, lw=1, ls=(0, (4, 3)))
ax.axhline(g_val, color=S.GAMES, lw=1, ls=(0, (4, 3)))
xmax = max(gt["sec"].max(), 5.2) + 0.3
ax.text(xmax, c_val + 0.25, f"Combine top speed {c_val:.1f} mph (mean of his two 40s)", ha="right", va="bottom",
        fontsize=10, color=S.INK)
ax.text(xmax, g_val - 0.3, f"Game top speed {g_val:.1f} mph" + chr(10) + "(mean over 100 samples)", ha="right", va="top",
        fontsize=10, color=S.INK)
pk = gt.sort("spd", descending=True, nulls_last=True).row(0, named=True)
ax.plot([pk["sec"]], [pk["spd"] * M], "o", color=S.GAMES, ms=8, mec="white", mew=1.5, zorder=5)
ax.annotate(f"this play peaks at {play_peak:.1f} mph", (pk["sec"], pk["spd"] * M),
            xytext=(pk["sec"] + 0.3, 13.0), fontsize=9.5, color=S.INK2,
            arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.8))
g0 = combine_traces[0][1]
ax.text(0.15, 23.0, "Combine 40 (two attempts)", fontsize=11, fontweight="bold", color=S.INK, va="bottom")
ax.text(2.3, 6.2, f"NFL game play\n(week {best['week']}, {best['season']})", fontsize=11, fontweight="bold",
        color=S.INK, va="top")
ax.set_xlim(0, xmax)
ax.set_ylim(0, 25)
ax.set_xlabel("Seconds (Combine: from start of clip; game: from the snap)")
ax.set_ylabel("Speed (mph)")
ax.grid(axis="y")
ax.set_title(f"{name} (WR, 2023 pick 23)", pad=8)

wr = ts.filter(pl.col("combine_position") == "WR")
assert wr.height == sc["WR"]["n"] == 57
xa, ya = adjusted(wr)
b = np.polyfit(xa - xa.mean(), ya, 1)[0]
assert abs(b - sc["WR"]["estimate"]) < 1e-3
hi_ = wr["nfl_id"].to_list().index(HERO_ID)
print(f"{name} adjusted: Combine {xa[hi_]:.2f} mph, game {ya[hi_]:.2f} mph")
ax2 = fig.add_axes([0.66, 0.17, 0.32, 0.61])
r = sc["WR"]
xm, ym = xa.mean(), ya.mean()
xx = np.linspace(xa.min() - 0.1, xa.max() + 0.1, 50)
ax2.scatter(xa, ya, s=30, color=S.GAMES, alpha=0.5, lw=0)
ax2.fill_between(xx, ym + r["lo"] * (xx - xm), ym + r["hi"] * (xx - xm), color=S.GAMES, alpha=0.12, lw=0)
ax2.plot(xx, ym + b * (xx - xm), color=S.INK, lw=1.6)
ax2.plot([xa[hi_]], [ya[hi_]], "o", ms=11, color=S.GAMES, mec=S.INK, mew=1.6, zorder=5)
ax2.annotate(f"{name}\n(close to the line)", (xa[hi_], ya[hi_]), xytext=(xa[hi_] - 1.0, ya[hi_] + 0.9),
             fontsize=9.5, color=S.INK, arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.8))
ax2.text(0.02, 0.98, f"+{b:.2f} game mph per Combine mph\n(95% CI {r['lo']:.2f} to {r['hi']:.2f})",
         transform=ax2.transAxes, fontsize=9.5, color=S.INK2, va="top", ha="left")
ax2.set_xlabel("Combine top speed, adjusted (mph)")
ax2.set_ylabel("Game top speed, adjusted (mph)")
ax2.set_title("All 57 receivers", pad=8)
ax2.set_ylim(ya.min() - 0.15, ya.max() + 0.6)
ax2.grid(True)
S.footer(fig, S.SOURCE + f" Game play = his fastest in the first of the 100 fixed samples (seed {SEED}).\n"
              "Band = 95% CI. Compare peaks only: the Combine clip starts after the first step.")
S.save(fig, "fig1_hero")

# ================= Cover (1800 x 945) =================
pool = ts.filter(pl.col("combine_position").is_in(S.GROUPS))
dums = []
for gg in S.GROUPS[1:]:
    pool = pool.with_columns((pl.col("combine_position") == gg).cast(pl.Float64).alias(f"is_{gg}"))
    dums.append(f"is_{gg}")
assert pool.height == sc["POOLED"]["n"] == 232
xa, ya = adjusted(pool, extra=tuple(dums))
bp = np.polyfit(xa - xa.mean(), ya, 1)[0]
assert abs(bp - sc["POOLED"]["estimate"]) < 1e-3
fig = plt.figure(figsize=(12, 6.3))
fig.text(0.04, 0.93, "Combine top speed carries into games", fontsize=29, fontweight="bold", color=S.INK,
         va="top")
fig.text(0.04, 0.82, "+0.5 game mph per Combine mph, but the official 40 already knew it.",
         fontsize=17, color=S.INK2, va="top")
ax = fig.add_axes([0.06, 0.07, 0.9, 0.64])
xm, ym = xa.mean(), ya.mean()
xx = np.linspace(xa.min(), xa.max(), 50)
ax.scatter(xa, ya, s=40, color=S.GAMES, alpha=0.5, lw=0)
ax.plot(xx, ym + bp * (xx - xm), color=S.INK, lw=3)
ax.set_xticks([])
ax.set_yticks([])
ax.spines["left"].set_color(S.MUTED)
ax.spines["bottom"].set_color(S.MUTED)
ax.set_xlabel("Combine top speed (tracked)  →", fontsize=14, color=S.INK2, loc="right")
ax.set_ylabel("Game top speed  →", fontsize=14, color=S.INK2, loc="top")
ax.text(0.02, 0.95, f"{pool.height} players, four position groups\nadjusted for size, draft class and pick",
        transform=ax.transAxes, fontsize=12, color=S.INK2, va="top")
fig.savefig("figures/cover.png", dpi=150)
plt.close(fig)
print("saved figures/cover.png")
