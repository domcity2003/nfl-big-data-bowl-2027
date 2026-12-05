"""Official BDB2026 tracking: overlap, coordinate checks and exploratory geometry.
Only passing/coverage roles are present. Nearest coverage defender is not an assigned matchup.
"""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
import polars as pl
from scipy import stats
from statsmodels.stats.multitest import multipletests
from external_pilots_20261017 import partial,TRAITS,residual

E=Path('data/external/20261017');P=Path('data/parquet');B=E/'bdb2026'
def run():
    source=next(B.glob('*/train'))
    cp=pl.read_parquet(P/'clean_players.parquet').to_pandas().set_index('nfl_id')
    prospect=set(cp.index)
    rows=[];release=[];counts=[]
    for f in sorted(source.glob('input_*.csv')):
        d=pl.read_csv(f,null_values=['NA']).sort('game_id','play_id','nfl_id','frame_id')
        k=['game_id','play_id','nfl_id']
        # Last input frame is PRE-THROW, one frame before pass_forward in the audited sample.
        # First output is pass_forward; frame numbering restarts. N/10 is duration from
        # the last input to the last output, not strict post-release ball-flight time.
        first=d.group_by(k,maintain_order=True).first()
        last=d.group_by(k,maintain_order=True).last()
        out=pl.read_csv(f.with_name(f.name.replace('input_','output_')),null_values=['NA']).sort(k+['frame_id']).group_by(k,maintain_order=True).last()
        counts.append(dict(file=f.name,frames=d.height,plays=d.unique(['game_id','play_id']).height,years=d['game_id'].cast(pl.String).str.slice(0,4).unique().to_list()))
        joined=last.join(out.select(k+[pl.col('x').alias('end_x'),pl.col('y').alias('end_y'),pl.col('frame_id').alias('flight_frames')]),on=k,how='left',validate='1:1').join(first.select(k+[pl.col('x').alias('start_x'),pl.col('y').alias('start_y')]),on=k,validate='1:1')
        for g in joined.partition_by(['game_id','play_id'],maintain_order=True):
            a=g.to_pandas();de=a[a.player_side=='Defense'];off=a[(a.player_side=='Offense')&(~a.player_role.eq('Passer'))]
            if len(off) and len(de):
                xy=off[['x','y']].to_numpy();dx=de[['x','y']].to_numpy()
                ds=np.sqrt(((xy[:,None,:]-dx[None,:,:])**2).sum(2));nearest=ds.argmin(1)
                starts=np.sqrt(((off[['start_x','start_y']].to_numpy()[:,None,:]-de[['start_x','start_y']].to_numpy()[None,:,:])**2).sum(2)).min(1)
                for j,(_,o) in enumerate(off.iterrows()):
                    if o.nfl_id in prospect:
                        release.append(dict(game_id=int(o.game_id),play_id=int(o.play_id),nfl_id=int(o.nfl_id),nearest_release=float(ds[j,nearest[j]]),nearest_start=float(starts[j]),nearest_defender=int(de.iloc[nearest[j]].nfl_id),tracked_defenders=len(de),targeted=o.player_role=='Targeted Receiver'))
            # Output positions exist only for selected players; do not equate omitted with zero movement.
            for _,a0 in a[a.nfl_id.isin(prospect)&a.end_x.notna()].iterrows():
                T=a0.flight_frames/10.; ang=np.deg2rad(a0.dir)
                vx=a0.s*np.sin(ang);vy=a0.s*np.cos(ang)
                start_dist=np.hypot(a0.x-a0.ball_land_x,a0.y-a0.ball_land_y)
                end_dist=np.hypot(a0.end_x-a0.ball_land_x,a0.end_y-a0.ball_land_y)
                coast_dist=np.hypot(a0.x+vx*T-a0.ball_land_x,a0.y+vy*T-a0.ball_land_y)
                rows.append(dict(game_id=int(a0.game_id),play_id=int(a0.play_id),nfl_id=int(a0.nfl_id),role=a0.player_role,flight=T,start_dist=float(start_dist),end_dist=float(end_dist),closed=float(start_dist-end_dist),coast_gain=float(coast_dist-end_dist),speed=float(a0.s)))
        print(f.name,'plays',counts[-1]['plays'],'geometry rows so far',len(rows),flush=True)
    geom=pd.DataFrame(rows);rel=pd.DataFrame(release)
    geom.to_parquet(E/'flight_geometry.parquet',index=False);rel.to_parquet(E/'release_geometry.parquet',index=False)
    pp=pl.read_parquet(E/'joined_player_plays.parquet').to_pandas()
    rel=rel.merge(pp[['game_id','play_id','nfl_id','separation_at_pass_forward','season','week']],on=['game_id','play_id','nfl_id'],validate='1:1')
    check=rel.dropna(subset=['separation_at_pass_forward'])
    q=pl.read_parquet(P/'final_player_qualities.parquet').to_pandas().pivot(index='nfl_id',columns='quality',values='c_val').add_prefix('sensor_')
    traits=cp.join(q)
    samples=geom.merge(pp[['game_id','play_id','nfl_id','season','week','play_nullified_by_penalty']],on=['game_id','play_id','nfl_id'],validate='1:1')
    samples=samples[(samples.flight>=.3)&(samples.flight<=4)&(samples.play_nullified_by_penalty=='N')]
    samples=samples.join(cp[['combine_position']],on='nfl_id')
    overlap=rel.join(cp[['combine_position']],on='nfl_id').groupby(['season','combine_position']).agg(plays=('nfl_id','size'),players=('nfl_id','nunique')).reset_index()
    overlap.to_csv(E/'geometry_overlap.csv',index=False)
    # Distance accounting from the last pre-throw frame relative to constant velocity.
    # Diagnostic, not estimated causal reaction skill. Internal 'flight' stores N/10.
    tests=[];reliability=[]
    for group in ['DB','WR']:
        a=samples[samples.combine_position==group].copy()
        for outcome in ['coast_gain','end_dist']:
            # Context-adjusted residuals via leave-player-out linear prediction.
            X=np.column_stack([np.ones(len(a)),a[['start_dist','flight','speed']].to_numpy(),a.start_dist/a.flight,a.start_dist**2,a.flight**2])
            y=a[outcome].to_numpy(float); ids=a.nfl_id.to_numpy()
            predictions=np.zeros(len(a))
            for id_ in np.unique(ids):
                mask=ids==id_; predictions[mask]=X[mask]@np.linalg.lstsq(X[~mask],y[~mask],rcond=None)[0]
            a['resid']=y-predictions
            ag=a.groupby('nfl_id').agg(value=('resid','mean'),n=('resid','size'));ag=ag[ag.n>=20]
            z=traits.join(ag).dropna(subset=['value'])
            # Descriptive within-player split: week <=9 versus >9, 10 plays each.
            a['half']=a.week.gt(9).astype(int)
            halves=a.groupby(['nfl_id','half']).agg(value=('resid','mean'),n=('resid','size')).reset_index()
            h=halves[halves.n>=10].pivot(index='nfl_id',columns='half',values='value').dropna()
            reliability.append(dict(group=group,outcome=outcome,players=len(h),r=float(h[0].corr(h[1])) if len(h)>3 else None))
            for tr in TRAITS:
                s=z.dropna(subset=['sensor_'+tr])
                if len(s)<15:continue
                r,p=partial(s,'sensor_'+tr,'value')
                tests.append(dict(group=group,outcome=outcome,trait=tr,n=len(s),r=float(r),p=float(p)))
    tests=pd.DataFrame(tests)
    if len(tests):tests['q']=multipletests(tests.p,method='fdr_bh')[1]
    tests.to_csv(E/'geometry_screen.csv',index=False)
    summary=dict(files=counts,input_plays=sum(x['plays'] for x in counts),flight_prospect_players=int(geom.nfl_id.nunique()),release_prospect_players=int(rel.nfl_id.nunique()),release_rows=len(rel),overlap=overlap.to_dict('records'),separation_check=dict(n=len(check),r=float(check.nearest_release.corr(check.separation_at_pass_forward)),mae=float((check.nearest_release-check.separation_at_pass_forward).abs().mean()),median_abs=float((check.nearest_release-check.separation_at_pass_forward).abs().median())),reliability=reliability,tests=tests.to_dict('records'),archive_sha256=hashlib.sha256((B/'nfl-big-data-bowl-2026-analytics.zip').read_bytes()).hexdigest())
    (E/'geometry_summary.json').write_text(json.dumps(summary,indent=2))
    print('SUMMARY',json.dumps({k:v for k,v in summary.items() if k!='files'},indent=2),flush=True)
    return summary
if __name__=='__main__':run()
