"""Table 1 (rendered as an image): which Combine drill numbers to trust, by position group.

Source: docs/handoffs/final_trust_table.csv (f05): `trust` and `r_partial` per group x quality,
`beyond_official`. Row verdicts are the analysis.md section 7 wording, shortened.
Rule (f05): trust = BH-significant transfer that keeps its sign in every leave-one-class-out fit, at
the 200-play floor and without pick; care = significant but fragile, or suggestive; else do not trust.
Colour, a word and a symbol all carry the verdict, so it survives grayscale and colour-blind reading.
"""
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import v00_style as S

S.setup()
t = pl.read_csv("docs/handoffs/final_trust_table.csv")
cell = {(r["group"], r["quality"]): r for r in t.iter_rows(named=True)}
assert [k for k, r in cell.items() if r["trust"] == "trust"] == [(g_, "top_speed") for g_ in ("DL", "OL", "WR", "DB")]
# partial r taken from the 4-decimal grid so rounding matches Figure 2
grid = pl.read_csv("docs/handoffs/final_transfer_grid.csv").filter(pl.col("primary"))
rp = {(r["group"], r["quality"]): r["r_partial"] for r in grid.iter_rows(named=True)}
VERDICT = {  # analysis.md section 7, "verdict" column
    "top_speed": "Trust in every group. The forty gives the same answer for DL, WR" + chr(10) + "and DB; for OL the tracked number adds (nominal).",
    "a0": "Do not use. The start of the 40 clip is poorly measured.",
    "accel": "Do not trust. A DL hint under the p90 statistic only (exploratory).",
    "accel_fly": "Do not trust.",
    "decel": "Do not trust. The drill itself barely repeats (r 0.23-0.49).",
    "cut": "WR only: the lead to watch. Fails the p90 and 2025-class checks.",
}


def style(trust):
    if trust == "trust":
        return S.BLUE_DARK, "white", "Trust"
    if trust.startswith("use with care"):
        return S.BLUE_LIGHT, S.INK, "~ Care"
    return S.NEUTRAL, S.INK2, "Don't"


fig = plt.figure(figsize=(13, 6.8))
S.title(fig, "Which Combine drill numbers to trust on draft day",
        "Verdict per drill quality and position group, from the transfer test and its robustness checks. "
        "Number = partial r with the same\nquality in games. \"Drill rel\" = how well the Combine drill repeats "
        "itself (test-retest r).\nBraking, and most OL and DB drill numbers, barely repeat at the Combine, "
        "so they have little signal to carry into games.")
ax = fig.add_axes([0.01, 0.07, 0.98, 0.71])
ax.axis("off")
x_q, x_g, w_g, x_v = 0.0, 2.3, 1.0, 6.45
ax.set_xlim(0, 12.4)
ax.set_ylim(len(S.QORDER) + 0.1, -0.7)
for j, grp in enumerate(S.GROUPS):
    ax.text(x_g + j * w_g + w_g / 2, -0.35, grp, ha="center", va="center", fontsize=12, fontweight="bold")
ax.text(x_q + 0.1, -0.35, "Drill quality", ha="left", va="center", fontsize=12, fontweight="bold")
ax.text(x_v, -0.35, "Verdict", ha="left", va="center", fontsize=12, fontweight="bold")
for i, q in enumerate(S.QORDER):
    y = i + 0.5
    ax.text(x_q + 0.1, y, S.QLABEL[q], ha="left", va="center", fontsize=11.5,
            fontweight="bold" if q == "top_speed" else "normal")
    for j, grp in enumerate(S.GROUPS):
        r = cell[(grp, q)]
        fc, tc, word = style(r["trust"])
        ax.add_patch(FancyBboxPatch((x_g + j * w_g + 0.04, i + 0.07), w_g - 0.08, 0.86,
                                    boxstyle="round,pad=0,rounding_size=0.05", fc=fc, ec="none"))
        ax.text(x_g + j * w_g + w_g / 2, y - 0.2, word, ha="center", va="center", fontsize=10.5, color=tc,
                fontweight="bold" if fc != S.NEUTRAL else "normal")
        ax.text(x_g + j * w_g + w_g / 2, y + 0.06, f"{rp[(grp, q)]:+.2f}".replace("-0.00", "0.00"),
                ha="center", va="center", fontsize=9.5, color=tc)
        ax.text(x_g + j * w_g + w_g / 2, y + 0.29, f"drill rel {r['rel_combine']:.2f}", ha="center",
                va="center", fontsize=8, color=tc, alpha=0.9)
    ax.text(x_v, y, VERDICT[q], ha="left", va="center", fontsize=10.5, color=S.INK if q in ("top_speed", "cut")
            else S.INK2)
    if i < len(S.QORDER) - 1:
        ax.plot([0.05, 12.35], [i + 1, i + 1], color=S.GRID, lw=0.8)
S.footer(fig, S.SOURCE + " Trust = multiple-test significant and stable across draft classes," + chr(10) +
              "the 200-play floor and without pick. Care = significant but fragile (p90 CI includes 0).")
S.save(fig, "fig6_trust_table")
