"""Build Notebooks/01_data_inspection.ipynb using nbformat (avoids hand-written JSON)."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 01 - Raw Data Inspection and Verification

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** Dataset research, acquisition and feasibility assessment (no modelling)

## Purpose
This notebook opens every raw file in `Data/Raw/`, verifies that each file contains what its source
claims, and records the checks that support the data-quality report.

It does **not** modify any raw file.

## Environment
- Anaconda base environment (Python 3.12), JupyterLab
- pandas, numpy, matplotlib

## Raw sources used
| Prefix | Source |
|---|---|
| `GSS_*` | Ghana Statistical Service (GSS) StatsBank, PxWeb API (`statsbank.statsghana.gov.gh`) |
| `BoG_*` | Bank of Ghana (BoG) Database Portal and official publications (`bog.gov.gh`) |
""")

code("""from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 60)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
RAW = ROOT / "Data" / "Raw"
PROCESSED = ROOT / "Data" / "Processed"
print("Project folder:", ROOT.name)
print("Python:", __import__("sys").version.split()[0])

for p in sorted(RAW.iterdir()):
    print(f"{p.name:70s} {p.stat().st_size/1024:10.1f} KB")
""")

md("""## 1. Primary dataset - GSS Consumer Price Index and Inflation

The GSS StatsBank table `cpi.px` was downloaded through the official PxWeb API with
`Region = Ghana` and all products, indicators and price sources. The file is a direct
CSV export of the API response and has not been edited.""")
code("""cpi_raw = pd.read_csv(RAW / "GSS_CPI_StatsBank_full_1998_2026.csv",
                      encoding="cp1252", na_values=[".."])
print("shape:", cpi_raw.shape)
print("columns:", cpi_raw.columns.tolist())
print()
print("indicators:", cpi_raw["Indicator"].unique().tolist())
print("regions:", cpi_raw["Region"].unique().tolist())
print("products:", len(cpi_raw["Product"].unique()))
print("months:", cpi_raw["Month"].nunique(), cpi_raw["Month"].min(), "->", cpi_raw["Month"].max())
print("duplicate rows (Indicator, Month, Product):",
      cpi_raw.duplicated(subset=["Indicator", "Month", "Product"]).sum())
print("missing cells:", int(cpi_raw.isna().sum().sum()))
""")

code("""cpi_raw["date"] = pd.to_datetime(cpi_raw["Month"], format="%YM%m")
cpi_raw["value"] = pd.to_numeric(cpi_raw["All sources"], errors="coerce")

# Date continuity: every calendar month from first to last must be present
months = pd.Series(sorted(cpi_raw["date"].unique()))
expected = pd.date_range(months.min(), months.max(), freq="MS")
print("expected months:", len(expected), "observed:", len(months))
print("missing months:", sorted(set(expected) - set(months)))
""")

md("""### 1.1 Internal consistency: published inflation vs inflation implied by the CPI index

If the published year-on-year rate is reproduced by the CPI index, the series is internally
consistent (and, because the index is a chain-linked series, the historical levels have been
rescaled to the current reference period).""")
code("""def series(indicator, product="All products"):
    s = cpi_raw[(cpi_raw.Indicator == indicator) & (cpi_raw.Product == product)]
    return s.set_index("date")["value"].sort_index()

cpi_all = series("Consumer Price Index")
yoy_all = series("Year-on-year inflation (%)")
mom_all = series("Month-on-month inflation (%)")

check = pd.DataFrame({
    "published_yoy": yoy_all,
    "implied_yoy": ((cpi_all / cpi_all.shift(12) - 1) * 100).round(1),
})
check["abs_diff"] = (check.published_yoy - check.implied_yoy).abs()
print(check["abs_diff"].describe().round(3).to_string())
print()
print("share of months matching to 0.1pp:", round((check.abs_diff <= 0.1).mean() * 100, 1), "%")
print("largest deviations:")
print(check.sort_values("abs_diff", ascending=False).head(5).to_string())
""")

md("""### 1.2 Data-quality defect: non-food CPI index after the 2021 rebasing

The `Non-food` index values are identical to the `Food` index values from 2021M01 onwards,
while the published year-on-year rates differ. The Bank of Ghana Summary of Economic and
Financial Data (which republishes GSS CPI) shows the true non-food index is different.
This is verified in section 5.""")
code("""piv = (cpi_raw[(cpi_raw.Indicator == "Consumer Price Index") &
               (cpi_raw.Product.isin(["Food", "Non-food"]))]
       .pivot_table(index="date", columns="Product", values="value"))
equal = piv[piv["Food"] == piv["Non-food"]]
print("months where Food index == Non-food index:", len(equal))
print("first such month:", equal.index.min().date(), "| last:", equal.index.max().date())

yoy_piv = (cpi_raw[(cpi_raw.Indicator == "Year-on-year inflation (%)") &
                   (cpi_raw.Product.isin(["Food", "Non-food"]))]
           .pivot_table(index="date", columns="Product", values="value"))
print()
print("Published year-on-year rates (they differ, so the duplicated index is a source defect):")
print(yoy_piv.tail(6).to_string())
""")

md("""## 2. GSS Producer Price Index (PPI)

Monthly PPI for 11 industries, with index levels, year-on-year and month-on-month changes.""")
code("""ppi = pd.read_csv(RAW / "GSS_PPI_StatsBank_2006_2026.csv", encoding="cp1252", na_values=[".."])
ppi["date"] = pd.to_datetime(ppi["Month"], format="%YM%m")
ppi = ppi.sort_values("date")
print("shape:", ppi.shape)
print("months:", ppi["Month"].nunique(), ppi["Month"].iloc[0], "->", ppi["Month"].iloc[-1])
print("duplicate months:", ppi["Month"].duplicated().sum())

idx_col = "Producer Price Index All industries"
yoy_col = "Year-on-year PPI change (%) All industries"
ppi_chk = pd.DataFrame({
    "published_yoy": ppi.set_index("date")[yoy_col],
    "implied_yoy": (ppi.set_index("date")[idx_col].pct_change(12) * 100).round(1),
})
ppi_chk["abs_diff"] = (ppi_chk.published_yoy - ppi_chk.implied_yoy).abs()
print()
print("PPI y/y consistency (abs diff):")
print(ppi_chk["abs_diff"].describe().round(2).to_string())
print()
print("Missing index observations per industry (structural: new industries added over time):")
print(ppi[[c for c in ppi.columns if c.startswith("Producer Price Index")]].isna().sum().to_string())
""")

md("""## 3. Exchange rates, interest rates and monetary aggregates (GSS StatsBank)""")
code("""fx = pd.read_csv(RAW / "GSS_ExchangeRates_StatsBank_1972_2024.csv", encoding="cp1252", na_values=[".."])
fx["date"] = pd.to_datetime(fx["Month"], format="%YM%m")
fx = fx.sort_values("date")
print("FX shape:", fx.shape, "|", fx["Month"].iloc[0], "->", fx["Month"].iloc[-1])
print("FX missing:", fx.isna().sum().to_dict())

ir = pd.read_csv(RAW / "GSS_InterestRates_StatsBank_1971_2024.csv", encoding="cp1252", na_values=[".."])
ir["date"] = pd.to_datetime(ir["Month"], format="%YM%m")
ir = ir.sort_values("date")
print()
print("Interest shape:", ir.shape, "|", ir["Month"].iloc[0], "->", ir["Month"].iloc[-1])
print("Interest missing:", ir.isna().sum().to_dict())

mon = pd.read_csv(RAW / "GSS_Monetary_StatsBank_1999_2024.csv", encoding="cp1252", na_values=[".."])
mon["date"] = pd.to_datetime(mon["Month"], format="%YM%m")
mon = mon.sort_values("date")
print()
print("Monetary shape:", mon.shape, "|", mon["Month"].iloc[0], "->", mon["Month"].iloc[-1])
print("Monetary missing:", int(mon.isna().sum().sum()))
print("Units check - Broad money (M2) first/last:",
      mon["Broad money (M2)"].iloc[0], mon["Broad money (M2)"].iloc[-1], "(Ghana cedis, not millions)")
""")

md("""## 4. Bank of Ghana tables (Database Portal)

The BoG portal renders server-side tables. The captured JSON responses are stored in
`Data/Raw/*.json` and converted to long CSV for inspection. Note: the portal applies a
default period filter, so the CSV files are **not** the full historical BoG series.""")
code("""bog_fx = pd.read_csv(RAW / "BoG_Exchange_Rates_monthly.csv", dtype=str)
bog_ir = pd.read_csv(RAW / "BoG_Interest_Rates_monthly.csv", dtype=str)
bog_mon = pd.read_csv(RAW / "BoG_Monetary_Survey_monthly.csv", dtype=str)

for name, df in [("Exchange", bog_fx), ("Interest", bog_ir), ("Monetary", bog_mon)]:
    print(f"{name:10s} rows={len(df):5d} years={sorted(df.Year.unique())[0]}..{sorted(df.Year.unique())[-1]}"
          f" variables={df.Variable.nunique()}")
""")

md("""## 5. Cross-source validation: GSS StatsBank vs BoG Summary (Nov 2026)

The BoG *Summary of Economic and Financial Data* (17 November 2026) republishes GSS CPI.
Its price table was parsed to `Data/Processed/BoG_Summary_Nov2026_price_table.csv`.
Comparing the four overlapping months (2025M10-2026M01) shows:

* headline and food CPI match exactly -> the BoG republication is consistent with GSS;
* non-food does **not** match -> the GSS StatsBank non-food index column is defective.""")
code("""bog_price = pd.read_csv(PROCESSED / "BoG_Summary_Nov2026_price_table.csv")
bog_price["date"] = pd.to_datetime(bog_price["month"], format="%Y:%m")
bog_wide = bog_price.pivot_table(index="date", columns=["group", "series"], values="value")

overlap = pd.DataFrame({
    "GSS_headline_index": cpi_all,
    "BoG_headline_index": bog_wide[("cpi_index", "All Consumer Prices")],
    "GSS_food_index": series("Consumer Price Index", "Food"),
    "BoG_food_index": bog_wide[("cpi_index", "Food Prices")],
    "GSS_nonfood_index": series("Consumer Price Index", "Non-food"),
    "BoG_nonfood_index": bog_wide[("cpi_index", "Non-Food Prices")],
}).dropna()
print(overlap.round(1).to_string())
print()
print("max absolute difference, headline index:",
      (overlap.GSS_headline_index - overlap.BoG_headline_index).abs().max())
print("max absolute difference, food index    :",
      (overlap.GSS_food_index - overlap.BoG_food_index).abs().max())
print("max absolute difference, non-food index:",
      (overlap.GSS_nonfood_index - overlap.BoG_nonfood_index).abs().max())
""")

md("""## 6. Coverage summary

The table below is written to `Data/Processed/coverage_summary.csv` and is the evidence base
for the integration feasibility report.""")
code("""rows = [
    dict(dataset="GSS CPI and inflation", frequency="Monthly",
         start=cpi_all.index.min().strftime("%Y-%m"), end=cpi_all.index.max().strftime("%Y-%m"),
         observations=len(cpi_all), missing=int(cpi_all.isna().sum()),
         note="Complete monthly series; headline and food valid; non-food index defective 2021M01+"),
    dict(dataset="GSS PPI", frequency="Monthly",
         start=ppi["date"].min().strftime("%Y-%m"), end=ppi["date"].max().strftime("%Y-%m"),
         observations=len(ppi), missing=int(ppi[idx_col].isna().sum()),
         note="Headline PPI complete; some industry series start later"),
    dict(dataset="GSS exchange rates (interbank)", frequency="Monthly",
         start=fx["date"].min().strftime("%Y-%m"), end=fx["date"].max().strftime("%Y-%m"),
         observations=len(fx), missing=int(fx["Interbank Exchange Rate US Dollar (USD)"].isna().sum()),
         note="USD/GBP complete; EUR starts 1999"),
    dict(dataset="GSS interest rates", frequency="Monthly",
         start=ir["date"].min().strftime("%Y-%m"), end=ir["date"].max().strftime("%Y-%m"),
         observations=len(ir), missing=int(ir["Monetary policy rate"].isna().sum()),
         note="MPR and 91-day T-bill complete; pre-2002 MPR is the earlier policy instrument"),
    dict(dataset="GSS monetary aggregates", frequency="Monthly",
         start=mon["date"].min().strftime("%Y-%m"), end=mon["date"].max().strftime("%Y-%m"),
         observations=len(mon), missing=int(mon["Broad money (M2)"].isna().sum()),
         note="M1/M2 complete; values in Ghana cedis"),
    dict(dataset="BoG Summary of Economic and Financial Data", frequency="Monthly (rolling 13 months)",
         start=bog_wide.index.min().strftime("%Y-%m"), end=bog_wide.index.max().strftime("%Y-%m"),
         observations=len(bog_wide), missing=0,
         note="Official republication of GSS CPI; used to extend CPI beyond Jan 2026"),
]
coverage = pd.DataFrame(rows)
coverage.to_csv(PROCESSED / "coverage_summary.csv", index=False, encoding="utf-8-sig")
print(coverage.to_string(index=False))
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/01_data_inspection.ipynb")
print("written Notebooks/01_data_inspection.ipynb with", len(cells), "cells")
