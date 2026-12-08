# Integration Feasibility

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Question answered:** can the verified datasets be aligned into one legitimate monthly analysis
dataset without inventing observations or leaking future information?
**Prepared:** 2026-12-01

---

## 1. Frequency

Every variable in the analysis panel is **monthly and native monthly**. No annual or quarterly
series was converted, interpolated or repeated. The panel is a complete monthly grid from
**1998M01 to 2026M10 (346 rows)**, so date alignment is exact and no resampling is required.

The 1998 months exist only so that the first year-on-year rate (1999M01) can be computed; the
primary target therefore starts in 1999M01.

---

## 2. Currency and unit consistency

Ghana redenominated the cedi in July 2007 (1 new cedi = 10,000 old cedis). This is a classic trap
for long Ghanaian nominal series, so it was checked explicitly:

| Check | Result |
|---|---|
| GHS/USD in 1998M01 | 0.23 GHS per USD (= 2,300 old cedis, the historical rate) |
| GHS/USD in 2006M12 / 2008M06 | 0.92 / 1.01 (continuous through the redenomination) |
| M2 in 1999M01 | 325.6 million GHS (= 3.26 trillion old cedis) |
| M2 in 2006M12 / 2008M06 | 3.33bn / 4.84bn GHS |

**Conclusion:** the GSS StatsBank reports the entire history in **new Ghana cedis**, so the nominal
series are continuous and no redenomination adjustment is needed. This was verified from the data
itself, not assumed.

The only unit conversion in the project is the BoG Summary M2 column, published in **billions of
GHS**, which is multiplied by 1e9 once so that `m2_level_ghc` is in cedis throughout.

---

## 3. Time conventions (documented, not accidental)

| Variable | Convention | Why |
|---|---|---|
| `headline_inflation_yoy`, `food_inflation_yoy`, ... | rate for calendar month *t*, year-on-year | as published by GSS |
| `fx_usdghs_avg` | monthly **average** interbank rate | the GSS series is a monthly average; the BoG portal "Month Average" series matches it to 0.01 GHS |
| `fx_usdghs_eop` | end-of-period rate | BoG portal definition; only available 2019M01+ |
| `policy_rate` | rate in force on the **last day** of month *t* | BoG MPC decisions take effect on their effective date; month-end is the standard monthly convention |
| `tbill_91d` | monthly rate as published | GSS / BoG Summary |
| `m2_level_ghc` | end-of-month stock | GSS / BoG definitions |
| `ppi_*` | month *t* | as published by GSS |

The policy-rate convention is the only place where two official sources disagree systematically
(9 of 261 overlapping months, by 1-3 pp). That difference is a **timing convention**, not a data
error, and is documented in the quality report.

---

## 4. Avoiding look-ahead bias

A forecasting model may only use information that exists at the moment the forecast is made. The
publication calendar matters:

| Series | Typical availability | Implication |
|---|---|---|
| CPI / inflation for month *t* | released by GSS in the following month | at the end of month *t* the newest CPI is for *t-1* |
| Policy rate | decided at MPC meetings (roughly every two months) | known within the month it changes |
| Exchange rate | daily | known in real time |
| T-bill rate | weekly auctions | known within the month |
| M2 | published with a lag of roughly one to two months | at the end of month *t* the newest M2 is for *t-1* or earlier |
| PPI | released with a lag of about one month | newest PPI is for *t-1* |

**Rule to apply at the modelling stage (not yet authorised):** every feature must be lagged to its
publication date, and the target must be the inflation rate of a month that is not yet published
when the forecast is made. This is a design rule for the next stage; it is recorded here so that it
is not lost.

---

## 5. Complete-case sample sizes

From `Data/Processed/panel_complete_cases.csv` (months in which **all** listed variables are
observed):

| Feature set | Months | First | Last |
|---|---|---|---|
| CPI only (headline) | 334 | 1999-01 | 2026-10 |
| CPI + FX | 334 | 1999-01 | 2026-10 |
| CPI + FX + policy rate | 288 | 2002-11 | 2026-10 |
| CPI + FX + policy rate + T-bill | 274 | 2002-11 | 2026-10 |
| CPI + FX + policy rate + T-bill + M2 | 274 | 2002-11 | 2026-10 |
| CPI + PPI | 230 | 2007-09 | 2026-10 |
| Full set incl. PPI | 216 | 2007-09 | 2026-10 |

These are coverage counts, not model results. They show that:

* a headline-inflation model with exchange-rate features can use **334 months**;
* adding the policy rate costs 46 months (MPC series starts 2002M11) and still leaves **288**;
* adding the T-bill/M2 costs a further 14 months (the 2024M08-2025M09 gap) and leaves **274**;
* adding PPI restricts the sample to the post-2007 period (**216-230** months).

---

## 6. Regimes and breaks that the modelling stage must respect

These are documented so that they are handled deliberately rather than ignored:

1. **CPI rebasing.** GSS rebased the CPI in 2019 (2018=100) and again in 2022 (2021=100). The
   chain-linked index is continuous, but the published y/y rate and the index-implied rate differ by
   up to 2.1 pp at the historical splice points (1999-2005) and up to 0.5 pp afterwards.
2. **The 2021M01 non-food break.** A source defect, not an economic break; handled by exclusion.
3. **The 2022-2023 inflation spike.** Headline inflation rose from 12.6% (2021M12) to 54.1%
   (2022M12) and fell back to 23.2% (2023M12). Any model estimated across this period faces a large
   change in level and volatility.
4. **The 2023-2026 disinflation.** Headline inflation reached 3.2% in 2026M03 and 5.5% in 2026M10.
5. **COVID-19 (2020).** A demand and supply shock visible in food inflation.
6. **Policy-regime change in 2002.** The MPC policy rate only exists from 2002M11.

None of these is resolved here. They are listed because they determine whether a single model can
be estimated over the full sample or whether sub-samples/dummies are needed.

---

## 7. Additional structure already available (not yet used)

The GSS CPI table is not just a headline series: it contains **16 products**, including the COICOP
divisions (food and non-alcoholic beverages, alcoholic beverages and tobacco, clothing and footwear,
housing/water/electricity/gas, furnishings, health, transport, information and communication,
recreation, education, restaurants and accommodation, insurance and financial services, personal
care, and "non-food"). It also splits each series into **local** and **imported** components for the
"All products" row.

This means the project can support a disaggregated analysis (e.g. tradable vs non-tradable
inflation, or transport/fuel-driven inflation) without any new data collection. It is **not** part of
the current panel and should only be added if the research design requires it.

---

## 8. Merge rules for the next stage (do not violate)

1. Join on the calendar month only; never on row position.
2. Never merge a series whose definition or unit differs without documenting the conversion.
3. Never forward-fill or interpolate a missing month to make a merge succeed.
4. Never merge a quarterly or annual series into the monthly panel without an approved, documented
   method (and preferably not at all).
5. Never use a value that was published after the forecast date.
6. When extending a series with a second official source, require an overlap comparison first. If
   there is no overlap (as with the T-bill and M2 extensions), label the extension as unvalidated.

---

## 9. Verdict

Integration is **feasible**. All variables are native monthly, expressed in the same currency, and
aligned on a complete calendar grid, with every gap left as a missing value and every source
documented. The main integration risks are (a) the 14-month T-bill/M2 gap in 2024-2025, (b) the
57-month non-food gap, and (c) the publication lags that must be respected when features are built.
None of these prevents the analysis; all of them must be stated in the thesis.
