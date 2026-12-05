"""FINAL step 3: robustness of every primary cell (docs/preregistration.md section 8).
Run: .venv/Scripts/python.exe scripts/f03_robustness.py   (after f01, f02)
R1 leave-one-draft-class-out | R2 floor 200 | R3 without draft pick | R4 permutation (in f02) and class-stratified
shuffles (R8c) | R5 bootstrap (in f02) | R6 missing official data | R7 p90 instead of max | R8 placebos
(a: Combine top speed vs game braking; b: all off-diagonal Combine x game quality pairs; c: 1,000 mismatched-player
shuffles within group x class) | R9 2025 holdout direction | R10 role-share control | R11 exposure (in f02).
Outputs: docs/handoffs/final_robustness.csv (one row per cell), docs/handoffs/final_placebo_matrix.csv.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NGS, OFFICIAL, QUALS, SEED, boot_ci, cell_partial, design, load, pcorr, resid  # noqa: E402

rng = np.random.default_rng(SEED + 3)
ROLE = {"DL": "edge_share", "OL": "tackle_share", "WR": "slot_share", "DB": "cb_share"}
d100 = load()
dp90 = load(stat="g_p90")


def cell(d, g, q):
    return (d.filter((pl.col("combine_position") == g) & (pl.col("quality") == q))
            .drop_nulls(["x", "y", "combine_height", "combine_weight"])
            .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()).sort("nfl_id"))


def pr(d, **kw):
    if d.height < 10:
        return np.nan
    return pcorr(d["x"].to_numpy().astype(float), d["y"].to_numpy().astype(float), design(d, **kw))


rows = []
for g in GROUPS4:
    for q in QUALS:
        d = cell(d100, g, q)
        base = pr(d)
        loco = {c: pr(d.filter(pl.col("draft_class") != c)) for c in (2023, 2024, 2025)}
        f200 = d.filter(pl.col("n_plays") >= 200)
        c200 = cell_partial(f200, rng=rng, nb=1000) if f200.height >= 15 else dict(r=np.nan, lo=np.nan, hi=np.nan, n=f200.height)
        nop = cell_partial(d, rng=rng, nb=1000, pick=False)
        if q != "a0":
            d9 = cell(dp90, g, q)
            c90 = cell_partial(d9, rng=rng, nb=1000)
        else:
            c90 = dict(r=np.nan, lo=np.nan, hi=np.nan, n=0)
        role = ROLE[g]
        dr = d.drop_nulls(role)
        crole = cell_partial(dr, rng=rng, nb=1000, extra=(role,))
        # holdout
        tr, ho = d.filter(pl.col("draft_class") < 2025), d.filter(pl.col("draft_class") == 2025)
        r_tr = pr(tr)
        cho = cell_partial(ho, rng=rng, nb=1000) if ho.height >= 10 else dict(r=np.nan, lo=np.nan, hi=np.nan, n=ho.height)
        same = bool(np.sign(r_tr) == np.sign(cho["r"])) if np.isfinite(cho["r"]) else None
        # missing official data
        off = OFFICIAL[q]
        if d.drop_nulls(off).height < 30:
            off = "forty"
        has = d.filter(pl.col(off).is_not_null())
        miss = d.filter(pl.col(off).is_null())
        dm = d.with_columns(pl.col(off).is_null().cast(pl.Float64).alias("off_missing"),
                            pl.col(off).fill_null(pl.col(off).mean()).alias("off_imp"),
                            *[pl.col(c).fill_null(pl.col(c).mean()) for c in NGS])
        ext = ("off_imp", "off_missing") + tuple(NGS) if dm["off_missing"].sum() >= 3 else ("off_imp",) + tuple(NGS)
        xm, ym, Xm = dm["x"].to_numpy(), dm["y"].to_numpy(), design(dm, extra=ext)
        r_add_imp = pcorr(xm, ym, Xm)
        add_imp_ci = boot_ci(len(xm), lambda i: pcorr(xm[i], ym[i], Xm[i]), rng, 1000)
        # R8c: mismatched-player shuffles within draft class
        x, y, X = d["x"].to_numpy().astype(float), d["y"].to_numpy().astype(float), design(d)
        cls = d["draft_class"].to_numpy()
        null = []
        for _ in range(1000):
            xs = x.copy()
            for c in np.unique(cls):
                m = np.where(cls == c)[0]
                xs[m] = x[rng.permutation(m)]
            null.append(pcorr(xs, y, X))
        null = np.array(null)
        rows.append(dict(group=g, quality=q, n=d.height, r=base,
                         loco_no2023=loco[2023], loco_no2024=loco[2024], loco_no2025=loco[2025],
                         loco_min=np.nanmin(list(loco.values())), loco_max=np.nanmax(list(loco.values())),
                         r_floor200=c200["r"], lo_floor200=c200["lo"], hi_floor200=c200["hi"], n_floor200=f200.height,
                         r_nopick=nop["r"], lo_nopick=nop["lo"], hi_nopick=nop["hi"],
                         r_p90=c90["r"], lo_p90=c90["lo"], hi_p90=c90["hi"],
                         r_role=crole["r"], lo_role=crole["lo"], hi_role=crole["hi"],
                         r_2023_24=r_tr, n_2023_24=tr.height, r_2025=cho["r"], lo_2025=cho["lo"], hi_2025=cho["hi"],
                         n_2025=ho.height, holdout_same_sign=same,
                         official=off, n_has_official=has.height, n_no_official=miss.height,
                         r_has_official=pr(has), r_no_official=pr(miss) if miss.height >= 10 else np.nan,
                         r_add_imputed=r_add_imp, lo_add_imputed=add_imp_ci[0], hi_add_imputed=add_imp_ci[1],
                         shuffle_null_lo=np.percentile(null, 2.5), shuffle_null_hi=np.percentile(null, 97.5),
                         p_shuffle=(1 + (np.abs(null) >= abs(base)).sum()) / 1001))
        print(f"{g} {q:9s} r={base:+.2f} loco[{np.nanmin(list(loco.values())):+.2f},{np.nanmax(list(loco.values())):+.2f}] "
              f"f200={c200['r']:+.2f}(n{f200.height}) nopick={nop['r']:+.2f} p90={c90['r']:+.2f} role={crole['r']:+.2f} "
              f"| 23-24 {r_tr:+.2f} 25 {cho['r']:+.2f} (n{ho.height}) | has-off {pr(has):+.2f} n{has.height} "
              f"no-off n{miss.height} | add_imp {r_add_imp:+.2f} | shuffle band [{np.percentile(null, 2.5):+.2f},"
              f"{np.percentile(null, 97.5):+.2f}]")
rob = pl.DataFrame(rows)
rob.write_csv("docs/handoffs/final_robustness.csv", float_precision=4)

# ---------- R8a/b: placebo matrix: every Combine quality vs every game quality, per group ----------
wide_c = d100.select("nfl_id", "quality", "x").pivot(on="quality", index="nfl_id", values="x")
wide_g = d100.select("nfl_id", "quality", "y").pivot(on="quality", index="nfl_id", values="y")
info = d100.select("nfl_id", "combine_position", "combine_height", "combine_weight", "draft_class", "log_pick",
                   "undrafted").unique("nfl_id").sort("nfl_id")
mrows = []
for g in GROUPS4:
    for qc in QUALS:
        for qg in QUALS:
            w = (info.filter(pl.col("combine_position") == g)
                 .join(wide_c.select("nfl_id", pl.col(qc).alias("x")), on="nfl_id")
                 .join(wide_g.select("nfl_id", pl.col(qg).alias("y")), on="nfl_id")
                 .drop_nulls(["x", "y", "combine_height", "combine_weight"])
                 .filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan()).sort("nfl_id"))
            c = cell_partial(w, rng=rng, nb=500)
            mrows.append(dict(group=g, combine_quality=qc, game_quality=qg, diagonal=(qc == qg), n=c["n"], r=c["r"],
                              lo=c["lo"], hi=c["hi"], p=c["p"]))
pm = pl.DataFrame(mrows)
pm.write_csv("docs/handoffs/final_placebo_matrix.csv", float_precision=4)
off = pm.filter(~pl.col("diagonal"))
print("\nPlacebo matrix: off-diagonal cells", off.height, "| share p<0.05:", round((off["p"] < 0.05).mean(), 3),
      "| median |r|:", round(off["r"].abs().median(), 3))
print(pm.filter((pl.col("combine_quality") == "top_speed") & (pl.col("game_quality") == "decel")))
with pl.Config(tbl_rows=30, float_precision=2):
    print(off.sort("p").head(12))
