# PROJECT STATUS

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** MODELLING (authorised 2026-12-08, `DECISIONS.md` D-015)
**Status date:** 2026-12-08
**Public repository:** https://github.com/mensahayford/ghana-inflation-forecasting
**Approval status:** The academic topic is **NOT** yet approved by the institution. The *modelling
stage* is authorised by the project owner. No dashboard, application, API or deployment exists and
none may start without explicit authorisation.

---

## 1. Where the project stands

Two stages are complete: the dataset stage and an initial modelling stage.

| Deliverable | State | Location |
|---|---|---|
| Verified primary Ghana inflation dataset | **DONE** | `Data/Processed/ghana_monthly_analysis_panel.csv` |
| Supporting datasets with documented sources | **DONE** | same panel, `Documentation/Source_Register.md` |
| Dataset inventory and quality reports | **DONE** | `Documentation/Dataset_Inventory.xlsx`, `Data_Quality_Report.md` |
| Integration and feasibility evidence | **DONE** | `Documentation/Integration_Feasibility.md`, `Project_Data_Feasibility.md` |
| Published, reproducible archive | **DONE** | https://github.com/mensahayford/ghana-inflation-forecasting |
| Point-in-time feature matrix and embargo audit | **DONE** | `feature_matrix.csv`, `embargo_audit.csv`, `publication_lags.csv` |
| Benchmarks and candidate models, scored out of sample | **DONE** | `forecast_log.csv`, `forecast_scoreboard.csv` |
| Regime diagnostics and figures | **DONE** | `scoreboard_by_regime.csv`, `Documentation/figures/fig_*.png` |
| Modelling report | **DONE** | `Documentation/Modelling_Report.md` |
| Dashboard / application / deployment | **NOT STARTED** | requires separate authorisation |

Six notebooks (01-06) run end to end with zero errors in the Anaconda base environment.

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

`Data/Processed/validation_checks.csv` records 24 checks: **17 PASS, 1 REVIEW, 0 FAIL**, plus
6 that are neither (4 confirmed source defects, 2 checks that cannot run because the sources never
overlap).

* GSS and the BoG *Summary* agree to **0.0** on headline and food CPI in all four overlapping months.
* The BoG MPC table and the BoG *Summary* agree to **0.00** on the policy rate in all 13 months.
* GSS and the BoG portal agree to **0.01 GHS** on the GHS/USD monthly average across 68 months.
* The feature matrix reproduces the published target exactly (max absolute difference 0.0).

---

## 4. Modelling result (new)

**Setup.** Target `headline_inflation_yoy` at horizons 1, 3, 6 and 12 months. Features: inflation
history, GHS/USD and the policy rate. Rolling origin, expanding window, 190-201 evaluation origins
per horizon from 2010M01, with an `h`-month embargo and fixed hyperparameters
(`DECISIONS.md` D-016 to D-019).

| Horizon | Best model | MAE | Persistence MAE | Gain | DM p-value |
|---|---|---|---|---|---|
| 1 month | ridge | 1.529 | 1.610 | 5.0% | 0.354 |
| 3 months | base_drift | 2.776 | 2.862 | 3.0% | 0.746 |
| 6 months | base_drift | 4.079 | 4.335 | 5.9% | 0.468 |
| 12 months | persistence | 7.017 | 7.017 | none | - |

**No model beats persistence by a statistically detectable margin at any horizon.** The gradient
boosting and random forest models are 18-66% *worse* than persistence at every horizon. ARIMA on the
price level is worse still at 3 and 6 months.

**The pooled average hides a sign switch.** Split by regime, the same models are *worse* than
persistence by up to 75% in the calm 2010-2019 period and *better* by 20-35% during the 2022-2026
crisis and disinflation (`Data/Processed/scoreboard_by_regime.csv`). The two cancel. The result is
therefore reported as **regime-dependent and unproven** - one episode of 30 months is not validation - rather
than as a forecasting system.

**The methodological finding.** The planning-stage exploratory benchmark used `y(t)`, which GSS has
not published at the origin. Corrected, the persistence error at one month is 1.610 rather than 0.877
- a 45.5% understatement. See `DECISIONS.md` D-020 and
`Data/Processed/lookahead_benchmark_comparison.csv`.

---

## 5. Known limitations (must be stated in the thesis)

| Limitation | Size | Handling |
|---|---|---|
| GSS non-food CPI defective from 2021M01 | 57 months missing | Excluded and flagged; BoG supplies 2025M10+; a DERIVED reconstruction is stored separately and is **not** used in any model |
| T-bill and M2 gap | 14 months (2024M08-2025M09) | Left missing; excluded from the main model (D-016) |
| Policy rate starts 2002M11 | 58 months | Usable modelling sample starts 2003M11 |
| PPI starts 2006M09 | 104 months | Not used in the main model |
| End-of-period FX only from 2019M01 | 252 months | Average rate used as the FX variable |
| Small sample | 334 target observations; 60-273 training rows per origin | Fixed hyperparameters, no neural networks, rolling-origin validation |
| No real-time data vintages | whole sample | The panel is a final-revision snapshot; revisions are not modelled |
| Three regime breaks in the evaluation window | 2010-2026 | Reported separately by regime; no model transfers across them |

---

## 6. Horizon verdicts

| Horizon | Verdict | Evidence |
|---|---|---|
| 1 month | **Feasible.** Parity with persistence, error band about ±1.6 pp | No significant model gain, but the benchmark itself is useful |
| 3 months | **Feasible.** Error band about ±2.9 pp | No significant model gain |
| 6 months | **Secondary, conditional.** Error band about ±4.3 pp | Persistence only |
| 12 months | **Not a forecast deliverable.** Error about ±7.0 pp against a standard deviation of 9.8 inside the evaluation window | Every model at or worse than persistence; no base term exists at the origin |

---

## 7. What has explicitly NOT been done

* No dashboard, application, API or deployment exists.
* No neural network of any kind.
* No hyperparameter tuning on the evaluation window.
* No feature selection using out-of-sample results.
* No derived or imputed value is used as a model input.
* The derived non-food reconstruction is **not** part of the panel or of any model.
* No annual or quarterly series has been converted to monthly.
* No raw file has been modified, renamed or deleted.

---

## 8. Decisions awaiting the user

1. **Approve or reject the DERIVED non-food reconstruction** (`DECISIONS.md` D-006). It is not used
   in any model, so this no longer blocks analysis.
2. **Decide whether to close the T-bill/M2 gap** by downloading the 14 monthly BoG *Summary* PDFs for
   2024M08-2025M09. This would only matter if those series are added to the model.
3. **Decide how to present the machine-learning result.** The tree ensembles underperform
   persistence by 18-66%. The options are: present it as a negative result (current approach), change
   the title, or add predictors that carry new information.
4. **Confirm that the academic topic is approved.** This is still outstanding.

---

## 9. Next stage (not authorised)

The only sensible next step for the modelling work is **more informative predictors** - fuel and
utility prices, food production or rainfall, fiscal aggregates. Adding model capacity without adding
information is exactly what this stage has shown not to work.

The business-intelligence layer (dashboard) is a separate stage and requires separate approval.
