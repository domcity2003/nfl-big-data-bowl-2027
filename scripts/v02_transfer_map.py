"""Figure 2: transfer map. Six Combine qualities x four position groups, partial r with 95% CI.

Source: docs/handoffs/final_transfer_grid.csv (f02; primary == true; 24 cells).
v2 (Addendum A3): fill follows docs/handoffs/final_equivalence.csv (`label`) and the trust table's fragility rule,
and the text repeats it, so colour is never the only cue:
  dark blue    = BH-significant transfer that passes the robustness rule  -> "transfers"
  light blue   = BH-significant but fragile (p90 CI includes 0; WR turning) -> "transfers, fragile"
  gray fill    = 90% CI inside (-0.30, +0.30): a link as strong as top speed's is ruled out -> "ruled out"
  white, gray edge = neither -> "inconclusive"
"""
import polars as pl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import v00_style as S

S.setup()
g = pl.read_csv("docs/handoffs/final_transfer_grid.csv").filter(pl.col("primary"))
assert g.height == 24
cell = {(r["group"], r["quality"]): r for r in g.iter_rows(named=True)}
trust = {(r["group"], r["quality"]): r["trust"] for r in
         pl.read_csv("docs/handoffs/final_trust_table.csv").iter_rows(named=True)}
eq = {(r["group"], r["quality"]): r for r in pl.read_csv("docs/handoffs/final_equivalence.csv").iter_rows(named=True)}
assert sum(r["label"] == "rules out a top-speed-sized link" for r in eq.values()) == 12
assert sum(r["q_bh"] < 0.05 for r in cell.values()) == 5 and sum(r["bonf_p"] < 0.05 for r in cell.values()) == 4

fig = plt.figure(figsize=(11, 8.0))
S.title(fig, "Which Combine qualities carry into games?",
        "Partial correlation between each Combine tracking quality and the same quality in regular-season games,\n"
        "holding height, weight, draft class and pick fixed. 90% CI from 2,000 player bootstraps. 24 tests, "
        "Benjamini-Hochberg corrected.")
ax = fig.add_axes([0.2, 0.14, 0.78, 0.70])
ax.set_xlim(0, 4)
ax.set_ylim(len(S.QORDER), -0.55)
ax.axis("off")
W, H, PAD = 1.0, 1.0, 0.05

for j, grp in enumerate(S.GROUPS):
    ax.text(j + 0.5, -0.2, S.GROUP_NAME[grp], ha="center", va="center", fontsize=11.5, fontweight="bold")
for i, q in enumerate(S.QORDER):
    ax.text(-0.06, i + 0.5, S.QLABEL[q], ha="right", va="center", fontsize=11.5, color=S.INK,
            fontweight="bold" if q == "top_speed" else "normal", transform=ax.transData, clip_on=False)
    for j, grp in enumerate(S.GROUPS):
        r = cell[(grp, q)]
        t = trust[(grp, q)]
        lab = eq[(grp, q)]["label"]
        ec = "none"
        if t == "trust":
            assert r["verdict"] == "transfers" and lab == "transfers"
            fill, txt, tag = "#edf1f4", S.INK, f"transfers (q {r['q_bh']:.3f})"
        elif t.startswith("use with care"):
            assert lab == "transfers"
            fill, txt, tag = "#f5f5f2", S.INK, f"transfers, fragile (q {r['q_bh']:.3f})"
        elif lab == "rules out a top-speed-sized link":
            fill, txt, tag = S.NEUTRAL, S.INK2, "ruled out: |r| < 0.30"
        else:
            fill, txt, tag, ec = S.SURFACE, S.INK2, "inconclusive", S.MUTED
        ax.add_patch(plt.Rectangle((j + PAD, i + PAD), W - 2 * PAD, H - 2 * PAD,
                                  fc=fill, ec="#d8d8d2", lw=0.6))
        ax.text(j + 0.5, i + 0.36, f"{r['r_partial']:+.2f}".replace("-0.00", "0.00").replace("+0.00", "0.00"),
                ha="center", va="center", fontsize=20, color=txt,
                fontweight="bold" if lab == "transfers" else "normal")
        ax.text(j + 0.5, i + 0.62, f"[{eq[(grp, q)]['lo90']:+.2f}, {eq[(grp, q)]['hi90']:+.2f}]".replace("-0.00", "0.00"), ha="center",
                va="center", fontsize=10.5, color=txt)
        ax.text(j + 0.5, i + 0.83, tag, ha="center", va="center", fontsize=10, color=txt)

S.footer(fig, S.SOURCE + " Players per cell: 56-60 (top speed, 40 start), 63-76 (drill composites).\n"
              "Game value = expected max over 100 random plays. Verdicts use the BH-adjusted t-test q, so an interval can clear 0\n"
              "without one (DL multi-drill, p 0.15). Ruled out = 90% CI inside ±0.30, below top speed's weakest link (0.37).\n"
              "WR turning passes Bonferroni but fails the p90 and 2025-class checks.")
S.save(fig, "fig2_transfer_map")
