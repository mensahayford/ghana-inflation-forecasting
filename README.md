# Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning

**Status: dataset research and feasibility stage complete. No model has been trained, no forecast
has been produced, and the research topic is not yet approved for the modelling stage.**

This repository contains a verified, fully documented monthly macroeconomic dataset for Ghana and
the evidence supporting its feasibility for inflation forecasting at 1-, 3-, 6- and 12-month
horizons.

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
| `Data/Processed/` | Analysis-ready outputs: the panel, the CPI block, the indicator block, the validation register, the missingness register |
| `Data/Reference/` | Text extraction of the BoG PDF, kept for audit |
| `Notebooks/` | Three executed notebooks: inspection, panel construction, validation |
| `Documentation/` | Source register, data-quality report, integration feasibility, academic feasibility report, Excel inventory, figures |
| `Research/` | Investigation narrative and the reproducible scripts that downloaded and parsed everything |
| `*.md` (root) | Project governance: decisions, inventory, status, TODO, changelog, handover |

---

## Quick start

```bash
python -m venv .venv && . .venv/Scripts/activate    # Windows
pip install pandas numpy matplotlib openpyxl jupyterlab

jupyter lab Notebooks/01_data_inspection.ipynb
```

Run the notebooks in order (`01` → `02` → `03`). They read only `Data/Raw/` and write only to
`Data/Processed/` and `Documentation/figures/`. All three run end to end with zero errors.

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

## Horizon feasibility

| Horizon | Verdict |
|---|---|
| 1 month | Feasible and well supported |
| 3 months | Feasible |
| 6 months | Conditionally feasible — depends on structural stability |
| 12 months | Conditionally feasible — exploratory, with explicit error reporting |

Reasoning and the full risk assessment: `Documentation/Project_Data_Feasibility.md`.

---

## Licence

Code in this repository is released under the MIT Licence — see `LICENSE`.

**The data are not covered by that licence.** The source datasets remain the property of their
publishers and are included here so that the results can be reproduced. See `DATA_NOTICE.md`.

---

## Citation

```
Mensah, H. (2026). Ghana Inflation Analysis and Forecasting Using Business Intelligence and
Machine Learning: verified monthly dataset and feasibility assessment (Version 1.0) [Data set
and code]. GitHub. https://github.com/mensahayford/ghana-inflation-forecasting
```

---

## A note on scope

This repository stops at data. There is no model, no forecast, no dashboard, no application and no
deployment, and none of those may be added without the project owner's explicit authorisation. The
`TODO.md` and `PROJECT_STATUS.md` files record exactly what is and is not done.
