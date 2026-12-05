"""Figure 1 (v3 hero) and the Writeup cover: two 2024 safeties whose game speed disagrees with their 40.

Kamren Kinchens (official 40 4.65 s) and Cole Bishop (4.45 s): same draft class, both lined up mostly at HIGH_SAFETY.
The pair was chosen by hand from the f10 table as a same-class, same-role contrast; it illustrates, it is not a test.
Left: for each player, the rookie-season play whose peak speed is closest to his rookie equal-snap speed among plays
whose path stays in bounds (ties: first by game_id, play_id), drawn on the field from the snap on (same smoothing as a02). Peak speed is printed outside the field. It shows what
that number looks like on the field. The script asserts that the play's peak equals its siga_game_plays top_speed.
Below: equal-snap speed (exact expected max of 100 plays, f09) in both seasons against the 40-plus-size expectation
(fix - residual, f10 residuals fitted within group and season).
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
import v00_style as S

S.setup()
P = "data/parquet/"
M = S.YDS_TO_MPH
DT = 0.1
IDS = {"Kamren Kinchens": 57220, "Cole Bishop": 57181}
ft = pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv").join(
    pl.read_csv("docs/handoffs/final_sensor_checks_players.csv").select("nfl_id", "c_mph"), on="nfl_id")
CMAP = LinearSegmentedColormap.from_list("spd", ["#ead9d0", "#b65a35", "#6e351e"])
NORM = Normalize(4, 20)


def kin_play(df):
    sm = lambda c: pl.col(c).rolling_mean(5, center=True)
    df = df.with_columns(sm("x").alias("xs"), sm("y").alias("ys"))
    cd = lambda c: (pl.col(c).shift(-1) - pl.col(c).shift(1)) / (2 * DT)
    df = df.with_columns(cd("xs").alias("vx"), cd("ys").alias("vy"))
    return df.with_columns((pl.col("vx") ** 2 + pl.col("vy") ** 2).sqrt().alias("spd"))


def play_at(nid, season, target_mph):
    gp = (pl.read_parquet(P + "siga_game_plays.parquet")
          .filter((pl.col("nfl_id") == nid) & (pl.col("season") == season) & pl.col("top_speed").is_not_null()
                  & (pl.col("top_speed") <= 12.0))
          .with_columns((pl.col("top_speed") * M - target_mph).abs().alias("gap")))
    # closest peak first; keep the first such play whose whole path stays on the field (in bounds)
    for best in gp.sort("gap", "game_id", "play_id").head(25).iter_rows(named=True):
        gt = (pl.scan_parquet(P + f"game_tracking_{season}.parquet")
              .filter((pl.col("game_id") == best["game_id"]) & (pl.col("play_id") == best["play_id"])
                      & (pl.col("nfl_id") == nid)).collect().unique(subset=["time"])
              .with_columns(pl.col("time").str.to_datetime().alias("t")).sort("t"))
        gt = kin_play(gt)
        t0 = gt.filter(pl.col("event") == "ball_snap")["t"].min()
        gt = gt.filter(pl.col("t") >= t0)
        assert abs(gt["spd"].max() - best["top_speed"]) < 1e-9, (gt["spd"].max(), best["top_speed"])
        if gt["y"].min() >= 0 and gt["y"].max() <= 53.3 and gt["x"].min() >= 0 and gt["x"].max() <= 120:
            return gt.drop_nulls("spd"), best
    raise AssertionError("no in-bounds play near the target")


def draw_field(ax):
    ax.add_patch(plt.Rectangle((0, 0), 120, 53.3, fc="#f6f6f3", ec=S.MUTED, lw=0.8, zorder=0))
    ax.add_patch(plt.Rectangle((0, 0), 10, 53.3, fc="#eeeee9", ec="none", zorder=0.5))
    ax.add_patch(plt.Rectangle((110, 0), 10, 53.3, fc="#eeeee9", ec="none", zorder=0.5))
    for x in range(10, 111, 5):
        ax.plot([x, x], [0, 53.3], color="white" if x % 10 else "#cfd8c8", lw=1.6 if x in (10, 110) else 1, zorder=1)
    for x in range(20, 101, 10):
        n = x - 10 if x <= 60 else 110 - x
        ax.text(x, 5, str(n), ha="center", va="center", fontsize=8, color="#9aa792", clip_on=True)
        ax.text(x, 48.3, str(n), ha="center", va="center", fontsize=8, color="#9aa792", rotation=180, clip_on=True)
    for x in range(11, 110):
        for yy in (23.36, 29.96):
            ax.plot([x, x], [yy - 0.4, yy + 0.4], color="#cfd8c8", lw=0.6, zorder=1)
    ax.set_xlim(-1, 121)
    ax.set_ylim(-1, 59)
    ax.set_aspect("equal")
    ax.axis("off")


def draw_path(ax, gt, lw):
    x, y, v = gt["x"].to_numpy(), gt["y"].to_numpy(), gt["spd"].to_numpy() * M
    seg = np.stack([np.c_[x[:-1], y[:-1]], np.c_[x[1:], y[1:]]], axis=1)
    lc = LineCollection(seg, colors=S.GAMES, lw=lw, capstyle="round", zorder=3)
    lc.set_clip_on(False)
    ax.add_collection(lc)
    return x, y, v


fig = plt.figure(figsize=(12, 8.8))
S.title(fig, "Two safeties, different answers from the 40",
        "2024 rookies. One selected play per player; seasonal comparisons below.")
rows = []
for i, (name, nid) in enumerate(IDS.items()):
    r = ft.filter(pl.col("nfl_id") == nid).row(0, named=True)
    gt, best = play_at(nid, 2024, r["fix1"])
    panel_x = 0.04 + i * 0.49
    ax = fig.add_axes([panel_x, 0.51, 0.43, 0.27])
    draw_field(ax)
    x, y, v = draw_path(ax, gt, 4.5)
    ax.plot(x[0], y[0], "o", ms=7, mfc="white", mec=S.INK, mew=1.4, zorder=4)
    k = int(np.argmax(v))
    ax.plot(x[k], y[k], "o", ms=9, color="#7a2a0c", mec="white", mew=1.4, zorder=5)
    fig.text(panel_x, 0.84, name, fontsize=13, fontweight="bold", color=S.INK)
    fig.text(panel_x, 0.805, f"40: {r['forty']:.2f} s   |   sensor: {r['c_mph']:.1f} mph", fontsize=11, color=S.INK2)
    fig.text(panel_x, 0.465, f"Selected-play peak: {v[k]:.1f} mph", fontsize=12, color=S.INK, fontweight="bold")
    fig.text(panel_x, 0.435, f"Week {best['week']}, 2024   ·   hollow dot: snap   ·   filled dot: peak", fontsize=10, color=S.INK2)
    rows.append((name, r))
    print(name, f"play {best['game_id']}/{best['play_id']} peak {v[k]:.2f} target {r['fix1']:.2f}")
ax = fig.add_axes([0.23, 0.17, 0.70, 0.20])
ylab = []
for i, (name, r) in enumerate(rows):
    for j, (s, fx, rs, n) in enumerate([("2024", r["fix1"], r["res1"], r["n1"]), ("2025", r["fix2"], r["res2"], r["n2"])]):
        yy = i * 3 + j
        exp = fx - rs
        ax.plot([exp, fx], [yy, yy], color=S.MUTED, lw=1.5, zorder=1)
        ax.plot(exp, yy, "o", ms=10, mfc="white", mec=S.FORTY, mew=1.6, zorder=2)
        ax.plot(fx, yy, "o", ms=10, color=S.GAMES, zorder=3)
        ax.text(fx + (0.12 if rs > 0 else -0.12), yy, f"{rs:+.1f}".replace("-", "−"), va="center",
                ha="left" if rs > 0 else "right", fontsize=10, color=S.INK, fontweight="bold")
        ylab.append((yy, f"{name.split()[1]} {s}\n({n} plays)"))
ax.set_yticks([a for a, _ in ylab])
ax.set_yticklabels([b for _, b in ylab], fontsize=10)
ax.set_ylim(4.6, -0.8)
ax.set_xlim(17.2, 20.6)
ax.set_xlabel("game top speed (mph)")
ax.grid(axis="x")
ax.tick_params(axis="y", length=0)
ax.set_title("Seasonal equal-snap speed and its 40-based expectation", fontsize=12, pad=12)
ax.plot([], [], "o", ms=9, mfc="white", mec=S.FORTY, mew=1.6, label="predicted from 40, height, weight")
ax.plot([], [], "o", ms=9, color=S.GAMES, label="equal-snap game speed")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.36), fontsize=10, ncol=2)
S.footer(fig, S.SOURCE + " Pair selected by hand.\n"
              "Expected speeds fitted within DBs and season. Signed labels: mph above or below the 40-based expectation.")
S.save(fig, "fig1_hero_field")

# ================= Cover (1800 x 945) =================
fig = plt.figure(figsize=(12, 6.3))
fig.text(0.04, 0.93, "Plays faster than he times?", fontsize=31, fontweight="bold", color=S.INK, va="top")
fig.text(0.04, 0.81, "Compare game speed on equal snaps, and it repeats next season.", fontsize=17, color=S.INK2,
         va="top")
ax = fig.add_axes([0.03, 0.03, 0.94, 0.66])
draw_field(ax)
for name, nid in IDS.items():
    gt, _ = play_at(nid, 2024, ft.filter(pl.col("nfl_id") == nid)["fix1"][0])
    x, y, v = draw_path(ax, gt, 6)
    r = ft.filter(pl.col("nfl_id") == nid).row(0, named=True)
    lab = f"{name}\n40: {r['forty']:.2f} s; {r['res1']:+.1f} mph vs his 40".replace("-", "−")
    label_x = 82 if name == "Cole Bishop" else 24
    ax.annotate(lab, (x[-1], y[-1]), xytext=(label_x, 43), textcoords="data",
                ha="center", va="top", fontsize=13, color=S.INK, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color=S.INK2, lw=0.9),
                bbox=dict(facecolor="#edf3e7", edgecolor="none", pad=4))
fig.savefig("figures/cover_v3.png", dpi=150)
plt.close(fig)
print("saved figures/cover_v3.png")
