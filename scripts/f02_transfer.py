"""FINAL step 2: the transfer map (pre-registered grid, docs/preregistration.md sections 5-6).
Run: .venv/Scripts/python.exe scripts/f02_transfer.py   (after f01_qualities.py)
For each group x quality: observed r, partial r on the controls (primary), bootstrap CI (2,000, by player), t-test p,
permutation p (10,000), disattenuated r, Bonferroni and BH-FDR over the 24 primary cells (TE = annotation, not corrected),
and the "beyond official" partial r (adds the matched official test + NGS athleticism + NGS production scores).
Outputs: docs/handoffs/final_transfer_grid.csv (summary numbers only).
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from f00_common import (P, GROUPS4, NGS, OFFICIAL, QUALS, SEED, bh, boot_ci, cell_partial, design, load,  # noqa: E402
                        p_from_r, pcorr, perm_p)

rng = np.random.default_rng(SEED)
d0 = load()
# per-draw game values (f01): Monte Carlo SE of the partial r = SD over 10 batch-means of 10 draws / sqrt(10)
draws = (pl.read_parquet(P + "final_game_draws.parquet").with_columns((pl.col("draw") // 10).alias("batch"))
         .group_by("quality", "nfl_id", "batch").agg(pl.col("value").mean()))
rel = pl.read_csv("docs/handoffs/final_reliability.csv")
reld = {(r["quality"], r["group"]): r for r in rel.iter_rows(named=True)}

rows = []
for g in GROUPS4 + ["TE"]:
    for q in QUALS:
        d = d0.filter((pl.col("combine_position") == g) & (pl.col("quality") == q)).drop_nulls(
            ["x", "y", "combine_height", "combine_weight"]).filter(pl.col("x").is_not_nan() & pl.col("y").is_not_nan())
        x, y = d["x"].to_numpy(), d["y"].to_numpy()
        raw = np.corrcoef(x, y)[0, 1]
        raw_ci = boot_ci(len(x), lambda i: np.corrcoef(x[i], y[i])[0, 1], rng)
        c = cell_partial(d, rng=rng)
        pp = perm_p(d, rng)
        rc, rg = reld[(q, g)]["rel_combine"], reld[(q, g)]["rel_game_max"]   # pre-registered (conservative) reliabilities
        ok = (rc is not None and rg is not None and rc >= 0.30 and rg >= 0.30)
        att = np.sqrt(rc * rg) if (rc and rg and rc > 0 and rg > 0) else np.nan
        dis = c["r"] / att if np.isfinite(att) else np.nan
        # exposure check
        expo = np.corrcoef(y, np.log(d["n_plays"].to_numpy()))[0, 1]
        wb = (d.select("nfl_id").join(draws.filter(pl.col("quality") == q)
              .pivot(on="batch", index="nfl_id", values="value"), on="nfl_id", how="left"))
        Xd = design(d)
        rb = [pcorr(x[m], wb[str(bb)].to_numpy()[m], Xd[m]) for bb in range(10)
              for m in [np.isfinite(wb[str(bb)].to_numpy().astype(float))]]
        mc_se = float(np.nanstd(rb, ddof=1) / np.sqrt(10))
        # beyond official
        off = OFFICIAL[q]
        if d.drop_nulls(off).height < 30:
            off = "forty"
        do = d.drop_nulls([off] + NGS)
        ext = (off,) + tuple(NGS)
        xo, yo = do["x"].to_numpy(), do["y"].to_numpy()
        Xa = design(do, extra=ext)
        r_add = pcorr(xo, yo, Xa)
        add_ci = boot_ci(len(xo), lambda i: pcorr(xo[i], yo[i], Xa[i]), rng)
        p_add = p_from_r(r_add, len(xo), Xa.shape[1] - 1)
        Xb = design(do)
        r_trk_same = pcorr(xo, yo, Xb)
        r_off_same = pcorr(do[off].to_numpy().astype(float), yo, Xb)
        off_ci = boot_ci(len(xo), lambda i: pcorr(do[off].to_numpy().astype(float)[i], yo[i], Xb[i]), rng)
        # official alone given tracked + NGS (does the official test add beyond tracking?)
        Xc = design(do, extra=("x",) + tuple(NGS))
        r_off_add = pcorr(do[off].to_numpy().astype(float), yo, Xc)
        rgm = reld[(q, g)]["rel_game_max_drawmean"]
        dis_m = c["r"] / np.sqrt(rc * rgm) if (rc and rgm and rc > 0 and rgm > 0) else np.nan
        rows.append(dict(group=g, quality=q, primary=(g != "TE"), n=c["n"], k_controls=c["k"], rel_game_drawmean=rgm, r_dis_drawmean=dis_m,
                         rel_combine=rc, rel_game=rg, r_raw=raw, r_raw_lo=raw_ci[0], r_raw_hi=raw_ci[1],
                         r_partial=c["r"], r_lo=c["lo"], r_hi=c["hi"], p=c["p"], p_perm=pp,
                         r_dis=dis, r_dis_lo=c["lo"] / att if np.isfinite(att) else np.nan,
                         r_dis_hi=c["hi"] / att if np.isfinite(att) else np.nan,
                         dis_interpretable=bool(ok and np.isfinite(dis) and abs(dis) <= 1),
                         r_exposure=expo, mc_se=mc_se, official=off, n_off=do.height, r_trk_same=r_trk_same,
                         r_off_same=r_off_same, r_off_lo=off_ci[0], r_off_hi=off_ci[1],
                         r_add=r_add, r_add_lo=add_ci[0], r_add_hi=add_ci[1], p_add=p_add, r_off_add=r_off_add))
        print(f"{g} {q:9s} n={c['n']:3d} raw={raw:+.2f} r={c['r']:+.2f} [{c['lo']:+.2f},{c['hi']:+.2f}] p={c['p']:.4f} "
              f"perm={pp:.4f} dis={dis:+.2f} | vs {off}: trk {r_trk_same:+.2f} off {r_off_same:+.2f} add {r_add:+.2f} "
              f"[{add_ci[0]:+.2f},{add_ci[1]:+.2f}] n={do.height}")

t = pl.DataFrame(rows)
prim = t.filter(pl.col("primary"))
q_bh = bh(prim["p"].to_numpy())
q_bh_add = bh(prim["p_add"].to_numpy())
prim = prim.with_columns(pl.Series("q_bh", q_bh), pl.Series("bonf_p", np.minimum(1, prim["p"].to_numpy() * 24)),
                         pl.Series("q_bh_add", q_bh_add))
prim = prim.with_columns(
    pl.when(pl.col("q_bh") < 0.05).then(pl.lit("transfers"))
    .when(pl.col("p") < 0.05).then(pl.lit("suggestive")).otherwise(pl.lit("no evidence")).alias("verdict"),
    pl.when(((pl.col("r_add_lo") > 0) | (pl.col("r_add_hi") < 0)) & (pl.col("r_add").sign() == pl.col("r_partial").sign()))
    .then(pl.lit("adds")).otherwise(pl.lit("no")).alias("beyond_official"))
te = t.filter(~pl.col("primary")).with_columns(pl.lit(None, dtype=pl.Float64).alias("q_bh"),
                                                pl.lit(None, dtype=pl.Float64).alias("bonf_p"),
                                                pl.lit(None, dtype=pl.Float64).alias("q_bh_add"),
                                                pl.lit("annotation").alias("verdict"), pl.lit("n/a").alias("beyond_official"))
out = pl.concat([prim, te])
out.write_csv("docs/handoffs/final_transfer_grid.csv", float_precision=4)
with pl.Config(tbl_rows=40, tbl_cols=14, float_precision=3, tbl_width_chars=220):
    print(out.select("group", "quality", "n", "r_partial", "r_lo", "r_hi", "p", "p_perm", "q_bh", "bonf_p", "verdict",
                     "r_add", "q_bh_add", "beyond_official"))
