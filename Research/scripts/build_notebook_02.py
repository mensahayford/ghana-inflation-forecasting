"""Build Notebooks/02_build_monthly_panel.ipynb using nbformat."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 02 - Building the Monthly Analysis Panel

**Purpose:** assemble the validated monthly series into one research-ready panel, with every
value traceable to its source and every gap left as a missing value.

**Rules applied (see `DECISIONS.md`):**
1. Raw files are never modified; all outputs go to `Data/Processed/`.
2. No value is interpolated, back-filled, repeated or synthesised.
3. Where two official sources cover the same series, the overlap is compared before the
   series is extended (validation is in notebook 01 and 03).
4. Quarterly/annual data are **not** included, so no artificial monthly observations exist.

**Outputs**
- `Data/Processed/cpi_monthly.csv`
- `Data/Processed/indicators_monthly.csv`
- `Data/Processed/ghana_monthly_analysis_panel.csv`
- `Data/Processed/panel_data_dictionary.csv`
- `Data/Processed/panel_missingness.csv`
""")

code("""import re
from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
RAW = ROOT / "Data" / "Raw"
PROCESSED = ROOT / "Data" / "Processed"
PROCESSED.mkdir(parents=True, exist_ok=True)
print("Project folder:", ROOT.name)
""")

md("""## 1. Headline, food and non-food CPI

`GSS` supplies 1998M01-2026M01. The Bank of Ghana *Summary of Economic and Financial Data*
(November 2026) republishes the same GSS series for 2025M10-2026M10. Headline and food
overlap exactly, so the BoG republication is used only to extend those two series to 2026M10.

The GSS non-food index is defective from 2021M01 (identical to the food index), so non-food is
kept only where it is valid: 1998M01-2020M12 from GSS, and 2025M10-2026M10 from BoG.
The intervening months are left missing and flagged.""")
code("""cpi_raw = pd.read_csv(RAW / "GSS_CPI_StatsBank_full_1998_2026.csv",
                      encoding="cp1252", na_values=[".."])
cpi_raw["date"] = pd.to_datetime(cpi_raw["Month"], format="%YM%m")
cpi_raw["value"] = pd.to_numeric(cpi_raw["All sources"], errors="coerce")

def gss(indicator, product):
    s = (cpi_raw[(cpi_raw.Indicator == indicator) & (cpi_raw.Product == product)]
         .set_index("date")["value"].sort_index())
    s.index = s.index.to_period("M")
    return s

gss_cpi = pd.DataFrame({
    "cpi_all": gss("Consumer Price Index", "All products"),
    "cpi_food": gss("Consumer Price Index", "Food"),
    "cpi_nonfood_gss": gss("Consumer Price Index", "Non-food"),
    "infl_all_yoy": gss("Year-on-year inflation (%)", "All products"),
    "infl_all_mom": gss("Month-on-month inflation (%)", "All products"),
    "infl_food_yoy": gss("Year-on-year inflation (%)", "Food"),
    "infl_nonfood_yoy_gss": gss("Year-on-year inflation (%)", "Non-food"),
})
print(gss_cpi.tail(3).to_string())
""")

code("""bog = pd.read_csv(PROCESSED / "BoG_Summary_Nov2026_price_table.csv")
bog["period"] = pd.to_datetime(bog["month"], format="%Y:%m").dt.to_period("M")
bog = bog.pivot_table(index="period", columns=["group", "series"], values="value")

ext = pd.DataFrame({
    "cpi_all": bog[("cpi_index", "All Consumer Prices")],
    "cpi_food": bog[("cpi_index", "Food Prices")],
    "cpi_nonfood_bog": bog[("cpi_index", "Non-Food Prices")],
    "infl_all_yoy": bog[("inflation_yoy", "All Consumer Prices")],
    "infl_all_mom": bog[("inflation_mom", "All Consumer Prices")],
    "infl_food_yoy": bog[("inflation_yoy", "Food Prices")],
    "infl_nonfood_yoy_bog": bog[("inflation_yoy", "Non-Food Prices")],
})

# Overlap must be exact before extension (also checked in notebook 01)
ov = gss_cpi.join(ext, how="inner", lsuffix="_gss", rsuffix="_bog")
assert len(ov) == 4, len(ov)
for col in ["cpi_all", "cpi_food", "infl_all_yoy", "infl_food_yoy"]:
    diff = (ov[f"{col}_gss"] - ov[f"{col}_bog"]).abs().max()
    print(f"{col:16s} max |GSS - BoG| on overlap = {diff}")
    assert diff < 1e-9, col
print("Overlap validated: extension is consistent with GSS.")
""")

code("""months = pd.period_range("1998-01", "2026-10", freq="M")
cpi = pd.DataFrame(index=months)
cpi.index.name = "month"

# The GSS non-food block is unusable from 2021M01: the index is an exact copy of the food
# index, and the published non-food rate cannot be reconciled with headline and food
# inflation (evidence in notebook 03). Blank it *before* merging so that the BoG
# republication supplies 2025M10-2026M10.
GSS_NONFOOD_INVALID = pd.period_range("2021-01", "2026-01", freq="M")
gss_nonfood = gss_cpi["cpi_nonfood_gss"].copy()
gss_nonfood_yoy = gss_cpi["infl_nonfood_yoy_gss"].copy()
gss_nonfood.loc[gss_nonfood.index.isin(GSS_NONFOOD_INVALID)] = np.nan
gss_nonfood_yoy.loc[gss_nonfood_yoy.index.isin(GSS_NONFOOD_INVALID)] = np.nan

cpi["cpi_all_index"] = gss_cpi["cpi_all"].combine_first(ext["cpi_all"])
cpi["cpi_food_index"] = gss_cpi["cpi_food"].combine_first(ext["cpi_food"])
cpi["cpi_nonfood_index"] = gss_nonfood.combine_first(ext["cpi_nonfood_bog"])
cpi["headline_inflation_yoy"] = gss_cpi["infl_all_yoy"].combine_first(ext["infl_all_yoy"])
cpi["headline_inflation_mom"] = gss_cpi["infl_all_mom"].combine_first(ext["infl_all_mom"])
cpi["food_inflation_yoy"] = gss_cpi["infl_food_yoy"].combine_first(ext["infl_food_yoy"])
cpi["nonfood_inflation_yoy"] = gss_nonfood_yoy.combine_first(ext["infl_nonfood_yoy_bog"])

cpi["cpi_source"] = np.where(cpi.index <= pd.Period("2026-01", "M"), "GSS StatsBank", "BoG Summary Nov-2026")
cpi["nonfood_status"] = "valid"
cpi.loc[cpi.index.isin(GSS_NONFOOD_INVALID) & cpi["cpi_nonfood_index"].isna(), "nonfood_status"] = \\
    "missing: GSS non-food block unusable (index duplicated from food)"
cpi.loc[cpi.index >= pd.Period("2025-10", "M"), "nonfood_status"] = "valid (BoG republication)"

print("Headline coverage:", cpi["headline_inflation_yoy"].first_valid_index(), "->",
      cpi["headline_inflation_yoy"].last_valid_index(),
      "| missing:", int(cpi["headline_inflation_yoy"].isna().sum()))
print("Non-food index coverage:", cpi["cpi_nonfood_index"].first_valid_index(), "->",
      cpi["cpi_nonfood_index"].last_valid_index(),
      "| missing months:", int(cpi["cpi_nonfood_index"].isna().sum()))
print()
print("Corrected non-food block (must equal the BoG republication):")
chk = pd.DataFrame({"panel": cpi["cpi_nonfood_index"], "BoG_pdf": ext["cpi_nonfood_bog"]}).dropna()
print(chk.tail(6).round(1).to_string())
print("max |panel - BoG| over 2025M10-2026M10:", (chk.panel - chk.BoG_pdf).abs().max())
print()
print(cpi[["cpi_all_index", "headline_inflation_yoy", "food_inflation_yoy",
           "nonfood_inflation_yoy"]].tail(14).round(1).to_string())
""")

md("""## 2. Supporting indicators

* **Exchange rate** - GSS monthly average interbank GHS/USD (1972M06-2024M08) extended with the
  BoG portal monthly average (2019M01-2026M11). Overlap 2019M01-2024M08 is compared below.
* **Monetary policy rate** - BoG MPC decisions from November 2002 (official policy-rate table),
  converted to a monthly series using the rate in effect at month end. The GSS column starts in
  1971 but its pre-2003 values describe the earlier rediscount/prime-rate regime; it is kept as
  `policy_rate_gss_legacy` for reference and is **not** merged into `policy_rate`.
* **91-day Treasury bill rate** - GSS (1971M01-2024M07) plus BoG Summary (2025M10-2026M10).
* **Broad money (M2)** - GSS (1999M01-2024M07, Ghana cedis) plus BoG Summary (2025M10-2026M10,
  billion GHC converted to GHC).
* **PPI** - GSS headline PPI, index and growth rates (2006M09-2026M10).
""")

code("""# ---------- Exchange rate ----------
fx = pd.read_csv(RAW / "GSS_ExchangeRates_StatsBank_1972_2024.csv", encoding="cp1252", na_values=[".."])
fx["period"] = pd.to_datetime(fx["Month"], format="%YM%m").dt.to_period("M")
gss_fx = fx.set_index("period")["Interbank Exchange Rate US Dollar (USD)"].sort_index()

bog_fx = pd.read_csv(RAW / "BoG_Exchange_Rates_monthly.csv", dtype=str)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
bog_fx["m"] = bog_fx["Month"].map(MONTHS)
bog_fx["period"] = pd.to_datetime(dict(year=bog_fx.Year.astype(int), month=bog_fx.m, day=1)).dt.to_period("M")
bog_fx["val"] = pd.to_numeric(bog_fx["Value"], errors="coerce")
avg = (bog_fx[bog_fx.Variable.str.contains("Month Average") & bog_fx.Variable.str.contains("US$", regex=False)]
       .set_index("period")["val"].sort_index())
eop = (bog_fx[bog_fx.Variable.str.contains("End Period") & bog_fx.Variable.str.contains("US$", regex=False)]
       .set_index("period")["val"].sort_index())

ov = pd.concat({"gss": gss_fx, "bog": avg}, axis=1).dropna()
print("FX overlap months:", len(ov), "| max abs diff:", round((ov.gss - ov.bog).abs().max(), 4))
print("months differing by more than 0.01:", int(((ov.gss - ov.bog).abs() > 0.01).sum()))

fx_avg = gss_fx.combine_first(avg)
fx_eop = eop.reindex(fx_avg.index)
print("FX coverage:", fx_avg.first_valid_index(), "->", fx_avg.last_valid_index())
""")

code("""# ---------- Monetary policy rate from BoG MPC decisions ----------
mpc = pd.read_csv(RAW / "BoG_Policy_Rate_MPC_Decisions_2002_2026.csv")
# Drop exact duplicate rows only. Meeting_No 107 legitimately appears twice (July 2022 and
# the August 2022 emergency meeting), so de-duplicating on Meeting_No would delete a real decision.
mpc = mpc.drop_duplicates().copy()
mpc["effective"] = pd.to_datetime(mpc["Effective_Date"], format="%d %b %Y", errors="coerce")

def meeting_end(s):
    m = re.search(r"([A-Z][a-z]+)\\s+(\\d{1,2})(?:\\s*[–-]\\s*(\\d{1,2}))?,\\s*(\\d{4})", str(s))
    if not m:
        return pd.NaT
    mon, d1, d2, yr = m.group(1), m.group(2), m.group(3) or m.group(2), m.group(4)
    return pd.to_datetime(f"{d2} {mon} {yr}", format="%d %B %Y")

mpc["meeting_end"] = mpc["MPC_Dates"].map(meeting_end)
mpc["rate"] = pd.to_numeric(mpc["Policy_Rate_Percent"], errors="coerce")
print("MPC decisions:", len(mpc),
      "| unparsed effective dates:", int(mpc["effective"].isna().sum()),
      "| unparsed meeting dates:", int(mpc["meeting_end"].isna().sum()))

# One published effective date precedes its own meeting, which cannot be correct.
# The rate is dated to the meeting end date and the correction is printed for the record.
early = mpc["effective"] < (mpc["meeting_end"] - pd.Timedelta(days=1))
print()
print("Decisions whose published effective date precedes the meeting:")
print(mpc.loc[early, ["Meeting_No", "MPC_Dates", "Effective_Date", "Policy_Rate_Percent"]].to_string(index=False))
mpc.loc[early, "effective"] = mpc.loc[early, "meeting_end"]
mpc["date_corrected"] = early
mpc = mpc.dropna(subset=["effective", "rate"]).sort_values("effective")

# Month-end convention: the rate in force on the last calendar day of the month.
mpr_bog = {}
for p in pd.period_range("2002-11", "2026-10", freq="M"):
    last = mpc[mpc["effective"] <= p.end_time]
    if len(last):
        mpr_bog[p] = last["rate"].iloc[-1]
mpr_bog = pd.Series(mpr_bog).sort_index()

ir = pd.read_csv(RAW / "GSS_InterestRates_StatsBank_1971_2024.csv", encoding="cp1252", na_values=[".."])
ir["period"] = pd.to_datetime(ir["Month"], format="%YM%m").dt.to_period("M")
ir = ir.set_index("period").sort_index()
gss_mpr = ir["Monetary policy rate"]
gss_tbill = ir["Treasury bill rate (91-day)"]

ov = pd.concat({"gss": gss_mpr, "bog": mpr_bog}, axis=1).dropna()
diff = ov.gss - ov.bog
print()
print("MPR overlap months:", len(ov), "| identical:", int((diff.abs() < 0.01).sum()),
      "| max abs diff:", round(diff.abs().max(), 2))
print("Months that differ (GSS dates the rate to the start of the month, BoG to month end):")
print(ov[diff.abs() > 0.01].to_string())
""")

md("""### T-bill and money supply

The PDF interest-rate and monetary tables (sections 3a and 8a) are parsed by
`Research/scripts/parse_bog_rates_money.py` into
`Data/Processed/BoG_Summary_Nov2026_rates_money.csv`. Those values are merged below and the
PDF monetary-policy-rate column is cross-checked against the MPC decision table.""")
code("""rates = pd.read_csv(PROCESSED / "BoG_Summary_Nov2026_rates_money.csv")
rates["period"] = pd.to_datetime(rates["month"], format="%Y:%m").dt.to_period("M")
rates = rates.set_index("period").sort_index()

chk = pd.concat({"mpc_table": mpr_bog, "pdf_table": rates["mpr"]}, axis=1).dropna()
print("MPR cross-check (MPC decisions vs Summary PDF): max abs diff =",
      (chk.mpc_table - chk.pdf_table).abs().max())

tbill = gss_tbill.combine_first(rates["tbill_91d"])
mon = pd.read_csv(RAW / "GSS_Monetary_StatsBank_1999_2024.csv", encoding="cp1252", na_values=[".."])
mon["period"] = pd.to_datetime(mon["Month"], format="%YM%m").dt.to_period("M")
mon = mon.set_index("period").sort_index()
m2 = mon["Broad money (M2)"].combine_first(rates["m2_billion_ghc"] * 1e9)

def missing_ranges(s, index):
    \"\"\"List the missing blocks of a series over the panel window.\"\"\"
    mask = s.reindex(index).isna()
    out, start, prev = [], None, None
    for p, m in mask.items():
        if m and start is None:
            start = p
        if (not m) and start is not None:
            out.append(f"{start}..{prev}")
            start = None
        prev = p
    if start is not None:
        out.append(f"{start}..{prev}")
    return out

for name, s in [("T-bill 91-day", tbill), ("Broad money M2", m2)]:
    s = s.reindex(months)
    print(f"{name:14s} observed {int(s.notna().sum()):3d}/{len(months)} months "
          f"({s.first_valid_index()} -> {s.last_valid_index()})")
    print(f"{'':14s} missing blocks: {missing_ranges(s, months)}")
""")

code("""# ---------- PPI ----------
ppi = pd.read_csv(RAW / "GSS_PPI_StatsBank_2006_2026.csv", encoding="cp1252", na_values=[".."])
ppi["period"] = pd.to_datetime(ppi["Month"], format="%YM%m").dt.to_period("M")
ppi = ppi.set_index("period").sort_index()
ppi_all_index = ppi["Producer Price Index All industries"]
ppi_yoy = ppi["Year-on-year PPI change (%) All industries"]
ppi_mom = ppi["Month-on-month PPI change (%) All industries"]
print("PPI:", ppi_all_index.first_valid_index(), "->", ppi_all_index.last_valid_index())
""")

md("""## 3. Assemble the panel""")
code("""panel = pd.DataFrame(index=months)
panel.index.name = "month"
panel["cpi_all_index"] = cpi["cpi_all_index"]
panel["cpi_food_index"] = cpi["cpi_food_index"]
panel["cpi_nonfood_index"] = cpi["cpi_nonfood_index"]
panel["headline_inflation_yoy"] = cpi["headline_inflation_yoy"]
panel["headline_inflation_mom"] = cpi["headline_inflation_mom"]
panel["food_inflation_yoy"] = cpi["food_inflation_yoy"]
panel["nonfood_inflation_yoy"] = cpi["nonfood_inflation_yoy"]
panel["ppi_all_index"] = ppi_all_index.reindex(months)
panel["ppi_inflation_yoy"] = ppi_yoy.reindex(months)
panel["ppi_inflation_mom"] = ppi_mom.reindex(months)
panel["fx_usdghs_avg"] = fx_avg.reindex(months)
panel["fx_usdghs_eop"] = fx_eop.reindex(months)
# Policy rate: BoG MPC series only (2002M11+). The GSS column before 2002M11 refers to the
# earlier rediscount/prime-rate regime, so it is kept separately as a reference series and is
# never merged into the modelling variable.
panel["policy_rate"] = mpr_bog.reindex(months)
panel["policy_rate_gss_legacy"] = gss_mpr.reindex(months)
panel["tbill_91d"] = tbill.reindex(months)
panel["m2_level_ghc"] = m2.reindex(months)
panel["m2_growth_yoy"] = (panel["m2_level_ghc"] / panel["m2_level_ghc"].shift(12) - 1) * 100
panel["fx_depreciation_yoy"] = (panel["fx_usdghs_avg"] / panel["fx_usdghs_avg"].shift(12) - 1) * 100

print(panel.shape)
panel.tail(12).round(2).to_string()
""")

code("""miss = pd.DataFrame({
    "first_obs": panel.apply(lambda s: s.first_valid_index()),
    "last_obs": panel.apply(lambda s: s.last_valid_index()),
    "n_obs": panel.notna().sum(),
    "n_missing": panel.isna().sum(),
    "pct_missing": (panel.isna().mean() * 100).round(1),
})
miss.to_csv(PROCESSED / "panel_missingness.csv", encoding="utf-8-sig")
print(miss.to_string())
""")

md("""### Complete-case sample sizes

The table shows how many months are available when all variables in a candidate feature set
must be observed. This is the evidence used in the forecasting-horizon assessment; it is a
coverage calculation only, not a model result.""")
code("""sets = {
    "CPI only (headline)": ["headline_inflation_yoy"],
    "CPI + FX": ["headline_inflation_yoy", "fx_usdghs_avg"],
    "CPI + FX + policy rate": ["headline_inflation_yoy", "fx_usdghs_avg", "policy_rate"],
    "CPI + FX + policy rate + T-bill": ["headline_inflation_yoy", "fx_usdghs_avg", "policy_rate", "tbill_91d"],
    "CPI + FX + policy rate + T-bill + M2": ["headline_inflation_yoy", "fx_usdghs_avg", "policy_rate", "tbill_91d", "m2_level_ghc"],
    "CPI + PPI": ["headline_inflation_yoy", "ppi_inflation_yoy"],
    "Full set incl. PPI": ["headline_inflation_yoy", "ppi_inflation_yoy", "fx_usdghs_avg", "policy_rate", "tbill_91d", "m2_level_ghc"],
}
rows = []
for name, cols in sets.items():
    sub = panel[cols].dropna()
    rows.append({"feature_set": name, "n_months": len(sub),
                 "first": sub.index.min() if len(sub) else None,
                 "last": sub.index.max() if len(sub) else None})
cc = pd.DataFrame(rows)
cc.to_csv(PROCESSED / "panel_complete_cases.csv", index=False, encoding="utf-8-sig")
print(cc.to_string(index=False))
""")

md("""## 4. Save outputs""")
code("""out = panel.copy()
out.insert(0, "date", out.index.to_timestamp())
out.to_csv(PROCESSED / "ghana_monthly_analysis_panel.csv", index=False, encoding="utf-8-sig")

cpi_out = cpi.copy()
cpi_out.insert(0, "date", cpi_out.index.to_timestamp())
cpi_out.to_csv(PROCESSED / "cpi_monthly.csv", index=False, encoding="utf-8-sig")

ind = panel[["ppi_all_index", "ppi_inflation_yoy", "ppi_inflation_mom",
             "fx_usdghs_avg", "fx_usdghs_eop", "policy_rate", "tbill_91d",
             "m2_level_ghc", "m2_growth_yoy"]].copy()
ind.insert(0, "date", ind.index.to_timestamp())
ind.to_csv(PROCESSED / "indicators_monthly.csv", index=False, encoding="utf-8-sig")
print("saved:", [p.name for p in sorted(PROCESSED.glob("*.csv"))])
""")

code("""dictionary = pd.DataFrame([
    ("date", "calendar month (first day of month)", "YYYY-MM-DD", "Panel key; monthly frequency"),
    ("cpi_all_index", "All products CPI, Ghana", "index, 2021=100 (chain-linked)", "GSS StatsBank; BoG republication for 2026M02+"),
    ("cpi_food_index", "Food CPI", "index, 2021=100 (chain-linked)", "GSS StatsBank; BoG republication for 2026M02+"),
    ("cpi_nonfood_index", "Non-food CPI", "index, 2021=100 (chain-linked)", "GSS to 2020M12; missing 2021M01-2025M09 (GSS block unusable: index duplicated from food); BoG republication 2025M10+"),
    ("headline_inflation_yoy", "Headline inflation", "percent, year-on-year", "PRIMARY TARGET. GSS; BoG republication 2026M02+"),
    ("headline_inflation_mom", "Headline inflation", "percent, month-on-month", "GSS; BoG republication 2026M02+"),
    ("food_inflation_yoy", "Food inflation", "percent, year-on-year", "GSS; BoG republication 2026M02+"),
    ("nonfood_inflation_yoy", "Non-food inflation", "percent, year-on-year", "Valid 1999M01-2020M12 and 2025M10+; missing 2021M01-2025M09"),
    ("ppi_all_index", "PPI, all industries", "index (linked series)", "GSS StatsBank"),
    ("ppi_inflation_yoy", "PPI inflation", "percent, year-on-year", "GSS StatsBank"),
    ("ppi_inflation_mom", "PPI inflation", "percent, month-on-month", "GSS StatsBank"),
    ("fx_usdghs_avg", "Interbank GHS/USD", "Ghana cedis per US dollar, monthly average", "GSS to 2024M08; BoG portal average 2024M09+"),
    ("fx_usdghs_eop", "Interbank GHS/USD", "Ghana cedis per US dollar, end of period", "BoG portal (2019M01+)"),
    ("policy_rate", "Monetary policy rate", "percent per annum", "BoG MPC decisions, month-end convention, 2002M11+; missing before 2002M11"),
    ("policy_rate_gss_legacy", "GSS policy-rate column", "percent per annum", "Reference only: pre-2003 values are the earlier rediscount/prime-rate regime; not used in modelling"),
    ("tbill_91d", "91-day Treasury bill rate", "percent per annum", "GSS to 2024M07; BoG Summary 2025M10+; gap 2024M08-2025M09"),
    ("m2_level_ghc", "Broad money (M2)", "Ghana cedis", "GSS to 2024M07; BoG Summary 2025M10+; gap 2024M08-2025M09"),
    ("m2_growth_yoy", "M2 growth", "percent, year-on-year", "Derived from m2_level_ghc (12-month difference)"),
    ("fx_depreciation_yoy", "Exchange-rate depreciation", "percent, year-on-year", "Derived from fx_usdghs_avg"),
], columns=["column", "definition", "units", "source_and_notes"])
dictionary.to_csv(PROCESSED / "panel_data_dictionary.csv", index=False, encoding="utf-8-sig")
print(dictionary.to_string(index=False))
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/02_build_monthly_panel.ipynb")
print("written", len(cells), "cells")
