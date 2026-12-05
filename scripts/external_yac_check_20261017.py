"""Post-screen sensitivity analysis of the selected WR speed/YAC association.
Selection already used all classes: these checks are exploratory, not a fresh holdout.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import polars as pl
from scipy import stats
from external_pilots_20261017 import residual

E=Path('data/external/20261017');P=Path('data/parquet')
def run():
    pp=pl.read_parquet(E/'joined_player_plays.parquet').to_pandas()
    cp=pl.read_parquet(P/'clean_players.parquet').to_pandas().set_index('nfl_id')
    q=pl.read_parquet(P/'final_player_qualities.parquet').filter(pl.col('quality')=='top_speed').to_pandas().set_index('nfl_id')
    wr=pp[(pp.target==True)&pp.pass_result.eq('C')].join(cp[['combine_position']],on='nfl_id')
    # Compare raw, expected and excess YAC on exactly the same completed targets.
    wr=wr[wr.combine_position=='WR'].dropna(subset=['expected_yards_after_catch','yards_after_catch']).copy()
    wr['excess']=wr.yards_after_catch-wr.expected_yards_after_catch
    rng=np.random.default_rng(17102026); results=[]
    for label,subset in [('all',wr),('non_screen',wr[~wr.is_screen_pass]),('not_contested',wr[~wr.is_contested_ball]),('catchable',wr[wr.is_catchable_ball])]:
        a=subset.groupby('nfl_id').agg(yac=('yards_after_catch','mean'),expected=('expected_yards_after_catch','mean'),excess=('excess','mean'),n=('excess','count'),air_yards=('air_yards','mean'),screen=('is_screen_pass','mean'),contested=('is_contested_ball','mean'))
        d=cp.join(q[['c_val']]).join(a).dropna(subset=['c_val','excess']);d=d[d.n>=15].copy()
        def calc(d,outcome,extra=[]):
            X=np.column_stack([np.ones(len(d)),d[['combine_height','combine_weight','log_pick','undrafted']+extra].astype(float).to_numpy(),pd.get_dummies(d.draft_class,drop_first=True).astype(float)])
            return np.corrcoef(residual(d.c_val.to_numpy(float),X),residual(d[outcome].to_numpy(float),X))[0,1]
        for outcome in ['yac','expected','excess']:
            r=calc(d,outcome)
            X=np.column_stack([np.ones(len(d)),d[['combine_height','combine_weight','log_pick','undrafted']].astype(float).to_numpy(),pd.get_dummies(d.draft_class,drop_first=True).astype(float)])
            xx=d.c_val.to_numpy(float); yy=d[outcome].to_numpy(float)
            boots=[]
            for _ in range(2000):
                ii=rng.integers(0,len(d),len(d))
                boots.append(np.corrcoef(residual(xx[ii],X[ii]),residual(yy[ii],X[ii]))[0,1])
            row=dict(subset=label,outcome=outcome,n=len(d),catches=int(d.n.sum()),r=float(r),lo=float(np.quantile(boots,.025)),hi=float(np.quantile(boots,.975)),spearman=float(stats.spearmanr(d.c_val.to_numpy(float),d[outcome].to_numpy(float)).statistic))
            if outcome=='excess':
                row['plus_forty_r']=float(calc(d,'excess',['forty']))
                row['plus_route_mix_r']=float(calc(d,'excess',['air_yards','screen','contested']))
                row['loo_r_range']=[float(v) for v in [min(calc(d.drop(i),'excess') for i in d.index),max(calc(d.drop(i),'excess') for i in d.index)]]
                row['class_raw_r']={str(y):dict(n=int((d.draft_class==y).sum()),r=float(d[d.draft_class==y][['c_val','excess']].corr().iloc[0,1])) for y in [2023,2024,2025]}
                if label=='all':
                    d[['display_name','draft_class','c_val','forty','n','yac','expected','excess','air_yards','screen']].sort_values('excess').to_csv(E/'yac_player_audit.csv')
            results.append(row)
    (E/'yac_sensitivity.json').write_text(json.dumps(results,indent=2))
    print(json.dumps(results,indent=2),flush=True)
    return results
if __name__=='__main__':run()
