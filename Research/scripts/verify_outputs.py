"""Independent verification of the analysis pipeline.

Recomputes, from the panel and the stored exports, everything the modelling
report claims. Nothing here imports the notebooks: the point is to re-derive the
numbers with separate code and compare.

Writes Data/Processed/verification_results.csv and exits non-zero if any check
fails, so it can be used as a release gate.

    python Research/scripts/verify_outputs.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path.cwd()
PROCESSED = ROOT / "Data" / "Processed"
NOTEBOOKS = ROOT / "Notebooks"
DOCS = ROOT / "Documentation"

HORIZONS = [1, 3, 6, 12]
CPI_LAG = 1
FIRST_TRAINING_ORIGIN = pd.Period("2003-01", "M")

checks: list[dict] = []


def check(name: str, expected, actual, ok: bool, note: str = "") -> None:
    checks.append(
        {"check": name, "expected": expected, "actual": actual, "verdict": "PASS" if ok else "FAIL", "note": note}
    )


def near(a, b, tol=1e-9) -> bool:
    try:
        return bool(abs(float(a) - float(b)) <= tol)
    except (TypeError, ValueError):
        return False


def main() -> int:
    panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv", parse_dates=["date"]).set_index("date")
    panel.index = panel.index.to_period("M")

    fm = pd.read_csv(PROCESSED / "feature_matrix.csv", encoding="utf-8-sig")
    fm["origin"] = pd.PeriodIndex(fm["origin"], freq="M")
    fm["target_month"] = pd.PeriodIndex(fm["target_month"], freq="M")

    embargo = pd.read_csv(PROCESSED / "embargo_audit.csv", encoding="utf-8-sig")
    embargo["origin"] = pd.PeriodIndex(embargo["origin"], freq="M")
    embargo["target_month"] = pd.PeriodIndex(embargo["target_month"], freq="M")
    embargo["last_training_target"] = pd.PeriodIndex(embargo["last_training_target"], freq="M")

    log = pd.read_csv(PROCESSED / "forecast_log.csv", encoding="utf-8-sig")
    log["origin"] = pd.PeriodIndex(log["origin"], freq="M")
    log["target_month"] = pd.PeriodIndex(log["target_month"], freq="M")

    board = pd.read_csv(PROCESSED / "forecast_scoreboard.csv", encoding="utf-8-sig")
    regime = pd.read_csv(PROCESSED / "scoreboard_by_regime.csv", encoding="utf-8-sig")
    look = pd.read_csv(PROCESSED / "lookahead_benchmark_comparison.csv", encoding="utf-8-sig")

    months = pd.period_range(panel.index.min(), panel.index.max(), freq="M")
    y = panel["headline_inflation_yoy"]
    cpi = panel["cpi_all_index"]

    # --- panel integrity ----------------------------------------------------
    check("panel rows", 346, len(panel), len(panel) == 346)
    check("panel months continuous", 346, len(months), len(months) == 346)
    check("duplicate months", 0, int(panel.index.duplicated().sum()), not panel.index.duplicated().any())
    check("panel sorted", True, bool(panel.index.is_monotonic_increasing), panel.index.is_monotonic_increasing)
    n_target = int(y.notna().sum())
    check("headline observations", 334, n_target, n_target == 334)
    check(
        "headline coverage",
        "1999-01..2026-10",
        f"{y.dropna().index.min()}..{y.dropna().index.max()}",
        y.dropna().index.min() == pd.Period("1999-01", "M") and y.dropna().index.max() == pd.Period("2026-10", "M"),
    )

    # --- feature matrix structure -------------------------------------------
    check("feature matrix rows", 346 * 4, len(fm), len(fm) == 346 * 4)
    check(
        "target_month == origin + horizon",
        True,
        bool((fm["target_month"] == fm["origin"] + fm["horizon"]).all()),
        bool((fm["target_month"] == fm["origin"] + fm["horizon"]).all()),
    )
    diff_target = (fm["y_target"] - y.reindex(fm["target_month"]).to_numpy()).abs().max()
    check("y_target matches panel", 0.0, round(float(diff_target), 12), near(diff_target, 0, 1e-12))

    usable = fm[fm["usable_main"]].groupby("horizon").size().to_dict()
    expected_usable = {1: 275, 3: 273, 6: 270, 12: 264}
    check("usable rows per horizon", expected_usable, usable, usable == expected_usable)
    check("usable rows total", 1082, int(fm["usable_main"].sum()), int(fm["usable_main"].sum()) == 1082)

    # --- independent feature rebuild ----------------------------------------
    def at(series: pd.Series, offset: int) -> np.ndarray:
        return series.reindex(months + offset).to_numpy()

    c1, c2, c4, c13 = (at(cpi, k) for k in (-1, -2, -4, -13))
    fx0, fx1, fx3, fx12 = (at(panel["fx_usdghs_avg"], k) for k in (0, -1, -3, -12))
    pr0, pr12 = at(panel["policy_rate"], 0), at(panel["policy_rate"], -12)

    rebuilt = pd.DataFrame(
        {
            "y_lag1": at(y, -1),
            "y_lag2": at(y, -2),
            "y_lag3": at(y, -3),
            "y_lag6": at(y, -6),
            "food_lag1": at(panel["food_inflation_yoy"], -1),
            "mom1": np.log(c1 / c2) * 100,
            "mom3": np.log(c1 / c4) * 100 / 3,
            "yoy_known": (c1 / c13 - 1) * 100,
            "fx_level": fx0,
            "fx_chg1": np.log(fx0 / fx1) * 100,
            "fx_chg3": np.log(fx0 / fx3) * 100 / 3,
            "fx_chg12": np.log(fx0 / fx12) * 100,
            "policy_rate": pr0,
            "policy_chg12": pr0 - pr12,
        },
        index=months,
    )

    feature_cols = list(rebuilt.columns)
    worst = 0.0
    worst_feature = ""
    for h in HORIZONS:
        block = fm[fm["horizon"] == h].set_index("origin")
        for col in feature_cols:
            d = (block[col] - rebuilt[col].reindex(block.index)).abs().max()
            if np.isfinite(d) and d > worst:
                worst, worst_feature = float(d), col
    check(
        "features independent rebuild",
        "max diff < 1e-9",
        f"{worst:.2e} ({worst_feature})",
        worst < 1e-9,
    )

    # base term only where the base is published
    base_known = fm["base_known"].astype(bool)
    check("base_term NaN where base unpublished", 0, int(fm.loc[~base_known, "base_term"].notna().sum()),
          int(fm.loc[~base_known, "base_term"].notna().sum()) == 0)
    check("base_term present where base published", 0, int(fm.loc[base_known, "base_term"].isna().sum()),
          int(fm.loc[base_known, "base_term"].isna().sum()) == 0)

    # --- embargo ------------------------------------------------------------
    fmu = fm[fm["usable_main"]]
    recomputed = []
    for _, row in embargo.iterrows():
        h, t = int(row["horizon"]), row["origin"]
        n = len(fmu[(fmu["horizon"] == h) & (fmu["origin"] >= FIRST_TRAINING_ORIGIN)
                    & (fmu["target_month"] <= t - CPI_LAG)])
        recomputed.append(n)
    mismatches = int((np.array(recomputed) != embargo["n_training_pairs"].to_numpy()).sum())
    check("embargo training counts recomputed", 0, mismatches, mismatches == 0)

    leak = int((embargo["last_training_target"] > embargo["origin"] - CPI_LAG).sum())
    check("no training target on/after origin", 0, leak, leak == 0,
          note=f"rule: target_month <= origin - {CPI_LAG}")

    # --- forecast log -------------------------------------------------------
    check("forecast log rows", 7290, len(log), len(log) == 7290)
    check("no NaN forecasts", 0, int(log["y_hat"].isna().sum()), int(log["y_hat"].isna().sum()) == 0)
    diff_true = (log["y_true"] - y.reindex(log["target_month"]).to_numpy()).abs().max()
    check("forecast truth matches panel", 0.0, round(float(diff_true), 12), near(diff_true, 0, 1e-12))
    check(
        "forecast target_month == origin + horizon",
        True,
        bool((log["target_month"] == log["origin"] + log["horizon"]).all()),
        bool((log["target_month"] == log["origin"] + log["horizon"]).all()),
    )
    err = (log["y_true"] - log["y_hat"]).abs() - log["abs_error"].abs()
    check("abs_error consistent", 0.0, round(float(err.abs().max()), 12), near(err.abs().max(), 0, 1e-12))

    # --- scoreboard recomputation -------------------------------------------
    recomputed_rows = []
    for (h, model), g in log.groupby(["horizon", "model"]):
        recomputed_rows.append(
            {"horizon": h, "model": model, "n": len(g),
             "MAE": g["abs_error"].mean(), "RMSE": float(np.sqrt(g["sq_error"].mean()))}
        )
    rec = pd.DataFrame(recomputed_rows)
    merged = board.merge(rec, on=["horizon", "model"], suffixes=("_csv", "_rec"))
    check("scoreboard model-horizon rows", len(board), len(merged), len(merged) == len(board))
    n_gap = int((merged["n_csv"] != merged["n_rec"]).sum())
    check("scoreboard n matches log", 0, n_gap, n_gap == 0)
    mae_gap = (merged["MAE_csv"] - merged["MAE_rec"]).abs().max()
    rmse_gap = (merged["RMSE_csv"] - merged["RMSE_rec"]).abs().max()
    check("scoreboard MAE recomputed", 0.0, f"{mae_gap:.2e}", mae_gap < 1e-9)
    check("scoreboard RMSE recomputed", 0.0, f"{rmse_gap:.2e}", rmse_gap < 1e-9)

    persist = board.set_index(["horizon", "model"]).loc[[(h, "persistence") for h in HORIZONS], "relMAE_vs_persistence"]
    check("persistence relMAE is 1", True, bool(np.allclose(persist.to_numpy(), 1.0)), np.allclose(persist.to_numpy(), 1.0))

    pvals = board["DM_pvalue"].dropna()
    check("DM p-values in [0,1]", True, bool(((pvals >= 0) & (pvals <= 1)).all()), ((pvals >= 0) & (pvals <= 1)).all())
    persist_p = board[(board.model == "persistence")]["DM_pvalue"].isna().all()
    check("persistence has no DM test", True, bool(persist_p), bool(persist_p))

    # --- regime scoreboard --------------------------------------------------
    def period_of(p: pd.Period) -> str:
        bands = [("2010-2019 calm", "2010-01", "2019-12"),
                 ("2020-2021 pandemic", "2020-01", "2021-12"),
                 ("2022-2023 crisis", "2022-01", "2023-12"),
                 ("2024-2026 disinflation", "2024-01", "2026-12")]
        for name, start, end in bands:
            if pd.Period(start, "M") <= p <= pd.Period(end, "M"):
                return name
        return "other"

    log["period"] = log["target_month"].map(period_of)
    worst_regime = 0.0
    for _, row in regime.iterrows():
        sub = log[(log.horizon == row["horizon"]) & (log.period == row["period"])]
        base = sub[sub.model == "persistence"]["abs_error"].mean()
        for model in ["ridge", "base_drift", "elasticnet", "hist_gb", "random_forest"]:
            val = sub[sub.model == model]["abs_error"].mean() / base
            if pd.notna(row[model]):
                worst_regime = max(worst_regime, abs(val - row[model]))
    check("regime ratios recomputed", 0.0, f"{worst_regime:.2e}", worst_regime < 1e-9)

    # --- look-ahead exhibit -------------------------------------------------
    worst_look = 0.0
    for _, row in look.iterrows():
        h = int(row["horizon"])
        origins = sorted(log[(log.horizon == h) & (log.model == "persistence")]["origin"].unique())
        real, ahead = [], []
        for t in origins:
            truth = y.get(t + h, np.nan)
            if not np.isfinite(truth):
                continue
            real.append(abs(truth - y.get(t - 1, np.nan)))
            ahead.append(abs(truth - y.get(t, np.nan)))
        worst_look = max(worst_look,
                         abs(np.mean(real) - row["mae_real_time"]),
                         abs(np.mean(ahead) - row["mae_lookahead"]))
    check("look-ahead table recomputed", 0.0, f"{worst_look:.2e}", worst_look < 1e-9)

    # --- determinism --------------------------------------------------------
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    feat_cols = [c for c in rebuilt.columns]
    d = fm[(fm.horizon == 3) & (fm.usable_main)]
    t0 = pd.Period("2015-06", "M")
    train = d[d["target_month"] <= t0 - CPI_LAG].dropna(subset=feat_cols + ["y_target"])
    test = d[d["origin"] == t0]
    preds = []
    for _ in range(2):
        est = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
        est.fit(train[feat_cols].to_numpy(), train["y_target"].to_numpy())
        preds.append(float(est.predict(test[feat_cols].to_numpy())[0]))
    check("refit determinism (ridge, 2015-06, h=3)", f"{preds[0]:.12f}", f"{preds[1]:.12f}", preds[0] == preds[1])

    # --- documentation consistency -----------------------------------------
    report = (DOCS / "Modelling_Report.md").read_text(encoding="utf-8")
    missing = []
    for _, row in board.iterrows():
        text = f"{row['MAE']:.3f}"
        if text not in report:
            missing.append(f"{row['model']} h={row['horizon']} {text}")
    check("report quotes every scoreboard MAE", 0, len(missing), not missing, note="; ".join(missing[:3]))

    regime_missing = []
    for _, row in regime.iterrows():
        for model in ["ridge", "base_drift", "elasticnet", "hist_gb", "random_forest"]:
            if pd.notna(row[model]) and f"{row[model]:.3f}" not in report:
                regime_missing.append(f"{model} h={row['horizon']} {row['period']}")
    check("report quotes every regime ratio", 0, len(regime_missing), not regime_missing,
          note="; ".join(regime_missing[:3]))

    # --- notebooks ----------------------------------------------------------
    leaks = []
    for nb in sorted(NOTEBOOKS.glob("*.ipynb")):
        text = nb.read_text(encoding="utf-8")
        if re.search(r"zacka|C:\\\\Users|C:/Users", text):
            leaks.append(nb.name)
    check("no local paths in notebooks", 0, len(leaks), not leaks, note=", ".join(leaks))

    # --- raw data untouched -------------------------------------------------
    raw = sorted((ROOT / "Data" / "Raw").iterdir())
    check("raw file count", 14, len(raw), len(raw) == 14)
    recent = [p.name for p in raw if p.stat().st_mtime > pd.Timestamp("2026-12-02").timestamp()]
    check("raw files unmodified since collection", 0, len(recent), not recent, note=", ".join(recent))

    # --- descriptive and robustness exports ---------------------------------
    desc = pd.read_csv(PROCESSED / "descriptive_statistics.csv", encoding="utf-8-sig")
    check("descriptive table series count", 8, len(desc), len(desc) == 8)
    h_row = desc[desc["series"] == "Headline inflation (y/y)"].iloc[0]
    check("descriptive headline n", 334, int(h_row["n"]), int(h_row["n"]) == 334)
    check("descriptive headline mean", round(float(y.mean()), 2), round(float(h_row["mean"]), 2),
          near(y.mean(), h_row["mean"], 1e-9))

    stat = pd.read_csv(PROCESSED / "stationarity_tests.csv", encoding="utf-8-sig")
    check("stationarity table rows", 7, len(stat), len(stat) == 7)
    p_ok = bool(((stat["adf_p"] >= 0) & (stat["adf_p"] <= 1)
                 & (stat["kpss_p"] >= 0) & (stat["kpss_p"] <= 1)).all())
    check("ADF/KPSS p-values in [0,1]", True, p_ok, p_ok)

    late = pd.read_csv(PROCESSED / "robustness_later_start.csv", encoding="utf-8-sig")
    late_from = pd.Period("2015-01", "M")
    worst_late = 0.0
    for _, row in late.iterrows():
        h, m = int(row["horizon"]), row["model"]
        sub = log[(log.horizon == h) & (log.origin >= late_from)]
        ref_mae = sub[sub.model == "persistence"]["abs_error"].mean()
        worst_late = max(worst_late, abs(sub[sub.model == m]["abs_error"].mean() / ref_mae
                                        - row["relMAE_2015on"]))
    check("later-start relMAE recomputed", 0.0, f"{worst_late:.2e}", worst_late < 1e-12)

    # one DM p-value recomputed end to end, at the check that carries the most weight
    def dm_p(e1, e2, h):
        dd = np.abs(np.asarray(e1, float)) - np.abs(np.asarray(e2, float))
        dd = dd[np.isfinite(dd)]
        n = len(dd)
        dbar = dd.mean()
        gamma = [np.mean((dd - dbar) ** 2)]
        for lag in range(1, h):
            gamma.append(np.mean((dd[lag:] - dbar) * (dd[:-lag] - dbar)))
        var = gamma[0] + 2 * sum((1 - lag / h) * gamma[lag] for lag in range(1, h))
        stat_ = dbar / np.sqrt(var / n)
        stat_ *= np.sqrt(max((n + 1 - 2 * h + h * (h - 1) / n) / n, 1e-9))
        return float(2 * (1 - norm.cdf(abs(stat_))))

    sub = log[(log.horizon == 1) & (log.origin >= late_from)]
    ref = sub[sub.model == "persistence"].set_index("origin")["error"]
    cand = sub[sub.model == "base_drift"].set_index("origin")["error"].reindex(ref.index)
    p_rec = dm_p(cand.to_numpy(), ref.to_numpy(), 1)
    p_csv = float(late[(late.horizon == 1) & (late.model == "base_drift")]["DM_pvalue_2015on"].iloc[0])
    check("later-start DM p recomputed (base_drift, h=1)", round(p_rec, 6), round(p_csv, 6),
          near(p_rec, p_csv, 1e-9))

    direc = pd.read_csv(PROCESSED / "robustness_directional_accuracy.csv", encoding="utf-8-sig")
    worst_dir = 0.0
    for _, row in direc.iterrows():
        if pd.isna(row["hit_rate"]):
            continue
        h, m = int(row["horizon"]), row["model"]
        g = log[(log.horizon == h) & (log.model == m)]
        a = g["origin"].map(lambda p_: y.get(p_ - 1, np.nan))
        ac, fc = g["y_true"] - a, g["y_hat"] - a
        decided = int(((ac.notna()) & (fc.notna()) &
                       ~((ac == 0) | (fc == 0))).sum())
        hits = int((((ac > 0) & (fc > 0)) | ((ac < 0) & (fc < 0))).sum())
        worst_dir = max(worst_dir, abs(hits / decided - row["hit_rate"]) if decided else 0.0)
    check("directional accuracy recomputed", 0.0, f"{worst_dir:.2e}", worst_dir < 1e-12)

    errd = pd.read_csv(PROCESSED / "error_distribution.csv", encoding="utf-8-sig")
    row = errd[(errd.horizon == 1) & (errd.model == "ridge")].iloc[0]
    g = log[(log.horizon == 1) & (log.model == "ridge")]["error"]
    q_ok = (near(g.quantile(0.05), row["p05"], 1e-12) and near(g.quantile(0.95), row["p95"], 1e-12))
    check("error quantiles recomputed (ridge, h=1)", True, q_ok, q_ok)

    xc = pd.read_csv(PROCESSED / "cross_correlation_fx.csv", encoding="utf-8-sig")
    fx_dep = panel["fx_depreciation_yoy"]
    pair = pd.DataFrame({"y": y, "fx": fx_dep.shift(3)}).dropna()
    r3 = pair["y"].corr(pair["fx"])
    xc3 = float(xc[xc.lag_months == 3]["corr"].iloc[0])
    check("cross-correlation sign convention (FX leads 3m)", round(r3, 6), round(xc3, 6),
          near(r3, xc3, 1e-12))

    import json as _json
    nb07 = _json.loads((NOTEBOOKS / "07_descriptive_and_robustness.ipynb").read_text(encoding="utf-8"))
    nb07_errors = sum(1 for c in nb07["cells"] if c["cell_type"] == "code"
                      for o in c.get("outputs", []) if o.get("output_type") == "error")
    check("notebook 07 executed without errors", 0, nb07_errors, nb07_errors == 0)

    for quote in ["0.830", "0.658", "0.817", "41.5"]:
        check(f"report quotes robustness value {quote}", True, quote in report,
              quote in report)

    # --- business-intelligence exports -------------------------------------
    BI = ROOT / "Data" / "BI"
    manifest = pd.read_csv(BI / "manifest.csv", encoding="utf-8-sig")
    row_gaps = []
    for _, r in manifest.iterrows():
        p = BI / f"{r['table']}.csv"
        if not p.exists():
            row_gaps.append(f"{r['table']}: missing")
            continue
        n = len(pd.read_csv(p, encoding="utf-8-sig"))
        if n != int(r["rows"]):
            row_gaps.append(f"{r['table']}: {n}!={int(r['rows'])}")
    check("BI manifest row counts", 0, len(row_gaps), len(row_gaps) == 0,
          note="; ".join(row_gaps[:3]))

    rels = pd.read_csv(BI / "relationships.csv", encoding="utf-8-sig")
    orphans = []
    cache = {}

    def load_bi(table):
        if table not in cache:
            cache[table] = pd.read_csv(BI / f"{table}.csv", encoding="utf-8-sig")
        return cache[table]

    for _, r in rels.iterrows():
        child, parent = load_bi(r["from_table"]), load_bi(r["to_table"])
        missing = set(child[r["from_column"]].dropna().unique()) - set(parent[r["to_column"]])
        if missing:
            orphans.append(f"{r['from_table']}.{r['from_column']}: {len(missing)}")
    check("BI foreign keys resolve", 0, len(orphans), len(orphans) == 0,
          note="; ".join(orphans[:3]))

    ffr = load_bi("fact_forecast_results")
    check("BI forecast rows match log", len(log), len(ffr), len(ffr) == len(log))
    check("BI forecast errors identical to log", 0.0,
          f"{float((ffr['error'].to_numpy() - log['error'].to_numpy()).__abs__().max()):.2e}",
          near(np.abs(ffr["error"].to_numpy() - log["error"].to_numpy()).max(), 0.0, 1e-12))

    bi_board = load_bi("fact_scoreboard")
    model_map = load_bi("dim_model").set_index("model_key")["model"]
    bi_board["model"] = bi_board["model_key"].map(model_map)
    bi_mae = bi_board.set_index(["horizon_key", "model"])["mae"]
    src_mae = board.set_index(["horizon", "model"])["MAE"]
    joined = pd.concat([bi_mae, src_mae], axis=1).dropna()
    check("BI scoreboard MAE matches source", 0, len(joined),
          len(joined) == len(src_mae) and np.allclose(joined.iloc[:, 0], joined.iloc[:, 1],
                                                     atol=1e-12))

    bi_infl = load_bi("fact_inflation_monthly")
    in_span = bi_infl[bi_infl["date_key"] >= 199901]
    check("BI non-food 57-month gap preserved", 57,
          int(in_span["nonfood_inflation_yoy"].isna().sum()),
          int(in_span["nonfood_inflation_yoy"].isna().sum()) == 57)

    bi_val = pd.read_csv(BI / "_validation.csv", encoding="utf-8-sig")
    n_bad = int((bi_val["verdict"] == "FAIL").sum())
    check("BI validation report clean", 0, n_bad, n_bad == 0, note=f"{len(bi_val)} checks")

    academic = (DOCS / "Academic_Report.md").read_text(encoding="utf-8")
    for quote in ["1.529", "1.610", "0.354", "0.830", "45.5%", "0.658", "63.0", "54.1",
                  "7,290", "0.9834"]:
        check(f"academic report quotes verified value {quote}", True, quote in academic,
              quote in academic)
    check("academic report states the benchmark result honestly", True,
          "no model beats persistence with" in academic.lower()
          or "No model beats persistence with" in academic,
          "benchmark statement present")

    guide = (DOCS / "PowerBI_Implementation_Guide.md").read_text(encoding="utf-8")
    check("BI guide states no .pbix exists", True, "No `.pbix` file exists" in guide,
          "disclaimer present")
    check("BI guide documents the project as-is, no invented artifact", True,
          ".pbix` file" in guide and "Power BI Desktop is not installed" in guide,
          "limitation stated")

    # --- write and report ---------------------------------------------------
    out = pd.DataFrame(checks)
    out.to_csv(PROCESSED / "verification_results.csv", index=False, encoding="utf-8-sig")

    width = max(len(c["check"]) for c in checks)
    for c in checks:
        status = c["verdict"]
        line = f"{status}  {c['check']:<{width}}  expected={c['expected']!s:<26} actual={c['actual']!s}"
        if c["note"]:
            line += f"  [{c['note']}]"
        print(line)

    failed = int((out["verdict"] == "FAIL").sum())
    print(f"\n{len(out) - failed} passed, {failed} failed")
    print(f"written {(PROCESSED / 'verification_results.csv').relative_to(ROOT)}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
