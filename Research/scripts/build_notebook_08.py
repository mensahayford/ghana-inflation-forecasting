"""Build Notebooks/08_bi_star_schema.ipynb using nbformat.

Turns the verified analysis outputs into a documented star schema for Power BI,
with referential-integrity and row-count validation.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 08 - Business Intelligence Star Schema

**Project:** Ghana Inflation Analysis and Forecasting
**Depends on:** the panel, the forecast log and the descriptive/robustness exports
**Output:** `Data/BI/` - Power BI-ready CSV tables, a data dictionary, a relationship list and a
validation report

## Purpose

The dashboard must not compute its own economics. Every number it displays is exported here from a
file that has already been verified. This notebook reshapes those files into a star schema:

* six dimensions (`dim_date`, `dim_regime`, `dim_model`, `dim_horizon`, `dim_indicator`,
  `dim_quality`);
* eleven fact tables at declared grains;
* a data dictionary and a machine-readable relationship list;
* a validation report that fails if any key, row count or recomputed metric disagrees.

No value is recalculated from a different definition, no missing month is filled, and the non-food gap
is exported as missing so the dashboard can break the line rather than interpolate it.

**Power BI Desktop is not installed on this machine** (`DECISIONS.md` D-023). These files are the
deliverable; `Documentation/PowerBI_Implementation_Guide.md` contains the model, measures, page
specifications and build steps.
""")

code("""from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 60)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"
BI = ROOT / "Data" / "BI"
BI.mkdir(parents=True, exist_ok=True)

HORIZONS = [1, 3, 6, 12]

panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")

panel_dict = pd.read_csv(PROCESSED / "panel_data_dictionary.csv", encoding="utf-8-sig")
log = pd.read_csv(PROCESSED / "forecast_log.csv", encoding="utf-8-sig")
for c in ["origin", "target_month"]:
    log[c] = pd.PeriodIndex(log[c], freq="M")

board = pd.read_csv(PROCESSED / "forecast_scoreboard.csv", encoding="utf-8-sig")
regime_board = pd.read_csv(PROCESSED / "scoreboard_by_regime.csv", encoding="utf-8-sig")
lookahead = pd.read_csv(PROCESSED / "lookahead_benchmark_comparison.csv", encoding="utf-8-sig")
err_dist = pd.read_csv(PROCESSED / "error_distribution.csv", encoding="utf-8-sig")
later = pd.read_csv(PROCESSED / "robustness_later_start.csv", encoding="utf-8-sig")
direc = pd.read_csv(PROCESSED / "robustness_directional_accuracy.csv", encoding="utf-8-sig")
yearly = pd.read_csv(PROCESSED / "robustness_error_by_year.csv", encoding="utf-8-sig")
scale_free = pd.read_csv(PROCESSED / "robustness_scale_free.csv", encoding="utf-8-sig")
stationarity = pd.read_csv(PROCESSED / "stationarity_tests.csv", encoding="utf-8-sig")
ar1 = pd.read_csv(PROCESSED / "persistence_ar1.csv", encoding="utf-8-sig")
acf_tbl = pd.read_csv(PROCESSED / "acf_inflation.csv", encoding="utf-8-sig")
comov = pd.read_csv(PROCESSED / "comovement_correlations.csv", encoding="utf-8-sig")
cross_fx = pd.read_csv(PROCESSED / "cross_correlation_fx.csv", encoding="utf-8-sig")

print("Project folder:", ROOT.name)
print("BI folder:", BI.relative_to(ROOT))
print("panel:", panel.shape, "| forecast log:", log.shape, "| models:", log.model.nunique())
""")

md("""## 1. Dimensions

### Calendar and regime

`dim_date` is a complete monthly calendar from 1998M01 to 2026M12, so every observed month, every
forecast origin and every forecast target has a row. `date_key` is an integer `YYYYMM` and is the
join key used by every fact.

The regime labels are the same ones used in notebooks 06 and 07, assigned by month. They are a
descriptive device, not an official GSS classification.
""")

code("""def regime_of(p):
    if pd.Period("1998-01", "M") <= p <= pd.Period("2009-12", "M"):
        return "Pre-evaluation 1998-2009"
    if pd.Period("2010-01", "M") <= p <= pd.Period("2019-12", "M"):
        return "Calm 2010-2019"
    if pd.Period("2020-01", "M") <= p <= pd.Period("2021-12", "M"):
        return "Pandemic 2020-2021"
    if pd.Period("2022-01", "M") <= p <= pd.Period("2023-12", "M"):
        return "Crisis 2022-2023"
    if pd.Period("2024-01", "M") <= p <= pd.Period("2026-12", "M"):
        return "Disinflation 2024-2026"
    return "Outside sample"


REGIMES = [
    (1, "Pre-evaluation 1998-2009", "1998-01", "2009-12",
     "Model-free history; headline inflation is observed from 1999M01."),
    (2, "Calm 2010-2019", "2010-01", "2019-12",
     "Low and stable inflation; every candidate model loses to persistence here."),
    (3, "Pandemic 2020-2021", "2020-01", "2021-12",
     "COVID-19 shock and the start of the global inflation surge."),
    (4, "Crisis 2022-2023", "2022-01", "2023-12",
     "Inflation peaks at 54.1%; drift-based forecasts do comparatively well."),
    (5, "Disinflation 2024-2026", "2024-01", "2026-12",
     "Inflation falls from about 23% to about 5.5%."),
]
dim_regime = pd.DataFrame(REGIMES, columns=[
    "regime_key", "regime", "start_date", "end_date", "description"])
dim_regime["start_key"] = pd.PeriodIndex(dim_regime["start_date"], freq="M").strftime("%Y%m").astype(int)
dim_regime["end_key"] = pd.PeriodIndex(dim_regime["end_date"], freq="M").strftime("%Y%m").astype(int)
dim_regime["regime_order"] = dim_regime["regime_key"]

months = pd.period_range("1998-01", "2026-12", freq="M")
dim_date = pd.DataFrame({"period": months})
dim_date["date_key"] = dim_date["period"].dt.year * 100 + dim_date["period"].dt.month
dim_date["date"] = dim_date["period"].dt.to_timestamp().dt.strftime("%Y-%m-%d")
dim_date["year"] = dim_date["period"].dt.year
dim_date["quarter"] = dim_date["period"].dt.quarter
dim_date["month"] = dim_date["period"].dt.month
dim_date["month_name"] = dim_date["period"].dt.to_timestamp().dt.strftime("%B")
dim_date["month_short"] = dim_date["period"].dt.to_timestamp().dt.strftime("%b")
dim_date["year_month"] = dim_date["period"].astype(str)
dim_date["regime"] = dim_date["period"].map(regime_of)
dim_date["regime_key"] = dim_date["regime"].map(
    dim_regime.set_index("regime")["regime_key"])
dim_date["is_evaluation"] = (dim_date["period"] >= pd.Period("2010-01", "M")).astype(int)
dim_date = dim_date.drop(columns=["period"])

print("dim_date:", len(dim_date), "months,", dim_date.date_key.min(), "to", dim_date.date_key.max())
print(dim_regime[["regime_key", "regime", "start_date", "end_date"]].to_string(index=False))
""")

md("""### Models, horizons and data quality

`dim_model` carries the role of each model - benchmark, linear candidate, tree ensemble or time-series
candidate - and flags the two machine-learning entries. `dim_horizon` carries the claim level that the
report actually supports: one and three months are primary, six is secondary, twelve is descriptive
only.
""")

code("""MODELS = [
    (1, "persistence", "Benchmark", 0,
     "Real-time random walk: the newest published rate y(t-1). The benchmark that must be beaten."),
    (2, "mean_expanding", "Benchmark", 0,
     "Expanding mean of published inflation rates."),
    (3, "base_freeze", "Benchmark", 0,
     "Published price base with prices frozen after the origin."),
    (4, "base_drift", "Benchmark", 0,
     "Base effect plus the average monthly CPI drift over the last 12 published months."),
    (5, "drift_only", "Benchmark", 0,
     "Last published year of CPI drift extrapolated; algebraically a restatement of persistence."),
    (6, "ridge", "Linear", 0,
     "L2-regularised linear regression (alpha = 10) on 15 point-in-time features."),
    (7, "elasticnet", "Linear", 0,
     "Elastic net (alpha = 0.5, l1_ratio = 0.5) on the same features."),
    (8, "hist_gb", "Tree ensemble", 1,
     "Gradient boosting, depth 2, 200 iterations, learning rate 0.05."),
    (9, "random_forest", "Tree ensemble", 1,
     "Random forest, 200 trees, depth 3, minimum leaf 10."),
    (10, "arima", "Time series", 0,
     "ARIMA(1,1,0) on log CPI, forecast h+1 steps, converted to y/y with the published base."),
]
dim_model = pd.DataFrame(MODELS, columns=[
    "model_key", "model", "family", "uses_ml", "description"])

dim_horizon = pd.DataFrame([
    (1, 1, "1 month", "Primary", "Primary horizon: credible projection with a stated error band."),
    (3, 3, "3 months", "Primary", "Primary horizon: skill over persistence is not detectable."),
    (6, 6, "6 months", "Secondary", "Secondary horizon: persistence only; error is wide."),
    (12, 12, "12 months", "Descriptive", "Descriptive only: every model at or worse than persistence."),
], columns=["horizon_key", "horizon_months", "label", "claim_level", "description"])

dim_quality = pd.DataFrame([
    (1, "Official", "Official GSS or BoG series with continuous coverage inside its span."),
    (2, "Official - partial coverage", "Official series with a known gap or a late start."),
    (3, "Derived", "Computed from an official series; not an official observation itself."),
    (4, "Reference only", "Present for audit; excluded from modelling and dashboard measures."),
], columns=["quality_key", "quality_status", "meaning"])

print(dim_model[["model_key", "model", "family", "uses_ml"]].to_string(index=False))
print()
print(dim_horizon[["horizon_key", "label", "claim_level"]].to_string(index=False))
""")

md("""### Indicators

`dim_indicator` documents every column of the analysis panel, including the one series that is kept
only for audit (`policy_rate_gss_legacy`). Definitions and units are taken from the panel dictionary;
coverage and missing counts are recomputed from the panel itself rather than typed in.
""")

code("""INDICATOR_META = {
    "cpi_all_index": ("CPI, all items", 1, "Chain-linked index, 2021 = 100."),
    "cpi_food_index": ("CPI, food", 1, "Chain-linked index, 2021 = 100."),
    "cpi_nonfood_index": ("CPI, non-food", 2,
                          "Index is unusable 2021M01-2025M09: GSS block duplicated food. Gap left missing."),
    "headline_inflation_yoy": ("Headline inflation (y/y)", 1, "Primary prediction target."),
    "headline_inflation_mom": ("Headline inflation (m/m)", 1, "Monthly rate."),
    "food_inflation_yoy": ("Food inflation (y/y)", 1, "Supporting analytical variable."),
    "nonfood_inflation_yoy": ("Non-food inflation (y/y)", 2,
                              "Valid 1999M01-2020M12 and 2025M10 onward; 57-month gap left missing."),
    "ppi_all_index": ("PPI, all industries", 1, "Linked index series."),
    "ppi_inflation_yoy": ("PPI inflation (y/y)", 1, "Producer-price inflation."),
    "ppi_inflation_mom": ("PPI inflation (m/m)", 1, "Producer-price monthly rate."),
    "fx_usdghs_avg": ("Exchange rate, GHS/USD (average)", 1, "Monthly average, cedis per US dollar."),
    "fx_usdghs_eop": ("Exchange rate, GHS/USD (end of period)", 2,
                      "BoG portal series begins 2019M01."),
    "policy_rate": ("Monetary policy rate", 2, "BoG MPC decisions from 2002M11; month-end convention."),
    "policy_rate_gss_legacy": ("Policy rate, GSS legacy column", 4,
                               "Pre-2003 rediscount/prime regime; reference only, not used."),
    "tbill_91d": ("91-day Treasury bill rate", 2, "Gap 2024M08-2025M09; left missing."),
    "m2_level_ghc": ("Broad money (M2), level", 2, "Gap 2024M08-2025M09; left missing."),
    "m2_growth_yoy": ("M2 growth (y/y)", 3, "Derived from the M2 level; inherits its gap."),
    "fx_depreciation_yoy": ("Exchange-rate depreciation (y/y)", 3, "Derived from the monthly average."),
}

dict_idx = panel_dict.set_index("column")
ind_rows = []
for i, (col, (label, qkey, note)) in enumerate(INDICATOR_META.items(), start=1):
    s = panel[col]
    span = pd.period_range(s.first_valid_index(), s.last_valid_index(), freq="M")
    ind_rows.append({
        "indicator_key": i,
        "indicator": label,
        "panel_column": col,
        "units": dict_idx.loc[col, "units"],
        "definition": dict_idx.loc[col, "definition"],
        "source": dict_idx.loc[col, "source_and_notes"],
        "quality_key": qkey,
        "coverage_start": str(s.first_valid_index()),
        "coverage_end": str(s.last_valid_index()),
        "n_obs": int(s.notna().sum()),
        "n_missing_inside_span": int(s.reindex(span).isna().sum()),
        "notes": note,
    })
dim_indicator = pd.DataFrame(ind_rows)
print(dim_indicator[["indicator_key", "indicator", "quality_key", "n_obs",
                     "n_missing_inside_span"]].to_string(index=False))
""")

code("""dim_regime.to_csv(BI / "dim_regime.csv", index=False, encoding="utf-8-sig")
dim_date.to_csv(BI / "dim_date.csv", index=False, encoding="utf-8-sig")
dim_model.to_csv(BI / "dim_model.csv", index=False, encoding="utf-8-sig")
dim_horizon.to_csv(BI / "dim_horizon.csv", index=False, encoding="utf-8-sig")
dim_quality.to_csv(BI / "dim_quality.csv", index=False, encoding="utf-8-sig")
dim_indicator.to_csv(BI / "dim_indicator.csv", index=False, encoding="utf-8-sig")
print("written 6 dimension tables")
""")

md("""## 2. Fact tables

### Monthly inflation and indicators

Two monthly facts at different grains: `fact_inflation_monthly` is one row per month with the CPI and
inflation measures; `fact_indicators_monthly` is long by indicator so the exchange rate, policy rate,
T-bill, money and PPI can share one dimension and one measure pattern.
""")

code("""infl_cols = ["cpi_all_index", "cpi_food_index", "cpi_nonfood_index",
             "headline_inflation_yoy", "headline_inflation_mom",
             "food_inflation_yoy", "nonfood_inflation_yoy"]

fact_inflation = panel[infl_cols].copy()
fact_inflation.insert(0, "date_key", fact_inflation.index.year * 100 + fact_inflation.index.month)
fact_inflation = fact_inflation.reset_index(drop=True)

non_cpi = [c for c in INDICATOR_META if c not in infl_cols]
key_of = dim_indicator.set_index("panel_column")["indicator_key"]

fact_indicators = (panel[non_cpi]
                   .rename_axis("period")
                   .reset_index()
                   .melt(id_vars="period", var_name="panel_column", value_name="value")
                   .dropna(subset=["value"]))
fact_indicators["indicator_key"] = fact_indicators["panel_column"].map(key_of)
fact_indicators["date_key"] = (fact_indicators["period"].dt.year * 100
                               + fact_indicators["period"].dt.month)
fact_indicators = fact_indicators[["date_key", "indicator_key", "value"]]

print("fact_inflation_monthly:", fact_inflation.shape,
      "| non-food missing:", int(fact_inflation.nonfood_inflation_yoy.isna().sum()))
print("fact_indicators_monthly:", fact_indicators.shape,
      "| indicators:", fact_indicators.indicator_key.nunique())
""")

code("""# coverage: one row per indicator-month, present or not. No value is invented.
rows = []
for col, meta in INDICATOR_META.items():
    key = int(key_of[col])
    present = panel[col].notna()
    rows.append(pd.DataFrame({
        "date_key": panel.index.year * 100 + panel.index.month,
        "indicator_key": key,
        "is_present": present.astype(int).to_numpy(),
    }))
fact_coverage = pd.concat(rows, ignore_index=True)
fact_coverage = fact_coverage.sort_values(["indicator_key", "date_key"]).reset_index(drop=True)

print("fact_coverage_monthly:", fact_coverage.shape)
print(fact_coverage.groupby("indicator_key")["is_present"].sum().to_string())
""")

md("""### Forecast results, scoreboard and regimes

`fact_forecast_results` keeps every forecast with both the origin and the target date key, so the
dashboard can slice accuracy by when the forecast was made and by the month being forecast.
`fact_scoreboard` is the audited summary; `fact_regime_scoreboard` is the same six models split by
regime, long by model.
""")

code("""model_key = dim_model.set_index("model")["model_key"]

fact_forecast = log.copy()
fact_forecast["forecast_key"] = np.arange(1, len(fact_forecast) + 1)
fact_forecast["origin_date_key"] = fact_forecast["origin"].dt.year * 100 + fact_forecast["origin"].dt.month
fact_forecast["target_date_key"] = fact_forecast["target_month"].dt.year * 100 + fact_forecast["target_month"].dt.month
fact_forecast["model_key"] = fact_forecast["model"].map(model_key)
fact_forecast["horizon_key"] = fact_forecast["horizon"].astype(int)
fact_forecast = fact_forecast[["forecast_key", "model_key", "horizon_key",
                               "origin_date_key", "target_date_key",
                               "y_true", "y_hat", "error", "abs_error", "sq_error", "n_train"]]

fact_scoreboard = board.rename(columns={
    "horizon": "horizon_key", "n": "n_forecasts", "MAE": "mae", "RMSE": "rmse",
    "relMAE_vs_persistence": "rel_mae_vs_persistence",
    "mean_error": "mean_error", "DM_stat": "dm_stat", "DM_pvalue": "dm_pvalue"})
fact_scoreboard["model_key"] = fact_scoreboard["model"].map(model_key)
fact_scoreboard = fact_scoreboard[["horizon_key", "model_key", "n_forecasts", "mae", "rmse",
                                   "rel_mae_vs_persistence", "mean_error", "dm_stat", "dm_pvalue"]]

regime_key = dim_regime.set_index("regime")["regime_key"]
period_name = {
    "2010-2019 calm": "Calm 2010-2019",
    "2020-2021 pandemic": "Pandemic 2020-2021",
    "2022-2023 crisis": "Crisis 2022-2023",
    "2024-2026 disinflation": "Disinflation 2024-2026",
}
fact_regime = (regime_board
               .melt(id_vars=["horizon", "period"], var_name="model", value_name="rel_mae")
               .dropna(subset=["rel_mae"]))
fact_regime["regime"] = fact_regime["period"].map(period_name)
fact_regime["regime_key"] = fact_regime["regime"].map(regime_key)
fact_regime["horizon_key"] = fact_regime["horizon"].astype(int)
fact_regime["model_key"] = fact_regime["model"].map(model_key)

# number of forecasts behind each regime cell, from the log
tg_regime = log["target_month"].map(regime_of).map(
    {v: k for k, v in period_name.items()})
n_by = (pd.DataFrame({"horizon": log["horizon"], "period": tg_regime, "model": log["model"]})
        .groupby(["horizon", "period", "model"]).size().rename("n_forecasts").reset_index())
fact_regime = fact_regime.merge(n_by, on=["horizon", "period", "model"], how="left")
fact_regime = fact_regime[["regime_key", "horizon_key", "model_key", "n_forecasts", "rel_mae"]]

print("fact_forecast_results:", fact_forecast.shape)
print("fact_scoreboard:", fact_scoreboard.shape)
print("fact_regime_scoreboard:", fact_regime.shape,
      "| missing n:", int(fact_regime.n_forecasts.isna().sum()))
""")

md("""### Evaluation, robustness and diagnostics

The remaining facts carry the material the report uses for uncertainty and for the four pre-declared
checks. Robustness is exported long - one row per check, model, horizon and metric - so the dashboard
can switch metric without extra tables.
""")

code("""fact_lookahead = lookahead.rename(columns={
    "horizon": "horizon_key", "inflation_of_error": "ratio_lookahead_to_real_time"})
fact_lookahead["error_understated_pct"] = (1 - fact_lookahead["ratio_lookahead_to_real_time"]) * 100

fact_err = err_dist.rename(columns={
    "horizon": "horizon_key", "model": "model_name", "MAE": "mae", "RMSE": "rmse",
    "bias": "bias", "p05": "p05", "p25": "p25", "median": "median", "p75": "p75", "p95": "p95",
    "within_1pp": "within_1pp", "within_2pp": "within_2pp", "within_3pp": "within_3pp"})
fact_err["model_key"] = fact_err["model_name"].map(model_key)
fact_err = fact_err[["horizon_key", "model_key", "n", "mae", "rmse", "bias",
                     "p05", "p25", "median", "p75", "p95",
                     "within_1pp", "within_2pp", "within_3pp"]]

robust_rows = []
for _, r in later.iterrows():
    for metric in ["MAE_2015on", "relMAE_2015on", "DM_pvalue_2015on", "MAE_full", "relMAE_full"]:
        robust_rows.append({"check": "later_start_2015", "horizon_key": int(r["horizon"]),
                            "model_key": int(model_key[r["model"]]), "target_year": pd.NA,
                            "n": int(r["n"]), "metric": metric, "value": r[metric]})
for _, r in direc.iterrows():
    for metric, col in [("hit_rate", "hit_rate"), ("ties", "ties"), ("decided", "decided")]:
        robust_rows.append({"check": "directional_accuracy", "horizon_key": int(r["horizon"]),
                            "model_key": int(model_key[r["model"]]), "target_year": pd.NA,
                            "n": int(r["n"]), "metric": metric, "value": r[col]})
for _, r in yearly.iterrows():
    if r["n"] < 6:
        continue
    robust_rows.append({"check": "error_by_year", "horizon_key": int(r["horizon"]),
                        "model_key": int(model_key[r["model"]]), "target_year": int(r["target_year"]),
                        "n": int(r["n"]), "metric": "relMAE", "value": r["relMAE"]})
    robust_rows.append({"check": "error_by_year", "horizon_key": int(r["horizon"]),
                        "model_key": int(model_key[r["model"]]), "target_year": int(r["target_year"]),
                        "n": int(r["n"]), "metric": "MAE", "value": r["MAE"]})
for _, r in scale_free.iterrows():
    for metric, col in [("MASE", "MASE"), ("RMSE_over_sd_y", "RMSE_over_sd_y")]:
        robust_rows.append({"check": "scale_free", "horizon_key": int(r["horizon"]),
                            "model_key": int(model_key[r["model"]]), "target_year": pd.NA,
                            "n": int(r["n"]), "metric": metric, "value": r[col]})
fact_robustness = pd.DataFrame(robust_rows)
fact_robustness["target_year"] = fact_robustness["target_year"].astype("Int64")

diag_rows = []
for _, r in stationarity.iterrows():
    diag_rows.append({"diagnostic": "ADF", "series": r["series"], "lag": pd.NA,
                      "statistic": r["adf_stat"], "p_value": r["adf_p"],
                      "ci_low": np.nan, "ci_high": np.nan,
                      "n": int(r["n"]), "note": r["adf_conclusion"]})
    diag_rows.append({"diagnostic": "KPSS", "series": r["series"], "lag": pd.NA,
                      "statistic": r["kpss_stat"], "p_value": r["kpss_p"],
                      "ci_low": np.nan, "ci_high": np.nan,
                      "n": int(r["n"]), "note": r["kpss_conclusion"]})
for _, r in ar1.iterrows():
    diag_rows.append({"diagnostic": "AR(1) coefficient", "series": r["series"], "lag": 1,
                      "statistic": r["phi"], "p_value": r["p_value"],
                      "ci_low": np.nan, "ci_high": np.nan, "n": int(r["n"]),
                      "note": f"Newey-West s.e. {r['newey_west_se']:.4f}"})
    diag_rows.append({"diagnostic": "AR(1) half-life (months)", "series": r["series"], "lag": pd.NA,
                      "statistic": r["half_life_months"], "p_value": np.nan,
                      "ci_low": np.nan, "ci_high": np.nan, "n": int(r["n"]), "note": ""})
for _, r in acf_tbl.iterrows():
    diag_rows.append({"diagnostic": "ACF", "series": "Headline inflation (y/y)",
                      "lag": int(r["lag"]), "statistic": r["acf"], "p_value": np.nan,
                      "ci_low": r["ci_low"], "ci_high": r["ci_high"],
                      "n": int(panel["headline_inflation_yoy"].notna().sum()), "note": ""})
fact_diagnostics = pd.DataFrame(diag_rows)
fact_diagnostics["lag"] = fact_diagnostics["lag"].astype("Int64")

corr_rows = []
for _, r in comov.iterrows():
    corr_rows.append({"block": r["block"], "lag_months": pd.NA, "var1": r["var1"],
                      "var2": r["var2"], "corr": r["corr"], "n": int(r["n"])})
for _, r in cross_fx.iterrows():
    corr_rows.append({"block": "cross-correlation (FX leads if k>0)", "lag_months": int(r["lag_months"]),
                      "var1": "Headline inflation", "var2": "FX depreciation (y/y)",
                      "corr": r["corr"], "n": int(r["n"])})
fact_corr = pd.DataFrame(corr_rows)
fact_corr["lag_months"] = fact_corr["lag_months"].astype("Int64")

print("fact_lookahead:", fact_lookahead.shape)
print("fact_error_distribution:", fact_err.shape)
print("fact_robustness:", fact_robustness.shape)
print("fact_diagnostics:", fact_diagnostics.shape)
print("fact_correlations:", fact_corr.shape)
""")

code("""fact_inflation.to_csv(BI / "fact_inflation_monthly.csv", index=False, encoding="utf-8-sig")
fact_indicators.to_csv(BI / "fact_indicators_monthly.csv", index=False, encoding="utf-8-sig")
fact_coverage.to_csv(BI / "fact_coverage_monthly.csv", index=False, encoding="utf-8-sig")
fact_forecast.to_csv(BI / "fact_forecast_results.csv", index=False, encoding="utf-8-sig")
fact_scoreboard.to_csv(BI / "fact_scoreboard.csv", index=False, encoding="utf-8-sig")
fact_regime.to_csv(BI / "fact_regime_scoreboard.csv", index=False, encoding="utf-8-sig")
fact_lookahead.to_csv(BI / "fact_lookahead.csv", index=False, encoding="utf-8-sig")
fact_err.to_csv(BI / "fact_error_distribution.csv", index=False, encoding="utf-8-sig")
fact_robustness.to_csv(BI / "fact_robustness.csv", index=False, encoding="utf-8-sig")
fact_diagnostics.to_csv(BI / "fact_diagnostics.csv", index=False, encoding="utf-8-sig")
fact_corr.to_csv(BI / "fact_correlations.csv", index=False, encoding="utf-8-sig")
print("written 11 fact tables")
""")

md("""## 3. Data dictionary, manifest and relationships

The guide is only usable if a reviewer can look up what a column means. The dictionary is generated
from the same metadata used to build the tables, so it cannot drift from them silently.
""")

code("""COLUMN_NOTES = {
    "cpi_all_index": "All-items CPI, chain-linked index (2021 = 100).",
    "cpi_food_index": "Food CPI, chain-linked index (2021 = 100).",
    "cpi_nonfood_index": "Non-food CPI, chain-linked index (2021 = 100); 57-month gap left missing.",
    "headline_inflation_yoy": "Headline inflation, percent year-on-year; the prediction target.",
    "headline_inflation_mom": "Headline inflation, percent month-on-month.",
    "food_inflation_yoy": "Food inflation, percent year-on-year.",
    "nonfood_inflation_yoy": "Non-food inflation, percent year-on-year; 57-month gap left missing.",
    "mean_error": "Mean error (y_true - y_hat), percentage points.",
    "date_key": "Integer month key YYYYMM; joins to dim_date.date_key.",
    "regime_key": "Joins to dim_regime.regime_key.",
    "model_key": "Joins to dim_model.model_key.",
    "horizon_key": "Horizon in months; joins to dim_horizon.horizon_key.",
    "indicator_key": "Joins to dim_indicator.indicator_key.",
    "quality_key": "Joins to dim_quality.quality_key.",
    "forecast_key": "Surrogate key for one forecast row.",
    "origin_date_key": "Month the forecast was made; joins to dim_date.date_key.",
    "target_date_key": "Month being forecast; joins to dim_date.date_key.",
    "y_true": "Observed headline inflation at the target month, percent y/y.",
    "y_hat": "Forecast headline inflation, percent y/y.",
    "error": "y_true - y_hat, percentage points.",
    "abs_error": "Absolute error, percentage points.",
    "sq_error": "Squared error.",
    "n_train": "Training pairs used at that origin.",
    "n": "Observations behind the row.",
    "n_forecasts": "Forecasts behind the row.",
    "mae": "Mean absolute error, percentage points.",
    "rmse": "Root mean squared error, percentage points.",
    "bias": "Mean error (y_true - y_hat), percentage points.",
    "p05": "5th percentile of the error distribution.",
    "p25": "25th percentile of the error distribution.",
    "median": "Median error.",
    "p75": "75th percentile of the error distribution.",
    "p95": "95th percentile of the error distribution.",
    "within_1pp": "Share of forecasts within 1 percentage point.",
    "within_2pp": "Share of forecasts within 2 percentage points.",
    "within_3pp": "Share of forecasts within 3 percentage points.",
    "rel_mae_vs_persistence": "MAE divided by persistence MAE at the same horizon.",
    "rel_mae": "MAE divided by persistence MAE in that regime and horizon.",
    "dm_stat": "Diebold-Mariano statistic against persistence.",
    "dm_pvalue": "Two-sided DM p-value; blank for persistence.",
    "mae_real_time": "Persistence MAE using y(t-1), the correct real-time information set.",
    "mae_lookahead": "Persistence MAE using y(t), which was not published at the origin.",
    "ratio_lookahead_to_real_time": "Look-ahead MAE divided by real-time MAE.",
    "error_understated_pct": "Percent by which the look-ahead version understates the real-time error.",
    "check": "Robustness check: later_start_2015, directional_accuracy, error_by_year, scale_free.",
    "metric": "Metric name inside a robustness check.",
    "target_year": "Calendar year of the target month, for the yearly check.",
    "diagnostic": "ADF, KPSS, AR(1) coefficient, AR(1) half-life or ACF.",
    "series": "Series the diagnostic was computed on.",
    "lag": "Lag in months, where applicable.",
    "statistic": "Test statistic, coefficient or autocorrelation.",
    "p_value": "p-value where the diagnostic has one.",
    "ci_low": "Lower 95% band for an autocorrelation.",
    "ci_high": "Upper 95% band for an autocorrelation.",
    "note": "Plain-language conclusion or qualification.",
    "block": "Correlation block: levels, 12-month change or cross-correlation.",
    "var1": "First variable in a pairwise correlation.",
    "var2": "Second variable in a pairwise correlation.",
    "corr": "Pearson correlation.",
    "lag_months": "Positive = FX leads inflation by that many months.",
    "is_present": "1 if the indicator has an observed value in that month, else 0.",
    "date": "Calendar month, ISO date of the first day.",
    "year": "Calendar year.",
    "quarter": "Calendar quarter.",
    "month": "Calendar month number.",
    "month_name": "Full month name.",
    "month_short": "Three-letter month name.",
    "year_month": "YYYY-MM label.",
    "is_evaluation": "1 from 2010M01, the first evaluation origin.",
    "regime": "Descriptive regime label.",
    "model": "Model identifier as used in the notebooks.",
    "family": "Benchmark, Linear, Tree ensemble or Time series.",
    "uses_ml": "1 for the two machine-learning models.",
    "description": "What the row represents.",
    "label": "Display label.",
    "claim_level": "Primary, Secondary or Descriptive.",
    "horizon_months": "Horizon in months.",
    "start_date": "First month of the regime.",
    "end_date": "Last month of the regime.",
    "start_key": "date_key of start_date.",
    "end_key": "date_key of end_date.",
    "regime_order": "Display order.",
    "quality_status": "Short quality label.",
    "meaning": "What the quality label means.",
    "indicator": "Human-readable indicator name.",
    "panel_column": "Source column in the analysis panel.",
    "units": "Measurement units.",
    "definition": "Definition from the panel dictionary.",
    "source": "Official source and compilation note.",
    "coverage_start": "First observed month.",
    "coverage_end": "Last observed month.",
    "n_obs": "Observed months.",
    "n_missing_inside_span": "Missing months inside the observed span.",
    "notes": "Quality caveat.",
    "value": "Numeric value: an observation in fact_indicators_monthly, a metric value in fact_robustness.",
}

GROUPS = {
    "dim_date": ("one row per calendar month, 1998M01-2026M12", "date_key",
                 "Calendar dimension."),
    "dim_regime": ("one row per descriptive inflation regime", "regime_key",
                   "Regime labels used by notebooks 06 and 07."),
    "dim_model": ("one row per benchmark or candidate model", "model_key",
                  "Model metadata and the machine-learning flag."),
    "dim_horizon": ("one row per forecast horizon", "horizon_key",
                    "Horizon and the claim level the evidence supports."),
    "dim_indicator": ("one row per analysis-panel series", "indicator_key",
                      "Indicator catalogue with source, coverage and quality."),
    "dim_quality": ("one row per data-quality status", "quality_key",
                    "Lookup for indicator quality."),
    "fact_inflation_monthly": ("one row per month", "date_key",
                               "CPI and inflation measures, with gaps left missing."),
    "fact_indicators_monthly": ("one row per month and indicator", "date_key + indicator_key",
                                "Long-format economic indicators."),
    "fact_coverage_monthly": ("one row per month and indicator", "date_key + indicator_key",
                              "Observed/missing flag for the coverage page."),
    "fact_forecast_results": ("one row per forecast", "forecast_key",
                              "Every forecast with origin and target keys."),
    "fact_scoreboard": ("one row per horizon and model", "horizon_key + model_key",
                        "Audited accuracy summary."),
    "fact_regime_scoreboard": ("one row per regime, horizon and model", "regime_key + horizon_key + model_key",
                               "Accuracy relative to persistence by regime."),
    "fact_lookahead": ("one row per horizon", "horizon_key",
                       "Real-time versus look-ahead persistence error."),
    "fact_error_distribution": ("one row per horizon and model", "horizon_key + model_key",
                                "Error quantiles and interval coverage."),
    "fact_robustness": ("one row per check, horizon, model and metric",
                        "check + horizon_key + model_key + target_year + metric",
                        "The four pre-declared robustness checks, long format."),
    "fact_diagnostics": ("one row per diagnostic, series and lag", "diagnostic + series + lag",
                         "Stationarity, persistence and autocorrelation evidence."),
    "fact_correlations": ("one row per pair or lag", "block + var1 + var2 + lag_months",
                          "Descriptive comovement; not causal."),
}

dictionary_rows = []
for table, (grain, pk, description) in GROUPS.items():
    df = pd.read_csv(BI / f"{table}.csv", encoding="utf-8-sig")
    for col in df.columns:
        dictionary_rows.append({
            "table": table, "column": col, "dtype": str(df[col].dtype),
            "description": COLUMN_NOTES.get(col, ""),
        })
data_dictionary = pd.DataFrame(dictionary_rows)
data_dictionary.to_csv(BI / "data_dictionary.csv", index=False, encoding="utf-8-sig")

manifest = pd.DataFrame([
    {"table": t, "grain": GROUPS[t][0], "rows": len(pd.read_csv(BI / f"{t}.csv", encoding="utf-8-sig")),
     "columns": len(pd.read_csv(BI / f"{t}.csv", encoding="utf-8-sig").columns),
     "primary_key": GROUPS[t][1], "description": GROUPS[t][2]}
    for t in GROUPS
])
manifest.to_csv(BI / "manifest.csv", index=False, encoding="utf-8-sig")

relationships = pd.DataFrame([
    ("fact_inflation_monthly", "date_key", "dim_date", "date_key", "many-to-one"),
    ("fact_indicators_monthly", "date_key", "dim_date", "date_key", "many-to-one"),
    ("fact_indicators_monthly", "indicator_key", "dim_indicator", "indicator_key", "many-to-one"),
    ("fact_coverage_monthly", "date_key", "dim_date", "date_key", "many-to-one"),
    ("fact_coverage_monthly", "indicator_key", "dim_indicator", "indicator_key", "many-to-one"),
    ("fact_forecast_results", "origin_date_key", "dim_date", "date_key", "many-to-one (inactive)"),
    ("fact_forecast_results", "target_date_key", "dim_date", "date_key", "many-to-one (active)"),
    ("fact_forecast_results", "model_key", "dim_model", "model_key", "many-to-one"),
    ("fact_forecast_results", "horizon_key", "dim_horizon", "horizon_key", "many-to-one"),
    ("fact_scoreboard", "model_key", "dim_model", "model_key", "many-to-one"),
    ("fact_scoreboard", "horizon_key", "dim_horizon", "horizon_key", "many-to-one"),
    ("fact_regime_scoreboard", "regime_key", "dim_regime", "regime_key", "many-to-one"),
    ("fact_regime_scoreboard", "model_key", "dim_model", "model_key", "many-to-one"),
    ("fact_regime_scoreboard", "horizon_key", "dim_horizon", "horizon_key", "many-to-one"),
    ("fact_error_distribution", "model_key", "dim_model", "model_key", "many-to-one"),
    ("fact_error_distribution", "horizon_key", "dim_horizon", "horizon_key", "many-to-one"),
    ("fact_robustness", "model_key", "dim_model", "model_key", "many-to-one"),
    ("fact_robustness", "horizon_key", "dim_horizon", "horizon_key", "many-to-one"),
    ("dim_indicator", "quality_key", "dim_quality", "quality_key", "many-to-one"),
    ("dim_date", "regime_key", "dim_regime", "regime_key", "many-to-one"),
], columns=["from_table", "from_column", "to_table", "to_column", "cardinality"])
relationships.to_csv(BI / "relationships.csv", index=False, encoding="utf-8-sig")

print("data_dictionary.csv:", len(data_dictionary), "column descriptions")
print("manifest.csv:", len(manifest), "tables")
print("relationships.csv:", len(relationships), "relationships")
print()
print(manifest.to_string(index=False))
""")

md("""## 4. Validation

Every key is checked against its dimension, every row count against the source file, and the
scoreboard is recomputed from `fact_forecast_results` with separate code. The notebook fails rather
than writes a schema that does not reconcile.
""")

code("""checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "verdict": "PASS" if ok else "FAIL", "detail": detail})
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


# --- dimensions ------------------------------------------------------------
for table, key in [("dim_date", "date_key"), ("dim_model", "model_key"),
                   ("dim_horizon", "horizon_key"), ("dim_indicator", "indicator_key"),
                   ("dim_regime", "regime_key"), ("dim_quality", "quality_key")]:
    df = pd.read_csv(BI / f"{table}.csv", encoding="utf-8-sig")
    check(f"{table} key unique", df[key].is_unique, f"{len(df)} rows")

dim_date_bi = pd.read_csv(BI / "dim_date.csv", encoding="utf-8-sig")
check("dim_date row count", len(dim_date_bi) == 348, f"{len(dim_date_bi)}")
check("dim_date key format", bool(((dim_date_bi.date_key // 100 == dim_date_bi.year)
                                  & (dim_date_bi.date_key % 100 == dim_date_bi.month)).all()))
check("dim_date continuous", len(dim_date_bi) == len(months), f"{len(months)} expected")

# --- foreign keys ----------------------------------------------------------
dim_keys = {
    "date_key": set(dim_date_bi.date_key),
    "model_key": set(pd.read_csv(BI / "dim_model.csv", encoding="utf-8-sig").model_key),
    "horizon_key": set(pd.read_csv(BI / "dim_horizon.csv", encoding="utf-8-sig").horizon_key),
    "indicator_key": set(pd.read_csv(BI / "dim_indicator.csv", encoding="utf-8-sig").indicator_key),
    "regime_key": set(pd.read_csv(BI / "dim_regime.csv", encoding="utf-8-sig").regime_key),
}

fk_map = [
    ("fact_inflation_monthly", "date_key"),
    ("fact_indicators_monthly", "date_key"),
    ("fact_indicators_monthly", "indicator_key"),
    ("fact_coverage_monthly", "date_key"),
    ("fact_coverage_monthly", "indicator_key"),
    ("fact_forecast_results", "origin_date_key"),
    ("fact_forecast_results", "target_date_key"),
    ("fact_forecast_results", "model_key"),
    ("fact_forecast_results", "horizon_key"),
    ("fact_scoreboard", "model_key"),
    ("fact_scoreboard", "horizon_key"),
    ("fact_regime_scoreboard", "regime_key"),
    ("fact_regime_scoreboard", "model_key"),
    ("fact_regime_scoreboard", "horizon_key"),
    ("fact_error_distribution", "model_key"),
    ("fact_error_distribution", "horizon_key"),
    ("fact_robustness", "model_key"),
    ("fact_robustness", "horizon_key"),
    ("fact_lookahead", "horizon_key"),
]
for table, col in fk_map:
    df = pd.read_csv(BI / f"{table}.csv", encoding="utf-8-sig")
    ref = dim_keys["date_key"] if col.endswith("date_key") else dim_keys[col]
    missing = set(df[col].dropna().unique()) - ref
    check(f"{table}.{col} -> dimension", not missing, f"{len(missing)} orphan keys")
    check(f"{table}.{col} not null", not df[col].isna().any(), f"{int(df[col].isna().sum())} nulls")

# --- source reconciliation -------------------------------------------------
check("fact_inflation_monthly rows", len(fact_inflation) == len(panel),
      f"{len(fact_inflation)} vs {len(panel)}")
n_nonfood_missing = int(fact_inflation.nonfood_inflation_yoy.isna().sum())
n_nonfood_gap = int(panel.loc[pd.Period("1999-01", "M"):pd.Period("2026-10", "M"),
                              "nonfood_inflation_yoy"].isna().sum())
check("non-food missing overall (12 pre-1999 + 57-month gap)",
      n_nonfood_missing == 69, f"{n_nonfood_missing} missing")
check("non-food 57-month gap preserved", n_nonfood_gap == 57,
      f"{n_nonfood_gap} missing inside coverage")

panel_values = panel[infl_cols].reset_index(drop=True)
bi_values = fact_inflation.drop(columns=["date_key"])
diff = (panel_values.fillna(-999) - bi_values.fillna(-999)).abs().max().max()
check("inflation values identical to panel", diff == 0, f"max diff {diff:.2e}")

expected_ind = int(panel[non_cpi].notna().sum().sum())
check("indicator fact row count", len(fact_indicators) == expected_ind,
      f"{len(fact_indicators)} vs {expected_ind}")

cov = fact_coverage.groupby("indicator_key")["is_present"].sum()
di = pd.read_csv(BI / "dim_indicator.csv", encoding="utf-8-sig").set_index("indicator_key")
cov_ok = all(int(cov[int(k)]) == int(di.loc[k, "n_obs"]) for k in di.index)
check("coverage matches dim_indicator n_obs", cov_ok)

check("forecast rows", len(fact_forecast) == 7290, f"{len(fact_forecast)}")
check("forecast_key unique", fact_forecast.forecast_key.is_unique)

recomputed = (fact_forecast.groupby(["horizon_key", "model_key"])
              .agg(n=("y_hat", "size"), mae=("abs_error", "mean"),
                   rmse=("sq_error", lambda s: np.sqrt(s.mean())))
              .reset_index())
merged = fact_scoreboard.merge(recomputed, on=["horizon_key", "model_key"],
                               suffixes=("_csv", "_rec"))
check("scoreboard rows", len(fact_scoreboard) == 37, f"{len(fact_scoreboard)}")
check("scoreboard n recomputed", bool((merged.n_forecasts == merged.n).all()))
check("scoreboard MAE recomputed", bool(np.allclose(merged.mae_csv, merged.mae_rec, atol=1e-12)))
check("scoreboard RMSE recomputed", bool(np.allclose(merged.rmse_csv, merged.rmse_rec, atol=1e-12)))
persist = fact_scoreboard[fact_scoreboard.model_key == 1]["rel_mae_vs_persistence"]
check("persistence relMAE = 1", bool(np.allclose(persist, 1.0)))

n_regime_cells = int(regime_board.melt(id_vars=["horizon", "period"], var_name="model",
                                       value_name="rel_mae").dropna(subset=["rel_mae"]).shape[0])
check("regime scoreboard cells", n_regime_cells == len(fact_regime),
      f"{len(fact_regime)} rows, {n_regime_cells} expected")
n_candidate_forecasts = int(((log.model.isin(
    ["ridge", "base_drift", "elasticnet", "hist_gb", "random_forest"]))
    & (log.horizon != 12)).sum() + ((log.model.isin(
        ["ridge", "elasticnet", "hist_gb", "random_forest"])) & (log.horizon == 12)).sum())
check("regime cell n matches log", n_candidate_forecasts == int(fact_regime.n_forecasts.sum()),
      f"{int(fact_regime.n_forecasts.sum())} forecast rows behind the regime cells")

check("lookahead rows", len(fact_lookahead) == 4)
la1 = fact_lookahead[fact_lookahead.horizon_key == 1].iloc[0]
la1_expected = (1 - la1["mae_lookahead"] / la1["mae_real_time"]) * 100
check("lookahead understatement h=1 recomputed",
      abs(float(la1.error_understated_pct) - la1_expected) < 1e-9,
      f"{float(la1.error_understated_pct):.3f}% vs {la1_expected:.3f}%")
check("lookahead understatement h=1 is 45.5%",
      abs(float(la1.error_understated_pct) - 45.5) < 0.05,
      f"{float(la1.error_understated_pct):.3f}%")

check("error distribution rows", len(fact_err) == 15)
check("robustness metrics", len(fact_robustness) > 0, f"{len(fact_robustness)} rows")
check("diag includes ADF and KPSS", {"ADF", "KPSS"}.issubset(set(fact_diagnostics.diagnostic)))
check("correlation blocks", fact_corr.block.nunique() >= 3, f"{fact_corr.block.nunique()} blocks")

# --- documentation completeness -------------------------------------------
dd = pd.read_csv(BI / "data_dictionary.csv", encoding="utf-8-sig")
files = {p.stem for p in BI.glob("*.csv")} - {"data_dictionary", "manifest", "relationships", "_validation"}
documented = set(dd.table.unique())
check("every BI table documented", files == documented, f"{len(files)} tables, {len(documented)} documented")
check("every column documented", bool((dd.description.fillna("") != "").all()),
      f"{int((dd.description.fillna('') == '').sum())} undocumented columns")

validation = pd.DataFrame(checks)
validation.to_csv(BI / "_validation.csv", index=False, encoding="utf-8-sig")
failed = int((validation.verdict == "FAIL").sum())
print()
print(f"{len(validation) - failed} passed, {failed} failed")
assert failed == 0, "BI validation failed"
""")

md("""## 5. Output manifest

The tables are ready to load into Power BI with the relationships in `relationships.csv`. The build
order, DAX measures and page specifications are in `Documentation/PowerBI_Implementation_Guide.md`.
""")

code("""print("BI deliverables")
print()
man = pd.read_csv(BI / "manifest.csv", encoding="utf-8-sig")
for _, r in man.iterrows():
    print(f"  {r['table']:<28} {r['rows']:>6} rows  {r['columns']:>3} cols  {r['grain']}")
print()
total = len(pd.read_csv(BI / "fact_forecast_results.csv", encoding="utf-8-sig"))
print("forecast rows available to the dashboard:", total)
print("validation:", (BI / "_validation.csv").relative_to(ROOT))
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/08_bi_star_schema.ipynb")
print("written", len(cells), "cells")
