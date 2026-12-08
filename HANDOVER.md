# HANDOVER

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Written:** 2026-12-01 (updated 2026-12-08)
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
| 4 | `DECISIONS.md` | Every decision that must not be reversed silently (D-001..D-014) |
| 5 | `TODO.md` | What is done, what is blocked on the user, what is out of scope |
| 6 | `DATA_INVENTORY.md` | Every dataset with its verification status |
| 7 | `CHANGELOG.md` | What changed, when, and why |
| 8 | `Documentation/*.md` | The four reports that constitute the stage deliverables |

---

## 2. Current state in one paragraph

Two stages are **complete**: the dataset stage and an initial modelling stage.

The dataset stage produced a verified monthly analysis panel at
`Data/Processed/ghana_monthly_analysis_panel.csv` (346 rows x 19 columns = 18 variables plus `date`,
1998M01-2026M10), built only from official Ghanaian sources (GSS StatsBank and the Bank of Ghana),
with the primary target `headline_inflation_yoy` complete for 1999M01-2026M10 (334 observations) and
every gap left as `NaN`. Validation evidence: `Data/Processed/validation_checks.csv` (17 PASS,
1 REVIEW, 0 FAIL, 6 other).

The modelling stage (authorised 2026-12-08, `DECISIONS.md` D-015) produced a point-in-time feature
matrix, an embargo audit, a rolling-origin evaluation of five benchmarks and six model
specifications, and a full scoreboard. **Result: no model beats the persistence benchmark by a
statistically detectable margin at any horizon; the tree ensembles are 18-66% worse.** The report is
`Documentation/Modelling_Report.md`.

Nothing has been deployed. There is no dashboard and no application, and none may be built without
explicit authorisation. The academic topic itself is **not yet approved**.

---

## 3. Environment

| Item | Value |
|---|---|
| Interpreter | `C:\Users\zacka\anaconda3\python.exe` (Anaconda base, Python 3.12.7) |
| Notebook runner | `C:\Users\zacka\anaconda3\Scripts\jupyter-nbconvert.exe` |
| Key packages | pandas 2.2.2, numpy 1.26.4, matplotlib 3.9.2, openpyxl, requests, bs4, lxml, jupyterlab 4.5.9 |
| Missing in Anaconda | `pypdf`, `xlrd` |
| Extra interpreter | `C:\Python314` (has `pypdf`; used once for PDF parsing, output saved so notebooks do not need it) |

**Do not create a new environment and do not install packages** without explaining why and getting
the user's approval (`DECISIONS.md` D-013).

---

## 4. How to run the project from scratch

From the project root, in PowerShell:

```powershell
# 1. inspect the raw data
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\01_data_inspection.ipynb" --ExecutePreprocessor.timeout=300

# 2. build the panel
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\02_build_monthly_panel.ipynb" --ExecutePreprocessor.timeout=300

# 3. validate and write the evidence
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\03_validation_and_coverage.ipynb" --ExecutePreprocessor.timeout=300

# 4. verify that every code cell actually ran
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\nb_check.py" "Notebooks\03_validation_and_coverage.ipynb"

# 5. build the targets and the point-in-time feature matrix (no model is fitted)
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\04_target_and_features.ipynb" --ExecutePreprocessor.timeout=300

# 6. fit the benchmarks and the models (this takes 10-20 minutes; it refits at every origin)
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\05_benchmarks_and_models.ipynb" --ExecutePreprocessor.timeout=900

# 7. diagnostics, regime split and figures
& "$env:USERPROFILE\anaconda3\Scripts\jupyter-nbconvert.exe" --to notebook --execute --inplace `
  "Notebooks\06_results_and_diagnostics.ipynb" --ExecutePreprocessor.timeout=300
```

### Three traps that will waste your time

1. **`jupyter-nbconvert.exe` returns exit code 1 even when it succeeds**, because it writes progress
   to stderr and PowerShell treats that as a native-command error. **Do not trust the exit code.**
   Check `nb_check.py` (which reports `cells: N errors: 0`) and look for the
   `[NbConvertApp] Writing <n> bytes` line.
2. **nbconvert aborts silently on a cell error**: no outputs are written at all and the notebook file
   keeps its previous content. If `nb_check.py` reports `outputs 0` for every cell, a cell failed.
   Re-run without `--inplace` (or with `--stdout`) to see the traceback.
3. **Do not delete the `os.environ["OMP_NUM_THREADS"] = "1"` line at the top of notebook 05.** Without
   it, scikit-learn's tree ensembles make joblib query the Windows processor, which fails and prints
   a warning whose traceback contains this machine's Anaconda path. It is harmless to the numbers but
   it publishes a local filesystem path, and `warnings.filterwarnings` does **not** suppress the
   traceback - only the OpenMP pin does. Notebooks 05 and 06 are scanned for path leaks before
   publication.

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
& "$env:USERPROFILE\anaconda3\python.exe" "Research\scripts\build_inventory.py"
```

`build_notebook_01.py` exists but notebook 01 has been stable since session 1.

---

## 5. What each output file is

| File | What it is | Trust level |
|---|---|---|
| `Data/Processed/ghana_monthly_analysis_panel.csv` | The analysis panel, 346 x 19 | **Primary dataset** |
| `Data/Processed/cpi_monthly.csv` | CPI block with source and status columns | Analysis-ready |
| `Data/Processed/indicators_monthly.csv` | Indicator block only | Analysis-ready |
| `Data/Processed/validation_checks.csv` | 24 checks with verdicts | Audit trail |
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
| `Documentation/Modelling_Report.md` | The modelling report | Read this first for results |
| `Documentation/Dataset_Inventory.xlsx` | 6-sheet inventory | Reference |

---

## 6. The seven things most likely to be misunderstood

1. **The GSS non-food series is broken, not the panel.** From 2021M01 the GSS non-food CPI index
   equals the food index in 61 of 61 months, and the published non-food rate disagrees with GSS's own
   headline and food rates by up to 21 pp. It is excluded from 2021M01. If you "fix" this by using
   the GSS column, you will inject a real error (`DECISIONS.md` D-005).
2. **The policy rate does not start in 1971.** The GSS column starts in 1971, but its pre-2003 values
   are the earlier discount/prime-rate regime. `policy_rate` uses the BoG MPC decisions from
   2002M11 only. The GSS column survives as `policy_rate_gss_legacy` for reference and must never be
   merged into `policy_rate` (`DECISIONS.md` D-007).
3. **The MPC table has two deliberate "oddities".** `Meeting_No` 107 appears twice on purpose (July
   2022 at 19.0% and the August 2022 emergency meeting at 22.0%); de-duplicating on `Meeting_No`
   deletes a real policy decision. Meeting 127's published effective date is impossible and was
   corrected to 26 Nov 2025. Both are printed in notebook 02 (`DECISIONS.md` D-008).
4. **The T-bill and M2 extensions are not validated.** GSS ends 2024M07 and the BoG Summary starts
   2025M10, so there is **no common month**. The extension is kept but must be labelled
   "unvalidated by overlap" in any table or report (`DECISIONS.md` D-010).
5. **No value anywhere has been imputed.** Gaps are `NaN` by design. Do not forward-fill,
   interpolate, or repeat a value to make a merge or a model work (`DECISIONS.md` D-011).
6. **The persistence benchmark is `y(t-1)`, not `y(t)`.** GSS publishes month `m` during month `m+1`,
   so at the end of month `t` the newest available rate is `y(t-1)`. Using `y(t)` understates the
   one-month benchmark error by 45.5% and makes every model look better than it is
   (`DECISIONS.md` D-020). If you write a new diagnostic, check it against
   `Data/Processed/publication_lags.csv` first.
7. **The modelling result is a negative one, and it matters.** No model beats persistence at any
   horizon with statistical significance, and the tree ensembles are 18-66% worse. But the error is
   **regime-dependent**: the same models lose to persistence in the calm 2010s and beat it by 20-35%
   in 2022-2026. Do not "fix" this by tuning on the evaluation window, dropping the models that
   failed, or reporting only the recent regime; all three would invalidate the scoreboard.

---

## 7. Source access notes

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

## 8. If you need to extend or repair the data

1. Download into `Data/Raw/` with a descriptive name. **Never modify or overwrite an existing raw
   file** (`DECISIONS.md` D-012).
2. Compare against the existing series on the overlap **before** extending. Record the overlap
   length and the maximum difference.
3. If there is no overlap, say so explicitly and label the extension unvalidated.
4. Update the parser/generator script, regenerate the processed file, and re-run all three notebooks.
5. Update `DATA_INVENTORY.md`, `Documentation/Source_Register.md`, `Documentation/Data_Quality_Report.md`,
   `CHANGELOG.md`, and add a `DECISIONS.md` entry if the change is a judgement call.

---

## 9. Publishing updates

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
5. **If the repository must become private** (for example because the institution treats public
   release as prior publication), run
   `gh repo edit mensahayford/ghana-inflation-forecasting --visibility private`.

---

## 10. What the user must decide before anything else happens

1. Whether the DERIVED non-food reconstruction may be used (`DECISIONS.md` D-006).
2. Whether to download the BoG Summary archive for 2024M08-2025M09 to close the T-bill/M2 gap.
3. Which horizons the proposal will claim (1 and 3 months unconditional; 6 and 12 conditional).
4. Whether the topic is approved, which unlocks the modelling stage.

**Do not start modelling, dashboards or applications until item 4 is answered affirmatively.**
