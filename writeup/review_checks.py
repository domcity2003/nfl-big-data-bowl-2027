"""Read-only independent spot checks for the Sol 6.1 review, 2026-10-11."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import t, binomtest

root = Path(__file__).resolve().parents[1]
d = pd.read_parquet(root / 'data/parquet/final_player_qualities.parquet')
def controls(s):
    a = [np.ones(len(s)), s.combine_height, s.combine_weight]
    a += [(s.draft_class == c).astype(float) for c in (2024, 2025) if 0 < (s.draft_class == c).sum() < len(s)]
    a += [s.log_pick]
    if 3 <= s.undrafted.sum() < len(s):
        a += [s.undrafted]
    return np.column_stack(a)
def residual(v, x):
    return v - x @ np.linalg.lstsq(x, v, rcond=None)[0]
results = {}
ts = d[(d.quality == 'top_speed') & (d.n_plays >= 100) & d.combine_position.isin(['DL','OL','WR','DB'])].dropna(subset=['c_val','g_val','combine_height','combine_weight']).copy()
for g, s in ts.groupby('combine_position'):
    x = controls(s)
    r = np.corrcoef(residual(s.c_val.to_numpy(), x), residual(s.g_val.to_numpy(), x))[0,1]
    df = len(s) - x.shape[1] - 1
    results[g] = {'n':len(s), 'r':r, 'p':2*t.sf(abs(r*np.sqrt(df/(1-r*r))),df)}
x = np.column_stack([controls(ts)] + [(ts.combine_position == g).astype(float) for g in ['OL','WR','DB']] + [ts.c_val*3600/1760])
results['pooled_slope'] = np.linalg.lstsq(x,ts.g_val*3600/1760,rcond=None)[0][-1]
grid = pd.read_csv(root/'docs/handoffs/final_transfer_grid.csv')
primary = grid[grid.primary == True].copy()
p = primary.p.to_numpy(); order = np.argsort(p); q = np.empty(len(p))
q[order] = np.minimum.accumulate((p[order]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1]
results['BH_pass'] = primary.loc[q<.05,['group','quality']].to_dict('records')
results['BH_max_difference_rounded_csv'] = float(np.max(abs(q-primary.q_bh)))
results['non_speed_bounds'] = primary[primary.quality!='top_speed'][['group','quality','r_lo','r_hi']].to_dict('records')
pool = pd.read_parquet(root/'data/parquet/final_case_pool.parquet')
dis = pool[pool.z_track_vs_forty.abs()>1]
agree = np.sign(dis.z_track_vs_forty)==np.sign(dis.z_game_vs_forty)
bt = binomtest(int(agree.sum()), len(dis), .5)
results['disagreement'] = {'n':len(dis),'agree':int(agree.sum()),'p_two_sided':bt.pvalue,'ci':list(bt.proportion_ci()),'by_group':dis.assign(agree=agree).groupby('combine_position').agree.agg(['sum','count']).to_dict('index')}
txt=(root/'writeup/writeup.md').read_text(encoding='utf-8')
results['raw_whitespace_words']=len(txt.split())
results['images']=txt.count('![')
print(json.dumps(results,indent=2))
