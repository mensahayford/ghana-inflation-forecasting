"""Build Documentation/Dataset_Inventory.xlsx from the verified project files.

Every value is either read from Data/Processed (panel_missingness.csv,
validation_checks.csv, panel_data_dictionary.csv, panel_complete_cases.csv) or
recorded from the verified source inspection. Nothing is invented.
"""
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "Data" / "Processed"
OUT = ROOT / "Documentation" / "Dataset_Inventory.xlsx"

GSS = "Ghana Statistical Service (GSS), StatsBank PxWeb API"
BOG = "Bank of Ghana (BoG)"

datasets = [
    dict(
        id="RAW-01",
        name="Consumer Price Index and Inflation (all products and 15 sub-products)",
        original_filename="GSS_CPI_StatsBank_full_1998_2026.csv",
        source_organisation=GSS,
        source_url=("https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/"
                    "Prices%20and%20Inflation/cpi.px"),
        download_date="2026-11-30",
        file_format="CSV (PxWeb API export, unmodified)",
        records=16176,
        columns="Indicator, Month, Region, Product, All sources, Local, Import",
        date_range="1998M01-2026M01 (337 months)",
        frequency="Monthly",
        missing_values="32,220 cells (Local/Import are only populated for 'All products')",
        duplicates="0 duplicate (Indicator, Month, Product) keys",
        quality_issues=("Non-food index duplicated from the food index from 2021M01; published "
                        "non-food rate inconsistent with headline and food from 2021M02"),
        validation_status="VALIDATED for headline and food; non-food EXCLUDED 2021M01-2026M01",
        suitability=("PRIMARY SOURCE for the prediction target (headline inflation) and for food "
                     "inflation; 16 products available for supplementary analysis"),
        processing_required=("Reshape to monthly wide format; extend headline/food with the BoG "
                             "Summary for 2026M02-2026M10"),
        location="Data/Raw/",
    ),
    dict(
        id="RAW-02",
        name="Producer Price Index (11 industries, index and growth rates)",
        original_filename="GSS_PPI_StatsBank_2006_2026.csv",
        source_organisation=GSS,
        source_url=("https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/"
                    "Prices%20and%20Inflation/ppi.px"),
        download_date="2026-11-30",
        file_format="CSV (PxWeb API export, unmodified)",
        records=242,
        columns="34 columns: Month, 11 index series, 11 y/y series, 11 m/m series",
        date_range="2006M09-2026M10 (242 months)",
        frequency="Monthly",
        missing_values="3,059 cells; industry series introduced later (headline complete)",
        duplicates="0 duplicate months",
        quality_issues="Some industry indices start later than 2006M09",
        validation_status="VALIDATED: published y/y reproduced from the index (max 0.6 pp)",
        suitability="SUPPORTING INDICATOR: headline PPI only",
        processing_required="Keep the 'All industries' index, y/y and m/m columns",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-03",
        name="Exchange rates (interbank and forex bureau, USD/GBP/EUR)",
        original_filename="GSS_ExchangeRates_StatsBank_1972_2024.csv",
        source_organisation=GSS,
        source_url=("https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/"
                    "External%20Sector/exchange_rates.px"),
        download_date="2026-11-30",
        file_format="CSV (PxWeb API export, unmodified)",
        records=627,
        columns=("Month, Interbank USD, Interbank GBP, Interbank EUR, "
                 "Forex Bureau USD, Forex Bureau GBP, Forex Bureau EUR"),
        date_range="1972M06-2024M08 (627 months)",
        frequency="Monthly",
        missing_values="1,312 cells (EUR starts 1999; forex bureau series start later)",
        duplicates="0 duplicate months",
        quality_issues="Series ends 2024M08",
        validation_status=("VALIDATED: interbank USD average matches the BoG portal in 68 overlapping "
                           "months, max difference 0.01 GHS"),
        suitability="SUPPORTING INDICATOR: GHS/USD monthly average",
        processing_required="Extend with the BoG portal monthly average for 2024M09-2026M10",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-04",
        name="Interest rates (lending, reference, interbank, policy, savings, 91-day bill)",
        original_filename="GSS_InterestRates_StatsBank_1971_2024.csv",
        source_organisation=GSS,
        source_url=("https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/"
                    "Monetary%20and%20Financial%20Sector/interest.px"),
        download_date="2026-11-30",
        file_format="CSV (PxWeb API export, unmodified)",
        records=643,
        columns=("Month, Average lending rate, Ghana reference rate, Interbank weighted average rate, "
                 "Monetary policy rate, Savings deposits rate, Treasury bill rate (91-day)"),
        date_range="1971M01-2024M07 (643 months)",
        frequency="Monthly",
        missing_values="1,623 cells (mainly the Ghana reference rate before 2002)",
        duplicates="0 duplicate months",
        quality_issues=("The 'Monetary policy rate' column uses a start-of-month convention and its "
                        "pre-2003 values describe the earlier rediscount/prime-rate regime"),
        validation_status=("VALIDATED as a reference: matches the BoG MPC table in 252/261 months; "
                           "9 months differ by 1-3 pp because of the timing convention"),
        suitability=("SUPPORTING INDICATOR: 91-day bill (policy rate taken from the BoG MPC table "
                     "instead)"),
        processing_required="Extend the 91-day bill with the BoG Summary for 2025M10-2026M10",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-05",
        name="Monetary aggregates (M1, M2, credit breakdown)",
        original_filename="GSS_Monetary_StatsBank_1999_2024.csv",
        source_organisation=GSS,
        source_url=("https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/"
                    "Monetary%20and%20Financial%20Sector/monetary.px"),
        download_date="2026-11-30",
        file_format="CSV (PxWeb API export, unmodified)",
        records=307,
        columns="Month + 16 monetary series (M1, M2, currency outside banks, credit by sector)",
        date_range="1999M01-2024M07 (307 months)",
        frequency="Monthly",
        missing_values="2 cells",
        duplicates="0 duplicate months",
        quality_issues="Values are in Ghana cedis (not millions); series ends 2024M07",
        validation_status="VALIDATED internally; recent extension has no overlap with BoG",
        suitability="SUPPORTING INDICATOR: broad money (M2) level and growth",
        processing_required=("Convert the BoG Summary M2 column from billions to cedis; leave the "
                             "2024M08-2025M09 gap missing"),
        location="Data/Raw/",
    ),
    dict(
        id="RAW-06",
        name="BoG Database Portal - exchange rates (wpDataTables)",
        original_filename="BoG_Exchange_Rates_monthly.json / .csv",
        source_organisation=BOG,
        source_url="https://www.bog.gov.gh/economic-data/exchange-rate/",
        download_date="2026-11-30",
        file_format="JSON (untouched server response) + long CSV",
        records=576,
        columns="Year, Variable, Month, Value (6 variables)",
        date_range="2019-2026 (portal default filter)",
        frequency="Monthly",
        missing_values="None in the returned rows",
        duplicates="0",
        quality_issues=("The portal applies a server-side default period filter, so this is NOT the "
                        "full historical series"),
        validation_status="VALIDATED against GSS over 68 months (max difference 0.01 GHS)",
        suitability="USED for the exchange-rate extension 2024M09-2026M10 and for the end-of-period rate",
        processing_required="Reshape to month-end periods; select the 'Month Average' and 'End Period' US dollar rows",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-07",
        name="BoG Database Portal - interest rates (wpDataTables)",
        original_filename="BoG_Interest_Rates_monthly.json / .csv",
        source_organisation=BOG,
        source_url="https://www.bog.gov.gh/economic-data/interest-rates/",
        download_date="2026-11-30",
        file_format="JSON (untouched server response) + long CSV",
        records=4452,
        columns="Year, Variable, Month, Value (13 variables)",
        date_range="1971-2023, plus a spurious Year=0 block duplicating 2022",
        frequency="Monthly",
        missing_values="Not applicable (long format)",
        duplicates="A Year=0 block duplicates 2022",
        quality_issues="Server-side default filter; spurious Year=0 rows",
        validation_status="INSPECTED; not used in the panel",
        suitability="NOT USED (GSS interest table plus the BoG MPC table are preferred)",
        processing_required="None",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-08",
        name="BoG Database Portal - monetary survey (wpDataTables)",
        original_filename="BoG_Monetary_Survey_monthly.json / .csv",
        source_organisation=BOG,
        source_url="https://www.bog.gov.gh/economic-data/monetary-survey/",
        download_date="2026-11-30",
        file_format="JSON (untouched server response) + long CSV",
        records=5400,
        columns="Year, Variable, Month, Value (18 variables)",
        date_range="2000-2023 (portal default filter)",
        frequency="Monthly",
        missing_values="Not applicable (long format)",
        duplicates="0",
        quality_issues="Server-side default filter truncates the history",
        validation_status="INSPECTED; not used in the panel",
        suitability="NOT USED (GSS monetary table is the long-history source)",
        processing_required="None",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-09",
        name="Monetary Policy Rate - MPC decisions",
        original_filename="BoG_Policy_Rate_MPC_Decisions_2002_2026.csv",
        source_organisation=BOG,
        source_url="https://www.bog.gov.gh/monetary-policy/policy-rate-trends/",
        download_date="2026-11-30",
        file_format="CSV extracted from the page's wpDataTable",
        records=133,
        columns="Meeting_No, MPC_Dates, Effective_Date, Policy_Rate_Percent",
        date_range="2002-11-21 to 2026-09-24 (132 distinct meetings)",
        frequency="Event-based (about 6 meetings per year)",
        missing_values="0",
        duplicates=("Meeting_No 107 appears twice (July 2022 and the August 2022 emergency meeting); "
                    "both are genuine"),
        quality_issues=("Meeting 127 (November 2025) carries the impossible effective date "
                        "'18 Sep 2025'; re-dated to 26 Nov 2025 using the BoG Summary as evidence"),
        validation_status=("VALIDATED: reproduces the BoG Summary policy rate exactly in 13/13 months"),
        suitability="PRIMARY SOURCE for the monetary policy rate",
        processing_required="Convert to a monthly series using the month-end convention",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-10",
        name="BoG policy-rate page snapshot (audit copy)",
        original_filename="BoG_PolicyRateTrends_page_snapshot.html",
        source_organisation=BOG,
        source_url="https://www.bog.gov.gh/monetary-policy/policy-rate-trends/",
        download_date="2026-11-30",
        file_format="HTML snapshot",
        records="n/a",
        columns="n/a",
        date_range="Page as at 2026-11-30",
        frequency="n/a",
        missing_values="n/a",
        duplicates="n/a",
        quality_issues="Static snapshot for audit only",
        validation_status="Used to confirm the source of RAW-09",
        suitability="AUDIT EVIDENCE only",
        processing_required="None",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-11",
        name="Summary of Economic and Financial Data, November 2026",
        original_filename="BoG_Summary_Economic_Financial_Data_Nov2026.pdf",
        source_organisation=BOG,
        source_url=("https://www.bog.gov.gh/wp-content/uploads/2026/11/"
                    "Summary-of-Economic-and-Financial-Data-November-2026-1.pdf"),
        download_date="2026-11-30",
        file_format="PDF (1,201,990 bytes, verified 2026-12-01)",
        records="13 months x 9 price series + rates and money tables",
        columns="CPI index and inflation (all/food/non-food), MPR, 91-day bill, M2 and other sections",
        date_range="2025M10-2026M10",
        frequency="Monthly (rolling 13 months)",
        missing_values="0",
        duplicates="0",
        quality_issues=("Rolling publication: only 13 months per issue; earlier issues would be "
                        "needed to rebuild a longer series"),
        validation_status=("VALIDATED: headline and food CPI match GSS exactly; MPR matches the MPC "
                           "table exactly"),
        suitability=("USED to extend headline/food/non-food CPI, the 91-day bill and M2 to 2026M10"),
        processing_required="Parsed by Research/scripts/parse_bog_summary.py and parse_bog_rates_money.py",
        location="Data/Raw/",
    ),
    dict(
        id="RAW-12",
        name="BoG Summary November 2026 - extracted text",
        original_filename="BoG_Summary_Nov2026_text.txt",
        source_organisation=BOG + " (derived from RAW-11)",
        source_url="(same PDF as RAW-11)",
        download_date="2026-11-30",
        file_format="Plain text",
        records="n/a",
        columns="n/a",
        date_range="2025M10-2026M10",
        frequency="n/a",
        missing_values="n/a",
        duplicates="n/a",
        quality_issues="Text extraction can reorder cells; used only for manual verification",
        validation_status="Reference for the PDF parsers",
        suitability="AUDIT EVIDENCE only",
        processing_required="None",
        location="Data/Reference/",
    ),
    dict(
        id="PRC-01",
        name="Monthly CPI and inflation (analysis series)",
        original_filename="cpi_monthly.csv",
        source_organisation="Derived from RAW-01 and RAW-11",
        source_url="(see RAW-01, RAW-11)",
        download_date="2026-12-01 (generated)",
        file_format="CSV (UTF-8 with BOM)",
        records=346,
        columns=("date, cpi_all_index, cpi_food_index, cpi_nonfood_index, headline_inflation_yoy, "
                 "headline_inflation_mom, food_inflation_yoy, nonfood_inflation_yoy, cpi_source, "
                 "nonfood_status"),
        date_range="1998M01-2026M10",
        frequency="Monthly",
        missing_values="Non-food 57 months; headline/food 12 months (1998)",
        duplicates="0",
        quality_issues="Documented in Data_Quality_Report.md",
        validation_status="VALIDATED",
        suitability="Analysis-ready CPI block",
        processing_required="None",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-02",
        name="Monthly analysis panel (all variables)",
        original_filename="ghana_monthly_analysis_panel.csv",
        source_organisation="Derived from RAW-01 to RAW-11",
        source_url="(see Source_Register.md)",
        download_date="2026-12-01 (generated)",
        file_format="CSV (UTF-8 with BOM)",
        records=346,
        columns="19 columns: date + 18 variables (see the Variables sheet)",
        date_range="1998M01-2026M10",
        frequency="Monthly",
        missing_values="See the Coverage sheet; no value is imputed",
        duplicates="0",
        quality_issues="Gaps documented per column",
        validation_status="VALIDATED (see validation_checks.csv)",
        suitability="PRIMARY ANALYSIS DATASET for the next stage",
        processing_required="None",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-03",
        name="Supporting indicators only",
        original_filename="indicators_monthly.csv",
        source_organisation="Derived from RAW-02 to RAW-11",
        source_url="(see Source_Register.md)",
        download_date="2026-12-01 (generated)",
        file_format="CSV (UTF-8 with BOM)",
        records=346,
        columns=("date, ppi_all_index, ppi_inflation_yoy, ppi_inflation_mom, fx_usdghs_avg, "
                 "fx_usdghs_eop, policy_rate, tbill_91d, m2_level_ghc, m2_growth_yoy"),
        date_range="1998M01-2026M10",
        frequency="Monthly",
        missing_values="See panel_missingness.csv",
        duplicates="0",
        quality_issues="Documented",
        validation_status="VALIDATED where an overlap exists",
        suitability="Convenience extract of the indicator block",
        processing_required="None",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-04",
        name="BoG Summary price table (parsed)",
        original_filename="BoG_Summary_Nov2026_price_table.csv",
        source_organisation="Derived from RAW-11",
        source_url="(same PDF as RAW-11)",
        download_date="2026-12-01 (generated)",
        file_format="CSV long format",
        records=117,
        columns="month, group, series, value",
        date_range="2025M10-2026M10",
        frequency="Monthly",
        missing_values="0",
        duplicates="0",
        quality_issues="None found; values cross-checked against the PDF text",
        validation_status="VALIDATED",
        suitability="Source of the CPI extension",
        processing_required="None",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-05",
        name="BoG Summary rates and money table (parsed)",
        original_filename="BoG_Summary_Nov2026_rates_money.csv",
        source_organisation="Derived from RAW-11",
        source_url="(same PDF as RAW-11)",
        download_date="2026-12-01 (generated)",
        file_format="CSV",
        records=13,
        columns="month, mpr, tbill_91d, m2_billion_ghc",
        date_range="2025M10-2026M10",
        frequency="Monthly",
        missing_values="0",
        duplicates="0",
        quality_issues="None found; MPR matches the MPC table exactly",
        validation_status="VALIDATED",
        suitability="Source of the T-bill and M2 extension",
        processing_required="M2 must be multiplied by 1e9 to obtain cedis",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-06",
        name="Validation register",
        original_filename="validation_checks.csv",
        source_organisation="Generated by Notebooks/03_validation_and_coverage.ipynb",
        source_url="n/a",
        download_date="2026-12-01 (generated)",
        file_format="CSV",
        records=24,
        columns="check, detail, verdict",
        date_range="n/a",
        frequency="n/a",
        missing_values="n/a",
        duplicates="n/a",
        quality_issues="n/a",
        validation_status="Machine-readable audit trail",
        suitability="Evidence for the data-quality report",
        processing_required="None",
        location="Data/Processed/",
    ),
    dict(
        id="PRC-07",
        name="Non-food reconstruction (DERIVED, not official)",
        original_filename="nonfood_reconstruction_derived.csv",
        source_organisation="Derived from GSS headline and food inflation",
        source_url="n/a",
        download_date="2026-12-01 (generated)",
        file_format="CSV",
        records=57,
        columns="month, nonfood_inflation_yoy_derived, method, status",
        date_range="2021M01-2025M09",
        frequency="Monthly",
        missing_values="0",
        duplicates="0",
        quality_issues=("Derived, not an official observation; validated out-of-sample against the "
                        "BoG republication (max 0.36 pp)"),
        validation_status="DERIVED - requires supervisor approval before use",
        suitability="OPTIONAL gap-filling for non-food analysis only",
        processing_required="Merge into the panel only if explicitly approved",
        location="Data/Processed/",
    ),
]

df_datasets = pd.DataFrame(datasets)

variables = pd.read_csv(PROC / "panel_data_dictionary.csv", encoding="utf-8-sig")
variables.insert(0, "in_panel", True)

missing = pd.read_csv(PROC / "panel_missingness.csv", encoding="utf-8-sig")
validation = pd.read_csv(PROC / "validation_checks.csv", encoding="utf-8-sig")
complete = pd.read_csv(PROC / "panel_complete_cases.csv", encoding="utf-8-sig")

sources = pd.DataFrame([
    ("GSS StatsBank API root", "https://statsbank.statsghana.gov.gh/api/v1/en", "2026-12-01",
     "CPI, PPI, exchange rates, interest rates, monetary data"),
    ("BoG Summary Nov-2026 (PDF)", "https://www.bog.gov.gh/wp-content/uploads/2026/11/"
     "Summary-of-Economic-and-Financial-Data-November-2026-1.pdf", "2026-12-01",
     "Official republication of CPI; MPR, 91-day bill, M2 (13 months)"),
    ("BoG exchange-rate portal", "https://www.bog.gov.gh/economic-data/exchange-rate/", "2026-12-01",
     "Monthly average and end-of-period exchange rates (2019-2026 returned)"),
    ("BoG interest-rate portal", "https://www.bog.gov.gh/economic-data/interest-rates/", "2026-12-01",
     "Interest rates (truncated by the server-side filter)"),
    ("BoG monetary-survey portal", "https://www.bog.gov.gh/economic-data/monetary-survey/", "2026-12-01",
     "Monetary survey (truncated by the server-side filter)"),
    ("BoG policy-rate trends", "https://www.bog.gov.gh/monetary-policy/policy-rate-trends/", "2026-12-01",
     "All MPC decisions, 2002-2026"),
    ("GSS legacy file paths", "https://www.statsghana.gov.gh/gssmain/...", "2026-11-30",
     "HTTP 404 - not usable"),
], columns=["source", "url", "verified_on", "content"])

with pd.ExcelWriter(OUT, engine="openpyxl") as xl:
    df_datasets.to_excel(xl, sheet_name="Datasets", index=False)
    variables.to_excel(xl, sheet_name="Variables", index=False)
    validation.to_excel(xl, sheet_name="Validation", index=False)
    missing.to_excel(xl, sheet_name="Coverage", index=False)
    complete.to_excel(xl, sheet_name="Complete cases", index=False)
    sources.to_excel(xl, sheet_name="Sources", index=False)

    wb = xl.book
    head_fill = PatternFill("solid", fgColor="1F3864")
    head_font = Font(color="FFFFFF", bold=True)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for cell in ws[1]:
            cell.fill = head_fill
            cell.font = head_font
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        for i, col in enumerate(ws.iter_cols(min_row=1, max_row=1), start=1):
            values = [str(c.value) for c in col if c.value]
            width = max((len(v) for v in values), default=10)
            ws.column_dimensions[get_column_letter(i)].width = min(max(12, width + 2), 60)
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.auto_filter.ref = ws.dimensions

print("written", OUT)
print("sheets:", [ws.title for ws in wb.worksheets])
print("datasets:", len(df_datasets), "| variables:", len(variables),
      "| validation checks:", len(validation))
