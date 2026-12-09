"""Build Notebooks/07_descriptive_and_robustness.ipynb using nbformat.

Adds the descriptive evidence and the four pre-declared robustness checks
(DECISIONS.md D-024) without touching the headline evaluation design.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 07 - Descriptive Analysis and Robustness Checks

**Project:** Ghana Inflation Analysis and Forecasting
**Depends on:** `ghana_monthly_analysis_panel.csv`, `forecast_log.csv`, `forecast_scoreboard.csv`

## Purpose

The modelling notebooks answer "does any model beat persistence?". This notebook supplies the
evidence the modelling notebooks do not: what the inflation series actually looks like, whether it
is stationary, how persistent it is, how it moves with the exchange rate and the policy rate, how
large forecast errors are in practice, and whether the headline conclusion survives four checks that
were specified in advance (`DECISIONS.md` D-024).

Nothing here changes the headline scoreboard. The robustness checks are reported whatever they show,
and they are never used to select a better-looking specification.
""")

code("""from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.tsa.stattools import acf, adfuller, kpss

warnings.filterwarnings("ignore")

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 40)
pd.set_option("display.max_rows", 200)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"
FIGDIR = ROOT / "Documentation" / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

HORIZONS = [1, 3, 6, 12]

panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")

log = pd.read_csv(PROCESSED / "forecast_log.csv", encoding="utf-8-sig")
for c in ["origin", "target_month"]:
    log[c] = pd.PeriodIndex(log[c], freq="M")
log["target_year"] = log["target_month"].dt.year

board = pd.read_csv(PROCESSED / "forecast_scoreboard.csv", encoding="utf-8-sig")

y = panel["headline_inflation_yoy"]

print("Project folder:", ROOT.name)
print("panel:", panel.shape, "| forecast log:", log.shape)
print("headline coverage:", y.dropna().index.min(), "to", y.dropna().index.max(),
      "|", int(y.notna().sum()), "observations")
""")

md("""## 1. What the series looks like

Summary statistics for every series the project actually uses. Coverage is reported next to each
row because the panel is not rectangular: non-food inflation has a 57-month hole, the 91-day bill and
M2 have a 14-month gap, and the policy rate only starts in November 2002.
""")

code("""series = {
    "Headline inflation (y/y)": "headline_inflation_yoy",
    "Food inflation (y/y)": "food_inflation_yoy",
    "Non-food inflation (y/y)": "nonfood_inflation_yoy",
    "PPI inflation (y/y)": "ppi_inflation_yoy",
    "Exchange-rate depreciation (y/y)": "fx_depreciation_yoy",
    "Policy rate": "policy_rate",
    "91-day Treasury bill": "tbill_91d",
    "M2 growth (y/y)": "m2_growth_yoy",
}

rows = []
for label, col in series.items():
    s = panel[col].dropna()
    rows.append({
        "series": label,
        "n": len(s),
        "start": str(s.index.min()) if len(s) else "-",
        "end": str(s.index.max()) if len(s) else "-",
        "mean": s.mean(),
        "sd": s.std(),
        "min": s.min(),
        "p25": s.quantile(0.25),
        "median": s.median(),
        "p75": s.quantile(0.75),
        "max": s.max(),
    })

desc = pd.DataFrame(rows)
desc.to_csv(PROCESSED / "descriptive_statistics.csv", index=False, encoding="utf-8-sig")
print(desc.round(2).to_string(index=False))
print()
print("missing months inside each column's own coverage:")
for label, col in series.items():
    s = panel[col]
    span = pd.period_range(s.first_valid_index(), s.last_valid_index(), freq="M")
    print(f"  {label:<34} {int(s.reindex(span).isna().sum()):3d} of {len(span)}")
""")

md("""The headline series runs from 0.4% to 63.0%, with a second peak of 54.1% in the 2022-2023 crisis,
so the mean is not a useful description of a typical month. The non-food column has 57 missing months
in the middle of the sample, which is why it is displayed with a break and never interpolated.

### Inflation by period

The evaluation window is split into the same four regimes used in notebook 06, plus the pre-2010
period that the models never see.
""")

code("""periods = [
    ("1999-2009 pre-evaluation", "1999-01", "2009-12"),
    ("2010-2019 calm", "2010-01", "2019-12"),
    ("2020-2021 pandemic", "2020-01", "2021-12"),
    ("2022-2023 crisis", "2022-01", "2023-12"),
    ("2024-2026 disinflation", "2024-01", "2026-12"),
]


def period_of(p):
    for name, start, end in periods:
        if pd.Period(start, "M") <= p <= pd.Period(end, "M"):
            return name
    return "outside"


yperiod = pd.DataFrame({"y": y})
yperperiod = yperiod.assign(period=yperiod.index.map(period_of))
regime_stats = (yperperiod.dropna()
                .groupby("period")["y"]
                .agg(n="size", mean="mean", median="median", sd="std", min="min", max="max")
                .reindex([p for p, _, _ in periods]))
print("headline inflation by period (percent, y/y)")
print(regime_stats.round(2).to_string())
regime_stats.to_csv(PROCESSED / "inflation_by_period.csv", encoding="utf-8-sig")
""")

code("""fig, ax = plt.subplots(figsize=(11.5, 5.0))
t = panel.index.to_timestamp()

ax.plot(t, panel["headline_inflation_yoy"], color="black", lw=1.9, label="headline")
ax.plot(t, panel["food_inflation_yoy"], color="#2ca02c", lw=1.1, alpha=0.85, label="food")
ax.plot(t, panel["nonfood_inflation_yoy"], color="#1f77b4", lw=1.1, alpha=0.85,
        label="non-food (gap 2021-2025)")

shading = [("2010-01", "2019-12", "#efefef"), ("2020-01", "2021-12", "#fde0c5"),
           ("2022-01", "2023-12", "#f7c6c7"), ("2024-01", "2026-12", "#d9ead3")]
for start, end, colour in shading:
    ax.axvspan(pd.Period(start, "M").to_timestamp(), pd.Period(end, "M").to_timestamp(),
               color=colour, zorder=0)

peak = y.idxmax()
ax.annotate(f"peak {y.max():.1f}% ({peak})",
            xy=(peak.to_timestamp(), y.max()), xytext=(-90, 6),
            textcoords="offset points", fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.8))
last = y.dropna().index.max()
ax.annotate(f"{y.loc[last]:.1f}% ({last})",
            xy=(last.to_timestamp(), y.loc[last]), xytext=(-70, 26),
            textcoords="offset points", fontsize=9,
            arrowprops=dict(arrowstyle="->", lw=0.8))

ax.axhline(0, color="black", lw=0.8)
ax.set_ylabel("percent, year-on-year")
ax.set_title("Ghana inflation, 1998M01-2026M10 (shaded: evaluation regimes)")
ax.legend(loc="upper left", fontsize=9, frameon=False)
ax.grid(alpha=0.25)
fig.tight_layout()
fig.savefig(FIGDIR / "fig_inflation_history.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_inflation_history.png").relative_to(ROOT))
""")

md("""## 2. Is inflation stationary, and how persistent is it?

Two questions that determine what a model can legitimately do:

* **Stationarity.** If the level is a unit-root process, a regression in levels is spurious and the
  random walk is the right benchmark. ADF and KPSS are reported together because they have opposite
  null hypotheses: ADF failing to reject is weak evidence of a unit root, while KPSS rejecting is
  stronger evidence against stationarity.
* **Persistence.** How much of this month's rate carries into next month. A near-unit-root series
  with a slow-moving policy rate is exactly the case where flexible models overfit and persistence
  wins.

The tests are run only on series with continuous coverage. Non-food inflation is excluded because a
57-month hole makes both tests meaningless.
""")

code("""cpi = panel["cpi_all_index"]
tests = []


def stationarity(label, s):
    s = s.dropna()
    adf_stat, adf_p, _, _, adf_crit, _ = adfuller(s.to_numpy(), regression="c", autolag="AIC")
    kpss_stat, kpss_p, _, kpss_crit = kpss(s.to_numpy(), regression="c", nlags="auto")
    tests.append({
        "series": label, "n": len(s),
        "adf_stat": adf_stat, "adf_p": adf_p,
        "adf_5pct_crit": adf_crit["5%"],
        "adf_conclusion": "reject unit root" if adf_p < 0.05 else "cannot reject unit root",
        "kpss_stat": kpss_stat, "kpss_p": kpss_p,
        "kpss_5pct_crit": kpss_crit["5%"],
        "kpss_conclusion": "reject stationarity" if kpss_p < 0.05 else "cannot reject stationarity",
    })


stationarity("Headline inflation (y/y)", panel["headline_inflation_yoy"])
stationarity("Food inflation (y/y)", panel["food_inflation_yoy"])
stationarity("PPI inflation (y/y)", panel["ppi_inflation_yoy"])
stationarity("log CPI", np.log(cpi))
stationarity("Monthly log CPI change", np.log(cpi).diff())
stationarity("Monthly log FX change", np.log(panel["fx_usdghs_avg"]).diff())
stationarity("Policy rate", panel["policy_rate"])

stat_tbl = pd.DataFrame(tests)
stat_tbl.to_csv(PROCESSED / "stationarity_tests.csv", index=False, encoding="utf-8-sig")
print(stat_tbl.round(3).to_string(index=False))
""")

md("""**Reading the table.** The inflation rate is genuinely ambiguous: ADF cannot reject a unit root
(p = 0.057) and KPSS cannot reject stationarity (p = 0.10), so neither test finds evidence against
its own null. The price *level* is not ambiguous: for log CPI, ADF cannot reject a unit root and KPSS
rejects stationarity, while the monthly log change is stationary by both tests. The exchange rate
behaves the same way. The policy rate is stationary by both tests.

That is the technical justification for modelling the year-on-year rate rather than the price level,
and for benchmarking against a random walk: the level has no reliable mean to return to, and the rate
mean-reverts too slowly for a short sample to pin down.
""")

code("""# AR(1) with Newey-West standard errors, computed directly so the notebook does not depend on
# statsmodels.api (whose top-level import is broken under this Anaconda scipy build).
dy = y.dropna()
lagged = dy.shift(1)

X = np.column_stack([np.ones(len(dy) - 1), lagged.dropna().to_numpy()])
Y = dy.iloc[1:].to_numpy()
beta = np.linalg.lstsq(X, Y, rcond=None)[0]
resid = Y - X @ beta
n_ar = len(Y)
xtx_inv = np.linalg.inv(X.T @ X)

L = 12
meat = np.zeros((2, 2))
for l in range(0, L + 1):
    w = 1.0 if l == 0 else 1.0 - l / (L + 1)
    if l == 0:
        contrib = (X * resid[:, None]).T @ (X * resid[:, None])
    else:
        contrib = ((X[l:] * (resid[l:] * resid[:-l])[:, None]).T @ X[:-l])
        contrib = contrib + contrib.T
    meat += w * contrib

cov = xtx_inv @ meat @ xtx_inv
phi = float(beta[1])
se = float(np.sqrt(cov[1, 1]))
tstat = phi / se
pval = float(2 * (1 - stats.norm.cdf(abs(tstat))))
halflife = float(np.log(0.5) / np.log(phi)) if 0 < phi < 1 else np.nan

print(f"AR(1) on headline inflation: phi = {phi:.4f}  (Newey-West s.e. {se:.4f}, "
      f"t = {tstat:.2f}, p = {pval:.3f})")
print(f"implied half-life of a shock: {halflife:.1f} months")
print(f"observations: {n_ar}")

ar1_tbl = pd.DataFrame([{
    "series": "Headline inflation (y/y)", "phi": phi, "newey_west_se": se,
    "t_stat": tstat, "p_value": pval, "half_life_months": halflife, "n": n_ar,
}])
ar1_tbl.to_csv(PROCESSED / "persistence_ar1.csv", index=False, encoding="utf-8-sig")
print()
print("saved persistence_ar1.csv")

nlags = 24
ac_vals, ac_ci = acf(dy.to_numpy(), nlags=nlags, alpha=0.05)
acf_tbl = pd.DataFrame({
    "lag": np.arange(len(ac_vals)),
    "acf": ac_vals,
    "ci_low": ac_ci[:, 0],
    "ci_high": ac_ci[:, 1],
})
acf_tbl.to_csv(PROCESSED / "acf_inflation.csv", index=False, encoding="utf-8-sig")
print()
print(acf_tbl.head(13).round(3).to_string(index=False))
""")

code("""fig, ax = plt.subplots(figsize=(9.0, 4.2))
ax.bar(acf_tbl["lag"], acf_tbl["acf"], color="#1f77b4", width=0.7)
ax.axhline(0, color="black", lw=0.8)
ax.vlines(acf_tbl["lag"], 0, acf_tbl["ci_high"], color="#999999", lw=1, ls=":")
ax.vlines(acf_tbl["lag"], 0, acf_tbl["ci_low"], color="#999999", lw=1, ls=":")
ax.set_xlabel("lag (months)")
ax.set_ylabel("autocorrelation")
ax.set_title("Autocorrelation of headline inflation (dotted: 95% band)")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(FIGDIR / "fig_acf_inflation.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_acf_inflation.png").relative_to(ROOT))
""")

md("""The autocorrelation decays slowly and stays positive well beyond a year (0.11 at lag 12), and the
AR(1) coefficient is 0.983 with a half-life of about 41 months. The 95% band is wide because 333
overlapping observations do not pin down a near-unit-root process precisely, but the qualitative
message is exactly the one the models produce: the last published rate carries most of the
information, and a flexible model has little independent variation to exploit.
""")

md("""## 3. How inflation moves with the exchange rate and the policy rate

This section is **descriptive**. It reports pairwise correlations with the number of overlapping
observations, in levels and in twelve-month changes, and a simple cross-correlation of inflation with
exchange-rate depreciation.

**No causal claim is made.** Exchange-rate pass-through, monetary-policy reaction and common shocks
all generate correlation here, and this design cannot separate them. The correlation tables are
evidence that the indicators carry information about inflation, not evidence about the direction of
causation.
""")

code("""comov = pd.DataFrame({
    "Headline inflation": panel["headline_inflation_yoy"],
    "Food inflation": panel["food_inflation_yoy"],
    "FX depreciation (y/y)": panel["fx_depreciation_yoy"],
    "Policy rate": panel["policy_rate"],
    "91-day bill": panel["tbill_91d"],
    "M2 growth (y/y)": panel["m2_growth_yoy"],
    "PPI inflation (y/y)": panel["ppi_inflation_yoy"],
})

level_corr = comov.corr(min_periods=36)
print("Pairwise correlations, levels (pairwise-complete, min 36 overlapping months)")
print(level_corr.round(3).to_string())
print()
change_corr = comov.diff(12).corr(min_periods=36)
print("Pairwise correlations, 12-month changes")
print(change_corr.round(3).to_string())

rows = []
for block, mat in [("levels", level_corr), ("12-month change", change_corr)]:
    for i, a in enumerate(mat.index):
        for b in mat.columns[i + 1:]:
            pair = comov[[a, b]].dropna() if block == "levels" else comov[[a, b]].diff(12).dropna()
            rows.append({"block": block, "var1": a, "var2": b,
                         "corr": mat.loc[a, b], "n": len(pair)})
pairs = pd.DataFrame(rows)
pairs.to_csv(PROCESSED / "comovement_correlations.csv", index=False, encoding="utf-8-sig")
print()
print("saved comovement_correlations.csv:", len(pairs), "pairwise correlations")
""")

code("""lags = range(-6, 7)
xc_rows = []
for k in lags:
    pair = pd.DataFrame({
        "y": comov["Headline inflation"],
        # positive k compares inflation today with FX depreciation k months earlier
        "fx": comov["FX depreciation (y/y)"].shift(k),
    }).dropna()
    r = pair["y"].corr(pair["fx"]) if len(pair) >= 36 else np.nan
    xc_rows.append({"lag_months": k, "corr": r, "n": len(pair)})
xc = pd.DataFrame(xc_rows)
xc.to_csv(PROCESSED / "cross_correlation_fx.csv", index=False, encoding="utf-8-sig")
print("corr(headline(t), FX depreciation(t - k)); positive k means FX leads inflation")
print(xc.round(3).to_string(index=False))
""")

code("""fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))

ax = axes[0]
colors = {"1999-2009 pre-evaluation": "#999999", "2010-2019 calm": "#bbbbbb",
          "2020-2021 pandemic": "#ff7f0e", "2022-2023 crisis": "#d62728",
          "2024-2026 disinflation": "#2ca02c"}
reg = comov.index.map(period_of)
for name in [p for p, _, _ in periods]:
    m = (reg == name) & comov["FX depreciation (y/y)"].notna() & comov["Headline inflation"].notna()
    ax.scatter(comov.loc[m, "FX depreciation (y/y)"], comov.loc[m, "Headline inflation"],
               s=18, alpha=0.75, color=colors[name], label=name)
ax.set_xlabel("exchange-rate depreciation, % y/y")
ax.set_ylabel("headline inflation, % y/y")
ax.set_title(f"Levels: r = {level_corr.loc['Headline inflation', 'FX depreciation (y/y)']:.2f}")
ax.grid(alpha=0.25)
ax.legend(fontsize=7, frameon=False, loc="upper left")

ax = axes[1]
ax.bar(xc["lag_months"], xc["corr"], color="#1f77b4", width=0.75)
ax.axhline(0, color="black", lw=0.8)
ax.set_xlabel("lag k, months (positive: FX leads inflation)")
ax.set_ylabel("correlation")
ax.set_title("Cross-correlation: headline inflation vs FX depreciation")
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(FIGDIR / "fig_comovement.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_comovement.png").relative_to(ROOT))
""")

md("""The level correlation with the exchange rate is strong and positive (r = 0.72), and it remains
strong in twelve-month changes (r = 0.68), so it is not merely a shared trend. The policy rate and the
91-day bill correlate with inflation at about the same strength (0.71 and 0.73 in levels), and PPI
inflation at 0.66. M2 growth is a different story: 0.23 in levels and 0.04 in changes, effectively no
linear association, which is why money supply is not used as a forecasting feature.

The cross-correlation is highest when exchange-rate depreciation leads inflation by about three
months (0.80), and falls to 0.25 when inflation leads depreciation by six months. That timing is
consistent with pass-through from the exchange rate to prices, but it is also consistent with
producers anticipating a depreciation that has already been signalled by fiscal or external
pressure. This descriptive design cannot separate the two.

The policy-rate correlations are the more cautionary ones for forecasting: a central bank that raises
rates in response to inflation generates a positive correlation without the policy rate being an
exogenous predictor. Using it as a feature is reasonable; interpreting its coefficient as a causal
effect would not be.

### What this does not show

* It does not show that depreciation causes inflation in Ghana, or by how much.
* It does not show that the policy rate is exogenous; if anything the opposite.
* It does not justify a structural model, an impulse response, or a pass-through estimate. No such
  claim is made anywhere in the project.
""")

md("""## 4. How large are the forecast errors, and what does an interval look like?

Average error is not enough for a user of the forecast. The tables below give the distribution of
absolute errors for the persistence benchmark and for the best candidate at each horizon, plus the
share of forecasts that land within 1, 2 and 3 percentage points.
""")

code("""best = {1: "ridge", 3: "base_drift", 6: "base_drift", 12: "drift_only"}
keep_models = sorted({"persistence", *best.values()})

err_rows = []
for h in HORIZONS:
    for m in keep_models:
        g = log[(log.horizon == h) & (log.model == m)]["error"]
        if not len(g):
            continue
        err_rows.append({
            "horizon": h, "model": m, "n": len(g),
            "MAE": g.abs().mean(),
            "RMSE": np.sqrt((g ** 2).mean()),
            "bias": g.mean(),
            "p05": g.quantile(0.05), "p25": g.quantile(0.25),
            "median": g.median(),
            "p75": g.quantile(0.75), "p95": g.quantile(0.95),
            "within_1pp": (g.abs() <= 1).mean(),
            "within_2pp": (g.abs() <= 2).mean(),
            "within_3pp": (g.abs() <= 3).mean(),
        })

err_tbl = pd.DataFrame(err_rows)
err_tbl.to_csv(PROCESSED / "error_distribution.csv", index=False, encoding="utf-8-sig")
print(err_tbl.round(3).to_string(index=False))
""")

code("""fig, ax = plt.subplots(figsize=(9.5, 4.4))
x = np.arange(len(HORIZONS))

# one box per horizon for the best available model, to show how the error spreads as h grows
data = [log[(log.horizon == h) & (log.model == best[h])]["error"].dropna().to_numpy()
        for h in HORIZONS]
bp = ax.boxplot(data, positions=x, widths=0.45, showfliers=False, patch_artist=True,
                medianprops=dict(color="black"))
for patch in bp["boxes"]:
    patch.set_facecolor("#9ecae1")
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels([f"{h} month{'s' if h > 1 else ''}\\n{best[h]}" for h in HORIZONS])
ax.set_ylabel("forecast error, percentage points")
ax.set_title("Distribution of forecast errors for the best available model at each horizon")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(FIGDIR / "fig_error_distribution.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_error_distribution.png").relative_to(ROOT))
""")

md("""The errors are wide and they grow with the horizon. For the model shown at each horizon, the
central 90% error band spans about 7 percentage points at one month, about 24 at six months and
about 42 at twelve. The share of forecasts within one percentage point falls from 56% at h=1 to 24%
at h=6 and 16% at h=12. Bias is small throughout (well under one percentage point on average).

Any published forecast should carry that band explicitly rather than a point estimate alone, and the
twelve-month "forecast" should be read as a scenario, not a prediction.
""")

md("""## 5. Robustness checks (specified in advance, `DECISIONS.md` D-024)

Four checks, declared before they were run:

1. **Later evaluation start.** Does the conclusion depend on the 2010-2019 calm period?
2. **Directional accuracy.** Do the models at least get the direction of change right?
3. **Error stability by year.** Is the average hiding a model that works only in one episode?
4. **Scale-free error.** Does the ranking survive a metric that does not depend on the units?

None of these changes the headline scoreboard.
""")

md("""### 5.1 Later evaluation start: 2015M01

The design is rolling-origin with an expanding window whose training pairs start at the first
admissible month (2003). A forecast made at origin *t* therefore does not depend on when the
evaluation window starts, so this check is an exact subset of the stored forecast log - not a
re-estimation that could drift from the headline numbers.
""")

code("""def dm_test(e1, e2, h):
    \"\"\"Two-sided Diebold-Mariano with Newey-West variance and the HLN correction.\"\"\"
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


late_from = pd.Period("2015-01", "M")
models_late = ["persistence", "drift_only", "base_drift", "ridge", "elasticnet"]

late_rows = []
for h in HORIZONS:
    d = log[(log.horizon == h) & (log.origin >= late_from)]
    ref = d[d.model == "persistence"].set_index("origin")["error"]
    ref_mae = ref.abs().mean()
    full = board[board.horizon == h].set_index("model")["MAE"]
    for m in models_late:
        g = d[d.model == m].set_index("origin")["error"].reindex(ref.index)
        if g.notna().sum() == 0:
            continue
        stat, pval = dm_test(g.to_numpy(), ref.to_numpy(), h) if m != "persistence" else (np.nan, np.nan)
        late_rows.append({
            "horizon": h, "model": m, "n": int(g.notna().sum()),
            "MAE_2015on": g.abs().mean(),
            "relMAE_2015on": g.abs().mean() / ref_mae,
            "DM_pvalue_2015on": pval,
            "MAE_full": float(full.get(m, np.nan)),
            "relMAE_full": float(full.get(m, np.nan) / full.get("persistence", np.nan)),
        })

late = pd.DataFrame(late_rows)
late.to_csv(PROCESSED / "robustness_later_start.csv", index=False, encoding="utf-8-sig")
print(late.round(3).to_string(index=False))
""")

md("""The later start changes the picture for the drift benchmark, and it would be dishonest not to say
so. `base_drift` improves on persistence by 17% at h=1 (DM p = 0.02) and by about the same at h=3
(p = 0.055, just outside the conventional threshold). The two flexible linear models do not: ridge is
6% better at h=1 but with p = 0.32, while elasticnet is 5% worse at h=1 and at parity at h=6
(0.98, p = 0.79).

This does not overturn the full-sample result - over the whole window `base_drift` is 1.001 at h=1
and 0.970 at h=3 - but it is a real qualification. The post-2015 window is dominated by the 2022-2023
crisis and the disinflation that followed, the one period in which a drift term has something to
extrapolate. It is evidence of regime dependence, not of general skill, and it belongs to a benchmark
that restates persistence plus a trend, not to a machine-learning model.

### 5.2 Directional accuracy

A forecast can have a good MAE while being directionally uninformative, and vice versa. Direction is
measured against the newest rate published at the origin, `y(t-1)`: did the model correctly sign
`y(t+h) - y(t-1)`? Months where either the forecast or the outcome is exactly unchanged are counted
as ties and excluded from the hit rate.

This metric structurally penalises persistence, which always predicts zero change. It is reported
because a user of a forecast cares about direction, not because it replaces MAE.
""")

code("""anchor = log["origin"].map(lambda p: y.get(p - 1, np.nan))
log["anchor"] = anchor
log["actual_change"] = log["y_true"] - log["anchor"]
log["forecast_change"] = log["y_hat"] - log["anchor"]

direc_rows = []
for h in HORIZONS:
    for m, g in log[log.horizon == h].groupby("model"):
        g = g[np.isfinite(g["actual_change"]) & np.isfinite(g["forecast_change"])]
        up = (g["actual_change"] > 0) & (g["forecast_change"] > 0)
        down = (g["actual_change"] < 0) & (g["forecast_change"] < 0)
        ties = (g["actual_change"] == 0) | (g["forecast_change"] == 0)
        decided = len(g) - int(ties.sum())
        direc_rows.append({
            "horizon": h, "model": m, "n": len(g),
            "decided": decided,
            "hit_rate": (int(up.sum()) + int(down.sum())) / decided if decided else np.nan,
            "ties": int(ties.sum()),
        })

direc = pd.DataFrame(direc_rows)
direc.to_csv(PROCESSED / "robustness_directional_accuracy.csv", index=False, encoding="utf-8-sig")
piv = direc.pivot(index="model", columns="horizon", values="hit_rate").reindex(
    ["persistence", "drift_only", "base_drift", "mean_expanding", "ridge", "elasticnet",
     "hist_gb", "random_forest", "arima"])
print("share of decided months where the direction of change was correct")
print(piv.round(3).to_string())
print()
print("decided months per model at h=1:")
print(direc[direc.horizon == 1].set_index("model")[["n", "decided", "ties"]].to_string())
""")

md("""Direction is not a coin flip for every model, but the pattern follows the same divide. The drift
benchmark gets the direction of change right on about two thirds of decided months at every horizon
(0.66 at h=1, 0.65 at h=3, 0.64 at h=6). Ridge reaches 0.63 at h=1 and 0.60 at h=3; elasticnet 0.61
and 0.65. The trees are at or below chance (0.49 for gradient boosting, 0.49 for the random forest at
h=1, and worse at longer horizons), and ARIMA sits at 0.57.

So the models that carry a trend term can call direction more often than not while still missing the
magnitude often enough to lose on MAE. That is exactly the distinction between a directional signal
and a usable point forecast, and it is why the project reports both.

### 5.3 Error stability by year

The pooled MAE and the regime table can both hide a model that wins in one or two years and loses
everywhere else. This check reports the model's MAE relative to persistence for each target year,
and counts the years in which it is below 1.0.
""")

code("""year_rows = []
models_year = ["ridge", "elasticnet", "base_drift", "drift_only", "hist_gb", "random_forest"]
for h in HORIZONS:
    d = log[log.horizon == h]
    ref = d[d.model == "persistence"].groupby("target_year")["abs_error"].mean()
    for m in models_year:
        g = d[d.model == m].groupby("target_year")["abs_error"].mean()
        for year in sorted(ref.index):
            if year in g.index:
                year_rows.append({
                    "horizon": h, "target_year": int(year), "model": m,
                    "n": int(len(d[(d.model == m) & (d.target_year == year)])),
                    "MAE": float(g.loc[year]),
                    "relMAE": float(g.loc[year] / ref.loc[year]),
                })

yearly = pd.DataFrame(year_rows)
yearly.to_csv(PROCESSED / "robustness_error_by_year.csv", index=False, encoding="utf-8-sig")

summary = (yearly[yearly.n >= 6]
           .assign(beats=lambda d: (d.relMAE < 1).astype(int))
           .groupby(["horizon", "model"])
           .agg({"target_year": "size", "beats": "sum",
                 "relMAE": ["median", "max", "min"]}))
summary.columns = ["years", "years_beating_persistence",
                   "median_relMAE", "worst_relMAE", "best_relMAE"]
summary = summary.reset_index()
print("years with at least 6 forecasts, target-year errors relative to persistence")
print(summary.round(3).to_string(index=False))
summary.to_csv(PROCESSED / "robustness_yearly_summary.csv", index=False, encoding="utf-8-sig")
""")

code("""fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), sharey=True)
for ax, h in zip(axes, [1, 3]):
    d = yearly[yearly.horizon == h]
    for m, colour in [("ridge", "#1f77b4"), ("base_drift", "#ff7f0e")]:
        g = d[d.model == m].sort_values("target_year")
        ax.plot(g["target_year"], g["relMAE"], marker="o", ms=3.5, lw=1.3,
                color=colour, label=m.replace("_", " "))
    ax.axhline(1.0, color="black", lw=1.0, ls="--")
    ax.set_title(f"{h}-month horizon")
    ax.set_xlabel("target year")
    ax.grid(alpha=0.25)
axes[0].set_ylabel("MAE relative to persistence")
axes[0].legend(fontsize=8, frameon=False)
fig.suptitle("Year-by-year error relative to persistence (dashed line = persistence)")
fig.tight_layout()
fig.savefig(FIGDIR / "fig_error_by_year.png", dpi=160)
plt.show()
print("saved", (FIGDIR / "fig_error_by_year.png").relative_to(ROOT))
""")

md("""The year-by-year view confirms the instability. Ridge beats persistence in 8 of the 17 years at
h=1 and 10 of 17 at h=3; `base_drift` in 7 and 8; gradient boosting in 1 and 6; the random forest in
3 and 1. The wins cluster in 2017-2019 and 2021-2026, and the losses in 2011-2016 and 2020.

That is a coherent pattern rather than noise: when inflation is moving persistently in one direction,
a drift term helps; at turning points and during the post-crisis stabilisation, it extrapolates the
wrong way. A single pooled MAE averages the two and reports parity.

### 5.4 Scale-free error: MASE

MAE in percentage points is not comparable across series with different volatility. The Mean Absolute
Scaled Error divides the model's MAE by the in-sample mean absolute one-step change of the target, so
1.0 means "as accurate as a naive random walk on its own training data". The scaling factor is fixed
at the first evaluation origin and is therefore not chosen with hindsight.
""")

code("""train_through = pd.Period("2009-12", "M")
y_train = y.loc[:train_through].dropna()
naive_scale = y_train.diff().abs().mean()
print(f"in-sample mean |change in headline inflation| through {train_through}: {naive_scale:.4f} pp")
print()

sd_true = y.dropna().std()
scale_rows = []
for h in HORIZONS:
    for m, g in log[log.horizon == h].groupby("model"):
        scale_rows.append({
            "horizon": h, "model": m, "n": len(g),
            "MAE": g["abs_error"].mean(),
            "MASE": g["abs_error"].mean() / naive_scale,
            "RMSE_over_sd_y": np.sqrt((g["error"] ** 2).mean()) / sd_true,
        })

scale = pd.DataFrame(scale_rows)
scale.to_csv(PROCESSED / "robustness_scale_free.csv", index=False, encoding="utf-8-sig")

print("MASE by horizon (1.0 = naive random walk on its own training scale)")
print(scale.pivot(index="model", columns="horizon", values="MASE")
      .reindex(["persistence", "drift_only", "base_drift", "mean_expanding", "ridge",
                "elasticnet", "hist_gb", "random_forest", "arima"]).round(3).to_string())
""")

md("""The ranking is unchanged. At h=1 persistence scores 0.82 on MASE, ridge 0.78 and elasticnet 0.89,
while gradient boosting is 1.24 and the random forest 1.35 - both worse than a naive walk on this
series' own variability. At h=6 persistence is 2.20, ridge 2.45 and the random forest 3.49. The
conclusion is not an artefact of measuring error in percentage points.
""")

md("""## 6. What the descriptive and robustness evidence adds

The checks were specified in advance so that any of them could have overturned the headline. The
result is more nuanced than "nothing works", and the nuances are reported rather than smoothed away:

* **The later-start window qualifies the benchmark result.** `base_drift` beats persistence by 17%
  at h=1 in 2015-2026 (DM p = 0.02) and by 17% at h=3 (p = 0.055). The flexible linear models do not;
  ridge's 6% gain is not distinguishable from zero (p = 0.32). A drift benchmark, not a
  machine-learning model, is what benefits from this window, and the gain is concentrated in one
  inflationary episode.
* **Direction follows the same divide.** `base_drift` gets direction right about 66% of the time,
  ridge and elasticnet 60-65%, the trees around 49-51%, and persistence is undefined because it
  never forecasts a change. Directional accuracy and MAE are different skills, and only the drift
  models have both in this sample.
* **Year-by-year errors show the mechanism.** Wins cluster in 2017-2019 and 2021-2026, losses in
  2011-2016 and 2020. Trending periods favour a drift term; turning points punish it.
* **MASE ranks the models the same way MAE does**, so the ranking is not an artefact of the unit.

Put together with notebooks 05 and 06, the defensible claim is:

> A reproducible one- to six-month inflation projection is available, with an explicit error band of
> roughly 7 percentage points at one month and 24 at six months. Over the full evaluation window no
> candidate model, including the machine-learning models, achieves a statistically detectable
> improvement over the real-time random walk. Simple drift benchmarks show regime-dependent
> improvements in 2015-2026, which is evidence about inflation regimes, not about model skill.
""")

code("""print("Files written by this notebook:")
for f in ["descriptive_statistics.csv", "inflation_by_period.csv", "stationarity_tests.csv",
          "acf_inflation.csv", "persistence_ar1.csv", "comovement_correlations.csv",
          "cross_correlation_fx.csv",
          "error_distribution.csv", "robustness_later_start.csv",
          "robustness_directional_accuracy.csv", "robustness_error_by_year.csv",
          "robustness_yearly_summary.csv", "robustness_scale_free.csv"]:
    p = PROCESSED / f
    print(f"  {p.relative_to(ROOT)}  ({len(pd.read_csv(p))} rows)")
for f in ["fig_inflation_history.png", "fig_acf_inflation.png", "fig_comovement.png",
          "fig_error_distribution.png", "fig_error_by_year.png"]:
    print(f"  {(FIGDIR / f).relative_to(ROOT)}")
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/07_descriptive_and_robustness.ipynb")
print("written", len(cells), "cells")
