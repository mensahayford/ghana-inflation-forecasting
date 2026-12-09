# DECISIONS

Record of decisions that shape the project. Each entry states the decision, the date, the reason
and the implications. **Do not reverse a decision silently.** If a decision needs to change, add a
new entry that supersedes the old one and explain why.

---

## D-001 - Primary target is GSS monthly headline inflation (year-on-year)

- **Date:** 2026-11-30
- **Decision:** the prediction target is Ghana's monthly headline inflation rate (year-on-year, %),
  sourced from the Ghana Statistical Service.
- **Reason:** this is the series the research question names, it is published monthly, and it is
  available for 1999M01-2026M10 without gaps.
- **Implications:** food and non-food inflation are supporting variables only. Month-on-month
  inflation is retained as a derived/verification series, not as the target.

## D-002 - Monthly frequency only; no annual or quarterly series are converted

- **Date:** 2026-11-30
- **Decision:** the analysis panel contains only natively monthly series.
- **Reason:** converting annual or quarterly data to monthly would create artificial observations
  and would violate the project's data-integrity rules.
- **Implications:** indicators that exist only at quarterly or annual frequency (e.g. GDP) are
  excluded. Any future inclusion requires an approved, documented method.

## D-003 - The GSS StatsBank PxWeb API is the only usable GSS channel

- **Date:** 2026-11-30
- **Decision:** GSS data are obtained through `https://statsbank.statsghana.gov.gh/api/v1/en`
  (PxWeb), not through the legacy file/PDF URLs.
- **Reason:** every legacy GSS file and PDF path tested returns HTTP 404, and the current GSS
  website publishes news stubs without data files. The API returns complete, machine-readable tables.
- **Implications:** the CPI series inherits the StatsBank update lag (last update 2026-02-05, data to
  2026M01). The BoG Summary is used to extend it (D-004).

## D-004 - The BoG Summary PDF may extend a series only after an exact overlap check

- **Date:** 2026-11-30
- **Decision:** the BoG *Summary of Economic and Financial Data* (November 2026) is used to extend
  headline CPI, food CPI, non-food CPI, the 91-day bill and M2 to 2026M10, but only where the
  overlap with GSS is exact or where no overlap exists and the extension is explicitly flagged.
- **Reason:** headline and food CPI overlap GSS in 2025M10-2026M01 with a maximum difference of 0.0,
  and the PDF monetary policy rate matches the MPC table in 13/13 months. This proves the
  republication is faithful.
- **Implications:** the T-bill and M2 extensions (2025M10-2026M10) have **no overlap** with GSS and
  are labelled "unvalidated by overlap". The 2024M08-2025M09 gap is left missing.

## D-005 - The GSS non-food block is excluded from 2021M01

- **Date:** 2026-12-01
- **Decision:** GSS non-food CPI (index and published rate) is not used from 2021M01 onward.
  Non-food is taken from GSS for 1998M01-2020M12 and from the BoG Summary for 2025M10-2026M10;
  2021M01-2025M09 is left missing and flagged.
- **Reason:** two independent defects. (a) From 2021M01 the GSS non-food index equals the food index
  in 61 of 61 months (within 0.15 index point). (b) The published non-food rate cannot be reconciled
  with GSS's own headline and food rates: using the food weight estimated on 2019-2020 (0.4311),
  the implied non-food rate differs from the published one by 9.0 pp on average and up to 21.0 pp.
  The BoG republication confirms the reconstruction (max 0.36 pp) and contradicts the GSS column.
- **Implications:** non-food analyses must handle the 57-month gap explicitly. Food inflation is
  unaffected and remains complete.

## D-006 - The non-food reconstruction is stored separately and is not merged

- **Date:** 2026-12-01
- **Decision:** a reconstructed non-food rate for 2021M01-2025M09 is saved in
  `Data/Processed/nonfood_reconstruction_derived.csv`, labelled DERIVED, and is **not** part of the
  analysis panel.
- **Reason:** it is not an official observation. It is derived from the identity
  `headline = 0.4311*food + 0.5689*non-food`, validated in-sample (max 0.15 pp) and out-of-sample
  against the BoG republication (max 0.36 pp).
- **Implications:** using it requires the supervisor's explicit approval. If approved, it is added
  as a separate column with a clear `_derived` suffix and a status flag, never as official data.

## D-007 - Policy rate uses the BoG MPC month-end convention from 2002M11

- **Date:** 2026-12-01
- **Decision:** `policy_rate` is the BoG MPC policy rate in force on the last day of each month,
  available from 2002M11. Earlier values are left missing. The GSS "Monetary policy rate" column is
  kept as `policy_rate_gss_legacy` for reference only.
- **Reason:** the GSS and BoG series agree in 252 of 261 common months; the nine differences are
  months in which the rate changed mid-month (GSS dates the rate to the start of the month). GSS
  values before 2003 describe the earlier rediscount/prime-rate regime, which is a different
  instrument and must not be merged into a single "policy rate" variable.
- **Implications:** the sample for models that use the policy rate starts in 2002M11 (288 months).
  A researcher who prefers the GSS convention can rebuild the series, but must not mix conventions.

## D-008 - MPC table anomalies are corrected and documented, not silently fixed

- **Date:** 2026-12-01
- **Decision:** (a) Meeting 107 is kept twice, because the second row is the genuine emergency
  meeting of 17 August 2022 (22.0%). De-duplication on `Meeting_No` is forbidden. (b) The effective
  date of meeting 127 is corrected from the impossible "18 Sep 2025" to 26 November 2025.
- **Reason:** the July 2022 meeting set 19.0% and the August 2022 emergency meeting set 22.0%; both
  are real policy actions. Meeting 127 took place on 24-26 November 2025, so a September effective
  date is impossible; the BoG Summary shows 21.5% for 2025M10 and 18.0% for 2025M11, which places
  the change in November 2025.
- **Implications:** both corrections are printed in notebook 02 and recorded here. The raw CSV is
  untouched.

## D-009 - Exchange rate: GSS history extended with the BoG portal monthly average

- **Date:** 2026-12-01
- **Decision:** `fx_usdghs_avg` is GSS 1972M06-2024M08 extended with the BoG portal monthly average
  for 2024M09-2026M10. `fx_usdghs_eop` is BoG-only and therefore starts in 2019M01.
- **Reason:** the two sources agree in 68 overlapping months with a maximum difference of 0.01 GHS,
  so they measure the same thing. The GSS table stops in 2024M08.
- **Implications:** the average rate is complete for the whole panel; the end-of-period rate is
  missing before 2019 and must not be used for long-sample models.

## D-010 - T-bill and M2 extensions are flagged as unvalidated

- **Date:** 2026-12-01
- **Decision:** the 91-day bill and M2 are extended with the BoG Summary for 2025M10-2026M10, and
  the 2024M08-2025M09 gap is left missing.
- **Reason:** there is no month covered by both GSS and the BoG Summary for these two series, so the
  extension cannot be overlap-validated. Level continuity and unit consistency were checked instead.
- **Implications:** every table and report that uses these series must state the gap and the
  unvalidated extension. Filling the gap is a possible future task (BoG monthly Summary archive).

## D-011 - The panel is a complete monthly grid with gaps left as missing values

- **Date:** 2026-12-01
- **Decision:** the analysis panel spans 1998M01-2026M10 (346 rows), one row per month, and every
  unavailable value is `NaN`.
- **Reason:** a regular time index is required for lagging, and leaving gaps as `NaN` is the only
  honest representation. No interpolation, back-fill, forward-fill or repetition is permitted.
- **Implications:** models must handle missing data explicitly (complete-case selection, or methods
  that tolerate gaps). The complete-case counts are documented in `panel_complete_cases.csv`.

## D-012 - Raw data are immutable; all work happens in separate layers

- **Date:** 2026-11-30
- **Decision:** files in `Data/Raw/` are never edited, renamed or deleted. Processed outputs go to
  `Data/Processed/`, figures to `Documentation/figures/`, scripts to `Research/scripts/`, notebooks
  to `Notebooks/`.
- **Reason:** auditability and reproducibility.
- **Implications:** fixing a parsing error means fixing the script and regenerating the processed
  file, never editing the raw file.

## D-013 - JupyterLab on the existing Anaconda installation is the analysis environment

- **Date:** 2026-11-30
- **Decision:** all interactive work runs in JupyterLab using the Anaconda base environment
  (`C:\Users\zacka\anaconda3`, Python 3.12.7). No new environment is created and no package is
  installed without explanation and approval.
- **Reason:** the user's requirement, and it keeps the project reproducible on this machine.
- **Implications:** `pypdf` is not installed in Anaconda. It was used once from the separate
  `C:\Python314` interpreter to parse the BoG PDF, and the parsed output was saved so that the
  notebooks do not need `pypdf`. If PDF parsing must be repeated inside Anaconda, `pypdf` would have
  to be installed with the user's approval.

## D-014 - Documentation is AI-independent and maintained every session

- **Date:** 2026-11-30
- **Decision:** the six root files (`TODO.md`, `PROJECT_STATUS.md`, `HANDOVER.md`, `DECISIONS.md`,
  `DATA_INVENTORY.md`, `CHANGELOG.md`) are the single source of truth and are updated whenever the
  project state changes.
- **Reason:** the project must survive session loss, model changes and handover to another assistant.
- **Implications:** no instruction may depend on conversation history. Every statement must be
  verifiable from files in the project folder.

## D-015 - The modelling stage is authorised

- **Date:** 2026-12-08
- **Decision:** the project owner authorised the modelling stage on 2026-12-08, ending the
  dataset-only restriction of AGENTS.md section 3.
- **Reason:** the data stage definition of success was met (verified panel, documented sources,
  feasibility report, public archive) and the owner asked for the model.
- **Implications:** notebooks 04-06 may estimate models. The research question, the target and the
  data remain unchanged. Dashboards, applications and deployment are still out of scope and still
  need separate approval.

## D-016 - Main feature set is inflation history, exchange rate and policy rate

- **Date:** 2026-12-08
- **Decision:** the main model uses headline inflation lags, the GHS/USD monthly average and the
  monetary policy rate (1,082 usable horizon-origin rows). The 91-day bill and M2 are held
  back as a robustness extension.
- **Reason:** those three series have uninterrupted monthly coverage over the evaluation window,
  whereas the bill and M2 have a 14-month gap (2024M08-2025M09, D-010) that would silently shorten
  the sample and confound any model comparison.
- **Implications:** every reported result is reproducible without the gap-affected series. The
  robustness extension is optional and must be labelled as such.

## D-017 - Horizons: 1 and 3 months are primary, 6 secondary, 12 descriptive

- **Date:** 2026-12-08
- **Decision:** claim 1-month and 3-month forecasts. Report 6 months as secondary with explicit
  error bands. Treat 12 months as descriptive only, not as a forecast deliverable.
- **Reason:** measured against a real-time benchmark, error grows from about 1.6 pp at 1 month to
  about 7.0 pp at 12 months, and every model is at or worse than persistence at 12 months. At 12
  months a year-on-year forecast requires predicting twelve months of cumulative price change with
  no published base, which the data do not support.
- **Implications:** the thesis must not present a 12-month forecast as an achievement.

## D-018 - No neural networks and no derived non-food series

- **Date:** 2026-12-08
- **Decision:** no LSTM, GRU, MLP or transformer models. The derived non-food reconstruction
  (D-006) is not used as a feature.
- **Reason:** with roughly 280 usable monthly observations and three regime breaks, neural models
  cannot be estimated or validated meaningfully; the tree ensembles already demonstrate that added
  model capacity reduces accuracy. Food inflation, which is observed, already carries the
  non-food signal that the reconstruction would supply.
- **Implications:** if a neural model is ever added it must be presented as a negative-result
  comparison, not as a candidate.

## D-019 - Evaluation is rolling-origin with an embargo and formal tests

- **Date:** 2026-12-08
- **Decision:** every model is re-fitted at every monthly origin from 2010M01, on an expanding
  window, using only pairs whose target month was published by the origin
  (target_month <= origin - 1). Accuracy is reported as MAE, RMSE and MAE relative to
  persistence, with a Diebold-Mariano test against persistence using a Newey-West variance with
  h-1 lags and the Harvey-Leybourne-Newbold correction. Hyperparameters are fixed in advance.
- **Reason:** overlapping year-on-year targets share information, so a random split leaks. A single
  holdout would give one number with no sampling error. Fixed hyperparameters prevent the
  evaluation window from becoming a tuning set.
- **Implications:** no result may be reported from a model whose hyperparameters were chosen on the
  evaluation window. Any later tuning requires a separate, earlier validation window.

## D-020 - Benchmarks are computed from the published information set, not from the panel

- **Date:** 2026-12-08
- **Decision:** every benchmark is evaluated with the information available at the forecast origin.
  In particular the real-time persistence benchmark is y(t-1), the newest rate GSS has released,
  not y(t).
- **Reason:** an exploratory figure computed during planning used y(t), which is published during
  month t+1 and was therefore unavailable at the origin. That understated the benchmark error by
  20-45% and would have made every subsequent model look better than it is. The corrected benchmark
  is recorded in Data/Processed/lookahead_benchmark_comparison.csv.
- **Implications:** no benchmark, diagnostic or comparison may be quoted from notebook code that
  indexes the panel at the origin month. The lag register in notebook 04
  (Data/Processed/publication_lags.csv) is the reference, and notebook 06 section 4 quantifies the
  size of the error the earlier approach would have introduced.

## D-021 - The project title is "Ghana Inflation Analysis and Forecasting"

- **Date:** 2026-12-09
- **Decision:** the title is shortened. The extended title containing "Using Business Intelligence and
  Machine Learning" is retired from every artefact: `README.md`, `AGENTS.md`, all documents in
  `Documentation/`, the notebooks, the build scripts and the citation.
- **Reason:** owner decision of 2026-12-09. The machine-learning evaluation is a component of the
  analysis, not a promise in the title, and the evidence shows it does not improve on persistence.
  The business intelligence layer is a deliverable in its own right. Keeping a title that advertises
  ML performance would misrepresent the work.
- **Implications:** one title everywhere, including the citation in `README.md`. The change is
  mechanical and was applied by `Research/scripts/retitle_project.py`, which reports zero remaining
  occurrences. No result, table or file name changed.

## D-022 - The remaining stages are authorised; academic approval is not a prerequisite

- **Date:** 2026-12-09
- **Decision:** the project owner authorised continuation through completion of the analysis, the
  business intelligence preparation, the dashboard specification and the academic report. Academic
  topic approval is an institutional process that runs in parallel and does not gate development.
- **Reason:** the data and modelling stages were already complete, and treating institutional
  approval as a prerequisite would have left the project permanently unfinished.
- **Implications:** `AGENTS.md` sections 2, 3, 11 and 12 were rewritten to match. No further approval
  is requested for planned stages; significant new choices are recorded here instead.

## D-023 - The BI layer is delivered as a documented model plus a build specification

- **Date:** 2026-12-09
- **Decision:** business intelligence outputs are produced as star-schema CSV exports in `Data/BI/`
  together with a documented Power BI data model (tables, keys, relationships, DAX measures,
  page-by-page visual specification and build steps). **Power BI Desktop is not installed on this
  machine**, so no `.pbix` file is created and none is claimed.
- **Reason:** the installation paths were checked on 2026-12-09 and none exists. The exports and the
  model documentation are precisely what a `.pbix` would consume, so the work is complete,
  reproducible and inspectable; a fabricated or unopenable binary would be worse than an honest
  specification.
- **Implications:** `Documentation/PowerBI_Implementation_Guide.md` is the authoritative build
  instruction. If Power BI Desktop becomes available, the report can be built from it and verified
  against the row counts recorded there.

## D-024 - Descriptive analysis and robustness checks, scoped in advance

- **Date:** 2026-12-09
- **Decision:** add (i) descriptive statistics, stationarity and persistence diagnostics; (ii) a
  comovement analysis of inflation with the exchange rate and the policy rate, with explicit
  non-causality wording; (iii) four robustness checks - later evaluation start (2015M01), directional
  accuracy, error stability by year, and a scale-free error metric. The primary design (D-019) and
  the headline scoreboard are unchanged, and robustness results are never used to select the
  headline numbers.
- **Reason:** the research questions need descriptive evidence, not only a scoreboard, and the
  later-start check was already listed in `TODO.md`. Re-estimating only the linear models keeps the
  runtime bounded without altering the evaluation design.
- **Implications:** notebook 07 writes `Data/Processed/robustness_*.csv` and new figures; the
  modelling report gains a robustness section; the headline claim remains "no detectable skill over
  persistence".

## D-025 - The derived non-food series stays excluded and the T-bill/M2 gap stays open

- **Date:** 2026-12-09
- **Decision:** the derived non-food reconstruction is not used as an observation and not used as a
  feature, and the 14-month T-bill/M2 gap is not filled.
- **Reason:** neither is required by any deliverable, and manufacturing coverage would breach the
  data-integrity rules in `AGENTS.md` section 3.
- **Implications:** the BI layer displays non-food inflation with an explicit status flag and breaks
  the line at the gap rather than interpolating across it.
