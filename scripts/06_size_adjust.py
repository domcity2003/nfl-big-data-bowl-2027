"""Size adjustment: how much do height and weight explain speed / acceleration, and size-adjusted versions.
Run after 03 and 04: .venv/Scripts/python.exe scripts/06_size_adjust.py
Adds size-adjusted columns to data/parquet/clean_forty_tracking.parquet (suffix _sz = residual from a
within-combine-group regression on height and weight, in the measure's own units, mean 0).
"""
import numpy as np
import polars as pl

ft = pl.read_parquet("data/parquet/clean_forty_tracking.parquet")
ft = ft.drop([c for c in ft.columns if c.endswith("_sz") or c in ("speed_score", "combine_position", "combine_height", "combine_weight")])
players = pl.read_parquet("data/parquet/clean_players.parquet")
outc = pl.read_parquet("data/parquet/clean_player_outcomes.parquet")
d = ft.join(players.select("nfl_id", "combine_position", "combine_height", "combine_weight"), on="nfl_id")

MEAS = {"forty": "official 40 (s)", "ten_yd_split": "official 10 (s)", "t40_cal": "tracked 40 (s)", "t10_cal": "tracked 10 (s)",
        "fly30": "tracked 10-40 fly (s)", "max_speed": "tracked max speed (yd/s)", "peak_accel_1s": "tracked peak accel 1st s (yd/s2)"}
GROUPS = ["DB", "DL", "OL", "TE", "WR"]


def fit(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    return 1 - r @ r / ((y - y.mean()) @ (y - y.mean())), r, b


print("R2 of each measure on size. pooled = height+weight only; pooled+grp = with group dummies; "
      "within = mean R2 of height+weight inside each group (n-weighted)")
rows = []
dummies = np.column_stack([(d["combine_position"] == g).to_numpy().astype(float) for g in GROUPS[1:]])
for m, lab in MEAS.items():
    z = d.drop_nulls([m, "combine_height", "combine_weight"])
    y = z[m].to_numpy(); hw = z.select("combine_height", "combine_weight").to_numpy()
    dm = np.column_stack([(z["combine_position"] == g).to_numpy().astype(float) for g in GROUPS[1:]])
    r_pool, _, _ = fit(y, hw); r_grp, _, _ = fit(y, dm); r_both, _, _ = fit(y, np.column_stack([hw, dm]))
    within, wr_ = [], {}
    for g in GROUPS:
        zg = z.filter(pl.col("combine_position") == g)
        if zg.height < 15:
            continue
        r2g, _, bg = fit(zg[m].to_numpy(), zg.select("combine_height", "combine_weight").to_numpy())
        r2w, _, _ = fit(zg[m].to_numpy(), zg.select("combine_weight").to_numpy())
        within.append((zg.height, r2g)); wr_[g] = f"{r2g:.2f}(w only {r2w:.2f})"
    rows.append(dict(measure=lab, n=z.height, R2_size_pooled=round(r_pool, 3), R2_group_only=round(r_grp, 3),
                     R2_size_plus_group=round(r_both, 3),
                     R2_within_group=round(sum(n * r for n, r in within) / sum(n for n, _ in within), 3), **wr_))
pl.Config.set_tbl_cols(20); pl.Config.set_tbl_width_chars(250)
print(pl.DataFrame(rows))

# size-adjusted versions: residual on height + weight within each combine group
adj = []
for g in GROUPS:
    zg = d.filter(pl.col("combine_position") == g)
    cols = {"nfl_id": zg["nfl_id"]}
    for m in ["t40_cal", "t10_cal", "fly30", "max_speed", "peak_accel_1s", "forty", "ten_yd_split"]:
        ok = zg[m].is_not_null().to_numpy() & zg["combine_weight"].is_not_null().to_numpy()
        res = np.full(zg.height, np.nan)
        _, r, _ = fit(zg[m].to_numpy()[ok], zg.select("combine_height", "combine_weight").to_numpy()[ok])
        res[ok] = r
        cols[f"{m}_sz"] = res
    adj.append(pl.DataFrame(cols))
adj = pl.concat(adj).with_columns(pl.selectors.ends_with("_sz").fill_nan(None))
d = d.join(adj, on="nfl_id").with_columns(
    (pl.col("combine_weight") * 200 / pl.col("t40_cal") ** 4).alias("speed_score"),          # Barnwell speed score, tracked 40
    (pl.col("combine_weight") * pl.col("peak_accel_1s")).alias("force_index"))              # lb * yd/s2, a push proxy
print("\nspeed score r with weight by group (it rewards mass by design):",
      d.group_by("combine_position").agg(pl.corr("speed_score", "combine_weight").round(2)).sort("combine_position").rows())

# does adjustment change the link to outcomes? (raw vs size-adjusted, floor 100)
print("\nr with outcome, raw vs size-adjusted (floor 100):")
for o in ["dl_getoff_mean", "dl_pressure_rate", "ol_pressure_allowed_rate", "wr_sep_mean"]:
    z = outc.filter((pl.col("outcome") == o) & (pl.col("n_den") >= 100)).join(d, on="nfl_id")
    parts = []
    for m in ["t40_cal", "t10_cal", "max_speed", "peak_accel_1s"]:
        zz = z.drop_nulls([m, f"{m}_sz"])
        parts.append(f"{m}: {np.corrcoef(zz[m], zz['value'])[0,1]:+.2f} -> {np.corrcoef(zz[f'{m}_sz'], zz['value'])[0,1]:+.2f}")
    zz = z.drop_nulls("speed_score")
    parts.append(f"speed_score: {np.corrcoef(zz['speed_score'], zz['value'])[0,1]:+.2f}")
    print(f"  {o:26s} n={z.height:3d} | " + " | ".join(parts))

d.drop("combine_position", "combine_height", "combine_weight").write_parquet("data/parquet/clean_forty_tracking.parquet")
print("\nupdated clean_forty_tracking with *_sz, speed_score, force_index:", d.shape)
