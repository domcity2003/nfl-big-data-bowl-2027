"""SIGNAL-B step 4: does the engine curve relate to NFL outcomes beyond the bar?
Run: .venv/Scripts/python.exe scripts/b06_outcomes.py
Reads sigb_profiles, clean_player_outcomes, clean_players. Writes data/parquet/sigb_outcomes.parquet.

PRE-SPECIFIED (written before any outcome was looked at):
 features (4): g_a0 (game max accel, fixed 100-play profile), g_v0 (game top-speed intercept),
               cap_auc (capacity used = game/combine area over the common speed window), c_a0 (combine a0
               from the tracked 40, in-situ fit).
 outcomes (5): dl_getoff_mean (DL), dl_pressure_rate (DL), ol_pressure_allowed_rate (OL), wr_sep_mean (WR),
               log snaps per available season (all groups pooled, group dummies).
 => 20 tests. Floor: 100 outcome snaps (data-check default); snaps outcome needs the 100-play profile anyway.
 baseline (the bar): draft class dummies + log_pick + undrafted + height + weight + forty + vertical + broad
               + ngs_athleticism_score (+ role share: DL edge_share, OL tackle_share). Missing official tests
               are filled with the group mean plus one any-missing indicator.
 effect: standardized beta of the feature added to the baseline (SD outcome per SD feature), bootstrap 95% CI.
 beats baseline: CI excludes 0 AND leave-one-out CV R2 rises when the feature is added.
 holdout replicates: model trained on 2023-24 classes, scored on the 2025 class; replicates if adding the
               feature lowers 2025 prediction error (holdout R2 up) and the 2025-only beta has the same sign.
Extra (transfer, not counted in the 20): does tracked combine max speed predict game v0 beyond official forty?
"""
import numpy as np
import polars as pl

P = "data/parquet/"
rng = np.random.default_rng(2027)
FLOOR = 100
FEATS = ["g_a0", "g_v0", "cap_auc", "c_a0"]
prof = pl.read_parquet(P + "sigb_profiles.parquet")
oc = pl.read_parquet(P + "clean_player_outcomes.parquet")
OFF = ["forty", "vertical", "broad_jump", "ngs_athleticism_score"]


def design(d, extra):
    cols, names = [np.ones(d.height)], ["const"]
    for yr in (2024, 2025):
        v = (d["draft_class"] == yr).cast(pl.Float64).to_numpy()
        if v.std() > 0:
            cols.append(v); names.append(f"c{yr}")
    for c in ["log_pick", "combine_height", "combine_weight"] + extra:
        cols.append(d[c].cast(pl.Float64).to_numpy()); names.append(c)
    u = d["undrafted"].cast(pl.Float64).to_numpy()
    if u.sum() >= 3:
        cols.append(u); names.append("undrafted")
    miss = np.zeros(d.height)
    for c in OFF:
        x = d[c].cast(pl.Float64).to_numpy()
        m = np.isnan(x)
        miss = np.maximum(miss, m)
        x[m] = np.nanmean(x)
        cols.append(x); names.append(c)
    if miss.sum() >= 3:
        cols.append(miss); names.append("off_missing")
    return np.column_stack(cols), names


def ols(X, y):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b


def loo_r2(X, y):
    H = X @ np.linalg.pinv(X)
    e = y - H @ y
    e_loo = e / (1 - np.clip(np.diag(H), None, 0.999))
    return 1 - (e_loo ** 2).sum() / ((y - y.mean()) ** 2).sum()


def zs(x):
    return (x - x.mean()) / x.std()


def sample(outcome, feat):
    if outcome == "snaps":
        d = prof.with_columns(
            y=((pl.col("career_offensive_snaps") + pl.col("career_defensive_snaps")).cast(pl.Float64)
               / (2026 - pl.col("draft_class")) + 1).log())
        extra = []
    else:
        o = oc.filter((pl.col("outcome") == outcome) & (pl.col("n_den") >= FLOOR)).select(
            "nfl_id", pl.col("value").alias("y"), "edge_share", "tackle_share")
        d = prof.join(o, on="nfl_id")
        extra = ["edge_share"] if outcome.startswith("dl") else (["tackle_share"] if outcome.startswith("ol") else [])
    d = d.drop_nulls([feat, "y", "combine_height", "combine_weight"] + extra)
    if outcome == "snaps":
        grp = d["combine_position"].to_numpy()
    return d, extra


rows = []
for outcome in ["dl_getoff_mean", "dl_pressure_rate", "ol_pressure_allowed_rate", "wr_sep_mean", "snaps"]:
    for feat in FEATS:
        d, extra = sample(outcome, feat)
        X0, names = design(d, extra)
        if outcome == "snaps":
            gd = [(d["combine_position"] == g).cast(pl.Float64).to_numpy() for g in ("DL", "OL", "TE", "WR")]
            X0 = np.column_stack([X0] + gd)
        y = zs(d["y"].to_numpy())
        f = zs(d[feat].to_numpy())
        X1 = np.column_stack([X0, f])
        beta = ols(X1, y)[-1]
        bs = []
        for _ in range(2000):
            i = rng.integers(0, len(y), len(y))
            bs.append(ols(X1[i], y[i])[-1])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        cv0, cv1 = loo_r2(X0, y), loo_r2(X1, y)
        # holdout: train 2023-24, test 2025
        tr = (d["draft_class"] < 2025).to_numpy()
        te = ~tr
        ho = dict(n_test=int(te.sum()), ho_r2_base=np.nan, ho_r2_feat=np.nan, beta_2025=np.nan)
        if te.sum() >= 8 and tr.sum() >= 20:
            Xa = X0[:, X0[tr].std(0) > 0]
            Xa[:, 0] = 1.0
            Xa1 = np.column_stack([Xa, f])
            sst = ((y[te] - y[tr].mean()) ** 2).sum()
            p0 = Xa[te] @ ols(Xa[tr], y[tr])
            p1 = Xa1[te] @ ols(Xa1[tr], y[tr])
            ho["ho_r2_base"] = 1 - ((y[te] - p0) ** 2).sum() / sst
            ho["ho_r2_feat"] = 1 - ((y[te] - p1) ** 2).sum() / sst
            # 2025-only beta with light controls (weight, log_pick) because n is small
            Xl = np.column_stack([np.ones(te.sum()), d["combine_weight"].cast(pl.Float64).to_numpy()[te],
                                  d["log_pick"].to_numpy()[te], f[te]])
            ho["beta_2025"] = ols(Xl, y[te])[-1]
            ho["beta_2324"] = ols(Xa1[tr], y[tr])[-1]
        beats = bool((lo > 0 or hi < 0) and cv1 > cv0)
        rep = bool(np.isfinite(ho["ho_r2_feat"]) and ho["ho_r2_feat"] > ho["ho_r2_base"]
                   and np.sign(ho["beta_2025"]) == np.sign(beta))
        rows.append(dict(feature=feat, outcome=outcome, n=len(y), beta=beta, ci_lo=lo, ci_hi=hi,
                         cv_r2_base=cv0, cv_r2_feat=cv1, beats=beats, replicates=rep, **ho))

res = pl.DataFrame(rows)
res.write_parquet(P + "sigb_outcomes.parquet")
with pl.Config(tbl_rows=40, tbl_cols=20, float_precision=2, tbl_width_chars=250):
    print(res)
print("tests run:", res.height, "| beats baseline:", res["beats"].sum(), "| beats and replicates:",
      res.filter(pl.col("beats") & pl.col("replicates")).height,
      "| expected false positives at 5% (two-sided CI only):", round(0.05 * res.height, 1))

print("\nExtra: does tracked combine max speed predict game v0 beyond official forty + size + draft?")
for grp in ["DB", "DL", "OL", "WR"]:
    d = prof.filter(pl.col("combine_position") == grp).drop_nulls(["g_v0", "c_smax", "forty", "combine_weight"])
    y = zs(d["g_v0"].to_numpy())
    base = np.column_stack([np.ones(d.height), d["forty"].to_numpy(), d["combine_weight"].cast(pl.Float64).to_numpy(),
                            d["combine_height"].to_numpy(), d["log_pick"].to_numpy(),
                            (d["draft_class"] == 2024).cast(pl.Float64).to_numpy(),
                            (d["draft_class"] == 2025).cast(pl.Float64).to_numpy()])
    f = zs(d["c_smax"].to_numpy())
    X1 = np.column_stack([base, f])
    b = ols(X1, y)[-1]
    bs = [ols(X1[i], y[i])[-1] for i in (rng.integers(0, len(y), len(y)) for _ in range(2000))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    print(f"  {grp}: n={len(y)} beta(c_smax | forty, size, draft)={b:+.2f} [{lo:+.2f},{hi:+.2f}] "
          f"CV R2 forty-model={loo_r2(base, y):.2f} +c_smax={loo_r2(X1, y):.2f}")
