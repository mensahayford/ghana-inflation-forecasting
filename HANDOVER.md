# HANDOVER

**Project:** Ghana Inflation Analysis and Forecasting
**Written:** 2026-12-01 · **Last updated:** 2026-12-09
**Public repository:** https://github.com/mensahayford/ghana-inflation-forecasting
**Audience:** the next person or assistant who opens this folder with no knowledge of the previous
conversation.

Read this file first, then `PROJECT_STATUS.md`, `DECISIONS.md` and `TODO.md`. Everything stated here
is verifiable from files in the project folder.

---

## 1. Read these in this order

| Order | File | Why |
|---|---|---|
| 1 | `AGENTS.md` | The binding project rules: scope, integrity, source priorities, reporting duties |
| 2 | `HANDOVER.md` | This file - how to resume |
| 3 | `PROJECT_STATUS.md` | Where the project stands and what is still open |
| 4 | `DECISIONS.md` | Every decision that must not be reversed silently (D-001..D-025) |
| 5 | `TODO.md` | What is done, what remains optional, what is out of scope |
| 6 | `DATA_INVENTORY.md` | Every dataset and output with its verification status |
| 7 | `CHANGELOG.md` | What changed, when, and why |
| 8 | `Documentation/*.md` | The stage deliverables: source register, data quality, feasibility, modelling report, BI guide and academic report |

---

## 2. Current state in one paragraph

The project is **complete**: dataset stage, modelling stage, business-intelligence layer and
documentation. The dataset is a verified monthly analysis panel at
`Data/Processed/ghana_monthly_analysis_panel.csv` (346 rows x 19 columns = 18 variables plus `date`,
1998M01-2026M10), built only from official Ghanaian sources (GSS StatsBank and the Bank of Ghana),
with the primary target `headline_inflation_yoy` complete for 1999M01-2026M10 (334 observations) and
every gap left as `NaN`.

The modelling stage produced a point-in-time feature matrix, an embargo audit, a rolling-origin
evaluation of five benchmarks and five candidate models, and a full scoreboard. **Result: no model
beats the persistence benchmark by a statistically detectable margin at any horizon; the tree
ensembles and ARIMA are 18-88% worse.** The headline is regime-dependent: the same models lose to
persistence in the calm 2010s and beat it by 20-35% in 2022-2026.

The completion stage added notebooks 07 (descriptive and robustness) and 08 (BI star schema), the
`Data/BI/` export layer, `Documentation/PowerBI_Implementation_Guide.md` and
`Documentation/Academic_Report.md`. **No `.pbix` exists**: Power BI Desktop is not installed on this
machine, so the dashboard is specified and its data layer validated, but the report has not been
assembled (`DECISIONS.md` D-023). Nothing claims otherwise.

Academic topic approval is an institutional process running in parallel. It is **not** a development
prerequisite (`DECISIONS.md` D-022).

---

## 3. Environment

| Item | Value |
|---|---|
| Interpreter | `C:\Users\zacka\anaconda3\python.exe` (Anaconda base, Python 3.12.7) |
| Notebook runner | `C:\Users\zacka\anaconda3\Scripts\jupyter-nbconvert.exe` |
| Key packages | pandas 2.2.2, numpy 1.26.4, matplotlib 3.9.2, scikit-learn, statsmodels, openpyxl, requests, bs4, lxml, jupyterlab 4.5.9 |
| Missing in Anaconda | `pypdf`, `xlrd` |
| Extra interpreter | `C:\Python314` (has `pypdf`; used once for PDF parsing, output saved so notebooks do not need it) |
| Power BI Desktop | **Not installed** - hence no `.pbix` (`DECISIONS.md` D-023) |

**Do not create a new environment and do not install packages** without explaining why and getting
the user's approval (`DECISIONS.md` D-013).

Two environment quirks matter and are documented below: `statsmodels.api` fails to import in this
Anaconda (use `statsmodels.tsa.*` directly), and pandas 2.2.2 rejects some patterns (`.loc` boolean
setitem on a subset; named aggregation - use a dict instead).

---

## 4. How to run the project from scratch

From the project root, in PowerShell:

```powershell
# 1-3. data inspection, panel build, validation and coverage figures
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\01_data_inspection.ipynb" --ExecutePreprocessor.timeout=300
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\02_build_monthly_panel.ipynb" --ExecutePreprocessor.timeout=300
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\03_validation_and_coverage.ipynb" --ExecutePreprocessor.timeout=300

# 4. targets, publication-lag register and the point-in-time feature matrix (no model is fitted)
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\04_target_and_features.ipynb" --ExecutePreprocessor.timeout=300

# 5. benchmarks and models - refits at every origin; 10-20 minutes
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\05_benchmarks_and_models.ipynb" --ExecutePreprocessor.timeout=1800

# 6. diagnostics, regime split, figures and the look-ahead exhibit
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\06_results_and_diagnostics.ipynb" --ExecutePreprocessor.timeout=300

# 7. descriptive statistics, stationarity, comovement and the four robustness checks
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\07_descriptive_and_robustness.ipynb" --ExecutePreprocessor.timeout=1800

# 8. the BI star-schema exports and their 71 validation checks
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\08_bi_star_schema.ipynb" --ExecutePreprocessor.timeout=1800

# release gate: re-derive the headline numbers independently of the notebooks
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\verify_outputs.py"
```

The release gate must print **`71 passed, 0 failed`**.

**Run order matters.** Notebook 05 writes `forecast_log.csv` and `forecast_scoreboard.csv`, which
notebooks 06, 07 and 08 all read. Notebook 05 must not run concurrently with 06. Notebooks 07 and 08
are independent of each other but both need 05 and 06 outputs.

### Five traps that will waste your time

1. **`jupyter-nbconvert.exe` returns exit code 1 even when it succeeds**, because it writes progress
   to stderr and PowerShell treats that as a native-command error. **Do not trust the exit code.**
   Check `nb_check.py` (which reports `cells: N errors: 0`) and look for the
   `[NbConvertApp] Writing <n> bytes` line.
2. **nbconvert aborts silently on a cell error**: no outputs are written at all and the notebook file
   keeps its previous content. If `nb_check.py` reports `outputs 0` for every cell, a cell failed.
   Re-run with `--allow-errors` and inspect the FAIL lines, or without `--inplace`, to see the
   traceback.
3. **Do not delete the `os.environ["OMP_NUM_THREADS"] = "1"` line at the top of notebook 05.** Without
   it, scikit-learn's tree ensembles make joblib query the Windows processor, which fails and prints
   a warning whose traceback contains this machine's Anaconda path. It is harmless to the numbers but
   publishes a local filesystem path; only the OpenMP pin suppresses it.
4. **`statsmodels.api` does not import** in this Anaconda (a scipy `_lazywhere` incompatibility).
   Import the submodule directly: `from statsmodels.tsa.stattools import adfuller, kpss,
   acf`. Notebook 07 does this and computes the AR(1) with a manual OLS plus a Newey-West
   covariance matrix rather than relying on a wrapper.
5. **pandas 2.2.2 rejects two patterns** that older code used: boolean `.loc` setitem on a subset
   (`df.loc[mask, col] = ...` after a prior `.loc`) and named aggregation (`agg(name=("col", fn))`).
   Use a dict for aggregation and `df[col] = df[col].where(...)` for conditional assignment.

Notebooks resolve the project root as
`Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()`, so they work whether they are
run from the root or from inside `Notebooks/`.

### Regenerating notebooks and the inventory

The notebooks are generated from Python scripts, so edit the script and regenerate rather than
patching the `.ipynb` JSON by hand:

```powershell
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_02.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_03.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_04.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_05.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_06.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_07.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_notebook_08.py"
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_inventory.py"
```

`build_notebook_01.py` exists but notebook 01 has been stable since session 1.
`Research/scripts/retitle_project.py` applied the title change (D-021); it is kept for audit.

**Regeneration is not execution.** `build_notebook_08.py` writes the `.ipynb`; the notebook must then
be executed with `jupyter-nbconvert` to produce outputs. A freshly regenerated notebook has no
outputs until it is run.

---

## 5. Notebooks

| Notebook | Cells | What it does | Key outputs |
|---|---|---|---|
| `01_data_inspection.ipynb` | 19 | Inspects the raw downloads, confirms coverage | `coverage_summary.csv` |
| `02_build_monthly_panel.ipynb` | 20 | Builds the monthly panel, applies the source rules | `ghana_monthly_analysis_panel.csv`, `cpi_monthly.csv`, `indicators_monthly.csv`, missingness and complete-case files |
| `03_validation_and_coverage.ipynb` | 23 | Cross-source validation, gap evidence, figures | `validation_checks.csv`, `nonfood_reconstruction_derived.csv`, 3 figures |
| `04_target_and_features.ipynb` | 23 | Targets, publication lags, point-in-time features, embargo, truncation test | `feature_matrix.csv`, `embargo_audit.csv`, `publication_lags.csv` |
| `05_benchmarks_and_models.ipynb` | 20 | 5 benchmarks + 5 candidates, refitted at every origin | `forecast_log.csv`, `forecast_scoreboard.csv` |
| `06_results_and_diagnostics.ipynb` | 16 | Regime split, look-ahead exhibit, three figures | `scoreboard_by_regime.csv`, `lookahead_benchmark_comparison.csv`, 3 figures |
| `07_descriptive_and_robustness.ipynb` | 35 | Descriptive stats, regime averages, ADF/KPSS, AR(1), ACF, comovement, error distributions, four robustness checks | 13 CSVs, 5 figures |
| `08_bi_star_schema.ipynb` | 23 | Builds and validates the BI star schema | 17 `Data/BI/*.csv` tables + dictionary, manifest, relationships, validation report |

All eight execute with zero errors.

---

## 6. What each output file is

| File | What it is | Trust level |
|---|---|---|
| `Data/Processed/ghana_monthly_analysis_panel.csv` | The analysis panel, 346 x 19 | **Primary dataset** |
| `Data/Processed/cpi_monthly.csv` | CPI block with source and status columns | Analysis-ready |
| `Data/Processed/indicators_monthly.csv` | Indicator block only | Analysis-ready |
| `Data/Processed/validation_checks.csv` | 24 dataset checks with verdicts | Audit trail |
| `Data/Processed/panel_missingness.csv` | Observed/missing counts and gap blocks per column | Audit trail |
| `Data/Processed/panel_complete_cases.csv` | Complete-case sizes for 7 feature sets | Planning |
| `Data/Processed/panel_data_dictionary.csv` | Definition, units and source of every column | Reference |
| `Data/Processed/nonfood_reconstruction_derived.csv` | **DERIVED** non-food for 2021M01-2025M09 | **NOT official; not in the panel** |
| `Data/Processed/BoG_Summary_Nov2026_*.csv` | Parsed BoG PDF tables | Validated |
| `Data/Processed/feature_matrix.csv` | Point-in-time features and targets, 4 horizons x 346 origins | **Contract for the models** |
| `Data/Processed/embargo_audit.csv` | Training pairs legitimately available at every origin | Audit trail |
| `Data/Processed/publication_lags.csv` | The lag assumption for each source series | Reference |
| `Data/Processed/forecast_log.csv` | Every forecast, with origin, target, truth and error | **Primary modelling evidence** |
| `Data/Processed/forecast_scoreboard.csv` | MAE, RMSE, relative MAE, DM test per model and horizon | Headline result |
| `Data/Processed/scoreboard_by_regime.csv` | Same, split by inflation regime | Robustness |
| `Data/Processed/lookahead_benchmark_comparison.csv` | The cost of using unpublished data, by horizon | Methodological finding |
| `Data/Processed/descriptive_statistics.csv` | Summary statistics for every panel series (notebook 07) | Descriptive |
| `Data/Processed/inflation_by_period.csv` | Mean inflation per regime (notebook 07) | Descriptive |
| `Data/Processed/stationarity_tests.csv` | ADF and KPSS results (notebook 07) | Descriptive |
| `Data/Processed/persistence_ar1.csv` | AR(1) coefficient, Newey-West SE, half-life (notebook 07) | Descriptive |
| `Data/Processed/acf_inflation.csv` | Autocorrelation function, lags 0-36 (notebook 07) | Descriptive |
| `Data/Processed/comovement_correlations.csv` | Correlations in levels and 12-month changes (notebook 07) | Descriptive |
| `Data/Processed/cross_correlation_fx.csv` | Inflation vs FX depreciation at lags -12..+12 (notebook 07) | Descriptive |
| `Data/Processed/error_distribution.csv` | Error quantiles and hit rates per model/horizon (notebook 07) | Robustness |
| `Data/Processed/robustness_later_start.csv` | MAE and DM on the 2015M01+ window (notebook 07) | Robustness |
| `Data/Processed/robustness_directional_accuracy.csv` | Directional hit rates (notebook 07) | Robustness |
| `Data/Processed/robustness_error_by_year.csv` | Long-format error ratio by target year (notebook 07) | Robustness |
| `Data/Processed/robustness_yearly_summary.csv` | Win counts by model/horizon (notebook 07) | Robustness |
| `Data/Processed/robustness_scale_free.csv` | MASE per model/horizon (notebook 07) | Robustness |
| `Data/Processed/verification_results.csv` | 71 checks from the release gate | **Release gate** |
| `Data/BI/*.csv` | 6 dimensions + 11 facts + dictionary, manifest, relationships, validation | **BI export layer** |
| `Documentation/Modelling_Report.md` | The modelling report (15 sections) | Read this first for results |
| `Documentation/Academic_Report.md` | The academic report | Read this for the thesis narrative |
| `Documentation/PowerBI_Implementation_Guide.md` | Data model, DAX, page spec, build checklist | Read this to build the dashboard |
| `Documentation/Dataset_Inventory.xlsx` | 6-sheet inventory | Reference |

---

## 7. The nine things most likely to be misunderstood

1. **The GSS non-food series is broken, not the panel.** From 2021M01 the GSS non-food CPI index
   equals the food index in 61 of 61 months, and the published non-food rate disagrees with GSS's own
   headline and food rates by up to 21 pp. It is excluded from 2021M01. If you "fix" this by using
   the GSS column, you will inject a real error (`DECISIONS.md` D-005). The 57-month gap stays a gap
   in the panel, in notebook 07 and in the BI exports (`DECISIONS.md` D-025).
2. **The policy rate does not start in 1971.** The GSS column starts in 1971, but its pre-2003 values
   are the earlier discount/prime-rate regime. `policy_rate` uses the BoG MPC decisions from
   2002M11 only. The GSS column survives as `policy_rate_gss_legacy` for reference and must never be
   merged into `policy_rate` (`DECISIONS.md` D-007).
3. **The MPC table has two deliberate "oddities".** `Meeting_No` 107 appears twice on purpose (July
   2022 at 19.0% and the August 2022 emergency meeting at 22.0%); de-duplicating on `Meeting_No`
   deletes a real policy decision. Meeting 127's published effective date is impossible and was
   corrected to 26 Nov 2025. Both are printed in notebook 02 (`DECISIONS.md` D-008).
4. **The T-bill and M2 extensions are not validated.** GSS ends 2024M07 and the BoG Summary starts
   2025M10, so there is **no common month**. The 14-month gap is left open (`DECISIONS.md` D-010,
   D-025).
5. **No value anywhere has been imputed.** Gaps are `NaN` by design. Do not forward-fill,
   interpolate, or repeat a value to make a merge or a model work (`DECISIONS.md` D-011).
6. **The persistence benchmark is `y(t-1)`, not `y(t)`.** GSS publishes month `m` during month `m+1`,
   so at the end of month `t` the newest available rate is `y(t-1)`. Using `y(t)` understates the
   one-month benchmark error by 45.5% and makes every model look better than it is
   (`DECISIONS.md` D-020).
7. **The modelling result is a negative one, and it matters.** No model beats persistence at any
   horizon with statistical significance, and the tree ensembles are 18-88% worse. Sixteen of the 37
   comparisons are significant at 5%, and **every one is a loss**. The error is **regime-dependent**:
   the same models lose to persistence in the calm 2010s and beat it by 20-35% in 2022-2026. Do not
   "fix" this by tuning on the evaluation window, dropping the models that failed, or reporting only
   the recent regime.
8. **`base_drift` and `drift_only` are algebraic restatements of persistence**, not independent
   competitors - the index-based version differs from the published rate by a median of 0.06 pp.
   When they "win", the win belongs to the base effect plus a local trend, not to a model with new
   information. `base_drift` is absent at h=12 because the base is unpublished at the origin.
9. **There is no `.pbix` and the project never claims one.** Power BI Desktop is not installed
   (`DECISIONS.md` D-023). What exists is the validated `Data/BI/` export layer plus the implementation
   guide. A dashboard is a presentation layer over this evidence; it must not show a point forecast
   without its error band, a 12-month forecast as a prediction, or a continuous non-food line across
   the gap.

---

## 8. Source access notes

* **GSS:** only the StatsBank PxWeb API works
  (`https://statsbank.statsghana.gov.gh/api/v1/en`). Legacy `gssmain/...` file and PDF paths return
  HTTP 404. The API takes a `POST` with a JSON query; use `Research/scripts/pxweb_download.py`.
* **BoG Summary PDF:** the November 2026 issue is at
  `https://www.bog.gov.gh/wp-content/uploads/2026/11/Summary-of-Economic-and-Financial-Data-November-2026-1.pdf`
  (HTTP 200, 1,201,990 bytes). Each issue covers a rolling 13 months.
* **BoG portal tables:** `wpDataTables` with server-side processing and a default period filter, so
  they return truncated ranges. Use `Research/scripts/bog_table.py`; never assume the returned range
  is the full history.
* **BoG MPC decisions:** `https://www.bog.gov.gh/monetary-policy/policy-rate-trends/`.

---

## 9. If you need to extend or repair the data

1. Download into `Data/Raw/` with a descriptive name. **Never modify or overwrite an existing raw
   file** (`DECISIONS.md` D-012).
2. Compare against the existing series on the overlap **before** extending. Record the overlap
   length and the maximum difference.
3. If there is no overlap, say so explicitly and label the extension unvalidated.
4. Update the parser/generator script, regenerate the processed file, and re-run the affected
   notebooks (and then 07 and 08, which read their outputs).
5. Update `DATA_INVENTORY.md`, `Documentation/Source_Register.md`,
   `Documentation/Data_Quality_Report.md`, `CHANGELOG.md`, and add a `DECISIONS.md` entry if the
   change is a judgement call.
6. Re-run `Research/scripts/verify_outputs.py` and require `71 passed, 0 failed`.

---

## 10. Publishing updates

The project is a git repository whose `main` branch tracks
**https://github.com/mensahayford/ghana-inflation-forecasting** (public).

```powershell
git status                 # check what changed
git add -A
git commit -m "Describe the change"
git push
```

Rules that still apply when publishing:

1. **Never commit a raw file you have modified.** `Data/Raw/` is immutable (`DECISIONS.md` D-012).
2. **Do not strip notebook outputs to get a smaller commit.** The outputs are the validation
   evidence. Re-execute instead, so the outputs match the code.
3. **Keep the licence boundary intact.** `LICENSE` covers code only; `DATA_NOTICE.md` covers the data.
   If you add a new third-party dataset, add its publisher and terms to `DATA_NOTICE.md` and its URL
   to `Documentation/Source_Register.md`.
4. **Do not commit credentials.** There is no `.env` in this project and there should never be one.
5. **Scan for local path leaks before pushing.** Notebooks must not contain `C:\Users\zacka`;
   `Research/scripts/verify_outputs.py` and a manual `Select-String` check cover this.
6. **If the repository must become private** (for example because the institution treats public
   release as prior publication), run
   `gh repo edit mensahayford/ghana-inflation-forecasting --visibility private`.

---

## 11. What the user may still decide

None of these blocks the project; all are optional extensions.

1. Whether the DERIVED non-food reconstruction may be used (`DECISIONS.md` D-006, D-025). Current
   status: excluded.
2. Whether to download the BoG Summary archive for 2024M08-2025M09 to close the T-bill/M2 gap.
3. Whether to build the actual `.pbix` on a machine with Power BI Desktop installed.
4. Whether to pursue the additional predictors listed in `TODO.md` section D.

**Do not reintroduce an approval gate.** The owner authorised the modelling, BI and documentation
stages on 2026-12-08 and 2026-12-09 (`DECISIONS.md` D-015, D-022). Academic topic approval is an
institutional process in parallel and is not a development prerequisite.
