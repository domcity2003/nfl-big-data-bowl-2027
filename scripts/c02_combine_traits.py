"""SIGNAL-C step 2: the pre-specified Combine tracking traits (4, fixed before looking at any outcome change).
Run: .venv/Scripts/python.exe scripts/c02_combine_traits.py

T1 top_speed   tracked max speed in the 40 (yd/s; clean_forty_tracking, best clean attempt). Repeatability 0.99.
T2 fly30       tracked 10-to-40 segment time (s, lower = faster). Repeatability 0.99. (Highly collinear with T1;
               kept because the brief names it; treated as a check on T1, not an independent test.)
T3 accel_p90   90th percentile of tangential acceleration ds/dt (central difference over 0.2 s, NOT the unsigned `a`)
               inside each 40 attempt, averaged over the player's clean attempts (yd/s2).
T4 rep_incons  rep-to-rep inconsistency: |log(peak speed attempt 1 / attempt 2)| averaged over the 40 and the group's
               repeated position drill (DL PASS_RUSH_DRILL, OL PASS_RUSH_DROP, WR/TE GAUNTLET_DRILL,
               DB BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION). Higher = less consistent.
Output: data/parquet/sigc_combine_traits.parquet (one row per player).
"""
import numpy as np
import polars as pl

ct = (pl.read_parquet("data/parquet/combine_tracking.parquet").filter(pl.col("entity_type") == "PLAYER")
      .with_columns(pl.col("time").str.to_datetime("%Y-%m-%dT%H:%M:%S%.f", strict=False))
      .sort("event_id", "nfl_id", "time"))
k = ["event_id", "nfl_id"]
ct = ct.with_columns(((pl.col("s").shift(-1).over(k) - pl.col("s").shift(1).over(k)) / 0.2).alias("at"))
fa = pl.read_parquet("data/parquet/clean_forty_attempts.parquet").select("event_id", "nfl_id", "start_glitch")

# T3: tangential accel p90 per 40 attempt, averaged over clean attempts
forty = ct.filter(pl.col("drill_type") == "FORTY_YARD_DASH").join(fa, on=["event_id", "nfl_id"], how="left")
per_att = forty.group_by("event_id", "nfl_id", "attempt").agg(
    pl.col("at").quantile(0.90).alias("a90"), pl.col("s").max().alias("smax"), pl.col("start_glitch").first())
clean = per_att.filter(pl.col("start_glitch") != True)
t3 = clean.group_by("nfl_id").agg(pl.col("a90").mean().alias("accel_p90"), pl.len().alias("n_forty_att"))
two = clean.sort("attempt").group_by("nfl_id").agg(pl.col("a90").head(2)).filter(pl.col("a90").list.len() == 2)
a1, a2 = np.array(two["a90"].list.get(0)), np.array(two["a90"].list.get(1))
print(f"T3 accel_p90 test-retest (2 clean 40 attempts): n={len(a1)} r={np.corrcoef(a1, a2)[0,1]:.3f}")

# T4: rep inconsistency in peak speed
rep_drill = {"PASS_RUSH_DRILL": "DL", "PASS_RUSH_DROP": "OL", "GAUNTLET_DRILL": None,
             "BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION": "DB"}
pd_ = (ct.filter(pl.col("drill_name").is_in(list(rep_drill)) & pl.col("drill_type").str.starts_with("SKILL_DRILLS"))
       .group_by("nfl_id", "drill_name", "attempt").agg(pl.col("s").max().alias("smax")))
def incons(df, label):
    w = df.sort("attempt").group_by("nfl_id").agg(pl.col("smax").head(2)).filter(pl.col("smax").list.len() == 2)
    return w.select("nfl_id", (pl.col("smax").list.get(0) / pl.col("smax").list.get(1)).log().abs().alias(label))
inc40 = incons(clean.select("nfl_id", "attempt", "smax"), "inc_forty")
incdr = incons(pd_.select("nfl_id", "attempt", "smax"), "inc_drill")
t4 = inc40.join(incdr, on="nfl_id", how="full", coalesce=True).with_columns(
    pl.mean_horizontal("inc_forty", "inc_drill").alias("rep_incons"))
both = t4.drop_nulls(["inc_forty", "inc_drill"])
print(f"T4 components: forty n={inc40.height}, drill n={incdr.height}; r(forty incons, drill incons)={np.corrcoef(both['inc_forty'], both['inc_drill'])[0,1]:.3f} (n={both.height})"
      " -> if near 0, 'consistency' is not a stable trait")

ft = pl.read_parquet("data/parquet/clean_forty_tracking.parquet").select("nfl_id", pl.col("max_speed").alias("top_speed"), "fly30")
cp = pl.read_parquet("data/parquet/clean_players.parquet").select("nfl_id", "combine_position")
tr = cp.join(ft, on="nfl_id", how="left").join(t3, on="nfl_id", how="left").join(t4, on="nfl_id", how="left")
# within-group z scores (traits are compared inside a position group)
for c in ("top_speed", "fly30", "accel_p90", "rep_incons"):
    tr = tr.with_columns(((pl.col(c) - pl.col(c).mean().over("combine_position")) / pl.col(c).std().over("combine_position")).alias(f"z_{c}"))
print(tr.select("top_speed", "fly30", "accel_p90", "rep_incons").describe())
print("within-group r between traits:")
print(tr.select("z_top_speed", "z_fly30", "z_accel_p90", "z_rep_incons").drop_nulls().corr())
tr.write_parquet("data/parquet/sigc_combine_traits.parquet")
print("wrote sigc_combine_traits", tr.shape)
