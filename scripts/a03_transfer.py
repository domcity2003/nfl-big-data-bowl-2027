"""SIGNAL-A step 3: the transfer map. Does a Combine movement quality reappear in the same player's games?
Run from the project folder: .venv/Scripts/python.exe scripts/a03_transfer.py  (after a02_features.py)

Pre-specified (written before looking at any combine->game correlation):
- 5 qualities x 4 groups (DL, OL, WR, DB) = 20 primary tests; TE annotation only. Nothing else tried.
- Combine value per player:
    top_speed: Forty only (z within year x group, mean over attempts).
    accel, accel_fly: all drills incl. the Forty.  decel, cut: all drills except the Forty (the clip stops at the line).
    Per attempt z-scored within (drill, draft year, group) -> removes the 2025 grid / processing shift and drill level.
    Player-drill = mean over attempts; player value = mean over drills; need >= 3 drills (Forty: >= 1 attempt).
  Reliability: Forty = attempt 1 vs 2, Spearman-Brown to 2 attempts. Composites = odd/even drills (alphabetical order),
  Spearman-Brown to all drills.
- Game value per player: per-play max of the quality (REG, not nullified, from the snap), then the 90th percentile over
  plays, computed on a FIXED random sample of 100 plays per player, averaged over 5 draws (exposure fix). Floor 100.
  Reliability: 50 plays from odd vs 50 from even games, Spearman-Brown to 100. Arg "max" = max instead of p90.
- Correlations: raw; size-partialled (height, weight, draft-class dummies); size+pick-partialled (adds log pick +
  undrafted). Disattenuated = r / sqrt(rel_c * rel_g). Bootstrap by player (2000) for 95% CIs.
- Holdout: size+pick partial r in 2023-24 classes vs the 2025 class.
- Beats official: partial r of tracked quality given size + class + pick + the official test it most resembles
  (top_speed, accel_fly -> forty; accel -> ten_yd_split; decel -> short_shuttle; cut -> three_cone; if that test has
  < 30 players in the sample, forty is used instead) + ngs_athleticism_score. "yes" = CI excludes 0 with the same sign
  as the primary r.
Outputs: data/parquet/siga_player_qualities.parquet, docs/handoffs/signal_a_table.csv (summary numbers only).
"""
import sys

import numpy as np
import polars as pl

rng = np.random.default_rng(2027)
P = "data/parquet/"
Q = ["top_speed", "accel", "decel", "cut", "accel_fly"]
GROUPS = ["DL", "OL", "WR", "DB", "TE"]
OFFICIAL = {"top_speed": "forty", "accel_fly": "forty", "accel": "ten_yd_split", "decel": "short_shuttle", "cut": "three_cone"}
NB = 2000
FLOOR = 100

ca = pl.read_parquet(P + "siga_combine_attempts.parquet")
gp = pl.read_parquet(P + "siga_game_plays.parquet")
cp = pl.read_parquet(P + "clean_players.parquet")


def sb(r, k=2.0):
    return k * r / (1 + (k - 1) * r) if r > -1 / (k - 1) else np.nan


# ---------- Combine side ----------
comb_rows, rel_c = [], {}
for q in Q:
    a = ca.drop_nulls(q).filter(pl.col(q).is_finite())
    if q == "top_speed":
        a = a.filter(pl.col("drill") == "FORTY_YARD_DASH")
    elif q in ("decel", "cut"):
        a = a.filter(pl.col("drill") != "FORTY_YARD_DASH")
    cell = ["drill", "draft_year", "combine_position"]
    a = (a.with_columns(pl.len().over(cell).alias("ncell"))
         .filter(pl.col("ncell") >= 8)
         .with_columns(((pl.col(q) - pl.col(q).mean().over(cell)) / pl.col(q).std().over(cell)).clip(-4, 4).alias("z")))
    pdz = a.group_by("nfl_id", "combine_position", "drill").agg(pl.col("z").mean())
    if q == "top_speed":
        pv = pdz.select("nfl_id", "combine_position", pl.col("z").alias("c_val"), pl.lit(1, dtype=pl.UInt32).alias("n_drills"))
        att = (a.sort("nfl_id", "event_id").with_columns(pl.int_range(pl.len()).over("nfl_id").alias("k"))
               .filter(pl.col("k") < 2).pivot(on="k", index=["nfl_id", "combine_position"], values="z").drop_nulls())
        for g in GROUPS:
            s = att.filter(pl.col("combine_position") == g)
            rel_c[(q, g)] = (sb(np.corrcoef(s["0"], s["1"])[0, 1]), s.height)
    else:
        pv = (pdz.group_by("nfl_id", "combine_position").agg(pl.col("z").mean().alias("c_val"), pl.len().alias("n_drills"))
              .filter(pl.col("n_drills") >= 3))
        half = (pdz.sort("nfl_id", "drill").with_columns((pl.int_range(pl.len()).over("nfl_id") % 2).alias("h"))
                .group_by("nfl_id", "combine_position", "h").agg(pl.col("z").mean())
                .pivot(on="h", index=["nfl_id", "combine_position"], values="z").drop_nulls())
        for g in GROUPS:
            s = half.filter(pl.col("combine_position") == g)
            r = np.corrcoef(s["0"], s["1"])[0, 1]
            rel_c[(q, g)] = (sb(r, 2.0), s.height)  # the player value is the mean of both halves
    comb_rows.append(pv.with_columns(pl.lit(q).alias("quality")))
comb = pl.concat(comb_rows)

# ---------- Game side ----------
# Exposure fix (coordinator ruling 2026-10-10, from SIGNAL-B): a high percentile over more plays is bigger, and snaps
# follow draft pick. So every player's game value uses a FIXED sample of 100 random REG plays, averaged over 5 draws.
# Reliability: per draw, 50 random plays from odd games vs 50 from even games, Spearman-Brown to 100 plays.
STAT = sys.argv[1] if len(sys.argv) > 1 else "p90"   # p90 (primary) or max (sensitivity: max of the per-play maxima)
SUFFIX = "" if STAT == "p90" else f"_{STAT}"
agg = (lambda c: pl.col(c).quantile(0.9)) if STAT == "p90" else (lambda c: pl.col(c).max())
gp = gp.with_columns(pl.col("game_id").rank("dense").over("nfl_id").alias("grank"))
game_rows, rel_g, expo = [], {}, []
pos = cp.select("nfl_id", "combine_position")
for q in Q:
    d = gp.drop_nulls(q).filter(pl.col(q).is_finite()).join(pos, on="nfl_id")
    allp = d.group_by("nfl_id", "combine_position").agg(agg(q).alias("g_all"), pl.len().alias("n_plays"))
    keep = allp.filter(pl.col("n_plays") >= FLOOR).select("nfl_id")
    dk = d.join(keep, on="nfl_id")
    draws, rels = [], {g: [] for g in GROUPS}
    for b in range(5):
        dk = dk.with_columns(pl.Series("u", rng.random(dk.height)))
        s100 = (dk.with_columns(pl.col("u").rank("ordinal").over("nfl_id").alias("rk")).filter(pl.col("rk") <= FLOOR)
                .group_by("nfl_id").agg(agg(q).alias(f"g{b}")))
        draws.append(s100)
        hh = (dk.with_columns((pl.col("grank") % 2).alias("h"))
              .with_columns(pl.col("u").rank("ordinal").over("nfl_id", "h").alias("rk"),
                            pl.len().over("nfl_id", "h").alias("nh"))
              .filter((pl.col("nh") >= FLOOR // 2) & (pl.col("rk") <= FLOOR // 2))
              .group_by("nfl_id", "combine_position", "h").agg(agg(q).alias("v"))
              .pivot(on="h", index=["nfl_id", "combine_position"], values="v").drop_nulls())
        for g in GROUPS:
            s = hh.filter(pl.col("combine_position") == g)
            if s.height > 5:
                rels[g].append((np.corrcoef(s["0"], s["1"])[0, 1], s.height))
    pv = draws[0]
    for s100 in draws[1:]:
        pv = pv.join(s100, on="nfl_id")
    pv = pv.with_columns(pl.mean_horizontal([f"g{b}" for b in range(5)]).alias("g_val")).select("nfl_id", "g_val")
    pv = pv.join(allp.select("nfl_id", "n_plays", "g_all"), on="nfl_id")
    for g in GROUPS:
        if rels[g]:
            rel_g[(q, g)] = (sb(np.mean([r for r, _ in rels[g]])), rels[g][0][1])
        a = allp.filter((pl.col("combine_position") == g) & (pl.col("n_plays") >= 30))
        f = pv.join(pos, on="nfl_id").filter(pl.col("combine_position") == g)
        expo.append(dict(group=g, quality=q,
                         r_logplays_allplays=np.corrcoef(a["g_all"], np.log(a["n_plays"]))[0, 1],
                         n_all=a.height,
                         r_logplays_fixed100=np.corrcoef(f["g_val"], np.log(f["n_plays"]))[0, 1], n_fixed=f.height))
    game_rows.append(pv.drop("g_all").with_columns(pl.lit(q).alias("quality")))
game = pl.concat(game_rows)
ex = pl.DataFrame(expo)
ex.write_csv(f"docs/handoffs/signal_a_exposure{SUFFIX}.csv", float_precision=3)
print("exposure check: r(game value, log plays), all-plays value (players >= 30 plays) vs fixed-100 value")
print(ex)

pq = (comb.join(game, on=["nfl_id", "quality"], how="full", coalesce=True)
      .join(cp.select("nfl_id", "draft_class", "combine_height", "combine_weight", "log_pick", "undrafted",
                      "forty", "ten_yd_split", "three_cone", "short_shuttle", "ngs_athleticism_score"), on="nfl_id")
      .with_columns(pl.col("combine_position").fill_null(pl.col("nfl_id").replace_strict(
          dict(zip(cp["nfl_id"], cp["combine_position"])), default=None))))
pq.write_parquet(P + f"siga_player_qualities{SUFFIX}.parquet")


# ---------- stats helpers ----------
def resid(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return y - X @ b


def design(df, extra=()):
    cols = [df["combine_height"].to_numpy(), df["combine_weight"].to_numpy().astype(float)]
    cl = df["draft_class"].to_numpy()
    for c in (2024, 2025):
        if (cl == c).sum() > 0 and (cl != c).sum() > 0:
            cols.append((cl == c).astype(float))
    for e in extra:
        if e == "pick":
            cols.append(df["log_pick"].to_numpy())
            u = df["undrafted"].to_numpy().astype(float)
            if 3 <= u.sum() < len(u):
                cols.append(u)
        else:
            cols.append(df[e].to_numpy().astype(float))
    return np.column_stack(cols)


def pr(df, x, y, extra=None):
    """Pearson r after residualizing x and y on the design (None = raw)."""
    xv, yv = df[x].to_numpy(), df[y].to_numpy()
    if extra is not None:
        X = design(df, extra)
        xv, yv = resid(xv, X), resid(yv, X)
    return np.corrcoef(xv, yv)[0, 1]


def boot(df, f):
    n = df.height
    out = []
    for _ in range(NB):
        idx = rng.integers(0, n, n)
        try:
            out.append(f(df[idx]))
        except Exception:
            pass
    out = np.array(out)
    out = out[np.isfinite(out)]
    return np.percentile(out, [2.5, 97.5])


rows = []
for g in GROUPS:
    for q in Q:
        d = pq.filter((pl.col("combine_position") == g) & (pl.col("quality") == q)).drop_nulls(
            ["c_val", "g_val", "combine_height", "combine_weight"])
        n = d.height
        if n < 15:
            continue
        rc, rg = rel_c[(q, g)][0], rel_g[(q, g)][0]
        r_raw = pr(d, "c_val", "g_val")
        r_sz = pr(d, "c_val", "g_val", ())
        r_sp = pr(d, "c_val", "g_val", ("pick",))
        ci_raw = boot(d, lambda b: pr(b, "c_val", "g_val"))
        ci_sp = boot(d, lambda b: pr(b, "c_val", "g_val", ("pick",)))
        att = np.sqrt(rc * rg) if rc > 0 and rg > 0 else np.nan
        # holdout
        d1 = d.filter(pl.col("draft_class") < 2025)
        d2 = d.filter(pl.col("draft_class") == 2025)
        r_tr = pr(d1, "c_val", "g_val", ("pick",))
        r_ho = pr(d2, "c_val", "g_val", ("pick",)) if d2.height >= 10 else np.nan
        ci_ho = boot(d2, lambda b: pr(b, "c_val", "g_val", ("pick",))) if d2.height >= 10 else (np.nan, np.nan)
        if np.isnan(r_ho):
            rep = "n/a"
        elif np.sign(r_ho) == np.sign(r_tr) and (ci_ho[0] > 0 or ci_ho[1] < 0):
            rep = "yes"
        elif np.sign(r_ho) == np.sign(r_tr):
            rep = "direction"
        else:
            rep = "no"
        # beats official
        off = OFFICIAL[q]
        if d.drop_nulls(off).height < 30:
            off = "forty"
        do = d.drop_nulls([off, "ngs_athleticism_score"])
        ext = ("pick", off, "ngs_athleticism_score")
        r_add = pr(do, "c_val", "g_val", ext)
        ci_add = boot(do, lambda b: pr(b, "c_val", "g_val", ext))
        r_tr_c = pr(do, "c_val", "g_val", ("pick",))       # tracked, same sample
        r_off_c = pr(do, off, "g_val", ("pick",))           # official, same sample
        r_ngs_c = pr(do, "ngs_athleticism_score", "g_val", ("pick",))
        beats = "yes" if (ci_add[0] > 0 or ci_add[1] < 0) and np.sign(r_add) == np.sign(r_sp) else "no"
        rows.append(dict(group=g, quality=q, n=n, rel_combine=rc, n_rel_c=rel_c[(q, g)][1], rel_game=rg,
                         n_rel_g=rel_g[(q, g)][1], r_raw=r_raw, r_raw_lo=ci_raw[0], r_raw_hi=ci_raw[1],
                         r_dis_raw=r_raw / att, r_size=r_sz, r_sp=r_sp, r_sp_lo=ci_sp[0], r_sp_hi=ci_sp[1],
                         r_dis_sp=r_sp / att, r_dis_sp_lo=ci_sp[0] / att, r_dis_sp_hi=ci_sp[1] / att,
                         n_train=d1.height, r_train=r_tr, n_hold=d2.height, r_hold=r_ho, r_hold_lo=ci_ho[0],
                         r_hold_hi=ci_ho[1], holdout=rep, official=off, n_off=do.height, r_off_same=r_off_c,
                         r_ngs_same=r_ngs_c, r_trk_same=r_tr_c, r_add=r_add, r_add_lo=ci_add[0], r_add_hi=ci_add[1],
                         beats_official=beats))
        print(f"{g} {q:9s} n={n:3d} relC={rc:.2f} relG={rg:.2f} r={r_raw:+.2f} r_sz={r_sz:+.2f} r_sp={r_sp:+.2f} "
              f"[{ci_sp[0]:+.2f},{ci_sp[1]:+.2f}] dis={r_sp / att:+.2f} | 23-24 {r_tr:+.2f} (n{d1.height}) 25 {r_ho:+.2f} "
              f"(n{d2.height}) {rep} | vs {off}: trk {r_tr_c:+.2f} off {r_off_c:+.2f} ngs {r_ngs_c:+.2f} add {r_add:+.2f} "
              f"[{ci_add[0]:+.2f},{ci_add[1]:+.2f}] {beats}")

tab = pl.DataFrame(rows)
tab.write_csv(f"docs/handoffs/signal_a_table{SUFFIX}.csv", float_precision=3)
print("\nrows:", tab.height)
