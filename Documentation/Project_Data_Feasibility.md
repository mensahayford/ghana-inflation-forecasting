# Data Feasibility Report (for academic topic approval)

**Project title:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Prepared:** 2026-12-01
**Status:** dataset research and feasibility stage complete. The modelling stage followed on
2026-12-08; its results are in `Documentation/Modelling_Report.md`. This document is retained as the
feasibility assessment written before any model was estimated, and its verdicts are cross-referenced
there rather than rewritten.

---

## 1. What the study proposes to do

To analyse Ghana's monthly headline inflation, examine its relationship with a small set of
macroeconomic indicators, and forecast inflation **1, 3, 6 and 12 months ahead**, comparing
statistical and machine-learning approaches and presenting the results through a business-
intelligence layer.

The primary prediction target is **Ghana's monthly headline inflation rate (year-on-year, %)**.
Food and non-food inflation are supporting analytical variables, not separate targets.

---

## 2. Data required vs data obtained

| Requirement | Obtained | Source | Coverage | Verdict |
|---|---|---|---|---|
| Monthly headline inflation | Yes | GSS StatsBank (+ BoG Summary for 2026M02-2026M10) | 1999M01-2026M10, 334 months, no gaps | **Fully met** |
| CPI index (for derived measures) | Yes | GSS StatsBank | 1998M01-2026M10, 346 months | **Fully met** |
| Food inflation | Yes | GSS + BoG | 1999M01-2026M10 | **Fully met** |
| Non-food inflation | Partly | GSS (to 2020M12) + BoG (2025M10+) | 2021M01-2025M09 missing (57 months) | **Partly met** |
| Exchange rate (GHS/USD) | Yes | GSS + BoG portal | 1998M01-2026M10, monthly average | **Fully met** |
| Monetary policy rate | Yes | BoG MPC decisions | 2002M11-2026M10 | **Met** (shorter sample) |
| 91-day Treasury bill rate | Yes | GSS + BoG Summary | 1998M01-2024M07, 2025M10-2026M10 | **Met with a 14-month gap** |
| Broad money (M2) | Yes | GSS + BoG Summary | 1999M01-2024M07, 2025M10-2026M10 | **Met with a 14-month gap** |
| Producer Price Index | Yes | GSS StatsBank | 2006M09-2026M10 | **Met** (shorter sample) |
| COICOP division inflation (supplementary) | Yes | GSS StatsBank | 16 products, 1998M01-2026M01 | **Available if needed** |

No required series is missing entirely. The two limitations (non-food 2021-2025, T-bill/M2
2024-2025) are documented and quantified rather than hidden.

---

## 3. Sample size and horizon feasibility

### 3.1 Observations available

| Target definition | Usable target observations |
|---|---|
| Headline inflation, 1999M01-2026M10 | 334 |
| ... with FX features (no change) | 334 |
| ... with policy rate | 288 |
| ... with policy rate + T-bill + M2 | 274 |
| ... with PPI | 216-230 |

### 3.2 Effect of the forecast horizon

For an *h*-step-ahead forecast, the last *h* months cannot be used as targets, so the effective
sample is roughly `N - h`:

| Horizon | With 334 obs | With 288 obs | With 274 obs |
|---|---|---|---|
| 1 month | 333 | 287 | 273 |
| 3 months | 331 | 285 | 271 |
| 6 months | 328 | 282 | 268 |
| 12 months | 322 | 276 | 262 |

### 3.3 Verdict by horizon

| Horizon | Feasibility | Reasoning |
|---|---|---|
| **1 month** | **Feasible and well supported** | 273-333 targets; strong persistence in monthly inflation; enough observations for a parsimonious model and for time-series cross-validation |
| **3 months** | **Feasible** | 271-331 targets; still ample for a small feature set; the main risk is the 2022-2023 volatility regime |
| **6 months** | **Conditionally feasible** | 268-328 targets, but forecast skill at this horizon depends on structural stability, which the 2021-2023 shocks challenge. Should be reported as a secondary horizon |
| **12 months** | **Conditionally feasible** | 262-322 targets are numerically sufficient, but annual-ahead inflation forecasting in a small open economy is dominated by regime change; should be presented as an exploratory horizon with honest error reporting |

**Important honesty point:** 274-334 monthly observations is a *small* sample for machine learning.
The study must therefore use parsimonious feature sets, regularisation, and time-series
cross-validation (rolling/expanding windows), and must never report in-sample fit as forecast
performance. This is a design constraint, not a data failure, and it is a legitimate finding to
present at topic-approval stage.

---

## 4. Why the topic is defensible

1. **A verified primary dataset exists.** Monthly headline inflation is complete, continuous and
   confirmed by two official sources where they overlap. This is the single most important
   feasibility condition, and it is satisfied.
2. **The supporting indicators are genuinely monthly**, not annual data stretched to look monthly.
   The panel contains no synthetic or repeated observations.
3. **The data support the proposed methods.** 274-334 usable months allow lag-based features,
   rolling-origin evaluation and a comparison of statistical and machine-learning models.
4. **The limitations are known and bounded.** The non-food gap and the T-bill/M2 gap are specific,
   dated and documented, so the research design can be adjusted around them instead of collapsing.
5. **There is a clear BI angle.** The panel is a tidy monthly table that can feed a dashboard of
   inflation, food/non-food, exchange rate, policy rate and money growth without further data work.

---

## 5. Risks and mitigations

| Risk | Likelihood | Mitigation already in place |
|---|---|---|
| GSS stops updating StatsBank (last update 2026-02-05; maintenance notice) | Medium | BoG Summary provides a 13-month rolling official republication; document the fallback |
| CPI revisions after rebasing | Medium | Published rates used as the target; revisions documented when they occur |
| Non-food gap affects disaggregated analysis | High (already realised) | Exclude 2021-2025, or use the validated derived series with supervisor approval |
| T-bill/M2 gap weakens monetary features | Medium | Gap left missing; models can use policy rate + FX only (288 obs) |
| Small sample for ML | High | Parsimonious models, regularisation, rolling-origin validation, honest reporting |
| Regime change (2022 spike, 2023-2026 disinflation) | High | Report sub-sample robustness; avoid claiming a single stable relationship |
| Publication lags cause look-ahead bias | Medium | Lag every feature to its publication date (rule recorded in `Integration_Feasibility.md`) |

---

## 6. Optional data that would strengthen the study

These are **not required** for approval and have not been collected:

1. **BoG monthly Summary archive (2024-2025).** Downloading the monthly PDFs for 2024M08-2025M09
   would fill the T-bill and M2 gap by overlap-validated extraction. Effort: moderate; value: high
   for the monetary features.
2. **GSS CPI weights (2021 base).** Would let the non-food reconstruction be done with the official
   weight instead of an estimated one. Effort: low if published; value: medium.
3. **BoG inflation expectations survey.** If a monthly series exists, it would add an
   expectations channel. Effort: unknown; must be verified before being promised.
4. **COICOP division series** (already in the CPI file). Would allow tradable/non-tradable or
   transport/fuel analysis without new collection. Effort: low; value: medium.

---

## 7. Conclusion

The topic **"Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine
Learning"** is **data-feasible**.

* A verified, documented, gap-honest monthly dataset exists for the primary target and for the
  main supporting indicators.
* The 1-month and 3-month horizons are strongly supported; the 6-month and 12-month horizons are
  numerically feasible but should be presented as conditional on model stability and reported with
  explicit error metrics.
* No modelling, forecasting or dashboard work has been started, in line with the approved scope.

The remaining work before modelling can begin is documentation review by the supervisor and an
explicit decision on the optional datasets in section 6.
