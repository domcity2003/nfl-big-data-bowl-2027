"""Exploratory source acquisition. Public nflverse assets only; no competition uploads.
Run from repository root. Cached inputs remain under ignored data/.
"""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'data/external/20261017'
BASE = 'https://github.com/nflverse/nflverse-data/releases/download'

def acquire():
    DEST.mkdir(parents=True, exist_ok=True)
    jobs = [(f'{tag}/{stem}_{year}.parquet')
            for tag, stem in [('pbp', 'play_by_play'), ('pbp_participation', 'pbp_participation'), ('ftn_charting', 'ftn_charting')]
            for year in [2023, 2024, 2025]]
    jobs.append('players/players.parquet')
    def one(asset):
        url = f'{BASE}/{asset}'
        path = DEST / asset.split('/')[-1]
        try:
            if not path.exists():
                req = urllib.request.Request(url, headers={'User-Agent':'NFL-research-local/1.0'})
                with urllib.request.urlopen(req, timeout=90) as response:
                    content = response.read()
                assert content[:4] == b'PAR1', 'not parquet'
                path.write_bytes(content)
            return dict(url=url, file=path.name, bytes=path.stat().st_size,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest(), status='downloaded')
        except Exception as e:
            return dict(url=url, file=path.name, status='failed', error=str(e))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(one,jobs))
    (DEST/'manifest.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(results,indent=2),flush=True)

if __name__ == '__main__':
    acquire()
