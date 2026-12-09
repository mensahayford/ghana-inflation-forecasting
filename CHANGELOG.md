# CHANGELOG

**Project:** Ghana Inflation Analysis and Forecasting
**Purpose:** chronological record of what was done, in which session, and what changed as a result.
Newest entry first. Every entry must be verifiable from files in the project folder.

---

## 2026-12-09 - Session 5: completion - retitle, descriptive analysis, BI layer, academic report

### Changed - the project title
The project is now **Ghana Inflation Analysis and Forecasting** everywhere. The obsolete extended
title was removed from 25 files by `Research/scripts/retitle_project.py`; a repository-wide scan
finds no occurrence of it. Recorded as `DECISIONS.md` D-021.

### Changed - the approval gate removed from the project rules
`AGENTS.md` §2, §3, §11 and §12 were rewritten so that academic topic approval is treated as an
institutional process running in parallel, not a development prerequisite. Every data-integrity
prohibition is retained verbatim (no synthetic data, no imputation, no look-ahead, no derived series
presented as official). Recorded as D-022.

### Added - Notebook 07, descriptive evidence and robustness

| Item | Detail |
|---|---|
| Notebook | `07_descriptive_and_robustness.ipynb`, 35 cells, 0 errors |
| Builder | `Research/scripts/build_notebook_07.py` |
| Statistics | Descriptive table per series, regime averages, ADF and KPSS, AR(1) with Newey-West SE, ACF to lag 36 |
| Relationships | Correlations in levels and 12-month changes; cross-correlation of inflation against FX depreciation at lags -12..+12 |
| Robustness | Four checks declared in D-024: later start 2015M01, directional accuracy, error stability by year, scale-free MASE |
| Outputs | 13 CSVs in `Data/Processed/`, 5 figures in `Documentation/figures/` |

Headline descriptive facts: n = 334, mean 16.96, SD 12.00, min 0.40, max 63.00 (2001M03);
2022-2023 peak 54.1% (2022M12); latest 2026M10 = 5.5%, 12-month change -2.5 pp. AR(1) coefficient
0.9834 (Newey-West SE 0.0253), half-life 41.5 months. ADF p = 0.057 and KPSS p = 0.100: neither test
rejects its own null for the inflation rate. FX cross-correlation peaks at 0.798 when depreciation
leads by three months.

Robustness outcome: on the 2015M01+ window `base_drift` beats persistence by 17% at h=1 (DM
p = 0.020) and 17% at h=3 (p = 0.055); ridge does not (p = 0.317 at h=1). Directional accuracy is
0.658/0.650/0.642 for `base_drift` against about 0.49 for the trees. MASE ranks the models as MAE
does. None of the four checks overturns the full-sample negative result.

### Added - BI exports (`Data/BI/`) and Notebook 08

| Item | Detail |
|---|---|
| Notebook | `08_bi_star_schema.ipynb`, 23 cells, 0 errors |
| Builder | `Research/scripts/build_notebook_08.py` |
| Schema | 6 dimensions + 11 fact tables + dictionary + manifest + relationship list |
| Validation | 71 checks, all PASS (`Data/BI/_validation.csv`) |
| Reconciliation | Scoreboard recomputed from the 7,290-row forecast fact; all 20 foreign keys resolve; row counts match the manifest |

Gap handling in the BI layer: the non-food series carries 57 nulls inside coverage (69 overall,
including 12 pre-1999 rows), and the nulls are never bridged. `base_drift` is absent at h=12, as in
the source scoreboard. Recorded as D-023 together with the Power BI limitation.

### Added - Power BI implementation guide

`Documentation/PowerBI_Implementation_Guide.md`: star-schema description, 20 relationships, the DAX
measure library (accuracy, error band, DM verdict, robustness, coverage, diagnostics), six page
specifications, formatting rules, the build-and-reconcile checklist and the limitations. It states in
its first paragraph that **no `.pbix` file exists**, because Power BI Desktop is not installed on the
build machine. Nothing in the project claims a built dashboard.

### Added - Academic report

`Documentation/Academic_Report.md`: abstract, literature review, data, methodology, results with 13
tables, discussion, limitations, conclusion and recommendations, 26 references and three appendices.
Every quantitative claim is taken from `Data/Processed/` and is checked by the release gate. The
literature citations were verified against publisher records (Adu & Marbuah 2011, SAJE 79(3);
Ocran 2007, AERC RP 169; Sowa & Kwakye 1993, AERC RP 22; Cerqueira et al. 2020, Machine Learning 109).

### Changed - the modelling report
`Documentation/Modelling_Report.md` gained §10 "Descriptive evidence and robustness" and now has 15
sections. It also gained the corrected count of significant comparisons: **16 of 37 at the 5% level,
all losses** (an earlier note in one place said 0 of 37; the scoreboard always showed 16).

### Fixed - verification and feature construction
- `Research/scripts/verify_outputs.py`: the scoreboard merge compared a model *name* against a model
  *key*; it now maps the key through `dim_model` before comparing. The gate was extended to 71
  independent checks, including BI manifest row counts, BI foreign keys, scoreboard reconciliation,
  notebook 07 execution and academic-report quotes.
- `Research/scripts/build_notebook_04.py`: `base_known` now requires the base CPI to be present, so
  26 pre-1999 rows are correctly `False`. Notebook 04 was rebuilt and re-executed (23 cells, 0
  errors); usable origin counts are unchanged at 275/273/270/264.
- `Research/scripts/build_notebook_08.py`: three BI validation expectations were corrected to match
  the data (69 missing non-food overall versus 57 inside coverage; 76 regime cells, not 80; the
  look-ahead figure is 45.5%, not 45.464).

### Updated - continuity documents
`PROJECT_STATUS.md`, `TODO.md`, `HANDOVER.md`, `DATA_INVENTORY.md`, `README.md` and this file now
describe the completion state: eight notebooks, the BI layer, the academic report, the four revision
decisions D-021..D-025, and the explicit absence of a `.pbix`. `DECISIONS.md` gained D-021 to D-025
and `Research/scripts` gained `retitle_project.py` and `verify_outputs.py`.

### Verification at close
- Notebooks 01-08: 179 cells in total, 0 errors.
- `Research/scripts/verify_outputs.py`: **71 passed, 0 failed**.
- `Data/BI/_validation.csv`: 71 PASS.
- Local-path scan: no `C:\Users\zacka` in any committed notebook or script.

---

## 2026-12-08 - Session 4: modelling stage opened, and a benchmark error corrected

### Added - decisions
`DECISIONS.md` now carries D-015 to D-020: the stage authorisation, the main feature set, the
horizon claim, the exclusion of neural networks and of the derived non-food series, the
rolling-origin evaluation protocol, and the rule that every benchmark is computed from the
published information set.

### Added - Notebooks 04, 05 and 06

| Notebook | Cells | What it does | Files written |
|---|---|---|---|
| `04_target_and_features.ipynb` | 23 | targets for h=1/3/6/12, publication-lag register (CPI 1, FX 0, policy 0), point-in-time feature matrix, embargo audit, truncation leakage test | `feature_matrix.csv` (1,384 rows), `embargo_audit.csv` (786 rows), `publication_lags.csv` |
| `05_benchmarks_and_models.ipynb` | 20 | 5 benchmarks and 6 model specifications refitted at every monthly origin from 2010M01; MAE, RMSE, relative MAE, Diebold-Mariano | `forecast_log.csv` (7,290 rows), `forecast_scoreboard.csv` |
| `06_results_and_diagnostics.ipynb` | 20 | error by inflation regime, three figures, look-ahead exhibit | `scoreboard_by_regime.csv`, `lookahead_benchmark_comparison.csv`, `fig_skill_by_horizon.png`, `fig_forecast_vs_actual.png`, `fig_error_by_regime.png` |

All three execute with zero errors. The leakage test in notebook 04 rebuilds every feature row from a
panel truncated to the origin month and finds **0 mismatches** across 4 origins x 4 horizons x 17
features.

### Added - documentation
- `Documentation/Modelling_Report.md` - full report: information set, evaluation design, benchmarks,
  models, results by horizon, interpretation, look-ahead correction, limitations, reproduction steps.
- `Documentation/figures/` - three new figures.

### Changed - the benchmark that was quoted during planning was wrong
An exploratory diagnostic computed during planning reported a persistence MAE of about 1.3
percentage points at one month. It used `y(t)` - the inflation rate for the origin month itself -
which GSS publishes during the following month and which therefore did not exist when the forecast
would have been made.

Recomputed on the same evaluation window:

| Horizon | Correct (`y(t-1)`) | Look-ahead (`y(t)`) | Error understated by |
|---|---|---|---|
| 1 | 1.610 | 0.877 | 45.5% |
| 3 | 2.862 | 2.284 | 20.2% |
| 6 | 4.335 | 3.851 | 11.2% |
| 12 | 7.017 | 6.603 | 5.9% |

Recorded as `DECISIONS.md` D-020, quantified in notebook 06 section 4, and stored in
`Data/Processed/lookahead_benchmark_comparison.csv`. The earlier figure appeared only in
conversation and in no committed file, so no document had to be retracted.

### Found - the index and the published rate are not numerically identical

The consistency check between `drift_only` (computed from `cpi_all_index`) and `persistence`
(computed from `headline_inflation_yoy`) was expected to return zero. It does not: across 786
evaluable pairs the two differ by a median of 0.055 pp, a 90th percentile of 0.149 pp and a maximum
of 0.319 pp at origin 2010M04.

The cause is index precision rather than a data defect. The published index carries one decimal, and
near 2010 the index level is about 29, so a single 0.1 step is roughly 0.4% of the level - about
0.4 pp of a 20% year-on-year rate. The gap shrinks as the index level rises.

The earlier draft of the report claimed the two "agree to within rounding". That claim was
unsupported and has been replaced with the measured distribution, in the report (section 5) and in
notebook 05. The effect on results is negligible - `drift_only` scores 1.613 against persistence's
1.610 at one month - but the claim is now bounded by a number rather than an assumption.

### Corrected - four claims in the first draft of the report

A line-by-line audit of the report against `forecast_scoreboard.csv` and the panel found four
statements that were not supported by the numbers:

| Claim in the draft | What the data show |
|---|---|
| "Both ensembles are significantly worse at every horizon (p < 0.01)" | Significant at 1, 3 and 6 months; at 12 months `hist_gb` p = 0.210 and `random_forest` p = 0.089, so "worse but not distinguishable" |
| "Error scales roughly as the square root of the horizon" | 4.36x error for a 12x horizon; a square root would give 3.5x. Replaced with the measured ratios |
| "12-month error is close to the series spread of 12" | That 12 is the full-sample standard deviation, inflated by 1999-2001. Inside the evaluation window it is 9.83 |
| "an episode of about 30 months, about 340 forecast points" | 34 months, 34 forecasts per horizon, 136 per model |

Every p-value quoted in the report now matches `forecast_scoreboard.csv` exactly, and every quoted
MAE and regime value was checked against the CSVs by script (0 mismatches).

### Result

| Horizon | Best model | MAE | Persistence MAE | Gain | DM p-value |
|---|---|---|---|---|---|
| 1 | ridge | 1.529 | 1.610 | 5.0% | 0.354 |
| 3 | base_drift | 2.776 | 2.862 | 3.0% | 0.746 |
| 6 | base_drift | 4.079 | 4.335 | 5.9% | 0.468 |
| 12 | persistence | 7.017 | 7.017 | none | - |

**No model beats persistence at any horizon by a statistically detectable margin.** The tree
ensembles are 18-66% worse than persistence; ARIMA is worse at 3 and 6 months and biased upward by
8.1 pp at 6 months.

### Added - regime analysis, and the finding it produced

Splitting the same forecasts by the month the outcome materialised (`scoreboard_by_regime.csv`)
showed that the pooled average hides a **sign switch**:

| Regime | ridge at h=1 | base_drift at h=1 |
|---|---|---|
| 2010-2019 calm | 1.02 (worse) | 1.75 (worse) |
| 2020-2021 pandemic | 1.12 (worse) | 0.96 (better) |
| 2022-2023 crisis | 0.95 (better) | 0.72 (better) |
| 2024-2026 disinflation | 0.80 (better) | 0.69 (better) |

The models lose to persistence in calm periods and beat it by 20-35% during the 2022-2026 cycle.
The two cancel, which is why the pooled DM test finds nothing. The report states the result as
**regime-dependent and unproven**, not as a forecasting system, because 2024-2026 is one episode of
about 30 months rather than a repeated experiment.

### Deliberately not done
- No hyperparameter tuning on the evaluation window.
- No feature selection using out-of-sample performance.
- No neural network (`DECISIONS.md` D-018).
- No model was dropped from the scoreboard because it performed badly.
- No dashboard or application.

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
