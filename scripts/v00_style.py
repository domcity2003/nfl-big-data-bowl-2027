"""Shared figure style for the writeup figures (v01-v08).

Restrained blue, rust and neutral palette. Labels and marker shapes retain distinctions without colour.
Roles are fixed across every figure:
  COMBINE (blue)  = anything measured at the Combine (tracked)
  GAMES  (orange) = anything measured in regular-season games
  FORTY  (dark gray) = the official stopwatch forty
Grays carry "no evidence". Text is always ink/secondary gray, never a series colour.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

SURFACE = "#ffffff"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8985"
GRID = "#e6e5e1"
NEUTRAL = "#f0efec"   # "nothing" fill

COMBINE = "#315b7c"
GAMES = "#b65a35"
FORTY = "#3d3c39"
BLUE_LIGHT = "#d3dfe7"
BLUE_MID = "#7793a8"
BLUE_DARK = "#315b7c"

YDS_TO_MPH = 3600 / 1760
GROUPS = ["DL", "OL", "WR", "DB"]
GROUP_NAME = {"DL": "Defensive line", "OL": "Offensive line", "WR": "Wide receivers", "DB": "Defensive backs"}
QORDER = ["top_speed", "a0", "accel", "accel_fly", "decel", "cut"]
QLABEL = {"top_speed": "Top speed", "a0": "40 start acceleration", "accel": "Multi-drill acceleration",
          "accel_fly": "Re-acceleration at speed", "decel": "Braking", "cut": "Turning (sideways accel.)"}
SOURCE = "Data: NFL Big Data Bowl 2027, 2023-25 draft classes, regular season."


def setup():
    available = {font.name for font in font_manager.fontManager.ttflist}
    family = next(name for name in ("Times New Roman", "Liberation Serif", "DejaVu Serif") if name in available)
    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": family, "font.size": 11, "text.color": INK,
        "mathtext.fontset": "custom", "mathtext.rm": family,
        "mathtext.it": family + ":italic", "mathtext.bf": family + ":bold",
        "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlecolor": INK,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "grid.color": GRID, "grid.linewidth": 0.8, "lines.linewidth": 2.0,
        "legend.frameon": False, "svg.fonttype": "none",
    })


def title(fig, head, sub=None, y=0.985):
    fig.text(0.012, y, head, fontsize=14, fontweight="bold", color=INK, ha="left", va="top")
    if sub:
        fig.text(0.012, y - 0.065, sub, fontsize=10.5, color=INK2, ha="left", va="top")


def footer(fig, text=SOURCE):
    fig.text(0.012, 0.012, text, fontsize=10, color=INK2, ha="left", va="bottom")


def save(fig, name):
    fig.savefig(f"figures/{name}.png", dpi=200)
    fig.savefig(f"figures/{name}.svg")
    plt.close(fig)
    print("saved figures/" + name + ".png/.svg")
