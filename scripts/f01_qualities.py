"""FINAL step 1: one table of Combine and game values for the six pre-registered qualities, plus reliabilities.
Run from the project folder: .venv/Scripts/python.exe scripts/f01_qualities.py
Needs (upstream, unchanged): a02_features.py -> siga_combine_attempts, siga_game_plays;
                             b02/b03 -> sigb_game_bins, sigb_combine_profiles, sigb_combine_attempts;
                             03/04 -> clean_forty_attempts, clean_players.
Definitions: docs/preregistration.md (sections 1-3, and Deviation 7). Summary:
  Q1 top_speed  Forty max speed (mean of clean attempts) | game: max over a fixed 100-play sample, mean of R draws
  Q2 a0         Combine in-situ A-S intercept (b03)       | game: A-S intercept on the 100-play envelope, mean of R draws
  Q3 accel      multi-drill composite (z within drill x year x group)          | game: max over 100 plays, R draws
  Q4 accel_fly  composite, a_t at speed > 4 yd/s                               | same
  Q5 decel      composite, drills except the Forty                             | same
  Q6 cut        composite, a_n at speed > 1 yd/s, drills except the Forty      | same
  Game ceiling: play value set missing if top speed > 12.0 yd/s or an acceleration > 11.0 yd/s^2.
  Sensitivity statistic: p90 over the same samples (Q1, Q3-Q6).
DETERMINISM FIX (Gate 3 fix, Deviation 7): every table is sorted by (nfl_id, game_id, play_id) before a random number
is attached by row position, and R = 100 draws (was 5). The upstream row order (a02 writes it from a parallel
group_by) no longer matters, and the Monte Carlo noise of the game value is small. Game a0 is now computed here
(100 draws) instead of being read from b04 (5 draws).
Game reliability: two disjoint 100-play samples from odd vs even games, no Spearman-Brown (a max is not an average),
averaged over the R draws ("rel_game_max", the pre-registered floor); plus the reliability of the R-draw mean computed
inside the odd and even half pools ("rel_game_max_drawmean").
Outputs: data/parquet/final_player_qualities.parquet (long: player x quality), final_roles.parquet,
         final_game_draws.parquet (per-draw game values, for Monte Carlo SE), final_game_profiles.parquet (game A-S line);
         docs/handoffs/final_reliability.csv (summary only).
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from b00_asprofile import V_LO, fit_line  # noqa: E402

P = "data/parquet/"
SEED = 2027
K, R = 100, 100
GROUPS = ["DL", "OL", "WR", "DB", "TE"]
Q_SIMPLE = ["top_speed", "accel", "accel_fly", "decel", "cut"]
CEIL = {"top_speed": 12.0, "accel": 11.0, "accel_fly": 11.0, "decel": 11.0, "cut": 11.0}
KEYS = ["nfl_id", "game_id", "play_id"]
rng = np.random.default_rng(SEED)

cp = pl.read_parquet(P + "clean_players.parquet").sort("nfl_id")
pos = cp.select("nfl_id", "combine_position")


def sb(r, k=2.0):
    return k * r / (1 + (k - 1) * r) if np.isfinite(r) and r > -1 / (k - 1) else np.nan


def corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    return (np.corrcoef(a[m], b[m])[0, 1], int(m.sum())) if m.sum() >= 8 else (np.nan, int(m.sum()))


# =============================== Combine side ===============================
ca = pl.read_parquet(P + "siga_combine_attempts.parquet").sort("event_id")
glitch = pl.read_parquet(P + "clean_forty_attempts.parquet").select("event_id", "start_glitch")
ca = ca.join(glitch, on="event_id", how="left").with_columns(pl.col("start_glitch").fill_null(False))
comb, rel_c = [], {}

# Q1 top speed: raw yd/s, mean over clean Forty attempts (raw units kept for the scouting line; class dummies
# in every model absorb the 2025 processing shift).
f = ca.filter((pl.col("drill") == "FORTY_YARD_DASH") & ~pl.col("start_glitch")).drop_nulls("top_speed")
comb.append(f.group_by("nfl_id").agg(pl.col("top_speed").mean().alias("c_val"), pl.len().alias("c_n"))
            .with_columns(pl.lit("top_speed").alias("quality")))
att = (f.sort("nfl_id", "attempt", "event_id").group_by("nfl_id").agg(pl.col("top_speed").head(2))
       .filter(pl.col("top_speed").list.len() == 2).join(pos, on="nfl_id"))
for g in GROUPS:
    s = att.filter(pl.col("combine_position") == g)
    x = np.array(s["top_speed"].to_list())
    r, n = corr(x[:, 0], x[:, 1])
    rel_c[("top_speed", g)] = (sb(r), n)

# Q2 a0 (SIGNAL-B pooled profile); reliability = attempt-to-attempt r of per-attempt a0, Spearman-Brown to 2
bp = pl.read_parquet(P + "sigb_combine_profiles.parquet").sort("nfl_id")
comb.append(bp.select("nfl_id", pl.col("c_a0").alias("c_val"), pl.col("c_n_att").cast(pl.UInt32).alias("c_n"))
            .filter(pl.col("c_val").is_not_nan()).with_columns(pl.lit("a0").alias("quality")))
ba = pl.read_parquet(P + "sigb_combine_attempts.parquet").filter(pl.col("a0").is_not_nan()).sort("nfl_id", "attempt", "event_id")
ba2 = ba.sort("nfl_id", "attempt").group_by("nfl_id", "combine_position").agg(pl.col("a0").head(2)).filter(
    pl.col("a0").list.len() == 2)
for g in GROUPS:
    s = ba2.filter(pl.col("combine_position") == g)
    x = np.array(s["a0"].to_list())
    r, n = corr(x[:, 0], x[:, 1])
    rel_c[("a0", g)] = (sb(r), n)

# Q3-Q6 composites (SIGNAL-A definition, unchanged)
for q in ["accel", "accel_fly", "decel", "cut"]:
    a = ca.drop_nulls(q).filter(pl.col(q).is_finite())
    if q in ("decel", "cut"):
        a = a.filter(pl.col("drill") != "FORTY_YARD_DASH")
    cell = ["drill", "draft_year", "combine_position"]
    a = (a.with_columns(pl.len().over(cell).alias("ncell")).filter(pl.col("ncell") >= 8)
         .with_columns(((pl.col(q) - pl.col(q).mean().over(cell)) / pl.col(q).std().over(cell)).clip(-4, 4).alias("z")))
    pdz = a.group_by("nfl_id", "combine_position", "drill").agg(pl.col("z").mean())
    pv = (pdz.group_by("nfl_id").agg(pl.col("z").mean().alias("c_val"), pl.len().cast(pl.UInt32).alias("c_n"))
          .filter(pl.col("c_n") >= 3))
    comb.append(pv.with_columns(pl.lit(q).alias("quality")))
    half = (pdz.sort("nfl_id", "drill").with_columns((pl.int_range(pl.len()).over("nfl_id") % 2).alias("h"))
            .group_by("nfl_id", "combine_position", "h").agg(pl.col("z").mean())
            .pivot(on="h", index=["nfl_id", "combine_position"], values="z").drop_nulls())
    for g in GROUPS:
        s = half.filter(pl.col("combine_position") == g)
        r, n = corr(s["0"], s["1"])
        rel_c[(q, g)] = (sb(r), n)
comb = pl.concat([c.select("nfl_id", "quality", "c_val", "c_n") for c in comb])


# =============================== Game side: per-play maxima (Q1, Q3-Q6) ===============================
raw = pl.read_parquet(P + "siga_game_plays.parquet")
n_ceiled = {q: int(raw.filter(pl.col(q) > c).height) for q, c in CEIL.items()}
gp = raw
for q, c in CEIL.items():
    gp = gp.with_columns(pl.when(pl.col(q) <= c).then(pl.col(q)).otherwise(None).alias(q))
gp = gp.sort(KEYS)                                   # deterministic order BEFORE any positional random draw
print("plays removed by the plausibility ceiling:", n_ceiled, "of", gp.height)

roles = (gp.join(pos, on="nfl_id").group_by("nfl_id").agg(
    edge_share=(pl.col("lined_up_position") == "EDGE").mean(),
    tackle_share=(pl.col("lined_up_position") == "T").mean(),
    slot_share=(pl.col("lined_up_position") == "SLOT_WR").mean(),
    cb_share=(pl.col("lined_up_position") == "CB").mean(),
    reg_plays_snap=pl.len()).sort("nfl_id"))
roles.write_parquet(P + "final_roles.parquet")

gp = gp.with_columns((pl.col("game_id").rank("dense").over("nfl_id") % 2).alias("half"))
nplays = gp.group_by("nfl_id").len().rename({"len": "n_plays"}).sort("nfl_id")
gk = gp.join(nplays.filter(pl.col("n_plays") >= K), on="nfl_id", how="semi").sort(KEYS)
hn = gk.group_by("nfl_id", "half").len().pivot(on="half", index="nfl_id", values="len").fill_null(0)
both = hn.filter((pl.col("0") >= K) & (pl.col("1") >= K)).select("nfl_id")
gkb = gk.join(both, on="nfl_id", how="semi").sort(KEYS)
AGG = [pl.col(q).max().alias(q) for q in Q_SIMPLE] + [pl.col(q).quantile(0.9).alias(q + "_p90") for q in Q_SIMPLE]
full_d, half_d = [], []
for b in range(R):
    s = (gk.with_columns(pl.Series("u", rng.random(gk.height)))
         .with_columns(pl.col("u").rank("ordinal").over("nfl_id").alias("rk")).filter(pl.col("rk") <= K))
    full_d.append(s.group_by("nfl_id").agg(AGG).with_columns(pl.lit(b).alias("draw")))
    h = (gkb.with_columns(pl.Series("u", rng.random(gkb.height)))
         .with_columns(pl.col("u").rank("ordinal").over("nfl_id", "half").alias("rk")).filter(pl.col("rk") <= K))
    half_d.append(h.group_by("nfl_id", "half").agg(AGG).with_columns(pl.lit(b).alias("draw")))
full_d = pl.concat(full_d).sort("nfl_id", "draw")
half_d = pl.concat(half_d).sort("nfl_id", "half", "draw")


def rel_by_group(df, col, per_draw):
    """Odd vs even half correlation per group. per_draw=True: mean over draws of the single-sample r (pre-registered
    floor). per_draw=False: r between the two halves' draw-means."""
    if per_draw:
        w = df.pivot(on="half", index=["nfl_id", "draw"], values=col).drop_nulls().join(pos, on="nfl_id")
        r = w.group_by("combine_position", "draw").agg(pl.corr("0", "1").alias("r"), pl.len().alias("n"))
        out = {}
        for g in GROUPS:
            rg = r.filter(pl.col("combine_position") == g)
            out[g] = (float(rg["r"].mean()) if rg.height else np.nan, int(rg["n"].max()) if rg.height else 0)
        return out
    m = df.group_by("nfl_id", "half").agg(pl.col(col).mean())
    w = m.pivot(on="half", index="nfl_id", values=col).drop_nulls().join(pos, on="nfl_id")
    return {g: corr(w.filter(pl.col("combine_position") == g)["0"], w.filter(pl.col("combine_position") == g)["1"])
            for g in GROUPS}


rel_g, rel_gm, rel_g90 = {}, {}, {}
for q in Q_SIMPLE:
    a_, m_, p_ = rel_by_group(half_d, q, True), rel_by_group(half_d, q, False), rel_by_group(half_d, q + "_p90", True)
    for g in GROUPS:
        rel_g[(q, g)], rel_gm[(q, g)], rel_g90[(q, g)] = a_[g], m_[g], p_[g]

gm = full_d.group_by("nfl_id").agg([pl.col(q).mean() for q in Q_SIMPLE] + [pl.col(q + "_p90").mean() for q in Q_SIMPLE])
game = pl.concat([gm.select("nfl_id", pl.lit(q).alias("quality"), pl.col(q).alias("g_val"), pl.col(q + "_p90").alias("g_p90"))
                  for q in Q_SIMPLE])
draws_long = pl.concat([full_d.select("nfl_id", "draw", pl.lit(q).alias("quality"), pl.col(q).alias("value"))
                        for q in Q_SIMPLE])

# =============================== Game side: a0 (engine-curve intercept, Q2) ===============================
gb = pl.read_parquet(P + "sigb_game_bins.parquet").select("nfl_id", "game_id", "play_id", "bin", "n", "a1", "a2")
vlo = pos.with_columns(pl.col("combine_position").replace_strict(V_LO, default=2.5, return_dtype=pl.Float64).alias("vlo"))
plays = gb.select(KEYS).unique().sort(KEYS)
pc = plays.group_by("nfl_id").len()
plays = (plays.join(pc.filter(pl.col("len") >= K), on="nfl_id", how="semi").sort(KEYS)
         .with_columns((pl.col("game_id").rank("dense").over("nfl_id") % 2).alias("half")))
hc = plays.group_by("nfl_id", "half").len().pivot(on="half", index="nfl_id", values="len").fill_null(0)
playsb = plays.join(hc.filter((pl.col("0") >= K) & (pl.col("1") >= K)).select("nfl_id"), on="nfl_id", how="semi").sort(KEYS)


def fit_profiles(sel, keys):
    """sel: chosen plays (KEYS + extra keys). Envelope = top-2 a per 0.2 yd/s bin (bins with >= 5 frames, from the
    group's lower speed limit), then the b00 line fit (min 8 points), as in b04."""
    sub = gb.join(sel, on=KEYS, how="inner")
    env = (sub.group_by(keys + ["bin"])
           .agg(n=pl.col("n").sum(), a=pl.concat_list("a1", "a2").list.explode(keep_nulls=False, empty_as_null=False).top_k(2))
           .filter(pl.col("n") >= 5).with_columns(v=(pl.col("bin").cast(pl.Float64) + 0.5) * 0.2)
           .join(vlo.select("nfl_id", "vlo"), on="nfl_id").filter(pl.col("v") >= pl.col("vlo"))
           .explode("a").sort(keys + ["v", "a"]))
    out = []
    for k, e in env.partition_by(keys, as_dict=True, maintain_order=True).items():
        f = fit_line(e["v"].to_numpy(), e["a"].to_numpy(), min_pts=8) or {}
        out.append(dict(zip(keys, k), a0=f.get("a0", np.nan), v0=f.get("v0", np.nan), r2=f.get("r2", np.nan),
                        vtop=float(e["v"].max())))
    return pl.DataFrame(out).with_columns(pl.col(pl.Float64).fill_nan(None))


a0_full, a0_half = [], []
for b in range(R):
    sel = (plays.with_columns(pl.Series("u", rng.random(plays.height)))
           .with_columns(pl.col("u").rank("ordinal").over("nfl_id").alias("rk")).filter(pl.col("rk") <= K).select(KEYS))
    a0_full.append(fit_profiles(sel, ["nfl_id"]).with_columns(pl.lit(b).alias("draw")))
    selh = (playsb.with_columns(pl.Series("u", rng.random(playsb.height)))
            .with_columns(pl.col("u").rank("ordinal").over("nfl_id", "half").alias("rk")).filter(pl.col("rk") <= K)
            .select(KEYS + ["half"]))
    a0_half.append(fit_profiles(selh, ["nfl_id", "half"]).with_columns(pl.lit(b).alias("draw")))
    if b % 20 == 0:
        print("a0 draw", b, flush=True)
a0_full = pl.concat(a0_full).sort("nfl_id", "draw")
a0_half = pl.concat(a0_half).sort("nfl_id", "half", "draw")
gprof = a0_full.group_by("nfl_id").agg(g_a0=pl.col("a0").mean(), g_v0=pl.col("v0").mean(), g_r2=pl.col("r2").mean(),
                                       g_vtop=pl.col("vtop").median(), g_ndraws=pl.col("a0").count()).sort("nfl_id")
gprof.write_parquet(P + "final_game_profiles.parquet")
game = pl.concat([game, gprof.select("nfl_id", pl.lit("a0").alias("quality"), pl.col("g_a0").alias("g_val"),
                                     pl.lit(None, dtype=pl.Float64).alias("g_p90")).drop_nulls("g_val")])
draws_long = pl.concat([draws_long, a0_full.select("nfl_id", "draw", pl.lit("a0").alias("quality"), pl.col("a0").alias("value"))])
draws_long.sort("quality", "nfl_id", "draw").write_parquet(P + "final_game_draws.parquet")
ra, ram = rel_by_group(a0_half, "a0", True), rel_by_group(a0_half, "a0", False)
for g in GROUPS:
    rel_g[("a0", g)], rel_gm[("a0", g)], rel_g90[("a0", g)] = ra[g], ram[g], (np.nan, 0)

# =============================== assemble ===============================
pq = (comb.join(game, on=["nfl_id", "quality"], how="full", coalesce=True)
      .join(cp.select("nfl_id", "display_name", "combine_position", "draft_class", "combine_height", "combine_weight",
                      "log_pick", "undrafted", "draft_overall_pick", "forty", "ten_yd_split", "three_cone",
                      "short_shuttle", "vertical", "broad_jump", "ngs_athleticism_score",
                      "ngs_college_production_score", "reg_plays"), on="nfl_id")
      .join(nplays, on="nfl_id", how="left").join(roles.drop("reg_plays_snap"), on="nfl_id", how="left")
      .sort("quality", "nfl_id"))
pq.write_parquet(P + "final_player_qualities.parquet")

rows = []
for q in ["top_speed", "a0", "accel", "accel_fly", "decel", "cut"]:
    for g in GROUPS:
        rows.append(dict(quality=q, group=g, rel_combine=rel_c[(q, g)][0], n_rel_combine=rel_c[(q, g)][1],
                         rel_game_max=rel_g[(q, g)][0], n_rel_game=rel_g[(q, g)][1],
                         rel_game_max_drawmean=rel_gm[(q, g)][0], rel_game_p90=rel_g90[(q, g)][0]))
rel = pl.DataFrame(rows)
rel.write_csv("docs/handoffs/final_reliability.csv", float_precision=3)
with pl.Config(tbl_rows=40, float_precision=2):
    print(rel)
    print(pq.drop_nulls(["c_val", "g_val"]).group_by("quality", "combine_position").len().sort("quality", "combine_position"))
