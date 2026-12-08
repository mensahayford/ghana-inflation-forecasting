# Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning

**Status: dataset stage complete; initial modelling stage complete. The result is a negative one —
no model beats the persistence benchmark by a statistically detectable margin at any horizon.**

This repository contains a verified, fully documented monthly macroeconomic dataset for Ghana, the
evidence supporting its feasibility for inflation forecasting at 1-, 3-, 6- and 12-month horizons,
and a rolling-origin evaluation of five benchmarks and six model specifications on that data.

---

## What this is

A monthly panel covering **1998M01 to 2026M10** (346 months), assembled only from official Ghanaian
sources — the Ghana Statistical Service (GSS) and the Bank of Ghana (BoG) — with every gap left as a
missing value and every value traceable to its source.

**Primary prediction target:** Ghana's monthly headline inflation rate (year-on-year, %),
**334 observations from 1999M01 to 2026M10 with no gaps**.

![Observation coverage by series](Documentation/figures/coverage_timeline.png)

The bars are observation spans, not continuity: the breaks inside them are genuine gaps, and they
are documented rather than filled.

---

## Repository contents

| Path | What is there |
|---|---|
| `Data/Raw/` | The 12 source files exactly as downloaded. Never modified, never overwritten. |
| `Data/Processed/` | Analysis-ready outputs: the panel, the CPI block, the indicator block, the validation register, the missingness register, the feature matrix, the forecast log and the scoreboard |
| `Data/Reference/` | Text extraction of the BoG PDF, kept for audit |
| `Notebooks/` | Six executed notebooks: inspection, panel construction, validation, targets and features, benchmarks and models, results and diagnostics |
| `Documentation/` | Source register, data-quality report, integration feasibility, academic feasibility report, modelling report, Excel inventory, figures |
| `Research/` | Investigation narrative and the reproducible scripts that downloaded, parsed and generated everything |
| `*.md` (root) | Project governance: decisions, inventory, status, TODO, changelog, handover |

---

## Quick start

```bash
python -m venv .venv && . .venv/Scripts/activate    # Windows
pip install pandas numpy matplotlib openpyxl scikit-learn statsmodels scipy jupyterlab

jupyter lab Notebooks/01_data_inspection.ipynb
```

Run the notebooks in order (`01` → `06`). They read only `Data/Raw/` and the processed exports, and
write only to `Data/Processed/` and `Documentation/figures/`. All six run end to end with zero
errors. Notebook 05 refits every model at every monthly origin and takes 10-20 minutes.

The panel is a plain CSV, so it can also be used directly:

```python
import pandas as pd
panel = pd.read_csv("Data/Processed/ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
print(panel["headline_inflation_yoy"].describe())
```

---

## Data sources

| Source | Series | Coverage |
|---|---|---|
| [GSS StatsBank](https://statsbank.statsghana.gov.gh/) (PxWeb API) | CPI and inflation, PPI, exchange rates, interest rates, monetary aggregates | 1971–2026 depending on table |
| [BoG Summary of Economic and Financial Data](https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/), Nov 2026 | CPI republication, policy rate, 91-day bill, M2 | 2025M10–2026M10 (rolling 13 months) |
| [BoG Database Portal](https://www.bog.gov.gh/economic-data/) | Exchange rates, interest rates, monetary survey | used for validation and one extension |
| [BoG Monetary Policy Rate Trends](https://www.bog.gov.gh/monetary-policy/policy-rate-trends/) | All MPC decisions | 2002M11–2026M10 |

Full citation details, access dates and verification steps: `Documentation/Source_Register.md`.

---

## What was verified

`Data/Processed/validation_checks.csv` records 24 checks: **17 PASS, 1 REVIEW, 0 FAIL, 6 other**
(4 confirmed source defects and 2 checks that cannot run because the sources never overlap).

Inter-source agreement on the overlaps:

| Comparison | Overlap | Max difference |
|---|---|---|
| Headline and food CPI, GSS vs BoG | 4 months | **0.0000** |
| Monetary policy rate, MPC table vs BoG Summary | 13 months | **0.00** |
| GHS/USD monthly average, GSS vs BoG portal | 68 months | **0.01 GHS** |

---

## Findings worth knowing before you use this data

**1. The GSS non-food CPI series is defective from 2021M01.** The non-food index is an exact copy of
the food index in 61 of 61 months, and the published non-food rate contradicts GSS's own headline and
food rates by up to 21 percentage points. It is excluded from 2021M01. A reconstruction validated
against the BoG republication to 0.36 pp is stored separately as `DERIVED` and is **not** part of the
panel. See `DECISIONS.md` D-005 and D-006.

**2. The 91-day bill and M2 have a 14-month gap** (2024M08–2025M09). Their extension from 2025M10
cannot be overlap-validated because the GSS and BoG series never share a month. It is included but
labelled unvalidated.

**3. The policy rate starts in 2002M11, not 1971.** The GSS interest-rate table has a "monetary policy
rate" column reaching back to 1971, but its pre-2003 values describe the earlier rediscount/prime-rate
regime. It is kept as a reference series only (`policy_rate_gss_legacy`).

**4. Nothing has been imputed.** No interpolation, no forward-fill, no back-fill, no repeated
annual values. Every gap is `NaN` and is registered in `Data/Processed/panel_missingness.csv`.

---

## Usable sample sizes

Months in which all listed variables are observed (`Data/Processed/panel_complete_cases.csv`):

| Feature set | Months |
|---|---|
| Headline inflation | 334 |
| + exchange rate | 334 |
| + policy rate | 288 |
| + 91-day bill + M2 | 274 |
| + PPI (full set) | 216 |

---

## Modelling result

Rolling-origin evaluation, monthly origins from 2010M01, expanding window, `h`-month embargo, no
hyperparameter tuning. MAE in percentage points.

| Horizon | Best model | MAE | Persistence MAE | Gain | Diebold–Mariano p |
|---|---|---|---|---|---|
| 1 month | ridge | 1.529 | 1.610 | 5.0% | 0.354 |
| 3 months | base_drift | 2.776 | 2.862 | 3.0% | 0.746 |
| 6 months | base_drift | 4.079 | 4.335 | 5.9% | 0.468 |
| 12 months | persistence | 7.017 | 7.017 | none | — |

![Percentage improvement over persistence, by horizon](Documentation/figures/fig_skill_by_horizon.png)

Above zero is better than persistence. Only `ridge` clears it at one month (by 5%), and `base_drift`
clears it modestly at 3 and 6 months. The tree ensembles sit far below zero at every horizon.

**No model beats persistence by a statistically detectable margin at any horizon.** Gradient
boosting and random forests are 18–66% *worse* than persistence; ARIMA is worse at 3 and 6 months.
`base_drift` and `drift_only` are algebraic restatements of persistence, not independent competitors —
the index-based version differs from the published rate by a median of 0.06 pp.

That average hides a sign switch. Split by regime, the same models are **worse** than persistence by
up to 75% in the calm 2010–2019 period and **better** by 20–35% during the 2022–2026 crisis and
disinflation. The two cancel. The relationship is regime-dependent and, with one episode of evidence,
unproven — not a forecasting system.

One methodological finding is worth more than the scoreboard: the planning-stage exploratory
benchmark used `y(t)`, which GSS has not published at the origin. Corrected to `y(t-1)`, the
one-month persistence error is 1.610 instead of 0.877 — a **45.5% understatement**.

Full detail, including the look-ahead exhibit and the regime split:
`Documentation/Modelling_Report.md`.

---

## Horizon feasibility

| Horizon | Verdict | Error band |
|---|---|---|
| 1 month | Feasible and well supported | about ±1.6 pp |
| 3 months | Feasible | about ±2.9 pp |
| 6 months | Conditionally feasible — depends on structural stability | about ±4.3 pp |
| 12 months | **Not a forecast deliverable** — no model beats persistence | about ±7.0 pp |

Reasoning and the full risk assessment: `Documentation/Project_Data_Feasibility.md` and
`Documentation/Modelling_Report.md`.

---

## Licence

Code in this repository is released under the MIT Licence — see `LICENSE`.

**The data are not covered by that licence.** The source datasets remain the property of their
publishers and are included here so that the results can be reproduced. See `DATA_NOTICE.md`.

---

## Citation

```
Mensah, H. (2026). Ghana Inflation Analysis and Forecasting Using Business Intelligence and
Machine Learning: verified monthly dataset and rolling-origin forecast evaluation [Data set and
code]. GitHub. https://github.com/mensahayford/ghana-inflation-forecasting
```

---

## A note on scope

This repository stops at data and an evaluation of models on that data. There is no dashboard, no
application, no deployment and no automated forecast service, and none of those may be added without
the project owner's explicit authorisation. The `TODO.md` and `PROJECT_STATUS.md` files record
exactly what is and is not done.
