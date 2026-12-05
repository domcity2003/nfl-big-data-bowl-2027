"""Builds notebook/nfl-bdb-2027.ipynb from the current scripts. Run from the project root: .venvScriptspython.exe notebook/build_notebook.py notebook/nfl-bdb-2027.ipynb"""
import sys
import nbformat as nbf

OUT = sys.argv[1]
FROZEN = len(sys.argv) > 2 and sys.argv[2] == "frozen"   # validation variant: upstream tables copied in, heavy cells skipped
cells = []
_ncode = [0]
HEAVY = {1, 2, 3, 4, 6, 7}
LIGHT = r"""
# FROZEN-INPUT VALIDATION VARIANT: upstream tables were copied from data/parquet into WORK
cr, games, pp_raw = read("combine_results"), read("games"), read("player_play")
ct40 = (scan("combine_tracking")
        .filter((pl.col("drill_name") == "FORTY_YARD_DASH") & (pl.col("entity_type") == "PLAYER"))
        .sort("event_id", "time").collect())
players = pl.read_parquet(W + "clean_players.parquet")
BIN = 0.2
K, R = 100, 5
"""


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    i = _ncode[0]
    _ncode[0] += 1
    if FROZEN and i in HEAVY:
        if i == 1:
            cells.append(nbf.v4.new_code_cell(LIGHT.strip("\n")))
        return
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


# =====================================================================================================
md(r"""
# Game Speed Beyond the 40 Repeats
### NFL Big Data Bowl 2027: Combine sensor tracking, regular-season game tracking, and a fair way to compare game speed

**Summary.** A player's fastest game play rises with every snap he gets (about 1 mph from 100 to 400 plays), so raw
speed leaderboards reward playing time. I replace the raw maximum with **equal-snap speed**, the exact expected
fastest play in 100 random plays, and test it three ways, each written into the analysis plan before it ran:
(1) it tracks Combine top speed better (mean gain in partial r +0.13 [0.02, 0.22]; without pick +0.06 [-0.04, 0.14]);
(2) it forecasts the next season better (gain in r +0.16 [0.07, 0.24], positive in all four groups; 136 players);
(3) playing faster or slower than the 40 predicts repeats from season 1 to season 2 on equal snaps
(partial r +0.42 [0.23, 0.59]; 114 players) but much less on raw maxima (+0.20 [-0.01, 0.43]).
Before the draft, the official 40 sets the baseline: each 0.1 s faster goes with +0.26 game mph [0.18, 0.35]
(232 players). The tracking sensor sees part of what the 40 misses: beyond the 40,
sensor top speed relates to the season-1 faster-than-timed gap at +0.37 [0.15, 0.52] (Addendum F, not blind), but it
does not sharpen forecasts in mph (held-out error 0.56 to 0.55 mph; season-2 forecast unchanged; ties 52% [41%, 62%]).
Equal-snap speed compares top speeds at equal exposure; p95 is the stronger forecast predictor. In leave-one-out forecasts of the season-2 90th-percentile play, a
season's 95th-percentile play beats equal-snap speed by 0.06 mph [0.01, 0.12] (Addendum H), and its gap repeats at
+0.60 [0.44, 0.74]. Within one season (weeks 1-9 vs 10-18, 151 players) the equal-snap gap repeats at +0.52
[0.40, 0.64]; a +-0.5 mph midseason flag keeps its sign for 77% [67%, 85%] of 87 players against a 66% base rate,
and the repeat holds with two role shares from both periods fixed (+0.40 [0.12, 0.59] across seasons).
Adding weeks 1-9 p95 speed to the 40 and size reduces held-out weeks 10-18 p90 forecast MAE from 0.555 to
0.410 mph (gain 0.146 [0.084, 0.205]; 151 players). Equal-snap speed adds 0.061 [0.010, 0.107] mph.
These are week-9 checks using all early-half plays, not first-100-play checks. Midseason gaps use a separate
weeks 1-9 baseline, not the full-season 40 card. The cohort requires 100 late-half plays, and calibration is
retrospective; this is evidence for speed evaluation and tape review, not a prospective deployment or outcome gain.
Of the season-to-season repeatable part of equal-snap speed, about 58% is seen by the 40 and size, 7% is added by the
sensor and 35% shows only in games (Addendum G); weighting groups by how much they repeat gives 65%, 7% and 28%
(Deviation G-1). Of the other five
Combine qualities, none transfers reliably (12 of 20 cells rule out a top-speed-sized link; WR turning is a fragile lead),
and no tested outcome pathway clears zero.

This notebook runs the full pipeline top to bottom on the competition files and reproduces every number quoted in
the writeup. The last section checks the headline numbers against hard-coded values.

- **Writeup:** _link to be added when the Kaggle Writeup is published_
- **Code license:** Apache License 2.0 (see the `LICENSE` file shipped with this notebook). The code may be reused
  commercially under that license.
- **Data license:** the competition data are CC BY-NC 4.0 and stay on Kaggle. This notebook prints only summary
  statistics, never raw tracking rows.
- **Libraries:** polars, numpy, scipy (all OSI-approved licenses). Seed 2027 throughout.
- **Runtime:** about 15 minutes locally; expect roughly 30-45 minutes on a standard Kaggle CPU session. Most of it is the
  game-tracking feature pass (~22M frames) and the 100 engine-curve draws in section 4.
""")

md(r"""
## Contents
0. Setup: paths, seed, helpers
1. Clean tables: the Forty attempts (start-glitch flag) and the player table (regular-season play counts)
2. Movement features: the same kinematics on Combine attempts and game plays
3. Engine curves: acceleration-speed profiles in the Combine and in games
4. Final step 1: one Combine value and one game value per player and quality, plus reliabilities
5. Final step 2: the transfer map (24 pre-registered cells)
6. Final step 3: robustness and placebos
7. Final step 4: the outcome chain (mediation)
8. Final step 5: scouting lines, trust table, case studies, hero player
8b. Decision tests (pre-registration Addendum A): stopwatch ties, held-out prediction, equivalence
8c. Snap-count curve (Addendum B, descriptive)
8d. Follow-ups (Addendum C): play-count test, sensor residual repeatability, 40-to-game-speed card
8e. Next season (Addendum D): does equal-snap speed forecast season 2 better than the raw maximum?
8f. Faster than timed (Addendum E): does the gap from the 40's prediction repeat?
8g. Sensor preview and confound checks (Addendum F, not blind)
8h. What the Combine sees of repeatable game speed; pre-draft size; intervals; pricing (Addendum G)
8i. The 95th-percentile comparator, a within-season check and role in both periods (Addendum H)
9. Figures
10. Reproducibility check
""")

# =====================================================================================================
md(r"""
## 0. Setup
Plain English: find the data (Kaggle or a local copy), make a working folder for the derived tables, fix the seed, and
define small helpers for timing and memory.

The data path is detected automatically: on Kaggle it is the competition input folder; locally it is `data/`. Derived
tables go to `/kaggle/working/derived` on Kaggle (or `data/notebook_work` locally). Optional switches (environment
variables, all off by default on Kaggle):
- `NB_FORMAT=parquet` reads a local Parquet copy of the CSVs (same content, faster). Kaggle always reads the CSVs.
""")

code(r"""
import glob
import os
import platform
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import polars as pl
import scipy
from scipy import stats
from scipy.optimize import curve_fit

warnings.filterwarnings("ignore", category=RuntimeWarning)   # nan-safe numpy reductions on empty cells
SEED = 2027
T_START = time.time()
print("python", platform.python_version(), "| polars", pl.__version__, "| numpy", np.__version__, "| scipy", scipy.__version__)


def _find_data_dir():
    env = os.environ.get("NB_DATA_DIR")
    if env:
        return Path(env)
    for h in sorted(glob.glob("/kaggle/input/**/games.csv", recursive=True)):
        d = Path(h).parent
        if (d / "combine_tracking.csv").exists() and (d / "player_play.csv").exists():
            return d
    for c in (Path("data"), Path("../data")):
        if (c / "games.csv").exists() or (c / "parquet" / "games.parquet").exists():
            return c.resolve()
    raise FileNotFoundError("Competition data not found. Attach the nfl-big-data-bowl-2027 dataset to the notebook.")


DATA_DIR = _find_data_dir()
ON_KAGGLE = str(DATA_DIR).startswith("/kaggle")
READ_PARQUET = (os.environ.get("NB_FORMAT", "csv") == "parquet") and not ON_KAGGLE
WORK = Path(os.environ.get("NB_WORK_DIR", "/kaggle/working/derived" if ON_KAGGLE else str(DATA_DIR / "notebook_work")))
WORK.mkdir(parents=True, exist_ok=True)
W = str(WORK) + "/"
WORKDIR = W   # alias used by the figure and check cells (one figure script uses W as a plot variable)
print("data:", "Kaggle competition input" if ON_KAGGLE else "local copy", "| format:", "parquet" if READ_PARQUET else "csv")
print("files:", sorted(p.name for p in DATA_DIR.glob("*.csv")))


def scan(name):
    # 'NA' is the missing marker in the NFL files; the schema is inferred from the first 100k rows
    if READ_PARQUET:
        return pl.scan_parquet(DATA_DIR / "parquet" / f"{name}.parquet")
    return pl.scan_csv(DATA_DIR / f"{name}.csv", null_values=["NA"], infer_schema_length=100_000)


def read(name):
    return scan(name).collect()


def peak_mb():
    try:
        import resource                      # Linux (Kaggle): ru_maxrss in KB
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except ImportError:
        try:
            import psutil                    # Windows: peak working set
            return psutil.Process().memory_info().peak_wset / 2**20
        except Exception:
            return float("nan")


_t = [time.time()]
STAGE_TIMES = {}


def done(stage):
    now = time.time()
    STAGE_TIMES[stage] = now - _t[0]
    print(f"[{stage}] {now - _t[0]:.0f} s (total {now - T_START:.0f} s), peak memory so far {peak_mb():,.0f} MB")
    _t[0] = now


def explode_nonnull(e):
    # flatten a list column inside an aggregation, dropping nulls (newer polars has the keyword arguments)
    try:
        return e.list.explode(keep_nulls=False, empty_as_null=False)
    except TypeError:
        return e.list.explode().drop_nulls()
""")

# =====================================================================================================
md(r"""
## 1. Clean tables
**Forty attempts.** The Forty clip is in a stadium frame: start line x = 10, finish x = 50. The timed run starts when
the player first reaches 2 yd/s; the 10/20/40 marks are the x = 20/30/50 line crossings. Some clips (mostly 2024) start
late, giving impossible 10-yard splits. I flag an attempt as a *start glitch* when its 10-yard split is more than 3
robust SD from what its 10-to-40 time predicts; those attempts are dropped from every Forty-based measure.

**Player table.** Players joined to their Combine results and career summary; draft pick enters as log pick plus an
undrafted dummy. Regular-season play counts use `games.season_type == "REG"` and drop plays nullified by penalty.
""")

code(r"""
START_SPEED = 2.0                                     # yd/s; start of the timed run
LINES = {"t10": 20.0, "t20": 30.0, "t40": 50.0}      # x of the 10, 20, 40 yard lines


def cross(t, arr, level):
    # interpolated first time arr reaches level; NaN if never
    if np.nanmax(arr) < level:
        return np.nan
    i = int(np.argmax(arr >= level))
    if i == 0:
        return t[0]
    return t[i - 1] + (level - arr[i - 1]) / (arr[i] - arr[i - 1]) * (t[i] - t[i - 1])


def attempt_features(g):
    x, s, a = g["x"].to_numpy(), g["s"].to_numpy(), g["a"].to_numpy()
    t = np.arange(len(x)) * 0.1
    t0 = cross(t, s, START_SPEED)
    out = dict(event_id=g["event_id"][0], nfl_id=g["nfl_id"][0], draft_year=g["draft_year"][0],
               attempt=g["attempt"][0], frames=len(x), x_first=x[0], s_first=s[0], t_start=t0)
    for k, line in LINES.items():
        out[k] = cross(t, x, line) - t0
    out["fly30"] = out["t40"] - out["t10"]
    early = (t >= t0) & (t <= t0 + 1.0)
    out["peak_accel_1s"] = float(a[early].max()) if early.any() else np.nan
    out["peak_accel"] = float(a[: int(np.argmax(x >= 30)) + 1].max())
    out["max_speed"] = float(s.max())
    out["start_flag"] = bool(x[0] > 12 or t0 > 1.0)
    return out


ct40 = (scan("combine_tracking")
        .filter((pl.col("drill_name") == "FORTY_YARD_DASH") & (pl.col("entity_type") == "PLAYER"))
        .sort("event_id", "time").collect())
cr = read("combine_results")
att40 = pl.DataFrame([attempt_features(g) for _, g in ct40.group_by("event_id", maintain_order=True)])
beta = np.polyfit(att40["fly30"].to_numpy(), att40["t10"].to_numpy(), 1)
res = att40["t10"].to_numpy() - np.polyval(beta, att40["fly30"].to_numpy())
mad = 1.4826 * np.median(np.abs(res - np.median(res)))
att40 = att40.with_columns(pl.Series("start_glitch", np.abs(res - np.median(res)) > 3 * mad))
att40.write_parquet(W + "clean_forty_attempts.parquet")

best = (att40.sort("start_glitch", "t40").group_by("nfl_id").agg(pl.all().first())
        .join(cr.select("nfl_id", "forty"), on="nfl_id").drop_nulls("forty"))
print(f"Forty attempts {att40.height}, players {att40['nfl_id'].n_unique()}, start-glitch attempts {att40['start_glitch'].sum()}")
print(f"tracked 40 (fastest clean attempt) vs official forty: r = {np.corrcoef(best['t40'], best['forty'])[0, 1]:.3f}, n = {best.height}")
""")

code(r"""
pls, cs, games = read("players"), read("player_career_successes"), read("games")
players = (pls.join(cr, on=["nfl_id", "draft_year"], how="left").join(cs, on="nfl_id", how="left")
           .with_columns(pl.col("draft_overall_pick").is_null().alias("undrafted"),
                         pl.col("draft_year").alias("draft_class"),
                         pl.when(pl.col("draft_overall_pick").is_null()).then(0.0)
                           .otherwise(pl.col("draft_overall_pick").log()).alias("log_pick"),
                         pl.col("draft_round").fill_null(8).alias("round_ud8"),
                         (pl.col("combine_weight") * 200 / pl.col("forty") ** 4).alias("speed_score")))
pp_raw = read("player_play")
reg = (pp_raw.join(games.select("game_id", "season", "season_type", "week"), on="game_id", how="left")
       .filter((pl.col("season_type") == "REG") & (pl.col("play_nullified_by_penalty") != "Y"))
       .join(cr.select("nfl_id", "combine_position"), on="nfl_id"))
reg_tot = reg.group_by("nfl_id").agg(pl.len().alias("reg_plays"), pl.col("game_id").n_unique().alias("reg_games"),
                                     pl.col("season").n_unique().alias("reg_seasons"))
players = players.join(reg_tot, on="nfl_id", how="left").with_columns(pl.col("reg_plays", "reg_games", "reg_seasons").fill_null(0))
players.write_parquet(W + "clean_players.parquet")
print("players:", players.height, "| undrafted:", players["undrafted"].sum(),
      "| REG player-plays (not nullified):", reg.height)
print(players.group_by("combine_position").agg(pl.len().alias("players"), (pl.col("reg_plays") >= 100).sum().alias(">=100 REG plays"))
      .sort("combine_position"))
del reg, pls, cs
done("1 clean tables")
""")

# =====================================================================================================
md(r"""
## 2. Movement features: the same physics on both sides
Plain English: for every Combine drill attempt and every regular-season play, I smooth the player's x, y path and
compute speed, the acceleration along the direction of travel (speeding up or braking) and the acceleration across it
(turning). Each attempt or play is summarised by five maxima.

- x, y smoothed by a centred 5-frame (0.5 s) moving average; velocity and acceleration by central differences over 0.2 s.
- Tangential a_t = v·a/|v| (signed: + speeding up, − braking). Normal a_n = |v×a|/|v| (turning force). Both only
  when speed > 0.3 yd/s.
- Per attempt or play: `top_speed` = max speed; `accel` = max a_t; `decel` = max −a_t; `cut` = max a_n at speed
  > 1 yd/s; `accel_fly` = max a_t at speed > 4 yd/s.
- Vendor `s`, `a`, `dis` are not used here: Combine `dis` is wrong and `a` is unsigned.
- Games: regular season, plays not nullified, frames from the `ball_snap` event on.

The game pass reads one season at a time and only the columns it needs. The same pass also builds the per-play
speed-bin acceleration envelopes used for the engine curves in section 3 (vendor `s`, 3-frame smoothed, ds/dt).
""")

code(r"""
DT = 0.1
DRILL_MERGE = {"OVER_THE_SHOULDER_ADJUST": "OVER_SHOULDER_ADJUST", "PASS_PRO-MIRROR_DRILL": "PASS_PRO_MIRROR_DRILL",
               "SPEED_OUT_LEFT": "SPEED_OUT_ROUTE_LEFT", "LINE": "LINE_DRILL"}


def kin(df, keys):
    # smoothed kinematics; df sorted by keys + time
    sm = lambda c: pl.col(c).rolling_mean(5, center=True).over(keys)
    df = df.with_columns(sm("x").alias("xs"), sm("y").alias("ys"))
    cd = lambda c: ((pl.col(c).shift(-1) - pl.col(c).shift(1)) / (2 * DT)).over(keys)
    df = df.with_columns(cd("xs").alias("vx"), cd("ys").alias("vy"))
    df = df.with_columns(cd("vx").alias("ax"), cd("vy").alias("vy_d"))
    sp = (pl.col("vx") ** 2 + pl.col("vy") ** 2).sqrt()
    df = df.with_columns(sp.alias("spd"))
    ok = pl.col("spd") > 0.3
    df = df.with_columns(
        pl.when(ok).then((pl.col("vx") * pl.col("ax") + pl.col("vy") * pl.col("vy_d")) / pl.col("spd")).alias("a_t"),
        pl.when(ok).then((pl.col("vx") * pl.col("vy_d") - pl.col("vy") * pl.col("ax")).abs() / pl.col("spd")).alias("a_n"))
    return df


def agg_q():
    return [pl.col("spd").max().alias("top_speed"),
            pl.col("a_t").max().alias("accel"),
            (-pl.col("a_t")).max().alias("decel"),
            pl.col("a_n").filter(pl.col("spd") > 1).max().alias("cut"),
            pl.col("a_t").filter(pl.col("spd") > 4).max().alias("accel_fly"),
            pl.len().alias("frames")]


# ---- Combine: every drill attempt ----
ct = (scan("combine_tracking").filter(pl.col("entity_type") == "PLAYER")
      .with_columns(pl.col("time").str.to_datetime().alias("t"), pl.col("drill_name").replace(DRILL_MERGE).alias("drill"))
      .sort("event_id", "t").collect())
ct = kin(ct, ["event_id"])
ca = (ct.group_by("event_id", "nfl_id", "draft_year", "drill_type", "drill", "attempt")
      .agg(agg_q()).sort("nfl_id", "drill", "event_id"))
ca = ca.join(cr.select("nfl_id", "combine_position"), on="nfl_id")
ca.write_parquet(W + "siga_combine_attempts.parquet")
print("Combine attempts:", ca.height, "| players:", ca["nfl_id"].n_unique(), "| drills:", ca["drill"].n_unique())
del ct
done("2a combine features")
""")

code(r"""
# ---- Games: one season at a time; also builds the engine-curve speed bins (section 3) ----
BIN = 0.2
K3 = ["game_id", "play_id", "nfl_id"]
games_sel = games.select("game_id", "season", "season_type", "week")
pp_a = pp_raw.select("game_id", "play_id", "nfl_id", "play_nullified_by_penalty", "pass_result", "lined_up_position")
reg_games = games.filter(pl.col("season_type") == "REG").select("game_id")
pp_b = (pp_raw.filter(pl.col("play_nullified_by_penalty").fill_null("N") != "Y")
        .select("game_id", "play_id", "nfl_id").unique().join(reg_games, on="game_id", how="semi"))

gp_parts, bin_parts = [], []
for yr in (2023, 2024, 2025):
    raw = scan(f"game_tracking_{yr}").select("game_id", "play_id", "nfl_id", "time", "x", "y", "s", "event").collect()
    # (a) movement features per player-play
    gt = raw.select("game_id", "play_id", "nfl_id", "time", "x", "y", "event").unique(subset=["game_id", "play_id", "nfl_id", "time"])
    gt = (gt.join(games_sel, on="game_id").filter(pl.col("season_type") == "REG")
          .join(pp_a, on=K3, how="inner")
          .filter(pl.col("play_nullified_by_penalty") != "Y")
          .with_columns(pl.col("time").str.to_datetime().alias("t")).sort("game_id", "play_id", "nfl_id", "t"))
    gt = kin(gt, K3)
    gt = gt.with_columns(pl.when(pl.col("event") == "ball_snap").then(pl.col("t")).otherwise(None)
                         .min().over(K3).alias("t_snap")).filter(pl.col("t") >= pl.col("t_snap"))
    gp_y = gt.group_by(K3 + ["season", "week", "pass_result", "lined_up_position"]).agg(agg_q())
    gp_parts.append(gp_y)
    del gt
    # (b) engine-curve bins: per play and 0.2 yd/s speed bin, the two highest tangential accelerations
    d = (raw.lazy().join(pp_b.lazy(), on=K3, how="semi")
         .select(K3 + ["time", "s", "event"])
         .with_columns(t=pl.col("time").str.to_datetime())
         .sort(K3 + ["t"])
         .with_columns(snap=pl.col("t").filter(pl.col("event") == "ball_snap").min().over(K3))
         .with_columns(ss=pl.col("s").rolling_mean(3, center=True).over(K3))
         .with_columns(a_tan=((pl.col("ss").shift(-1) - pl.col("ss").shift(1)) / 0.2).over(K3))
         .filter(pl.col("snap").is_not_null() & (pl.col("t") >= pl.col("snap")))
         .filter(pl.col("a_tan").is_not_null() & (pl.col("ss") <= 12.5) & (pl.col("a_tan").abs() <= 15))
         .with_columns(bin=(pl.col("ss") / BIN).floor().cast(pl.Int16))
         .group_by("nfl_id", "game_id", "play_id", "bin")
         .agg(n=pl.len(), a1=pl.col("a_tan").max(), a2=pl.col("a_tan").top_k(2).min())
         .with_columns(a2=pl.when(pl.col("n") >= 2).then(pl.col("a2")))
         .collect())
    bin_parts.append(d.with_columns(season=pl.lit(yr)))
    print(f"{yr}: {raw.height:,} frames | REG player-plays with a snap {gp_y.height:,} | bin rows {d.height:,}")
    del raw, d
    done(f"2b games {yr}")

gp = pl.concat(gp_parts).with_columns((pl.col("pass_result") != "").alias("dropback")).drop("pass_result")
gp.write_parquet(W + "siga_game_plays.parquet")
pl.concat(bin_parts).write_parquet(W + "sigb_game_bins.parquet")
print("game player-plays:", gp.height, "| players:", gp["nfl_id"].n_unique())
del gp_parts, bin_parts, gp
""")

# =====================================================================================================
md(r"""
## 3. Engine curves: acceleration-speed profiles
Plain English: an athlete's "engine curve" plots the best acceleration he produces at each speed. It falls roughly in
a straight line from a0 (acceleration from a standstill) to v0 (the speed where he can no longer accelerate). I fit
that line in the Combine Forty and in games (in-situ method of Morin et al. 2021).

- Fit: per 0.2 yd/s speed bin the top accelerations; a = a0 − (a0/v0)·v; one outlier pass (95% band), then refit.
- Fit window starts at 2.0 yd/s for OL/DL, 2.5 for TE, 3.0 for WR/DB.
- Combine: accelerating phase of each clean Forty attempt (up to max speed), pooled per player.
- Games: per play and speed bin, the two highest accelerations (built in section 2); bins need ≥ 5 frames and the fit ≥ 8 points.
  The game value used in the analysis (100 plays × 100 draws) is fitted in section 4. The profiles below are the
  upstream SIGNAL-B step; the analysis uses only its all-plays line (a reference line in the hero figure).
""")

code(r"""
V_LO = {"OL": 2.0, "DL": 2.0, "TE": 2.5, "WR": 3.0, "DB": 3.0}


def fit_line(v, a, min_pts=6):
    # returns dict(a0, v0, slope, n, r2) or None
    v, a = np.asarray(v, float), np.asarray(a, float)
    m = np.isfinite(v) & np.isfinite(a)
    v, a = v[m], a[m]
    if len(v) < min_pts:
        return None
    for it in range(2):
        b, c = np.polyfit(v, a, 1)
        res = a - (b * v + c)
        if it == 0:
            keep = np.abs(res) <= 1.96 * res.std(ddof=2) if len(v) > 3 else np.ones(len(v), bool)
            if keep.sum() >= min_pts:
                v, a = v[keep], a[keep]
    if b >= 0 or c <= 0:
        return dict(a0=np.nan, v0=np.nan, slope=b, n=len(v), r2=np.nan)
    r2 = 1 - ((a - (b * v + c)) ** 2).sum() / ((a - a.mean()) ** 2).sum()
    return dict(a0=c, v0=-c / b, slope=b, n=len(v), r2=r2)


def auc(a0, v0, lo, hi):
    # area under a = a0 (1 - v/v0), clipped at 0, between speeds lo and hi
    if not np.isfinite(a0) or not np.isfinite(v0) or hi <= lo:
        return np.nan
    hi_ = min(hi, v0)
    if hi_ <= lo:
        return 0.0
    f = lambda v: a0 * (v - v * v / (2 * v0))
    return f(hi_) - f(lo)
""")

code(r"""
# ---- Combine profiles from the Forty (clean attempts) ----
cpos = players.select("nfl_id", "combine_position")
glitch = att40.select("event_id", "start_glitch")
ctf = (ct40.join(glitch, on="event_id", how="left").filter(~pl.col("start_glitch").fill_null(False))
       .join(cpos, on="nfl_id", how="left")
       .with_columns(ss=pl.col("s").rolling_mean(3, center=True).over("event_id"))
       .with_columns(a_tan=((pl.col("ss").shift(-1) - pl.col("ss").shift(1)) / 0.2).over("event_id")))


def mono_exp(t, vmax, tau, td):
    return np.where(t > td, vmax * (1 - np.exp(-(t - td) / tau)), 0.0)


def accel_points(g, vlo):
    ss, a = g["ss"].to_numpy(), g["a_tan"].to_numpy()
    ok = np.isfinite(ss) & np.isfinite(a)
    imax = int(np.nanargmax(np.where(ok, ss, -1)))
    idx = np.arange(len(ss))
    keep = ok & (idx <= imax) & (ss >= vlo)
    return ss[keep], a[keep]


def binned_max(v, a):
    b = np.floor(v / BIN).astype(int)
    vb, ab = [], []
    for k in np.unique(b):
        m = b == k
        vb.append((k + 0.5) * BIN)
        ab.append(a[m].max())
    return np.array(vb), np.array(ab)


rows, prow = [], []
for (eid,), g in ctf.group_by("event_id", maintain_order=True):
    pos_ = g["combine_position"][0]
    vlo = V_LO.get(pos_, 2.5)
    v, a = accel_points(g, vlo)
    f = fit_line(*binned_max(v, a), min_pts=5) or {}
    s = g["s"].to_numpy()
    t = np.arange(len(s)) * 0.1
    try:
        (vm, tau, td), _ = curve_fit(mono_exp, t, s, p0=[s.max(), 1.0, -0.3], maxfev=5000)
        ex = dict(exp_vmax=vm, exp_tau=tau, exp_a0=vm / tau)
    except Exception:
        ex = dict(exp_vmax=np.nan, exp_tau=np.nan, exp_a0=np.nan)
    rows.append(dict(event_id=eid, nfl_id=g["nfl_id"][0], draft_year=g["draft_year"][0], attempt=g["attempt"][0],
                     combine_position=pos_, a0=f.get("a0", np.nan), v0=f.get("v0", np.nan),
                     slope=f.get("slope", np.nan), npts=f.get("n", 0), r2=f.get("r2", np.nan),
                     smax=float(np.nanmax(g["ss"].to_numpy())), **ex))
batt = pl.DataFrame(rows)
batt.write_parquet(W + "sigb_combine_attempts.parquet")

for (pid,), g in ctf.group_by("nfl_id", maintain_order=True):
    pos_ = g["combine_position"][0]
    vlo = V_LO.get(pos_, 2.5)
    vs, as_ = [], []
    for (_,), ga in g.group_by("event_id"):
        v, a = accel_points(ga, vlo)
        vs.append(v)
        as_.append(a)
    vb, ab = binned_max(np.concatenate(vs), np.concatenate(as_))
    f = fit_line(vb, ab, min_pts=5) or {}
    prow.append(dict(nfl_id=pid, combine_position=pos_, c_a0=f.get("a0", np.nan), c_v0=f.get("v0", np.nan),
                     c_slope=f.get("slope", np.nan), c_npts=f.get("n", 0), c_r2=f.get("r2", np.nan),
                     c_smax=float(np.nanmax(g["ss"].to_numpy())), c_vlo=vlo, c_n_att=g["event_id"].n_unique()))
cprof = pl.DataFrame(prow)
ex = batt.group_by("nfl_id").agg(c_exp_a0=pl.col("exp_a0").mean(), c_exp_vmax=pl.col("exp_vmax").mean())
cprof = cprof.join(ex, on="nfl_id", how="left")
cprof.write_parquet(W + "sigb_combine_profiles.parquet")
print("Forty attempts fitted:", batt["a0"].is_not_nan().sum(), "of", batt.height, "| players with a profile:",
      cprof["c_a0"].is_not_nan().sum())
print(cprof.group_by("combine_position").agg(pl.len(), pl.col("c_a0").median(), pl.col("c_v0").median(),
                                             pl.col("c_r2").median()).sort("combine_position"))
del ctf
done("3a combine profiles")
""")

md(r"""
**Note:** the next cell is the upstream SIGNAL-B step (b04, 100 plays × 5 draws). Its output (`sigb_profiles`) is used
only for the all-plays reference line of the hero player. The game a0 used in the analysis is computed in section 4
from 100 draws (pre-registration Deviation 7).
""")

code(r"""
# ---- Upstream b04 game profiles (only the all-plays line is used downstream) ----
K, R = 100, 5
MIN_BIN_FRAMES, MIN_PTS = 5, 8
gb = pl.read_parquet(W + "sigb_game_bins.parquet")
cp = pl.read_parquet(W + "clean_players.parquet")
cprof_ = pl.read_parquet(W + "sigb_combine_profiles.parquet").drop("combine_position")
posmap = dict(zip(cp["nfl_id"], cp["combine_position"]))

plays = gb.select("nfl_id", "game_id", "play_id").unique().sort("nfl_id", "game_id", "play_id")
nplays_b = plays.group_by("nfl_id").len().rename({"len": "g_plays"})
rng = np.random.default_rng(SEED)
for r in range(R + 1):            # draw R is used for the disjoint halves
    plays = plays.with_columns(pl.Series(f"u{r}", rng.random(plays.height)))
    plays = plays.with_columns(pl.col(f"u{r}").rank("ordinal").over("nfl_id").alias(f"rk{r}"))
gb = gb.join(plays, on=["nfl_id", "game_id", "play_id"])


def envelopes(sub):
    return (sub.group_by("nfl_id", "bin")
            .agg(n=pl.col("n").sum(), a=explode_nonnull(pl.concat_list("a1", "a2")).top_k(2))
            .filter(pl.col("n") >= MIN_BIN_FRAMES)
            .with_columns(v=(pl.col("bin").cast(pl.Float64) + 0.5) * BIN))


def fit_all(env, tag):
    rows = []
    for (pid,), e in env.group_by("nfl_id"):
        e = e.filter(pl.col("v") >= V_LO.get(posmap.get(pid), 2.5))
        if e.height == 0:
            continue
        exx = e.explode("a")
        f = fit_line(exx["v"].to_numpy(), exx["a"].to_numpy(), min_pts=MIN_PTS) or {}
        rows.append({"nfl_id": pid, f"{tag}_a0": f.get("a0", np.nan), f"{tag}_v0": f.get("v0", np.nan),
                     f"{tag}_slope": f.get("slope", np.nan), f"{tag}_r2": f.get("r2", np.nan),
                     f"{tag}_vtop": float(e["v"].max())})
    return pl.DataFrame(rows)


allf = fit_all(envelopes(gb), "gall")                       # all plays (reference only: exposure-biased)
eligible = gb.join(nplays_b.filter(pl.col("g_plays") >= K), on="nfl_id", how="semi")
draws = [fit_all(envelopes(eligible.filter(pl.col(f"rk{r}") <= K)), "d").with_columns(draw=pl.lit(r)) for r in range(R)]
dr = pl.concat(draws).with_columns(pl.col(pl.Float64).fill_nan(None))
gprof = dr.group_by("nfl_id").agg(g_a0=pl.col("d_a0").mean(), g_v0=pl.col("d_v0").mean(),
                                  g_slope=pl.col("d_slope").mean(), g_r2=pl.col("d_r2").mean(),
                                  g_vtop=pl.col("d_vtop").median(), g_ndraws=pl.col("d_a0").count())
el2 = gb.join(nplays_b.filter(pl.col("g_plays") >= 2 * K), on="nfl_id", how="semi")
h0 = fit_all(envelopes(el2.filter(pl.col(f"rk{R}") <= K)), "h0")
h1 = fit_all(envelopes(el2.filter((pl.col(f"rk{R}") > K) & (pl.col(f"rk{R}") <= 2 * K))), "h1")

prof = (cp.select("nfl_id", "display_name", "combine_position", "nfl_position", "draft_class", "undrafted",
                  "log_pick", "draft_overall_pick", "combine_height", "combine_weight", "forty", "ten_yd_split",
                  "vertical", "broad_jump", "ngs_athleticism_score", "reg_plays", "reg_games",
                  "career_offensive_snaps", "career_defensive_snaps")
        .join(cprof_, on="nfl_id", how="left").join(nplays_b, on="nfl_id", how="left")
        .join(gprof, on="nfl_id", how="left").join(allf, on="nfl_id", how="left")
        .join(h0, on="nfl_id", how="left").join(h1, on="nfl_id", how="left")
        .with_columns(g_vlo=pl.col("combine_position").replace_strict(V_LO, default=2.5, return_dtype=pl.Float64)))
prof = prof.with_columns(pl.col(pl.Float64).fill_nan(None))


def cap(r):
    vals = [r[k] for k in ("g_vlo", "g_vtop", "c_smax", "g_a0", "g_v0", "c_a0", "c_v0")]
    if any(v is None for v in vals):
        return None
    lo, hi = r["g_vlo"], min(r["g_vtop"], r["c_smax"])
    num, den = auc(r["g_a0"], r["g_v0"], lo, hi), auc(r["c_a0"], r["c_v0"], lo, hi)
    return num / den if (den and den > 0 and np.isfinite(num)) else None


prof = prof.with_columns(cap_auc=pl.Series([cap(r) for r in prof.iter_rows(named=True)], dtype=pl.Float64),
                         ratio_a0=pl.col("g_a0") / pl.col("c_a0"), ratio_v0=pl.col("g_v0") / pl.col("c_v0"),
                         log_plays=pl.col("g_plays").cast(pl.Float64).log())
prof.write_parquet(W + "sigb_profiles.parquet")
print("players with a fixed-100 game profile:", prof["g_a0"].is_not_null().sum(), "| with Combine too:",
      prof["cap_auc"].is_not_null().sum())
print(prof.group_by("combine_position").agg(n_game=pl.col("g_a0").is_not_null().sum(), g_a0=pl.col("g_a0").median(),
                                            g_v0=pl.col("g_v0").median(), c_a0=pl.col("c_a0").median(),
                                            capacity_used=pl.col("cap_auc").median()).sort("combine_position"))
del gb, eligible, el2, plays, dr, draws
done("3b game profiles")
""")

# =====================================================================================================
import ast
import re

SCRIPTS = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "scripts", "")


def port(name):
    # Exact port of a final-step script: drop the module docstring, the sys.path / project imports and the
    # hard-coded data folder; map derived-table and summary-CSV paths to the notebook working folder (P = W);
    # map raw competition tables to the in-memory copies read in sections 1-2.
    src = open(SCRIPTS + name, encoding="utf-8").read()
    tree = ast.parse(src)
    body0 = tree.body[0]
    if isinstance(body0, ast.Expr) and isinstance(body0.value, ast.Constant) and isinstance(body0.value.value, str):
        src = "\n".join(src.splitlines()[body0.end_lineno:])
    src = re.sub(r"^from f00_common import \([^)]*\)[^\n]*\n", "", src, flags=re.M)
    out = []
    for ln in src.splitlines():
        s = ln.strip()
        if s in ("import sys", "import numpy as np", "import polars as pl", "from scipy import stats",
                 'sys.path.insert(0, "scripts")', 'P = "data/parquet/"'):
            continue
        if s.startswith("from b00_asprofile import") or s.startswith("from f00_common import"):
            continue
        out.append(ln)
    src = "\n".join(out).strip("\n")
    rep = {
        'pl.read_parquet(P + "games.parquet")': "read_games()",
        'pl.read_parquet(P + "player_play.parquet")': "pp_raw",
        'pl.read_parquet(P + "combine_tracking.parquet")': "ct40",
        '"docs/handoffs/': 'W + "',
        'pl.concat_list("a1", "a2").list.explode(keep_nulls=False, empty_as_null=False)':
            'explode_nonnull(pl.concat_list("a1", "a2"))',
    }
    for a, b in rep.items():
        src = src.replace(a, b)
    assert "data/parquet" not in src and "docs/handoffs" not in src, name
    return src


md(r"""
## 4. Final step 1: one value per player and quality, plus reliabilities
Plain English: turn attempts and plays into one Combine number and one game number per player for each of the six
qualities, and measure how repeatable each number is.

| quality | Combine value | game value |
|---|---|---|
| top speed | max speed per clean Forty attempt, mean over attempts | max over a random 100-play sample, mean of 100 draws |
| 40-start acceleration (a0) | engine-curve intercept, Forty | engine-curve intercept on the 100-play envelope, mean of 100 draws |
| multi-drill acceleration | max a_t, z-scored within drill × year × group, averaged over drills (≥ 3 drills) | max over 100 plays, 100 draws |
| re-acceleration at speed | same, a_t at speed > 4 yd/s | same |
| braking | same, −a_t, drills except the Forty | same |
| turning force | same, a_n at speed > 1 yd/s, drills except the Forty | same |

- **Why a fixed 100-play sample:** a maximum grows with the number of plays, so players with more snaps would look faster.
  Every player gets the same number of plays. Averaging 100 independent draws removes the luck of any one draw.
- **Determinism:** every table is sorted by player, game and play before a random number is attached, so the draws do
  not depend on the order in which an earlier step happened to write its rows (pre-registration Deviation 7).
- **Plausibility ceiling:** a play's value is dropped above 12.0 yd/s (speed) or 11.0 yd/s² (any acceleration).
- **Floor:** at least 100 regular-season plays with a snap.
- **Reliability:** Combine = attempt 1 vs 2 (top speed, a0) or odd vs even drills (composites), Spearman-Brown to 2.
  Game = a 100-play sample from odd games vs one from even games, averaged over the draws (no step-up: a max is not an
  average), plus the reliability of the draw mean itself.

This step takes most of the runtime (100 engine-curve fits per player).
""")

code("P = W   # the final-step code reads and writes the notebook working folder\n\n" + port("f01_qualities.py") +
     '\ndone("4 final qualities")')

md(r"""
## 5. Final step 2: the transfer map
Plain English: for each position group and quality, does a player's Combine value predict his game value after
height, weight, draft class and draft pick?

- **Controls:** height, weight, draft-class dummies, log pick plus an undrafted dummy (dropped if fewer than 3 undrafted).
- **Primary statistic:** partial correlation (both sides residualised on the controls), player bootstrap CI (2,000),
  t-test p and permutation p (10,000). Monte Carlo SE of r over the game draws (10 batches of 10 draws).
- **Multiple testing:** Benjamini-Hochberg and Bonferroni over the 24 primary cells (4 groups × 6 qualities).
  TE is annotation only.
- **Beyond official:** the same partial r with the matched official test (forty, 10-yard split, short shuttle or
  three-cone) and the two NGS scores added to the controls; plus the official test's own partial r on the same players.
- **Disattenuated r** uses the draw-mean game reliability and is shown as interpretable only when both reliabilities are ≥ 0.30.

The first cell holds the shared helpers (least squares, partial r, bootstrap, permutation, BH).
""")

code(port("f00_common.py"))

code(port("f02_transfer.py") + '\ndone("5 transfer map")')

md(r"""
## 6. Final step 3: robustness and placebos
For every primary cell: leave one draft class out, a 200-play floor, no draft pick, the p90 instead of the max, a
role-share control (edge / tackle / slot / outside-corner share), 2023-24 vs 2025 direction check, missing official
data (mean-imputed with a missing flag), and 1,000 mismatched-player shuffles within draft class.
Placebo matrix: every Combine quality against every game quality, per group (the 120 off-diagonal pairs should look like noise).
""")

code(port("f03_robustness.py") + '\ndone("6 robustness")')

md(r"""
## 7. Final step 4: the outcome chain (mediation)
Plain English: if a Combine movement shows up in games, does the game movement then help the player win his rep?
One pre-registered chain per group: DL multi-drill acceleration → game acceleration → get-off; OL multi-drill
acceleration → game acceleration → pressure-allowed rate; WR top speed → game top speed → route-adjusted separation.
DB has no defender-side coverage outcome in `player_play`, so it is not tested.

Outcomes are regular season, not nullified, at least 100 outcome snaps (sensitivity 50), and empirical-Bayes shrunk
within group. All variables are standardised; indirect effect = a × b with a 2,000-sample player bootstrap.
""")

code("def read_games():\n    return read(\"games\")\n\n\n" + port("f04_mediation.py") + '\ndone("7 mediation")')

md(r"""
## 8. Final step 5: making it usable
1. **Scouting lines** in football units: game top speed (mph) per 1 mph of tracked Combine top speed, per group and
   pooled (group fixed effects), with the official forty for comparison (game mph per 0.1 s faster forty). Plus the DL
   acceleration line beyond the 10-yard split.
2. **Trust table:** "trust" = BH-significant, same sign leaving out any draft class, at the 200-play floor and without
   pick; "use with care" = suggestive, or significant but fragile. Fragility rule: a non-top-speed "trust" cell becomes
   "use with care" when its p90 sensitivity CI includes 0.
3. **Case studies:** players whose tracked top speed disagrees with what their forty implies by more than 1 SD, and
   which way their games went. (Kept for the record. The v2 writeup no longer uses them: counting residual signs is
   not a decision test, and the direct stopwatch-tie test in 8b supersedes it.)
4. **Hero player** for the engine-curve figure (WR rule, fixed in the pre-registration) and his curve data.
""")

code(port("f05_usable.py") + '\ndone("8 usable outputs")')

md(r"""
## 8b. Decision tests (pre-registration Addendum A, written before this code existed)
Plain English: the transfer map shows Combine and game top speed move together. These tests ask whether the sensor
helps a decision the stopwatch could not make alone. Draft pick is left out: a team choosing before the draft does
not know it.

- **A1 stopwatch tie:** every pair of players in the same group and draft class whose official forties differ by
  0.02 s or less. Does the higher tracked top speed pick the faster game player? Null 50%. Player bootstrap
  (2,000) within group x class. Sensitivities: pairs also within 15 lb; a 0.03 s tie.
- **A2 held-out prediction:** game top speed (mph) from forty + height + weight + class (B0) vs B0 + tracked top
  speed (B1), OLS per group. Leave one player out (primary, paired MAE difference with a player bootstrap); leave one
  class out with errors centred within the held-out class (a draft board ranks within a class), plus within-class
  Spearman.
- **A3 equivalence:** for the 20 non-top-speed cells, a 90% player-bootstrap CI of the partial r against +-0.30
  (two one-sided tests at 0.05). The bound sits below the weakest top-speed transfer (0.37) and was set after those
  results were known.
""")

code(port("f06_decision.py") + '\ndone("8b decision tests")')

md(r"""
## 8c. Snap-count curve (Addendum B, descriptive)
For players with at least 400 tracked regular-season plays: the exact expected maximum of per-play top speed over a random
n-play sample (order statistics, no randomness), and how an all-plays maximum vs the 100-play value relates to
playing time.
""")

code(port("f07_exposure.py") + '\ndone("8c snap-count curve")')

md(r"""
## 8d. Follow-ups from review round 2 (pre-registration Addendum C, written before this code existed)
- **C1 (test):** partial r of Combine top speed with the raw all-plays game maximum vs the expected 100-play maximum,
  same players and controls; mean of the four group differences, player bootstrap. Sensitivity without draft pick.
  Descriptive: share of players whose group rank moves 5+ places.
- **C2:** attempt-to-attempt repeatability of the part of sensor top speed that the official forty does not explain.
  Both residuals share the official time, so timing error can inflate repeatability.
- **C3 (descriptive):** a 40-to-game-speed card per group (forty + height + weight), 80% leave-one-out range.
""")

code(port("f08_followups.py") + '\ndone("8d follow-ups")')

md(r"""
## 8e. Next season (pre-registration Addendum D, written before this code existed)
Plain English: if equal-snap speed measures the athlete rather than his playing time, it should forecast next season
better than the raw maximum does.

- **Sample:** each DL/OL/WR/DB player's first two consecutive seasons with at least 100 plays each (one pair per player).
- **Season 1:** raw maximum (RAW1) and equal-snap speed (FIX1, exact expected max of 100 plays, the 8c formula).
- **D1 (primary):** per group r(FIX1, FIX2) - r(RAW1, FIX2); mean of four groups, 2,000 player bootstraps.
  Secondary target: the season-2 90th percentile. Reported with its bias: the season-2 raw maximum (favors RAW1).
- **D2 (secondary):** after one season, does Combine top speed or the official 40 still add, holding FIX1 fixed?
""")

code(port("f09_next_season.py") + '\ndone("8e next season")')

md(r"""
## 8f. Faster than timed (pre-registration Addendum E, written before this code existed)
Plain English: predict each player's equal-snap speed from his official 40, height and weight (within group and
season) and keep the gap. Does a player who beats his 40 in season 1 beat it again in season 2?

- **E1 (primary):** per group partial r(FIX1, FIX2 | 40, height, weight); mean of four, player bootstrap.
- **Contrast:** the same with raw maxima. **Sensitivity:** plus role share.
- **Deviation E-1 (added after E1 ran):** for DB, role = share of plays at HIGH_SAFETY (slot corners and deep safeties
  get different chances to run fast; outside-corner share cannot separate them).
""")

code(port("f10_faster_than_timed.py") + '\ndone("8f faster than timed")')

md(r"""
## 8g. Sensor preview and confound checks (pre-registration Addendum F; not blind)
Written after an outside review had run exploratory versions of F1, F3 and F4; the addendum lists what was seen.
- **F1:** does Combine sensor top speed, beyond the 40 and size, relate to the season-1 and season-2 gaps?
- **F2 (unseen):** does adding sensor top speed improve a leave-one-out forecast of season-2 equal-snap speed?
- **F3:** the faster-than-timed repeat with extra controls (sensor, pick, season pair, play counts, DB deep-zone share)
  and with leave-one-out residuals.
- **F4:** a season's 95th-percentile play as a comparator for D1 and E1.
- **F5:** on the 232-player sample, sensor top speed beyond the 40 against game top speed.
""")

code(port("f11_sensor_and_checks.py") + '\ndone("8g sensor and checks")')

md(r"""
## 8h. Decomposition, pre-draft size, intervals and pricing (pre-registration Addendum G; partly not blind)
- **G1:** the season-to-season covariance of equal-snap speed split exactly (same OLS regressors both seasons) into the
  part the 40 + size see, the part the sensor adds, and the game-only part.
- **G2:** game mph per sensor mph beyond the 40 (232 players), per 1 SD; the sensor-gap link with the 10-yard split held fixed.
- **G3:** Wilson intervals for the repeat shares and the sign-agreement base rate.
- **G4:** do earlier picks go to players who play faster than their 40?
""")

code(port("f12_decompose.py") + '\ndone("8h decomposition")')

md(r"""
## 8i. Comparator, within-season check and role (pre-registration Addendum H; partly not blind)
Written after the 95th-percentile results of Addendum F were known; nothing else here had been computed.
- **H1:** leave-one-out forecasts of the season-2 90th-percentile play (primary target, fixed in advance) from the
  40 + size, alone and plus season-1 equal-snap speed, 95th percentile or raw maximum; paired bootstrap of the errors.
- **H2:** each player's first season with 100+ plays in weeks 1-9 and in weeks 10-18: does the gap repeat within a season?
- **H3:** the repeat with two role shares from both periods held fixed. **H4:** the decision-card illustration rule.

**Using the right baseline.** The full-season card in section 8d estimates full-season equal-snap speed at median
size. It is not a week-9 threshold. Here, `flag_block` fits each group's weeks 1-9 measure to the official 40,
height and weight and computes leave-one-player-out expectations (`loo`). The early gap is the observed early
measure minus that early expectation. `gaps2["fix"][0]` and `gaps2["p95"][0]` below contain those gaps; subtracting
them from `A2["fix1"]` or `A2["p951"]` recovers the corresponding expected speeds. The equal-snap gaps are also
exported in `final_validation_players.csv` (`gap1`, with expectation `fix1 - gap1`). Use all plays through week 9,
with at least 100 early plays. An equal-snap gap beyond +-0.5 mph flags a speed review; p95 is preferred for
forecasting late-half p90. Keeping a flag means retaining its sign, not necessarily retaining a 0.5 mph gap.

**Calibration boundary.** This validation fits retrospective cohorts selected for 100+ plays in both halves.
The late-half role controls are sensitivity checks, not features available at week 9. A live application needs
historical calibration for the same measure and window, fixed before evaluating new players. The present check
does not establish first-100-play reliability or performance for players who subsequently lose playing time.
""")

code(port("f13_validation.py") + '\ndone("8i validation")')


# =====
def strip_doc(src):
    tree = ast.parse(src)
    b0 = tree.body[0]
    if isinstance(b0, ast.Expr) and isinstance(b0.value, ast.Constant) and isinstance(b0.value.value, str):
        src = "\n".join(src.splitlines()[b0.end_lineno:])
    return src.strip("\n")


def port_viz(name):
    src = strip_doc(open(SCRIPTS + name, encoding="utf-8").read())
    out = []
    for ln in src.splitlines():
        s = ln.split("#")[0].strip()
        if s in ("import sys", 'sys.path.insert(0, "scripts")', 'P = "data/parquet/"', "import v00_style as S") \
                or s.startswith("from f00_common import"):
            continue
        out.append(ln)
    src = "\n".join(out)
    rep = {'"docs/handoffs/': 'WORKDIR + "', '"data/parquet/': 'WORKDIR + "',
           'fig.savefig("figures/cover.png", dpi=150)\nplt.close(fig)':
               'fig.savefig(FIG + "cover.png", dpi=150)\nplt.show()\nplt.close(fig)',
           'print("saved figures/cover.png")': 'print("saved cover.png")',
           'pl.scan_parquet(P + "combine_tracking.parquet")': 'scan("combine_tracking")',
           """pl.scan_parquet(P + f"game_tracking_{best['season']}.parquet")""": """scan(f"game_tracking_{best['season']}")""",
           'pl.scan_parquet(P + f"game_tracking_{season}.parquet")': 'scan(f"game_tracking_{season}")',
           'fig.savefig("figures/cover_v3.png", dpi=150)\nplt.close(fig)':
               'fig.savefig(FIG + "cover_v3.png", dpi=150)\nplt.show()\nplt.close(fig)',
           'print("saved figures/cover_v3.png")': 'print("saved cover_v3.png")',
           'from v10_hero_field import CMAP, IDS, M, NORM, draw_field, ft, play_at\n': '',
           'anim.save("figures/fig1_hero_play.gif"': 'anim.save(FIG + "fig1_hero_play.gif"',
           'print("saved figures/fig1_hero_play.gif"': 'print("saved fig1_hero_play.gif"'}
    for a, b in rep.items():
        src = src.replace(a, b)
    assert "data/parquet" not in src and "docs/handoffs" not in src and '"figures/' not in src, name
    assert "combine_tracking.parquet" not in src and "game_tracking_" not in src.replace('scan(f"game_tracking_', ""), name
    assert "figures/" not in src.replace('FIG + "', ""), name
    return src.strip("\n")


v00 = strip_doc(open(SCRIPTS + "v00_style.py", encoding="utf-8").read())
v00 = v00.replace('''    fig.savefig(f"figures/{name}.png", dpi=200)
    fig.savefig(f"figures/{name}.svg")
    plt.close(fig)
    print("saved figures/" + name + ".png/.svg")''', '''    fig.savefig(FIG + f"{name}.png", dpi=200)
    fig.savefig(FIG + f"{name}.svg")
    plt.show()
    plt.close(fig)''')
assert "figures/" not in v00
v00_cell = ("import types\n\nFIG = WORKDIR + \"figures/\"\nos.makedirs(FIG, exist_ok=True)\n\n\n"
            "def _v00_style():\n    # shared figure style (viz script v00), kept in its own namespace S\n"
            + "\n".join(("    " + l) if l.strip() else "" for l in v00.splitlines())
            + "\n    return types.SimpleNamespace(**{k: v for k, v in locals().items() if not k.startswith(\"_\")})\n\n\n"
            "S = _v00_style()")

md(r"""
## 9. Figures
The writeup's figures, ported from the viz scripts (`v00`-`v13`; v3 uses v10-v13 plus v02, v04 and v08). Each one reads only the summary tables built above
(`final_*.csv`, `final_hero_curve.parquet`, `final_case_pool.parquet`, `final_player_qualities.parquet`), never raw
tracking rows, and each asserts that its numbers match those tables. Images are saved to `WORK/figures/` and shown inline.

Palette roles are fixed: blue = Combine (tracked), orange = games, dark gray = the official forty, light gray = no evidence.
Typography: Times New Roman for all figure text. Runtimes without that installed font use an available serif fallback.
""")
code(v00_cell)
for f, title_ in [("v01_hero.py", "v2 hero (Addison) and v2 cover, kept for the record"),
                  ("v10_hero_field.py", "Figure 1 (Kinchens and Bishop on the field) and the Writeup cover"),
                  ("v14_hero_gif.py", "Figure 1 animated: the two plays at real speed"),
                  ("v15_decompose.py", "Figure 5: what the Combine sees of repeatable game speed"),
                  ("v11_problem.py", "Figure 2: a raw maximum rewards playing time"),
                  ("v12_proof.py", "Figure 3: three tests of equal-snap speed"),
                  ("v13_repeat.py", "Figure 4: faster than timed repeats, across seasons and within one"),
                  ("v08_stopwatch.py", "Sensor vs stopwatch decision tests (v2 figure; numbers quoted in the writeup)"),
                  ("v02_transfer_map.py", "Figure 6: transfer map"), ("v04_robustness.py", "Robustness (v2 figure)"),
                  ("v09_exposure.py", "v2 Figure 5 (snap-count curve), kept for the record")]:
    code(f"# {title_}\n" + port_viz(f) + ('\ndone("9 figures")' if f.startswith("v09") else ""))


# =====
md(r"""
## 10. Reproducibility check
The headline numbers quoted in the writeup (`analysis.md` sections 10 and 11, 2026-10-11), hard-coded here and compared with
what this run produced. The pipeline is deterministic (sorted rows, fixed seeds), so every value, including bootstrap
CI ends, must match to its stated rounding (±0.005 for two-decimal values, ±0.0005 for three-decimal values; counts
exactly). A failing row means the writeup and the notebook disagree.
""")

code(r"""
G = pl.read_csv(WORKDIR + "final_transfer_grid.csv")
RB = pl.read_csv(WORKDIR + "final_robustness.csv")
RL = pl.read_csv(WORKDIR + "final_reliability.csv")
SC = pl.read_csv(WORKDIR + "final_scouting.csv")
MD = pl.read_csv(WORKDIR + "final_mediation.csv").filter(pl.col("floor") == 100)
PM = pl.read_csv(WORKDIR + "final_placebo_matrix.csv")


def gv(df, col, **kw):
    for k, v in kw.items():
        df = df.filter(pl.col(k) == v)
    assert df.height == 1, (col, kw, df.height)
    return df[col][0]


PT, P3 = 0.005, 0.0005      # two-decimal and three-decimal rounding
checks = []


def chk(name, got, want, tol=PT):
    checks.append(dict(check=name, got=float(got), expected=float(want), tol=tol, ok=bool(abs(got - want) <= tol + 1e-12)))


def cell_(g, q, col, df=None):
    return gv(G if df is None else df, col, group=g, quality=q)


# top-speed transfer, partial r [CI]
for g, (r, lo, hi) in {"DL": (.47, .23, .66), "OL": (.37, .11, .57), "WR": (.52, .29, .70), "DB": (.47, .22, .66)}.items():
    chk(f"top speed {g}: partial r", cell_(g, "top_speed", "r_partial"), r)
    chk(f"top speed {g}: CI lo", cell_(g, "top_speed", "r_lo"), lo)
    chk(f"top speed {g}: CI hi", cell_(g, "top_speed", "r_hi"), hi)
prim = G.filter(pl.col("primary"))
chk("grid: tests", prim.height, 24, 0)
chk("grid: cells with p < .05", (prim["p"] < 0.05).sum(), 5, 0)
chk("grid: cells passing BH", (prim["q_bh"] < 0.05).sum(), 5, 0)
chk("grid: cells passing Bonferroni", (prim["bonf_p"] < 0.05).sum(), 4, 0)
mc = [cell_(g, "top_speed", "mc_se") for g in GROUPS4] + [cell_("WR", "cut", "mc_se"), cell_("DL", "accel", "mc_se")]
chk("Monte Carlo SE, headline cells: min", min(mc), .011, P3)
chk("Monte Carlo SE, headline cells: max", max(mc), .021, P3)
pooled = SC.filter((pl.col("line") == "top_speed") & (pl.col("group") == "POOLED"))
chk("scouting line, pooled (game mph per Combine mph)", pooled["estimate"][0], .53)
chk("scouting line: CI lo", pooled["lo"][0], .39)
chk("scouting line: CI hi", pooled["hi"][0], .67)
chk("scouting line: n", pooled["n"][0], 232, 0)
chk("forty equivalent (game mph per 0.1 s)", pooled["official_estimate"][0], .26)
chk("forty equivalent: CI lo", pooled["official_lo"][0], .18)
chk("forty equivalent: CI hi", pooled["official_hi"][0], .35)
chk("WR head-to-head: tracked", cell_("WR", "top_speed", "r_trk_same"), .52)
chk("WR head-to-head: forty", cell_("WR", "top_speed", "r_off_same"), -.45)
chk("OL tracked adds beyond forty", cell_("OL", "top_speed", "r_add"), .30)
chk("OL adds: CI lo", cell_("OL", "top_speed", "r_add_lo"), .00)
chk("OL adds: CI hi", cell_("OL", "top_speed", "r_add_hi"), .53)
chk("OL adds: BH q", cell_("OL", "top_speed", "q_bh_add"), .39)
chk("WR turning: partial r", cell_("WR", "cut", "r_partial"), .43)
chk("WR turning: CI lo", cell_("WR", "cut", "r_lo"), .16)
chk("WR turning: CI hi", cell_("WR", "cut", "r_hi"), .63)
chk("WR turning: BH q", cell_("WR", "cut", "q_bh"), .006, P3)
chk("WR turning: Bonferroni p", cell_("WR", "cut", "bonf_p"), .022, P3)
chk("WR turning: p90", cell_("WR", "cut", "r_p90", RB), .17)
chk("WR turning: 2025 class", cell_("WR", "cut", "r_2025", RB), .15)
chk("WR turning adds beyond forty", cell_("WR", "cut", "r_add"), .36)
chk("WR turning adds: CI lo", cell_("WR", "cut", "r_add_lo"), .05)
chk("WR turning adds: CI hi", cell_("WR", "cut", "r_add_hi"), .61)
chk("DL multi-drill accel: partial r", cell_("DL", "accel", "r_partial"), .17)
chk("DL multi-drill accel: CI lo", cell_("DL", "accel", "r_lo"), .01)
chk("DL multi-drill accel: CI hi", cell_("DL", "accel", "r_hi"), .40)
chk("DL multi-drill accel: p", cell_("DL", "accel", "p"), .15)
chk("DL multi-drill accel: p90", cell_("DL", "accel", "r_p90", RB), .31)
chk("DL multi-drill accel p90: CI lo", cell_("DL", "accel", "lo_p90", RB), .10)
chk("DL multi-drill accel p90: CI hi", cell_("DL", "accel", "hi_p90", RB), .48)
for g, r in {"DL": -.05, "OL": .15, "WR": .01, "DB": .01}.items():
    chk(f"a0 {g}", cell_(g, "a0", "r_partial"), r)
plc = PM.filter((pl.col("combine_quality") == "top_speed") & (pl.col("game_quality") == "decel"))
chk("placebo top speed -> braking: min r", plc["r"].min(), -.02)
chk("placebo top speed -> braking: max r", plc["r"].max(), .19)
chk("placebo top speed -> braking: all CIs span 0", int(((plc["lo"] < 0) & (plc["hi"] > 0)).all()), 1, 0)
offd = PM.filter(~pl.col("diagonal"))
chk("placebo matrix: off-diagonal pairs", offd.height, 120, 0)
chk("placebo matrix: off-diagonal p < .05", (offd["p"] < 0.05).sum(), 11, 0)
chk("placebo matrix: diagonal p < .05 (of 24)", (PM.filter(pl.col("diagonal"))["p"] < 0.05).sum(), 5, 0)
for g, (lo, hi) in {"DL": (.24, .58), "OL": (.28, .46), "WR": (.43, .63), "DB": (.41, .56)}.items():
    chk(f"leave-one-class-out top speed {g}: min", cell_(g, "top_speed", "loco_min", RB), lo)
    chk(f"leave-one-class-out top speed {g}: max", cell_(g, "top_speed", "loco_max", RB), hi)
for g, (rm, r1) in {"DL": (.79, .53), "OL": (.64, .22), "WR": (.69, .38), "DB": (.37, .17)}.items():
    chk(f"game reliability top speed {g}: draw-mean", gv(RL, "rel_game_max_drawmean", group=g, quality="top_speed"), rm)
    chk(f"game reliability top speed {g}: single sample", gv(RL, "rel_game_max", group=g, quality="top_speed"), r1)
crel = RL.filter((pl.col("quality") == "top_speed") & pl.col("group").is_in(GROUPS4))["rel_combine"]
chk("Combine reliability top speed: min", crel.min(), .95)
chk("Combine reliability top speed: max", crel.max(), .99)
for g, v in {"DL": .000, "OL": .029, "WR": .098}.items():
    chk(f"mediation indirect {g}", gv(MD, "indirect", group=g), v, P3)
chk("mediation: all indirect CIs span 0", int(((MD["indirect_lo"] < 0) & (MD["indirect_hi"] > 0)).all()), 1, 0)
SCW = SC.filter((pl.col("line") == "top_speed") & (pl.col("group") == "WR"))
chk("WR forty equivalent (game mph per 0.1 s)", SCW["official_estimate"][0], .32)
chk("WR forty equivalent: CI lo", SCW["official_lo"][0], .14)
chk("WR forty equivalent: CI hi", SCW["official_hi"][0], .52)
chk("top speed: largest shift without pick (<= .05)",
    min(.05, max(abs(cell_(g, "top_speed", "r_nopick", RB) - cell_(g, "top_speed", "r", RB)) for g in GROUPS4)), .05, 0)
# v2 decision tests (Addendum A) and snap-count curve (Addendum B)
TB = pl.read_csv(WORKDIR + "final_tiebreak.csv")
HO = pl.read_csv(WORKDIR + "final_heldout.csv")
EQ = pl.read_csv(WORKDIR + "final_equivalence.csv")
EC = pl.read_csv(WORKDIR + "final_exposure_r.csv")
tbp = TB.filter((pl.col("spec") == "primary") & (pl.col("group") == "POOLED"))
chk("tie test: pairs", tbp["pairs"][0], 274, 0)
chk("tie test: sensor right", tbp["correct"][0], 143, 0)
chk("tie test: share", tbp["share"][0], .52)
chk("tie test: CI lo", tbp["lo"][0], .41)
chk("tie test: CI hi", tbp["hi"][0], .62)
chk("tie test within 15 lb: share", gv(TB, "share", spec="sens: also within 15 lb", group="POOLED"), .53)
chk("tie test 0.03 s: share", gv(TB, "share", spec="sens: threshold 0.03 s", group="POOLED"), .52)
chk("tie test OL: share", gv(TB, "share", spec="primary", group="OL"), .58)
hop = HO.filter(pl.col("group") == "POOLED")
chk("held-out MAE baseline", hop["mae_b0"][0], .56)
chk("held-out MAE with sensor", hop["mae_b1"][0], .55)
chk("held-out MAE difference", hop["diff"][0], .01)
chk("held-out difference: CI lo", hop["lo"][0], -.01)
chk("held-out difference: CI hi", hop["hi"][0], .03)
chk("held-out OL rank corr, baseline", gv(HO, "rho_b0", group="OL"), .28)
chk("held-out OL rank corr, with sensor", gv(HO, "rho_b1", group="OL"), .39)
chk("equivalence: ruled out", (EQ["label"] == "rules out a top-speed-sized link").sum(), 12, 0)
chk("equivalence: inconclusive", (EQ["label"] == "inconclusive").sum(), 7, 0)
chk("equivalence: inconclusive DL", ((EQ["label"] == "inconclusive") & (EQ["group"] == "DL")).sum(), 3, 0)
EV = pl.read_csv(WORKDIR + "final_exposure_curve.csv").filter(pl.col("n") == 400)
chk("snap curve: pooled median gain 100 -> 400", gv(EC, "median_gain_100_to_400", group="POOLED"), 1.07)
chk("snap curve: smallest group gain", EV["gain_vs_100"].min(), .84)
chk("snap curve: largest group gain", EV["gain_vs_100"].max(), 1.58)
four = EC.filter(pl.col("group") != "POOLED")
chk("raw season max vs log plays: min r", four["r_raw_max_logplays"].min(), .30)
chk("raw season max vs log plays: max r", four["r_raw_max_logplays"].max(), .55)
chk("100-play max vs log plays: min r", four["r_e100_logplays"].min(), -.16)
chk("100-play max vs log plays: max r", four["r_e100_logplays"].max(), .19)
chk("p90 WR top speed: CI lo", cell_("WR", "top_speed", "lo_p90", RB), .24)
chk("p90 WR top speed: CI hi", cell_("WR", "top_speed", "hi_p90", RB), .67)
C1 = pl.read_csv(WORKDIR + "final_c1_rawmax.csv")
chk("C1 fixed vs raw: mean gain", gv(C1, "diff", controls="primary", group="MEAN4"), .13)
chk("C1: CI lo", gv(C1, "lo", controls="primary", group="MEAN4"), .02)
chk("C1: CI hi", gv(C1, "hi", controls="primary", group="MEAN4"), .22)
chk("C1 DB raw max r", gv(C1, "r_raw_max", controls="primary", group="DB"), .14)
chk("C1 no pick: mean gain", gv(C1, "diff", controls="no pick", group="MEAN4"), .06)
chk("C1 no pick: CI lo", gv(C1, "lo", controls="no pick", group="MEAN4"), -.04)
chk("C1 no pick: CI hi", gv(C1, "hi", controls="no pick", group="MEAN4"), .14)
chk("C1 share moving 5+ ranks", gv(C1, "share_move5", controls="primary", group="MEAN4"), .63)
C2 = pl.read_csv(WORKDIR + "final_c2_residual_rel.csv")
chk("C2 residual repeatability: min", C2["r_resid"].min(), .66)
chk("C2 residual repeatability: max", C2["r_resid"].max(), .74)
C3 = pl.read_csv(WORKDIR + "final_c3_card.csv").filter(pl.col("forty_label") == "median")
for g, (f, m, lo, hi, sl) in {"DL": (4.81, 16.3, 15.3, 17.4, .23), "OL": (5.13, 13.7, 12.7, 14.9, .15),
                              "WR": (4.46, 19.9, 19.2, 20.5, .32), "DB": (4.48, 19.4, 18.6, 20.2, .32)}.items():
    chk(f"card {g}: median forty", gv(C3, "forty", group=g), f)
    chk(f"card {g}: game mph", gv(C3, "pred_mph", group=g), m, .05)
    chk(f"card {g}: 80% lo", gv(C3, "lo80", group=g), lo, .05)
    chk(f"card {g}: 80% hi", gv(C3, "hi80", group=g), hi, .05)
    chk(f"card {g}: per 0.1 s", gv(C3, "per_0p1s", group=g), sl)
chk("hero is Jordan Addison", int(hero["display_name"] == "Jordan Addison"), 1, 0)
# v3: next season (Addendum D) and faster than timed (Addendum E)
NS = pl.read_csv(WORKDIR + "final_next_season.csv")
FT = pl.read_csv(WORKDIR + "final_faster_than_timed.csv")
FTP = pl.read_csv(WORKDIR + "final_faster_than_timed_players.csv")
chk("D1 players", gv(NS, "n", stat="D1 fix2", group="MEAN4"), 136, 0)
for st, (e, lo, hi) in {"D1 fix2": (.16, .07, .24), "D1 p90_2": (.16, .07, .28), "D1 raw2": (.04, -.07, .13),
                        "D2 combine top speed | FIX1": (.17, -.04, .36),
                        "D2 official 40 (faster +) | FIX1": (.18, -.01, .34)}.items():
    chk(f"{st}: estimate", gv(NS, "est", stat=st, group="MEAN4"), e)
    chk(f"{st}: CI lo", gv(NS, "lo", stat=st, group="MEAN4"), lo)
    chk(f"{st}: CI hi", gv(NS, "hi", stat=st, group="MEAN4"), hi)
for g, v in {"DL": .09, "OL": .18, "WR": .12, "DB": .24}.items():
    chk(f"D1 {g}", gv(NS, "est", stat="D1 fix2", group=g), v)
chk("D1 group gains all positive", int((NS.filter((pl.col("stat") == "D1 fix2") & (pl.col("group") != "MEAN4"))["est"] > 0).all()), 1, 0)
nsa = NS.filter((pl.col("stat") == "corr") & (pl.col("group") == "ALL"))
chk("log plays season 1 vs 2 (pooled r)", nsa["r_logplays_1_2"][0], .60)
nsg = NS.filter((pl.col("stat") == "corr") & (pl.col("group") != "ALL"))
chk("mean r FIX1 vs FIX2", nsg["r_fix1_fix2"].mean(), .59)
chk("mean r RAW1 vs FIX2", nsg["r_raw1_fix2"].mean(), .43)
chk("E1 players", gv(FT, "n", stat="E1 fixed 100 (primary)", group="MEAN4"), 114, 0)
for st, (e, lo, hi) in {"E1 fixed 100 (primary)": (.42, .23, .59), "contrast: raw max": (.20, -.01, .43),
                        "sens: + role share": (.42, .22, .60), "dev: + role, DB = high-safety share": (.43, .23, .60),
                        "diff fixed - raw": (.22, .01, .41)}.items():
    chk(f"{st}: estimate", gv(FT, "est", stat=st, group="MEAN4"), e)
    chk(f"{st}: CI lo", gv(FT, "lo", stat=st, group="MEAN4"), lo)
    chk(f"{st}: CI hi", gv(FT, "hi", stat=st, group="MEAN4"), hi)
for g, v in {"DL": .53, "OL": .40, "WR": .29, "DB": .47}.items():
    chk(f"E1 {g}", gv(FT, "est", stat="E1 fixed 100 (primary)", group=g), v)
chk("E1 WR CI includes 0", int(gv(FT, "lo", stat="E1 fixed 100 (primary)", group="WR") < 0), 1, 0)
chk("faster group n", gv(FT, "n", stat="persist: faster (>+0.5) stays positive"), 22, 0)
chk("faster group stays positive", gv(FT, "est", stat="persist: faster (>+0.5) stays positive"), .68)
chk("slower group n", gv(FT, "n", stat="persist: slower (<-0.5) stays negative"), 24, 0)
chk("slower group stays negative", gv(FT, "est", stat="persist: slower (<-0.5) stays negative"), .83)
chk("faster group season-2 gap (mph)", gv(FT, "est", stat="mean season-2 residual of the faster group (mph)"), .42)
chk("slower group season-2 gap (mph)", gv(FT, "est", stat="mean season-2 residual of the slower group (mph)"), -.48)
SCK = pl.read_csv(WORKDIR + "final_sensor_checks.csv")
for st, (e, lo, hi) in {"F1 sensor vs FIX1 | 40+size": (.37, .15, .52), "F1 sensor vs FIX2 | 40+size": (.20, .01, .40),
                        "F3 E1 + sensor": (.38, .17, .57), "F3 E1 + pick": (.45, .25, .61),
                        "F3 E1 + season pair": (.40, .22, .58), "F3 E1 + log plays": (.39, .18, .59),
                        "F4 D1 FIX1 vs p95_1 (target FIX2)": (-.02, -.11, .07), "F4 E1 with p95": (.60, .44, .74),
                        "F5 sensor vs game | 40 + primary controls": (.24, .09, .36)}.items():
    chk(f"{st}: estimate", gv(SCK, "est", stat=st, group="MEAN4"), e)
    chk(f"{st}: CI lo", gv(SCK, "lo", stat=st, group="MEAN4"), lo)
    chk(f"{st}: CI hi", gv(SCK, "hi", stat=st, group="MEAN4"), hi)
chk("F4 r p95_1 vs FIX2", gv(SCK, "est", stat="F4 r p95_1 vs FIX2", group="MEAN4"), .63)
chk("F4 r FIX1 vs FIX2 (E sample)", gv(SCK, "est", stat="F4 r FIX1 vs FIX2", group="MEAN4"), .61)
chk("F2 season-2 forecast gain (mph)", gv(SCK, "est", stat="F2 LOO MAE diff (B0 - B1, mph)", group="POOLED"), .00)
chk("F2 CI lo", gv(SCK, "lo", stat="F2 LOO MAE diff (B0 - B1, mph)", group="POOLED"), -.03)
chk("F2 CI hi", gv(SCK, "hi", stat="F2 LOO MAE diff (B0 - B1, mph)", group="POOLED"), .03)
chk("F2 MAE without sensor", gv(SCK, "est", stat="F2 LOO MAE B0 (mph)", group="POOLED"), .62)
chk("F3 DB + deep-zone share", gv(SCK, "est", stat="F3 E1 DB + deep-zone share (both seasons)", group="DB"), .46)
chk("F3 LOO fast n", gv(SCK, "n", stat="F3 LOO fast (>+0.5) stays positive", group="ALL"), 26, 0)
chk("F3 LOO fast stays positive", gv(SCK, "est", stat="F3 LOO fast (>+0.5) stays positive", group="ALL"), .73)
chk("F3 LOO slow n", gv(SCK, "n", stat="F3 LOO slow (<-0.5) stays negative", group="ALL"), 27, 0)
chk("F3 LOO slow stays negative", gv(SCK, "est", stat="F3 LOO slow (<-0.5) stays negative", group="ALL"), .81)
chk("F3 LOO WR fast n", gv(SCK, "n", stat="F3 LOO fast stays positive, by group", group="WR"), 4, 0)
chk("F3 LOO WR fast stays positive", gv(SCK, "est", stat="F3 LOO fast stays positive, by group", group="WR"), .50)
DCP = pl.read_csv(WORKDIR + "final_decompose.csv")
for st, (e, lo, hi) in {"G1 share seen by 40 + size": (.58, .41, .83), "G1 share added by sensor": (.07, .00, .22),
                        "G1 share game-only": (.35, .07, .49),
                        "G4 earlier pick vs season-1 equal-snap speed | 40+size": (.05, -.13, .25),
                        "G2 F1 season-1 gap with 10-yard split held fixed": (.35, .12, .52),
                        "G2 game mph per sensor mph beyond the 40": (.57, .19, .90),
                        "G2 game mph per 1 SD of sensor beyond the 40": (.15, .05, .21)}.items():
    chk(f"{st}: estimate", gv(DCP, "est", stat=st, group="MEAN4"), e)
    chk(f"{st}: CI lo", gv(DCP, "lo", stat=st, group="MEAN4"), lo)
    chk(f"{st}: CI hi", gv(DCP, "hi", stat=st, group="MEAN4"), hi)
for st, (e, lo, hi) in {"G1w share seen by 40 + size (covariance-weighted)": (.65, .54, .82),
                        "G1w share added by sensor (covariance-weighted)": (.07, .01, .16),
                        "G1w share game-only (covariance-weighted)": (.28, .12, .38)}.items():
    chk(f"{st}: estimate", gv(DCP, "est", stat=st, group="WEIGHTED"), e)
    chk(f"{st}: CI lo", gv(DCP, "lo", stat=st, group="WEIGHTED"), lo)
    chk(f"{st}: CI hi", gv(DCP, "hi", stat=st, group="WEIGHTED"), hi)
SCO = pl.read_csv(WORKDIR + "final_scouting.csv").filter((pl.col("line") == "top_speed") & (pl.col("group") == "POOLED"))
chk("Baseline: game mph per 0.1 s faster official 40", SCO["official_estimate"][0], .26)
chk("Baseline: CI lo", SCO["official_lo"][0], .18)
chk("Baseline: CI hi", SCO["official_hi"][0], .35)
for g, (a, b_, c) in {"DL": (.75, .07, .18), "OL": (.46, .03, .51), "WR": (.70, .04, .27), "DB": (.43, .13, .43)}.items():
    chk(f"G1 {g} seen by 40", gv(DCP, "est", stat="G1 share seen by 40 + size", group=g), a)
    chk(f"G1 {g} sensor", gv(DCP, "est", stat="G1 share added by sensor", group=g), b_)
    chk(f"G1 {g} game-only", gv(DCP, "est", stat="G1 share game-only", group=g), c)
for st, (e, lo, hi) in {"G3 fast (>+0.5) stays positive": (.73, .54, .86), "G3 slow (<-0.5) stays negative": (.81, .63, .92),
                        "G3 base rate: same sign, all players": (.61, .52, .70)}.items():
    chk(f"{st}: share", gv(DCP, "est", stat=st, group="ALL"), e)
    chk(f"{st}: lo", gv(DCP, "lo", stat=st, group="ALL"), lo)
    chk(f"{st}: hi", gv(DCP, "hi", stat=st, group="ALL"), hi)
chk("DB high-safety sensitivity, DB group", gv(FT, "est", stat="dev: + role, DB = high-safety share", group="DB"), .45)
VAL = pl.read_csv(WORKDIR + "final_validation.csv")
for st, smp, grp, (e, lo, hi) in [
        ("heldout MAE p95 - fix -> p902", "H1 seasons", "POOLED", (-.06, -.12, -.01)),
        ("heldout MAE b0 - fix -> p902", "H1 seasons", "POOLED", (.01, -.05, .07)),
        ("heldout MAE b0 - fix -> p902", "H2 halves", "POOLED", (.06, .01, .11)),
        ("repeat fix", "H2 halves", "MEAN4", (.52, .40, .64)),
        ("repeat fix + role both periods", "H2 halves", "MEAN4", (.52, .36, .67)),
        ("repeat fix + role both periods", "H1 seasons", "MEAN4", (.40, .12, .59)),
        ("repeat fix", "H1 seasons", "MEAN4", (.42, .23, .59)),
        ("repeat raw", "H1 seasons", "MEAN4", (.20, -.01, .43)),
        ("repeat p95", "H1 seasons", "MEAN4", (.60, .44, .74)),
        ("flag fix either keeps sign", "H2 halves", "ALL", (.77, .67, .85)),
        ("flag fix either keeps sign", "H1 seasons", "ALL", (.77, .64, .87))]:
    chk(f"{st} [{smp}]: estimate", gv(VAL, "est", stat=st, sample=smp, group=grp), e)
    chk(f"{st} [{smp}]: CI lo", gv(VAL, "lo", stat=st, sample=smp, group=grp), lo)
    chk(f"{st} [{smp}]: CI hi", gv(VAL, "hi", stat=st, sample=smp, group=grp), hi)
for st, smp, want, tol in [("heldout MAE p95 -> p902", "H1 seasons", .465, P3), ("heldout MAE fix -> p902", "H1 seasons", .526, P3),
                           ("heldout MAE raw -> p902", "H1 seasons", .562, P3),
                           ("flag fix base rate same sign", "H2 halves", .66, PT), ("flag fix base rate same sign", "H1 seasons", .61, PT),
                           ("flag p95 either keeps sign", "H2 halves", .80, PT), ("flag p95 either keeps sign", "H1 seasons", .85, PT),
                           ("H2 share rookie seasons", "H2 halves", .77, PT), ("H2 median week of 100th early play", "H2 halves", 4, 0),
                           ("H2 qualifiers with < 500 plays that season", "H2 halves", 69, 0)]:
    chk(f"{st} [{smp}]", gv(VAL, "est", stat=st, sample=smp, group="POOLED" if "MAE" in st else "ALL"), want, tol)
chk("H2 players", gv(VAL, "n", stat="H2 players", sample="H2 halves", group="ALL"), 151, 0)
chk("H2 flagged (equal-snap)", gv(VAL, "n", stat="flag fix either keeps sign", sample="H2 halves", group="ALL"), 87, 0)
chk("H1 flagged (equal-snap)", gv(VAL, "n", stat="flag fix either keeps sign", sample="H1 seasons", group="ALL"), 53, 0)
chk("H2 WR repeat", gv(VAL, "est", stat="repeat fix", sample="H2 halves", group="WR"), .53)
CARD = pl.read_csv(WORKDIR + "final_validation_card.csv")
for nm, (n1, n2, e1_, f1_, g1_, g2_) in {"Kelee Ringo": (186, 110, 19.1, 21.0, 1.9, .6),
                                        "Austin Booker": (271, 502, 16.6, 18.3, 1.7, -.1)}.items():
    chk(f"card {nm}: plays s1", gv(CARD, "n1", display_name=nm), n1, 0)
    chk(f"card {nm}: plays s2", gv(CARD, "n2", display_name=nm), n2, 0)
    for col, want in (("exp1", e1_), ("fix1", f1_), ("gap1", g1_), ("gap2", g2_)):
        chk(f"card {nm}: {col}", gv(CARD, col, display_name=nm), want, 0.05)
for nm, (f40, r1, r2) in {"Kamren Kinchens": (4.65, .96, .80), "Cole Bishop": (4.45, -1.11, -.68)}.items():
    chk(f"{nm}: forty", gv(FTP, "forty", display_name=nm), f40)
    chk(f"{nm}: season-1 gap", gv(FTP, "res1", display_name=nm), r1)
    chk(f"{nm}: season-2 gap", gv(FTP, "res2", display_name=nm), r2)

CHK = pl.DataFrame(checks)
with pl.Config(tbl_rows=100, float_precision=3, tbl_width_chars=160):
    print(CHK)
nfail = int((~CHK["ok"]).sum())
print(f"\n{CHK.height - nfail} of {CHK.height} checks pass" + ("" if nfail == 0 else f"; {nfail} FAIL"))
print("v2 hero player:", hero["display_name"], "(expected Jordan Addison); v3 hero pair: Kinchens and Bishop")
""")

code(r"""
total = time.time() - T_START
print(f"Total runtime {total / 60:.1f} min | peak memory {peak_mb():,.0f} MB")
for k, v in STAGE_TIMES.items():
    print(f"  {k:24s} {v:7.0f} s")
assert nfail == 0, f"{nfail} reproducibility checks failed (see the table above)"
assert hero["display_name"] == "Jordan Addison"

# The competition data is CC BY-NC 4.0: on Kaggle, keep figures and summary CSVs as outputs but drop derived data tables.
if ON_KAGGLE:
    dropped = [p for p in Path("/kaggle/working").rglob("*.parquet")]
    for p in dropped:
        p.unlink()
    print(f"removed {len(dropped)} derived .parquet tables from the notebook output")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                  "language_info": {"name": "python"}}
nbf.write(nb, OUT)
print("wrote", OUT, len(cells), "cells")
