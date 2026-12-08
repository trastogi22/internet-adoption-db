"""Merge Harte Hanks into the main deliverable schema. Output is GITIGNORED (licensed)."""
import pandas as pd
from pathlib import Path

ROOT = Path.home() / "internet-adoption-db"
MAIN = ROOT / "data/clean/firm_internet_connectivity.csv"
HH   = ROOT / "data/clean/harte_hanks_final.csv"
OUT  = ROOT / "data/clean/firm_internet_connectivity_merged.csv"

main = pd.read_csv(MAIN, dtype=str)
hh = pd.read_csv(HH, dtype=str)

# --- zip -> state (offline) ---
try:
    import pgeocode
    nomi = pgeocode.Nominatim("us")
    zips = hh["zipcode"].astype(str).str[:5]
    geo = nomi.query_postal_code(zips.tolist())
    hh["location_region"] = geo["state_name"].values
    hh["location_city"] = geo["place_name"].values
except Exception as e:
    print("zip lookup skipped:", e)
    hh["location_region"] = ""
    hh["location_city"] = ""

# --- map HH -> main schema ---
hh_mapped = pd.DataFrame({
    "firm_name_raw": hh["firm_name_raw"],
    "firm_name_standardized": hh["firm_name_clean"],
    "firm_group_id": "",  # cross-source linking is a separate step
    "network_name": "Internet infrastructure (Harte Hanks)",
    "connectivity_type": "Internet infrastructure (Harte Hanks)",
    "recorded_date": hh["connection_date"],
    "event_type": "internet_equipment_observed",
    "location_city": hh["location_city"],
    "location_region": hh["location_region"],
    "location_country_iso3": "USA",
    "location_address_raw": hh["zipcode"],
    "location_type": "establishment",
    "first_connection_status": hh["left_censored"].map(
        {"True": "left_censored", "False": "observed", True: "left_censored", False: "observed"}),
    "source_url_1": "CI Technology Database (Harte Hanks) — licensed, via Nick Bloom",
    "source_url_2": "",
    "source_url_3": "",
    "evidence": ("signal=" + hh["signal_type"].astype(str) +
                 "; DUNS=" + hh["duns"].astype(str) +
                 "; parent=" + hh["parent_name"].astype(str) +
                 "; confidence=" + hh["confidence"].astype(str)),
    "notes": hh["notes"],
    "entity_type": "firm",
})

# align columns
hh_mapped = hh_mapped.reindex(columns=main.columns, fill_value="")
merged = pd.concat([main, hh_mapped], ignore_index=True)

OUT.parent.mkdir(parents=True, exist_ok=True)
merged.to_csv(OUT, index=False)

print(f"Main: {len(main):,} + HH: {len(hh_mapped):,} = Merged: {len(merged):,}")
print("\nBy connectivity_type:")
print(merged["connectivity_type"].value_counts().to_string())
print("\nBy entity_type:")
print(merged["entity_type"].value_counts().to_string())
print("\nYear range (recorded_date, first 4 chars):")
yr = merged["recorded_date"].astype(str).str[:4]
print(yr.min(), "-", yr.max())
print(f"\nWrote {OUT} (GITIGNORED — licensed)")
