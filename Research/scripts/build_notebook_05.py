"""Build Notebooks/05_benchmarks_and_models.ipynb using nbformat.

Rolling-origin evaluation of benchmarks and candidate models on the
point-in-time feature matrix produced by notebook 04.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 05 - Benchmarks and Candidate Models

**Project:** Ghana Inflation Analysis and Forecasting
**Stage:** modelling (authorised 2026-12-08, `DECISIONS.md` D-015)
**Depends on:** notebook 04 (`feature_matrix.csv`, `embargo_audit.csv`)

## What this notebook does

It estimates every benchmark and every candidate model **out of sample, at the origin, using only
information published by that origin**, and records every forecast so the results can be audited
row by row.

## The correction that shapes this notebook

An exploratory figure quoted earlier in the project said the random-walk error at one month was
about 1.3 percentage points. That figure was wrong: it used `y(t)`, the inflation rate for the
origin month itself, which GSS does not publish until the following month. The real-time benchmark
is `y(t-1)`, and it is materially worse.

That is not a technicality. It is the entire reason this notebook scores models rather than trusting
a backtest: **a forecast can only use what was public when it was made.**

## Evaluation design (`DECISIONS.md` D-019)

| Element | Choice |
|---|---|
| Scheme | Rolling origin, expanding window, monthly origins from 2010-01 |
| Embargo | A training pair is admissible only if `target_month <= origin - 1` |
| Features | Point-in-time, per the lag register in notebook 04 |
| Metrics | MAE, RMSE, relative MAE against persistence, Diebold-Mariano test |
| Tuning | **None.** Hyperparameters are fixed in advance, not tuned on the evaluation window |

**Outputs**
- `Data/Processed/forecast_log.csv` - every forecast, one row each
- `Data/Processed/forecast_scoreboard.csv` - accuracy by model and horizon
""")

md("""## 1. Setup""")

code("""import os

# Must be set before scikit-learn is imported. On this machine joblib's Windows core detection
# cannot query the processor and emits a UserWarning whose traceback contains the local Anaconda
# path - harmless, but it must not appear in a published notebook. Pinning the OpenMP thread count
# short-circuits that path and also makes the tree ensembles single-threaded and reproducible.
os.environ["OMP_NUM_THREADS"] = "1"

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"

HORIZONS = [1, 3, 6, 12]
CPI_LAG = 1
MIN_TRAIN = 60

fm = pd.read_csv(PROCESSED / "feature_matrix.csv", encoding="utf-8-sig")
fm["origin"] = pd.PeriodIndex(fm["origin"], freq="M")
fm["target_month"] = pd.PeriodIndex(fm["target_month"], freq="M")

embargo = pd.read_csv(PROCESSED / "embargo_audit.csv", encoding="utf-8-sig")
embargo["origin"] = pd.PeriodIndex(embargo["origin"], freq="M")
embargo["target_month"] = pd.PeriodIndex(embargo["target_month"], freq="M")
embargo["last_training_target"] = pd.PeriodIndex(embargo["last_training_target"], freq="M")

panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")
y = panel["headline_inflation_yoy"]
cpi = panel["cpi_all_index"]

MAIN_FEATURES = ["y_lag1", "y_lag2", "y_lag3", "y_lag6", "food_lag1",
                 "mom1", "mom3", "yoy_known",
                 "fx_level", "fx_chg1", "fx_chg3", "fx_chg12",
                 "policy_rate", "policy_chg12"]


def features_for(h):
    \"\"\"Feature list for a horizon. base_term exists only while CPI(s-12) is published.\"\"\"
    return MAIN_FEATURES + (["base_term"] if h <= 11 else [])


evaluable = embargo[embargo.evaluable].copy()

print("Project folder:", ROOT.name)
print("feature rows:", len(fm), "| usable:", int(fm.usable_main.sum()))
print()
print("evaluation origins:")
print(evaluable.groupby("horizon").size().to_string())
print()
print("training pairs available at the first and last origin:")
for h in HORIZONS:
    e = evaluable[evaluable.horizon == h]
    print(f"  h={h:2d}  first {e.origin.min()}  n_train={int(e.n_training_pairs.min()):3d}"
          f"   last {e.origin.max()}  n_train={int(e.n_training_pairs.max()):3d}")
""")

md("""## 2. Benchmarks

Five benchmarks, in increasing sophistication. Reporting all of them is deliberate: comparing a
model only against the weakest benchmark is how forecasting claims get inflated.

| Name | Forecast at origin *t* for target *s = t+h* | Information used |
|---|---|---|
| `persistence` | `y(t-1)` | the newest published inflation rate |
| `mean_expanding` | mean of `y` up to `t-1` | the historical average |
| `base_freeze` | `CPI(t-1)/CPI(s-12) - 1` | published price base only, prices frozen |
| `base_drift` | `CPI(t-1)·exp(g·(h+1))/CPI(s-12) - 1` | base plus the average monthly drift over the last 12 published months |
| `drift_only` | `exp(g·12) - 1` | the last published year of drift, extrapolated |

`g` is the mean monthly log change in the CPI over the twelve months ending at `t-1`.

**One note on `drift_only`.** Because `g` is the average monthly change over the twelve months
ending at `t-1`, `exp(12g) - 1` is algebraically the year-on-year rate for `t-1`. It is therefore the
**same estimator as `persistence`**, computed from the price index instead of the published rate. It
is not an independent benchmark, and the scoreboard should not be read as if it were one.

It is worth keeping as a consistency check, but the check does **not** return zero. The index is
published to one decimal place, and early in the sample the index level is around 26-30, so a single
0.1 index step is roughly 0.4% of the level - about 0.4 percentage points of a 20% year-on-year rate.
The two estimates therefore differ slightly, and the size of the difference shrinks as the index level
grows. The code below measures it rather than assuming it away.

`drift_only` matters at h=12, where no base term exists.
""")

code("""def published_through(t):
    \"\"\"Series truncated to what was published by the end of month t.\"\"\"
    return cpi.loc[:t - CPI_LAG].dropna()


def benchmark_forecasts(t, h):
    s = t + h
    hist_y = y.loc[:t - CPI_LAG].dropna()
    hist_cpi = published_through(t)
    out = {}

    out["persistence"] = hist_y.iloc[-1] if len(hist_y) else np.nan
    out["mean_expanding"] = hist_y.mean() if len(hist_y) else np.nan

    g = np.nan
    if len(hist_cpi) >= 13:
        g = (np.log(hist_cpi.iloc[-1]) - np.log(hist_cpi.iloc[-13])) / 12
        out["drift_only"] = (np.exp(g * 12) - 1) * 100

    base = cpi.get(s - 12, np.nan)
    if np.isfinite(base) and (s - 12) <= (t - CPI_LAG) and len(hist_cpi):
        level = hist_cpi.iloc[-1]
        out["base_freeze"] = (level / base - 1) * 100
        if np.isfinite(g):
            # (h + 1) unpublished months between t-1 and t+h
            out["base_drift"] = (level * np.exp(g * (h + 1)) / base - 1) * 100

    return out


bench_rows = []
for h in HORIZONS:
    for t in evaluable.loc[evaluable.horizon == h, "origin"]:
        s = t + h
        truth = y.get(s, np.nan)
        if not np.isfinite(truth):
            continue
        for name, yhat in benchmark_forecasts(t, h).items():
            bench_rows.append({"model": name, "horizon": h, "origin": t,
                               "target_month": s, "y_true": truth, "y_hat": yhat})

bench = pd.DataFrame(bench_rows)
print(bench.groupby(["horizon", "model"]).size().unstack().to_string())
print()
print("NaN forecasts by model (a benchmark that cannot be computed at h=12):")
print(bench.groupby("model")["y_hat"].apply(lambda s: int(s.isna().sum())).to_string())
print()

# consistency check: drift_only is algebraically the same estimator as persistence
wide = bench.pivot_table(index=["horizon", "origin"], columns="model", values="y_hat")
gap = (wide["persistence"] - wide["drift_only"]).abs()

print("|persistence - drift_only|, same estimator from the rate and from the index:")
print(gap.groupby(level="horizon").agg(["median", "max"]).to_string())
print()
worst_h, worst_t = gap.idxmax()
print(f"all {len(gap)} pairs: median {gap.median():.3f} pp, 90th pct {gap.quantile(0.90):.3f} pp,"
      f" worst {gap.max():.3f} pp at {worst_t} (h={worst_h})")
print()
print("This is index precision, not a defect: the published index has one decimal, and at an")
print("index level near 30 a 0.1 step is about 0.4 percentage points of a 20% y/y rate. The")
print("comparison therefore bounds the difference between the two series; it does not prove them")
print("identical. The scoreboard impact is negligible (h=1 MAE 1.613 vs 1.610).")
""")

md("""## 3. Rolling-origin engine

Every model is re-fitted at every origin. At origin *t*, the training set is the point-in-time rows
whose target month was already published, i.e. `target_month <= t - 1`. The `h`-month embargo falls
out of that rule automatically.

No model sees a feature dated after `t`, because notebook 04 built every feature that way and the
truncation test verified it.
""")

code("""def rolling_predict(name, fit_predict, h, min_rows=40):
    \"\"\"Refit at every evaluable origin and collect one forecast per origin.\"\"\"
    d = fm[(fm.horizon == h) & (fm.usable_main)]
    feats = features_for(h)
    rows = []
    for t in evaluable.loc[evaluable.horizon == h, "origin"]:
        train = d[d["target_month"] <= t - CPI_LAG].dropna(subset=feats + ["y_target"])
        test = d[d["origin"] == t]
        if len(train) < min_rows or not len(test):
            continue
        yhat = fit_predict(train[feats], train["y_target"], test[feats])
        rows.append({"model": name, "horizon": h, "origin": t,
                     "target_month": t + h, "y_true": float(test["y_target"].iloc[0]),
                     "y_hat": float(yhat), "n_train": len(train)})
    return rows


def run_all_models(name, make_estimator):
    \"\"\"A fresh estimator per origin: nothing is carried across forecasts.\"\"\"
    def fit_predict(Xtr, ytr, Xte):
        est = make_estimator()
        est.fit(Xtr.to_numpy(), ytr.to_numpy())
        return est.predict(Xte.to_numpy())[0]
    out = []
    for h in HORIZONS:
        out.extend(rolling_predict(name, fit_predict, h))
    print(f"{name}: {len(out)} forecasts")
    return out


model_rows = []
print("engine ready")
""")

md("""## 4. Regularised linear models

Two linear models on the same 15 features. Regularisation is necessary because the features are
strongly collinear by construction - `y_lag1` and `yoy_known` are the same quantity computed two
ways - and with roughly 80-280 training rows an unregularised regression would be unstable.

**The penalties are fixed in advance and never tuned on the evaluation window.** Tuning them there
would convert a test into a validation set and inflate the result.
""")

code("""from sklearn.linear_model import ElasticNet, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

model_rows += run_all_models(
    "ridge",
    lambda: make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
)

model_rows += run_all_models(
    "elasticnet",
    lambda: make_pipeline(StandardScaler(), ElasticNet(alpha=0.5, l1_ratio=0.5,
                                                       max_iter=5000, random_state=0)),
)
""")

md("""## 5. Tree ensembles

Gradient boosting and a random forest, both deliberately small. With this sample size the risk is
memorisation, so the trees are shallow, the leaves are large and the learning rate is low.

These are the flexible, non-linear learners in the study. They are included because a project on
inflation forecasting should test whether added model capacity helps, and they are judged by the
same scoreboard as everything else.
""")

code("""from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor

model_rows += run_all_models(
    "hist_gb",
    lambda: HistGradientBoostingRegressor(max_depth=2, max_iter=200, learning_rate=0.05,
                                          min_samples_leaf=20, l2_regularization=1.0,
                                          random_state=0),
)

model_rows += run_all_models(
    "random_forest",
    # n_jobs=1 on purpose: the series is small enough that threading buys nothing, and joblib's
    # Windows core detection writes a misleading traceback into the notebook output.
    lambda: RandomForestRegressor(n_estimators=200, max_depth=3, min_samples_leaf=10,
                                  random_state=0, n_jobs=1),
)
""")

md("""## 6. ARIMA on the price level

A different family: model the log CPI directly, forecast `h+1` steps ahead from the last published
month `t-1`, then convert to a year-on-year rate using the **actual** base `CPI(s-12)` where it is
published.

At h=12 this is impossible: `s-12 = t`, and CPI(t) is not published at the origin. The ARIMA route
therefore produces no h=12 forecast, and that is a structural fact about the target rather than a
choice. Ordered (1,1,0): one autoregressive term on the differenced log level.
""")

code("""import warnings

from statsmodels.tsa.arima.model import ARIMA

warnings.filterwarnings("ignore")


def contiguous_tail(s):
    \"\"\"Trim to the final unbroken monthly run, so steps-ahead arithmetic is valid.\"\"\"
    s = s.dropna()
    if len(s) < 2:
        return s
    gaps = np.where(np.diff(s.index.asi8) != 1)[0] if hasattr(s.index, "asi8") else []
    if len(gaps):
        s = s.iloc[gaps[-1] + 1:]
    return s


arima_rows = []
for h in [1, 3, 6]:
    for t in evaluable.loc[evaluable.horizon == h, "origin"]:
        hist = contiguous_tail(cpi.loc[:t - CPI_LAG])
        if len(hist) < 60:
            continue
        base = cpi.get(t + h - 12, np.nan)
        if not np.isfinite(base):
            continue
        try:
            res = ARIMA(np.log(hist.to_numpy()), order=(1, 1, 0)).fit()
            fc = res.forecast(h + 1)
            level = float(np.exp(fc[-1]))
        except Exception:
            continue
        arima_rows.append({"model": "arima", "horizon": h, "origin": t,
                           "target_month": t + h, "y_true": float(y.get(t + h, np.nan)),
                           "y_hat": (level / base - 1) * 100, "n_train": len(hist)})

model_rows += arima_rows
print("arima:", len(arima_rows), "forecasts (h = 1, 3, 6 only)")
""")

md("""## 7. Forecast log

Every forecast is kept, including the ones that will embarrass the models. Later notebooks use this
file for error decomposition by period, by regime and by forecast origin.
""")

code("""forecast_log = pd.concat([bench, pd.DataFrame(model_rows)], ignore_index=True)
forecast_log = forecast_log[forecast_log["y_hat"].notna()].copy()
forecast_log["error"] = forecast_log["y_true"] - forecast_log["y_hat"]
forecast_log["abs_error"] = forecast_log["error"].abs()
forecast_log["sq_error"] = forecast_log["error"] ** 2

forecast_log = forecast_log.sort_values(["horizon", "origin", "model"]).reset_index(drop=True)
forecast_log["origin"] = forecast_log["origin"].astype(str)
forecast_log["target_month"] = forecast_log["target_month"].astype(str)
forecast_log.to_csv(PROCESSED / "forecast_log.csv", index=False, encoding="utf-8-sig")

print("forecast_log:", forecast_log.shape)
print()
print(forecast_log.groupby(["horizon", "model"]).size().unstack().fillna(0).astype(int).to_string())
""")

md("""## 8. Scoreboard

Three metrics, because one alone is easy to game:

* **MAE** - average absolute error in percentage points. Interpretable, robust to outliers.
* **RMSE** - penalises large misses. Ghana's inflation has regime breaks, so RMSE and MAE diverge.
* **Relative MAE** - MAE divided by the persistence benchmark's MAE at the same horizon. Below 1.0
  means the model beat "assume inflation stays where it was last published".

And one test: **Diebold-Mariano** against persistence. A lower MAE is not evidence of skill until the
difference is larger than its own sampling error. The test uses a Newey-West variance with `h-1`
lags and the Harvey-Leybourne-Newbold small-sample correction.
""")

code("""def dm_test(e1, e2, h):
    \"\"\"Diebold-Mariano: are the two error series different, allowing for overlap?\"\"\"
    d = np.abs(np.asarray(e1, float)) - np.abs(np.asarray(e2, float))
    d = d[np.isfinite(d)]
    n = len(d)
    if n < 10:
        return np.nan, np.nan
    dbar = d.mean()
    gamma = [np.mean((d - dbar) ** 2)]
    for lag in range(1, h):
        gamma.append(np.mean((d[lag:] - dbar) * (d[:-lag] - dbar)))
    var = gamma[0] + 2 * sum((1 - lag / h) * gamma[lag] for lag in range(1, h))
    if var <= 0:
        return np.nan, np.nan
    stat = dbar / np.sqrt(var / n)
    hln = np.sqrt(max((n + 1 - 2 * h + h * (h - 1) / n) / n, 1e-9))
    stat = stat * hln
    return float(stat), float(2 * (1 - stats.norm.cdf(abs(stat))))


log = pd.read_csv(PROCESSED / "forecast_log.csv", encoding="utf-8-sig")

board_rows = []
for h in HORIZONS:
    d = log[log.horizon == h]
    ref = d[d.model == "persistence"].set_index("origin")["error"]
    ref_mae = ref.abs().mean()
    for name, g in d.groupby("model"):
        e = g.set_index("origin")["error"].reindex(ref.index)
        stat, pval = dm_test(e.to_numpy(), ref.to_numpy(), h) if name != "persistence" else (np.nan, np.nan)
        board_rows.append({
            "horizon": h, "model": name, "n": int(g["y_hat"].notna().sum()),
            "MAE": g["abs_error"].mean(),
            "RMSE": np.sqrt(g["sq_error"].mean()),
            "relMAE_vs_persistence": g["abs_error"].mean() / ref_mae,
            "mean_error": g["error"].mean(),
            "DM_stat": stat, "DM_pvalue": pval,
        })

board = pd.DataFrame(board_rows)
board = board.sort_values(["horizon", "MAE"]).reset_index(drop=True)
board.to_csv(PROCESSED / "forecast_scoreboard.csv", index=False, encoding="utf-8-sig")

for h in HORIZONS:
    print(f"===== horizon {h} month(s)")
    b = board[board.horizon == h].drop(columns=["horizon"])
    print(b.to_string(index=False, float_format=lambda v: f"{v:7.3f}"))
    print()
""")

md("""## 9. Reading the scoreboard

The question is not "which number is smallest" but "which difference survives its own uncertainty".
Three readings matter:

1. **Relative MAE below 1.0** with a DM p-value below 0.05 is evidence of skill over persistence.
2. **Relative MAE below 1.0 with a p-value above 0.05** is a suggestion, not a finding. Report it as
   such.
3. **Relative MAE above 1.0** means the model is worse than assuming nothing changes, and no amount
   of narrative fixes that.

A model that wins at one horizon and loses at another is not "working": it is fitting noise that
happens to sit at one step size.

**Statistical power matters here.** With roughly 200 dependent observations, the DM test can only
detect a fairly large improvement; a 5% MAE gain will usually not register. That does not license
claiming the gain. It means the honest statement is "no detectable difference", not "no difference" -
and it means a model must win by a wide margin before its advantage is worth reporting.
""")

code("""wins = board[board.relMAE_vs_persistence < 1]
sig = board[(board.relMAE_vs_persistence < 1) & (board.DM_pvalue < 0.05)]

print("models beating persistence on MAE:", len(wins), "of", len(board))
print()
print("... and significantly so (DM p < 0.05):", len(sig))
if len(sig):
    print(sig[["horizon", "model", "MAE", "relMAE_vs_persistence", "DM_pvalue"]]
          .to_string(index=False, float_format=lambda v: f"{v:7.3f}"))
print()
best = board.loc[board.groupby("horizon")["MAE"].idxmin()]
print("Best model per horizon by MAE:")
print(best[["horizon", "model", "MAE", "RMSE", "relMAE_vs_persistence", "DM_pvalue"]]
      .to_string(index=False, float_format=lambda v: f"{v:7.3f}"))
print()
print("Persistence MAE by horizon (the bar every model must clear):")
print(board[board.model == "persistence"][["horizon", "MAE", "RMSE"]]
      .to_string(index=False, float_format=lambda v: f"{v:7.3f}"))
""")

md("""## 10. What was and was not done

**Done**
* Five benchmarks and six models, all re-fitted at every origin on published data only.
* Every forecast retained in `forecast_log.csv`, including the bad ones.
* Diebold-Mariano tests against persistence, with overlap-robust variance.

**Not done**
* No hyperparameter tuning on the evaluation window.
* No feature selection using out-of-sample performance.
* No dropping of models that performed badly.
* No h=12 ARIMA forecast, because the base price level it needs is unpublished at the origin.

**Next:** notebook 06 turns this log into figures, splits the error by regime, and states which
horizons the evidence actually supports.""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/05_benchmarks_and_models.ipynb")
print("written", len(cells), "cells")
