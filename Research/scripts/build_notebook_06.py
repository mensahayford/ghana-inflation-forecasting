"""Build Notebooks/06_results_and_diagnostics.ipynb using nbformat.

Turns the forecast log into evidence: accuracy by period, figures, and the
look-ahead exhibit that motivates the whole publication-lag design.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 06 - Results, Diagnostics and What the Evidence Supports

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Depends on:** `forecast_log.csv`, `forecast_scoreboard.csv` from notebook 05

## Purpose

Notebook 05 produced the numbers. This notebook asks what they mean:

1. Where, if anywhere, does a model beat persistence?
2. Does the answer survive when the sample is split by inflation regime?
3. How much of the apparent accuracy in naive backtests is an artefact of using unpublished data?
4. Which horizons can honestly be claimed?

Nothing is re-estimated here. Every figure comes from the stored forecast log.
""")

code("""from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"
FIGDIR = ROOT / "Documentation" / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

HORIZONS = [1, 3, 6, 12]

log = pd.read_csv(PROCESSED / "forecast_log.csv", encoding="utf-8-sig")
board = pd.read_csv(PROCESSED / "forecast_scoreboard.csv", encoding="utf-8-sig")
for c in ["origin", "target_month"]:
    log[c] = pd.PeriodIndex(log[c], freq="M")
log["target_year"] = log["target_month"].dt.year

print("Project folder:", ROOT.name)
print("forecast_log:", log.shape, "| models:", log.model.nunique())
print("models:", sorted(log.model.unique()))
""")

md("""## 1. The scoreboard in one view

Relative MAE against persistence. **Below 1.0 is better than "inflation stays where it was last
published"**; above 1.0 is worse.
""")

code("""rel = board.pivot_table(index="model", columns="horizon", values="relMAE_vs_persistence")
rel = rel.reindex(sorted(rel.index))
print("relative MAE vs persistence (lower is better)")
print(rel.round(3).to_string())
print()
print("Absolute MAE (percentage points)")
print(board.pivot_table(index="model", columns="horizon", values="MAE").round(3).to_string())
print()
print("Diebold-Mariano p-value against persistence (below 0.05 = a real difference)")
print(board.pivot_table(index="model", columns="horizon", values="DM_pvalue").round(3).to_string())
""")

md("""The pattern is consistent and it is not flattering:

* At **h=1** only `ridge` beats persistence, by about 5%, and the DM test cannot distinguish that
  from zero.
* At **h=3** and **h=6** the best performers are `base_drift` and `drift_only`, which are arithmetic
  restatements of persistence rather than models that add information.
* At **h=12** nothing improves on persistence by any measurable margin: the best entry, `drift_only`,
  is persistence restated and lands 0.002 pp ahead.
* The two tree ensembles and ARIMA are **worse** than persistence at every horizon where they exist.

That last point is the headline the project has to live with: the machine-learning leg of the title
does not currently add forecasting value on this dataset.
""")

md("""## 2. Does the answer depend on the inflation regime?

Ghana's inflation moves through four distinct periods inside the evaluation window: the relatively
calm 2010s, the pandemic, the 2022-2023 crisis when inflation reached 54.1%, and the 2024-2026
disinflation from about 23% to about 5%. An average over the whole window can hide a model that
works in calm months and destroys itself in a crisis, or the reverse.

Periods are assigned by **target month** - the month whose outcome is being forecast.
""")

code("""periods = [
    ("2010-2019 calm", "2010-01", "2019-12"),
    ("2020-2021 pandemic", "2020-01", "2021-12"),
    ("2022-2023 crisis", "2022-01", "2023-12"),
    ("2024-2026 disinflation", "2024-01", "2026-12"),
]


def period_of(p):
    for name, start, end in periods:
        if pd.Period(start, "M") <= p <= pd.Period(end, "M"):
            return name
    return "other"


log["period"] = log["target_month"].map(period_of)

keep = ["persistence", "ridge", "base_drift", "elasticnet", "hist_gb", "random_forest"]
piv = (log[log.model.isin(keep)]
       .groupby(["horizon", "period", "model"])["abs_error"].mean()
       .unstack("model"))

rows = []
for h in HORIZONS:
    p = piv.loc[h]
    p = p.div(p["persistence"], axis=0)
    p["horizon"] = h
    rows.append(p.reset_index())

byper = pd.concat(rows, ignore_index=True)
byper = byper[["horizon", "period"] + [c for c in keep if c != "persistence"]]
print("MAE relative to persistence, by inflation regime")
print(byper.round(3).to_string(index=False))
print()
n_by = log.groupby(["horizon", "period"]).size().unstack()
print("forecasts per regime (all models):")
print(n_by.fillna(0).astype(int).to_string())
byper.to_csv(PROCESSED / "scoreboard_by_regime.csv", index=False, encoding="utf-8-sig")
""")

md("""Read this table carefully - it is the most interesting result in the project.

* In the **calm 2010-2019 period, every candidate model is worse than persistence**: ridge 1.02 at
  h=1, `base_drift` 1.75, `hist_gb` 1.56. When inflation drifts slowly, nothing beats carrying the
  last published rate forward.
* In the **2022-2023 crisis and the 2024-2026 disinflation the same models win**: ridge 0.95 then
  0.80 at h=1, `base_drift` 0.72 then 0.69. That is a 20-35% improvement over persistence.
* The two effects cancel, which is exactly why the pooled scoreboard shows no detectable skill.

So the models are not uniformly useless - they are **unstable**. They add value when inflation is
moving in response to visible drivers, and they destroy value when it is drifting. A pooled average
hides that, and a thesis that reported only the average would miss the more defensible finding: the
relationship exists, it is regime-dependent, and with 334 monthly observations there is no way to
know whether the 2024-2026 gain will survive the next turning point.

Note also that 2024-2026 is **one episode of 34 months** - 34 forecasts per horizon, 136 in total
for a single model - not a repeated experiment. Treating it as validation would be the same error as
judging a fund by its best year.
""")

md("""## 3. Figures""")

code("""fig, ax = plt.subplots(figsize=(9.5, 4.8))
models = [("ridge", "#1f77b4"), ("elasticnet", "#2ca02c"), ("base_drift", "#ff7f0e"),
          ("hist_gb", "#d62728"), ("random_forest", "#9467bd")]
x = np.arange(len(HORIZONS))
w = 0.16
for i, (m, c) in enumerate(models):
    vals = []
    for h in HORIZONS:
        v = rel.loc[m, h] if (m in rel.index and h in rel.columns) else np.nan
        vals.append((1 - v) * 100 if pd.notna(v) else np.nan)
    ax.bar(x + (i - 2) * w, vals, w, label=m.replace("_", " "), color=c)

ax.axhline(0, color="black", lw=1.3)
ax.annotate("persistence", xy=(len(HORIZONS) - 0.45, 0), xytext=(0, 4),
            textcoords="offset points", ha="right", fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels([f"{h} month{'s' if h > 1 else ''}" for h in HORIZONS])
ax.set_ylabel("improvement in MAE over persistence (%)")
ax.set_title("Percentage improvement over persistence (above zero = better)")
ax.legend(fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.10), frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(FIGDIR / "fig_skill_by_horizon.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_skill_by_horizon.png").relative_to(ROOT))
""")

code("""fig, axes = plt.subplots(2, 1, figsize=(11, 7.5), sharex=True)

for ax, h in zip(axes, [1, 3]):
    d = log[(log.horizon == h) & (log.target_month >= pd.Period("2018-01", "M"))]
    act = d[d.model == "persistence"].sort_values("target_month")
    ax.plot(act["target_month"].dt.to_timestamp(), act.y_true, color="black", lw=1.8, label="actual")

    for m, c in [("persistence", "#999999"), ("ridge", "#1f77b4")]:
        g = d[d.model == m].sort_values("target_month")
        ax.plot(g["target_month"].dt.to_timestamp(), g.y_hat, color=c, lw=1.3, ls="--",
                label=m.replace("_", " "))

    mae_r = d[d.model == "ridge"].abs_error.mean()
    mae_p = d[d.model == "persistence"].abs_error.mean()
    ax.set_title(f"{h}-month-ahead: actual vs forecast (2018 onwards)   "
                 f"MAE ridge {mae_r:.2f} vs persistence {mae_p:.2f}")
    ax.set_ylabel("headline inflation, % y/y")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

axes[-1].set_xlabel("target month")
fig.tight_layout()
fig.savefig(FIGDIR / "fig_forecast_vs_actual.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_forecast_vs_actual.png").relative_to(ROOT))
""")

code("""keep = ["ridge", "elasticnet", "base_drift", "hist_gb", "random_forest"]
regime_rel = (log[log.horizon.isin([1, 3])]
              .groupby(["horizon", "period", "model"])["abs_error"].mean()
              .unstack("model"))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
order = [p for p, _, _ in periods]

for ax, h in zip(axes, [1, 3]):
    d = regime_rel.loc[h]
    d = d[keep].div(d["persistence"], axis=0).reindex([o for o in order if o in d.index])
    x = np.arange(len(d))
    w = 0.16
    for i, m in enumerate(keep):
        ax.bar(x + (i - 2) * w, d[m].to_numpy(), w, label=m.replace("_", " "))
    ax.axhline(1.0, color="black", lw=1.2, ls="--")
    ax.set_xticks(x)
    ax.set_xticklabels([s.replace(" ", "\\n", 1) for s in d.index], fontsize=8)
    ax.set_title(f"{h}-month horizon")
    ax.grid(axis="y", alpha=0.3)

axes[0].set_ylabel("MAE relative to persistence")
axes[0].legend(fontsize=8, ncol=2)
fig.suptitle("Error by inflation regime, relative to persistence (dashed line = persistence)")
fig.tight_layout()
fig.savefig(FIGDIR / "fig_error_by_regime.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_error_by_regime.png").relative_to(ROOT))
""")

md("""## 4. The look-ahead exhibit

This is the methodological point that justifies the whole lag register, and it is worth showing
explicitly because it is easy to get wrong and it flatters results enormously.

Take the persistence benchmark and score it twice over the same evaluation window:

* using `y(t-1)` - the newest rate actually published at the origin;
* using `y(t)` - the rate for the origin month itself, which GSS releases during the following month.

The difference is not small, and it is not constant across horizons. This table is the reason the
project computes its own benchmarks instead of quoting one.
""")

code("""panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")
y = panel["headline_inflation_yoy"]

rows = []
for h in HORIZONS:
    for t in sorted(log.loc[(log.horizon == h) & (log.model == "persistence"), "origin"]):
        s = t + h
        truth = y.get(s, np.nan)
        if not np.isfinite(truth):
            continue
        rows.append({"horizon": h, "origin": t,
                     "published_at_origin": y.get(t - 1, np.nan),
                     "unpublished_at_origin": y.get(t, np.nan),
                     "truth": truth})
leak = pd.DataFrame(rows)
leak["mae_real_time"] = (leak.truth - leak.published_at_origin).abs()
leak["mae_lookahead"] = (leak.truth - leak.unpublished_at_origin).abs()

tbl = leak.groupby("horizon")[["mae_real_time", "mae_lookahead"]].mean()
tbl["inflation_of_error"] = tbl.mae_lookahead / tbl.mae_real_time
print("Persistence benchmark, same window, two information sets")
print(tbl.round(3).to_string())
print()
print("Using the unpublished rate understates the error most severely at the shortest horizon,")
print("where forecasts are usually claimed to be most accurate.")
tbl.to_csv(PROCESSED / "lookahead_benchmark_comparison.csv", encoding="utf-8-sig")
""")

md("""## 5. What the evidence supports

**Horizon by horizon, on this dataset:**

| Horizon | Finding | Claim |
|---|---|---|
| 1 month | Ridge beats persistence by ~5% on MAE; DM p = 0.35 | **No detectable skill.** Report as parity, not improvement |
| 3 months | Best model is `base_drift`, which is persistence restated | **No skill over persistence** |
| 6 months | Same, and error is roughly double the 3-month error | **No skill; persistence only** |
| 12 months | Every model is at or worse than persistence | **Not forecastable with this data** |

**What is defensible in a thesis**

1. A reproducible 1-3 month inflation *projection* with a stated error band of roughly 1.5-3
   percentage points, delivered by a transparent benchmark rather than by machine learning.
2. A **regime-dependent** result: the same models lose to persistence by up to 75% in calm periods
   and beat it by 20-35% during the 2022-2026 crisis and disinflation. The pooled average cancels,
   which is why the headline finding is "no detectable skill" while the regime table shows a real
   and interpretable effect.
3. The negative result about complexity: with 334 monthly observations, three regime breaks and a
   near-unit-root target, gradient boosting and random forests add nothing and degrade accuracy by
   30-65%. That is a reportable finding about data size and model capacity.
4. The methodological finding: how much apparent accuracy comes from using data that was not yet
   published. It is measurable, large (45.5% at one month), and easy for a careful examiner to check.

**What is not defensible**

* Claiming a 12-month forecast.
* Claiming that ML outperforms benchmarks.
* Presenting a 5% MAE gain with a p-value of 0.35 as an improvement.
""")

code("""summary = board.pivot_table(index="model", columns="horizon", values="MAE").round(3)
print("Final scoreboard (MAE, percentage points)")
print(summary.to_string())
print()
print("Persistence, the benchmark that must be beaten:")
print(board[board.model == "persistence"][["horizon", "MAE", "RMSE"]]
      .to_string(index=False, float_format=lambda v: f"{v:7.3f}"))
print()
sig = board[(board.relMAE_vs_persistence < 1) & (board.DM_pvalue < 0.05)]
print("models with a statistically significant gain over persistence:", len(sig))
print()
print("Files written this notebook:")
for f in ["scoreboard_by_regime.csv", "lookahead_benchmark_comparison.csv"]:
    print(" ", (PROCESSED / f).relative_to(ROOT))
for f in ["fig_skill_by_horizon.png", "fig_forecast_vs_actual.png", "fig_error_by_regime.png"]:
    print(" ", (FIGDIR / f).relative_to(ROOT))
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/06_results_and_diagnostics.ipynb")
print("written", len(cells), "cells")
