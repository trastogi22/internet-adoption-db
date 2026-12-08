"""Finalize Harte Hanks internet adoption -> schema, with names + censoring flags."""
import pandas as pd
from pathlib import Path

DIR = Path.home() / "ci_technology_data/HH_US_Raw/CEP_Version"
CLEAN = Path.home() / "internet-adoption-db/data/clean/harte_hanks_clean.csv"
OUT = Path.home() / "internet-adoption-db/data/clean/harte_hanks_final.csv"

df = pd.read_csv(CLEAN)

# --- add firm names from DUNS list ---
names = pd.read_stata(DIR / "hh duns list.dta")[["siteid", "sitename", "entname", "dunsnumber"]]
df = df.merge(names, on="siteid", how="left")

# --- first panel appearance (for censoring) ---
panel = pd.read_stata(DIR / "hh_panel_us.dta")
first_seen = panel.groupby("siteid")["year"].min().rename("first_panel_year")
df = df.merge(first_seen, on="siteid", how="left")

# --- choose adoption year: prefer strong signal ---
df["internet_year"] = df["internet_year_strong"].fillna(df["internet_year_lan"])
df = df[df["internet_year"].notna()].copy()
df["internet_year"] = df["internet_year"].astype(int)

# --- left-censoring flag: internet observed at/within first panel year ---
df["left_censored"] = df["internet_year"] <= df["first_panel_year"]
# panel-expansion artifact: first appeared 2006-2007 (new sampling)
df["panel_entrant_late"] = df["first_panel_year"] >= 2006

# --- confidence tier ---
def conf(r):
    if pd.notna(r["internet_year_strong"]) and not r["left_censored"]:
        return "high"       # strong signal, genuine adoption observed
    if pd.notna(r["internet_year_strong"]):
        return "medium"     # strong signal but censored
    return "low"            # LAN-only signal
df["confidence"] = df.apply(conf, axis=1)

# --- schema mapping ---
out = pd.DataFrame({
    "firm_name_raw": df["sitename"],
    "firm_name_clean": df["sitename"].astype(str).str.strip(),
    "parent_name": df["entname"],
    "duns": df["dunsnumber"],
    "site_id": df["siteid"],
    "network": "Internet infrastructure (Harte Hanks)",
    "connection_date": df["internet_year"].astype(str),
    "date_precision": "year",
    "signal_type": df["internet_year_strong"].notna().map({True: "web_server/WAN", False: "LAN"}),
    "zipcode": df["zipcode"],
    "sic4": df["sic4"],
    "country": "USA",
    "source": "harte_hanks",
    "left_censored": df["left_censored"],
    "confidence": df["confidence"],
    "notes": "earliest year with internet/networking equipment (CI Technology DB)",
})
out = out[out["firm_name_clean"].notna() & (out["firm_name_clean"] != "")]

OUT.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT, index=False)
print(f"Wrote {OUT}: {len(out):,} firm-adoption rows")
print("\nConfidence breakdown:")
print(out["confidence"].value_counts().to_string())
print("\nSignal type:")
print(out["signal_type"].value_counts().to_string())
print("\nLeft-censored:", out["left_censored"].sum(), "/", len(out))
print("\nAdoption year (non-censored only):")
print(out[~out["left_censored"]]["connection_date"].value_counts().sort_index().to_string())
print("\nSample:")
print(out[["firm_name_clean","parent_name","connection_date","signal_type","confidence"]].head(15).to_string())
