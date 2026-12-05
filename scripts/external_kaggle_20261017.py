"""Download the public enrichment dataset through Kaggle's public dataset API."""
from pathlib import Path
import urllib.request, zipfile, json, hashlib

out=Path('data/external/20261017/kaggle_enrichment')
out.mkdir(parents=True,exist_ok=True)
url='https://www.kaggle.com/api/v1/datasets/download/dariushafshar/bdb-2027-public-enrichment'
archive=out/'enrichment.zip'
if not archive.exists():
    with urllib.request.urlopen(url,timeout=90) as response:
        archive.write_bytes(response.read())
with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        target=(out/name).resolve()
        assert target.is_relative_to(out.resolve())
    z.extractall(out)
print('Public enrichment files:',[p.name for p in out.iterdir()])
(out/'download_manifest.json').write_text(json.dumps(dict(url=url,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),date='2026-10-17'),indent=2))
