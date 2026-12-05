"""SIGNAL-A step 1: verify the public data traps on our own copy.
Run from the project folder: .venv/Scripts/python.exe scripts/a01_traps.py
Prints findings only (no tables written).
"""
import numpy as np
import polars as pl

P = "data/parquet/"
ct = pl.read_parquet(P + "combine_tracking.parquet").filter(pl.col("entity_type") == "PLAYER")
ct = ct.with_columns(pl.col("time").str.to_datetime().alias("t")).sort("event_id", "t")
g = ["event_id"]
ct = ct.with_columns(
    (pl.col("x").diff().over(g) ** 2 + pl.col("y").diff().over(g) ** 2).sqrt().alias("step"),
    (pl.col("t").diff().over(g).dt.total_milliseconds() / 1000).alias("dt"),
    pl.col("s").diff().over(g).alias("ds"),
)
c = ct.drop_nulls("step")
print("== Trap 1: combine `dis` vs step length from x,y ==")
print("frame spacing (s) value counts:", c["dt"].round(2).value_counts().sort("count", descending=True).head(4).rows())
for yr in (2023, 2024, 2025):
    d = c.filter(pl.col("draft_year") == yr)
    r_step = np.corrcoef(d["dis"], d["step"])[0, 1]
    r_sq = np.corrcoef(d["dis"], d["step"] ** 2)[0, 1]
    ratio = (d["dis"] / d["step"]).filter(d["step"] > 0.2).median()
    ratio_sq = (d["dis"] / d["step"] ** 2).filter(d["step"] > 0.2).median()
    print(f"  {yr}: r(dis, step)={r_step:.3f}  r(dis, step^2)={r_sq:.3f}  median dis/step={ratio:.3f}  median dis/step^2={ratio_sq:.3f}")
print("  speed check r(s, step/dt) =", round(np.corrcoef(c["s"], c["step"] / c["dt"])[0, 1], 4),
      "| median s/(step/dt) =", round((c["s"] / (c["step"] / c["dt"])).filter(c["step"] > 0.2).median(), 3))

print("\n== Trap 2: combine `a` unsigned ==")
print("  min a =", round(c["a"].min(), 4), "| share a<0 =", round((c["a"] < 0).mean(), 4))
cd = c.drop_nulls("ds").with_columns((pl.col("ds") / pl.col("dt")).alias("dsdt"))
print("  r(a, ds/dt) =", round(np.corrcoef(cd["a"], cd["dsdt"])[0, 1], 3),
      "| r(a, |ds/dt|) =", round(np.corrcoef(cd["a"], cd["dsdt"].abs())[0, 1], 3),
      "| share of braking frames (ds/dt < -1) =", round((cd["dsdt"] < -1).mean(), 3))

print("\n== Trap 3: 2025 combine on a different grid ==")
for yr in (2023, 2024, 2025):
    d = c.filter(pl.col("draft_year") == yr)
    q30 = ((d["x"] * 30 - (d["x"] * 30).round()).abs() < 1e-3).mean()
    print(f"  {yr}: share of x on a 1/30-yd grid = {q30:.3f} | x range {d['x'].min():.1f}-{d['x'].max():.1f}")
f40 = c.filter(pl.col("drill_name") == "FORTY_YARD_DASH")
print("  forty start/finish x by year (min x, max x median per attempt):",
      f40.group_by("draft_year", "event_id").agg(pl.col("x").min().alias("mn"), pl.col("x").max().alias("mx"))
      .group_by("draft_year").agg(pl.col("mn").median(), pl.col("mx").median()).sort("draft_year").rows())

print("\n== Trap 4: 2024 DB backpedal reps truncated ==")
bp = c.filter(pl.col("drill_name").str.starts_with("BACK_PEDAL") & (pl.col("drill_type") == "SKILL_DRILLS_DB"))
bpa = bp.group_by("draft_year", "drill_name", "event_id").agg(
    pl.len().alias("frames"), pl.col("step").sum().alias("path_yd"), pl.col("s").max().alias("smax"))
print(bpa.group_by("drill_name", "draft_year").agg(pl.len().alias("attempts"), pl.col("frames").median(),
      pl.col("path_yd").median(), pl.col("smax").median()).sort("drill_name", "draft_year"))

print("\n== Trap 5: game tracking duplicate rows ==")
for yr in (2023, 2024, 2025):
    gt = pl.scan_parquet(P + f"game_tracking_{yr}.parquet")
    n = gt.select(pl.len()).collect().item()
    nk = gt.select(pl.struct("game_id", "play_id", "nfl_id", "time").n_unique()).collect().item()
    nfull = gt.unique().select(pl.len()).collect().item()
    print(f"  {yr}: rows {n:,} | distinct (game,play,player,time) {nk:,} | fully distinct rows {nfull:,} | dup share {(n - nk) / n:.3f}")
gt = pl.read_parquet(P + "game_tracking_2023.parquet").unique(subset=["game_id", "play_id", "nfl_id", "time"]) \
    .with_columns(pl.col("time").str.to_datetime().alias("t")).sort("game_id", "play_id", "nfl_id", "t")
k = ["game_id", "play_id", "nfl_id"]
gt = gt.with_columns((pl.col("x").diff().over(k) ** 2 + pl.col("y").diff().over(k) ** 2).sqrt().alias("step"),
                     (pl.col("t").diff().over(k).dt.total_milliseconds() / 1000).alias("dt"),
                     pl.col("s").diff().over(k).alias("ds")).drop_nulls("step")
print("  game 2023 frame spacing:", gt["dt"].round(2).value_counts().sort("count", descending=True).head(3).rows())
print("  game 2023 r(dis, step) =", round(np.corrcoef(gt["dis"], gt["step"])[0, 1], 3),
      "| r(s, step/dt) =", round(np.corrcoef(gt["s"], gt["step"] / gt["dt"])[0, 1], 3),
      "| min a =", round(gt["a"].min(), 3))
