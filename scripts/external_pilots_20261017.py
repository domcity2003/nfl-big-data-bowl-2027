"""Exploratory pilots. No new preregistration or confirmatory claims.
All tested pairs are exported, with BH across the entire screening family.
Player is the analysis unit; plays do not inflate the trait sample size.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import polars as pl
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from statsmodels.stats.multitest import multipletests

ROOT=Path(__file__).resolve().parents[1]; E=ROOT/'data/external/20261017'; P=ROOT/'data/parquet'
TRAITS=['top_speed','a0','accel','accel_fly','decel','cut']

def residual(y,X):return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def partial(d,x,y):
    X=np.column_stack([np.ones(len(d)),d[['combine_height','combine_weight','log_pick','undrafted']].astype(float).values,
                       pd.get_dummies(d['draft_class'],drop_first=True).astype(float).values])
    rx=residual(d[x].values.astype(float),X); ry=residual(d[y].values.astype(float),X)
    r=np.corrcoef(rx,ry)[0,1]; df=len(d)-np.linalg.matrix_rank(X)-1
    p=2*stats.t.sf(abs(r*np.sqrt(df/max(1e-9,1-r*r))),df) if df>0 else np.nan
    return r,p

def run():
    pp=pl.read_parquet(E/'joined_player_plays.parquet').to_pandas()
    cp=pl.read_parquet(P/'clean_players.parquet').to_pandas().set_index('nfl_id')
    q=pl.read_parquet(P/'final_player_qualities.parquet').to_pandas()
    traits=q.pivot(index='nfl_id',columns='quality',values='c_val').add_prefix('sensor_')
    base=cp[['display_name','combine_position','draft_class','combine_height','combine_weight','log_pick','undrafted','forty','ten_yd_split']].join(traits)
    pp=pp.join(base[['combine_position']],on='nfl_id')
    print('read codes by season',pd.crosstab(pp.loc[pp.target==True,'season'],pp.loc[pp.target==True,'read_thrown']).to_dict(),flush=True)
    measures=[]
    def agg(d,group,label,val,floor):
        a=d[d.combine_position==group].groupby('nfl_id').agg(value=(val,'mean'),count=(val,'count'))
        a=a[a['count']>=floor].rename(columns={'value':label,'count':'n_'+label})
        measures.append((group,label,a));return a
    ol=pp[(pp.combine_position=='OL') & pp.pressure_allowed.notna() & (pp.qb_dropback==1)].copy()
    ol['quick_allowed']=ol.time_to_pressure_allowed.le(2.5).astype(float)
    agg(ol,'OL','pressure_rate','pressure_allowed',100)
    agg(ol,'OL','quick_allowed_rate','quick_allowed',100)
    agg(ol[~ol.is_screen_pass & ~ol.is_rpo],'OL','conventional_pressure_rate','pressure_allowed',100)
    agg(ol[ol.is_qb_out_of_pocket],'OL','moving_qb_pressure_rate','pressure_allowed',30)
    agg(ol[~ol.is_qb_out_of_pocket],'OL','pocket_pressure_rate','pressure_allowed',100)
    dl=pp[(pp.combine_position=='DL') & pp.player_get_off.notna() & (pp.qb_dropback==1)].copy()
    dl['pressure_event']=dl.time_to_pressure.notna().astype(float)
    dl['quick_event']=dl.time_to_pressure.le(2.5).astype(float)
    agg(dl,'DL','pressure_rate','pressure_event',100)
    agg(dl,'DL','quick_pressure_rate','quick_event',100)
    agg(dl[(dl.n_pass_rushers<=4)&(~dl.is_screen_pass)],'DL','four_or_less_rush_pressure','pressure_event',100)
    agg(dl[dl.is_no_huddle],'DL','no_huddle_pressure','pressure_event',30)
    wr=pp[(pp.combine_position=='WR') & pp.route_ran.notna()].copy()
    wr['target_rate']=wr.target.astype(float)
    wr['credited_epa_per_route']=np.where(wr.target==True,wr.epa,0.)
    wr['yac_over_expected']=wr.yards_after_catch-wr.expected_yards_after_catch
    wr['catch']=wr.pass_result.eq('C').astype(float)
    agg(wr,'WR','target_rate','target_rate',100)
    agg(wr,'WR','credited_epa_per_route','credited_epa_per_route',100)
    agg(wr[~wr.is_screen_pass],'WR','non_screen_target_rate','target_rate',100)
    agg(wr[wr.target==True],'WR','catchable_share','is_catchable_ball',20)
    agg(wr[(wr.target==True)&wr.is_catchable_ball],'WR','catchable_completion','catch',15)
    agg(wr[(wr.target==True)&wr.pass_result.eq('C')],'WR','yac_over_expected','yac_over_expected',15)
    agg(wr[(wr.target==True)&wr.pass_result.eq('C')&~wr.is_screen_pass],'WR','non_screen_yac_over_expected','yac_over_expected',15)
    # Situation-specific separation is observed on every recorded route, not just targets.
    agg(wr[wr.is_qb_out_of_pocket],'WR','moving_qb_separation','separation_at_pass_forward',30)
    agg(wr[~wr.is_qb_out_of_pocket],'WR','pocket_separation','separation_at_pass_forward',100)
    rows=[]; audits=[]
    for group,label,a in measures:
        d=base.join(a).dropna(subset=[label])
        audits.append(dict(group=group,outcome=label,players=len(d),plays=int(d['n_'+label].sum())))
        for tr in TRAITS:
            x='sensor_'+tr
            z=d.dropna(subset=[x,'combine_height','combine_weight','log_pick','undrafted'])
            if len(z)<25:continue
            r,p=partial(z,x,label)
            byclass={}
            for yr in [2023,2024,2025]:
                w=z[z.draft_class==yr]
                byclass[str(yr)]=float(stats.spearmanr(w[x].to_numpy(dtype=float),w[label].to_numpy(dtype=float)).statistic) if len(w)>=8 else None
            rows.append(dict(group=group,outcome=label,trait=tr,n=len(z),r=r,p=p,class_spearman=byclass))
    result=pd.DataFrame(rows); result['q']=multipletests(result.p,method='fdr_bh')[1]
    result.to_json(E/'pilot_screen.json',orient='records',indent=2)
    result.drop(columns='class_spearman').to_csv(E/'pilot_screen.csv',index=False)
    print('Screen tests',len(result),'FDR<.05',int((result.q<.05).sum()),flush=True)
    print(result.drop(columns='class_spearman').sort_values('p').head(18).to_string(index=False),flush=True)
    (E/'outcome_coverage.json').write_text(json.dumps(audits,indent=2))
    # Within-player context summaries, with bootstrap over players for differences.
    context=[]; rng=np.random.default_rng(20261017)
    for label,d,col,flag,minn in [('OL pressure: moving QB vs pocket',ol,'pressure_allowed','is_qb_out_of_pocket',20),('WR separation: moving QB vs pocket',wr,'separation_at_pass_forward','is_qb_out_of_pocket',20),('DL pressure: no huddle vs huddle',dl,'pressure_event','is_no_huddle',20)]:
        per=d.groupby(['nfl_id',flag])[col].agg(['mean','count']).unstack()
        keep=(per['count'][True]>=minn)&(per['count'][False]>=minn)
        per=per[keep]; delta=(per['mean'][True]-per['mean'][False]).to_numpy(dtype=float)
        boots=np.mean(rng.choice(delta,(5000,len(delta)),replace=True),axis=1)
        context.append(dict(label=label,players=len(delta),mean_true=float(per['mean'][True].mean()),mean_false=float(per['mean'][False].mean()),difference=float(delta.mean()),lo=float(np.quantile(boots,.025)),hi=float(np.quantile(boots,.975))))
    (E/'context_pilots.json').write_text(json.dumps(context,indent=2))
    print('Context',json.dumps(context,indent=2),flush=True)
    # Frozen alpha=10 ridge leave-one-draft-class-out player-level forecasts.
    cvs=[]
    for group,label,a in measures:
        if label not in ['pressure_rate','quick_pressure_rate','target_rate','credited_epa_per_route','yac_over_expected']:continue
        d=base.join(a).dropna(subset=[label])
        official=['combine_height','combine_weight','log_pick','undrafted','forty','ten_yd_split']
        sensor=official+['sensor_'+t for t in TRAITS]
        predictions=[]
        for yr in [2023,2024,2025]:
            tr=d[d.draft_class!=yr];te=d[d.draft_class==yr]
            if len(te)<8 or len(tr)<20:continue
            out=te[['draft_class',label]].copy()
            for name,cols in [('baseline',official),('sensor',sensor)]:
                model=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),Ridge(alpha=10))
                model.fit(tr[cols].astype(float),tr[label]);out[name]=model.predict(te[cols].astype(float))
            predictions.append(out)
        if not predictions:continue
        pred=pd.concat(predictions); gain=np.abs(pred[label]-pred.baseline)-np.abs(pred[label]-pred.sensor)
        boots=np.mean(rng.choice(gain.to_numpy(),(5000,len(gain)),replace=True),axis=1)
        cvs.append(dict(group=group,outcome=label,n=len(pred),baseline_mae=float(np.abs(pred[label]-pred.baseline).mean()),sensor_mae=float(np.abs(pred[label]-pred.sensor).mean()),gain=float(gain.mean()),lo=float(np.quantile(boots,.025)),hi=float(np.quantile(boots,.975)),gain_2025=float(gain[pred.draft_class==2025].mean())))
        pred.to_csv(E/f'cv_{group}_{label}.csv')
    (E/'forecast_pilots.json').write_text(json.dumps(cvs,indent=2))
    print('Forecast',json.dumps(cvs,indent=2),flush=True)
    return result,context,cvs

if __name__=='__main__':run()
