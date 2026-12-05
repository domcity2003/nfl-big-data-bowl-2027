"""Convert the competition CSVs to Parquet (one-time). Run: .venv/Scripts/python.exe scripts/00_to_parquet.py"""
from pathlib import Path
import polars as pl

raw, out = Path("data"), Path("data/parquet")
out.mkdir(exist_ok=True)
for f in sorted(raw.glob("*.csv")):
    # NA is the missing marker in the NFL files
    pl.scan_csv(f, null_values=["NA"], infer_schema_length=100_000).sink_parquet(out / f"{f.stem}.parquet")
    print("wrote", f.stem)
