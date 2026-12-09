# TODO

**Project:** Ghana Inflation Analysis and Forecasting
**Stage:** PROJECT COMPLETION - analysis, BI layer and documentation finished
**Last updated:** 2026-12-09

Legend: `[ ]` open, `[~]` in progress, `[x]` done, `[!]` blocked, `[-]` deliberately not done.

---

## A. Dataset stage (complete)

- [x] Verify the Python/JupyterLab environment (Anaconda base, Python 3.12.7, pandas 2.2.2,
      numpy 1.26.4, matplotlib 3.9.2, scikit-learn, statsmodels, openpyxl).
- [x] Confirm that the legacy GSS file/PDF URLs return HTTP 404 and that the StatsBank PxWeb API is
      the only machine-readable GSS channel (`DECISIONS.md` D-003).
- [x] Download the GSS CPI table (1998M01-2026M01, 16,176 rows, 337 months).
- [x] Download the GSS PPI table (2006M09-2026M10, 242 months).
- [x] Download the GSS exchange-rate table (1972M06-2024M08, 627 months).
- [x] Download the GSS interest-rate table (1971M01-2024M07, 643 months).
- [x] Download the GSS monetary table (1999M01-2024M07, 307 months).
- [x] Extract the BoG Database Portal tables (exchange, interest, monetary survey) with the raw JSON
      and a long-format CSV.
- [x] Extract the BoG MPC decision table (133 rows, 2002-2026) plus an HTML audit snapshot.
- [x] Download the BoG *Summary of Economic and Financial Data, November 2026* PDF and keep the
      extracted text for audit.
- [x] Write and verify `parse_bog_summary.py` (117 price rows) and `parse_bog_rates_money.py`.
- [x] Build and execute notebooks 01, 02 and 03 (zero errors; panel, validation, coverage figures).
- [x] Fix the three defects found in the first panel build and rebuild the policy rate from the MPC
      decisions (`DECISIONS.md` D-005, D-007, D-008).
- [x] Produce and validate the DERIVED non-food reconstruction without merging it (D-006).
- [x] Write `Documentation/Source_Register.md`, `Data_Quality_Report.md`, `Integration_Feasibility.md`
      and `Project_Data_Feasibility.md`.
- [x] Build `Documentation/Dataset_Inventory.xlsx` (6 sheets, 19 datasets) from verified files only.
- [x] Sanitise the local Windows username out of notebook outputs.
- [x] Add `README.md`, `LICENSE`, `DATA_NOTICE.md`, `.gitignore`, `.gitattributes`, and publish the
      repository to https://github.com/mensahayford/ghana-inflation-forecasting.

## B. Modelling stage (complete, D-015 to D-020)

- [x] Record D-015..D-020: stage authorisation, feature set, horizons, no neural networks,
      rolling-origin evaluation, benchmarks computed from the published information set.
- [x] Build and execute `04_target_and_features.ipynb` (23 cells): targets, publication-lag register,
      point-in-time feature matrix, embargo audit, truncation leakage test (0 mismatches, max
      difference 7.1e-15).
- [x] Export `feature_matrix.csv` (1,384 rows), `embargo_audit.csv` (786 rows),
      `publication_lags.csv`.
- [x] Build and execute `05_benchmarks_and_models.ipynb`: 5 benchmarks and 5 candidate models
      (ridge, elastic net, gradient boosting, random forest, ARIMA), refitted at every monthly
      origin from 2010M01; 7,290 forecast records in `forecast_log.csv`.
- [x] Score every model against persistence with MAE, RMSE, relative MAE and a Diebold-Mariano test;
      write `forecast_scoreboard.csv` (37 rows).
- [x] Build and execute `06_results_and_diagnostics.ipynb`: error by inflation regime, three figures,
      and the look-ahead exhibit.
- [x] Correct the planning-stage benchmark error: the exploratory random-walk figure used `y(t)`,
      which is unpublished at the origin, and understated the error by 45.5% at one month (D-020).
- [x] Write `Documentation/Modelling_Report.md`.

## C. Completion stage (complete, D-021 to D-025)

- [x] Shorten the project title to **Ghana Inflation Analysis and Forecasting** everywhere and
      remove the obsolete extended title (`DECISIONS.md` D-021, applied by
      `Research/scripts/retitle_project.py`; 0 occurrences remain).
- [x] Remove the approval gate from `AGENTS.md` §2, §3, §11 and §12 while keeping every data-integrity
      prohibition (D-022).
- [x] Fix `verify_outputs.py` (scoreboard merge) and refine `base_known` in notebook 04 to require the
      base CPI; rebuild notebook 04 (23 cells, 0 errors). Usable counts unchanged at 275/273/270/264.
- [x] Build and execute `07_descriptive_and_robustness.ipynb` (35 cells): descriptive statistics,
      regime averages, ADF/KPSS, manual AR(1) with Newey-West standard errors, ACF, comovement and
      cross-correlation, error distributions, and the four pre-declared robustness checks (D-024).
      Writes 13 CSVs and 5 figures.
- [x] Extend `Documentation/Modelling_Report.md` with §10 "Descriptive evidence and robustness"
      (15 sections total).
- [x] Build and execute `08_bi_star_schema.ipynb` (23 cells): the star-schema exports in `Data/BI/`
      (6 dimensions, 11 fact tables, dictionary, manifest, relationships) with 71 validation checks,
      all passing.
- [x] Extend `Research/scripts/verify_outputs.py` to 71 independent checks including BI manifest
      row counts, foreign keys, scoreboard reconciliation, notebook 07 execution and report quotes.
- [x] Write `Documentation/PowerBI_Implementation_Guide.md`: star schema, 20 relationships, DAX
      measures, six page specifications, build checklist, reconciliation targets, and the explicit
      statement that no `.pbix` exists (D-023).
- [x] Write `Documentation/Academic_Report.md`: abstract, literature review, data, methodology,
      results, discussion, limitations, conclusion, 26 references and three appendices.
- [x] Rewrite `PROJECT_STATUS.md`, `TODO.md`, `HANDOVER.md`, `DATA_INVENTORY.md`, `CHANGELOG.md` and
      `README.md` to the completion state.
- [x] Rebuild and re-execute notebooks 01-08; run `nb_check.py` on all eight and `verify_outputs.py`
      (71 passed, 0 failed); scan for local path leaks; commit and push to `main`.

---

## D. Open items - none blocking

Every item below is optional and requires a new decision. None is needed for the project to be
considered complete.

- [ ] Obtain the official GSS CPI weights for the 2021 base year, so that the DERIVED non-food
      reconstruction uses the published weight instead of the estimated 0.4311.
- [ ] Decide finally whether the DERIVED non-food reconstruction may be used (`DECISIONS.md` D-005,
      D-006, D-025). Current status: excluded from modelling.
- [ ] Download the 14 BoG *Summary* issues for 2024M08-2025M09 to close the T-bill/M2 gap and upgrade
      those series from "unvalidated extension" to "overlap-validated" (D-025 keeps them unfilled).
- [ ] Investigate whether the BoG publishes a monthly inflation-expectations series that could be
      added as an expectations channel. Must be verified before being promised.
- [ ] Consider adding selected COICOP divisions from the existing CPI file (transport, housing,
      utilities) to support a tradable/non-tradable analysis.
- [ ] **Highest-value modelling improvement:** add predictors that carry genuinely new information -
      fuel and utility prices, rainfall or food production, fiscal aggregates. The current feature
      set has been shown to be exhausted.
- [ ] Build the actual `.pbix` on a machine with Power BI Desktop installed, following
      `Documentation/PowerBI_Implementation_Guide.md` §9. Not possible on this machine (D-023).
- [ ] Extend the real-time archive: a vintage database of Ghanaian CPI first releases would allow a
      true real-time evaluation rather than a final-revision one.

---

## E. Deliberately out of scope

- [-] Tune hyperparameters or select features on the evaluation window.
- [-] Any neural network (`DECISIONS.md` D-018).
- [-] Convert annual or quarterly series to monthly.
- [-] Impute, interpolate, back-fill or repeat any value.
- [-] Present a derived series as an official observation.
- [-] Extend the research into general economic forecasting.
- [-] Claim a `.pbix` or a deployed dashboard that was not actually created and opened.

---

## F. Final state in one line

Eight notebooks execute end to end with zero errors; the release gate reports **71 passed, 0 failed**;
the headline result is that **no model beats the real-time persistence benchmark with statistical
significance at any horizon** (best: ridge, 5.0% at one month, p = 0.354), and every significant
comparison is a loss. The result is regime-dependent, reported honestly, and supported by a validated
BI export layer and an academic report. The only missing physical artefact is the `.pbix`, because
Power BI Desktop is not installed.
