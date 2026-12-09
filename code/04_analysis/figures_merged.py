"""Regenerate figures on the MERGED dataset (1974-2007, incl. Harte Hanks).
Reads licensed merged file; outputs aggregate figures (no firm-level data) -> shareable."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path.home() / "internet-adoption-db"
F = ROOT / "data/clean/firm_internet_connectivity_merged.csv"
FIG = ROOT / "output/figures"; FIG.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(F, dtype=str)
df = df[df["entity_type"] == "firm"].copy()
df["year"] = pd.to_numeric(df["recorded_date"].astype(str).str[:4], errors="coerce")
df = df.dropna(subset=["year"]); df["year"] = df["year"].astype(int)
df = df[(df["year"] >= 1974) & (df["year"] <= 2007)]
YEARS = range(1974, 2008)

# --- Chart 1: observations per year by source (stacked) ---
pivot = (df.groupby(["year", "connectivity_type"]).size()
           .unstack(fill_value=0).reindex(YEARS, fill_value=0))
fig, ax = plt.subplots(figsize=(13, 6))
pivot.plot(kind="bar", stacked=True, ax=ax)
ax.set_title("Firm observations per year by source (1974-2007, incl. Harte Hanks)")
ax.set_xlabel("Year"); ax.set_ylabel("Number of firms")
ax.legend(title="Source", fontsize=7)
# thin x labels
for i, lbl in enumerate(ax.get_xticklabels()):
    lbl.set_visible(i % 3 == 0)
plt.figtext(0.5, -0.04,
            "Harte Hanks (1996-2007) = internet-equipment signal; 2007 inflated by "
            "panel expansion. Early-adopter sources 1974-1994. Dates = first observed.",
            ha="center", fontsize=7, style="italic", wrap=True)
plt.tight_layout()
plt.savefig(FIG / "merged_by_source.png", dpi=150, bbox_inches="tight")
print("Saved merged_by_source.png")

# --- Chart 2: cumulative firms (earliest year per firm) ---
first = df.groupby("firm_name_standardized")["year"].min()
by_year = first.value_counts().reindex(YEARS, fill_value=0).sort_index()
cumulative = by_year.cumsum()
fig, ax = plt.subplots(figsize=(13, 6))
ax.plot(cumulative.index, cumulative.values, marker="o", linewidth=2)
ax.set_title("Cumulative firms first observed online (1974-2007)")
ax.set_xlabel("Year"); ax.set_ylabel("Cumulative unique firms")
ax.axvspan(1994.5, 1996.5, color="green", alpha=0.08)
ax.annotate("Harte Hanks begins (1996)", xy=(1996, cumulative.get(1996, 0)),
            xytext=(1985, cumulative.max()*0.7), fontsize=8, color="green",
            arrowprops=dict(arrowstyle="->", color="green"))
plt.figtext(0.5, -0.04,
            "Early-adopter sources (1974-94) + Harte Hanks scale panel (1996-2007). "
            "Jump after 1996 reflects HH's broad establishment coverage.",
            ha="center", fontsize=7, style="italic", wrap=True)
plt.tight_layout()
plt.savefig(FIG / "merged_cumulative.png", dpi=150, bbox_inches="tight")
print("Saved merged_cumulative.png")

print("\nMerged figures done. Year range:", df["year"].min(), "-", df["year"].max())
print("Total firm-observations:", len(df))
