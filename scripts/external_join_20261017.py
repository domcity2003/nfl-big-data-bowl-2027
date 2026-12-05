"""Audit external joins before examining football associations (Codex, 2026-10-17)."""
from pathlib import Path
import json
import polars as pl

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'data/parquet'
E=ROOT/'data/external/20261017'

def build():
    games=pl.read_parquet(P/'games.parquet')
    pp=pl.read_parquet(P/'player_play.parquet').join(games,on='game_id',validate='m:1')
    pp=pp.filter((pl.col('season_type')=='REG') & (pl.col('play_nullified_by_penalty')=='N'))
    ids=pl.read_parquet(E/'players.parquet').with_columns(pl.col('nfl_id').cast(pl.Int64,strict=False))
    ids=ids.filter(pl.col('nfl_id').is_not_null()).select('nfl_id','gsis_id',pl.col('display_name').alias('external_name'))
    assert ids['nfl_id'].n_unique()==ids.height
    pack=pl.read_csv(E/'kaggle_enrichment/nfl_id_crosswalk.csv',infer_schema_length=20000).select('nfl_id','gsis_id',pl.col('display_name').alias('external_name'))
    assert pack['nfl_id'].n_unique()==pack.height
    people=pl.read_parquet(P/'players.parquet').join(pack,on='nfl_id',how='left',validate='1:1')
    print('ID coverage',people.filter(pl.col('gsis_id').is_not_null()).height,'of',people.height)
    print('Unmatched',people.filter(pl.col('gsis_id').is_null()).select('display_name').to_dicts())
    pbps=[]; parts=[]; charts=[]
    for y in [2023,2024,2025]:
        pb=pl.read_parquet(E/f'play_by_play_{y}.parquet').filter(pl.col('season_type')=='REG')
        pb=pb.with_columns(pl.col('old_game_id').cast(pl.Int64).alias('game_id'),pl.col('game_id').alias('nflverse_game_id'),pl.col('play_id').cast(pl.Int64))
        pbps.append(pb.select('game_id','play_id','nflverse_game_id','qb_dropback','pass_attempt','sack','qb_scramble','passer_player_id','receiver_player_id','air_yards','yards_after_catch','epa','complete_pass','desc','penalty','pass_length','pass_location'))
        pt=pl.read_parquet(E/f'pbp_participation_{y}.parquet').with_columns(pl.col('old_game_id').cast(pl.Int64).alias('game_id'),pl.col('play_id').cast(pl.Int64))
        parts.append(pt.select('game_id','play_id','offense_players','defense_players','time_to_throw','was_pressure','number_of_pass_rushers','offense_personnel','defense_personnel').with_columns(pl.lit(True).alias('participation_match')))
        ch=pl.read_parquet(E/f'ftn_charting_{y}.parquet').rename({'nflverse_play_id':'play_id'}).with_columns(pl.col('play_id').cast(pl.Int64))
        charts.append(ch.drop('season','week','date_pulled').with_columns(pl.lit(True).alias('charting_match')))
    pb=pl.concat(pbps,how='vertical_relaxed'); pt=pl.concat(parts,how='vertical_relaxed'); ch=pl.concat(charts,how='vertical_relaxed')
    for d,k in [(pb,['game_id','play_id']),(pt,['game_id','play_id']),(ch,['nflverse_game_id','play_id'])]:
        assert d.unique(k).height==d.height, 'duplicate external key'
    pp=pp.join(people.select('nfl_id','gsis_id','external_name'),on='nfl_id',how='left',validate='m:1')
    joined=pp.join(pb,on=['game_id','play_id'],how='left',suffix='_pbp',validate='m:1').join(pt,on=['game_id','play_id'],how='left',validate='m:1').join(ch,on=['nflverse_game_id','play_id'],how='left',validate='m:1')
    assert joined.height==pp.height
    joined=joined.with_columns(pl.col('offense_players').str.split(';').list.contains(pl.col('gsis_id')).alias('on_external_offense'),pl.col('defense_players').str.split(';').list.contains(pl.col('gsis_id')).alias('on_external_defense'))
    audit=joined.group_by('season').agg(pl.len().alias('player_plays'),pl.col('nflverse_game_id').is_not_null().sum().alias('pbp_matches'),pl.col('participation_match').sum(),pl.col('charting_match').sum(),(pl.col('on_external_offense')|pl.col('on_external_defense')).sum().alias('external_roster_agrees'),pl.col('time_to_throw').is_not_null().sum().alias('ttt_nonnull'))
    # Descriptions need not be byte identical; spot-check football identifiers for key mismatches.
    checks=joined.filter(pl.col('nflverse_game_id').is_not_null()).select((pl.col('target') & (pl.col('receiver_player_id')!=pl.col('gsis_id'))).sum().alias('target_id_disagreements'),pl.col('target').sum().alias('targets'))
    print(audit.sort('season'));print(checks)
    joined.write_parquet(E/'joined_player_plays.parquet')
    people.write_parquet(E/'id_crosswalk.parquet')
    (E/'join_audit.json').write_text(json.dumps({'seasons':audit.sort('season').to_dicts(),'target_checks':checks.to_dicts(),'id_matches':people.filter(pl.col('gsis_id').is_not_null()).height,'players':people.height},indent=2),encoding='utf-8')
    print('Joined rows',joined.height,flush=True)
    return joined

if __name__=='__main__': build()
