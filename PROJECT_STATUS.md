# PROJECT STATUS

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** DATASET RESEARCH, ACQUISITION AND FEASIBILITY ASSESSMENT
**Status date:** 2026-12-08
**Public repository:** https://github.com/mensahayford/ghana-inflation-forecasting
**Approval status:** The research topic has **NOT** yet been approved. No modelling, forecasting,
dashboard or application work has been started and none may start without the user's explicit
authorisation.

---

## 1. Where the project stands

The current stage is **substantially complete**. A verified, documented monthly dataset now exists
for the primary prediction target and for the main supporting indicators, and the evidence needed to
defend the topic academically has been produced.

| Deliverable required by the stage definition | State | Location |
|---|---|---|
| Verified primary Ghana inflation dataset | **DONE** | `Data/Processed/ghana_monthly_analysis_panel.csv`, `cpi_monthly.csv` |
| Collection of relevant supporting datasets | **DONE** | same panel, `indicators_monthly.csv` |
| Documented source for every dataset | **DONE** | `Documentation/Source_Register.md`, `DATA_INVENTORY.md` |
| Dataset inventory | **DONE** | `Documentation/Dataset_Inventory.xlsx` (6 sheets, 19 datasets) |
| Data quality and coverage report | **DONE** | `Documentation/Data_Quality_Report.md` |
| Evidence that datasets align | **DONE** | `Documentation/Integration_Feasibility.md` |
| Honest assessment of 1/3/6/12-month feasibility | **DONE** | `Documentation/Project_Data_Feasibility.md` §3 |
| Feasibility report for academic presentation | **DONE** | `Documentation/Project_Data_Feasibility.md` |
| Published, reproducible archive | **DONE** | https://github.com/mensahayford/ghana-inflation-forecasting (public) |

Everything listed above is reproducible from the three notebooks, which run end-to-end with zero
errors in the Anaconda base environment.

---

## 2. The dataset in one table

| Item | Value |
|---|---|
| Analysis panel | `Data/Processed/ghana_monthly_analysis_panel.csv` |
| Shape | 346 rows x 19 columns (18 variables + `date`) |
| Span | 1998M01 - 2026M10 (complete monthly grid) |
| Primary target | `headline_inflation_yoy`, 334 observations (1999M01-2026M10), **no gaps** |
| Supporting indicators | CPI index, food inflation, non-food inflation, PPI, GHS/USD (average and end-of-period), monetary policy rate, 91-day T-bill, M2 |
| Imputation applied | **None.** Every gap is `NaN` and is registered in `panel_missingness.csv` |
| Sources | GSS StatsBank (PxWeb API) + Bank of Ghana (Summary Nov-2026, portal tables, MPC decisions) |

---

## 3. Validation outcome

`Data/Processed/validation_checks.csv` records 24 checks:

* **17 PASS** - structure, continuity, positivity, cross-source overlaps, internal reproducibility.
* **1 REVIEW** - the 1999-2005 year-on-year rate is not exactly reproducible from the chain-linked
  CPI index (max 2.1 pp) because of historical index splice points. The published rate is
  authoritative and is the target; this is documented, not hidden.
* **6 other** - 4 confirmed source defects (the GSS non-food block, all traced to the same defect)
  and 2 checks that cannot be run at all because the two sources never overlap (T-bill, M2).
* **0 FAIL**.

Key evidence:

* GSS and the BoG *Summary* agree to **0.0** on headline and food CPI in all four overlapping months.
* The BoG MPC table and the BoG *Summary* agree to **0.00** on the policy rate in all 13 months.
* GSS and the BoG portal agree to **0.01 GHS** on the GHS/USD monthly average across 68 months.

---

## 4. Known limitations (must be stated in the thesis)

| Limitation | Size | Handling |
|---|---|---|
| GSS non-food CPI defective from 2021M01 | 57 months missing | Excluded and flagged; BoG supplies 2025M10+; a DERIVED reconstruction is stored separately |
| T-bill and M2 gap | 14 months (2024M08-2025M09) | Left missing; extensions flagged "unvalidated by overlap" |
| Policy rate starts 2002M11 | 58 months | Sample for policy-rate models starts 2002M11 |
| PPI starts 2006M09 | 104 months | Sample for PPI models starts 2007M09 |
| End-of-period FX only from 2019M01 | 252 months | Average rate used as the main FX variable |
| GSS StatsBank update lag | data to 2026M01 | BoG Summary extends CPI to 2026M10 |
| Small sample for machine learning | 274-334 months | Parsimonious models, rolling-origin validation |

---

## 5. Horizon feasibility (summary)

| Horizon | Verdict | Usable target observations |
|---|---|---|
| 1 month | **Feasible and well supported** | 273-333 |
| 3 months | **Feasible** | 271-331 |
| 6 months | **Conditionally feasible** | 268-328 |
| 12 months | **Conditionally feasible** | 262-322 |

The 6- and 12-month horizons are numerically possible but depend on structural stability, which the
2021-2023 shocks challenge. They should be presented as secondary/exploratory horizons with explicit
error reporting, not as guaranteed deliverables.

---

## 6. What has explicitly NOT been done

* No model has been trained, estimated or evaluated.
* No ARIMA, regression, machine-learning or deep-learning code exists.
* No forecast has been produced.
* No dashboard, application, API or deployment exists.
* No annual or quarterly series has been converted to monthly.
* No value has been interpolated, back-filled, forward-filled or repeated.
* No raw file has been modified, renamed or deleted.

---

## 7. Decisions awaiting the user

1. **Approve or reject the DERIVED non-food reconstruction** for 2021M01-2025M09
   (`Data/Processed/nonfood_reconstruction_derived.csv`, `DECISIONS.md` D-006). It is validated to
   0.36 pp against the BoG republication but is not an official observation.
2. **Decide whether to close the T-bill/M2 gap** by downloading the monthly BoG *Summary* archive for
   2024M08-2025M09 (14 PDFs). This would upgrade those series from "unvalidated extension" to
   "overlap-validated".
3. **Confirm the horizon set** to be claimed in the proposal: 1 and 3 months unconditionally, and
   6 and 12 months as conditional.
4. **Confirm that the topic is approved**, which is the precondition for the modelling stage.

---

## 8. Next stage (blocked until approval)

When the user authorises the modelling stage, the entry point is
`Data/Processed/ghana_monthly_analysis_panel.csv` plus the rules in
`Documentation/Integration_Feasibility.md` §8 (publication-lag discipline, no forward filling, no
look-ahead). Nothing else needs to be collected first.
