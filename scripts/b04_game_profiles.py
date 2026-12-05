"""SIGNAL-B step 2c: game in-situ A-S profiles, split-half reliability, and "capacity used".
Run: .venv/Scripts/python.exe scripts/b04_game_profiles.py
Reads sigb_game_bins (b02, play level), sigb_combine_profiles (b03). Writes data/parquet/sigb_profiles.parquet.

Game profile (Morin 2021 in-situ): per 0.2 yd/s bin the two highest tangential accelerations, bins from V_LO
(by combine group: OL/DL 2.0, TE 2.5, WR/DB 3.0 yd/s) up to the highest bin with >= MIN_BIN_FRAMES frames;
linear fit with one outlier pass. Linemen rarely run fast, so the window stops where their data stop; their
v0 is an extrapolation.

EXPOSURE TRAP (found in the first run): an envelope of maxima grows with the number of frames. Fitted on all
frames, game a0 correlated 0.55-0.78 with log(frames) within every group, and split-half reliability was
inflated because both halves share the same exposure. Fix (primary): fit on a FIXED number of plays,
K = 100 random REG plays per player, averaged over R = 5 random draws (players with >= 100 REG plays).
Split-half: two disjoint random sets of K = 100 plays (players with >= 200 plays).
Capacity used (pre-specified): area under the game line / area under the combine line over the common
window [V_LO, min(game top bin, combine max speed)] (cap_auc). Also ratios g_a0/c_a0 and g_v0/c_v0.
"""
import sys
import numpy as np
import polars as pl

sys.path.insert(0, "scripts")
from b00_asprofile import V_LO, fit_line, auc

P = "data/parquet/"
BIN = 0.2
K, R = 100, 5
MIN_BIN_FRAMES = 5
MIN_PTS = 8

gb = pl.read_parquet(P + "sigb_game_bins.parquet")
cp = pl.read_parquet(P + "clean_players.parquet")
cprof = pl.read_parquet(P + "sigb_combine_profiles.parquet").drop("combine_position")
pos = dict(zip(cp["nfl_id"], cp["combine_position"]))

plays = gb.select("nfl_id", "game_id", "play_id").unique().sort("nfl_id", "game_id", "play_id")
nplays = plays.group_by("nfl_id").len().rename({"len": "g_plays"})
# random ranks per draw (seeded, reproducible)
rng = np.random.default_rng(2027)
ranks = {}
for r in range(R + 1):            # draw R is used for the disjoint halves
    plays = plays.with_columns(pl.Series(f"u{r}", rng.random(plays.height)))
    plays = plays.with_columns(pl.col(f"u{r}").rank("ordinal").over("nfl_id").alias(f"rk{r}"))
gb = gb.join(plays, on=["nfl_id", "game_id", "play_id"])


def envelopes(sub):
    """sub: play-level bin rows for a set of plays. Returns per (nfl_id, bin) n and top-2 a."""
    return (sub.group_by("nfl_id", "bin")
            .agg(n=pl.col("n").sum(),
                 a=pl.concat_list("a1", "a2").list.explode(keep_nulls=False, empty_as_null=False).top_k(2))
            .filter(pl.col("n") >= MIN_BIN_FRAMES)
            .with_columns(v=(pl.col("bin").cast(pl.Float64) + 0.5) * BIN))


def fit_all(env, tag):
    rows = []
    for (pid,), e in env.group_by("nfl_id"):
        e = e.filter(pl.col("v") >= V_LO.get(pos.get(pid), 2.5))
        if e.height == 0:
            continue
        ex = e.explode("a")
        f = fit_line(ex["v"].to_numpy(), ex["a"].to_numpy(), min_pts=MIN_PTS) or {}
        rows.append({"nfl_id": pid, f"{tag}_a0": f.get("a0", np.nan), f"{tag}_v0": f.get("v0", np.nan),
                     f"{tag}_slope": f.get("slope", np.nan), f"{tag}_r2": f.get("r2", np.nan),
                     f"{tag}_vtop": float(e["v"].max())})
    return pl.DataFrame(rows)


# all-frames profile (reference only: exposure-biased)
allf = fit_all(envelopes(gb), "gall")
# fixed-K draws
eligible = gb.join(nplays.filter(pl.col("g_plays") >= K), on="nfl_id", how="semi")
draws = [fit_all(envelopes(eligible.filter(pl.col(f"rk{r}") <= K)), "d").with_columns(draw=pl.lit(r))
         for r in range(R)]
dr = pl.concat(draws).with_columns(pl.col(pl.Float64).fill_nan(None))
g = dr.group_by("nfl_id").agg(g_a0=pl.col("d_a0").mean(), g_v0=pl.col("d_v0").mean(),
                              g_slope=pl.col("d_slope").mean(), g_r2=pl.col("d_r2").mean(),
                              g_vtop=pl.col("d_vtop").median(), g_ndraws=pl.col("d_a0").count())
# disjoint halves
el2 = gb.join(nplays.filter(pl.col("g_plays") >= 2 * K), on="nfl_id", how="semi")
h0 = fit_all(envelopes(el2.filter(pl.col(f"rk{R}") <= K)), "h0")
h1 = fit_all(envelopes(el2.filter((pl.col(f"rk{R}") > K) & (pl.col(f"rk{R}") <= 2 * K))), "h1")

prof = (cp.select("nfl_id", "display_name", "combine_position", "nfl_position", "draft_class", "undrafted",
                  "log_pick", "draft_overall_pick", "combine_height", "combine_weight", "forty", "ten_yd_split",
                  "vertical", "broad_jump", "ngs_athleticism_score", "reg_plays", "reg_games",
                  "career_offensive_snaps", "career_defensive_snaps")
        .join(cprof, on="nfl_id", how="left").join(nplays, on="nfl_id", how="left")
        .join(g, on="nfl_id", how="left").join(allf, on="nfl_id", how="left")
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
prof.write_parquet(P + "sigb_profiles.parquet")

print("players with fixed-K game profile:", prof["g_a0"].is_not_null().sum(), "| with combine too:",
      prof["cap_auc"].is_not_null().sum(), "| with halves:", prof.select(pl.col("h0_a0").is_not_null() & pl.col("h1_a0").is_not_null()).sum().item())
print(prof.group_by("combine_position").agg(
    n_g=pl.col("g_a0").is_not_null().sum(), n_both=pl.col("cap_auc").is_not_null().sum(),
    g_a0=pl.col("g_a0").median(), g_v0=pl.col("g_v0").median(), g_vtop=pl.col("g_vtop").median(),
    c_a0=pl.col("c_a0").median(), c_v0=pl.col("c_v0").median(), c_smax=pl.col("c_smax").median(),
    cap=pl.col("cap_auc").median(), g_r2=pl.col("g_r2").median()).sort("combine_position"))


def r_(d, a, b):
    x = d.select(a, b).drop_nulls().to_numpy()
    return (np.corrcoef(x[:, 0], x[:, 1])[0, 1], len(x)) if len(x) >= 8 else (np.nan, len(x))


print("\nSplit-half reliability, two disjoint random sets of 100 plays (Spearman-Brown to the K-play profile"
      " = no step-up; reported r is the reliability of ONE 100-play profile; the 5-draw average is >= this)")
print("Exposure: r(profile, log plays) within group, fixed-K vs all-frames profile")
for grp in ["ALL", "DB", "DL", "OL", "TE", "WR"]:
    d = prof if grp == "ALL" else prof.filter(pl.col("combine_position") == grp)
    out = [f"{grp:3s}"]
    for c in ("a0", "v0", "slope"):
        r, n = r_(d, f"h0_{c}", f"h1_{c}")
        out.append(f"{c} rel={r:.2f} (n={n})")
    for c in ("a0", "v0"):
        r1, _ = r_(d, f"g_{c}", "log_plays")
        r2, _ = r_(d, f"gall_{c}", "log_plays")
        out.append(f"exp r({c}) fixedK={r1:+.2f} all={r2:+.2f}")
    print("  " + " | ".join(out))
