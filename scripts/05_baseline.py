"""Combine-to-NFL baseline: how much do the official combine measures explain each NFL outcome,
with and without draft capital? This is the bar tracking features must beat.
Run: .venv/Scripts/python.exe scripts/05_baseline.py   (needs 04_clean_tables.py outputs)

Models (OLS, players with outcome snaps >= FLOOR, one row per player):
  M0 base   : draft-class dummies + role share (DL edge_share, OL tackle_share)
  M1        : M0 + combine core (forty, vertical, broad_jump, height, weight)
  M2        : M0 + draft (log overall pick + undrafted dummy)
  M3        : M2 + combine core
  partial R2 of combine given draft = (SSE_M2 - SSE_M3) / SSE_M2; LOO-CV R2 shows out-of-sample value.
Per-measure: standardized coefficient of each official measure alone (+ M0, with/without draft), bootstrap 95% CI.
ten_yd_split is left out of the core block (r = 0.95 with forty); it is in the per-measure table.
"""
import numpy as np
import polars as pl

rng = np.random.default_rng(2027)
B = 2000
OUTCOMES = {"dl_getoff_mean": "DL", "dl_getoff_all": "DL", "dl_pressure_rate": "DL",
            "ol_pressure_allowed_rate": "OL", "wr_sep_mean": "WR"}
MEASURES = ["forty", "ten_yd_split", "three_cone", "short_shuttle", "vertical", "broad_jump", "combine_height", "combine_weight"]
CORE = ["forty", "vertical", "broad_jump", "combine_height", "combine_weight"]

players = pl.read_parquet("data/parquet/clean_players.parquet")
outc = pl.read_parquet("data/parquet/clean_player_outcomes.parquet")


def design(df, cols, role):
    """Matrix: intercept, class dummies (2024, 2025), optional role share, then cols (z-scored)."""
    X = [np.ones(df.height), (df["draft_class"] == 2024).to_numpy().astype(float), (df["draft_class"] == 2025).to_numpy().astype(float)]
    if role:
        X.append(df[role].to_numpy())
    for c in cols:
        v = df[c].to_numpy().astype(float)
        if c == "undrafted":
            if v.sum() > 0:          # all-drafted sample: no dummy needed
                X.append(v)
        else:
            X.append((v - v.mean()) / v.std())
    return np.column_stack(X)


def sse(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ beta
    return r @ r, beta


def r2(X, y):
    return 1 - sse(X, y)[0] / ((y - y.mean()) @ (y - y.mean()))


def loo_r2(X, y):
    """Leave-one-out R2 via the hat matrix (exact for OLS)."""
    H = X @ np.linalg.pinv(X)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = (y - X @ beta) / (1 - np.diag(H))
    return 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))


DRAFT = ["log_pick", "undrafted"]


def partial_comb(df, y, role):
    """Partial R2 of the combine core block given draft (used in the bootstrap)."""
    s2, s3 = sse(design(df, DRAFT, role), y)[0], sse(design(df, DRAFT + CORE, role), y)[0]
    return (s2 - s3) / s2


def block_stats(df, y, role):
    X0 = design(df, [], role); X1 = design(df, CORE, role); X2 = design(df, DRAFT, role); X3 = design(df, DRAFT + CORE, role)
    s2, s3 = sse(X2, y)[0], sse(X3, y)[0]
    return dict(R2_M0=r2(X0, y), R2_M1=r2(X1, y), R2_M2=r2(X2, y), R2_M3=r2(X3, y), partialR2_combine_given_draft=(s2 - s3) / s2,
                partialR2_draft_given_combine=(sse(X1, y)[0] - s3) / sse(X1, y)[0],
                cvR2_M0=loo_r2(X0, y), cvR2_M1=loo_r2(X1, y), cvR2_M2=loo_r2(X2, y), cvR2_M3=loo_r2(X3, y))


def boot(df, y, fn, role):
    vals = []
    for _ in range(B):
        i = rng.integers(0, df.height, df.height)
        try:
            vals.append(fn(df[i], y[i], role))
        except np.linalg.LinAlgError:
            pass
    return np.array(vals)


rows_block, rows_coef = [], []
for name, grp in OUTCOMES.items():
    role = {"DL": "edge_share", "OL": "tackle_share"}.get(grp)
    for floor in (100, 200, 500):
        d = (outc.filter((pl.col("outcome") == name) & (pl.col("n_den") >= floor))
             .select("nfl_id", "value", "n_den", "edge_share", "tackle_share")
             .join(players.select("nfl_id", "draft_class", "log_pick", "undrafted", *MEASURES), on="nfl_id"))
        # with fewer than 3 undrafted players the undrafted dummy is unidentifiable (leverage 1): drop them
        if d["undrafted"].sum() < 3:
            d = d.filter(~pl.col("undrafted"))
        d = d.with_columns(pl.col("undrafted").cast(pl.Float64))
        # core block: complete cases only
        dc = d.drop_nulls(CORE)
        if dc.height < 15:
            continue
        y = dc["value"].to_numpy()
        st = block_stats(dc, y, role)
        bs = boot(dc, y, partial_comb, role)
        rows_block.append(dict(outcome=name, floor=floor, n_outcome=d.height, n_core=dc.height,
                               n_undrafted=int(dc["undrafted"].sum()), **{k: round(v, 3) for k, v in st.items()},
                               pR2_comb_lo=round(np.percentile(bs, 2.5), 3), pR2_comb_hi=round(np.percentile(bs, 97.5), 3)))
        if floor != 100:
            continue
        # per-measure standardized coefficients (y z-scored too), with and without draft control
        for m in MEASURES:
            dm = d.drop_nulls(m)
            if dm.height < 15:
                continue
            ym = dm["value"].to_numpy(); yz = (ym - ym.mean()) / ym.std()
            for ctrl in (False, True):
                cols = (DRAFT if ctrl else []) + [m]
                f = lambda a, b, r, cols=cols: sse(design(a, cols, r), (b - b.mean()) / b.std())[1][-1]
                est = f(dm, ym, role)
                bs = boot(dm, ym, f, role)
                Xr = design(dm, cols[:-1], role); Xf = design(dm, cols, role)
                pr2 = (sse(Xr, yz)[0] - sse(Xf, yz)[0]) / sse(Xr, yz)[0]
                rows_coef.append(dict(outcome=name, measure=m, draft_ctrl=ctrl, n=dm.height, std_beta=round(est, 3),
                                      lo=round(np.percentile(bs, 2.5), 3), hi=round(np.percentile(bs, 97.5), 3),
                                      partial_R2=round(pr2, 3), ci_excl_0=bool(np.percentile(bs, 2.5) > 0 or np.percentile(bs, 97.5) < 0)))

pl.Config.set_tbl_rows(200); pl.Config.set_tbl_cols(30); pl.Config.set_tbl_width_chars(260)
blk = pl.DataFrame(rows_block); coef = pl.DataFrame(rows_coef)
print("== Block R2 (core = forty, vertical, broad, height, weight; complete cases) ==")
print(blk)
print("\n== Per-measure standardized beta (floor 100), bootstrap 95% CI ==")
print(coef)
# raw draft-only association for reference
print("\n== Draft pick alone (std beta of log_pick among drafted, floor 100) ==")
for name in OUTCOMES:
    d = outc.filter((pl.col("outcome") == name) & (pl.col("n_den") >= 100)).join(players, on="nfl_id").filter(~pl.col("undrafted"))
    print(f"  {name:26s} n={d.height:3d} r(log_pick, outcome)={np.corrcoef(d['log_pick'], d['value'])[0,1]:+.3f}"
          f"  r(log_pick, n_den)={np.corrcoef(d['log_pick'], d['n_den'])[0,1]:+.3f}")
blk.write_csv("docs/handoffs/baseline_block_r2.csv"); coef.write_csv("docs/handoffs/baseline_per_measure.csv")
print("wrote docs/handoffs/baseline_block_r2.csv and baseline_per_measure.csv (model summaries, no raw data)")
