# Ghana Inflation Analysis and Forecasting

### A point-in-time evaluation of statistical and machine-learning forecasts, with a business-intelligence layer

**Project report**
**Data through 2026M10**
**Prepared: December 2026**

---

## Abstract

This report studies monthly headline inflation in Ghana over 1999M01-2026M10 and asks a narrow,
testable question: can any statistical or machine-learning model forecast Ghanaian inflation better
than a real-time random walk, once every forecast is restricted to the information actually published
at the forecast origin? A monthly panel is assembled from the Ghana Statistical Service (GSS) and the
Bank of Ghana (BoG), covering the consumer price index and its food and non-food components, producer
prices, the exchange rate, the monetary policy rate, the 91-day Treasury bill rate and broad money.
Point-in-time features are constructed with publication lags, and every model is re-estimated at every
origin from 2010M01 to 2026M09 using an expanding window. Four horizons are evaluated: one, three, six
and twelve months.

Five benchmarks and five candidate models are compared on 37 horizon-model combinations. The central
result is negative and robust. Persistence - the last published year-on-year rate - is not beaten with
statistical significance at any horizon: the best one-month model (ridge regression) records a mean
absolute error of 1.529 percentage points against 1.610 for persistence (Diebold-Mariano p = 0.354),
and at three and six months the differences are smaller still. Sixteen of the 37 comparisons are
significant at the 5% level, and every one of them is a loss: the tree ensembles and the ARIMA model
are between 18% and 66% worse than persistence. The apparent skill of flexible models is confined to
specific inflation regimes. In the 2022-2023 crisis and the disinflation that followed, ridge and a
drift benchmark improve on persistence by 15-35%; in the calm 2010s every candidate loses. A
pre-declared robustness check starting in 2015M01 finds a drift benchmark 17% better than persistence
at one month (p = 0.020) and 17% better at three months (p = 0.055), while no machine-learning model
improves significantly.

The project therefore delivers a reproducible one- to six-month inflation projection with an explicit
error band - roughly 7 percentage points wide at one month and 24 at six months, central 90% - and the
honest finding that flexible models do not improve on the real-time random walk. A validated
star-schema export and a documented Power BI specification make the evidence usable without
re-computing it. The main contribution is methodological: a demonstration, on a genuinely difficult
series, that publication lags and regime instability determine forecast performance more than model
complexity does.

**Keywords:** inflation forecasting; Ghana; point-in-time data; rolling origin; Diebold-Mariano test;
machine learning; forecast evaluation; business intelligence.

---

## Table of contents

1. Introduction
2. Literature review
3. Data
4. Methodology
5. Results
6. Discussion
7. Limitations
8. Conclusion and recommendations
9. References
Appendix A. Data coverage
Appendix B. Full scoreboard
Appendix C. Reproducibility and verification

---

## 1. Introduction

### 1.1 Background

Ghana's inflation history is a sequence of distinct monetary regimes rather than a stationary
process. The series in this study runs from 0.4% to 63.0% year-on-year, with a mean of 16.96% and a
standard deviation of 12.00 percentage points over 334 months. It contains a stabilisation in the
2000s, a low-inflation decade in the 2010s, a pandemic shock, and a crisis in 2022-2023 in which
headline inflation reached 54.1% before falling back to 5.5% by 2026M10. A single forecasting model
that performs well across all four episodes would be surprising; the empirical question is whether any
model performs well enough, often enough, to justify its complexity.

Inflation matters for Ghanaian households, firms and policymakers in ways that make forecasting
quality consequential. Food carries a large weight in the consumption basket, the cedi is volatile,
and a large share of public debt is denominated in foreign currency, so inflation and the exchange
rate interact with fiscal sustainability. The Bank of Ghana operates an inflation-targeting framework
and publishes a policy rate path that embeds an inflation forecast. A realistic assessment of how
accurately inflation can be projected three and six months ahead is therefore directly useful, and an
over-optimistic assessment is directly harmful.

### 1.2 Problem statement

Forecasting studies frequently report skill that does not survive contact with the information set
available in real time. Two errors recur. The first is **look-ahead bias**: using the inflation rate
of the origin month, which the statistical agency publishes only in the following month, or using a
revised rather than a first-release series. The second is **benchmark avoidance**: reporting a model's
error without reporting the error of a naive alternative, which makes an unimpressive model appear
accurate.

This project addresses both. It builds every feature from data published by the origin month, tests
that property by rebuilding rows from a truncated dataset, and evaluates every model against
persistence using a rolling origin. It then asks whether the conclusion survives four robustness
checks that were specified before they were run.

### 1.3 Objectives

The objectives are:

1. To assemble a verified monthly dataset for Ghanaian inflation and its main macroeconomic
   correlates, with documented sources, coverage and limitations.
2. To construct a point-in-time feature set that contains no information published after the forecast
   origin.
3. To evaluate benchmarks and candidate models out of sample at one-, three-, six- and twelve-month
   horizons using a rolling origin.
4. To determine whether any candidate model achieves a statistically significant improvement over
   persistence, and whether any such result is stable across inflation regimes.
5. To quantify the practical width of the forecast error and to state which horizons can be claimed.
6. To deliver the verified results in a form that a dashboard can present without recomputing them.

### 1.4 Research questions

* **RQ1.** Does any statistical or machine-learning model beat a real-time random walk at 1, 3, 6 or
  12 months?
* **RQ2.** Does the answer depend on the inflation regime or the evaluation window?
* **RQ3.** How large is the forecast error in practice, and what does that imply for the horizons that
  can honestly be claimed?
* **RQ4.** What does the business-intelligence layer add, and what must it not claim?

### 1.5 Significance and scope

The study is deliberately narrow. It forecasts headline inflation only; food and non-food inflation
are supporting variables, not separate targets. It does not build a structural model, estimate
exchange-rate pass-through, or test monetary-policy rules. It uses monthly data and evaluates only
models that can be estimated on roughly 275 usable monthly observations.

The contribution is threefold. First, a fully documented, point-in-time Ghanaian inflation dataset
with a publication-lag register. Second, an out-of-sample comparison that includes both classical
benchmarks and modern machine-learning models under an identical protocol, with a negative result
reported rather than tuned away. Third, a reproducible business-intelligence layer that exposes the
uncertainty rather than hiding it.

---

## 2. Literature review

### 2.1 Theoretical background

The modern analysis of inflation begins with the Phillips curve, which posits an inverse relationship
between unemployment and the rate of change of money wages (Phillips, 1958). Phelps (1967) and
Friedman (1968) added expectations: if expectations are formed rationally or adaptively, a systematic
trade-off exists only when actual inflation departs from expected inflation, so the long-run Phillips
curve is vertical. This distinction matters for forecasting because it implies that inflation has a
strong inertial component - expected inflation is largely last period's inflation - punctuated by
shocks.

Three shocks are central to the Ghanaian case. The first is the exchange rate. Depreciation raises the
cedi cost of imported goods and inputs, and pass-through to consumer prices may be spread over several
months. The second is the price of food, which is shaped by domestic supply conditions, transport
costs and fuel prices. The third is monetary policy. The Bank of Ghana sets a policy rate in response
to inflation and output, so the policy rate is simultaneously a predictor and a reaction function
(Taylor, 1993). This endogeneity is why correlations between inflation and the policy rate cannot be
read as causal effects.

The empirical literature on inflation forecasting reaches a consistent conclusion for industrial
countries: univariate benchmarks are hard to beat. Atkeson and Ohanian (2001) show that a naive
four-quarter average outperforms Phillips-curve forecasts in the United States. Stock and Watson
(2007) document that inflation became easier to forecast in the 1980s mainly because it became less
volatile, not because models improved, and that the improvement is concentrated in the predictable
part of the series. Faust and Wright (2013) survey the field and conclude that sophisticated models
add little at short horizons, while judgment and carefully chosen priors matter more.

For developing and frontier economies the evidence is thinner and more volatile. Sowa and Kwakye
(1993) trace Ghanaian inflation in the 1970s and 1980s to monetary expansion and fiscal deficits, with
exchange-rate depreciation as a transmission channel, and emphasise supply constraints alongside
monetary factors. Ocran (2007) models Ghanaian inflation from 1960 to 2003 and identifies four
distinct inflationary episodes, with money, the exchange rate and output behaving differently in each.
Adu and Marbuah (2011), using an ARDL framework on more recent data, find real output and money supply
to be the significant long-run determinants and report substantial inflation inertia, with lagged
inflation coefficients between 0.55 and 0.64. Bawumia (2010) reviews the sequence of monetary reforms
and argues that credibility and the fiscal position, rather than the choice of operating instrument,
explain inflation outcomes. Together these studies imply strong persistence and regime dependence,
which is exactly the environment in which a random walk is a demanding benchmark.

### 2.2 Forecast evaluation

The evaluation literature supplies the tools used here. Meese and Rogoff (1983) established the
practice of comparing exchange-rate models against a random walk out of sample and found that no model
beat it - a result that reshaped expectations about what forecasting models can deliver. Tashman
(2000) reviews out-of-sample evaluation for time series and emphasises that the evaluation window and
the origin scheme must be fixed before results are inspected.

Diebold and Mariano (1995) provide the test used to decide whether an observed difference in accuracy
is distinguishable from sampling noise. Because h-step forecasts from overlapping windows are serially
correlated, the test uses a heteroskedasticity- and autocorrelation-consistent variance estimator,
following Newey and West (1987), with the Harvey-Leybourne-Newbold small-sample correction.

For scale-free comparison, Hyndman and Koehler (2006) recommend the Mean Absolute Scaled Error, which
divides the forecast error by the in-sample error of a naive one-step forecast. Hyndman and
Athanasopoulos (2021) set out the rolling-origin protocol and the caution that time-series
cross-validation must respect the temporal ordering.

### 2.3 Machine learning in macroeconomic forecasting

Regularisation and ensembles are the standard machine-learning tools for small macroeconomic panels.
Ridge regression (Hoerl and Kennard, 1970) shrinks coefficients toward zero and stabilises estimation
when predictors are collinear; the elastic net (Zou and Hastie, 2005) adds an L1 penalty that selects
variables. Random forests (Breiman, 2001) average many decorrelated trees, and gradient boosting
(Friedman, 2001) fits trees sequentially to the residual. Stock and Watson (2002) show that diffusion
indexes - factor methods - can improve macroeconomic forecasts, which established that dimension
reduction helps when the predictor set is large.

Two caveats from this literature shape the present study. First, the gains from machine learning in
macroeconomics are typically modest and are concentrated where the predictor set is wide relative to
the sample. With 275 usable monthly observations and fifteen predictors, the sample is small and the
signal-to-noise ratio is low. Second, flexible models are prone to overfitting persistent series:
Cerqueira, Torgo and Mozetič (2020) and Bergmeir, Hyndman and Koo (2018) show that naive
cross-validation overstates accuracy for autocorrelated data, which is why this study uses a rolling
origin and a strict publication lag rather than random folds.

The literature therefore predicts what this report finds. A negative result on Ghanaian monthly
inflation is not a failure of the exercise; it is the outcome the methodological literature would
expect, and its value lies in being demonstrated rather than assumed.

---

## 3. Data

### 3.1 Sources

Two official channels supply everything used in the analysis. The GSS StatsBank PxWeb API provides the
consumer price index, the producer price index, exchange rates, interest rates and monetary aggregates.
The Bank of Ghana's *Summary of Economic and Financial Data* (November 2026) provides the months after
the GSS tables stop, including the monetary policy rate and broad money. Both were downloaded and
verified file by file; the full register, including URLs, byte sizes and extraction notes, is in
`Documentation/Source_Register.md`.

| Source | Series | Coverage used | Role |
|---|---|---|---|
| GSS StatsBank, CPI table | All-items, food and non-food CPI index; inflation | 1998M01-2026M01 | Target and CPI deflator |
| GSS StatsBank, PPI table | Producer price index | 2006M12-2026M10 | Descriptor; not a model feature |
| GSS StatsBank, exchange-rate table | GHS/USD monthly average | 1998M01-2024M08 | Feature; extended by BoG |
| GSS StatsBank, interest-rate table | 91-day Treasury bill | 1998M01-2024M07 | Descriptor; not a model feature |
| GSS StatsBank, monetary table | Broad money (M2) | 1999M12-2024M07 | Descriptor; not a model feature |
| BoG Summary, Nov 2026 | CPI, policy rate, 91-day bill, M2 | 2025M10-2026M10 | Extension and policy rate |

The CPI index is chain-linked with 2021 = 100. The published year-on-year inflation rate is used as
the target rather than recomputed from the index, because the published rate is what users and
policymakers observe; the index is used only to construct base effects and monthly changes. Notebook
03 verifies that the published rate is reproducible from the index over the modern sample, with the
expected deviations at historical splice points.

### 3.2 The panel

The analysis panel is a complete monthly grid from 1998M01 to 2026M10: 346 rows, one per month, with
every unavailable value left missing. No value is interpolated, back-filled, forward-filled or
repeated. This is a deliberate constraint: a model that needs an imputed exchange rate to make a
forecast is not usable in real time.

| Variable | Unit | Coverage | Missing inside span |
|---|---|---|---|
| Headline inflation, y/y | percent | 1999M01-2026M10 | 0 |
| Food inflation, y/y | percent | 1999M01-2026M10 | 0 |
| Non-food inflation, y/y | percent | 1999M01-2020M12; 2025M10-2026M10 | 57 |
| PPI inflation, y/y | percent | 2007M09-2026M10 | 0 |
| Exchange rate, GHS/USD average | cedis per dollar | 1998M01-2026M10 | 0 |
| Policy rate | percent | 2002M11-2026M10 | 0 |
| 91-day Treasury bill | percent | 1998M01-2026M10 | 14 |
| M2 growth, y/y | percent | 2000M01-2026M10 | 26 |

Three gaps are material and are documented rather than repaired. Non-food inflation is unusable from
2021M01 to 2025M09 because the GSS block duplicates the food series in that interval; the derived
non-food reconstruction is excluded from modelling. The 91-day bill and M2 have a common 14-month gap
(2024M08-2025M09) where neither the GSS table nor the BoG summary provides a continuous observation.
The policy rate begins in 2002M11, which is why the usable modelling sample starts in 2003M11.

### 3.3 Descriptive statistics

| Series | n | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|
| Headline inflation | 334 | 16.96 | 12.00 | 0.40 | 13.20 | 63.00 |
| Food inflation | 334 | 15.27 | 15.61 | -11.10 | 9.10 | 76.80 |
| Non-food inflation | 277 | 17.23 | 9.60 | 3.80 | 14.80 | 57.90 |
| PPI inflation | 230 | 17.17 | 13.00 | 1.30 | 13.75 | 80.50 |
| FX depreciation | 334 | 17.33 | 25.84 | -31.04 | 9.72 | 150.00 |
| Policy rate | 288 | 18.78 | 5.22 | 12.50 | 17.00 | 30.00 |
| 91-day bill | 332 | 20.78 | 9.45 | 4.62 | 19.60 | 47.00 |
| M2 growth | 296 | 29.42 | 9.23 | 9.50 | 28.31 | 50.34 |

The mean is a poor summary of headline inflation because the distribution is a mixture of regimes:
19.97% in 1999-2009, 11.98% in 2010-2019, 9.91% in 2020-2021, 35.88% in 2022-2023 and 14.51% in
2024-2026. Food inflation is more volatile than headline (SD 15.61 against 12.00), and exchange-rate
depreciation is the most volatile series in the panel (SD 25.84, maximum 150.0%). Any evaluation that
pools the whole period therefore averages over fundamentally different data-generating processes - a
point taken up in section 5.4.

---

## 4. Methodology

### 4.1 The information set

Let \(y_t\) be year-on-year headline inflation for month \(t\) and let \(s = t + h\) be the target
month for a forecast made at origin \(t\). The GSS publishes \(y_t\) during month \(t+1\), so at
origin \(t\) the newest observable rate is \(y_{t-1}\). This single fact drives the design.

Every feature is a function of data published by the end of month \(t\). Inflation history enters as
\(y_{t-1}, y_{t-2}, y_{t-3}, y_{t-6}\); the food rate enters as \(y^{\text{food}}_{t-1}\); monthly
changes are computed from the CPI up to \(t-1\); the exchange rate is known at month end and enters in
levels and in one-, three- and twelve-month log changes; the policy rate is known within the month and
enters in levels and as a twelve-month change.

The **base term** captures the mechanical part of year-on-year inflation. Since
\(1 + y_s \approx P_s / P_{s-12}\), and \(P_{s-12}\) is already published whenever \(s-12 \le t-1\),
the denominator of the target is known for \(h \le 11\). The base term is therefore
\(\log P_{t} - \log P_{s-12}\), and it is available at 1, 3 and 6 months but not at 12 months, because
\(P_{t}\) itself is unpublished at \(t\). This asymmetry is a property of the data, not a modelling
choice, and it is why the twelve-month task is structurally harder.

The point-in-time property was tested, not assumed. Notebook 04 rebuilds every feature row from a
panel truncated to what had been published at that origin and compares the result with the full-sample
feature matrix; the maximum discrepancy is \(7.1 \times 10^{-15}\), i.e. floating-point noise. A
publication-lag register and an embargo audit are produced for each horizon.

### 4.2 Sample and targets

Targets are defined as \(s = t + h\) for \(h \in \{1, 3, 6, 12\}\). The first evaluation origin is
2010M01, which leaves at least 60 training pairs at every horizon after the 2003M11 start imposed by
the policy-rate feature. Usable origins are 275, 273, 270 and 264 for \(h = 1, 3, 6, 12\); forecasts
are produced wherever the target is observed, giving 201, 199, 196 and 190 out-of-sample forecasts per
model.

### 4.3 Benchmarks

Five benchmarks are evaluated:

1. **Persistence.** \(\hat{y}_s = y_{t-1}\). The real-time random walk.
2. **Expanding mean.** The average of all published rates through \(t-1\).
3. **Base freeze.** \((P_{t-1} / P_{s-12} - 1) \times 100\): prices do not move after the origin.
4. **Drift.** The average monthly log CPI change over the last twelve published months,
   extrapolated \(h+1\) unpublished months.
5. **Base drift.** The drift benchmark applied on top of the published base:
   \((P_{t-1} e^{g(h+1)} / P_{s-12} - 1) \times 100\), where \(g\) is the twelve-month average log
   change.

The fifth benchmark is the most important, because it isolates the mechanical base effect plus a
local trend, and it turns out to be the only specification that improves on persistence in the recent
window.

### 4.4 Candidate models

| Model | Specification | Notes |
|---|---|---|
| Ridge | Standardised features, L2 penalty \(\alpha = 10\) | linear, shrunk |
| Elastic net | \(\alpha = 0.5\), L1 ratio 0.5, 5,000 iterations | linear, sparse |
| Gradient boosting | Depth 2, 200 iterations, learning rate 0.05, leaf 20, L2 1.0 | tree ensemble |
| Random forest | 200 trees, depth 3, minimum leaf 10 | tree ensemble |
| ARIMA(1,1,0) | On log CPI, forecast \(h+1\) steps, converted to y/y with the published base | univariate |

All hyperparameters were fixed in advance and are not tuned on the evaluation window
(`DECISIONS.md` D-019). Each model is re-fitted from scratch at every origin. The linear models are
pipelines with a standard scaler, so the penalty is applied on a comparable scale. The ARIMA model is
estimated only on the final unbroken run of the CPI series, so that step-ahead arithmetic is valid,
and is evaluated at 1, 3 and 6 months; at 12 months the required base is unpublished.

Machine-learning models receive the same fifteen point-in-time features as the linear models, plus the
base term where it exists. No model receives a feature dated after the origin.

### 4.5 Evaluation protocol

The design is rolling-origin with an expanding window. At origin \(t\), the training set is the set of
feature rows whose target month was already published, i.e. \(s' \le t-1\). The \(h\)-month embargo
therefore falls out of the construction rather than being imposed separately, and a model is never
trained on a target it could not have observed.

Accuracy is measured by mean absolute error (MAE) in percentage points, root mean squared error
(RMSE), mean error (bias), and relative MAE against persistence at the same horizon. Skill is defined
as \(1 - \text{relMAE}\), so positive values favour the model.

The Diebold-Mariano test compares each model's absolute-error loss with persistence's at the same
origin. The loss differential is \(d_t = |e^{\text{model}}_t| - |e^{\text{persistence}}_t|\); its mean
is tested with a Newey-West variance using \(h-1\) lags and the Harvey-Leybourne-Newbold correction. A
negative statistic means the model has the lower loss. Because 37 comparisons are made, individual
5% results are read cautiously and the robustness section provides the corroboration.

Four robustness checks were specified before they were run (`DECISIONS.md` D-024). The first restarts
evaluation in 2015M01. Because the design is expanding-window and origin-based, a forecast at origin
\(t\) does not depend on the evaluation start, so this check is an exact subset of the stored forecast
log, not a re-estimation. The second measures directional accuracy against the newest published rate
\(y_{t-1}\), excluding ties. The third reports each model's error relative to persistence by target
year. The fourth reports the Mean Absolute Scaled Error (MASE) using the in-sample mean absolute
monthly change of headline inflation through 2009M12, which is fixed before the evaluation window and
therefore not chosen with hindsight.

---

## 5. Results

### 5.1 Stationarity and persistence

| Series | ADF p | Conclusion | KPSS p | Conclusion |
|---|---|---|---|---|
| Headline inflation | 0.057 | cannot reject unit root | 0.100 | cannot reject stationarity |
| Food inflation | 0.104 | cannot reject unit root | 0.100 | cannot reject stationarity |
| PPI inflation | 0.251 | cannot reject unit root | 0.100 | cannot reject stationarity |
| log CPI | 0.643 | cannot reject unit root | 0.010 | reject stationarity |
| Monthly log CPI change | 0.000 | reject unit root | 0.100 | cannot reject stationarity |
| Monthly log FX change | 0.000 | reject unit root | 0.100 | cannot reject stationarity |
| Policy rate | 0.016 | reject unit root | 0.073 | cannot reject stationarity |

The inflation rate is genuinely ambiguous: neither test rejects its own null. The price level and the
exchange rate are not ambiguous - both are unit-root processes in levels and stationary in monthly
changes. That is the technical justification for modelling the year-on-year rate rather than the price
level, and for treating a random walk as the relevant benchmark.

Headline inflation is extremely persistent. The AR(1) coefficient is 0.9834 with a Newey-West standard
error of 0.0253, implying a shock half-life of about 41.5 months, and the autocorrelation is still 0.11
at lag 12. With this degree of persistence the newest published rate carries most of the usable
information, which is precisely the pattern the scoreboard shows.

### 5.2 Comovement

| Indicator | Levels | 12-month changes |
|---|---|---|
| FX depreciation, y/y | 0.718 | 0.677 |
| Policy rate | 0.708 | 0.689 |
| 91-day bill | 0.728 | 0.736 |
| PPI inflation, y/y | 0.658 | 0.546 |
| M2 growth, y/y | 0.233 | 0.043 |

The exchange-rate relationship is strong in both levels and changes, so it is not merely a shared
trend. Cross-correlations of headline inflation with FX depreciation peak when depreciation leads by
three months (r = 0.798) and fall to 0.248 when inflation leads by six months, a timing consistent with
pass-through. M2 growth has essentially no linear association with inflation, which is why money
supply is not a model feature.

None of this is causal. A central bank that raises rates in response to inflation generates a positive
policy-rate correlation without the rate being an exogenous predictor. This study uses the policy rate
as a feature and makes no claim about its structural effect.

### 5.3 Accuracy by horizon

Table 1 reports the full scoreboard. Persistence is the reference; relative MAE below 1 favours the
model.

**Table 1. Out-of-sample accuracy, 2010M01-2026M09 (MAE in percentage points)**

| h | Model | n | MAE | RMSE | relMAE | Bias | DM p |
|---|---|---|---|---|---|---|---|
| 1 | **ridge** | 201 | **1.529** | 2.510 | **0.950** | 0.186 | 0.354 |
| 1 | persistence | 201 | 1.610 | 2.834 | 1.000 | -0.100 | - |
| 1 | base_drift | 201 | 1.612 | 2.412 | 1.001 | -0.085 | 0.992 |
| 1 | drift_only | 201 | 1.613 | 2.836 | 1.002 | -0.104 | 0.633 |
| 1 | elasticnet | 201 | 1.755 | 2.752 | 1.090 | -0.174 | 0.097 |
| 1 | arima | 201 | 2.189 | 3.116 | 1.359 | 1.812 | 0.001 |
| 1 | hist_gb | 201 | 2.442 | 4.269 | 1.516 | -0.029 | 0.000 |
| 1 | random_forest | 201 | 2.665 | 5.108 | 1.655 | 0.342 | 0.000 |
| 1 | base_freeze | 201 | 2.762 | 3.805 | 1.715 | 2.637 | 0.000 |
| 1 | mean_expanding | 201 | 7.938 | 10.372 | 4.929 | -2.252 | 0.000 |
| 3 | **base_drift** | 199 | **2.776** | 3.948 | **0.970** | -0.163 | 0.746 |
| 3 | ridge | 199 | 2.797 | 4.579 | 0.977 | 0.326 | 0.751 |
| 3 | drift_only | 199 | 2.861 | 4.860 | 1.000 | -0.195 | 0.832 |
| 3 | persistence | 199 | 2.862 | 4.860 | 1.000 | -0.191 | - |
| 3 | elasticnet | 199 | 2.887 | 4.707 | 1.009 | -0.196 | 0.903 |
| 3 | hist_gb | 199 | 3.812 | 6.343 | 1.332 | -0.334 | 0.002 |
| 3 | random_forest | 199 | 4.325 | 7.250 | 1.511 | -0.043 | 0.000 |
| 3 | arima | 199 | 4.459 | 6.050 | 1.558 | 4.263 | 0.000 |
| 3 | base_freeze | 199 | 5.259 | 6.945 | 1.837 | 5.229 | 0.000 |
| 3 | mean_expanding | 199 | 8.023 | 10.484 | 2.803 | -2.241 | 0.000 |
| 6 | **base_drift** | 196 | **4.079** | 6.141 | **0.941** | -0.264 | 0.468 |
| 6 | drift_only | 196 | 4.331 | 7.122 | 0.999 | -0.298 | 0.595 |
| 6 | persistence | 196 | 4.335 | 7.125 | 1.000 | -0.293 | - |
| 6 | elasticnet | 196 | 4.493 | 7.401 | 1.036 | -0.151 | 0.626 |
| 6 | ridge | 196 | 4.837 | 7.908 | 1.116 | 0.210 | 0.190 |
| 6 | hist_gb | 196 | 5.862 | 8.819 | 1.352 | -0.497 | 0.005 |
| 6 | random_forest | 196 | 6.889 | 10.329 | 1.589 | -1.069 | 0.001 |
| 6 | mean_expanding | 196 | 8.101 | 10.608 | 1.869 | -2.176 | 0.000 |
| 6 | arima | 196 | 8.157 | 10.311 | 1.882 | 8.100 | 0.000 |
| 6 | base_freeze | 196 | 9.056 | 11.331 | 2.089 | 9.056 | 0.000 |
| 12 | drift_only | 190 | 7.015 | 11.217 | 1.000 | -0.440 | 0.768 |
| 12 | persistence | 190 | 7.017 | 11.215 | 1.000 | -0.436 | - |
| 12 | elasticnet | 190 | 7.521 | 11.189 | 1.072 | 0.803 | 0.446 |
| 12 | mean_expanding | 190 | 8.202 | 10.771 | 1.169 | -1.989 | 0.369 |
| 12 | hist_gb | 190 | 8.307 | 12.015 | 1.184 | -0.193 | 0.210 |
| 12 | ridge | 190 | 8.957 | 13.163 | 1.276 | -0.297 | 0.011 |
| 12 | random_forest | 190 | 9.199 | 13.633 | 1.311 | -1.201 | 0.089 |

Four facts stand out.

**No model beats persistence with significance at any horizon.** The smallest p-value among models
with relMAE below 1 is ridge at h=1 (0.354), whose 5% improvement is well within sampling noise at 201
observations. At three months base_drift is 3% better (p = 0.746) and at six months 6% better
(p = 0.468). At twelve months persistence is the best model outright.

**Every significant comparison is a loss.** Sixteen of the 37 entries are significant at 5%, and all
of them have relative MAE above 1. The tree ensembles are 33-66% worse, ARIMA is 36-88% worse, and the
expanding mean is nearly five times worse at one month. This is not a story about one bad specification; the
whole family of flexible alternatives fails.

**Bias is small but not zero.** Persistence has a slight negative bias (-0.10 pp at h=1, -0.44 at
h=12): inflation fell faster than the last observed rate implied, on average. The drift benchmarks
inherit the same bias. Base freeze and ARIMA have large positive biases, because they systematically
under-predict inflation after the origin.

**The ranking is stable across metrics.** RMSE ranks the models almost identically to MAE, so the
result is not driven by a few large errors.

### 5.4 Regime dependence

**Table 2. MAE relative to persistence, by regime of the target month**

| h | Regime | ridge | base_drift | elasticnet | hist_gb | random_forest |
|---|---|---|---|---|---|---|
| 1 | Calm 2010-2019 | 1.022 | 1.752 | 1.492 | 1.563 | 1.524 |
| 1 | Pandemic 2020-2021 | 1.117 | 0.956 | 1.035 | 1.146 | 1.092 |
| 1 | Crisis 2022-2023 | 0.949 | 0.722 | 1.041 | 1.458 | 1.776 |
| 1 | Disinflation 2024-2026 | 0.799 | 0.685 | 0.721 | 1.724 | 1.772 |
| 3 | Calm 2010-2019 | 1.175 | 1.647 | 1.447 | 1.396 | 1.495 |
| 3 | Pandemic 2020-2021 | 1.035 | 1.039 | 0.819 | 1.016 | 1.098 |
| 3 | Crisis 2022-2023 | 0.976 | 0.756 | 0.989 | 1.138 | 1.436 |
| 3 | Disinflation 2024-2026 | 0.758 | 0.649 | 0.651 | 1.718 | 1.787 |
| 6 | Calm 2010-2019 | 1.344 | 1.294 | 1.402 | 1.496 | 1.594 |
| 6 | Pandemic 2020-2021 | 0.987 | 1.374 | 0.811 | 1.055 | 1.018 |
| 6 | Crisis 2022-2023 | 1.220 | 0.815 | 1.092 | 1.112 | 1.253 |
| 6 | Disinflation 2024-2026 | 0.779 | 0.737 | 0.668 | 1.639 | 2.193 |
| 12 | Calm 2010-2019 | 1.832 | - | 1.551 | 1.628 | 1.509 |
| 12 | Pandemic 2020-2021 | 0.524 | - | 0.504 | 0.536 | 0.574 |
| 12 | Crisis 2022-2023 | 1.058 | - | 1.080 | 1.098 | 1.120 |
| 12 | Disinflation 2024-2026 | 1.241 | - | 0.827 | 1.069 | 1.473 |

The pooled average hides a sign switch. In the calm 2010s every candidate loses to persistence -
base_drift by 75% at h=1 and 65% at h=3, ridge by 2% and 18%. In the crisis and the disinflation that
followed the ranking reverses: at h=1 base_drift is 28% better during 2022-2023 and 32% better in
2024-2026, and ridge is 20% better in 2024-2026. At twelve months the pandemic is the only regime in
which any model improves on persistence, by about half; that is a period in which inflation was
unusually stable and predictable.

This is the central interpretive result of the study. It is not that the models have no signal; it is
that their signal is regime-specific, and a forecaster does not know the regime at the origin. A
model that improves by 30% in one episode and loses by 75% in another is not a forecasting system.

### 5.5 Look-ahead bias

During planning, an exploratory calculation reported a persistence MAE of about 1.3 pp at one month.
That figure used \(y_t\), the inflation rate for the origin month, which is published only in the
following month. Recomputed over the same window:

**Table 3. Persistence error under the correct and the look-ahead information sets**

| h | MAE using \(y_{t-1}\) | MAE using \(y_t\) | Error understated by |
|---|---|---|---|
| 1 | 1.610 | 0.877 | 45.5% |
| 3 | 2.862 | 2.284 | 20.2% |
| 6 | 4.335 | 3.851 | 11.2% |
| 12 | 7.017 | 6.603 | 5.9% |

The error is largest exactly where forecasts are usually claimed to be most accurate. This is the
single most important methodological finding in the project: a 45% understatement of one-month error
would have made every model in Table 1 look better, and would have reversed the apparent ranking at
short horizons. The correction is recorded as a formal decision and is reproducible in notebook 06.

### 5.6 Error distribution and interval width

| h | Model | MAE | 5th pct | 95th pct | Within ±1 pp | Within ±2 pp |
|---|---|---|---|---|---|---|
| 1 | ridge | 1.529 | -3.117 | 4.039 | 56.2% | 79.1% |
| 3 | base_drift | 2.776 | -7.135 | 5.729 | 26.1% | 50.3% |
| 6 | base_drift | 4.079 | -12.333 | 11.246 | 24.0% | 40.3% |
| 12 | drift_only | 7.015 | -19.656 | 22.100 | 16.3% | 27.9% |

Bias is small at every horizon, so the errors are close to symmetric but very wide. The central 90%
band is roughly 7 pp at one month, 24 pp at six months and 42 pp at twelve. Even the best model at the
shortest horizon leaves more than half of its forecasts outside ±1 pp. This is the quantitative basis
for the claim levels used throughout the project: one and three months are primary, six is secondary,
and twelve is descriptive only.

### 5.7 Robustness checks

**Later start (2015M01).**

| h | base_drift relMAE | DM p | ridge relMAE | DM p | elasticnet relMAE | DM p |
|---|---|---|---|---|---|---|
| 1 | 0.830 | 0.020 | 0.941 | 0.317 | 1.052 | 0.367 |
| 3 | 0.826 | 0.054 | 0.918 | 0.283 | 0.956 | 0.531 |
| 6 | 0.859 | 0.079 | 1.061 | 0.480 | 0.980 | 0.786 |
| 12 | - | - | 1.193 | 0.053 | 0.981 | 0.824 |

The later-start window changes the picture for the drift benchmark and it would be dishonest to
suppress that. base_drift improves on persistence by 17% at h=1 (p = 0.020) and 17% at h=3
(p = 0.055). The flexible linear models do not: ridge's 6% gain at h=1 has p = 0.317, and elasticnet
is worse at h=1 and at parity at h=6. Over the full window the same benchmark is 1.001 at h=1 and 0.970
at h=3, so the improvement is a subsample phenomenon.

The post-2015 window is dominated by the 2022-2023 crisis and the disinflation that followed, the one
period in which a drift term has something to extrapolate. It is evidence of regime dependence, not of
general skill, and it belongs to a benchmark that restates persistence plus a trend - not to a
machine-learning model.

**Directional accuracy.** Against the change from \(y_{t-1}\), with ties excluded: base_drift 0.658 at
h=1, 0.650 at h=3, 0.642 at h=6; ridge 0.627, 0.599, 0.528; elasticnet 0.606, 0.645, 0.565; gradient
boosting 0.492, 0.513, 0.472; random forest 0.492, 0.421, 0.404. Persistence is undefined because it
never forecasts a change. Models with a trend term call direction more often than not while still
missing magnitude often enough to lose on MAE.

**Error stability by year.** Ridge beats persistence in 8 of 17 years at h=1 and 10 of 17 at h=3;
base_drift in 7 and 8; gradient boosting in 1 and 6; the random forest in 3 and 1. Wins cluster in
2017-2019 and 2021-2026, losses in 2011-2016 and 2020. Trending periods reward the drift term;
turning points punish it.

**Scale-free error.** MASE against the in-sample naive scale (mean absolute monthly change of 1.9718
pp through 2009M12): at h=1 persistence 0.817, ridge 0.776, elasticnet 0.890, gradient boosting 1.238,
random forest 1.352. At h=6 persistence 2.199, ridge 2.453 and the random forest 3.494. The ranking is
unchanged, so the conclusion is not an artefact of measuring error in percentage points.

### 5.8 Answering the research questions

**RQ1.** No. No model beats persistence with statistical significance at any horizon. The one
improvement that reaches conventional significance in any specification is a *loss* (ridge at twelve
months, relMAE 1.276, p = 0.011).

**RQ2.** Yes, materially. Models win in the 2022-2026 period and lose in 2010-2019. A pre-declared
later-start check confirms a 17% gain for a drift benchmark at one month (p = 0.020) but no gain for
any machine-learning model.

**RQ3.** The error is wide: about 7 pp (central 90%) at one month, 24 pp at six and 42 pp at twelve.
One- and three-month projections are defensible with an explicit band; six months is marginal; twelve
months is a scenario.

**RQ4.** The business-intelligence layer makes the evidence inspectable - every forecast row, every
scoreboard cell, every robustness check and every coverage gap - while constraining what a dashboard
may claim. It does not add predictive power.

---

## 6. Discussion

### 6.1 Why persistence wins

Three mechanisms explain the result, and they are mutually reinforcing.

**Persistence is close to optimal for a near-unit-root series.** With an AR(1) coefficient of 0.983,
the conditional mean of next month's inflation is last month's inflation plus a small constant. Any
model that deviates from that estimate must earn its deviation with genuine predictive information. The
available predictors - lagged inflation, the exchange rate, the policy rate - are themselves persistent
and collinear, so the independent variation available for forecasting is much smaller than the number
of features suggests.

**The signal that exists is regime-specific.** The exchange rate and inflation move together, but the
relationship is unstable: pass-through accelerates in a crisis and weakens under stabilisation. A
linear model estimated on the full window averages the regimes and produces coefficients that are
wrong in every one of them. This is visible in Table 2 and is the reason the pooled result is parity
while the regime results show 30% gains and 75% losses.

**Flexible models overfit a short, autocorrelated sample.** With 275 observations, fifteen
predictors, and a target that is almost a random walk, tree ensembles and regularised regressions have
little independent variation to exploit. The ensembles split on lagged inflation, which is another way
of approximating persistence, but they do so with variance that persistence does not have. Hence
relMAE of 1.3-1.7 and significant losses.

### 6.2 What the base effect does

The base term deserves separate comment because it is often confused with model skill. For horizons up
to eleven months, part of the year-on-year rate is already determined: the denominator is published.
base_freeze shows what happens if prices stop moving after the origin - it is badly wrong, because
prices do move, but its errors are purely the numerator. base_drift adds a local trend and performs
best at three and six months. Much of what looks like "forecasting ability" in a year-on-year
inflation model is arithmetic on the base; the genuinely uncertain part is the path of prices over the
next \(h\) months, and that is where the models fail.

This also explains the twelve-month result. At \(h = 12\) the base is unpublished, so the mechanical
component is unavailable and the task is a genuine one-year-ahead price forecast. Persistence wins
outright. The horizon is not merely harder; it is a different problem.

### 6.3 Implications for policy and practice

The practical implication is that a one- to three-month inflation projection should be published as a
band, not a point, and should be anchored on the latest observed rate. The band is wide: ±3.5 pp at
one month, ±12 pp at six. A model that claims to sharpen that band without a statistically detectable
improvement is misleading its users.

For the Bank of Ghana, the result is consistent with a policy framework in which inflation expectations
and the fiscal position dominate short-run dynamics. It does not follow that modelling is useless; it
follows that the marginal return to model complexity is low relative to the return to timely data and
clear communication of uncertainty.

For the machine-learning literature, the result is a cautionary case. A well-specified ensemble with
fixed hyperparameters can still be 30-60% worse than a naive benchmark when the series is persistent
and the sample is short. Reported gains in such settings should be checked against persistence, with a
DM test, before they are believed.

### 6.4 The business-intelligence layer

The BI layer is deliberately downstream of the analysis. Its tables are exports of verified outputs,
not a second computation: `fact_forecast_results` contains all 7,290 forecasts with their origin and
target months, `fact_scoreboard` reproduces the audited accuracy, `fact_error_distribution` carries the
interval width, `fact_robustness` carries the four checks, and `fact_coverage_monthly` exposes every
gap. A dashboard built on these tables cannot silently smooth the non-food gap or average across
models without the reader seeing it.

The layer is delivered as data and specification rather than as a Power BI file because Power BI
Desktop is not installed on the build machine. That limitation is stated in the implementation guide
and in the project decisions; no `.pbix` is claimed to exist.

---

## 7. Limitations

1. **Sample length.** 275 usable monthly observations and three regime breaks are enough to compare
   models but not enough to estimate flexible ones reliably. The negative machine-learning result is
   therefore a statement about this sample as much as about the models.
2. **No real-time vintage archive.** The study respects publication lags but uses the latest available
   series, not first-release vintages. Ghanaian CPI revisions are small but not zero, so a true
   real-time evaluation could differ slightly.
3. **Regime labels are descriptive.** The 2010-2019, 2020-2021, 2022-2023 and 2024-2026 windows were
   chosen for interpretation, not estimated. The later-start check mitigates but does not remove this
   discretion.
4. **One target.** Food and non-food inflation are analysed descriptively but not modelled as separate
   targets, so the study cannot say whether persistence dominates at the component level too.
5. **No conditional intervals.** The reported bands are unconditional error quantiles. They do not
   widen automatically in a crisis, which is when they are most needed.
6. **Structural exclusions.** Neural networks were excluded by design (`DECISIONS.md` D-018) on
   sample-size grounds, so the study cannot claim that deep learning would fail; it claims that it
   cannot be estimated defensibly here.
7. **Gaps left open.** The non-food index defect, the 14-month T-bill/M2 gap and the pre-2003 policy
   rate are documented and left missing. Any analysis needing those series is outside this design.
8. **Single-country, single-frequency.** The conclusions are about Ghanaian monthly inflation and do
   not generalise automatically to quarterly or annual frameworks, or to other economies.

---

## 8. Conclusion and recommendations

### 8.1 Conclusion

This project set out to determine whether statistical or machine-learning models can forecast
Ghanaian headline inflation better than a real-time random walk. The answer, on 2010-2026 data
evaluated at the origin with publication lags respected, is no.

Persistence is not beaten with statistical significance at one, three, six or twelve months. The best
one-month model improves MAE by 5% with a p-value of 0.354; at three and six months the improvements
are 3% and 6% and equally indistinguishable from noise. Sixteen of 37 comparisons are significant, and
every one is a loss. The negative result is not an artefact of the metric, the sample start, or the
unit of measurement: it survives a later-start window, directional-accuracy scoring, year-by-year
decomposition and MASE.

The qualifications are as important as the headline. A drift benchmark improves on persistence by 17%
at one month in 2015-2026 (p = 0.020), and the flexible models improve by 20-35% during the 2022-2026
cycle. Those gains are regime-specific and were not knowable at the origin. Reporting them as general
skill would repeat the error this study was designed to avoid.

The project's methodological contribution is the demonstration that a 45% understatement of one-month
error follows from using the origin month's inflation rate - a mistake that would have reversed the
ranking of every model in the study. Publication lags, not model choice, determine whether a
forecasting result is credible.

### 8.2 Recommendations

1. **Publish bands, not points.** Any operational inflation projection from this framework should
   carry the empirical error band and the horizon claim level.
2. **Report persistence alongside every model.** A forecast evaluation without the real-time random
   walk is not interpretable.
3. **Treat regime dependence as a first-class finding.** Future work should test regime-switching or
   time-varying-parameter specifications, declared in advance, rather than adding features.
4. **Extend the real-time archive.** A vintage database of Ghanaian CPI releases would allow a true
   first-release evaluation and is the highest-value data investment for this line of work.
5. **Model the components.** A food/non-food disaggregation may reveal where the little available
   signal lives, given that food inflation is more volatile than headline.
6. **Keep the BI layer descriptive.** The dashboard should present verified evidence with its
   uncertainty; it should not be used to imply predictive power the models do not have.

---

## 9. References

Atkeson, A., & Ohanian, L. E. (2001). Are Phillips curves useful for forecasting inflation? *Federal
Reserve Bank of Minneapolis Quarterly Review, 25*(1), 2-11.

Adu, G., & Marbuah, G. (2011). Determinants of inflation in Ghana: An empirical investigation. *South
African Journal of Economics, 79*(3), 251-269.

Bank of Ghana. (2026). *Summary of Economic and Financial Data, November 2026*. Accra: Bank of Ghana.
https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/

Bawumia, M. (2010). *Monetary Policy and Financial Sector Reform in Africa: Ghana's Experience*.
Accra: Combert Impressions.

Bergmeir, C., Hyndman, R. J., & Koo, B. (2018). A note on the validity of cross-validation for
evaluating autoregressive time series prediction. *Computational Statistics & Data Analysis, 120*,
70-83.

Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5-32.

Cerqueira, V., Torgo, L., & Mozetič, I. (2020). Evaluating time series forecasting models: An
empirical study on performance estimation methods. *Machine Learning, 109*(11), 1997-2028.

Dickey, D. A., & Fuller, W. A. (1979). Distribution of the estimators for autoregressive time series
with a unit root. *Journal of the American Statistical Association, 74*(366), 427-431.

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business &
Economic Statistics, 13*(3), 253-263.

Faust, J., & Wright, J. H. (2013). Forecasting inflation. In G. Elliott, C. Granger, & A. Timmermann
(Eds.), *Handbook of Economic Forecasting* (Vol. 2, pp. 2-56). Amsterdam: Elsevier.

Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of
Statistics, 29*(5), 1189-1232.

Friedman, M. (1968). The role of monetary policy. *American Economic Review, 58*(1), 1-17.

Ghana Statistical Service. (2026). *Consumer Price Index and Inflation* [Data set]. StatsBank.
https://statsbank.statsghana.gov.gh/

Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems.
*Technometrics, 12*(1), 55-67.

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.).
Melbourne: OTexts.

Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy.
*International Journal of Forecasting, 22*(4), 679-688.

Kwiatkowski, D., Phillips, P. C. B., Schmidt, P., & Shin, Y. (1992). Testing the null hypothesis of
stationarity against the alternative of a unit root. *Journal of Econometrics, 54*(1-3), 159-178.

Meese, R. A., & Rogoff, K. (1983). Empirical exchange rate models of the seventies: Do they fit out of
sample? *Journal of International Economics, 14*(1-2), 3-24.

Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and
autocorrelation consistent covariance matrix. *Econometrica, 55*(3), 703-708.

Ocran, M. K. (2007). *A Modelling of Ghana's Inflation Experience: 1960-2003* (AERC Research Paper
169). Nairobi: African Economic Research Consortium.

Phelps, E. S. (1967). Phillips curves, expectations of inflation and optimal unemployment over time.
*Economica, 34*(135), 254-281.

Phillips, A. W. (1958). The relation between unemployment and the rate of change of money wage rates
in the United Kingdom, 1861-1957. *Economica, 25*(100), 283-299.

Sowa, N. K., & Kwakye, J. K. (1993). *Inflationary Trends and Control in Ghana* (AERC Research Paper
22). Nairobi: African Economic Research Consortium.

Stock, J. H., & Watson, M. W. (2002). Macroeconomic forecasting using diffusion indexes. *Journal of
Business & Economic Statistics, 20*(2), 147-162.

Stock, J. H., & Watson, M. W. (2007). Why has U.S. inflation become harder to forecast? *Journal of
Money, Credit and Banking, 39*(s1), 3-33.

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review.
*International Journal of Forecasting, 16*(4), 437-450.

Taylor, J. B. (1993). Discretion versus policy rules in practice. *Carnegie-Rochester Conference
Series on Public Policy, 39*, 195-214.

Zou, H., & Hastie, T. (2005). Regularization and variable selection via the elastic net. *Journal of
the Royal Statistical Society: Series B, 67*(2), 301-320.

---

## Appendix A. Data coverage

| Series | Start | End | Months observed | Missing inside span | Source |
|---|---|---|---|---|---|
| CPI, all items | 1998M01 | 2026M10 | 346 | 0 | GSS; BoG 2026M02+ |
| CPI, food | 1998M01 | 2026M10 | 346 | 0 | GSS; BoG 2026M02+ |
| CPI, non-food | 1998M01 | 2026M10 | 289 | 57 | GSS (defect 2021M01-2025M09) |
| Headline inflation | 1999M01 | 2026M10 | 334 | 0 | GSS |
| Food inflation | 1999M01 | 2026M10 | 334 | 0 | GSS |
| Non-food inflation | 1999M01 | 2026M10 | 277 | 57 | GSS |
| PPI, all industries | 2006M12 | 2026M10 | 242 | 0 | GSS |
| PPI inflation | 2007M09 | 2026M10 | 230 | 0 | GSS |
| Exchange rate, average | 1998M01 | 2026M10 | 346 | 0 | GSS; BoG 2024M09+ |
| Exchange rate, end-period | 2019M01 | 2026M10 | 94 | 0 | BoG |
| Policy rate | 2002M11 | 2026M10 | 288 | 0 | BoG; GSS legacy before 2003 |
| 91-day Treasury bill | 1998M01 | 2026M10 | 332 | 14 | GSS; BoG 2025M10+ |
| Broad money (M2) | 1999M12 | 2026M10 | 320 | 14 | GSS; BoG 2025M10+ |
| M2 growth | 2000M01 | 2026M10 | 296 | 26 | Derived from M2 |

## Appendix B. Full scoreboard

The complete 37-row scoreboard, including all DM statistics, is `Data/Processed/forecast_scoreboard.csv`.
The row-level forecast log (7,290 forecasts with origin, target, truth, forecast and error) is
`Data/Processed/forecast_log.csv`. Both are reproduced by notebook 05 and re-derived independently by
`Research/scripts/verify_outputs.py`.

## Appendix C. Reproducibility and verification

| Component | File | Verification |
|---|---|---|
| Data build | `Notebooks/02_build_monthly_panel.ipynb` | 346 months, no duplicates, gaps preserved |
| Validation | `Notebooks/03_validation_and_coverage.ipynb` | CPI reproduction, coverage, splice checks |
| Targets and features | `Notebooks/04_target_and_features.ipynb` | truncated-data rebuild, max diff 7.1e-15 |
| Benchmarks and models | `Notebooks/05_benchmarks_and_models.ipynb` | 7,290 forecasts, deterministic seeds |
| Diagnostics | `Notebooks/06_results_and_diagnostics.ipynb` | look-ahead comparison, regime table |
| Descriptive and robustness | `Notebooks/07_descriptive_and_robustness.ipynb` | 13 exported tables, 5 figures |
| BI star schema | `Notebooks/08_bi_star_schema.ipynb` | 71 checks, all passing |
| Release gate | `Research/scripts/verify_outputs.py` | 71 independent checks, 0 failures |

All notebooks execute end to end without errors. The models use fixed random seeds and no sampling,
so repeated runs reproduce identical numbers. `verify_outputs.py` re-computes the scoreboard, regime
ratios, look-ahead table, feature matrix, robustness tables and BI exports with separate code and
fails the build on any disagreement. Raw downloads are never modified; processed files are written to
`Data/Processed` and `Data/BI`, and the validation report is `Data/Processed/verification_results.csv`.
