"""FINAL step 7 (pre-registration Addendum B, descriptive): how much an in-game top speed grows with snaps.
Run: .venv/Scripts/python.exe scripts/f07_exposure.py
For every DL/OL/WR/DB rookie with at least 400 REG plays: the exact expected maximum of per-play top speed over a random
sample of n plays (without replacement), n = 25 ... 400, from the order statistics:
    E[max of n from N] = sum_k v_(k) * C(k-1, n-1) / C(N, n),  v sorted ascending.
Also: r(raw all-plays max, log plays) vs r(expected 100-play max, log plays) for all players with >= 100 plays.
Same per-play values and plausibility ceiling as f01. No randomness.
Outputs: docs/handoffs/final_exposure_curve.csv, docs/handoffs/final_exposure_r.csv.
"""
import sys

import numpy as np
import polars as pl
from scipy.special import gammaln

sys.path.insert(0, "scripts")
from f00_common import GROUPS4, P, YDS_TO_MPH  # noqa: E402

NS = [25, 50, 100, 200, 300, 400]
pos = pl.read_parquet(P + "final_player_qualities.parquet").select("nfl_id", "combine_position").unique()
gp = (pl.read_parquet(P + "siga_game_plays.parquet").select("nfl_id", "game_id", "play_id", "top_speed")
      .filter(pl.col("top_speed").is_not_null() & (pl.col("top_speed") <= 12.0))
      .join(pos, on="nfl_id").filter(pl.col("combine_position").is_in(GROUPS4)).sort("nfl_id", "game_id", "play_id"))


def emax(v, n):
    v = np.sort(v)
    N = len(v)
    k = np.arange(1, N + 1)
    w = np.zeros(N)
    ok = k >= n
    lw = gammaln(k[ok]) - gammaln(n) - gammaln(k[ok] - n + 1) - (gammaln(N + 1) - gammaln(n + 1) - gammaln(N - n + 1))
    w[ok] = np.exp(lw)
    return float((w * v).sum())


rows, rr = [], []
for (nid, g), s in gp.group_by(["nfl_id", "combine_position"], maintain_order=True):
    v = s["top_speed"].to_numpy() * YDS_TO_MPH
    N = len(v)
    if N >= 100:
        rr.append(dict(nfl_id=nid, group=g, plays=N, raw_max=v.max(), e100=emax(v, 100)))
    if N >= 400:
        for n in NS:
            rows.append(dict(nfl_id=nid, group=g, plays=N, n=n, emax=emax(v, n)))
cur = pl.DataFrame(rows)
summ = (cur.group_by("group", "n").agg(pl.col("emax").median().alias("median_mph"), pl.len().alias("players"))
        .sort("group", "n"))
base = summ.filter(pl.col("n") == 100).select("group", pl.col("median_mph").alias("m100"))
summ = summ.join(base, on="group").with_columns((pl.col("median_mph") - pl.col("m100")).alias("gain_vs_100"))
summ.write_csv("docs/handoffs/final_exposure_curve.csv", float_precision=4)
# per-player gain from 100 to 400 plays
gain = (cur.filter(pl.col("n").is_in([100, 400])).pivot(on="n", index=["nfl_id", "group"], values="emax")
        .with_columns((pl.col("400") - pl.col("100")).alias("gain")))
RR = pl.DataFrame(rr).with_columns(pl.col("plays").log().alias("lp"))
er = []
for g in GROUPS4 + ["POOLED"]:
    s = RR if g == "POOLED" else RR.filter(pl.col("group") == g)
    gg = gain if g == "POOLED" else gain.filter(pl.col("group") == g)
    er.append(dict(group=g, n=s.height, r_raw_max_logplays=np.corrcoef(s["raw_max"], s["lp"])[0, 1],
                   r_e100_logplays=np.corrcoef(s["e100"], s["lp"])[0, 1],
                   n_400=gg.height, median_gain_100_to_400=gg["gain"].median(),
                   p10_gain=gg["gain"].quantile(0.1), p90_gain=gg["gain"].quantile(0.9)))
er = pl.DataFrame(er)
er.write_csv("docs/handoffs/final_exposure_r.csv", float_precision=4)
# how often the raw max reorders two players who have the same expected 100-play max (within 0.1 mph)
with pl.Config(tbl_rows=40, float_precision=3, tbl_width_chars=200):
    print(summ)
    print(er)
