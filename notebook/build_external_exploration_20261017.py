"""Build and execute the separate, local research companion notebook."""
from pathlib import Path
import sys
import nbformat as nbf
from nbclient import NotebookClient
from jupyter_client import KernelManager

root=Path(__file__).resolve().parents[1]
nb=nbf.v4.new_notebook()
md=nbf.v4.new_markdown_cell;code=nbf.v4.new_code_cell
nb.cells=[
md('''# External-data exploration: October 17, 2026
Codex (GPT-6). Local research companion; not a replacement for the submitted notebook.

## tl;dr
Public charting joins cleanly to 240,412 eligible player-plays. One of 108 exploratory sensor/outcome pairs passes BH q < .05: receiver sensor speed versus YAC above expectation. Its interpretation and cross-class consistency remain unresolved. Broad sensor additions do not establish better outcome prediction. The earlier Bowl tracking is a separate, newly authorized opportunity for direct geometry.

## Context & Methods
Player is the independent unit for sensor associations and uncertainty. Screening is explicitly exploratory; all tested pairs are retained. The strongest pair was selected after looking at outcomes. Bootstrap intervals are nominal after selection. Class-transfer models pool observed seasons and are not prospective temporal forecasts.

### Key assumptions
Regular season, non-nullified plays; numeric player/game/play identifiers; no name-based matching. At least 15 completed targets for YAC; other denominators are recorded in `outcome_coverage.json`. Controls are height, weight, draft class, log pick and undrafted status. FTN charting and participation are CC BY-SA 4.0 (FTN Data via nflverse); nflverse PBP/player data use their repository licence. Competition records stay private.

## Data
Sources: [2027 rules](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/rules), [public enrichment](https://www.kaggle.com/datasets/dariushafshar/bdb-2027-public-enrichment), [FTN charting](https://nflreadr.nflverse.com/reference/load_ftn_charting.html), [participation](https://nflreadr.nflverse.com/reference/load_participation.html), [earlier Bowl tracking](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/data).
Cached public downloads, SHA256 manifest and local joined records: `data/external/20261017/`.
Full acquisition and calculation scripts: `scripts/explore_external_20261017.py`, `external_kaggle_20261017.py`, `external_join_20261017.py`, `external_pilots_20261017.py`, `external_yac_check_20261017.py`, `external_geometry_20261017.py`. Run from the project root after downloading inputs. This companion independently checks the main estimate and displays the saved, completed analyses.'''),
code('''from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
import polars as pl
import matplotlib.pyplot as plt
ROOT=Path.cwd()
E=ROOT/'data/external/20261017'
sys.path.insert(0,str(ROOT/'scripts'))
from external_pilots_20261017 import partial
plt.rcParams.update({'font.family':'Times New Roman','font.size':12,'axes.spines.top':False,'axes.spines.right':False})
audit=json.loads((E/'join_audit.json').read_text())
display(pd.DataFrame(audit['seasons']))
assert sum(r['player_plays'] for r in audit['seasons'])==240412
assert audit['target_checks'][0]['target_id_disagreements']==0
print('Crosswalk:',audit['id_matches'],'/',audit['players'],'players; target IDs agree on all 7,843 targets.')'''),
md('''## Results
### 1. Full exploratory family
Six existing sensor qualities were tested against 18 outcome definitions (108 pairs). The table is sorted by p-value only to make the screen inspectable. It is not a validated ranking of football importance.'''),
code('''screen=pd.read_json(E/'pilot_screen.json')
assert len(screen)==108
assert int((screen.q<.05).sum())==1
display(screen.drop(columns='class_spearman').sort_values('p').head(12).round(4))'''),
md('''### 2. Independently recompute the selected receiver result
This calculation reads the saved per-player audit and rebuilds the regression residuals. Raw YAC and expected YAC have much weaker associations than their difference. A residual outcome is a conditional measure, not all of a receiver's athletic contribution.'''),
code('''d=pd.read_csv(E/'yac_player_audit.csv').set_index('nfl_id')
cp=pl.read_parquet(ROOT/'data/parquet/clean_players.parquet').to_pandas().set_index('nfl_id')
d=d.join(cp[['combine_height','combine_weight','log_pick','undrafted']])
r,p=partial(d,'c_val','excess')
selected=screen[(screen.group=='WR')&(screen.outcome=='yac_over_expected')&(screen.trait=='top_speed')].iloc[0]
assert len(d)==43 and int(d.n.sum())==2877
assert abs(r-selected.r)<1e-8
print(f'Independent recomputation: partial r={r:.6f}; 43 players, 2,877 catches.')
sens=pd.DataFrame(json.loads((E/'yac_sensitivity.json').read_text()))
display(sens[['subset','outcome','n','r','lo','hi']].round(3))
main=sens[sens.subset=='all'].set_index('outcome').loc[['yac','expected','excess']]
fig,ax=plt.subplots(figsize=(8.5,3.6))
y=np.arange(3)
ax.errorbar(main.r,y,xerr=np.vstack([main.r-main.lo,main.hi-main.r]),fmt='o',color='#315b7c',capsize=4)
ax.axvline(0,color='#777777',lw=.8)
ax.set_yticks(y,['Raw YAC','Expected YAC','YAC minus expectation'])
ax.invert_yaxis();ax.set_xlim(-1,1)
ax.set_xlabel('Partial correlation with Combine sensor top speed')
ax.set_title('Receiver YAC: the outcome definition changes the association',loc='left',pad=16)
fig.text(.02,.02,'43 receivers; 2,877 catches. Nominal 95% player-bootstrap intervals; selected after screening.',fontsize=10)
fig.tight_layout(rect=[0,.08,1,1])
out=ROOT/'docs/handoffs/research-20261017';out.mkdir(parents=True,exist_ok=True)
fig.savefig(out/'receiver-yac.png',dpi=160,bbox_inches='tight');plt.show()'''),
md('''The adjusted association is -0.62, but raw class-specific r is -0.61 for 2023 (n=19), -0.07 for 2024 (n=15), and -0.83 for 2025 (n=9). Excluding screens leaves partial r=-0.53. These are sensitivity checks on an already inspected sample, not independent confirmation. Neither the residual association nor its significance proves that speed reduces receiver performance.'''),
md('''### 3. Context and class-transfer models
Paired context comparisons give equal weight to each player with sufficient observations in both categories. QB movement may follow pressure, so the OL comparison is descriptive. Model intervals bootstrap the paired evaluated errors with fitted predictions fixed; they omit refitting uncertainty.'''),
code('''display(pd.DataFrame(json.loads((E/'context_pilots.json').read_text())).round(4))
cv=pd.DataFrame(json.loads((E/'forecast_pilots.json').read_text()))
display(cv.round(5))
rates=cv[cv.outcome.isin(['pressure_rate','quick_pressure_rate','target_rate'])].copy()
rates['label']=rates.group+' '+rates.outcome.str.replace('_',' ')
fig,ax=plt.subplots(figsize=(8.5,3.8))
y=np.arange(len(rates));gain=100*rates.gain
ax.errorbar(gain,y,xerr=np.vstack([100*(rates.gain-rates.lo),100*(rates.hi-rates.gain)]),fmt='o',capsize=4,color='#315b7c')
ax.axvline(0,color='#777777',lw=.8);ax.set_yticks(y,rates.label);ax.invert_yaxis()
ax.set_xlabel('Reduction in mean absolute error (percentage points); positive is better')
ax.set_title('Adding six sensor traits: leave-one-class-out evaluation',loc='left',pad=16)
fig.text(.02,.02,'Fixed ridge alpha=10. Nominal 95% player-bootstrap intervals. Retrospective class transfer.',fontsize=10)
fig.tight_layout(rect=[0,.08,1,1]);fig.savefig(out/'sensor-model-checks.png',dpi=160,bbox_inches='tight');plt.show()'''),
md('''### 4. Earlier Bowl tracking: direct geometry
The input roles cover passing and coverage, not every player or every play type. Nearest coverage defender is an observed proximity, not an assigned matchup. Constant-velocity comparisons below are diagnostics, not identified reaction or decision-making skill. The last input frame is pre-throw; the first output matches the supplied pass-forward coordinates exactly in the week-one audit (96/96 matching output trajectories). Internal duration N/10 runs from the last input to the last output. No geometry-screen association passes BH q < .05; only 15–18 players qualify.'''),
code('''g=json.loads((E/'geometry_summary.json').read_text())
display(pd.DataFrame(g['overlap']))
print('Separation reconciliation:',g['separation_check'])
display(pd.DataFrame(g['reliability']))
display(pd.DataFrame(g['tests']).sort_values('p').round(4))'''),
md('''## Takeaways
Keep the existing writeup as the benchmark. The acquired charting makes context checks possible; it has not established a new winning claim. The receiver result warrants a focused measurement study but has a weak 2024 replication and a model-dependent outcome. Earlier tracking opens direct coverage/receiver questions; choose a thesis only after overlap, measurement and validation support it.

The complete narrative, sources, caveats and acquisition status are in `docs/handoffs/external-data-exploration-2026-10-17.md`. No 2027 submission or writeup was changed.''')]
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}}
path=root/'notebook/external-exploration-2026-10-17.ipynb'
nbf.write(nb,path)
km=KernelManager(kernel_name='python3')
km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
client=NotebookClient(nb,km=km,timeout=120,resources={'metadata':{'path':str(root)}})
client.execute()
nbf.validate(nb);nbf.write(nb,path)
print('Executed',len(nb.cells),'cells:',path)
