# PROJECT STATUS

**Project:** Ghana Inflation Analysis and Forecasting
**Stage:** PROJECT COMPLETION - analysis, BI layer and documentation finished
**Status date:** 2026-12-09
**Public repository:** https://github.com/mensahayford/ghana-inflation-forecasting

Academic topic approval is an institutional process running in parallel. It is **not** a development
prerequisite and no deliverable is waiting on it (`DECISIONS.md` D-022).

---

## 1. Where the project stands

| Deliverable | State | Location |
|---|---|---|
| Verified primary Ghana inflation dataset | **DONE** | `Data/Processed/ghana_monthly_analysis_panel.csv` |
| Supporting datasets with documented sources | **DONE** | same panel, `Documentation/Source_Register.md` |
| Dataset inventory and quality reports | **DONE** | `Documentation/Dataset_Inventory.xlsx`, `Data_Quality_Report.md` |
| Integration and feasibility evidence | **DONE** | `Documentation/Integration_Feasibility.md`, `Project_Data_Feasibility.md` |
| Point-in-time feature matrix and embargo audit | **DONE** | `feature_matrix.csv`, `embargo_audit.csv`, `publication_lags.csv` |
| Benchmarks and candidate models, scored out of sample | **DONE** | `forecast_log.csv`, `forecast_scoreboard.csv` |
| Regime diagnostics and figures | **DONE** | `scoreboard_by_regime.csv`, `Documentation/figures/fig_*.png` |
| Descriptive analysis and four pre-declared robustness checks | **DONE** | notebook 07; 13 CSVs in `Data/Processed/` |
| Modelling report | **DONE** | `Documentation/Modelling_Report.md` (15 sections) |
| BI exports: star schema, dictionary, manifest, relationships | **DONE** | `Data/BI/` (17 tables, 20 relationships, 71 checks) |
| Power BI implementation guide (model, DAX, page spec) | **DONE** | `Documentation/PowerBI_Implementation_Guide.md` |
| `.pbix` dashboard file | **NOT PRODUCED** | Power BI Desktop is not installed (`DECISIONS.md` D-023) |
| Academic report | **DONE** | `Documentation/Academic_Report.md` |
| Release gate | **DONE** | `Research/scripts/verify_outputs.py` - 71 checks, 0 failures |

Eight notebooks (01-08) run end to end with zero errors in the Anaconda base environment.

---

## 2. The dataset in one table

| Item | Value |
|---|---|
| Analysis panel | `Data/Processed/ghana_monthly_analysis_panel.csv` |
| Shape | 346 rows x 19 columns (18 variables + `date`) |
| Span | 1998M01 - 2026M10 (complete monthly grid) |
| Primary target | `headline_inflation_yoy`, 334 observations (1999M01-2026M10), **no gaps** |
| Supporting indicators | CPI index, food and non-food inflation, PPI, GHS/USD (average and end-of-period), policy rate, 91-day T-bill, M2 |
| Imputation applied | **None.** Every gap is `NaN` and is registered in `panel_missingness.csv` |
| Sources | GSS StatsBank (PxWeb API) + Bank of Ghana (Summary Nov-2026, portal tables, MPC decisions) |

---

## 3. Validation outcome

`Data/Processed/validation_checks.csv` records 24 dataset checks: **17 PASS, 1 REVIEW, 0 FAIL**, plus
6 that are neither (4 confirmed source defects, 2 checks that cannot run because the sources never
overlap).

* GSS and the BoG *Summary* agree to **0.0** on headline and food CPI in all four overlapping months.
* The BoG MPC table and the BoG *Summary* agree to **0.00** on the policy rate in all 13 months.
* GSS and the BoG portal agree to **0.01 GHS** on the GHS/USD monthly average across 68 months.
* The feature matrix reproduces the published target exactly (max absolute difference 0.0).

The release gate adds 71 independent checks over the analysis outputs and BI exports: scoreboard
recomputation, regime ratios, look-ahead table, feature rebuild, robustness tables, foreign keys, row
counts and report quotes. Current state: **71 passed, 0 failed**
(`Data/Processed/verification_results.csv`).

---

## 4. Modelling result

**Setup.** Target `headline_inflation_yoy` at horizons 1, 3, 6 and 12 months. Features: inflation
history, food inflation, monthly CPI changes, GHS/USD, the policy rate and the mechanical base term.
Rolling origin, expanding window, 190-201 evaluation origins per horizon from 2010M01, with an
`h`-month embargo and fixed hyperparameters (`DECISIONS.md` D-016 to D-019).

| Horizon | Best model | MAE | Persistence MAE | Gain | DM p-value |
|---|---|---|---|---|---|
| 1 month | ridge | 1.529 | 1.610 | 5.0% | 0.354 |
| 3 months | base_drift | 2.776 | 2.862 | 3.0% | 0.746 |
| 6 months | base_drift | 4.079 | 4.335 | 5.9% | 0.468 |
| 12 months | persistence | 7.017 | 7.017 | none | - |

**No model beats persistence by a statistically detectable margin at any horizon.** Sixteen of the
37 horizon-model comparisons are significant at the 5% level, and every one is a loss: the tree
ensembles and ARIMA are 18-88% *worse* than persistence.

**The pooled average hides a sign switch.** Split by regime, the same models are *worse* than
persistence by up to 75% in the calm 2010-2019 period and *better* by 20-35% during the 2022-2026
crisis and disinflation (`Data/Processed/scoreboard_by_regime.csv`). The result is reported as
**regime-dependent and unproven**, not as a forecasting system.

**Pre-declared robustness (`DECISIONS.md` D-024).** Restarting in 2015M01, `base_drift` is 17% better
than persistence at h=1 (DM p = 0.020) and 17% at h=3 (p = 0.054); ridge is 6% better (p = 0.317).
Directional accuracy is 0.658/0.650/0.642 for `base_drift` against 0.49 for the trees. MASE ranks the
models exactly as MAE does. None of the checks overturns the headline result.

**The methodological finding.** The planning-stage exploratory benchmark used `y(t)`, which GSS has
not published at the origin. Corrected, the persistence error at one month is 1.610 rather than 0.877
- a 45.5% understatement (`DECISIONS.md` D-020).

---

## 5. Business-intelligence layer

`Data/BI/` holds a documented star schema built by notebook 08 from the verified outputs: six
dimensions, eleven fact tables, 7,290 forecast rows, a 124-entry data dictionary, a manifest, 20
relationships and a 71-check validation report. All keys resolve; all row counts reconcile; the
scoreboard recomputes from the fact table.

Power BI Desktop is **not installed** on the build machine, so no `.pbix` exists and none is claimed.
`Documentation/PowerBI_Implementation_Guide.md` supplies the data model, the DAX measures (including
the accuracy, error-band and robustness measures), six page specifications, the build checklist and
the reconciliation targets (ridge h=1 MAE 1.529, persistence 1.610, band -3.117 to 4.039, look-ahead
45.5%).

---

## 6. Known limitations (stated in the academic report)

| Limitation | Size | Handling |
|---|---|---|
| GSS non-food CPI defective from 2021M01 | 57 months missing | Excluded and flagged; BoG supplies 2025M10+; the DERIVED reconstruction is **not** used in any model |
| T-bill and M2 gap | 14 months (2024M08-2025M09) | Left missing; not model inputs (`DECISIONS.md` D-016, D-025) |
| Policy rate starts 2002M11 | 58 months | Usable modelling sample starts 2003M11 |
| PPI starts 2006M12 | 104 months | Not used in the main model |
| End-of-period FX only from 2019M01 | 252 months | Average rate used as the FX variable |
| Small sample | 334 target observations; 60-273 training rows per origin | Fixed hyperparameters, no neural networks, rolling-origin validation |
| No real-time data vintages | whole sample | Final-revision snapshot; revisions are not modelled |
| Three regime breaks in the evaluation window | 2010-2026 | Reported separately by regime; no model transfers across them |
| No Power BI Desktop | - | Validated exports + guide; no `.pbix` |

---

## 7. Horizon verdicts

| Horizon | Verdict | Evidence |
|---|---|---|
| 1 month | **Primary.** MAE 1.53-1.61 pp; central 90% band about 7 pp | No significant model gain, but the benchmark itself is usable |
| 3 months | **Primary.** MAE about 2.8-2.9 pp; band about 13 pp | No significant model gain |
| 6 months | **Secondary.** MAE about 4.1-4.3 pp; band about 24 pp | Persistence only |
| 12 months | **Descriptive only.** MAE about 7.0 pp; band about 42 pp | Every model at or worse than persistence; no base term exists at the origin |

---

## 8. What has explicitly NOT been done

* No `.pbix`, application, API, deployment or automated forecast service exists.
* No neural network of any kind.
* No hyperparameter tuning on the evaluation window.
* No feature selection using out-of-sample results.
* No derived or imputed value is used as a model input.
* No annual or quarterly series has been converted to monthly.
* No raw file has been modified, renamed or deleted.

---

## 9. Open items

None are blocking. The remaining optional items are recorded in `TODO.md` section C: official CPI
weights for the derived non-food reconstruction, an inflation-expectations series if one can be
verified, COICOP sub-indices, additional predictors with genuinely new information, and a Power BI
build on a machine with Desktop installed.

---

## 10. Recommended next action

If the project is to be extended, the only defensible direction is **more informative predictors** -
fuel and utility prices, food production or rainfall, fiscal aggregates - evaluated under the same
rolling-origin protocol. Adding model capacity without adding information is exactly what this
project has shown not to work.
