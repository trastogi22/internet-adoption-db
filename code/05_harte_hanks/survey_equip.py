"""Survey internet/networking equipment across all HH us_equip years."""
import pandas as pd
from pathlib import Path

DIR = Path.home() / "ci_technology_data/HH_US_Raw/CEP_Version"

for yr in range(1996, 2008):
    f = DIR / f"us_equip{yr}.dta"
    if not f.exists():
        continue
    df = pd.read_stata(f)
    cols = list(df.columns)
    if "class" in df.columns:
        net = df[(df["class"].isin(["NET", "LAN"])) |
                 (df.get("series", pd.Series(dtype=str)).astype(str).str.contains("INTERNET", na=False))]
        strong = df[(df.get("series", pd.Series(dtype=str)).astype(str).str.contains("INTERNET", na=False)) |
                    (df["class"] == "NET")]
        net_n = net["siteid"].nunique()
        strong_n = strong["siteid"].nunique()
    else:
        net_n = strong_n = 0
    print(f"{yr}: cols={cols} | rows={len(df):,} | net/lan sites={net_n:,} | strong sites={strong_n:,}")
