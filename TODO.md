# TODO

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** dataset research, acquisition and feasibility assessment
**Last updated:** 2026-12-01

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

---

## B. Open items requiring the user's decision

- [!] **D-006 - approve or reject the DERIVED non-food reconstruction** for 2021M01-2025M09
      (`Data/Processed/nonfood_reconstruction_derived.csv`). It is validated to 0.36 pp against the
      BoG republication but is not an official observation.
- [!] **Close the T-bill/M2 gap?** Downloading the monthly BoG *Summary* PDFs for 2024M08-2025M09
      (14 issues) would give an overlap with GSS and upgrade those series from "unvalidated
      extension" to "overlap-validated". Decision needed before any work is done.
- [!] **Confirm the horizon set** to be claimed in the proposal (1 and 3 months unconditional;
      6 and 12 months conditional).
- [!] **Confirm topic approval**, which is the precondition for the modelling stage.

---

## C. Optional improvements (not required for approval)

- [ ] Obtain the official GSS CPI weights for the 2021 base year, so that the non-food
      reconstruction uses the published weight instead of the estimated 0.4311.
- [ ] Investigate whether the BoG publishes a monthly inflation-expectations series that could be
      added as an expectations channel. Must be verified before being promised.
- [ ] Consider adding selected COICOP divisions from the existing CPI file (transport, housing,
      utilities) to support a tradable/non-tradable analysis. No new collection needed.
- [ ] Record the exact release calendar (publication lag per series) if the modelling stage will
      enforce real-time information sets.

---

## D. Deliberately out of scope in this stage

- [-] Train any machine-learning or statistical forecasting model.
- [-] Produce any forecast or backtest.
- [-] Build a dashboard, application, API or deployment.
- [-] Convert annual or quarterly series to monthly.
- [-] Impute, interpolate, back-fill or repeat any value.
- [-] Extend the research into general economic forecasting.

---

## E. When the modelling stage is authorised

Entry point: `Data/Processed/ghana_monthly_analysis_panel.csv`.
Binding rules: `Documentation/Integration_Feasibility.md` §8 (month-only joins, no forward filling,
no look-ahead, publication lags respected, unvalidated extensions labelled).

Suggested first steps, to be confirmed with the user before any code is written:

1. Freeze the feature set and the target definition in a new `DECISIONS.md` entry.
2. Split the sample with a rolling/expanding origin; never a random split.
3. Establish a naive/random-walk benchmark before any model is compared against it.
4. Report error metrics out-of-sample only (MAE, RMSE, and a directional-accuracy measure), per
   horizon (1, 3, 6, 12 months).
5. Report the 2021-2023 volatility regime as a sub-sample robustness check.
