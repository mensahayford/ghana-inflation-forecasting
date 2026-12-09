# Modelling Report

**Project:** Ghana Inflation Analysis and Forecasting
**Report date:** 2026-12-08
**Stage:** modelling, authorised 2026-12-08 (`DECISIONS.md` D-015)
**Status:** complete for horizons 1, 3, 6 and 12 months. No forecast has been deployed and no
dashboard has been built.

---

## 1. What this report answers

Can Ghana's monthly headline inflation be forecast one, three, six and twelve months ahead, and do
machine-learning methods improve on a simple benchmark?

The short answer is: **the data support a 1-3 month projection with an error band of roughly
1.5-3 percentage points, and no model in this study beats the persistence benchmark by a
statistically detectable margin at any horizon.** The result is a genuine negative finding and this
report documents it rather than working around it.

---

## 2. Inputs

Everything is computed from the analysis panel built in the dataset stage and published in
`Data/Processed/ghana_monthly_analysis_panel.csv` (346 months, 1998M01-2026M10).

| Item | Value |
|---|---|
| Target | `headline_inflation_yoy`, percent, year-on-year |
| Point-in-time feature rows | 1,384 (346 origins x 4 horizons) |
| Rows usable under the main feature set | 1,082 |
| Usable origins per horizon | 275 / 273 / 270 / 264 |
| Training pairs at the first evaluation origin | 73 / 71 / 68 / 62 |
| Training pairs at the last evaluation origin | 273 / 269 / 263 / 251 |

The usable sample starts at **origin 2003M11**, not 2002M11, because the feature `policy_chg12`
needs the policy rate twelve months earlier as well.

No value was imputed. A row is used only when the target and every model input are observed
(`DECISIONS.md` D-011).

---

## 3. The information set

This is the part of the design that decides whether any number in this report is trustworthy.

| Series | Publication lag used | Reason |
|---|---|---|
| CPI, headline and food inflation | 1 month | GSS releases month `m` during month `m+1` |
| GHS/USD monthly average | 0 | arithmetically complete when the month ends |
| Monetary policy rate | 0 | MPC decisions take effect within the month |

Consequence: at origin `t` the newest published inflation rate is `y(t-1)`. **The benchmark
forecast for any horizon is therefore `y(t-1)`, not `y(t)`.**

Notebook 04 verifies this structurally. It rebuilds every feature row from a panel truncated to what
had been published at that origin, and asserts that nothing changes
(`Data/Processed/publication_lags.csv`).

### The base-effect term

Headline inflation at the target month is `CPI(s)/CPI(s-12) - 1`. At origin `t`, with `s = t+h`:

| Horizon | Months of the y/y window already published | Base term `CPI(s-12)` available? |
|---|---|---|
| 1 | 10 of 12 | yes |
| 3 | 8 of 12 | yes |
| 6 | 5 of 12 | yes |
| 12 | 0 of 12 | **no** - it is `CPI(t)`, released during `t+1` |

That asymmetry is the structural reason the 12-month horizon behaves differently, and it is why the
ARIMA model produces no 12-month forecast: it would need a price level that does not exist yet at
the origin.

---

## 4. Evaluation design

`DECISIONS.md` D-019.

| Element | Choice |
|---|---|
| Scheme | Rolling origin, expanding window |
| Evaluation origins | 2010M01 to 2026M09 depending on horizon (190-201 per horizon) |
| Training rule | `target_month <= origin - 1`, which embeds the `h`-month embargo |
| Minimum training pairs | 60 |
| Metrics | MAE, RMSE, MAE relative to persistence |
| Test | Diebold-Mariano against persistence, Newey-West variance with `h-1` lags, Harvey-Leybourne-Newbold correction |
| Hyperparameters | fixed in advance, never tuned on the evaluation window |
| Refitting | every model re-fitted at every origin; nothing carried over |

The embargo is not a formality. Year-on-year targets overlap by construction: `y(t+1)` and `y(t+2)`
share eleven months of price data. Without the embargo a model trained "up to the present" would be
scored on targets whose inputs it had already seen.

---

## 5. Benchmarks

Five benchmarks, reported in full. Comparing a model only against the weakest available benchmark is
the standard way forecasting claims get inflated, so none is omitted.

| Name | Forecast for `s = t+h` |
|---|---|
| `persistence` | `y(t-1)` - the newest published rate |
| `mean_expanding` | mean of `y` up to `t-1` |
| `base_freeze` | `CPI(t-1)/CPI(s-12) - 1` - published base, prices frozen |
| `base_drift` | `CPI(t-1)·exp(g(h+1))/CPI(s-12) - 1` - base plus average drift |
| `drift_only` | `exp(12g) - 1` |

`drift_only` is algebraically the same estimator as `persistence`, computed from the index instead of
the published rate. It is retained as a consistency check, and it is not an independent competitor.
The check does not return zero: across the 786 evaluable origin-horizon pairs the two differ by a
median of 0.055 pp, a 90th percentile of 0.149 pp and a maximum of 0.319 pp (origin 2010M04). The
cause is index precision, not a defect - the published CPI index carries one decimal, and at an index
level near 30 a 0.1 step is about 0.4 pp of a 20% year-on-year rate. The discrepancy therefore
measures the gap between two series rather than proving them identical, and its effect on the
scoreboard is negligible: at one month the two produce MAE 1.613 and 1.610.

---

## 6. Candidate models

All models use the same point-in-time feature matrix and the same training rule, so differences in
the scoreboard are attributable to the model, not to the data.

| Model | Specification | Why included |
|---|---|---|
| `ridge` | standardised linear regression, `alpha = 10` | regularised linear baseline over all features |
| `elasticnet` | `alpha = 0.5`, `l1_ratio = 0.5` | handles the collinearity of lagged inflation |
| `hist_gb` | gradient boosting, depth 2, 200 iterations, lr 0.05, min leaf 20, L2 1.0 | flexible non-linear learner; tests whether added capacity helps |
| `random_forest` | 200 trees, depth 3, min leaf 10 | non-parametric alternative |
| `arima` | ARIMA(1,1,0) on log CPI, forecast `h+1` steps, converted to y/y with the published base | classical time-series route, no features |

Feature list (15 for h<=11, 14 for h=12): `y_lag1`, `y_lag2`, `y_lag3`, `y_lag6`, `food_lag1`,
`mom1`, `mom3`, `yoy_known`, `fx_level`, `fx_chg1`, `fx_chg3`, `fx_chg12`, `policy_rate`,
`policy_chg12`, and `base_term` where it exists.

Hyperparameters are deliberately conservative. With 60-270 training rows, deeper trees or stronger
learning rates would memorise the 2022 crisis and generalise nowhere.

---

## 7. Results

MAE in percentage points. `rel` is MAE divided by the persistence MAE at the same horizon.

### Horizon 1 month

| Model | MAE | RMSE | rel | DM p |
|---|---|---|---|---|
| **ridge** | **1.529** | 2.510 | **0.950** | 0.354 |
| persistence | 1.610 | 2.834 | 1.000 | - |
| base_drift | 1.612 | 2.412 | 1.001 | 0.992 |
| drift_only | 1.613 | 2.836 | 1.002 | 0.633 |
| elasticnet | 1.755 | 2.752 | 1.090 | 0.097 |
| arima | 2.189 | 3.116 | 1.359 | 0.001 |
| hist_gb | 2.442 | 4.269 | 1.516 | 0.000 |
| random_forest | 2.665 | 5.108 | 1.655 | 0.000 |
| base_freeze | 2.762 | 3.805 | 1.715 | 0.000 |
| mean_expanding | 7.938 | 10.372 | 4.929 | 0.000 |

### Horizon 3 months

| Model | MAE | RMSE | rel | DM p |
|---|---|---|---|---|
| **base_drift** | **2.776** | 3.948 | **0.970** | 0.746 |
| ridge | 2.797 | 4.579 | 0.977 | 0.751 |
| drift_only | 2.861 | 4.860 | 1.000 | 0.832 |
| persistence | 2.862 | 4.860 | 1.000 | - |
| elasticnet | 2.887 | 4.707 | 1.009 | 0.903 |
| hist_gb | 3.812 | 6.343 | 1.332 | 0.002 |
| random_forest | 4.325 | 7.250 | 1.511 | 0.000 |
| arima | 4.459 | 6.050 | 1.558 | 0.000 |
| base_freeze | 5.259 | 6.945 | 1.837 | 0.000 |
| mean_expanding | 8.023 | 10.484 | 2.803 | 0.000 |

### Horizon 6 months

| Model | MAE | RMSE | rel | DM p |
|---|---|---|---|---|
| **base_drift** | **4.079** | 6.141 | **0.941** | 0.468 |
| drift_only | 4.331 | 7.122 | 0.999 | 0.595 |
| persistence | 4.335 | 7.125 | 1.000 | - |
| elasticnet | 4.493 | 7.401 | 1.036 | 0.626 |
| ridge | 4.837 | 7.908 | 1.116 | 0.190 |
| hist_gb | 5.862 | 8.819 | 1.352 | 0.005 |
| random_forest | 6.889 | 10.329 | 1.589 | 0.001 |
| mean_expanding | 8.101 | 10.608 | 1.869 | 0.000 |
| arima | 8.157 | 10.311 | 1.882 | 0.000 |
| base_freeze | 9.056 | 11.331 | 2.089 | 0.000 |

### Horizon 12 months

| Model | MAE | RMSE | rel | DM p |
|---|---|---|---|---|
| **drift_only** | **7.015** | 11.217 | 1.000 | 0.768 |
| persistence | 7.017 | 11.215 | 1.000 | - |
| elasticnet | 7.521 | 11.189 | 1.072 | 0.446 |
| mean_expanding | 8.202 | 10.771 | 1.169 | 0.369 |
| hist_gb | 8.307 | 12.015 | 1.184 | 0.210 |
| ridge | 8.957 | 13.163 | 1.276 | 0.011 |
| random_forest | 9.199 | 13.633 | 1.311 | 0.089 |

`arima` and the base benchmarks produce no 12-month forecast: the base price level is unpublished at
the origin.

---

## 8. What the results mean

**1. No model beats persistence by a detectable margin at any horizon.**

37 model-horizon combinations were scored. Seven have a relative MAE below 1.0. **None** has a
Diebold-Mariano p-value below 0.05. The best result in the study, ridge at one month, is a 5.0%
improvement with p = 0.354 - consistent with chance.

**2. Where a "win" appears, it is usually persistence wearing a different hat.**

At 3 and 6 months the best performers are `base_drift` and `drift_only`, which are arithmetic
restatements of persistence. They do not add information; they reorganise it.

**3. Machine learning actively degrades accuracy on this dataset.**

| Horizon | hist_gb rel MAE | random_forest rel MAE |
|---|---|---|
| 1 | 1.52 | 1.66 |
| 3 | 1.33 | 1.51 |
| 6 | 1.35 | 1.59 |
| 12 | 1.18 | 1.31 |

Both ensembles are significantly worse than persistence at 1, 3 and 6 months (p < 0.01 in every case).
At 12 months they are still worse on MAE, but no longer significantly so (`hist_gb` p = 0.210,
`random_forest` p = 0.089), because persistence itself degrades so much at that horizon that the gap
stops being distinguishable. This is not a tuning failure: the models are already heavily
regularised. It is the expected consequence of fitting flexible functions to 60-270 observations of a
near-unit-root series with three structural breaks.

**4. ARIMA on the price level is badly biased upward.**

Mean error at 6 months is +8.1 percentage points: the model extrapolates the 2022-2023 price surge
and never comes back down. Its 6-month MAE (8.16) is worse than predicting nothing (4.34).

**5. Error grows steeply with the horizon, though less than proportionally.**

| Horizon | Persistence MAE | Persistence RMSE | MAE relative to h=1 |
|---|---|---|---|
| 1 | 1.61 | 2.83 | 1.00 |
| 3 | 2.86 | 4.86 | 1.78 |
| 6 | 4.34 | 7.13 | 2.70 |
| 12 | 7.02 | 11.22 | 4.36 |

A twelve-fold increase in horizon multiplies the error by 4.4, so it is neither linear nor a square
root (which would give about 3.5). The practical reading: a 1-month projection is worth about ±1.6
percentage points, while a 12-month projection is worth about ±7.0 against a standard deviation of 9.8
inside the evaluation window. At that point the forecast explains little more than the series' own
spread.

**6. The pooled average hides a sign switch.** Section 9 splits the same forecasts by regime and
finds the models clearly *worse* than persistence in 2010-2019 and clearly *better* in 2022-2026.
Neither finding is visible in the pooled table above, and both are real.

---

## 9. Regime analysis

The pooled scoreboard averages over four very different periods. Splitting by the month the outcome
materialised changes the picture, and this is the most informative table in the study.

MAE relative to persistence **inside each regime** (below 1.0 = beat persistence):

| Horizon | Regime | ridge | elasticnet | hist_gb | random_forest | base_drift |
|---|---|---|---|---|---|---|
| 1 | 2010-2019 calm | 1.022 | 1.492 | 1.563 | 1.524 | 1.752 |
| 1 | 2020-2021 pandemic | 1.117 | 1.035 | 1.146 | 1.092 | 0.956 |
| 1 | 2022-2023 crisis | 0.949 | 1.041 | 1.458 | 1.776 | 0.722 |
| 1 | 2024-2026 disinflation | **0.799** | 0.721 | 1.724 | 1.772 | **0.685** |
| 3 | 2010-2019 calm | 1.175 | 1.447 | 1.396 | 1.495 | 1.647 |
| 3 | 2020-2021 pandemic | 1.035 | 0.819 | 1.016 | 1.098 | 1.039 |
| 3 | 2022-2023 crisis | 0.976 | 0.989 | 1.138 | 1.436 | 0.756 |
| 3 | 2024-2026 disinflation | **0.758** | 0.651 | 1.718 | 1.787 | **0.649** |
| 6 | 2010-2019 calm | 1.344 | 1.402 | 1.496 | 1.594 | 1.294 |
| 6 | 2020-2021 pandemic | 0.987 | 0.811 | 1.055 | 1.018 | 1.374 |
| 6 | 2022-2023 crisis | 1.220 | 1.092 | 1.112 | 1.253 | 0.815 |
| 6 | 2024-2026 disinflation | **0.779** | 0.668 | 1.639 | 2.193 | **0.737** |
| 12 | 2010-2019 calm | 1.832 | 1.551 | 1.628 | 1.509 | n/a |
| 12 | 2020-2021 pandemic | 0.524 | 0.504 | 0.536 | 0.574 | n/a |
| 12 | 2022-2023 crisis | 1.058 | 1.080 | 1.098 | 1.120 | n/a |
| 12 | 2024-2026 disinflation | 1.241 | 0.827 | 1.069 | 1.473 | n/a |

Source: `Data/Processed/scoreboard_by_regime.csv`. `base_drift` has no 12-month rows because its
base term is unpublished at that horizon.

### What this says

**1. The models are not uniformly useless; they are unstable.**

In the calm 2010-2019 period every candidate model is *worse* than persistence - ridge by 2% at one
month, `base_drift` by 75%. When inflation drifts slowly, nothing beats carrying the last published
rate forward, and any model that adjusts the forecast adds error.

In the 2022-2023 crisis and the 2024-2026 disinflation the same models *beat* persistence, by 20-35%
at one and three months. Ridge goes from 0.949 to 0.799 at h=1; `base_drift` from 0.722 to 0.685.

**2. The two effects cancel, which is why the pooled result is null.**

This is not a contradiction between section 7 and this section. It is the same data: a model that is
bad in one period and good in another scores as average, and the Diebold-Mariano test on the pooled
sample cannot detect a sign-switching gain.

**3. The recent gain is interpretable, but it is one episode.**

In 2024-2026 inflation fell from about 23% to about 5%. Persistence lags a decline by construction;
a model that sees the exchange rate and the policy stance can anticipate it. That is a plausible
economic mechanism, not a statistical accident.

But it covers 34 months, or 34 forecasts per horizon and 136 in total for a single model - one
disinflation, not a repeated experiment. Judging the model on it would be the equivalent of judging a
fund by its best year. **The honest statement is that the relationship exists, is regime-dependent, and cannot
be validated with one episode.**

**4. The tree ensembles fail in every regime at every working horizon.**

`hist_gb` and `random_forest` are worse than persistence in all four regimes at 1, 3 and 6 months.
The single exception is the 12-month pandemic window, where *every* model beat persistence - but
that says more about how badly persistence failed in 2021 than about the trees, since `elasticnet`
(0.504) and `ridge` (0.524) were better still than either ensemble (0.536 and 0.574). Their failure
is not about regime: it is about sample size relative to model capacity.

### Consequence for the claim

The defensible claim is **not** "the model works in the recent period". It is:

> A regularised linear model combining inflation persistence with the exchange rate and the policy
> rate improves on a random walk by 20-35% during the 2022-2026 inflation cycle, but loses to it by
> up to 75% during the calm 2010s. The pooled improvement is 5% and is not statistically
> distinguishable from zero. The relationship is therefore reported as regime-dependent and
> unproven, not as a forecasting system.

That is a weaker claim than a thesis title suggests, and it is the one the evidence supports.

---

## 10. Descriptive evidence and robustness

Notebook 07 supplies the evidence the scoreboard does not: what the series looks like, whether it is
stationary, how persistent it is, how its errors are distributed, and whether the headline result
survives four checks that were specified in advance (`DECISIONS.md` D-024). None of the checks feeds
back into the scoreboard; the 37 entries in section 7 are the same 37 entries.

### 10.1 The series in one table

| Series | n | Coverage | Mean | SD | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| Headline inflation | 334 | 1999M01-2026M10 | 16.96 | 12.00 | 0.40 | 13.20 | 63.00 |
| Food inflation | 334 | 1999M01-2026M10 | 15.27 | 15.61 | -11.10 | 9.10 | 76.80 |
| Non-food inflation | 277 | 1999M01-2020M12, 2025M10- | 17.23 | 9.60 | 3.80 | 14.80 | 57.90 |
| PPI inflation | 230 | 2007M09-2026M10 | 17.17 | 13.00 | 1.30 | 13.75 | 80.50 |
| FX depreciation | 334 | 1999M01-2026M10 | 17.33 | 25.84 | -31.04 | 9.72 | 150.00 |
| Policy rate | 288 | 2002M11-2026M10 | 18.78 | 5.22 | 12.50 | 17.00 | 30.00 |
| 91-day T-bill | 332 | 1998M01-2026M10 | 20.78 | 9.45 | 4.62 | 19.60 | 47.00 |
| M2 growth | 296 | 2000M01-2026M10 | 29.42 | 9.23 | 9.50 | 28.31 | 50.34 |

Headline inflation averages 16.96% over the full sample, but the distribution is not one regime:
19.97% in 1999-2009, 11.98% in 2010-2019, 9.91% in 2020-2021, 35.88% in 2022-2023 and 14.51% in
2024-2026. The mean is therefore a poor description of a typical month, and the regime splits in
section 9 are the right way to read the series.

### 10.2 Stationarity and persistence

| Series | ADF p | ADF conclusion | KPSS p | KPSS conclusion |
|---|---|---|---|---|
| Headline inflation | 0.057 | cannot reject unit root | 0.100 | cannot reject stationarity |
| Food inflation | 0.104 | cannot reject unit root | 0.100 | cannot reject stationarity |
| PPI inflation | 0.251 | cannot reject unit root | 0.100 | cannot reject stationarity |
| log CPI | 0.643 | cannot reject unit root | 0.010 | reject stationarity |
| Monthly log CPI change | 0.000 | reject unit root | 0.100 | cannot reject stationarity |
| Monthly log FX change | 0.000 | reject unit root | 0.100 | cannot reject stationarity |
| Policy rate | 0.016 | reject unit root | 0.073 | cannot reject stationarity |

The inflation rate is genuinely ambiguous: neither test rejects its own null. The price level and the
exchange rate are not: both are unit-root processes in levels and stationary in monthly changes. That
is the technical justification for modelling the year-on-year rate and benchmarking against a random
walk.

Headline inflation is extremely persistent. The AR(1) coefficient is 0.9834 (Newey-West s.e. 0.0253),
implying a shock half-life of about 41.5 months, and the autocorrelation is still 0.11 at lag 12. With
this degree of persistence, the newest published rate carries most of the usable information, which
is exactly the pattern the scoreboard shows.

### 10.3 Comovement with the exchange rate and the policy rate

Pairwise correlations, full sample, pairwise-complete:

| Indicator | Levels | 12-month changes |
|---|---|---|
| FX depreciation (y/y) | 0.718 | 0.677 |
| Policy rate | 0.708 | 0.689 |
| 91-day T-bill | 0.728 | 0.736 |
| PPI inflation (y/y) | 0.658 | 0.546 |
| M2 growth (y/y) | 0.233 | 0.043 |

The exchange-rate relationship is strong in both levels and changes, so it is not merely a shared
trend. M2 growth has essentially no linear association with inflation, which is why it is not a
feature in the main model. Cross-correlations of headline inflation with FX depreciation peak when
depreciation leads by three months (r = 0.798) and fall to 0.248 when inflation leads by six months.

These are descriptive associations only. A central bank that raises rates in response to inflation
produces a positive policy-rate correlation without the rate being an exogenous predictor, and
pass-through, anticipation and common shocks cannot be separated in this design. No causal claim is
made in this report.

### 10.4 Error distribution

| Horizon | Model | MAE | 5th pct | 95th pct | Within ±1 pp | Within ±2 pp |
|---|---|---|---|---|---|---|
| 1 | ridge | 1.529 | -3.117 | 4.039 | 56.2% | 79.1% |
| 3 | base_drift | 2.776 | -7.135 | 5.729 | 26.1% | 50.3% |
| 6 | base_drift | 4.079 | -12.333 | 11.246 | 24.0% | 40.3% |
| 12 | drift_only | 7.015 | -19.656 | 22.100 | 16.3% | 27.9% |

Bias is small at every horizon (under 0.5 pp on average), so the errors are close to symmetric but
very wide. A one-month projection has a central 90% band of roughly 7 percentage points; at six
months it is roughly 24 and at twelve roughly 42. The twelve-month result is a scenario, not a
forecast.

### 10.5 The four robustness checks

**Later evaluation start (2015M01).** Because the design is rolling-origin with a fixed expanding
window, a forecast at origin *t* does not depend on the evaluation start; this check is an exact
subset of the stored log. It qualifies the benchmark result:

| Horizon | base_drift rel. MAE | DM p | ridge rel. MAE | DM p | elasticnet rel. MAE | DM p |
|---|---|---|---|---|---|---|
| 1 | 0.830 | 0.020 | 0.941 | 0.317 | 1.052 | 0.367 |
| 3 | 0.826 | 0.054 | 0.918 | 0.283 | 0.956 | 0.531 |
| 6 | 0.859 | 0.079 | 1.061 | 0.480 | 0.980 | 0.786 |
| 12 | - | - | 1.193 | 0.053 | 0.981 | 0.824 |

Over the full window the same benchmark is 1.001 at h=1 and 0.970 at h=3. The post-2015 improvement
is real in the statistical sense at h=1, but it belongs to a drift term (a restatement of persistence
plus a trend), not to a machine-learning model, and it is concentrated in the 2022-2023 crisis and
the disinflation that followed. It is evidence of regime dependence, which section 9 already reports,
not of general skill.

**Directional accuracy.** Against the direction of change from `y(t-1)`: `base_drift` 0.658 at h=1,
0.650 at h=3, 0.642 at h=6; ridge 0.627, 0.599, 0.528; elasticnet 0.606, 0.645, 0.565; gradient
boosting 0.492, 0.513, 0.472; random forest 0.492, 0.421, 0.404. Persistence is undefined because it
never forecasts a change. The models with a trend term can call direction more often than not while
still missing the magnitude often enough to lose on MAE.

**Error stability by year.** Ridge beats persistence in 8 of 17 years at h=1 and 10 of 17 at h=3;
`base_drift` in 7 and 8; gradient boosting in 1 and 6; the random forest in 3 and 1. Wins cluster in
2017-2019 and 2021-2026; losses in 2011-2016 and 2020. Trending periods reward the drift term,
turning points punish it, and the pooled average reports parity.

**Scale-free error.** MASE against the in-sample naive scale (mean absolute monthly change of 1.9718
pp through 2009M12): persistence 0.817 at h=1, ridge 0.776, elasticnet 0.890, gradient boosting
1.238, random forest 1.352. At h=6 persistence is 2.199, ridge 2.453 and the random forest 3.494. The
ranking is unchanged, so the conclusion is not an artefact of measuring in percentage points.

---

## 11. The look-ahead correction

During planning, an exploratory calculation reported a persistence MAE of about 1.3 percentage
points at one month. That number was wrong. It used `y(t)`, the inflation rate for the origin month
itself, which GSS publishes during the following month.

Recomputed over the same evaluation window with the two information sets:

| Horizon | MAE using `y(t-1)` (correct) | MAE using `y(t)` (look-ahead) | Error understated by |
|---|---|---|---|
| 1 | 1.610 | 0.877 | **45.5%** |
| 3 | 2.862 | 2.284 | 20.2% |
| 6 | 4.335 | 3.851 | 11.2% |
| 12 | 7.017 | 6.603 | 5.9% |

The mistake is most damaging at the shortest horizon - exactly where forecasts are usually claimed to
be most accurate. It is recorded as `DECISIONS.md` D-020 and quantified in notebook 06.

This is a result in its own right: a large share of the apparent precision in a careless Ghanaian
inflation backtest would come from using a figure that did not exist when the forecast was made.

---

## 12. What can and cannot be claimed

### Claimable

1. **A 1-3 month projection** with a stated error band: an MAE of about 1.6 pp at one month and
   2.9 pp at three months, delivered by persistence. Any model presented must carry these numbers
   alongside its own.
2. **A regime-dependent result** (section 9): the same models lose to persistence by up to 75% in
   calm periods and beat it by 20-35% during the 2022-2026 cycle. The pooled gain is 5% and is not
   significant. The pre-declared later-start check (section 10.5) shows `base_drift` 17% better than
   persistence at h=1 in 2015-2026 (DM p = 0.02), which is the same phenomenon in a subsample, not
   independent confirmation of general skill. Report it as conditional, not as a system.
3. **A negative result about model complexity.** On 334 monthly observations of a series with three
   regime breaks, gradient boosting and random forests are 18-66% worse than a random walk. This is
   a reproducible, defensible finding and it is directly relevant to any project that proposes
   machine learning for a short Ghanaian macro series.
4. **A methodological contribution** about real-time information sets in Ghanaian macro data, with a
   quantified size for the error that ignoring them introduces.

### Not claimable

1. A 12-month inflation forecast. Every model is at or worse than persistence, and the base-effect
   term does not exist at that horizon.
2. That machine learning outperforms econometric benchmarks on this dataset.
3. That a 5% MAE gain with p = 0.354 is an improvement.

---

## 13. Limitations

| Limitation | Consequence |
|---|---|
| 334 monthly observations, 190-201 evaluation origins | the DM test can only detect large improvements |
| Overlapping y/y targets | effective sample is smaller than the count suggests; handled by the embargo and Newey-West variance |
| Three regime breaks inside the window | models fitted across regimes underperform models fitted within them |
| Policy rate unavailable before 2002M11 | usable sample starts 2003M11, losing four years |
| T-bill and M2 gap 2024M08-2025M09 | those series are excluded from the main model (D-016) |
| Predictor set is small | no food production, fuel prices, rainfall, fiscal data, or survey expectations |
| No real-time data vintages | the panel is a final-revision snapshot, so revisions are not modelled |

The last two are the most likely explanations for the absence of skill, and both are data problems
rather than modelling problems.

---

## 14. Reproducing this report

```
Notebooks/04_target_and_features.ipynb        -> feature_matrix.csv, embargo_audit.csv, publication_lags.csv
Notebooks/05_benchmarks_and_models.ipynb      -> forecast_log.csv, forecast_scoreboard.csv
Notebooks/06_results_and_diagnostics.ipynb    -> scoreboard_by_regime.csv, lookahead_benchmark_comparison.csv, figures
Notebooks/07_descriptive_and_robustness.ipynb -> descriptive statistics, stationarity, robustness tables
Research/scripts/verify_outputs.py            -> verification_results.csv (71 independent checks)
```

Run in order. Notebooks 05-07 are deterministic: every random seed is fixed and no sampling is
involved, so the tables above reproduce exactly. `verify_outputs.py` recomputes the scoreboard,
regime ratios, look-ahead table and feature matrix from the panel with separate code and fails the
build if any of them disagree.

Environment: Anaconda base, Python 3.12, pandas 2.2.2, scikit-learn, statsmodels, matplotlib, scipy.
No package was installed for this stage (`DECISIONS.md` D-013).

---

## 15. What this report does not contain

No deployment and no automated forecast service. The business-intelligence layer is documented
separately in `Documentation/PowerBI_Implementation_Guide.md`; Power BI Desktop is not installed on
the build machine, so the deliverable is a validated star-schema export plus a full build
specification (`DECISIONS.md` D-023), not a `.pbix` file.
