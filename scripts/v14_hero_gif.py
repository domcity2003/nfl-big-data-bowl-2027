"""Animated Figure 1 companion: the Kinchens and Bishop plays of Figure 1 replayed at real speed (10 Hz), side by side.

Same plays and kinematics as v10 (the rookie play whose peak is closest to each player's rookie equal-snap speed).
Each panel shows the same full-field bounds; a separate readout below the field shows current and peak mph.
Output: figures/fig1_hero_play.gif (about 10 frames per second, holds the last frame for 1.5 s).
"""
import numpy as np
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.collections import LineCollection
import v00_style as S
from v10_hero_field import CMAP, IDS, M, NORM, draw_field, ft, play_at

S.setup()
plays = []
for name, nid in IDS.items():
    r = ft.filter(pl.col("nfl_id") == nid).row(0, named=True)
    gt, best = play_at(nid, 2024, r["fix1"])
    plays.append((name, r, gt["x"].to_numpy(), gt["y"].to_numpy(), gt["spd"].to_numpy() * M))
T = max(len(p[2]) for p in plays)
HOLD = 15
fig = plt.figure(figsize=(10, 4.8))
field_height = 0.43 * 10 / 4.8 * 53.3 / 120
axes = [fig.add_axes([0.035 + i * 0.50, 0.28, 0.43, field_height]) for i in range(2)]
fig.text(0.035, 0.965, "The selected plays, at real speed", fontsize=14, fontweight="bold",
         va="top")
fig.text(0.035, 0.875, "Same full field, yard scale and clock. Paths retain their original tracking coordinates.",
         fontsize=10, color=S.INK2, va="top")
art = []
for i, (ax, (name, r, x, y, v)) in enumerate(zip(axes, plays)):
    draw_field(ax)
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 53.3)
    fig.text(0.035 + i * 0.50, 0.74, name, fontsize=12, fontweight="bold", color=S.INK)
    lc = LineCollection([], colors=S.GAMES, lw=4, capstyle="round", zorder=3)
    ax.add_collection(lc)
    dot, = ax.plot([], [], "o", ms=11, color=S.INK, mec="white", mew=1.5, zorder=5)
    txt = fig.text(0.035 + i * 0.50, 0.20, "", fontsize=12, color=S.INK, va="top")
    art.append((lc, dot, txt, x, y, v))


def frame(t):
    out = []
    for lc, dot, txt, x, y, v in art:
        k = min(t, len(x) - 1)
        seg = np.stack([np.c_[x[:k], y[:k]], np.c_[x[1:k + 1], y[1:k + 1]]], axis=1) if k > 0 else np.empty((0, 2, 2))
        lc.set_segments(seg)
        dot.set_data([x[k]], [y[k]])
        clock = min(t, T - 1) / 10
        state = f"current: {v[k]:.1f} mph" if t < len(v) else "play ended"
        txt.set_text(f"{clock:.1f} s   |   {state}\npeak so far: {v[:k + 1].max():.1f} mph")
        out += [lc, dot, txt]
    return out


anim = FuncAnimation(fig, frame, frames=T + HOLD, interval=100, blit=False)
anim.save("figures/fig1_hero_play.gif", writer=PillowWriter(fps=10), dpi=135)
plt.close(fig)
print("saved figures/fig1_hero_play.gif", T, "frames")
