# TODO

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** modelling (authorised 2026-12-08, `DECISIONS.md` D-015)
**Last updated:** 2026-12-08

Legend: `[ ]` open, `[~]` in progress, `[x]` done, `[!]` blocked on the user, `[-]` deliberately
not done in this stage.

---

## A. Completed in this stage

- [x] Verify the Python/JupyterLab environment (Anaconda base, Python 3.12.7, pandas 2.2.2,
      numpy 1.26.4, matplotlib 3.9.2, openpyxl, requests, bs4, lxml, jupyterlab 4.5.9).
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
- [x] Download the BoG *Summary of Economic and Financial Data, November 2026* PDF (1,201,990 bytes,
      HTTP 200 re-verified) and keep the extracted text for audit.
- [x] Write and verify `parse_bog_summary.py` (117 price rows) and `parse_bog_rates_money.py`
      (13 rows).
- [x] Build and execute `Notebooks/01_data_inspection.ipynb` (zero errors; writes
      `coverage_summary.csv`).
- [x] Build and execute `Notebooks/02_build_monthly_panel.ipynb` (zero errors; writes
      `cpi_monthly.csv`, `indicators_monthly.csv`, `ghana_monthly_analysis_panel.csv`,
      `panel_data_dictionary.csv`, `panel_missingness.csv`, `panel_complete_cases.csv`).
- [x] Build and execute `Notebooks/03_validation_and_coverage.ipynb` (zero errors; writes
      `validation_checks.csv`, `nonfood_reconstruction_derived.csv`, three figures).
- [x] Fix the three defects found in the first panel build: the non-food exclusion window, the
      `US$` regex, and the T-bill/M2 missing-block reporting.
- [x] Rebuild the policy rate from the BoG MPC decisions with the month-end convention
      (`DECISIONS.md` D-007) and keep the GSS column as `policy_rate_gss_legacy`.
- [x] Deduplicate the MPC table on exact rows only, preserving the genuine August 2022 emergency
      meeting, and correct the impossible effective date of meeting 127 (`DECISIONS.md` D-008).
- [x] Prove the GSS non-food defect (index duplicated from food in 61/61 months; published rate
      inconsistent with headline and food by up to 21.0 pp) and exclude it (`DECISIONS.md` D-005).
- [x] Produce and validate the DERIVED non-food reconstruction without merging it
      (`DECISIONS.md` D-006).
- [x] Verify that the GSS reports the whole history in new Ghana cedis, so no redenomination
      adjustment is needed.
- [x] Write `Documentation/Source_Register.md`.
- [x] Write `Documentation/Data_Quality_Report.md`.
- [x] Write `Documentation/Integration_Feasibility.md`.
- [x] Write `Documentation/Project_Data_Feasibility.md`.
- [x] Build `Documentation/Dataset_Inventory.xlsx` (6 sheets, 19 datasets) from verified files only.
- [x] Write the root continuity files `DECISIONS.md` (D-001..D-014), `DATA_INVENTORY.md`,
      `PROJECT_STATUS.md`, `TODO.md`, `CHANGELOG.md`, `HANDOVER.md`.
- [x] Sanitise the local Windows username out of the notebook outputs (`print(ROOT)` ->
      `print(ROOT.name)`, absolute `saved ...` paths -> paths relative to the project root) and
      regenerate and re-execute all three notebooks.
- [x] Add `README.md`, `LICENSE` (MIT, code only), `DATA_NOTICE.md` (data ownership),
      `.gitignore` and `.gitattributes`.
- [x] Initialise git, run a credential scan, and publish the project to
      https://github.com/mensahayford/ghana-inflation-forecasting (public, `main`).

### Modelling stage (D-015 to D-020)

- [x] Record D-015..D-020: stage authorisation, feature set, horizons, no neural networks,
      rolling-origin evaluation, and benchmarks computed from the published information set.
- [x] Build and execute `Notebooks/04_target_and_features.ipynb` (23 cells, zero errors). Defines
      the targets, the publication-lag register (CPI lag 1, FX 0, policy 0), the point-in-time
      feature matrix and the embargo. Includes a truncation test that rebuilds every feature from a
      panel cut back to the origin: 0 mismatches across 4 origins x 4 horizons x 17 features.
- [x] Export `feature_matrix.csv` (1,384 rows), `embargo_audit.csv` (786 rows) and
      `publication_lags.csv`.
- [x] Build and execute `Notebooks/05_benchmarks_and_models.ipynb`: 5 benchmarks and 6 model
      specifications, refitted at every monthly origin from 2010M01, 7,290 forecast records in
      `forecast_log.csv`.
- [x] Score every model against persistence with MAE, RMSE and a Diebold-Mariano test, and write
      `forecast_scoreboard.csv`.
- [x] Build and execute `Notebooks/06_results_and_diagnostics.ipynb`: error by inflation regime,
      three figures, and the look-ahead exhibit.
- [x] Correct the planning-stage benchmark error: the exploratory random-walk figure used `y(t)`,
      which is unpublished at the origin, and understated the error by 45.5% at one month
      (`DECISIONS.md` D-020).
- [x] Write `Documentation/Modelling_Report.md`.

---

## B. Open items requiring the user's decision

- [!] **D-006 - approve or reject the DERIVED non-food reconstruction** for 2021M01-2025M09
      (`Data/Processed/nonfood_reconstruction_derived.csv`). It is validated to 0.36 pp against the
      BoG republication but is not an official observation.
- [!] **Close the T-bill/M2 gap?** Downloading the monthly BoG *Summary* PDFs for 2024M08-2025M09
      (14 issues) would give an overlap with GSS and upgrade those series from "unvalidated
      extension" to "overlap-validated". Decision needed before any work is done.
- [!] **Decide what to do with the machine-learning leg of the title** now that it has been shown
      to underperform persistence by 18-66%. Options: present it as a negative result (recommended,
      and what the current report does), change the title, or add new data to give the models
      something to learn from.
- [!] **Topic approval** is still outstanding. The modelling stage is authorised by the project
      owner, but the academic topic is not yet approved.

---

## C. Optional improvements

- [ ] Obtain the official GSS CPI weights for the 2021 base year, so that the non-food
      reconstruction uses the published weight instead of the estimated 0.4311.
- [ ] Investigate whether the BoG publishes a monthly inflation-expectations series that could be
      added as an expectations channel. Must be verified before being promised.
- [ ] Consider adding selected COICOP divisions from the existing CPI file (transport, housing,
      utilities) to support a tradable/non-tradable analysis. No new collection needed.
- [ ] **Highest-value modelling improvement:** add predictors that carry genuinely new information -
      fuel and utility prices, rainfall or food production, fiscal aggregates. The current feature
      set is three series, and the models have nothing extra to exploit.
- [ ] Re-run the evaluation from a later start (2015M01) to check whether the result is an artefact
      of the 73-row training window at the first origins. This is a robustness check, not a
      retuning, and it must not be used to select the headline result.

---

## D. Deliberately out of scope in this stage

- [-] Build a dashboard, application, API or deployment (the business-intelligence layer needs
      separate approval).
- [-] Tune hyperparameters on the evaluation window, or select features using out-of-sample results.
- [-] Any neural network (`DECISIONS.md` D-018).
- [-] Convert annual or quarterly series to monthly.
- [-] Impute, interpolate, back-fill or repeat any value.
- [-] Extend the research into general economic forecasting.

---

## E. State of the modelling stage

All five original entry conditions were met:

1. Feature set and target frozen in `DECISIONS.md` D-016 and D-017.
2. Rolling/expanding origin with an `h`-month embargo; no random split (`DECISIONS.md` D-019).
3. Benchmarks established before any model was scored (`Data/Processed/forecast_scoreboard.csv`).
4. Out-of-sample metrics only, per horizon, with MAE, RMSE and a Diebold-Mariano test.
5. The 2022-2023 crisis window reported separately
   (`Data/Processed/scoreboard_by_regime.csv`).

**Result in one line:** the best model improves on persistence by 5.0% at one month with p = 0.354;
no model has a statistically significant gain at any horizon; the tree ensembles are 18-66% worse.
The error is regime-dependent - the same models lose to persistence in the calm 2010s and beat it by
20-35% in 2022-2026. Details in `Documentation/Modelling_Report.md`.

The next stage - a dashboard or application - is not authorised and must not begin without the
owner's explicit instruction.
