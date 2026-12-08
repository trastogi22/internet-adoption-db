"""
Harte Hanks / CI Technology -> firm internet-infrastructure adoption.
Signal: earliest year a site has 'strong' internet equipment
  (series=INTERNET [web servers] OR class=NET [WAN connectivity]).
Secondary: earliest year with any LAN/NET (networked).
Joins DUNS + location from hh_panel_us.dta. Outputs per-firm adoption.
"""
import pandas as pd
from pathlib import Path

DIR = Path.home() / "ci_technology_data/HH_US_Raw/CEP_Version"
OUT = Path.home() / "internet-adoption-db/data/clean/harte_hanks_clean.csv"

def load_year(yr):
    f = DIR / f"us_equip{yr}.dta"
    if not f.exists():
        return None
    df = pd.read_stata(f)
    # normalize 2007's different column names
    df = df.rename(columns={"group": "mgroup", "quantity": "qty"})
    keep = ["siteid", "class", "series", "model"]
    df = df[[c for c in keep if c in df.columns]].copy()
    df["year"] = yr
    return df

# ---- gather internet-equipment signals across years ----
strong_rows = []   # web servers / WAN
lan_rows = []      # any networking
for yr in range(1996, 2008):
    df = load_year(yr)
    if df is None:
        continue
    series = df["series"].astype(str) if "series" in df else pd.Series("", index=df.index)
    cls = df["class"].astype(str) if "class" in df else pd.Series("", index=df.index)
    strong = df[(series.str.contains("INTERNET", na=False)) | (cls == "NET")]
    lan = df[(cls.isin(["NET", "LAN"])) | (series.str.contains("INTERNET", na=False))]
    strong_rows.append(strong[["siteid", "year"]])
    lan_rows.append(lan[["siteid", "year"]])
    print(f"{yr}: strong={strong['siteid'].nunique():,}  lan={lan['siteid'].nunique():,}")

strong_all = pd.concat(strong_rows)
lan_all = pd.concat(lan_rows)

# earliest year per site
strong_year = strong_all.groupby("siteid")["year"].min().rename("internet_year_strong")
lan_year = lan_all.groupby("siteid")["year"].min().rename("internet_year_lan")

adopt = pd.concat([strong_year, lan_year], axis=1).reset_index()
print(f"\nSites with strong internet signal: {adopt['internet_year_strong'].notna().sum():,}")
print(f"Sites with any networking: {adopt['internet_year_lan'].notna().sum():,}")

# ---- join firm attributes from panel (DUNS, zip, SIC, employees) ----
panel = pd.read_stata(DIR / "hh_panel_us.dta")
# one row per site: earliest record's attributes
attrs = (panel.sort_values("year")
              .groupby("siteid")
              .agg(bvd=("bvd", "first"), zipcode=("zipcode", "first"),
                   sic4=("sic4", "first"), emple=("emple", "max"))
              .reset_index())

out = adopt.merge(attrs, on="siteid", how="left")
print(f"\nMerged rows: {len(out):,}")
print("With DUNS:", out["bvd"].notna().sum())

OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
print(f"\nWrote {OUT}")
print(out.head(15).to_string())
print("\nStrong-internet adoption by year:")
print(out["internet_year_strong"].value_counts().sort_index().to_string())
