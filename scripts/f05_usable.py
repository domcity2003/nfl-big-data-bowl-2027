"""FINAL step 5: make it usable (docs/preregistration.md section 9).
Run: .venv/Scripts/python.exe scripts/f05_usable.py   (after f01-f04)
1. Scouting lines in football units (bootstrap 95% CI, 2,000):
   - game top speed (mph) per 1 mph of tracked Combine top speed, per group and pooled (group fixed effects);
     same for the official forty (game mph per 0.1 s faster forty) for comparison.
   - DL: game peak acceleration (yd/s^2) per 1 SD of the tracked multi-drill composite, beyond 10-yd split + NGS.
2. Trust table: one row per group x quality (reliability, transfer, robustness, beyond official -> verdict).
3. Case studies: players where tracked Combine top speed and the official forty disagree (|z| > 1 after class) and
   what their games showed; plus the overall "who did games side with" count.
   Deviation from the pre-registration: the DL-acceleration cell did not transfer under the pre-registered statistic,
   so the case-study pool is the top-speed cells (DL, WR, DB; OL suggestive) instead of "WR top speed + DL accel".
4. Hero player (WR rule) and the curve data for the engine-curve figure.
Outputs: docs/handoffs/final_scouting.csv, final_trust_table.csv, final_case_studies.csv (3 rows + counts),
         data/parquet/final_case_pool.parquet, data/parquet/final_hero_curve.parquet.
"""
import sys

import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from b00_asprofile import V_LO, auc  # noqa: E402
from f00_common import GROUPS4, NGS, P, QNAME, QUALS, SEED, YDS_TO_MPH, boot_ci, design, load  # noqa: E402

rng = np.random.default_rng(SEED + 5)
cp_pos = pl.read_parquet(P + "clean_players.parquet").select("nfl_id", "combine_position").sort("nfl_id")
d0 = load()
grid = pl.read_csv("docs/handoffs/final_transfer_grid.csv")
rob = pl.read_csv("docs/handoffs/final_robustness.csv")


def slope(y, X, j=-1):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b[j]


# ---------------- 1. scouting lines ----------------
sc = []
ts = d0.filter(pl.col("quality") == "top_speed").drop_nulls(["x", "y", "combine_height", "combine_weight"])
ts = ts.with_columns((pl.col("x") * YDS_TO_MPH).alias("x_mph"), (pl.col("y") * YDS_TO_MPH).alias("y_mph"))
for g in GROUPS4 + ["POOLED"]:
    d = ts.filter(pl.col("combine_position").is_in(GROUPS4)) if g == "POOLED" else ts.filter(pl.col("combine_position") == g)
    gd = []
    if g == "POOLED":
        for gg in GROUPS4[1:]:
            d = d.with_columns((pl.col("combine_position") == gg).cast(pl.Float64).alias(f"is_{gg}"))
            gd.append(f"is_{gg}")
    X = np.column_stack([design(d, extra=tuple(gd)), d["x_mph"].to_numpy()])
    y = d["y_mph"].to_numpy()
    b = slope(y, X)
    lo, hi = boot_ci(len(y), lambda i: slope(y[i], X[i]), rng)
    # official forty for comparison: game mph per 0.1 s FASTER forty
    Xo = np.column_stack([design(d, extra=tuple(gd)), -d["forty"].to_numpy() * 10])
    bo = slope(y, Xo)
    lo_o, hi_o = boot_ci(len(y), lambda i: slope(y[i], Xo[i]), rng)
    sc.append(dict(line="top_speed", group=g, n=d.height, unit="game mph per 1 mph tracked Combine top speed",
                   estimate=b, lo=lo, hi=hi, combine_mean_mph=float(d["x_mph"].mean()), game_mean_mph=float(d["y_mph"].mean()),
                   combine_sd_mph=float(d["x_mph"].std()), game_sd_mph=float(d["y_mph"].std()),
                   official_unit="game mph per 0.1 s faster official forty", official_estimate=bo, official_lo=lo_o,
                   official_hi=hi_o))
    print(f"top speed {g}: {b:+.2f} mph per mph [{lo:+.2f},{hi:+.2f}] n={d.height} | forty: {bo:+.2f} mph per 0.1 s "
          f"[{lo_o:+.2f},{hi_o:+.2f}] | combine {d['x_mph'].mean():.1f} mph, game {d['y_mph'].mean():.1f} mph")

for stat, lab in (("g_val", "max (primary)"), ("g_p90", "p90 (sensitivity)")):
    dd = load(stat=stat).filter((pl.col("combine_position") == "DL") & (pl.col("quality") == "accel")).drop_nulls(
        ["x", "y", "ten_yd_split", "combine_height", "combine_weight"] + NGS)
    xs = (dd["x"] - dd["x"].mean()) / dd["x"].std()
    X = np.column_stack([design(dd, extra=("ten_yd_split",) + tuple(NGS)), xs.to_numpy()])
    y = dd["y"].to_numpy()
    b = slope(y, X)
    lo, hi = boot_ci(len(y), lambda i: slope(y[i], X[i]), rng)
    sc.append(dict(line=f"dl_accel_beyond_10yd_{stat}", group="DL", n=dd.height,
                   unit=f"game peak accel (yd/s2, {lab}) per 1 SD tracked multi-drill acceleration, beyond 10-yd split + NGS + size + pick",
                   estimate=b, lo=lo, hi=hi, game_mean_mph=float(y.mean()), game_sd_mph=float(y.std())))
    print(f"DL accel beyond 10-yd [{lab}]: {b:+.3f} yd/s2 per SD [{lo:+.3f},{hi:+.3f}] n={dd.height}, game SD {y.std():.2f}")
pl.DataFrame(sc).write_csv("docs/handoffs/final_scouting.csv", float_precision=4)

# ---------------- 2. trust table ----------------
tt = grid.filter(pl.col("primary")).join(rob.drop("n", "r"), on=["group", "quality"])
tt = tt.with_columns(
    robust=((pl.col("loco_min") * pl.col("r_partial").sign() > 0) & (pl.col("r_floor200") * pl.col("r_partial").sign() > 0)
            & (pl.col("r_nopick") * pl.col("r_partial").sign() > 0)))
tt = tt.with_columns(
    trust=pl.when((pl.col("verdict") == "transfers") & pl.col("robust")).then(pl.lit("trust"))
    .when(pl.col("verdict").is_in(["transfers", "suggestive"])).then(pl.lit("use with care"))
    .otherwise(pl.lit("do not trust (no transfer)")),
    quality_name=pl.col("quality").replace_strict(QNAME))
# fragility flag (one rule for all cells, written after the frozen run showed WR turning failing it): a "trust" cell
# that is not top speed is downgraded to "use with care" if its game-p90 sensitivity CI includes 0. Top speed is exempt
# because its p90 measures how often a player runs fast (role), not capacity (see analysis.md section 4).
tt = tt.with_columns(trust=pl.when((pl.col("trust") == "trust") & (pl.col("quality") != "top_speed")
                                   & (pl.col("lo_p90") <= 0) & (pl.col("hi_p90") >= 0))
                     .then(pl.lit("use with care (p90 sensitivity CI includes 0)")).otherwise(pl.col("trust")))
tt = tt.select("group", "quality", "quality_name", "n", "rel_combine", "rel_game", "r_partial", "r_lo", "r_hi", "q_bh",
               "verdict", "robust", "holdout_same_sign", "r_p90", "official", "r_trk_same", "r_off_same", "r_add",
               "r_add_lo", "r_add_hi", "beyond_official", "trust")
tt.write_csv("docs/handoffs/final_trust_table.csv", float_precision=3)
with pl.Config(tbl_rows=30, tbl_cols=12, float_precision=2, tbl_width_chars=200):
    print(tt.select("group", "quality", "rel_combine", "rel_game", "r_partial", "verdict", "robust", "beyond_official", "trust"))

# ---------------- 3. case studies ----------------
def zres(v, X):
    b, *_ = np.linalg.lstsq(X, v, rcond=None)
    r = v - X @ b
    return r / r.std()


pool = []
for g in GROUPS4:
    d = ts.filter(pl.col("combine_position") == g).drop_nulls("forty")
    Xc = np.column_stack([np.ones(d.height), d["forty"].to_numpy()] +
                         [(d["draft_class"] == c).cast(pl.Float64).to_numpy() for c in (2024, 2025)])
    z_trk = zres(d["x"].to_numpy(), Xc)                         # tracked top speed beyond what the forty says
    Xg = np.column_stack([design(d), d["forty"].to_numpy()])
    z_game = zres(d["y"].to_numpy(), Xg)                         # game top speed beyond forty + size + class + pick
    pool.append(d.select("nfl_id", "display_name", "combine_position", "draft_class", "draft_overall_pick", "forty",
                         "n_plays", pl.col("x_mph").alias("combine_top_mph"), pl.col("y_mph").alias("game_top_mph"))
                .with_columns(pl.Series("z_track_vs_forty", z_trk), pl.Series("z_game_vs_forty", z_game)))
pool = pl.concat(pool)
pool.write_parquet(P + "final_case_pool.parquet")
dis = pool.filter(pl.col("z_track_vs_forty").abs() > 1)
agree = (dis["z_track_vs_forty"].sign() == dis["z_game_vs_forty"].sign())
print(f"\nPlayers where tracked top speed and the forty disagree by > 1 SD: {dis.height}; games sided with tracking in "
      f"{int(agree.sum())} ({agree.mean():.0%}); by group:")
print(dis.with_columns(agree=agree).group_by("combine_position").agg(pl.len(), pl.col("agree").sum()).sort("combine_position"))
cand = (dis.filter((pl.col("n_plays") >= 200) & (pl.col("z_track_vs_forty").sign() == pl.col("z_game_vs_forty").sign()))
        .with_columns((pl.col("z_track_vs_forty") * pl.col("z_game_vs_forty")).alias("score")).sort("score", descending=True))
with pl.Config(tbl_rows=15, tbl_cols=12, float_precision=2, tbl_width_chars=200):
    print(cand.head(10))
    print("counter-cases (games sided with the forty):")
    print(dis.filter((pl.col("n_plays") >= 200) & (pl.col("z_track_vs_forty").sign() != pl.col("z_game_vs_forty").sign()))
          .sort(pl.col("z_track_vs_forty").abs(), descending=True).head(5))
# pick: best per group (DL, WR, DB first), max 3
picks = []
for g in ["WR", "DL", "DB", "OL"]:
    c = cand.filter(pl.col("combine_position") == g)
    if c.height and len(picks) < 3:
        picks.append(c.head(1))
cs = pl.concat(picks)
cs = cs.with_columns(pl.lit(dis.height).alias("pool_disagree_n"), pl.lit(int(agree.sum())).alias("pool_games_sided_tracking"))
cs.write_csv("docs/handoffs/final_case_studies.csv", float_precision=3)

# ---------------- 4. hero player ----------------
# engine-curve profiles: Combine from b03 (no sampling), games from f01 (100 draws x 100 plays), all-plays fit from b04
cprof = pl.read_parquet(P + "sigb_combine_profiles.parquet").select("nfl_id", "c_r2", "c_a0", "c_v0", "c_smax")
gprof = pl.read_parquet(P + "final_game_profiles.parquet")
allp = pl.read_parquet(P + "sigb_profiles.parquet").select("nfl_id", "gall_a0", "gall_v0")
prof = (cp_pos.join(cprof, on="nfl_id", how="left").join(gprof, on="nfl_id", how="left").join(allp, on="nfl_id", how="left")
        .with_columns(pl.col("combine_position").replace_strict(V_LO, default=2.5, return_dtype=pl.Float64).alias("vlo")))


def cap(r):
    """capacity used = area under the game line / area under the Combine line over [V_LO, min(game top bin, Combine max)]"""
    vals = [r[k] for k in ("vlo", "g_vtop", "c_smax", "g_a0", "g_v0", "c_a0", "c_v0")]
    if any(v is None or not np.isfinite(v) for v in vals):
        return None
    lo, hi = r["vlo"], min(r["g_vtop"], r["c_smax"])
    num, den = auc(r["g_a0"], r["g_v0"], lo, hi), auc(r["c_a0"], r["c_v0"], lo, hi)
    return num / den if (den and den > 0 and np.isfinite(num)) else None


prof = prof.with_columns(pl.Series("cap_auc", [cap(r) for r in prof.iter_rows(named=True)], dtype=pl.Float64)).sort("nfl_id")
w = ts.filter(pl.col("combine_position") == "WR")
Xw = np.column_stack([design(w), w["x"].to_numpy()])
bw, *_ = np.linalg.lstsq(Xw, w["y"].to_numpy(), rcond=None)
res = w["y"].to_numpy() - Xw @ bw
w = w.with_columns(pl.Series("ts_resid_sd", res / res.std()))
h = (w.join(prof.select("nfl_id", "c_r2", "g_r2", "cap_auc", "c_a0", "c_v0", "g_a0", "g_v0", "c_smax", "gall_a0", "gall_v0"),
            on="nfl_id")
     .filter((pl.col("reg_plays") >= 300) & (pl.col("c_r2") >= 0.8) & (pl.col("g_r2") >= 0.8)
             & (pl.col("ts_resid_sd").abs() < 0.5)))
med = prof.filter(pl.col("combine_position") == "WR")["cap_auc"].median()
h = h.with_columns((pl.col("cap_auc") - med).abs().alias("cap_dist"))
print(f"\nHero candidates (WR median capacity used {med:.2f}):")
with pl.Config(tbl_rows=15, tbl_cols=14, float_precision=2, tbl_width_chars=220):
    print(h.select("display_name", "draft_class", "draft_overall_pick", "reg_plays", "x_mph", "y_mph", "ts_resid_sd",
                   "c_r2", "g_r2", "cap_auc", "cap_dist").sort("reg_plays", descending=True))
# rule: capacity-used within 0.10 of the WR median, then most REG plays
hh = h.filter(pl.col("cap_dist") <= 0.10).sort("reg_plays", descending=True)
hero = (hh if hh.height else h.sort("cap_dist")).row(0, named=True)
hid = hero["nfl_id"]
print("HERO:", hero["display_name"], hid)

# combine points: best tangential a per 0.2 yd/s bin over clean Forty attempts (b03 method)
glitch = pl.read_parquet(P + "clean_forty_attempts.parquet").select("event_id", "start_glitch")
ct = (pl.read_parquet(P + "combine_tracking.parquet")
      .filter((pl.col("nfl_id") == hid) & (pl.col("drill_name") == "FORTY_YARD_DASH") & (pl.col("entity_type") == "PLAYER"))
      .join(glitch, on="event_id", how="left").filter(~pl.col("start_glitch").fill_null(False)).sort("event_id", "time")
      .with_columns(ss=pl.col("s").rolling_mean(3, center=True).over("event_id"))
      .with_columns(a=((pl.col("ss").shift(-1) - pl.col("ss").shift(1)) / 0.2).over("event_id")))
cpts = []
for (eid,), gq in ct.group_by("event_id"):
    ss, a = gq["ss"].to_numpy(), gq["a"].to_numpy()
    ok = np.isfinite(ss) & np.isfinite(a)
    imax = int(np.nanargmax(np.where(ok, ss, -1)))
    m = ok & (np.arange(len(ss)) <= imax) & (ss >= V_LO["WR"])
    cpts.append(pl.DataFrame({"v": ss[m], "a": a[m]}))
cpts = (pl.concat(cpts).with_columns(bin=(pl.col("v") / 0.2).floor()).group_by("bin").agg(pl.col("a").max())
        .with_columns(v=(pl.col("bin") + 0.5) * 0.2).sort("v"))
gb = pl.read_parquet(P + "sigb_game_bins.parquet").filter(pl.col("nfl_id") == hid)
gpts = (gb.group_by("bin").agg(n=pl.col("n").sum(), a=pl.concat_list("a1", "a2").list.explode(keep_nulls=False, empty_as_null=False).top_k(2))
        .filter(pl.col("n") >= 5).with_columns(v=(pl.col("bin").cast(pl.Float64) + 0.5) * 0.2)
        .filter(pl.col("v") >= V_LO["WR"]).explode("a").sort("v"))
vgrid = np.round(np.arange(0, 12.01, 0.1), 2)


def line(a0, v0, src, kind):
    return pl.DataFrame({"source": src, "kind": kind, "v": vgrid, "a": np.clip(a0 * (1 - vgrid / v0), 0, None)})


curve = pl.concat([
    cpts.select(pl.lit("combine").alias("source"), pl.lit("points").alias("kind"), "v", "a"),
    gpts.select(pl.lit("games_all_REG_plays").alias("source"), pl.lit("points").alias("kind"), "v", "a"),
    line(hero["c_a0"], hero["c_v0"], "combine", "fit"),
    line(hero["g_a0"], hero["g_v0"], "games_fixed100x100", "fit"),
    line(hero["gall_a0"], hero["gall_v0"], "games_all_REG_plays", "fit"),
], how="vertical_relaxed").with_columns(pl.lit(hid).alias("nfl_id"), pl.lit(hero["display_name"]).alias("display_name"))
curve.write_parquet(P + "final_hero_curve.parquet")
print(f"hero curve rows {curve.height}; combine a0 {hero['c_a0']:.2f} v0 {hero['c_v0']:.2f} | game a0 {hero['g_a0']:.2f} "
      f"v0 {hero['g_v0']:.2f} | all-plays a0 {hero['gall_a0']:.2f} v0 {hero['gall_v0']:.2f} | combine top "
      f"{hero['x_mph']:.1f} mph, game top {hero['y_mph']:.1f} mph, REG plays {hero['reg_plays']}, cap {hero['cap_auc']:.2f}")
