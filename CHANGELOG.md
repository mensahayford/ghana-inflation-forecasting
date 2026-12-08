# CHANGELOG

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Purpose:** chronological record of what was done, in which session, and what changed as a result.
Newest entry first. Every entry must be verifiable from files in the project folder.

---

## 2026-12-08 - Session 3: published to GitHub

### Added - repository files
- `README.md` - project summary, status banner, embedded coverage figure, repository map, quick
  start, source table, verification results, the four findings a user must know before using the
  data, usable sample sizes, horizon feasibility, licence pointer and citation.
- `LICENSE` - MIT, covering code, notebooks and documentation only.
- `DATA_NOTICE.md` - states that the raw datasets remain the property of GSS and the Bank of Ghana,
  that they are reproduced unmodified with attribution for reproducibility, and that
  `nonfood_reconstruction_derived.csv` is **derived, not observed**.
- `.gitignore` - Python, Jupyter, OS and editor artefacts; explicitly notes that `Data/`,
  `Documentation/`, `Notebooks/` and `Research/` are committed on purpose.
- `.gitattributes` - line-ending normalisation; PDF, PNG and XLSX marked binary.

### Changed - personal-path sanitisation
The absolute path `C:\Users\zacka\...` appeared in six notebook output lines (a Windows username,
not a secret, but it would have been public). The generators were changed to print paths relative
to the project root, and all three notebooks were regenerated and re-executed:

| Notebook | Change | Result |
|---|---|---|
| 01 | `print("Project root:", ROOT)` -> `print("Project folder:", ROOT.name)` | 19 cells, 0 errors |
| 02 | `print(ROOT)` -> `print("Project folder:", ROOT.name)` | 20 cells, 0 errors |
| 03 | four `print("saved", <abs path>)` -> `.relative_to(ROOT)` | 23 cells, 0 errors |

Verified after re-execution: no occurrence of the username remains in any notebook, every code cell
still has output, `validation_checks.csv` is unchanged at 17 PASS / 1 REVIEW / 0 FAIL / 6 other, and
the panel is still 346 x 19 with 334 headline observations.

### Added - publication
- Repository created and pushed: **https://github.com/mensahayford/ghana-inflation-forecasting**
  (public, default branch `main`, 95 files, 5.09 MB, topics: inflation, ghana, forecasting,
  time-series, econometrics, dataset, open-data, bank-of-ghana).
- A pre-push credential scan found no tokens, keys or passwords in any file.

### Noted
- `Ghana_Inflation_Analysis_and_Forecasting_Presentation_Guide.docx` (52 KB, created 2026-12-01) was
  added to the project folder by the owner, not by this session. It was inspected before publication:
  it contains no email address, phone number, student ID or institution name, and it is included in
  the repository.

### Deliberately not done
- `yfinance` (installed in the Anaconda base environment) and `tfcausalimpact` (not installed) are
  **not** used anywhere in the project. Rationale recorded in the session discussion: `yfinance` is a
  non-official commercial source with no redistribution licence, and `tfcausalimpact` answers a
  causal-inference question rather than the forecasting question this project asks.

---

## 2026-12-01 - Session 2: validation, documentation and continuity files

### Added - notebooks
- `Notebooks/03_validation_and_coverage.ipynb` (23 cells, 24 checks, executed with zero errors).
  Produces `validation_checks.csv`, `nonfood_reconstruction_derived.csv`, and the figures
  `coverage_timeline.png`, `missingness_heatmap.png`, `nonfood_defect.png`.

### Added - documentation
- `Documentation/Source_Register.md` - every source, URL, access date, verification performed and
  known limitation.
- `Documentation/Data_Quality_Report.md` - 8 sections: headline result, dataset checks, cross-source
  validation, the non-food defect, missing data, other quality issues, what is verified/not, and
  reproducibility steps.
- `Documentation/Integration_Feasibility.md` - frequency, currency/unit consistency, time
  conventions, look-ahead avoidance, complete-case sizes, regime breaks, merge rules, verdict.
- `Documentation/Project_Data_Feasibility.md` - the academic feasibility report: requirements vs
  obtained, sample sizes per horizon, why the topic is defensible, risks, optional data, conclusion.
- `Documentation/Dataset_Inventory.xlsx` - 6 sheets (Datasets, Variables, Validation, Coverage,
  Complete cases, Sources), 19 datasets, 19 variables, 24 validation checks.
- `Documentation/figures/coverage_timeline.png`, `missingness_heatmap.png`, `nonfood_defect.png`.

### Added - root continuity files
- `DECISIONS.md` - decisions D-001 to D-014.
- `DATA_INVENTORY.md` - per-dataset inventory with status vocabulary (DOWNLOADED, INSPECTED,
  VALIDATED, ANALYSIS-READY, DERIVED).
- `PROJECT_STATUS.md` - current stage, deliverable checklist, dataset summary, validation outcome,
  limitations, horizon feasibility, what has not been done, decisions awaiting the user.
- `TODO.md` - completed / open / optional / out-of-scope work.
- `CHANGELOG.md` - this file.
- `HANDOVER.md` - how to resume the project without conversation history.

### Added - reproducibility scripts
- `Research/scripts/build_notebook_03.py` - generator for notebook 03.
- `Research/scripts/build_inventory.py` - generator for `Dataset_Inventory.xlsx`.

### Changed - notebook 02
- **Policy rate rebuilt.** `policy_rate` is now the BoG MPC series with the month-end convention,
  available from 2002M11 only. The GSS column is retained as `policy_rate_gss_legacy` and is no
  longer merged into the modelling variable, because its pre-2003 values describe the earlier
  discount/prime-rate regime.
- **MPC de-duplication corrected.** The table is now de-duplicated on exact rows instead of on
  `Meeting_No`. The previous rule silently deleted the genuine August 2022 emergency meeting
  (22.0%). Both rows are now kept.
- **MPC date correction added.** Meeting 127 carries the impossible effective date "18 Sep 2025"
  although the meeting ran 24-26 Nov 2025. The rate is now dated to 26 Nov 2025, justified by the
  BoG Summary (21.5% for 2025M10, 18.0% for 2025M11). The correction is printed in the notebook.
- **Non-food exclusion window corrected.** The window is now 2021M01-2026M01 (was 2021M01-2025M09),
  so the defective GSS values cannot leak into the panel through a later merge.
- **Exchange-rate regex fixed.** `str.contains("US$")` now uses `regex=False`, so the `$` is treated
  as a literal character.
- **Missing-block reporting fixed.** The T-bill and M2 gap report compares against the panel month
  index instead of each series' own index, so the 2024M08-2025M09 gap is now reported correctly.
- **Data dictionary updated** to describe the new policy-rate columns and the corrected non-food
  status.
- Notebook 02 re-executed: 20 cells, zero errors.

### Changed - documentation corrections
- Corrected the claimed overlap window for the GSS/BoG CPI comparison from 13 months to the actual
  **4 months** (2025M10-2026M01). The 13-month figure belongs to the policy-rate and rates/money
  tables.
- Corrected the "12 months of 1998" statement about missing headline inflation (the panel starts
  1998M01, so 12 months have no 12-month lag yet) and the non-food missing count (57 months, not
  69 - the 69 includes the 1998 lag year).
- Corrected the M2 gap description to include the 1998 months.
- The non-food "max out-of-sample difference" is stated as **0.36 pp** in the reports; the derived
  file's own `status` column is written with the value computed in that run.

### Verified
- `nb_check.py` reports `cells: 20 errors: 0` (notebook 02) and `cells: 23 errors: 0` (notebook 03).
- `validation_checks.csv`: **17 PASS, 1 REVIEW, 0 FAIL, 6 other** (4 confirmed defects + 2
  no-overlap checks).
- Panel: 346 rows x 19 columns (18 variables + `date`), 1998M01-2026M10, no duplicate months, no
  non-positive levels.
- `Dataset_Inventory.xlsx` re-opened and every sheet read back successfully.

---

## 2026-11-30 - Session 1: environment, discovery and acquisition

### Added - environment
- Verified the Anaconda base environment: `C:\Users\zacka\anaconda3\python.exe`, Python 3.12.7,
  pandas 2.2.2, numpy 1.26.4, matplotlib 3.9.2, openpyxl, requests, bs4, lxml, jupyterlab 4.5.9.
- Recorded that `pypdf` and `xlrd` are **not** installed in Anaconda; `pypdf` was used once from the
  separate `C:\Python314` interpreter and the parsed output was saved, so the notebooks do not
  depend on it.

### Investigated
- The legacy GSS website file and PDF paths (`statsghana.gov.gh/gssmain/...`) all return HTTP 404,
  and the current GSS site publishes news stubs without data files.
- Located the GSS StatsBank PxWeb API (`https://statsbank.statsghana.gov.gh/api/v1/en`) and mapped
  the exact table paths for CPI, PPI, exchange rates, interest rates and monetary data.
- Discovered that the BoG "Database Portal" tables are `wpDataTables` with server-side processing
  and a default period filter, so they are truncated (exchange 2019-2026, interest 1971-2023 with a
  spurious `Year=0` block, monetary 2000-2023).
- Located the BoG *Summary of Economic and Financial Data* PDF archive and confirmed the November
  2026 issue is reachable.

### Added - raw data (`Data/Raw/`, immutable)
- `GSS_CPI_StatsBank_full_1998_2026.csv` (16,176 rows, 337 months).
- `GSS_PPI_StatsBank_2006_2026.csv` (242 months).
- `GSS_ExchangeRates_StatsBank_1972_2024.csv` (627 months).
- `GSS_InterestRates_StatsBank_1971_2024.csv` (643 months).
- `GSS_Monetary_StatsBank_1999_2024.csv` (307 months).
- `BoG_Exchange_Rates_monthly.json` / `.csv`.
- `BoG_Interest_Rates_monthly.json` / `.csv`.
- `BoG_Monetary_Survey_monthly.json` / `.csv`.
- `BoG_Policy_Rate_MPC_Decisions_2002_2026.csv` (133 rows).
- `BoG_PolicyRateTrends_page_snapshot.html` (audit snapshot).
- `BoG_Summary_Economic_Financial_Data_Nov2026.pdf` (1,201,990 bytes).
- `Data/Reference/BoG_Summary_Nov2026_text.txt` (audit extraction).

### Added - scripts (`Research/scripts/`)
- `pxweb_download.py` - PxWeb table downloader that writes the response bytes unmodified.
- `bog_table.py` - wpDataTables extractor that stores the untouched JSON plus a long-format CSV.
- `download_file.py` - byte-preserving file downloader with status/size/magic reporting.
- `parse_bog_summary.py` - PDF price-table parser (117 rows).
- `parse_bog_rates_money.py` - PDF rates/money parser (13 rows).
- `nb_check.py` - notebook error checker.
- `nb_dump.py` - notebook output dumper.
- `build_notebook_02.py` - generator for notebook 02.

### Added - notebooks
- `Notebooks/01_data_inspection.ipynb` - executed with zero errors; writes `coverage_summary.csv`.
- `Notebooks/02_build_monthly_panel.ipynb` - first build, executed; later corrected in session 2.

### Added - processed data (`Data/Processed/`)
- `coverage_summary.csv`, `cpi_monthly.csv`, `indicators_monthly.csv`,
  `ghana_monthly_analysis_panel.csv`, `panel_data_dictionary.csv`, `panel_missingness.csv`,
  `panel_complete_cases.csv`, `BoG_Summary_Nov2026_price_table.csv`,
  `BoG_Summary_Nov2026_rates_money.csv`.

### Findings recorded
- The GSS non-food CPI index is an exact copy of the food index from 2021M01, and the published
  non-food rate cannot be reconciled with the published headline and food rates.
- The GSS interest-rate "monetary policy rate" column uses a start-of-month convention and its
  pre-2003 values describe a different policy regime.
- The GSS reports the entire history in new Ghana cedis, so no redenomination adjustment is needed
  (verified from the data: 1998M01 FX 0.23 GHS/USD, 1999M01 M2 325.6m GHS).

---

## Standing conventions introduced

| Convention | Introduced | Where recorded |
|---|---|---|
| Raw files are immutable; all outputs go to separate layers | 2026-11-30 | `DECISIONS.md` D-012 |
| Monthly native frequency only; no annual/quarterly conversion | 2026-11-30 | `DECISIONS.md` D-002 |
| Every gap stays `NaN`; no imputation of any kind | 2026-12-01 | `DECISIONS.md` D-011 |
| A second source may extend a series only after an overlap check | 2026-11-30 | `DECISIONS.md` D-004 |
| Extensions with no overlap are explicitly labelled unvalidated | 2026-12-01 | `DECISIONS.md` D-010 |
| Documentation is AI-independent and updated every session | 2026-11-30 | `DECISIONS.md` D-014 |
