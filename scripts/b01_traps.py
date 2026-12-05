"""SIGNAL-B step 1: verify the data traps before fitting acceleration-speed profiles.
Run: .venv/Scripts/python.exe scripts/b01_traps.py   (prints only summaries, no raw rows)

Checks
 1. combine `dis` vs step distance recomputed from x,y; combine `s` vs centred-difference speed from x,y.
 2. combine and game `a`: signed or not? compare with tangential accel ds/dt.
 3. combine grid: time spacing and position quantization per draft year.
 4. game files: rows, exact duplicate frames on (game_id, play_id, nfl_id, time), frame spacing.
 5. game `s`/`a` vs recomputed from x,y.
"""
import numpy as np
import polars as pl

P = "data/parquet/"


def ts(col="time"):
    return pl.col(col).str.to_datetime(strict=False)


def recompute(df, keys):
    """Add step distance, centred speed and tangential accel (ds/dt) from x,y within each track."""
    df = df.sort(keys + ["t"])
    dt = (pl.col("t").diff().over(keys).dt.total_milliseconds() / 1000.0)
    df = df.with_columns(dt=dt)
    df = df.with_columns(step=((pl.col("x").diff() ** 2 + pl.col("y").diff() ** 2).sqrt()).over(keys))
    # centred speed: distance between t-1 and t+1 over 0.2 s
    df = df.with_columns(
        s_xy=(((pl.col("x").shift(-1) - pl.col("x").shift(1)) ** 2
               + (pl.col("y").shift(-1) - pl.col("y").shift(1)) ** 2).sqrt() / 0.2).over(keys))
    df = df.with_columns(a_tan=((pl.col("s").shift(-1) - pl.col("s").shift(1)) / 0.2).over(keys),
                         a_tan_xy=((pl.col("s_xy").shift(-1) - pl.col("s_xy").shift(1)) / 0.2).over(keys))
    return df


def cmp(df, a, b, label):
    d = df.select(a, b).drop_nulls().drop_nans()
    x, y = d[a].to_numpy(), d[b].to_numpy()
    r = np.corrcoef(x, y)[0, 1]
    print(f"  {label:44s} n={len(x):>9,d} r={r:.3f} mean({a})={x.mean():.3f} mean({b})={y.mean():.3f} "
          f"median ratio={np.median(x[y > 0.05] / y[y > 0.05]) if (y > 0.05).any() else np.nan:.3f} "
          f"MAE={np.abs(x - y).mean():.3f}")


print("=== 1-3. Combine tracking ===")
ct = (pl.scan_parquet(P + "combine_tracking.parquet").filter(pl.col("entity_type") == "PLAYER")
      .with_columns(t=ts()).collect())
ct = recompute(ct, ["event_id"])
print("time parse nulls:", ct["t"].null_count())
for yr in (2023, 2024, 2025):
    d = ct.filter(pl.col("draft_year") == yr)
    dts = d["dt"].drop_nulls()
    q = ((d["x"] * 30 - (d["x"] * 30).round()).abs() < 1e-3).mean()
    print(f" {yr}: frames={d.height:,} dt median={dts.median():.3f} share dt==0.1={(dts.round(3) == 0.1).mean():.3f} "
          f"x on 1/30-yd grid={q:.3f} min a={d['a'].min():.3f} share a<0={(d['a'] < 0).mean():.3f}")
    cmp(d, "dis", "step", f"{yr} dis vs step from x,y")
    cmp(d, "s", "s_xy", f"{yr} s vs centred speed from x,y")
    cmp(d, "a", "a_tan", f"{yr} a vs ds/dt (from s)")
    # does |a_tan| match a? (unsigned check)
    d2 = d.with_columns(abs_tan=pl.col("a_tan").abs())
    cmp(d2, "a", "abs_tan", f"{yr} a vs |ds/dt|")
    # ratio of dis to step: is dis maybe step over a different interval?
    d3 = d.with_columns(step2=((pl.col("x").shift(-1) - pl.col("x")) ** 2
                               + (pl.col("y").shift(-1) - pl.col("y")) ** 2).sqrt().over("event_id"))
    cmp(d3, "dis", "step2", f"{yr} dis vs forward step")
    cmp(d.with_columns(s01=pl.col("s") * 0.1), "dis", "s01", f"{yr} dis vs s*0.1")

print("\n=== 4-5. Game tracking ===")
for yr in (2023, 2024, 2025):
    lf = pl.scan_parquet(P + f"game_tracking_{yr}.parquet")
    n = lf.select(pl.len()).collect().item()
    nu = lf.select(pl.struct("game_id", "play_id", "nfl_id", "time").n_unique()).collect().item()
    nu_full = lf.unique().select(pl.len()).collect().item()
    print(f" file {yr}: rows={n:,} unique(key)={nu:,} dup rows on key={n - nu:,} exact-dup rows={n - nu_full:,}")
    # sample 300 games' frames for s/a comparison
    games = lf.select("game_id").unique().collect()["game_id"].sort()
    gs = games.sample(min(40, len(games)), seed=1)
    d = (lf.filter(pl.col("game_id").is_in(gs.implode())).unique(["game_id", "play_id", "nfl_id", "time"])
         .with_columns(t=ts()).collect())
    d = recompute(d, ["game_id", "play_id", "nfl_id"])
    dts = d["dt"].drop_nulls()
    print(f"   sample frames={d.height:,} dt median={dts.median():.3f} share dt==0.1={(dts.round(3) == 0.1).mean():.3f} "
          f"min a={d['a'].min():.3f} share a<0={(d['a'] < 0).mean():.4f}")
    cmp(d, "s", "s_xy", f"{yr} game s vs centred speed")
    cmp(d, "dis", "step", f"{yr} game dis vs step")
    cmp(d, "a", "a_tan", f"{yr} game a vs ds/dt")
    cmp(d.with_columns(abs_tan=pl.col("a_tan").abs()), "a", "abs_tan", f"{yr} game a vs |ds/dt|")
    fpp = d.group_by("game_id", "play_id", "nfl_id").len()["len"]
    print(f"   frames per player-play: median={fpp.median()} p90={fpp.quantile(0.9)} max={fpp.max()}")
