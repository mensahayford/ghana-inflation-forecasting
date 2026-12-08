# Data Quality and Coverage Report

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** dataset research, acquisition and feasibility assessment (no modelling)
**Prepared:** 2026-12-01
**Evidence:** `Notebooks/01_data_inspection.ipynb`, `Notebooks/02_build_monthly_panel.ipynb`,
`Notebooks/03_validation_and_coverage.ipynb`, `Data/Processed/validation_checks.csv`

---

## 1. Headline result

| Question | Answer |
|---|---|
| Is there a verified monthly headline inflation series for Ghana? | **Yes.** 1999M01-2026M10, 334 observations, no gaps, no duplicates. |
| Is it internally consistent? | **Yes.** The published year-on-year rate is reproduced from the CPI index (max 0.5 pp from 2006; larger only at historical index splices in 1999-2005). |
| Is it confirmed by a second official source? | **Yes** where the sources overlap: GSS and the BoG *Summary of Economic and Financial Data* agree to **0.0** in all four common months. |
| Are the supporting indicators usable at monthly frequency? | **Yes**, with documented gaps: exchange rate (complete 1998-2026), policy rate (2002M11+), 91-day bill (gap 2024M08-2025M09), M2 (gap 2024M08-2025M09), PPI (2006M09+). |
| Is non-food inflation usable? | **Only partly.** GSS non-food is unusable 2021M01-2025M09; BoG supplies 2025M10-2026M10. A validated reconstruction exists but is stored separately and is **not** part of the analysis panel. |

---

## 2. Dataset-level checks

| Check | Result | Verdict |
|---|---|---|
| Panel rows vs calendar months, 1998M01-2026M10 | 346 rows for 346 months | PASS |
| Duplicate months | 0 | PASS |
| Chronological order | monotonic increasing | PASS |
| Non-positive price indices, FX or money stock | none | PASS |
| Infinite values | none | PASS |
| Rate ranges | headline 0.4-63.0%, food -11.1-76.8%, PPI 1.3-80.5%, policy 12.5-30.0%, T-bill 4.62-47.0% | PASS (all plausible for Ghana) |
| GSS CPI duplicate `(Indicator, Month, Product)` keys | 0 | PASS |
| GSS CPI month continuity | 337 consecutive months | PASS |
| GSS PPI duplicate months | 0 | PASS |

---

## 3. Cross-source validation

### 3.1 Series with a genuine overlap

| Series | Source A | Source B | Common months | Max absolute difference | Verdict |
|---|---|---|---|---|---|
| Headline CPI index | GSS StatsBank | BoG Summary Nov-2026 | 4 (2025M10-2026M01) | 0.0 | PASS |
| Food CPI index | GSS StatsBank | BoG Summary Nov-2026 | 4 | 0.0 | PASS |
| Headline inflation y/y | GSS StatsBank | BoG Summary Nov-2026 | 4 | 0.0 pp | PASS |
| Food inflation y/y | GSS StatsBank | BoG Summary Nov-2026 | 4 | 0.0 pp | PASS |
| Monetary policy rate | BoG MPC decision table | BoG Summary Nov-2026 | 13 (2025M10-2026M10) | 0.00 pp | PASS |
| GHS/USD monthly average | GSS StatsBank | BoG portal | 68 (2019M01-2024M08) | 0.01 GHS | PASS |
| Non-food CPI index | GSS StatsBank (raw) | BoG Summary Nov-2026 | 4 | **56.5 index points** | CONFIRMED DEFECT (GSS) |
| Non-food inflation y/y | GSS StatsBank (raw) | BoG Summary Nov-2026 | 4 | **8.6 pp** | CONFIRMED DEFECT (GSS) |

### 3.2 Series with no overlap

| Series | Source A ends | Source B starts | Consequence |
|---|---|---|---|
| 91-day Treasury bill rate | 2024M07 (GSS) | 2025M10 (BoG) | extension **cannot** be overlap-validated; flagged |
| Broad money M2 | 2024M07 (GSS) | 2025M10 (BoG) | extension **cannot** be overlap-validated; flagged |

Level continuity was checked instead:

* 91-day bill: 24.8% in 2024M07 -> 10.63% in 2025M10, consistent with the policy easing visible in
  the MPC table (27.0% -> 21.5% -> 18.0%).
* M2: 209.1bn GHS in 2024M07 -> 282.5bn GHS in 2025M10, a smooth continuation, which also confirms
  that the PDF column is in **billions of cedis** while the GSS column is in **cedis**.

### 3.3 Monetary policy rate: convention difference, not an error

The GSS interest-rate table and the BoG MPC decision table agree exactly in **252 of 261** common
months. The nine exceptions are months in which the policy rate changed during the month, because
GSS dates the rate to the **start** of the month and the BoG decision table dates it to the
**month end**:

| Month | GSS | BoG (month end) | Difference |
|---|---|---|---|
| 2002-11 | 24.5 | 25.5 | -1.0 |
| 2002-12 | 24.5 | 25.5 | -1.0 |
| 2005-03 | 18.5 | 15.5 | +3.0 |
| 2005-04 | 18.5 | 15.5 | +3.0 |
| 2007-10 | 12.5 | 13.5 | -1.0 |
| 2013-04 | 16.0 | 15.0 | +1.0 |
| 2015-07 | 22.0 | 24.0 | -2.0 |
| 2018-03 | 18.0 | 16.0 | +2.0 |
| 2018-04 | 18.0 | 16.0 | +2.0 |

The panel uses the BoG month-end convention (`DECISIONS.md` D-007). The GSS column is kept as
`policy_rate_gss_legacy` for reference only, because its pre-2003 values describe the earlier
rediscount/prime-rate regime, not the MPC policy rate.

---

## 4. The GSS non-food defect (detailed)

### 4.1 Symptom 1 - the index is a copy of the food index

From **2021M01 to 2026M01** the GSS non-food CPI index equals the food CPI index in **61 of 61
months** (within 0.15 index point). This is not plausible for two different baskets.

### 4.2 Symptom 2 - the published rate contradicts the published headline and food rates

Headline inflation is a weighted average of food and non-food inflation:

```
headline_t = w * food_t + (1 - w) * non_food_t
```

The food weight `w` estimated on 2019M01-2020M12 (where the GSS non-food series is still coherent)
is **w = 0.4311**, and the identity reproduces the published non-food rate in that window with a
maximum residual of **0.15 pp**.

Applying the same identity to 2021M01-2025M09 gives a non-food rate that departs from the published
GSS non-food rate by **9.0 pp on average and up to 21.0 pp**. The published GSS non-food rate is
therefore not consistent with GSS's own headline and food rates.

### 4.3 Independent confirmation from the Bank of Ghana

The BoG *Summary* republishes GSS CPI. For 2025M10-2026M10 the reconstructed rate matches the BoG
non-food rate with a maximum difference of **0.36 pp** (median 0.06 pp), while the raw GSS column is
wrong by up to 8.6 pp in the same months. Example (2025M10): headline 8.0%, food 9.5%,
BoG non-food 6.8%, GSS non-food **-1.8%**. With w = 0.4311 the implied non-food rate is 6.86%.

### 4.4 Treatment applied

| Period | Non-food source | Status |
|---|---|---|
| 1998M01-2020M12 | GSS StatsBank | valid, used |
| 2021M01-2025M09 | none | **missing (57 months), flagged** |
| 2025M10-2026M10 | BoG Summary | valid, used |

A reconstruction for the 57 missing months is stored in
`Data/Processed/nonfood_reconstruction_derived.csv`, clearly labelled **DERIVED**. It is **not**
merged into the analysis panel. Using it requires the supervisor's approval (`DECISIONS.md` D-006).

---

## 5. Missing data (nothing has been filled)

| Column | Observed | Missing | Missing blocks |
|---|---|---|---|
| `cpi_all_index` | 346 | 0 | - |
| `cpi_food_index` | 346 | 0 | - |
| `cpi_nonfood_index` | 289 | 57 | 2021-01..2025-09 |
| `headline_inflation_yoy` | 334 | 12 | 1998-01..1998-12 (no 12-month lag yet) |
| `headline_inflation_mom` | 345 | 1 | 1998-01 |
| `food_inflation_yoy` | 334 | 12 | 1998-01..1998-12 |
| `nonfood_inflation_yoy` | 277 | 69 | 1998-01..1998-12; 2021-01..2025-09 |
| `ppi_all_index` | 242 | 104 | 1998-01..2006-08 |
| `ppi_inflation_yoy` | 230 | 116 | 1998-01..2007-08 |
| `ppi_inflation_mom` | 241 | 105 | 1998-01..2006-09 |
| `fx_usdghs_avg` | 346 | 0 | - |
| `fx_usdghs_eop` | 94 | 252 | 1998-01..2018-12 (BoG portal starts 2019) |
| `policy_rate` | 288 | 58 | 1998-01..2002-10 (MPC series starts 2002M11) |
| `policy_rate_gss_legacy` | 319 | 27 | 2024-08..2026-10 |
| `tbill_91d` | 332 | 14 | 2024-08..2025-09 |
| `m2_level_ghc` | 320 | 26 | 1998-01..1998-12; 2024-08..2025-09 |
| `m2_growth_yoy` | 296 | 50 | 1998-01..1999-12; 2024-08..2026-09 (needs 12-month lag) |
| `fx_depreciation_yoy` | 334 | 12 | 1998-01..1998-12 |

Figures: `Documentation/figures/missingness_heatmap.png`, `coverage_timeline.png`.

---

## 6. Other quality issues found

| Issue | Detail | Treatment |
|---|---|---|
| GSS CPI dissemination lag | StatsBank `cpi.px` last updated 2026-02-05 and carries a GSS maintenance notice; the newest month is 2026M01 although the current date is 2026-12-01 | BoG Summary used to extend headline/food/non-food to 2026M10 |
| GSS interest/monetary tables stale | last month 2024M07 (exchange rates 2024M08) | BoG used for the recent extension; gaps documented |
| BoG portal default filter | exchange table returns 2019-2026 only, interest 1971-2023, monetary 2000-2023, although the underlying BoG series are longer | portal used only for validation/extension, never for long history |
| BoG portal `Year = 0` block | the interest-rate table contains a spurious year `0` whose values duplicate 2022 | excluded; documented |
| MPC duplicate meeting number | meeting 107 occurs twice (July 2022 and the August 2022 emergency meeting) | both kept; de-duplication on `Meeting_No` would delete a real decision |
| MPC impossible effective date | meeting 127 (Nov 2025) is dated 18 Sep 2025 | re-dated to 26 Nov 2025 using the BoG Summary as evidence |
| CPI index splices | the published y/y rate differs from the rate implied by the chain-linked index by up to 2.1 pp in 1999-2005 and up to 0.5 pp from 2006 | published rate is authoritative and is the primary target; the index is used only for derived month-on-month checks |
| PPI industry series | several industry indices were introduced later; the "all industries" series is complete | only the headline PPI is used; industry series not used |
| M2 units | GSS reports cedis, BoG Summary reports billions of cedis | converted to cedis once, documented in the data dictionary |
| FX end-of-period series | BoG portal starts 2019M01 | `fx_usdghs_eop` left missing before 2019; `fx_usdghs_avg` used as the main FX variable |

---

## 7. What is verified, what is not

**Verified and usable now**
- Monthly headline inflation (primary target) and food inflation, 1999M01-2026M10.
- CPI index levels, 1998M01-2026M10.
- GHS/USD monthly average exchange rate, 1998M01-2026M10.
- Monetary policy rate, 2002M11-2026M10.
- 91-day Treasury bill rate and M2, with a documented 14-month gap.
- PPI index and inflation, 2006M09-2026M10.

**Verified but incomplete**
- Non-food inflation (valid outside 2021M01-2025M09).
- End-of-period exchange rate (2019M01+ only).

**Not verified**
- T-bill and M2 for 2025M10-2026M10 (no overlap with an independent source; level continuity only).
- Any series before 1998 (not required).

**Not available from official sources at monthly frequency**
- Nothing else required by the approved scope. Quarterly/annual indicators were deliberately not
  converted to monthly.

---

## 8. Reproducibility

1. Open JupyterLab in the Anaconda base environment.
2. Run `Notebooks/01_data_inspection.ipynb`, then `02_build_monthly_panel.ipynb`, then
   `03_validation_and_coverage.ipynb`, in that order.
3. All three notebooks run end-to-end with zero errors and read only `Data/Raw/`; they write only to
   `Data/Processed/` and `Documentation/figures/`.
4. `Data/Processed/validation_checks.csv` is the machine-readable version of every check in this
   report.
