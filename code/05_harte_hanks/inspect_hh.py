import pandas as pd

path = "/Users/tanyarastogi/ci_technology_data/HH_US_Raw/CEP_Version/hh_panel_us.dta"

# --- metadata (no full load) ---
itr = pd.read_stata(path, iterator=True)

print("=== VARIABLE LABELS ===")
try:
    for var, label in itr.variable_labels().items():
        print(f"{var:25s} {label}")
except Exception as e:
    print("No variable labels available:", e)

# --- full load ---
df = pd.read_stata(path)

print("\n=== SHAPE (rows, cols) ===")
print(df.shape)

print("\n=== COLUMN NAMES ===")
print(list(df.columns))

print("\n=== DTYPES ===")
print(df.dtypes)

print("\n=== FIRST 10 ROWS ===")
print(df.head(10).to_string())

print("\n=== YEAR-LIKE COLUMNS ===")
for col in df.columns:
    if "year" in col.lower() or "yr" in col.lower():
        print(col, "->", sorted(df[col].dropna().unique())[:30])
