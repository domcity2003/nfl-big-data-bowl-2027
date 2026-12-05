"""SIGNAL-C step 3: does a Combine tracking trait predict who improves from NFL year 1 to year 2?
Run: .venv/Scripts/python.exe scripts/c03_development.py   (after c01, c02)

Design
- Outcomes per player x career year (REG): DL get-off (s), DL pressure rate, OL pressure-allowed rate,
  WR route-adjusted separation (yd), in-game top speed (p95 of per-play peak, yd/s), in-game accel (p90 of per-play
  peak tangential ds/dt, yd/s2). Rates/means are empirical-Bayes shrunk within outcome x career year.
- Transition year1 -> year2 for classes 2023 (2023->2024) and 2024 (2024->2025); class 2023 also year2 -> year3.
- Eligibility: >= FLOOR outcome snaps (plays for movement) in BOTH seasons. Main floor 50, sensitivity 100.
- Baseline model: y2 ~ y1(shrunk) + class + log_pick + undrafted + weight + height (+ role share for DL/OL,
  + group dummies for movement outcomes, which pool all 5 groups). Trait added as within-group z-score.
- Effect = trait coefficient (outcome units per 1 SD of trait), i.e. change in year 2 at the same year-1 level.
  95% CI by player bootstrap (2,000). Beats baseline = LOO-CV R2 gain > 0 AND CI excludes 0.
- Beyond official: same model plus forty, vertical, broad jump, NGS athleticism (median-imputed + missing flags).
Outputs: data/parquet/sigc_dev_panel.parquet, docs/handoffs/signal_c_results.csv (derived summary only),
         figures/draft_signal_c.png
"""
import sys
import numpy as np
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FLOOR = int(sys.argv[1]) if len(sys.argv) > 1 else 50
B = 2000
rng = np.random.default_rng(2027)

cp = pl.read_parquet("data/parquet/clean_players.parquet")
tr = pl.read_parquet("data/parquet/sigc_combine_traits.parquet").drop("combine_position")
so = pl.read_parquet("data/parquet/sigc_season_outcomes.parquet")
mv = pl.read_parquet("data/parquet/sigc_season_movement.parquet")
pp = pl.read_parquet("data/parquet/player_play.parquet").select("game_id", "nfl_id", "lined_up_position")
games = pl.read_parquet("data/parquet/games.parquet").select("game_id", "season", "season_type")
role = (pp.join(games, on="game_id").filter(pl.col("season_type") == "REG").group_by("nfl_id")
        .agg((pl.col("lined_up_position") == "EDGE").mean().alias("edge_share"),
             (pl.col("lined_up_position") == "T").mean().alias("tackle_share")))

# ---------------- empirical Bayes shrinkage ----------------
RATE = {"dl_pressure", "ol_pressure_allowed"}
def shrink(df, name):
    d = df.with_columns((pl.col("sum") / pl.col("n")).alias("raw"))
    m = d["raw"].to_numpy(); n = d["n"].to_numpy().astype(float)
    if name in RATE:
        pbar = d["sum"].sum() / d["n"].sum(); se2 = pbar * (1 - pbar) / n
    else:
        sw2 = ((d["sumsq"] - d["sum"] ** 2 / d["n"]).sum()) / (d["n"] - 1).sum(); se2 = sw2 / n
    w = n / n.sum(); mu = np.sum(w * m)
    tau2 = max(np.sum(w * (m - mu) ** 2) - np.sum(w * se2), 1e-12)
    Bf = tau2 / (tau2 + se2)
    return d.with_columns(pl.Series("shr", mu + Bf * (m - mu)), pl.Series("rel", Bf))

parts = []
for (name, cy), g in so.filter(pl.col("n") >= 20).group_by("outcome", "career_year"):
    parts.append(shrink(g, name))
so_s = pl.concat(parts).select("nfl_id", "outcome", "career_year", "n", "raw", "shr", "rel")
mv_l = pl.concat([mv.select("nfl_id", "career_year", pl.col("n_plays").alias("n"), pl.col(c).alias("raw"), pl.col(c).alias("shr"),
                            pl.lit(1.0).alias("rel"), pl.lit(o).alias("outcome"))
                  for c, o in (("top_speed_p95", "game_top_speed"), ("accel_p90", "game_accel"))]).select(so_s.columns)
long = pl.concat([so_s, mv_l.with_columns(pl.col("career_year").cast(so_s["career_year"].dtype), pl.col("n").cast(so_s["n"].dtype))])

GROUP = {"dl_getoff": ["DL"], "dl_pressure": ["DL"], "ol_pressure_allowed": ["OL"], "wr_sep_adj": ["WR"],
         "game_top_speed": ["DB", "DL", "OL", "TE", "WR"], "game_accel": ["DB", "DL", "OL", "TE", "WR"]}
BETTER = {"dl_getoff": -1, "dl_pressure": 1, "ol_pressure_allowed": -1, "wr_sep_adj": 1, "game_top_speed": 1, "game_accel": 1}
UNIT = {"dl_getoff": "s", "dl_pressure": "rate", "ol_pressure_allowed": "rate", "wr_sep_adj": "yd", "game_top_speed": "yd/s", "game_accel": "yd/s2"}
TRAITS = ["z_top_speed", "z_fly30", "z_accel_p90", "z_rep_incons"]
OFFICIAL = ["forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "ngs_athleticism_score", "ngs_final_score"]

def panel(outcome, y1, y2, floor):
    a = long.filter((pl.col("outcome") == outcome) & (pl.col("career_year") == y1) & (pl.col("n") >= floor)).select("nfl_id", pl.col("shr").alias("y1"), pl.col("raw").alias("y1_raw"), pl.col("n").alias("n1"))
    b = long.filter((pl.col("outcome") == outcome) & (pl.col("career_year") == y2) & (pl.col("n") >= floor)).select("nfl_id", pl.col("shr").alias("y2"), pl.col("raw").alias("y2_raw"), pl.col("n").alias("n2"))
    d = (a.join(b, on="nfl_id").join(cp, on="nfl_id").join(tr, on="nfl_id", how="left").join(role, on="nfl_id", how="left")
         .filter(pl.col("combine_position").is_in(GROUP[outcome])))
    if d["undrafted"].sum() < 3:
        d = d.filter(~pl.col("undrafted"))
    # official measures z-scored within group (for the official rows and the beyond-official model)
    for c in OFFICIAL:
        d = d.with_columns(((pl.col(c) - pl.col(c).mean().over("combine_position")) / pl.col(c).std().over("combine_position")).alias(f"o_{c}"))
    return d.with_columns(pl.lit(outcome).alias("outcome"), pl.lit(f"{y1}->{y2}").alias("transition"))

def design(d, outcome, extra, lean=False):
    if lean:  # per-class / year-3 checks: too few players for the full control set
        cols = [np.ones(d.height), d["y1"].to_numpy(), d["log_pick"].to_numpy()]
        if len(GROUP[outcome]) > 1:
            for gname in GROUP[outcome][1:]: cols.append((d["combine_position"] == gname).cast(pl.Float64).to_numpy())
        return np.column_stack(cols)
    cols = [np.ones(d.height), d["y1"].to_numpy(), d["log_pick"].to_numpy(), d["combine_weight"].to_numpy().astype(float),
            d["combine_height"].to_numpy().astype(float)]
    if d["undrafted"].sum() >= 3: cols.append(d["undrafted"].cast(pl.Float64).to_numpy())
    if d["draft_class"].n_unique() > 1: cols.append((d["draft_class"] == 2024).cast(pl.Float64).to_numpy())
    if outcome.startswith("dl"): cols.append(d["edge_share"].fill_null(0).to_numpy())
    if outcome.startswith("ol"): cols.append(d["tackle_share"].fill_null(0).to_numpy())
    if len(GROUP[outcome]) > 1:
        for gname in GROUP[outcome][1:]: cols.append((d["combine_position"] == gname).cast(pl.Float64).to_numpy())
    for e in extra: cols.append(e)
    return np.column_stack(cols)

def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]

def loo_r2(X, y):
    H = X @ np.linalg.pinv(X.T @ X) @ X.T
    res = y - H @ y; loo = res / (1 - np.diag(H))
    return 1 - np.sum(loo ** 2) / np.sum((y - y.mean()) ** 2)

def official_block(d):
    ex = []
    for c in ["forty", "vertical", "broad_jump", "ngs_athleticism_score"]:
        v = d[f"o_{c}"].to_numpy().astype(float); miss = np.isnan(v)
        ex.append(np.where(miss, 0.0, v))
        if miss.any() and not miss.all(): ex.append(miss.astype(float))
    return ex

def fit_trait(d, outcome, tcol, beyond=False, lean=False):
    dd = d.filter(pl.col(tcol).is_not_null() & pl.col("combine_weight").is_not_null() & pl.col("combine_height").is_not_null())
    n = dd.height
    if n < (10 if lean else 15): return None
    y = dd["y2"].to_numpy(); t = dd[tcol].to_numpy().astype(float)
    base_extra = official_block(dd) if beyond else []
    X0 = design(dd, outcome, base_extra, lean); X1 = np.column_stack([X0, t])
    if n < X1.shape[1] + (5 if lean else 12): return None   # too few players per parameter: report as not estimable
    g = ols(X1, y)[-1]
    ids = dd["nfl_id"].to_numpy(); uid = np.unique(ids)
    idx_by = {u: np.where(ids == u)[0] for u in uid}
    bs = []
    for _ in range(B):
        s = np.concatenate([idx_by[u] for u in rng.choice(uid, len(uid))])
        try: bs.append(ols(X1[s], y[s])[-1])
        except Exception: pass
    lo, hi = np.percentile(bs, [2.5, 97.5])
    yc = y - dd["y1"].to_numpy()   # CV R2 on the CHANGE (same trait coefficient, interpretable R2)
    dcv = loo_r2(X1, yc) - loo_r2(X0, yc)
    return dict(n=n, effect=g, lo=lo, hi=hi, dcv=dcv, sd_change=np.std((dd["y2"] - dd["y1"]).to_numpy(), ddof=1))

rows, panels = [], []
for oc in GROUP:
    d = panel(oc, 1, 2, FLOOR)
    panels.append(d.select("nfl_id", "outcome", "transition", "combine_position", "draft_class", "y1", "y2", "y1_raw", "y2_raw", "n1", "n2"))
    d23 = panel(oc, 2, 3, FLOOR)
    # regression-to-the-mean check: raw change vs raw year-1, and vs shrunk year-1
    rr = np.corrcoef(d["y1_raw"], d["y2_raw"] - d["y1_raw"])[0, 1]; rs = np.corrcoef(d["y1"], d["y2"] - d["y1"])[0, 1]
    b1 = ols(design(d.drop_nulls(["combine_weight", "combine_height"]), oc, []), d.drop_nulls(["combine_weight", "combine_height"])["y2"].to_numpy())[1]
    print(f"\n=== {oc} (floor {FLOOR}) n y1->y2 = {d.height} (2023: {(d['draft_class']==2023).sum()}, 2024: {(d['draft_class']==2024).sum()}), y2->y3 n = {d23.height}")
    print(f"  RTM: r(raw y1, raw change) = {rr:+.2f}; r(shrunk y1, shrunk change) = {rs:+.2f}; slope y2 on shrunk y1 = {b1:.2f}")
    for tcol in TRAITS + [f"o_{c}" for c in OFFICIAL]:
        r = fit_trait(d, oc, tcol)
        if r is None:
            rows.append(dict(outcome=oc, trait=tcol, n=d.filter(pl.col(tcol).is_not_null()).height)); continue
        per = {}
        for cl in (2023, 2024):
            rc = fit_trait(d.filter(pl.col("draft_class") == cl), oc, tcol, lean=True)
            per[cl] = rc["effect"] if rc else np.nan
            per[f"n{cl}"] = rc["n"] if rc else d.filter((pl.col("draft_class") == cl) & pl.col(tcol).is_not_null()).height
        r23 = fit_trait(d23, oc, tcol, lean=True)
        rb = fit_trait(d, oc, tcol, beyond=True) if tcol in TRAITS else None
        rows.append(dict(outcome=oc, trait=tcol, unit=UNIT[oc], better=BETTER[oc], n=r["n"], effect=r["effect"], lo=r["lo"], hi=r["hi"],
                         dcv_r2=r["dcv"], sd_change=r["sd_change"], eff_2023=per[2023], n_2023=per["n2023"], eff_2024=per[2024], n_2024=per["n2024"],
                         eff_y23=r23["effect"] if r23 else np.nan, n_y23=r23["n"] if r23 else d23.filter(pl.col(tcol).is_not_null()).height,
                         beyond_eff=rb["effect"] if rb else np.nan, beyond_lo=rb["lo"] if rb else np.nan, beyond_hi=rb["hi"] if rb else np.nan,
                         beyond_dcv=rb["dcv"] if rb else np.nan))
        x = rows[-1]
        print(f"  {tcol:26s} n={x['n']:3d} eff={x['effect']:+.4f} [{x['lo']:+.4f},{x['hi']:+.4f}] dCV={x['dcv_r2']:+.3f} | 2023 {x['eff_2023']:+.4f} (n{x['n_2023']}) 2024 {x['eff_2024']:+.4f} (n{x['n_2024']}) | y2->3 {x['eff_y23']:+.4f} (n{x['n_y23']})"
              + (f" | beyond-official {x['beyond_eff']:+.4f} [{x['beyond_lo']:+.4f},{x['beyond_hi']:+.4f}] dCV={x['beyond_dcv']:+.3f}" if tcol in TRAITS else ""))

res = pl.DataFrame(rows, infer_schema_length=None)
res = res.with_columns(
    ((pl.col("lo") > 0) | (pl.col("hi") < 0)).alias("ci_excl0"),
    ((pl.col("dcv_r2") > 0) & ((pl.col("lo") > 0) | (pl.col("hi") < 0))).alias("beats_baseline"),
    ((pl.col("eff_2023").sign() == pl.col("eff_2024").sign())).alias("same_sign_classes"),
    (pl.col("effect") * pl.col("better") / pl.col("sd_change")).alias("improve_sd"),  # + = more improvement, in SD of change
    (pl.col("lo") * pl.col("better") / pl.col("sd_change")).alias("_a"), (pl.col("hi") * pl.col("better") / pl.col("sd_change")).alias("_b"))
res = res.with_columns(pl.min_horizontal("_a", "_b").alias("improve_sd_lo"), pl.max_horizontal("_a", "_b").alias("improve_sd_hi")).drop("_a", "_b")
tag = "" if FLOOR == 50 else f"_floor{FLOOR}"
res.write_csv(f"docs/handoffs/signal_c_results{tag}.csv")
pl.concat(panels).write_parquet(f"data/parquet/sigc_dev_panel{tag}.parquet")
print(f"\nprimary tests (4 traits x 6 outcomes = 24): CI excludes 0 in {res.filter(pl.col('trait').is_in(TRAITS))['ci_excl0'].sum()}; "
      f"expected by chance ~1.2. Beats baseline: {res.filter(pl.col('trait').is_in(TRAITS))['beats_baseline'].sum()}")

if FLOOR != 50:
    sys.exit()

# ---------------- consistency angle: Combine rep consistency vs in-game play-to-play consistency (rookie year) ----------------
print("\n=== consistency: Combine rep inconsistency vs in-game play-to-play SD (career year 1, >=50 snaps, controls: mean level, n) ===")
for oc, grp in (("dl_getoff", "DL"), ("wr_sep_adj", "WR")):
    g = (so.filter((pl.col("outcome") == oc) & (pl.col("career_year") == 1) & (pl.col("n") >= 50))
         .with_columns((pl.col("sum") / pl.col("n")).alias("mean"),
                       ((pl.col("sumsq") - pl.col("sum") ** 2 / pl.col("n")) / (pl.col("n") - 1)).sqrt().alias("sd"))
         .join(tr, on="nfl_id").drop_nulls("z_rep_incons"))
    y = g["sd"].to_numpy(); X0 = np.column_stack([np.ones(g.height), g["mean"].to_numpy(), np.log(g["n"].to_numpy())]); X1 = np.column_stack([X0, g["z_rep_incons"].to_numpy()])
    e = ols(X1, y)[-1]; bs = []
    for _ in range(B):
        s = rng.integers(0, g.height, g.height); bs.append(ols(X1[s], y[s])[-1])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"  {oc}: n={g.height} effect of +1 SD Combine inconsistency on game SD = {e:+.4f} [{lo:+.4f},{hi:+.4f}] ({UNIT[oc]}), mean game SD {y.mean():.3f}")

# ---------------- figure draft ----------------
fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1.35, 1]})
ax = axes[0]
lab = {"z_top_speed": "Top speed (40)", "z_fly30": "10-40 segment", "z_accel_p90": "Accel p90 (ds/dt)", "z_rep_incons": "Rep inconsistency",
       "o_forty": "Official forty", "o_ngs_athleticism_score": "NGS athleticism"}
ol_ = {"dl_getoff": "DL get-off", "dl_pressure": "DL pressure rate", "ol_pressure_allowed": "OL pressure allowed", "wr_sep_adj": "WR separation (route-adj)",
       "game_top_speed": "In-game top speed", "game_accel": "In-game accel"}
show = res.filter(pl.col("trait").is_in(list(lab)) & pl.col("effect").is_not_null())
colors = {"z_top_speed": "#1f77b4", "z_fly30": "#9ecae1", "z_accel_p90": "#ff7f0e", "z_rep_incons": "#2ca02c", "o_forty": "#7f7f7f", "o_ngs_athleticism_score": "#bdbdbd"}
yt, yl, ypos = [], [], 0
for oc in GROUP:
    sub = show.filter(pl.col("outcome") == oc)
    for i, r in enumerate(sub.iter_rows(named=True)):
        yv = ypos + i * 0.13
        ax.plot([r["improve_sd_lo"], r["improve_sd_hi"]], [yv, yv], color=colors[r["trait"]], lw=2)
        ax.plot(r["improve_sd"], yv, "o", color=colors[r["trait"]], ms=5)
    yt.append(ypos + 0.33); yl.append(f"{ol_[oc]}\n(n={sub['n'].max()})"); ypos += 1.1
ax.axvline(0, color="k", lw=0.8)
ax.set_yticks(yt); ax.set_yticklabels(yl, fontsize=9); ax.invert_yaxis()
ax.set_xlabel("Extra year-2 improvement per +1 SD of trait\n(in SD of year-to-year change; controls: year-1 level, pick, size, role)")
for t, c in colors.items(): ax.plot([], [], color=c, lw=3, label=lab[t])
ax.legend(fontsize=8, loc="lower right", frameon=False)
ax.set_title(f"Combine trait -> year-1 to year-2 change, 95% CI (floor {FLOOR} snaps)", fontsize=10)
# panel 2: regression to the mean, in-game top speed, colored by Combine top speed
ax = axes[1]
d = panel("game_top_speed", 1, 2, FLOOR).drop_nulls("z_top_speed")
sc = ax.scatter(d["y1"], d["y2"] - d["y1"], c=d["z_top_speed"], cmap="coolwarm", s=22, edgecolor="k", lw=0.3, vmin=-2.5, vmax=2.5)
ax.axhline(0, color="k", lw=0.8)
ax.set_xlabel("Year-1 in-game top speed (yd/s, p95 of per-play peaks)"); ax.set_ylabel("Change to year 2 (yd/s)")
ax.set_title("In-game top speed, year 1 vs change (5 groups pooled): no color pattern", fontsize=10)
plt.colorbar(sc, ax=ax, label="Combine top speed, z within group")
fig.suptitle(f"SIGNAL-C draft (derived data only) - Combine tracking vs NFL development - Claude Opus 5.5, 2026-10-10", fontsize=9, y=0.995)
plt.tight_layout()
import os; os.makedirs("figures", exist_ok=True)
plt.savefig("figures/draft_signal_c.png", dpi=130)
print("wrote figures/draft_signal_c.png")
