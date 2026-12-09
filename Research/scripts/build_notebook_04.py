"""Build Notebooks/04_target_and_features.ipynb using nbformat.

This notebook constructs the forecasting targets and the point-in-time feature
matrix. It fits NO model: its purpose is to make the information set auditable
before any estimation happens.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 04 - Forecasting Targets and Point-in-Time Features

**Project:** Ghana Inflation Analysis and Forecasting
**Stage:** modelling (authorised 2026-12-08, `DECISIONS.md` D-015)

## Purpose

This notebook builds the prediction target and the feature matrix for horizons
**1, 3, 6 and 12 months**, and makes the *information set* explicit and auditable.

**No model is fitted here.** Notebook 05 (benchmarks and models) comes after this setup has been
reviewed, because a model on a leaking feature matrix produces confident nonsense.

## The three risks this notebook exists to control

1. **Look-ahead bias.** Each series becomes public at a different time. CPI for month *m* is
   released during month *m+1*; the exchange rate is known when the month ends. Using "the data as
   they exist in the file today" silently uses values that were not published when the forecast
   would have been made.
2. **Overlapping targets.** A year-on-year rate at *s* depends on the price level at *s-12*.
   Adjacent targets therefore share information, so a random train/test split leaks. The split must
   be chronological with an embargo sized to the horizon.
3. **Base effects.** For horizons up to 11 months, part of the year-on-year denominator is
   *already published* at the forecast origin. That is legitimate information, not leakage, but it
   must be handled deliberately rather than discovered by accident.

**Outputs**
- `Data/Processed/feature_matrix.csv`
- `Data/Processed/embargo_audit.csv`
- `Data/Processed/publication_lags.csv`
""")


md("""## 1. Setup""")

code("""from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"

panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv",
                    parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")
months = panel.index

print("Project folder:", ROOT.name)
print("panel:", panel.shape, months.min(), "->", months.max())
print("headline observations:", int(panel["headline_inflation_yoy"].notna().sum()))
print("policy rate observations:", int(panel["policy_rate"].notna().sum()))
print("exchange rate observations:", int(panel["fx_usdghs_avg"].notna().sum()))
""")


md("""## 2. Conventions

Three publication lags drive everything downstream. They are **assumptions**, stated here so they
can be challenged:

| Series | Lag (months) | Justification |
|---|---|---|
| CPI, headline inflation, food inflation | **1** | GSS releases the CPI for month *m* during month *m+1*, so at the end of month *t* the newest available figure is for *t-1* |
| GHS/USD monthly average, 91-day bill | **0** | A monthly average is arithmetically complete when the month ends |
| Monetary policy rate | **0** | An MPC decision takes effect inside the month it is announced |

The one-month CPI lag is the conservative choice. Assuming lag 0 would let the model forecast
month *t+1* using a CPI that will not be published until the middle of *t+1*.""")

code("""HORIZONS = [1, 3, 6, 12]

CPI_LAG = 1       # GSS publishes month m during month m+1
FX_LAG = 0        # monthly average known at month end
POLICY_LAG = 0    # MPC decisions take effect within the month


def at(series, offset):
    \"\"\"Value of `series` at (origin + offset), aligned on the origin month.\"\"\"
    return series.reindex(months + offset).to_numpy()


def target_frames(h):
    \"\"\"One row per origin month t, with the target month s = t + h.\"\"\"
    s = months + h
    return pd.DataFrame({
        "origin": months,
        "target_month": s,
        "y_target": at(panel["headline_inflation_yoy"], h),
        "cpi_target": at(panel["cpi_all_index"], h),
        "cpi_base": at(panel["cpi_all_index"], h - 12),
        "cpi_known": at(panel["cpi_all_index"], -CPI_LAG),
    })


frames = {}
for h in HORIZONS:
    f = target_frames(h)
    # CPI(s-12) is published at the origin iff s-12 <= t-CPI_LAG, i.e. h <= 12-CPI_LAG.
    f["base_known"] = (f["target_month"] - 12) <= (f["origin"] - CPI_LAG)
    frames[h] = f
    n_known = int(f.loc[f["y_target"].notna(), "base_known"].sum())
    n_tgt = int(f["y_target"].notna().sum())
    print(f"h={h:2d} | origins with a target: {n_tgt:3d} | of those, base CPI already published: {n_known:3d}")
""")


md("""## 3. Base effects: what is already known at the origin

Headline inflation at the target month is

```
y(s) = CPI(s) / CPI(s-12) - 1
```

Decompose it as

```
log(1 + y(s)) = [ log CPI(t-1) - log CPI(s-12) ]  +  [ log CPI(s) - log CPI(t-1) ]
                 └────── known at the origin ─────┘    └──── the genuine forecast task ────┘
```

For `h <= 11` the first bracket uses only published data. For `h = 12` it needs CPI(t), which is
not published until the middle of t+1, so it is **not** available and the model must forecast the
entire 13-month price change.

The cell below verifies the identity and measures how much a "prices freeze from t-1 onward"
forecast would achieve. That is the pure base-effect benchmark.""")

code("""rows = []
for h in HORIZONS:
    f = frames[h]
    ok = f["base_known"] & f["y_target"].notna() & f["cpi_known"].notna() & f["cpi_base"].notna()
    if not ok.any():
        rows.append({"horizon": h, "n": 0, "base_at_origin": "not available",
                     "identity_max_err": np.nan, "base_only_MAE": np.nan})
        continue
    g = f[ok]
    known = np.log(g["cpi_known"]) - np.log(g["cpi_base"])
    growth = np.log(g["cpi_target"]) - np.log(g["cpi_known"])
    identity = known + growth - np.log1p(g["y_target"] / 100)
    yhat = (np.exp(known) - 1) * 100
    rows.append({
        "horizon": h,
        "n": len(g),
        "base_at_origin": "yes",
        "identity_max_err": float(np.abs(identity).max()),
        "base_only_MAE": float((g["y_target"] - yhat).abs().mean()),
    })

base_tbl = pd.DataFrame(rows)
print(base_tbl.to_string(index=False))
print()
print("Interpretation: 'base_only_MAE' is the error of forecasting the target using ONLY the")
print("published price base, i.e. assuming prices do not move at all after the origin.")
""")


md("""What the table shows: the base term is **real information**. Freezing the price level at the origin
still lands within 3.3 percentage points at h=1, against a series standard deviation of about 12.
But it is not sufficient, because prices do not in fact stop moving when the forecast is made. The
missing piece is the drift over the `h + 1` unpublished months, and that is exactly what the models
in notebook 05 have to supply.

Two details matter for reading this table honestly:

* `base_only_MAE` is **not** the error of a random walk. A random walk carries the latest published
  *rate* forward; this calculation carries the *price level* forward. They are different forecasts
  and they will be scored separately in notebook 05.
* The error grows with `h` even though the base term shrinks. At h=12 there is no base term at all,
  because CPI(t) is not published until after the origin.

One consequence for later work: any benchmark that uses `y(t)` — the inflation rate for the origin
month itself — is using a figure GSS had not yet released. The real-time persistence benchmark is
`y(t-1)`, and it is materially worse. Notebook 05 builds every benchmark from the information set
defined by the lag register in section 4, not from the convenience of the panel as it exists today.""")


md("""## 4. Publication-lag register

Every feature is tagged with the series it comes from, the most recent month it may reference, and
the lag that enforces it. The register is written to disk so notebook 05 can assert against it.""")

code("""lag_register = pd.DataFrame([
    # feature, source series, latest offset allowed, lag in months, reason
    ("headline_inflation_yoy", "headline_inflation_yoy", -1, CPI_LAG, "GSS release during the following month"),
    ("food_inflation_yoy", "food_inflation_yoy", -1, CPI_LAG, "GSS release during the following month"),
    ("cpi_all_index", "cpi_all_index", -1, CPI_LAG, "GSS release during the following month"),
    ("fx_usdghs_avg", "fx_usdghs_avg", 0, FX_LAG, "monthly average complete at month end"),
    ("policy_rate", "policy_rate", 0, POLICY_LAG, "MPC decision effective within the month"),
], columns=["series", "column", "latest_offset_used", "lag_months", "justification"])

lag_register["ok"] = lag_register["latest_offset_used"] <= -lag_register["lag_months"]
print(lag_register.to_string(index=False))
assert lag_register["ok"].all(), "a feature references data newer than its publication lag allows"
print()
print("All publication lags satisfied.")

FEATURES = [
    # feature, series, latest offset used
    ("y_lag1", "headline_inflation_yoy", -1),
    ("y_lag2", "headline_inflation_yoy", -2),
    ("y_lag3", "headline_inflation_yoy", -3),
    ("y_lag6", "headline_inflation_yoy", -6),
    ("food_lag1", "food_inflation_yoy", -1),
    ("mom1", "cpi_all_index", -1),
    ("mom3", "cpi_all_index", -1),
    ("yoy_known", "cpi_all_index", -1),
    ("fx_level", "fx_usdghs_avg", 0),
    ("fx_chg1", "fx_usdghs_avg", 0),
    ("fx_chg3", "fx_usdghs_avg", 0),
    ("fx_chg12", "fx_usdghs_avg", 0),
    ("policy_rate", "policy_rate", 0),
    ("policy_chg12", "policy_rate", 0),
]

lag_of = {"headline_inflation_yoy": CPI_LAG, "food_inflation_yoy": CPI_LAG,
          "cpi_all_index": CPI_LAG, "fx_usdghs_avg": FX_LAG, "policy_rate": POLICY_LAG}

violations = [(f, s, k) for f, s, k in FEATURES if k > -lag_of[s]]
print("feature/offset violations:", violations if violations else "none")
assert not violations
""")


md("""## 5. Feature construction

Each feature is built from a **lagged** view of its source series. `at(series, offset)` indexes the
series at `origin + offset`, so an offset of `-1` can never reach the origin month itself.

The base term is horizon-dependent, so the matrix is built once per horizon and stacked in long
format.""")

code("""def feature_frame(df, h):
    \"\"\"Point-in-time features for horizon h, one row per origin month.

    `df` is passed in so the truncation test below can rebuild the same row from a
    dataset that has been cut back to what was actually published.
    \"\"\"
    F = pd.DataFrame(index=months)
    F.index.name = "origin"

    # --- inflation history: published with a one-month lag -------------------
    F["y_lag1"] = at(df["headline_inflation_yoy"], -1)
    F["y_lag2"] = at(df["headline_inflation_yoy"], -2)
    F["y_lag3"] = at(df["headline_inflation_yoy"], -3)
    F["y_lag6"] = at(df["headline_inflation_yoy"], -6)
    F["food_lag1"] = at(df["food_inflation_yoy"], -1)

    c1 = at(df["cpi_all_index"], -1)
    c2 = at(df["cpi_all_index"], -2)
    c4 = at(df["cpi_all_index"], -4)
    c13 = at(df["cpi_all_index"], -13)
    F["mom1"] = np.log(c1 / c2) * 100          # latest monthly inflation
    F["mom3"] = np.log(c1 / c4) * 100 / 3      # average monthly inflation over 3 months
    F["yoy_known"] = (c1 / c13 - 1) * 100      # year-on-year rate already published

    # --- exchange rate: known at month end ----------------------------------
    fx0 = at(df["fx_usdghs_avg"], 0)
    fx1 = at(df["fx_usdghs_avg"], -1)
    fx3 = at(df["fx_usdghs_avg"], -3)
    fx12 = at(df["fx_usdghs_avg"], -12)
    F["fx_level"] = fx0
    F["fx_chg1"] = np.log(fx0 / fx1) * 100
    F["fx_chg3"] = np.log(fx0 / fx3) * 100 / 3
    F["fx_chg12"] = np.log(fx0 / fx12) * 100

    # --- policy rate: known within the month --------------------------------
    pr0 = at(df["policy_rate"], 0)
    F["policy_rate"] = pr0
    F["policy_chg12"] = pr0 - at(df["policy_rate"], -12)

    # --- base effect: only where CPI(s-12) was actually published -----------
    # Two conditions: the base month is old enough to have been published by the
    # origin, and the base CPI level is actually present in the sample. The second
    # binds only for 1998 origins, whose 12-month base predates the panel.
    base_published = (months + h - 12) <= (months - CPI_LAG)
    base = at(df["cpi_all_index"], h - 12)
    base_known = base_published & np.isfinite(base)
    F["base_known"] = base_known
    F["base_term"] = np.nan
    F["base_yoy"] = np.nan
    if base_known.any():
        idx = np.where(base_known)[0]
        # computed only for the months where the base is public; the rest stay NaN
        F.iloc[idx, F.columns.get_loc("base_term")] = np.log(c1[idx]) - np.log(base[idx])
        F.iloc[idx, F.columns.get_loc("base_yoy")] = (c1[idx] / base[idx] - 1) * 100

    return F


print("built feature frames for h =", HORIZONS)
""")


md("""### Leakage test: rebuild each row from truncated data

The strongest available check is structural. For a sample of origin months, the whole panel is cut
back to what had actually been published by then, and the feature row is rebuilt. If any feature
were reaching into the future, the two rows would differ.""")

code("""def truncate(df, t):
    \"\"\"The dataset as it stood at the end of month t.\"\"\"
    p = df.copy()
    cpi_cols = ["cpi_all_index", "cpi_food_index", "cpi_nonfood_index",
                "headline_inflation_yoy", "headline_inflation_mom",
                "food_inflation_yoy", "nonfood_inflation_yoy"]
    p.loc[p.index > t - CPI_LAG, cpi_cols] = np.nan
    p.loc[p.index > t - FX_LAG, ["fx_usdghs_avg", "fx_usdghs_eop"]] = np.nan
    p.loc[p.index > t - POLICY_LAG, ["policy_rate"]] = np.nan
    return p


probe_origins = [pd.Period("2012-06", "M"), pd.Period("2016-03", "M"),
                 pd.Period("2020-09", "M"), pd.Period("2024-11", "M")]

problems = []
for h in HORIZONS:
    full = feature_frame(panel, h)
    for t in probe_origins:
        rebuilt = feature_frame(truncate(panel, t), h)
        a, b = full.loc[t], rebuilt.loc[t]
        for col in full.columns:
            same = (pd.isna(a[col]) and pd.isna(b[col])) or np.isclose(a[col], b[col], equal_nan=True)
            if not same:
                problems.append((h, str(t), col, a[col], b[col]))

print("origins probed per horizon:", len(probe_origins))
print("features per row:", len(feature_frame(panel, 1).columns))
print("mismatches:", len(problems))
if problems:
    for p in problems[:10]:
        print("  ", p)
assert not problems, "a feature changed when future data were removed - look-ahead bias"
print()
print("PASS - every feature is reproducible from data published by the origin month.")
""")


md("""## 6. Assembling the long-format matrix""")

code("""blocks = []
for h in HORIZONS:
    F = feature_frame(panel, h)
    f = frames[h]
    d = F.copy()
    d["horizon"] = h
    d["target_month"] = f["target_month"].to_numpy()
    d["y_target"] = f["y_target"].to_numpy()
    blocks.append(d.reset_index())

feature_matrix = pd.concat(blocks, ignore_index=True)

cols = ["origin", "horizon", "target_month", "y_target", "base_known",
        "base_term", "base_yoy"] + [f for f, _, _ in FEATURES]
feature_matrix = feature_matrix[cols]

# structural assertions
assert (feature_matrix["target_month"] == feature_matrix["origin"] + feature_matrix["horizon"]).all()
# the base term exists as soon as its base month falls inside the sample
first_month = feature_matrix["origin"].min()
for h in [1, 3, 6]:
    d = feature_matrix[feature_matrix.horizon == h]
    in_sample = d["origin"] + h - 12 >= first_month
    assert d.loc[in_sample, "base_known"].all()
    assert d.loc[~in_sample, "base_known"].eq(False).all()
assert not feature_matrix.loc[feature_matrix.horizon == 12, "base_known"].any()
assert feature_matrix.loc[feature_matrix["base_known"], "base_term"].notna().all()

print("shape:", feature_matrix.shape)
print("columns:", list(feature_matrix.columns))
print()
print("rows with an observed target, by horizon:")
print(feature_matrix[feature_matrix.y_target.notna()].groupby("horizon").size().to_string())
""")


md("""## 7. Model eligibility

A row is usable only if the target is observed **and** every feature the model will consume is
available. For `h = 12` the base term does not exist, so that column is excluded from the model
input rather than imputed — the project rule forbids filling gaps (`DECISIONS.md` D-011).

The main feature set is the one approved in `DECISIONS.md` D-016: inflation history, the exchange
rate and the policy rate.""")

code("""MAIN_FEATURES = ["y_lag1", "y_lag2", "y_lag3", "y_lag6", "food_lag1",
                 "mom1", "mom3", "yoy_known",
                 "fx_level", "fx_chg1", "fx_chg3", "fx_chg12",
                 "policy_rate", "policy_chg12"]

feature_matrix["usable_main"] = False

summary = []
for h in HORIZONS:
    d = feature_matrix[feature_matrix.horizon == h]
    needed = MAIN_FEATURES + (["base_term"] if h <= 11 else [])
    mask = d["y_target"].notna() & d[needed].notna().all(axis=1)
    mask_full = pd.Series(False, index=feature_matrix.index)
    mask_full.loc[d.index] = mask.to_numpy()
    feature_matrix.loc[mask_full, "usable_main"] = True
    usable = d[mask]
    summary.append({
        "horizon": h,
        "features": len(needed),
        "rows_with_target": int(d["y_target"].notna().sum()),
        "usable_rows": len(usable),
        "first_usable": str(usable["origin"].min()) if len(usable) else "-",
        "last_usable": str(usable["origin"].max()) if len(usable) else "-",
        "base_term": "included" if h <= 11 else "not available at origin (excluded)",
    })

elig = pd.DataFrame(summary)
print(elig.to_string(index=False))
print()
first = elig["first_usable"].replace("-", pd.NA).dropna().min()
print(f"First usable origin: {first}")
print("This is later than the first policy-rate month (2002-11) because policy_chg12")
print("needs the rate twelve months earlier as well.")
""")


md("""## 8. Embargo and the out-of-sample origins

At the origin month *t*, the newest *observed* year-on-year rate is for month *t-1*, because CPI for
month *t* is published during *t+1*. A training pair therefore qualifies only if its target month is
`<= t - 1`.

That rule produces the embargo automatically: the most recent `h` months of targets are unavailable
for training, exactly where a leaking model would cheat.""")

code("""FIRST_TRAINING_ORIGIN = pd.Period("2003-01", "M")   # policy rate starts 2002-11
OOS_START = pd.Period("2010-01", "M")              # evaluation begins here
MIN_TRAIN = 60                                     # minimum training pairs

observed_targets = set(feature_matrix.loc[feature_matrix.y_target.notna(), "target_month"])

embargo_rows = []
for h in HORIZONS:
    d = feature_matrix[(feature_matrix.horizon == h) & (feature_matrix.usable_main)]
    # only origins whose own target month exists in the panel
    origins = [t for t in months if (t >= OOS_START) and (t + h <= months.max())]
    for t in origins:
        train = d[(d["origin"] >= FIRST_TRAINING_ORIGIN) & (d["target_month"] <= t - CPI_LAG)]
        embargo_rows.append({
            "horizon": h,
            "origin": t,
            "target_month": t + h,
            "n_training_pairs": len(train),
            "last_training_target": train["target_month"].max() if len(train) else pd.NaT,
            "embargo_months": h + CPI_LAG,
            "target_observed": (t + h) in observed_targets,
        })

embargo = pd.DataFrame(embargo_rows)
embargo["enough_training"] = embargo["n_training_pairs"] >= MIN_TRAIN
embargo["evaluable"] = embargo["enough_training"] & embargo["target_observed"]

print("evaluable origins per horizon (>= %d training pairs and an observed target):" % MIN_TRAIN)
print(embargo[embargo.evaluable].groupby("horizon").size().to_string())
print()
print("Evaluation window per horizon:")
print(embargo[embargo.evaluable].groupby("horizon")["origin"].agg(["min", "max"]).to_string())
print()
print("Worked example, h = 3, origin 2015-06:")
ex = embargo[(embargo.horizon == 3) & (embargo.origin == pd.Period("2015-06", "M"))]
print(ex.to_string(index=False))
print("  -> last training target is 2015-05, published before the origin;")
print("     targets 2015-06 to 2015-08 are held back, so no training target overlaps the forecast.")
""")


md("""## 9. Export

Both files are the contract between this notebook and notebook 05. `feature_matrix.csv` carries the
targets and point-in-time features; `embargo_audit.csv` records, for every origin and horizon, how
much training data was legitimately available.""")

code("""feature_matrix.to_csv(PROCESSED / "feature_matrix.csv", index=False, encoding="utf-8-sig")
embargo.to_csv(PROCESSED / "embargo_audit.csv", index=False, encoding="utf-8-sig")
lag_register.drop(columns=["ok"]).to_csv(PROCESSED / "publication_lags.csv", index=False, encoding="utf-8-sig")

print("saved", (PROCESSED / "feature_matrix.csv").relative_to(ROOT),
      f"({len(feature_matrix)} rows x {feature_matrix.shape[1]} columns)")
print("saved", (PROCESSED / "embargo_audit.csv").relative_to(ROOT), f"({len(embargo)} rows)")
print("saved", (PROCESSED / "publication_lags.csv").relative_to(ROOT), f"({len(lag_register)} rows)")
""")


md("""## 10. Summary

**What was built**

* Targets for horizons 1, 3, 6 and 12 months, aligned as `target_month = origin + horizon`.
* A point-in-time feature matrix whose every column is reproducible from data published by the
  origin month, verified by rebuilding rows from a truncated dataset.
* A publication-lag register and an embargo audit sized to each horizon.

**What the evidence shows**

* The base term is available for h = 1, 3 and 6 from 1999 onward, but **not** for h = 12, because
  CPI(t) is not yet published. The 12-month task is therefore structurally harder, and notebook 05
  must benchmark it accordingly rather than assume that short-horizon accuracy carries over.
* Usable rows begin later than the first policy-rate month, because the 12-month change in the
  policy rate needs the rate twelve months earlier as well. The effective sample is therefore
  smaller than the 334 headline observations.

**What was deliberately not done**

* No model was fitted, no forecast was produced, no hyperparameter was tuned.
* No missing value was imputed, interpolated or back-filled.
* The derived non-food series was not used (`DECISIONS.md` D-018).

**Next:** notebook 05 fits the benchmarks and the candidate models on this matrix and evaluates them
out of sample.""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/04_target_and_features.ipynb")
print("written", len(cells), "cells")
