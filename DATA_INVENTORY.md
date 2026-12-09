# DATA INVENTORY

**Project:** Ghana Inflation Analysis and Forecasting
**Last updated:** 2026-12-09
**Machine-readable version:** `Documentation/Dataset_Inventory.xlsx` (sheets: Datasets, Variables,
Validation, Coverage, Complete cases, Sources)

Status vocabulary:

* **DOWNLOADED** - file stored, not yet inspected.
* **INSPECTED** - opened and understood, not yet validated.
* **VALIDATED** - checked against its own documentation and/or a second official source.
* **ANALYSIS-READY** - validated and used to build the analysis panel.
* **DERIVED** - computed from validated data, not an official observation.

---

## A. Raw datasets (immutable, `Data/Raw/`)

### RAW-01 - GSS Consumer Price Index and Inflation

| Field | Value |
|---|---|
| Original filename | `GSS_CPI_StatsBank_full_1998_2026.csv` |
| Source | Ghana Statistical Service, StatsBank PxWeb API |
| URL | `https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/Prices%20and%20Inflation/cpi.px` |
| Download date | 2026-11-30 |
| File format | CSV (API export, unmodified) |
| Records | 16,176 rows x 7 columns |
| Columns | `Indicator, Month, Region, Product, All sources, Local, Import` |
| Content | 3 indicators (CPI index, y/y inflation, m/m inflation) x 16 products x 337 months |
| Date range | 1998M01-2026M01 (337 consecutive months) |
| Frequency | Monthly |
| Missing values | 32,220 cells (the `Local`/`Import` split exists only for the "All products" row) |
| Duplicate records | 0 duplicate `(Indicator, Month, Product)` keys |
| Quality issues | **Non-food index duplicated from the food index from 2021M01**; published non-food rate inconsistent with headline and food from 2021M02 |
| Validation status | **VALIDATED** for headline and food (internally consistent; matches BoG exactly on the overlap). Non-food **EXCLUDED** 2021M01-2026M01 |
| Suitable for the research | **Yes** - primary source for the prediction target and for food inflation; 16 COICOP products available for supplementary analysis |
| Additional processing | Reshape to monthly wide format; extend headline/food with the BoG Summary for 2026M02-2026M10 |

### RAW-02 - GSS Producer Price Index

| Field | Value |
|---|---|
| Original filename | `GSS_PPI_StatsBank_2006_2026.csv` |
| Source / URL | GSS StatsBank, `.../Prices%20and%20Inflation/ppi.px` |
| Download date | 2026-11-30 |
| File format | CSV (API export, unmodified) |
| Records | 242 rows x 34 columns |
| Columns | `Month` + 11 index series + 11 y/y series + 11 m/m series |
| Date range | 2006M09-2026M10 (242 months) |
| Frequency | Monthly |
| Missing values | 3,059 cells (industry series introduced later; the "All industries" series is complete) |
| Duplicate records | 0 duplicate months |
| Quality issues | Some industry indices start after 2006M09 |
| Validation status | **VALIDATED** - published y/y reproduced from the index (max 0.6 pp, consistent with 1-decimal rounding) |
| Suitable for the research | **Yes**, as a supporting indicator (headline PPI only) |
| Additional processing | Keep `Producer Price Index All industries`, `Year-on-year PPI change (%) All industries`, `Month-on-month PPI change (%) All industries` |

### RAW-03 - GSS Exchange Rates

| Field | Value |
|---|---|
| Original filename | `GSS_ExchangeRates_StatsBank_1972_2024.csv` |
| Source / URL | GSS StatsBank, `.../External%20Sector/exchange_rates.px` |
| Download date | 2026-11-30 |
| File format | CSV (API export, unmodified) |
| Records | 627 rows x 7 columns |
| Columns | `Month`, interbank USD/GBP/EUR, forex bureau USD/GBP/EUR |
| Date range | 1972M06-2024M08 (627 months) |
| Frequency | Monthly |
| Missing values | 1,312 cells (EUR starts 1999; forex bureau series start later) |
| Duplicate records | 0 |
| Quality issues | Series ends 2024M08 |
| Validation status | **VALIDATED** - interbank USD average matches the BoG portal in 68 overlapping months, max difference 0.01 GHS |
| Suitable for the research | **Yes** - GHS/USD monthly average |
| Additional processing | Extend with the BoG portal average for 2024M09-2026M10 |

### RAW-04 - GSS Interest Rates

| Field | Value |
|---|---|
| Original filename | `GSS_InterestRates_StatsBank_1971_2024.csv` |
| Source / URL | GSS StatsBank, `.../Monetary%20and%20Financial%20Sector/interest.px` |
| Download date | 2026-11-30 |
| File format | CSV (API export, unmodified) |
| Records | 643 rows x 7 columns |
| Columns | `Month`, average lending rate, Ghana reference rate, interbank weighted average, monetary policy rate, savings deposits rate, 91-day Treasury bill rate |
| Date range | 1971M01-2024M07 (643 months) |
| Frequency | Monthly |
| Missing values | 1,623 cells (mainly the Ghana reference rate before 2002) |
| Duplicate records | 0 |
| Quality issues | The "Monetary policy rate" column uses a start-of-month convention and its pre-2003 values describe the earlier rediscount/prime-rate regime |
| Validation status | **VALIDATED** as a reference - matches the BoG MPC table in 252/261 months; 9 months differ by 1-3 pp because of the timing convention |
| Suitable for the research | **Yes** for the 91-day bill; the policy rate is taken from the BoG MPC table instead |
| Additional processing | Extend the 91-day bill with the BoG Summary for 2025M10-2026M10 |

### RAW-05 - GSS Monetary Aggregates

| Field | Value |
|---|---|
| Original filename | `GSS_Monetary_StatsBank_1999_2024.csv` |
| Source / URL | GSS StatsBank, `.../Monetary%20and%20Financial%20Sector/monetary.px` |
| Download date | 2026-11-30 |
| File format | CSV (API export, unmodified) |
| Records | 307 rows x 17 columns |
| Columns | `Month`, M1, M2, currency outside banks, total credit and credit by sector |
| Date range | 1999M01-2024M07 (307 months) |
| Frequency | Monthly |
| Missing values | 2 cells |
| Duplicate records | 0 |
| Quality issues | Values are in **Ghana cedis** (not millions); series ends 2024M07 |
| Validation status | **VALIDATED** internally; the recent extension has no overlap with the BoG Summary |
| Suitable for the research | **Yes** - broad money (M2) level and growth |
| Additional processing | Convert the BoG Summary M2 column from billions to cedis; leave the 2024M08-2025M09 gap missing |

### RAW-06 - BoG Database Portal: Exchange Rates

| Field | Value |
|---|---|
| Original filenames | `BoG_Exchange_Rates_monthly.json` (untouched response), `BoG_Exchange_Rates_monthly.csv` (long format) |
| Source / URL | Bank of Ghana, `https://www.bog.gov.gh/economic-data/exchange-rate/` |
| Download date | 2026-11-30 |
| File format | JSON + CSV |
| Records | 576 rows x 4 columns (`Year, Variable, Month, Value`), 6 variables |
| Date range | 2019-2026 (the portal's server-side default filter) |
| Frequency | Monthly |
| Missing values | None in the returned rows |
| Duplicate records | 0 |
| Quality issues | **Not the full historical series** - the portal applies a default period filter |
| Validation status | **VALIDATED** against GSS over 68 months (max 0.01 GHS) |
| Suitable for the research | **Yes** - used for the 2024M09-2026M10 extension and for the end-of-period rate |
| Additional processing | Reshape to month-end periods; select the US-dollar "Month Average" and "End Period" rows |

### RAW-07 - BoG Database Portal: Interest Rates

| Field | Value |
|---|---|
| Original filenames | `BoG_Interest_Rates_monthly.json`, `BoG_Interest_Rates_monthly.csv` |
| Source / URL | `https://www.bog.gov.gh/economic-data/interest-rates/` |
| Download date | 2026-11-30 |
| File format | JSON + CSV |
| Records | 4,452 rows, 13 variables |
| Date range | 1971-2023, plus a spurious `Year = 0` block that duplicates 2022 |
| Frequency | Monthly |
| Missing values | Not applicable (long format) |
| Duplicate records | The `Year = 0` block duplicates 2022 |
| Quality issues | Server-side default filter; spurious year-0 rows |
| Validation status | **INSPECTED** - not used in the panel |
| Suitable for the research | No (GSS interest table and the BoG MPC table are preferred) |
| Additional processing | None |

### RAW-08 - BoG Database Portal: Monetary Survey

| Field | Value |
|---|---|
| Original filenames | `BoG_Monetary_Survey_monthly.json`, `BoG_Monetary_Survey_monthly.csv` |
| Source / URL | `https://www.bog.gov.gh/economic-data/monetary-survey/` |
| Download date | 2026-11-30 |
| File format | JSON + CSV |
| Records | 5,400 rows, 18 variables |
| Date range | 2000-2023 (portal default filter) |
| Frequency | Monthly |
| Missing values | Not applicable (long format) |
| Duplicate records | 0 |
| Quality issues | Truncated history |
| Validation status | **INSPECTED** - not used in the panel |
| Suitable for the research | No (the GSS monetary table is the long-history source) |
| Additional processing | None |

### RAW-09 - BoG Monetary Policy Rate (MPC decisions)

| Field | Value |
|---|---|
| Original filename | `BoG_Policy_Rate_MPC_Decisions_2002_2026.csv` |
| Source / URL | `https://www.bog.gov.gh/monetary-policy/policy-rate-trends/` |
| Download date | 2026-11-30 |
| File format | CSV extracted from the page's wpDataTable |
| Records | 133 rows x 4 columns (`Meeting_No, MPC_Dates, Effective_Date, Policy_Rate_Percent`) |
| Date range | 21 Nov 2002 - 24 Sep 2026 (132 distinct meetings) |
| Frequency | Event-based (about six meetings per year) |
| Missing values | 0 |
| Duplicate records | `Meeting_No` 107 appears twice: 25 Jul 2022 (19.0%) and the **emergency meeting of 17 Aug 2022** (22.0%). Both are genuine |
| Quality issues | Meeting 127 (24-26 Nov 2025) carries the impossible effective date "18 Sep 2025" |
| Validation status | **VALIDATED** - reproduces the BoG Summary policy rate exactly in 13/13 months |
| Suitable for the research | **Yes** - primary source for the monetary policy rate |
| Additional processing | Month-end monthly conversion; correct meeting 127's effective date to 26 Nov 2025 (documented) |

### RAW-10 - BoG policy-rate page snapshot

| Field | Value |
|---|---|
| Original filename | `BoG_PolicyRateTrends_page_snapshot.html` |
| Source / URL | same page as RAW-09 |
| Download date | 2026-11-30 |
| File format | HTML |
| Purpose | Audit evidence: proves the values and the anomalous date come from the source page |
| Validation status | **INSPECTED** |
| Suitable for the research | No - audit only |

### RAW-11 - BoG Summary of Economic and Financial Data, November 2026

| Field | Value |
|---|---|
| Original filename | `BoG_Summary_Economic_Financial_Data_Nov2026.pdf` (1,201,990 bytes) |
| Source / URL | `https://www.bog.gov.gh/wp-content/uploads/2026/11/Summary-of-Economic-and-Financial-Data-November-2026-1.pdf` |
| Download date | 2026-11-30 (URL re-verified 2026-12-01: HTTP 200, same size) |
| File format | PDF |
| Content | CPI index and inflation (all/food/non-food), monetary policy rate, 91-day bill, M2 and other sections |
| Date range | 2025M10-2026M10 (13 rolling months) |
| Frequency | Monthly (rolling) |
| Missing values | 0 |
| Duplicate records | 0 |
| Quality issues | Only 13 months per issue; earlier issues would be needed to rebuild a longer series |
| Validation status | **VALIDATED** - headline and food CPI match GSS exactly; MPR matches the MPC table exactly |
| Suitable for the research | **Yes** - official extension source |
| Additional processing | Parsed by `Research/scripts/parse_bog_summary.py` and `parse_bog_rates_money.py` |

### RAW-12 - BoG Summary extracted text

| Field | Value |
|---|---|
| Original filename | `BoG_Summary_Nov2026_text.txt` (in `Data/Reference/`) |
| Source | text extraction of RAW-11 |
| Purpose | manual verification of the parsed tables |
| Validation status | **INSPECTED** |
| Suitable for the research | No - audit only |

---

## B. Processed datasets (`Data/Processed/`)

### PRC-01 - `cpi_monthly.csv` (ANALYSIS-READY)

346 rows x 10 columns: `date, cpi_all_index, cpi_food_index, cpi_nonfood_index,
headline_inflation_yoy, headline_inflation_mom, food_inflation_yoy, nonfood_inflation_yoy,
cpi_source, nonfood_status`. 1998M01-2026M10. Non-food missing for 57 months; headline/food missing
for the 12 months of 1998 (no 12-month lag yet). Built by notebook 02.

### PRC-02 - `ghana_monthly_analysis_panel.csv` (ANALYSIS-READY, PRIMARY)

346 rows x 19 columns - the main dataset for the next stage. See `panel_data_dictionary.csv` and the
Variables sheet of the Excel inventory. No value is imputed.

### PRC-03 - `indicators_monthly.csv` (ANALYSIS-READY)

346 rows x 10 columns: the indicator block only (`ppi_*`, `fx_*`, `policy_rate`, `tbill_91d`,
`m2_*`). Convenience extract.

### PRC-04 - `BoG_Summary_Nov2026_price_table.csv` (VALIDATED)

117 rows x 4 columns (`month, group, series, value`): 13 months x 9 price series parsed from the PDF.

### PRC-05 - `BoG_Summary_Nov2026_rates_money.csv` (VALIDATED)

13 rows x 4 columns (`month, mpr, tbill_91d, m2_billion_ghc`). M2 must be multiplied by 1e9 to obtain
cedis.

### PRC-06 - `validation_checks.csv` (VALIDATED)

24 rows x 3 columns (`check, detail, verdict`) - the machine-readable audit trail produced by
notebook 03.

### PRC-07 - `nonfood_reconstruction_derived.csv` (DERIVED - NOT OFFICIAL)

57 rows x 4 columns (`month, nonfood_inflation_yoy_derived, method, status`) covering
2021M01-2025M09. Validated out-of-sample against the BoG republication (max 0.36 pp). **Not part of
the analysis panel**; use requires approval (`DECISIONS.md` D-006).

### Other processed files

| File | Content |
|---|---|
| `coverage_summary.csv` | One-row-per-dataset coverage summary written by notebook 01 |
| `panel_data_dictionary.csv` | Column definitions, units and sources for the panel |
| `panel_missingness.csv` | Observed/missing counts and missing blocks per column |
| `panel_complete_cases.csv` | Complete-case sample size for seven candidate feature sets |

### Modelling-stage datasets (notebooks 04-06)

### PRC-08 - `feature_matrix.csv` (ANALYSIS-READY, MODELLING CONTRACT)

1,384 rows x 22 columns: 346 origins x 4 horizons. One row per (origin, horizon) with
`target_month`, `y_target`, `base_known`, `base_term`, `base_yoy`, the 14 point-in-time features,
and `usable_main`. Every feature is reproducible from data published by the origin month; this is
asserted by the truncation test in notebook 04 (0 mismatches). `base_term` is `NaN` at h=12 by
construction, because `CPI(t)` is unpublished at the origin.

### PRC-09 - `embargo_audit.csv` (AUDIT TRAIL)

786 rows: for every horizon and every month from 2010M01, the number of training pairs whose target
was published by that origin, the last admissible training target, and the `evaluable` flag.

### PRC-10 - `publication_lags.csv` (REFERENCE)

5 rows: the lag assumption for each source series (CPI 1 month, food 1, CPI index 1, FX 0, policy 0)
with the justification. Any new feature must be checked against this file.

### PRC-11 - `forecast_log.csv` (PRIMARY MODELLING EVIDENCE)

7,290 rows x 10 columns: `model, horizon, origin, target_month, y_true, y_hat, n_train, error,
abs_error, sq_error`. Every forecast from notebooks 05, including the ones that performed badly.

### PRC-12 - `forecast_scoreboard.csv` (HEADLINE RESULT)

37 rows: MAE, RMSE, relative MAE against persistence, mean error and the Diebold-Mariano statistic
and p-value, for every model and horizon.

### PRC-13 - `scoreboard_by_regime.csv` (ROBUSTNESS)

MAE relative to persistence for five models, split into 2010-2019, 2020-2021 pandemic, 2022-2023
crisis and 2024-2026 disinflation, by horizon.

### PRC-14 - `lookahead_benchmark_comparison.csv` (METHODOLOGICAL FINDING)

4 rows: the persistence MAE computed with `y(t-1)` (correct) and with `y(t)` (look-ahead), and the
percentage by which the look-ahead version understates the error. Basis of `DECISIONS.md` D-020.

### Completion-stage datasets (notebooks 07-08)

These are derived from the verified panel and forecast log. None introduces a new observation or
fills a gap; they are descriptive statistics, robustness tables and BI exports of existing evidence.

| File (in `Data/Processed/`) | Rows / shape | Content | Notebook |
|---|---|---|---|
| `descriptive_statistics.csv` | 8 series | n, mean, SD, min, quartiles, median, max, skew, kurtosis per panel series | 07 |
| `inflation_by_period.csv` | 5 periods | Mean headline and food inflation per regime | 07 |
| `stationarity_tests.csv` | 7 series | ADF and KPSS statistic, p-value and conclusion | 07 |
| `persistence_ar1.csv` | 1 | AR(1) coefficient, Newey-West SE, t-stat, half-life, n | 07 |
| `acf_inflation.csv` | lags 0-36 | Autocorrelation of headline inflation, with the 95% band | 07 |
| `comovement_correlations.csv` | indicator x transform | Correlation in levels and in 12-month changes | 07 |
| `cross_correlation_fx.csv` | lags -12..+12 | Headline inflation vs FX depreciation, peak at FX lead +3 (r = 0.798) | 07 |
| `error_distribution.csv` | 15 (model x horizon) | MAE, RMSE, bias, p05/p25/median/p75/p95, share within 1/2/3 pp | 07 |
| `robustness_later_start.csv` | 4 horizons x models | MAE, relative MAE and DM p-value on the 2015M01+ window | 07 |
| `robustness_directional_accuracy.csv` | models x horizons | Hit rate against `y(t-1)`, ties and decided counts | 07 |
| `robustness_error_by_year.csv` | long format | Year-by-year error relative to persistence | 07 |
| `robustness_yearly_summary.csv` | models x horizons | Number of years won / lost | 07 |
| `robustness_scale_free.csv` | models x horizons | MASE against the in-sample naive scale | 07 |
| `verification_results.csv` | 71 checks | Release-gate results written by `verify_outputs.py` | - |

All values are computed from the same panel and forecast log used by notebooks 01-06. The four
robustness checks (later start, directional accuracy, error stability, scale-free error) were
pre-declared in `DECISIONS.md` D-024 and are not used to select the headline result.

---

## D. Business-intelligence exports (`Data/BI/`)

A documented star schema built by notebook 08 from the verified processed files. It contains no new
data: every fact table is a reshape or aggregation of the panel, the forecast log or the robustness
tables. **No `.pbix` exists** (`DECISIONS.md` D-023); see `Documentation/PowerBI_Implementation_Guide.md`.

| Table | Grain | Rows |
|---|---|---|
| `dim_date.csv` | one month, 1998M01-2026M12 | 348 |
| `dim_regime.csv` | one descriptive regime | 5 |
| `dim_model.csv` | one model | 10 |
| `dim_horizon.csv` | one horizon (with claim level) | 4 |
| `dim_indicator.csv` | one panel series | 18 |
| `dim_quality.csv` | one quality status | 4 |
| `fact_inflation_monthly.csv` | month | 346 |
| `fact_indicators_monthly.csv` | month x indicator | 3,042 |
| `fact_coverage_monthly.csv` | month x indicator | 6,228 |
| `fact_forecast_results.csv` | one forecast | 7,290 |
| `fact_scoreboard.csv` | horizon x model | 37 |
| `fact_regime_scoreboard.csv` | regime x horizon x model | 76 |
| `fact_lookahead.csv` | horizon | 4 |
| `fact_error_distribution.csv` | horizon x model | 15 |
| `fact_robustness.csv` | check x horizon x model x year x metric | 1,052 |
| `fact_diagnostics.csv` | diagnostic x series x lag | 41 |
| `fact_correlations.csv` | pair or lag | 55 |

Supporting files: `data_dictionary.csv` (124 column entries), `manifest.csv` (17 tables with grains
and row counts), `relationships.csv` (20 relationships) and `_validation.csv` (71 checks, all PASS).
The non-food 57-month gap is preserved as 57 nulls inside coverage; it is never bridged.

---

## E. Figures (`Documentation/figures/`)

| File | Content |
|---|---|
| `coverage_timeline.png` | Observation spans per series, 1998M01-2026M10 |
| `missingness_heatmap.png` | Availability heatmap (dark = observed) |
| `nonfood_defect.png` | Published vs implied non-food inflation, showing the 2021-2025 defect |
| `fig_skill_by_horizon.png` | Forecast error relative to persistence, by horizon and model (notebook 06) |
| `fig_forecast_vs_actual.png` | Actual vs persistence vs ridge, 1- and 3-month-ahead, 2018 onwards |
| `fig_error_by_regime.png` | Error relative to persistence by inflation regime, at 1 and 3 months |
| `fig_inflation_history.png` | Headline, food and non-food inflation with regime shading, 1999M01-2026M10 (notebook 07) |
| `fig_acf_inflation.png` | Autocorrelation of headline inflation up to lag 36 (notebook 07) |
| `fig_comovement.png` | Inflation vs FX depreciation, policy rate and PPI (notebook 07) |
| `fig_error_distribution.png` | Forecast error distributions by model at h=1 and h=6 (notebook 07) |
| `fig_error_by_year.png` | Error relative to persistence by target year (notebook 07) |

---

## F. Summary of what can and cannot be used

| Variable | Usable months | Gap | Use |
|---|---|---|---|
| Headline inflation | 334 | none after 1999M01 | **primary target** |
| CPI index | 346 | none | derived measures |
| Food inflation | 334 | none | supporting |
| Non-food inflation | 277 | 2021M01-2025M09 | supporting, with caveat |
| PPI | 242 (index) / 230 (y/y) | before 2006M09 | supporting |
| GHS/USD average | 346 | none | supporting |
| GHS/USD end-of-period | 94 | before 2019M01 | optional |
| Policy rate | 288 | before 2002M11 | supporting |
| 91-day bill | 332 | 2024M08-2025M09 | supporting |
| M2 | 320 | 1998; 2024M08-2025M09 | supporting |
