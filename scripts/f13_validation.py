"""FINAL step 13 (pre-registration Addendum H; partly not blind, see the addendum): equal-snap speed against the
strongest simple comparator (p95), a within-season chronological check, and role in both periods.
Run: .venv/Scripts/python.exe scripts/f13_validation.py   (after f09 and f10)
H1 114-player season-1 -> season-2 sample: leave-one-out MAE for season-2 p90 (primary), FIX2 and P95_2 from
   40 + size (B0) and B0 + FIX1 / P95_1 / RAW1; +-0.5 mph flags per measure.
H2 first season per player with >= 100 plays in weeks 1-9 and in weeks 10-18: early -> late gap repeat, flags, MAE.
H3 the H1/H2 repeat with two role shares from both periods added. H4 illustration rule for the decision card.
Outputs: docs/handoffs/final_validation.csv, final_validation_players.csv (H2 sample), final_validation_card.csv (H4).
"""
import sys

import numpy as np
import polars as pl
from scipy import stats

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, NB, P, SEED, YDS_TO_MPH, pcorr  # noqa: E402
from scipy.special import gammaln  # noqa: E402


def emax(v, n):
    """exact expected max of n plays drawn without replacement (same as f07 and f09)."""
    v = np.sort(v)
    N = len(v)
    k = np.arange(1, N + 1)
    w = np.zeros(N)
    ok = k >= n
    lw = gammaln(k[ok]) - gammaln(n) - gammaln(k[ok] - n + 1) - (gammaln(N + 1) - gammaln(n + 1) - gammaln(N - n + 1))
    w[ok] = np.exp(lw)
    return float((w * v).sum())


rng = np.random.default_rng(SEED)
MEAS = ["fix", "p95", "raw"]
VERT = ["GO", "POST", "CORNER", "WHEEL"]

# ---------------------------------------------------------------- plays with role fields
info = (pl.read_parquet(P + "final_player_qualities.parquet").filter(pl.col("quality") == "top_speed")
        .select("nfl_id", "display_name", pl.col("combine_position").alias("group"), "forty", "combine_height",
                "combine_weight", "draft_class"))
pp = (pl.read_parquet(P + "player_play.parquet").select("game_id", "play_id", "nfl_id", "route_ran", "coverage_assignment"))
gp = (pl.read_parquet(P + "siga_game_plays.parquet")
      .select("nfl_id", "season", "week", "game_id", "play_id", "top_speed", "lined_up_position", "dropback")
      .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0))
      .join(info.select("nfl_id", "group"), on="nfl_id").filter(pl.col("group").is_in(GROUPS4))
      .join(pp, on=["game_id", "play_id", "nfl_id"], how="left")
      .with_columns((pl.col("top_speed") * YDS_TO_MPH).alias("mph"), (pl.col("week") >= 10).alias("late"))
      .sort("nfl_id", "season", "game_id", "play_id"))


def role_shares(s, g):
    """two pre-registered role shares for group g from a frame of plays (NaN when undefined)."""
    lp = s["lined_up_position"]
    if g in ("DL", "OL"):
        a = (lp == ("EDGE" if g == "DL" else "T")).mean()
        b = s["dropback"].cast(pl.Float64).mean()
    elif g == "WR":
        a = (lp == "SLOT_WR").mean()
        r = s["route_ran"].drop_nulls()
        b = r.is_in(VERT).mean() if len(r) else np.nan
    else:
        a = (lp == "HIGH_SAFETY").mean()
        c = s["coverage_assignment"].drop_nulls()
        c = c.filter(c != "NO_ASSIGNMENT")
        b = c.str.contains("DEEP|QUARTERS").mean() if len(c) else np.nan
    return float(a), (float(b) if b is not None else np.nan)


def measures(s, g, tag):
    v = s["mph"].to_numpy()
    ra, rb = role_shares(s, g)
    return {f"fix{tag}": emax(v, 100), f"p95{tag}": np.percentile(v, 95), f"raw{tag}": v.max(),
            f"p90{tag}": np.percentile(v, 90), f"n{tag}": len(v), f"roleA{tag}": ra, f"roleB{tag}": rb}


# ---------------------------------------------------------------- H1 sample (114 players, season to season)
h1 = pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv").select("nfl_id", "season1")
rows = []
for nid, s1 in h1.iter_rows():
    g = info.filter(pl.col("nfl_id") == nid)["group"][0]
    r = dict(nfl_id=nid, season1=s1)
    for k in (1, 2):
        r |= measures(gp.filter((pl.col("nfl_id") == nid) & (pl.col("season") == s1 + k - 1)), g, str(k))
    rows.append(r)
d1 = pl.DataFrame(rows).join(info, on="nfl_id").sort("group", "nfl_id")
chk = pl.read_csv("docs/handoffs/final_faster_than_timed_players.csv").select("nfl_id", pl.col("fix1").alias("f1c"))
assert d1.height == 114 and (d1.join(chk, on="nfl_id").select((pl.col("fix1") - pl.col("f1c")).abs().max()).item() < 0.002)

# ---------------------------------------------------------------- H2 sample (early vs late half of one season)
rows = []
for (nid, season), s in gp.group_by(["nfl_id", "season"], maintain_order=True):
    e, l = s.filter(~pl.col("late")), s.filter(pl.col("late"))
    if e.height >= 100 and l.height >= 100:
        g = s["group"][0]
        r = dict(nfl_id=nid, season=season, n_season=s.height, week100=int(e["week"][99]))
        r |= measures(e, g, "1") | measures(l, g, "2")
        rows.append(r)
d2 = (pl.DataFrame(rows).sort("nfl_id", "season").group_by("nfl_id", maintain_order=True).first()
      .join(info, on="nfl_id").drop_nulls(["forty", "combine_height", "combine_weight"]).sort("group", "nfl_id"))
d2 = d2.with_columns((pl.col("season") == pl.col("draft_class")).alias("rookie"))
print("H2 sample by group:", dict(d2.group_by("group").len().sort("group").iter_rows()))


# ---------------------------------------------------------------- helpers
def arrays(d):
    cols = [c for c in d.columns if c[:-1] in ("fix", "p95", "raw", "p90", "n", "roleA", "roleB")]
    A = {c: d[c].to_numpy().astype(float) for c in cols + ["forty", "combine_height", "combine_weight"]}
    return A, {g: np.where(d["group"].to_numpy() == g)[0] for g in GROUPS4}


def X(A, ix, role=False):
    cols = [np.ones(len(ix)), A["forty"][ix], A["combine_height"][ix], A["combine_weight"][ix]]
    if role:
        for c in ("roleA1", "roleB1", "roleA2", "roleB2"):
            v = A[c][ix].copy()
            v[~np.isfinite(v)] = np.nanmean(v) if np.isfinite(v).any() else 0.0
            if v.std() > 1e-12:
                cols.append(v)
    return np.column_stack(cols)


def loo(Xm, y):
    p = np.empty(len(y))
    for i in range(len(y)):
        m = np.arange(len(y)) != i
        b, *_ = np.linalg.lstsq(Xm[m], y[m], rcond=None)
        p[i] = Xm[i] @ b
    return p


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    ph = k / n
    c = (ph + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


out = []


def add(stat, sample, group, n, est, lo=np.nan, hi=np.nan):
    out.append(dict(stat=stat, sample=sample, group=group, n=n, est=float(est), lo=float(lo), hi=float(hi)))


def repeat_block(A, idx, sample, role_too=True):
    """partial r of period-1 and period-2 measure given 40 + size (and + roles); mean of four, bootstrap."""
    fns = {f"repeat {m}": (lambda ix, m=m: pcorr(A[f"{m}1"][ix], A[f"{m}2"][ix], X(A, ix))) for m in MEAS}
    fns["repeat diff fix - p95"] = lambda ix: fns["repeat fix"](ix) - fns["repeat p95"](ix)
    fns["repeat diff fix - raw"] = lambda ix: fns["repeat fix"](ix) - fns["repeat raw"](ix)
    if role_too:
        for m in ("fix", "p95"):
            fns[f"repeat {m} + role both periods"] = (lambda ix, m=m: pcorr(A[f"{m}1"][ix], A[f"{m}2"][ix], X(A, ix, True)))
    boot = {k: {g: [] for g in GROUPS4} for k in fns}
    for _ in range(NB):
        bix = {g: ix[rng.integers(0, len(ix), len(ix))] for g, ix in idx.items()}
        for k, fn in fns.items():
            for g in GROUPS4:
                boot[k][g].append(fn(bix[g]))
    for k, fn in fns.items():
        pt = {g: fn(idx[g]) for g in GROUPS4}
        bm = np.nanmean(np.array([boot[k][g] for g in GROUPS4]), axis=0)
        add(k, sample, "MEAN4", sum(len(v) for v in idx.values()), np.mean(list(pt.values())),
            np.nanpercentile(bm, 2.5), np.nanpercentile(bm, 97.5))
        for g in GROUPS4:
            add(k, sample, g, len(idx[g]), pt[g], np.nanpercentile(boot[k][g], 2.5), np.nanpercentile(boot[k][g], 97.5))


def heldout_block(A, idx, sample, targets):
    """leave-one-out MAE per model, paired bootstrap of per-player differences, mean-of-four Spearman."""
    for t in targets:
        err, spr = {}, {}
        for mod in ["b0"] + MEAS:
            e, sp = np.empty(0), []
            for g, ix in idx.items():
                Xm = X(A, ix) if mod == "b0" else np.column_stack([X(A, ix), A[f"{mod}1"][ix]])
                p = loo(Xm, A[t][ix])
                e = np.r_[e, np.abs(A[t][ix] - p)]
                sp.append(stats.spearmanr(p, A[t][ix]).statistic)
            err[mod], spr[mod] = e, np.mean(sp)
            add(f"heldout MAE {mod} -> {t}", sample, "POOLED", len(e), e.mean())
            add(f"heldout spearman {mod} -> {t}", sample, "MEAN4", len(e), spr[mod])
        for a, b in (("p95", "fix"), ("raw", "fix"), ("b0", "fix"), ("b0", "p95"), ("raw", "p95")):
            dl = err[a] - err[b]
            bs = [dl[rng.integers(0, len(dl), len(dl))].mean() for _ in range(NB)]
            add(f"heldout MAE {a} - {b} -> {t}", sample, "POOLED", len(dl), dl.mean(),
                np.percentile(bs, 2.5), np.percentile(bs, 97.5))


def flag_block(A, idx, sample):
    """leave-one-out gaps from 40 + size in both periods; +-0.5 mph flag persistence per measure."""
    gaps = {}
    for m in MEAS:
        g1, g2 = np.full(len(A["forty"]), np.nan), np.full(len(A["forty"]), np.nan)
        for g, ix in idx.items():
            Xm = X(A, ix)
            g1[ix] = A[f"{m}1"][ix] - loo(Xm, A[f"{m}1"][ix])
            g2[ix] = A[f"{m}2"][ix] - loo(Xm, A[f"{m}2"][ix])
        gaps[m] = (g1, g2)
        fast, slow = g1 > 0.5, g1 < -0.5
        for lab, msk, keep in (("fast", fast, g2 > 0), ("slow", slow, g2 < 0)):
            k, n = int((keep & msk).sum()), int(msk.sum())
            lo, hi = wilson(k, n)
            add(f"flag {m} {lab} keeps sign", sample, "ALL", n, k / n if n else np.nan, lo, hi)
            add(f"flag {m} {lab} mean period-2 gap (mph)", sample, "ALL", n, g2[msk].mean() if n else np.nan)
        fl = fast | slow
        k, n = int(((np.sign(g1) == np.sign(g2)) & fl).sum()), int(fl.sum())
        lo, hi = wilson(k, n)
        add(f"flag {m} either keeps sign", sample, "ALL", n, k / n, lo, hi)
        k, n = int((np.sign(g1) == np.sign(g2)).sum()), len(g1)
        lo, hi = wilson(k, n)
        add(f"flag {m} base rate same sign", sample, "ALL", n, k / n, lo, hi)
        add(f"flag {m} share flagged", sample, "ALL", n, fl.mean())
    return gaps


# ---------------------------------------------------------------- run
A1, I1 = arrays(d1)
A2, I2 = arrays(d2)
repeat_block(A1, I1, "H1 seasons")
repeat_block(A2, I2, "H2 halves")
heldout_block(A1, I1, "H1 seasons", ["p902", "fix2", "p952"])
heldout_block(A2, I2, "H2 halves", ["p902", "fix2", "p952"])
gaps1 = flag_block(A1, I1, "H1 seasons")
gaps2 = flag_block(A2, I2, "H2 halves")

# H2 descriptives
add("H2 players", "H2 halves", "ALL", d2.height, d2.height)
for g in GROUPS4:
    add("H2 players", "H2 halves", g, int((d2["group"] == g).sum()), int((d2["group"] == g).sum()))
add("H2 share rookie seasons", "H2 halves", "ALL", d2.height, d2["rookie"].mean())
add("H2 median week of 100th early play", "H2 halves", "ALL", d2.height, d2["week100"].median())
add("H2 week of 100th early play p10", "H2 halves", "ALL", d2.height, d2["week100"].quantile(0.1))
add("H2 week of 100th early play p90", "H2 halves", "ALL", d2.height, d2["week100"].quantile(0.9))
add("H2 qualifiers with < 500 plays that season", "H2 halves", "ALL", d2.height, int((d2["n_season"] < 500).sum()))
add("H2 median plays that season", "H2 halves", "ALL", d2.height, d2["n_season"].median())
for c in (2023, 2024, 2025):
    add(f"H2 class {c}", "H2 halves", "ALL", d2.height, int((d2["draft_class"] == c).sum()))
for c in ("roleA1", "roleB1", "roleA2", "roleB2"):
    add(f"H3 missing {c}", "H1 seasons", "ALL", d1.height, int(np.isnan(A1[c]).sum()))
    add(f"H3 missing {c}", "H2 halves", "ALL", d2.height, int(np.isnan(A2[c]).sum()))
# how many H2 players are also in the H1 sample
add("H2 players also in H1", "H2 halves", "ALL", d2.height, int(d2["nfl_id"].is_in(d1["nfl_id"].to_list()).sum()))

res = pl.DataFrame(out, infer_schema_length=None)
res.write_csv("docs/handoffs/final_validation.csv", float_precision=4)

g1, g2 = gaps1["fix"]
d2g1, d2g2 = gaps2["fix"]
d2.with_columns(pl.Series("gap1", d2g1), pl.Series("gap2", d2g2)) \
  .select("nfl_id", "display_name", "group", "season", "rookie", "n_season", "week100", "n1", "n2", "forty",
          "fix1", "fix2", "p951", "p952", "gap1", "gap2") \
  .write_csv("docs/handoffs/final_validation_players.csv", float_precision=3)

# H4 card: largest flagged season-1 gap that held, largest that flipped (FIX, leave-one-out)
c = d1.with_columns(pl.Series("gap1", g1), pl.Series("gap2", g2),
                    pl.Series("exp1", A1["fix1"] - g1), pl.Series("exp2", A1["fix2"] - g2)) \
      .filter(pl.col("gap1").abs() > 0.5).with_columns((pl.col("gap1").sign() == pl.col("gap2").sign()).alias("held"))
card = pl.concat([c.filter(pl.col("held")).sort(pl.col("gap1").abs(), descending=True).head(1),
                  c.filter(~pl.col("held")).sort(pl.col("gap1").abs(), descending=True).head(1)])
card.select("display_name", "group", "season1", "forty", "n1", "n2", "exp1", "fix1", "gap1", "exp2", "fix2", "gap2", "held") \
    .write_csv("docs/handoffs/final_validation_card.csv", float_precision=3)

with pl.Config(tbl_rows=300, float_precision=3, tbl_width_chars=220, fmt_str_lengths=60):
    print(res.filter(pl.col("group").is_in(["MEAN4", "POOLED", "ALL"])))
    print(res.filter(pl.col("stat").str.starts_with("repeat") & ~pl.col("group").is_in(["MEAN4"])))
    print(pl.read_csv("docs/handoffs/final_validation_card.csv"))
