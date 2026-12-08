"""Funnel for the MERGED dataset (incl. Harte Hanks). Reads licensed merged file."""
import pandas as pd
from pathlib import Path
F = Path.home() / "internet-adoption-db/data/clean/firm_internet_connectivity_merged.csv"
df = pd.read_csv(F, dtype=str)
print("MERGED DATASET:", len(df), "observations")
print("\nBy connectivity_type:")
print(df["connectivity_type"].value_counts().to_string())
print("\nBy entity_type:")
print(df["entity_type"].value_counts().to_string())
yr = df["recorded_date"].astype(str).str[:4]
print("\nYear range:", yr.min(), "-", yr.max())
print("\nFirms per 5-year bucket:")
y = pd.to_numeric(yr, errors="coerce")
print((y//5*5).value_counts().sort_index().to_string())
