"""Read-only independent checks of revised writeup; no project helper imports."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_parquet(ROOT / 'data/parquet/final_player_qualities.parquet')
ts = d[(d.quality == 'top_speed') & (d.n_plays >= 100) & d.combine_position.isin(['DL','OL','WR','DB'])].dropna(subset=['c_val','g_val','forty','combine_height','combine_weight']).copy()
ts = ts.sort_values(['combine_position','draft_class','nfl_id'])
mph = 3600 / 1760
out = {'sample': len(ts)}
errors = []
tie_n = tie_right = 0
for g, s in ts.groupby('combine_position'):
    y = s.g_val.to_numpy() * mph
    cl = s.draft_class.to_numpy()
    base = np.column_stack([np.ones(len(s)), s.forty, s.combine_height, s.combine_weight])
    X0 = np.column_stack([base, cl == 2024, cl == 2025])
    X1 = np.column_stack([X0, s.c_val.to_numpy() * mph])
    ee = []
    for X in [X0, X1]:
        pred = []
        for i in range(len(s)):
            keep = np.arange(len(s)) != i
            pred.append(X[i] @ np.linalg.lstsq(X[keep], y[keep], rcond=None)[0])
        ee.append(abs(y - np.array(pred)))
    errors.append(np.column_stack(ee))
    temporal = []
    for c in [2023,2024,2025]:
        keep = cl != c
        row = {'class':c,'n':int((~keep).sum())}
        for label, X in [('baseline',base),('sensor',np.column_stack([base, s.c_val.to_numpy()*mph]))]:
            pred = X[~keep] @ np.linalg.lstsq(X[keep],y[keep],rcond=None)[0]
            row[label + '_mae_absolute'] = float(abs(y[~keep]-pred).mean())
            row[label + '_mae_centered'] = float(abs((y[~keep]-y[~keep].mean())-(pred-pred.mean())).mean())
        temporal.append(row)
    a,b = np.triu_indices(len(s),1)
    f=s.forty.to_numpy(); t=s.c_val.to_numpy()
    take=(cl[a]==cl[b]) & (abs(f[a]-f[b])<=.020000001) & (t[a]!=t[b])
    a,b=a[take],b[take]
    correct=((t[a]-t[b])*(y[a]-y[b])>0).sum()
    tie_n+=len(a); tie_right+=int(correct)
    coef=np.linalg.lstsq(base,y,rcond=None)[0]
    med=np.median(base,axis=0)
    card_loo=np.array([base[i] @ np.linalg.lstsq(np.delete(base,i,0),np.delete(y,i),rcond=None)[0] for i in range(len(s))])
    card={'median_prediction':float(med@coef),'per_0p1s':float(-.1*coef[1]),'loo_mae':float(abs(y-card_loo).mean()),'groupmean_loo_mae':float(abs(y-(y.sum()-y)/(len(y)-1)).mean())}
    out[g]={'n':len(s),'loo_mae_baseline':float(ee[0].mean()),'loo_mae_sensor':float(ee[1].mean()),'tie_pairs':len(a),'tie_correct':int(correct),'temporal':temporal,'card':card}
E=np.concatenate(errors)
rng=np.random.default_rng(611)
delta=E[:,0]-E[:,1]
boot=np.array([delta[rng.integers(0,len(delta),len(delta))].mean() for _ in range(10000)])
out['pooled']={'mae_baseline':float(E[:,0].mean()),'mae_sensor':float(E[:,1].mean()),'gain':float(delta.mean()),'fixed_error_bootstrap_CI':np.quantile(boot,[.025,.975]).tolist(),'tie_pairs':tie_n,'tie_correct':tie_right}
eq=pd.read_csv(ROOT/'docs/handoffs/final_equivalence.csv')
out['equivalence_counts']=eq.label.value_counts().to_dict()
out['equivalence_labels_match_intervals']=bool((((eq.lo90>-.30)&(eq.hi90<.30))==(eq.label=='rules out a top-speed-sized link')).all())
gp=pd.read_parquet(ROOT/'data/parquet/siga_game_plays.parquet',columns=['nfl_id','top_speed'])
gp=gp[gp.top_speed<=12]
raw=gp.groupby('nfl_id').top_speed.max()
gains=[]
for g,s in ts.groupby('combine_position'):
    X=np.column_stack([np.ones(len(s)),s.combine_height,s.combine_weight,s.draft_class==2024,s.draft_class==2025,s.log_pick])
    if 3<=s.undrafted.sum()<len(s): X=np.column_stack([X,s.undrafted])
    def res(v): return v-X@np.linalg.lstsq(X,v,rcond=None)[0]
    rx=res(s.c_val.to_numpy()); ry=res(s.g_val.to_numpy()); rr=res(raw.reindex(s.nfl_id).to_numpy())
    gains.append(np.corrcoef(rx,ry)[0,1]-np.corrcoef(rx,rr)[0,1])
out['mean4_correlation_gain']=float(np.mean(gains))
for name in ['Jaylon Jones','Kitan Crawford']:
    s=ts[ts.combine_position=='DB'].copy()
    s['raw']=raw.reindex(s.nfl_id).to_numpy()
    s['raw_rank']=s.raw.rank(ascending=False,method='first')
    s['fixed_rank']=s.g_val.rank(ascending=False,method='first')
    out[name]=s[s.display_name==name][['n_plays','raw_rank','fixed_rank','g_val']].to_dict('records')
nb=json.loads((ROOT/'notebook/nfl-bdb-2027.executed.ipynb').read_text(encoding='utf-8'))
out['executed_notebook']={'code_cells':sum(c['cell_type']=='code' for c in nb['cells']),'errors':[o.get('ename') for c in nb['cells'] for o in c.get('outputs',[]) if o.get('output_type')=='error'],'has_142_pass_summary':any('142 of 142' in ''.join(o.get('text',[])) for c in nb['cells'] for o in c.get('outputs',[]))}
txt=(ROOT/'writeup/writeup.md').read_text(encoding='utf-8')
out['writeup']={'raw_words':len(txt.split()),'figures':txt.count('!['),'tables':sum(line.startswith('|---') for line in txt.splitlines())}
print(json.dumps(out,indent=2))
