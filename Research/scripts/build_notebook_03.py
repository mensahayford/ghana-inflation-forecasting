"""Build Notebooks/03_validation_and_coverage.ipynb using nbformat."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s))


def code(s):
    cells.append(nbf.v4.new_code_cell(s))


md("""# 03 - Validation, Coverage and Data-Quality Evidence

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Stage:** Dataset research, acquisition and feasibility assessment (no modelling)

## Purpose
This notebook tests the assembled panel and produces the evidence used in
`Documentation/Data_Quality_Report.md` and `Documentation/Integration_Feasibility.md`:

1. structural integrity (duplicate months, date continuity, impossible values);
2. cross-source validation wherever two official sources overlap;
3. proof that the GSS non-food block is unusable from 2021M01, and a validated
   reconstruction that is stored **separately** (never merged silently);
4. missingness and coverage evidence (tables and figures).

**Inputs** (all produced by notebooks 01-02, raw files never modified)
- `Data/Processed/ghana_monthly_analysis_panel.csv`
- `Data/Processed/cpi_monthly.csv`
- `Data/Processed/BoG_Summary_Nov2026_price_table.csv`
- `Data/Processed/BoG_Summary_Nov2026_rates_money.csv`
- `Data/Raw/*` (read-only)

**Outputs**
- `Data/Processed/validation_checks.csv`
- `Data/Processed/nonfood_reconstruction_derived.csv`
- `Documentation/figures/coverage_timeline.png`
- `Documentation/figures/missingness_heatmap.png`
- `Documentation/figures/nonfood_defect.png`
""")

code("""import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)

ROOT = Path.cwd().parent if Path.cwd().name == "Notebooks" else Path.cwd()
RAW = ROOT / "Data" / "Raw"
PROCESSED = ROOT / "Data" / "Processed"
FIGDIR = ROOT / "Documentation" / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

panel = pd.read_csv(PROCESSED / "ghana_monthly_analysis_panel.csv", parse_dates=["date"]).set_index("date")
panel.index = panel.index.to_period("M")
cpi = pd.read_csv(PROCESSED / "cpi_monthly.csv", parse_dates=["date"]).set_index("date")
cpi.index = cpi.index.to_period("M")

print("panel:", panel.shape, panel.index.min(), "->", panel.index.max())
print("cpi  :", cpi.shape, cpi.index.min(), "->", cpi.index.max())
checks = []

def record(name, detail, verdict):
    checks.append({"check": name, "detail": detail, "verdict": verdict})
    print(f"[{verdict:6s}] {name}: {detail}")
""")

md("""## 1. Structural integrity

The panel must contain exactly one row per calendar month, in order, with no duplicate months
and no impossible values (non-positive price indices, exchange rates or money stock).""")

code("""expected = pd.period_range(panel.index.min(), panel.index.max(), freq="M")
record("monthly continuity",
       f"{len(panel)} rows for {len(expected)} expected months",
       "PASS" if len(panel) == len(expected) and (panel.index == expected).all() else "FAIL")
record("duplicate months", f"{int(panel.index.duplicated().sum())} duplicates",
       "PASS" if not panel.index.duplicated().any() else "FAIL")
record("index sorted", str(panel.index.is_monotonic_increasing),
       "PASS" if panel.index.is_monotonic_increasing else "FAIL")

positive = ["cpi_all_index", "cpi_food_index", "cpi_nonfood_index",
            "ppi_all_index", "fx_usdghs_avg", "fx_usdghs_eop", "m2_level_ghc"]
bad = {c: int((panel[c] <= 0).sum()) for c in positive if (panel[c] <= 0).sum()}
record("strictly positive level series", str(bad) if bad else "no non-positive values",
       "PASS" if not bad else "FAIL")

rate_cols = ["headline_inflation_yoy", "food_inflation_yoy", "nonfood_inflation_yoy",
             "ppi_inflation_yoy", "policy_rate", "tbill_91d"]
rng = panel[rate_cols].agg(["min", "max"]).T.round(2)
print(rng.to_string())
record("rates within plausible bounds",
       f"min {rng['min'].min()}, max {rng['max'].max()}",
       "PASS" if rng["min"].min() > -60 and rng["max"].max() < 130 else "REVIEW")

record("no infinite values", f"{int(np.isinf(panel.select_dtypes('number').to_numpy()).sum())} found",
       "PASS" if not np.isinf(panel.select_dtypes("number").to_numpy()).any() else "FAIL")
""")

md("""## 2. Cross-source validation

Where two independent official sources cover the same months, the overlap is compared directly.
A series may only be extended with a second source if the overlap agrees.

| Series | Source A | Source B | Overlap |
|---|---|---|---|
| Headline CPI / inflation | GSS StatsBank | BoG Summary Nov-2026 | 2025M10-2026M01 |
| Food CPI / inflation | GSS StatsBank | BoG Summary Nov-2026 | 2025M10-2026M01 |
| Non-food CPI | GSS StatsBank | BoG Summary Nov-2026 | 2025M10-2026M01 (GSS defective) |
| Monetary policy rate | BoG MPC decision table | BoG Summary Nov-2026 | 2025M10-2026M10 |
| GHS/USD monthly average | GSS StatsBank | BoG portal | 2019M01-2024M08 |
| 91-day T-bill | GSS StatsBank | BoG Summary Nov-2026 | **none** |
| Broad money M2 | GSS StatsBank | BoG Summary Nov-2026 | **none** |""")

code("""bog = pd.read_csv(PROCESSED / "BoG_Summary_Nov2026_price_table.csv")
bog["period"] = pd.to_datetime(bog["month"], format="%Y:%m").dt.to_period("M")
bogw = bog.pivot_table(index="period", columns=["group", "series"], values="value")

raw_cpi = pd.read_csv(RAW / "GSS_CPI_StatsBank_full_1998_2026.csv", encoding="cp1252", na_values=[".."])
raw_cpi["period"] = pd.to_datetime(raw_cpi["Month"], format="%YM%m").dt.to_period("M")
raw_cpi["v"] = pd.to_numeric(raw_cpi["All sources"], errors="coerce")

def raw_series(indicator, product):
    s = (raw_cpi[(raw_cpi.Indicator == indicator) & (raw_cpi.Product == product)]
         .set_index("period")["v"].sort_index())
    assert not s.index.duplicated().any(), product
    return s

pairs = [
    ("headline CPI index", raw_series("Consumer Price Index", "All products"),
     bogw[("cpi_index", "All Consumer Prices")]),
    ("food CPI index", raw_series("Consumer Price Index", "Food"),
     bogw[("cpi_index", "Food Prices")]),
    ("headline inflation y/y", raw_series("Year-on-year inflation (%)", "All products"),
     bogw[("inflation_yoy", "All Consumer Prices")]),
    ("food inflation y/y", raw_series("Year-on-year inflation (%)", "Food"),
     bogw[("inflation_yoy", "Food Prices")]),
]
for name, a, b in pairs:
    ov = pd.concat({"a": a, "b": b}, axis=1).dropna()
    d = (ov.a - ov.b).abs().max()
    record(f"overlap: {name}", f"{len(ov)} months, max |diff| = {d:.4f}",
           "PASS" if len(ov) >= 4 and d <= 0.05 else "FAIL")

gss_nf_index = raw_series("Consumer Price Index", "Non-food")
gss_nf_yoy = raw_series("Year-on-year inflation (%)", "Non-food")
ov = pd.concat({"a": gss_nf_index, "b": bogw[("cpi_index", "Non-Food Prices")]}, axis=1).dropna()
record("overlap: non-food CPI index (raw GSS)",
       f"{len(ov)} months, max |diff| = {(ov.a - ov.b).abs().max():.1f} index points",
       "CONFIRMED DEFECT" if (ov.a - ov.b).abs().max() > 1 else "PASS")
ov = pd.concat({"a": gss_nf_yoy, "b": bogw[("inflation_yoy", "Non-Food Prices")]}, axis=1).dropna()
record("overlap: non-food inflation y/y (raw GSS)",
       f"{len(ov)} months, max |diff| = {(ov.a - ov.b).abs().max():.1f} pp",
       "CONFIRMED DEFECT" if (ov.a - ov.b).abs().max() > 1 else "PASS")

# Monetary policy rate: the panel series vs the same rate printed in the Summary PDF
rates = pd.read_csv(PROCESSED / "BoG_Summary_Nov2026_rates_money.csv")
rates["period"] = pd.to_datetime(rates["month"], format="%Y:%m").dt.to_period("M")
rates = rates.set_index("period")
ov = pd.concat({"a": panel["policy_rate"], "b": rates["mpr"]}, axis=1).dropna()
record("overlap: monetary policy rate",
       f"{len(ov)} months, max |diff| = {(ov.a - ov.b).abs().max():.2f}",
       "PASS" if (ov.a - ov.b).abs().max() <= 0.01 else "FAIL")

# Exchange rate: GSS vs BoG portal monthly average
fx = pd.read_csv(RAW / "GSS_ExchangeRates_StatsBank_1972_2024.csv", encoding="cp1252", na_values=[".."])
fx["period"] = pd.to_datetime(fx["Month"], format="%YM%m").dt.to_period("M")
gss_fx = fx.set_index("period")["Interbank Exchange Rate US Dollar (USD)"].sort_index()
bog_fx = pd.read_csv(RAW / "BoG_Exchange_Rates_monthly.csv", dtype=str)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
bog_fx["m"] = bog_fx["Month"].map(MONTHS)
bog_fx["period"] = pd.to_datetime(dict(year=bog_fx.Year.astype(int), month=bog_fx.m, day=1)).dt.to_period("M")
bog_fx["val"] = pd.to_numeric(bog_fx["Value"], errors="coerce")
bog_avg = (bog_fx[bog_fx.Variable.str.contains("Month Average") &
                  bog_fx.Variable.str.contains("US$", regex=False)]
           .set_index("period")["val"].sort_index())
ov = pd.concat({"a": gss_fx, "b": bog_avg}, axis=1).dropna()
record("overlap: GHS/USD monthly average",
       f"{len(ov)} months, max |diff| = {(ov.a - ov.b).abs().max():.4f} GHS",
       "PASS" if (ov.a - ov.b).abs().max() <= 0.05 else "FAIL")
""")

md("""### Series with no overlap: the extension cannot be overlap-validated

The GSS interest-rate and monetary tables end in 2024M07; the BoG Summary begins in 2025M10.
There is therefore **no month covered by both sources** for the 91-day bill and M2. These
extensions are documented as *unvalidated by overlap* and are checked only for level continuity
and unit consistency below.""")

code("""gss_ir = pd.read_csv(RAW / "GSS_InterestRates_StatsBank_1971_2024.csv", encoding="cp1252", na_values=[".."])
gss_ir["period"] = pd.to_datetime(gss_ir["Month"], format="%YM%m").dt.to_period("M")
gss_ir = gss_ir.set_index("period").sort_index()
gss_tbill = gss_ir["Treasury bill rate (91-day)"]
gss_m2 = pd.read_csv(RAW / "GSS_Monetary_StatsBank_1999_2024.csv", encoding="cp1252", na_values=[".."])
gss_m2["period"] = pd.to_datetime(gss_m2["Month"], format="%YM%m").dt.to_period("M")
gss_m2 = gss_m2.set_index("period")["Broad money (M2)"].sort_index()

ov_tb = pd.concat({"gss": gss_tbill, "bog": rates["tbill_91d"]}, axis=1).dropna()
ov_m2 = pd.concat({"gss": gss_m2, "bog": rates["m2_billion_ghc"]}, axis=1).dropna()
record("overlap: 91-day T-bill", f"{len(ov_tb)} common months -> cannot be validated",
       "NO OVERLAP")
record("overlap: broad money M2", f"{len(ov_m2)} common months -> cannot be validated",
       "NO OVERLAP")

print()
print("Level continuity around the join (91-day bill, %):")
print(gss_tbill.loc["2024-01":"2024-07"].round(2).to_string())
print(rates["tbill_91d"].head(3).to_string())
print()
print("Level continuity around the join (M2, GHS billion):")
print((gss_m2.loc["2024-01":"2024-07"] / 1e9).round(1).to_string())
print(rates["m2_billion_ghc"].head(3).to_string())
""")

md("""The M2 level is continuous across the join (about 240bn GHS in 2024M07 rising to 282.5bn in
2025M10), which confirms that the BoG Summary column is in **billions of Ghana cedis** while the
GSS column is in **cedis**. The 91-day bill falls from about 25% to 10.6%, consistent with the
monetary-policy easing recorded in the MPC table (27.0% -> 21.5%), so the level is plausible but
formally unvalidated.""")

md("""## 3. The GSS non-food block is unusable from 2021M01

Two independent defects are demonstrated:

1. **The index is duplicated.** From 2021M01 the GSS non-food CPI index equals the food index
   in every month (within 0.1 index point), although the published year-on-year rates differ.
2. **The published rate cannot be reconciled with the published headline and food rates.**
   Headline inflation is a weighted average of food and non-food inflation. Using the food
   weight estimated on 2019-2020 (where the GSS non-food series is still coherent), the implied
   non-food rate departs from the published one from 2021M02 onward, by up to 21 percentage
   points. (2021M01 itself is still coherent, but its index level is already duplicated, so the
   whole block from 2021M01 is excluded.)

The same identity reproduces the Bank of Ghana's non-food rates to within 0.1pp, which confirms
the reconstruction is sound and that the GSS column is the defective one.""")

code("""idx = pd.concat({"food": raw_series("Consumer Price Index", "Food"), "nonfood": gss_nf_index}, axis=1)
dupe = idx.loc["2021-01":"2026-01"].dropna()
same = (dupe.food - dupe.nonfood).abs().le(0.15)
print("months 2021M01-2026M01 where the food and non-food indices agree to 0.15 point:",
      int(same.sum()), "of", len(dupe))
record("non-food index duplicated from food",
       f"{int(same.sum())}/{len(dupe)} months 2021M01-2026M01 within 0.15 index point",
       "CONFIRMED DEFECT")

h = cpi["headline_inflation_yoy"]
f = cpi["food_inflation_yoy"]
n_pub = gss_nf_yoy

# Food weight from the 2019-2020 window, where all three series are coherent
fit = pd.concat({"h": h, "f": f, "n": n_pub}, axis=1).loc["2019-01":"2020-12"].dropna()
w = float(((fit.f - fit.n) * (fit.h - fit.n)).sum() / ((fit.f - fit.n) ** 2).sum())
implied = (h - w * f) / (1 - w)
resid = (implied - n_pub).loc["2019-01":"2020-12"].dropna()
print(f"estimated food weight (2019-2020): {w:.4f}")
print(f"in-sample residual: mean {resid.mean():.3f}, sd {resid.std():.3f}, max |e| {resid.abs().max():.3f}")
record("weighted-average identity holds 2019-2020",
       f"food weight {w:.3f}, max |residual| {resid.abs().max():.2f} pp",
       "PASS" if resid.abs().max() < 0.5 else "REVIEW")

gap = pd.period_range("2021-01", "2025-09", freq="M")
dev = (implied - n_pub).loc[gap]
print()
print("Deviation between published non-food and the implied rate, 2021M01-2025M09:")
print(dev.describe().round(2).to_string())
record("published non-food rate inconsistent with headline and food",
       f"max deviation {dev.abs().max():.1f} pp, mean {dev.mean():.1f} pp",
       "CONFIRMED DEFECT")

# Out-of-sample validation of the reconstruction against the BoG republication
bog_nf = bogw[("inflation_yoy", "Non-Food Prices")]
oos = pd.concat({"derived": implied, "bog": bog_nf}, axis=1).dropna()
max_oos = float((oos.derived - oos.bog).abs().max())
print()
print("Out-of-sample check of the reconstruction against the BoG republication:")
print(oos.assign(diff=oos.derived - oos.bog).round(2).to_string())
record("reconstruction matches BoG non-food rates",
       f"{len(oos)} months, max |diff| = {max_oos:.2f} pp",
       "PASS" if max_oos < 0.5 else "FAIL")
""")

code("""derived = pd.DataFrame({
    "month": gap.astype(str),
    "nonfood_inflation_yoy_derived": implied.loc[gap].round(2).values,
})
derived["method"] = (f"headline = {w:.4f}*food + (1-{w:.4f})*non-food; "
                     "food weight estimated on 2019M01-2020M12")
derived["status"] = (f"DERIVED - not an official observation; "
                     f"validated out-of-sample against BoG to {max_oos:.2f}pp")
derived.to_csv(PROCESSED / "nonfood_reconstruction_derived.csv", index=False, encoding="utf-8-sig")
print(derived.head(3).to_string(index=False))
print("...")
print(derived.tail(3).to_string(index=False))
print("saved", (PROCESSED / "nonfood_reconstruction_derived.csv").relative_to(ROOT))
""")

code("""fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(h.index.to_timestamp(), h.values, label="Headline inflation", lw=1.6, color="black")
ax.plot(f.index.to_timestamp(), f.values, label="Food inflation", lw=1.2, color="tab:green")
ax.plot(n_pub.index.to_timestamp(), n_pub.values, label="Non-food inflation (published, GSS)", lw=1.2,
        color="tab:red")
ax.plot(gap.to_timestamp(), implied.loc[gap].values, label="Non-food inflation (implied by identity)",
        lw=1.2, ls="--", color="tab:blue")
ax.axvspan(pd.Timestamp("2021-01-01"), pd.Timestamp("2025-09-30"), color="grey", alpha=0.12)
ax.text(pd.Timestamp("2021-03-01"), 60, "GSS non-food block\\nunusable (2021M01-2025M09)",
        fontsize=8, color="dimgrey")
ax.set_ylim(0, 68)
ax.set_title("Ghana inflation: published non-food rate vs the rate implied by headline and food")
ax.set_ylabel("percent, year-on-year")
ax.legend(fontsize=8, loc="upper left")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(FIGDIR / "nonfood_defect.png", dpi=150)
plt.show()
print("saved", (FIGDIR / "nonfood_defect.png").relative_to(ROOT))
""")

md("""## 4. Missingness

The table lists every gap, and the heatmap shows where the gaps sit in time. No gap is filled.""")

code("""def missing_blocks(s):
    mask = s.isna()
    out, start, prev = [], None, None
    for p, m in mask.items():
        if m and start is None:
            start = p
        if (not m) and start is not None:
            out.append(f"{start}..{prev}")
            start = None
        prev = p
    if start is not None:
        out.append(f"{start}..{prev}")
    return out

rows = []
for c in panel.columns:
    rows.append({
        "column": c,
        "n_obs": int(panel[c].notna().sum()),
        "n_missing": int(panel[c].isna().sum()),
        "pct_missing": round(panel[c].isna().mean() * 100, 1),
        "first": str(panel[c].first_valid_index()),
        "last": str(panel[c].last_valid_index()),
        "missing_blocks": "; ".join(missing_blocks(panel[c])),
    })
miss = pd.DataFrame(rows)
miss.to_csv(PROCESSED / "panel_missingness.csv", index=False, encoding="utf-8-sig")
print(miss.to_string(index=False))
""")

code("""mat = panel.notna().T.astype(int)
fig, ax = plt.subplots(figsize=(12, 5))
ax.imshow(mat.values, aspect="auto", cmap="Greys", interpolation="nearest",
          extent=[0, len(panel), len(mat), 0])
ax.set_yticks(np.arange(len(mat)) + 0.5)
ax.set_yticklabels(mat.index, fontsize=7)
ticks = [i for i, p in enumerate(panel.index) if p.month == 1 and p.year % 2 == 0]
ax.set_xticks(ticks)
ax.set_xticklabels([str(panel.index[i].year) for i in ticks], fontsize=7)
ax.set_title("Data availability by series (dark = observed, light = missing)")
fig.tight_layout()
fig.savefig(FIGDIR / "missingness_heatmap.png", dpi=150)
plt.show()
print("saved", (FIGDIR / "missingness_heatmap.png").relative_to(ROOT))
""")

md("""## 5. Coverage timeline

Each bar spans the months in which a series is observed; breaks inside a bar are genuine gaps.""")

code("""def spans(s):
    mask = s.notna().values
    idx = s.index
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None:
            start = idx[i]
        if (not m) and start is not None:
            out.append((start, idx[i - 1]))
            start = None
    if start is not None:
        out.append((start, idx[-1]))
    return out

cols = [c for c in panel.columns]
fig, ax = plt.subplots(figsize=(12, 6))
for i, c in enumerate(cols):
    for a, b in spans(panel[c]):
        ax.hlines(i, a.to_timestamp(), (b + 1).to_timestamp(), lw=7, color="tab:blue")
ax.set_yticks(range(len(cols)))
ax.set_yticklabels(cols, fontsize=8)
ax.invert_yaxis()
ax.set_xlim(pd.Timestamp("1997-06-01"), pd.Timestamp("2027-04-01"))
ax.grid(axis="x", alpha=0.3)
ax.set_title("Observation coverage by series, 1998M01-2026M10")
fig.tight_layout()
fig.savefig(FIGDIR / "coverage_timeline.png", dpi=150)
plt.show()
print("saved", (FIGDIR / "coverage_timeline.png").relative_to(ROOT))
""")

md("""## 6. Internal consistency of the primary target

The published year-on-year inflation rate must be reproducible from the CPI index (to rounding),
and the month-on-month rate must be consistent with the index as well. This confirms that the
index and the rates describe the same price series.""")

code("""chk = pd.DataFrame({
    "published_yoy": h,
    "implied_yoy": ((cpi["cpi_all_index"] / cpi["cpi_all_index"].shift(12) - 1) * 100).round(1),
    "published_mom": cpi["headline_inflation_mom"],
    "implied_mom": (cpi["cpi_all_index"].pct_change() * 100).round(1),
}).dropna()
d_yoy = (chk.published_yoy - chk.implied_yoy).abs()
d_mom = (chk.published_mom - chk.implied_mom).abs()

modern = chk.index.year >= 2006
early = ~modern
print(f"2006-2026  y/y: max |diff| {d_yoy[modern].max():.2f} pp, "
      f"{(d_yoy[modern] <= 0.2).mean() * 100:.1f}% within 0.2pp")
print(f"1999-2005  y/y: max |diff| {d_yoy[early].max():.2f} pp, "
      f"{(d_yoy[early] <= 0.2).mean() * 100:.1f}% within 0.2pp")
print(f"2006-2026  m/m: max |diff| {d_mom[modern].max():.2f} pp, "
      f"{(d_mom[modern] <= 0.2).mean() * 100:.1f}% within 0.2pp")
record("headline y/y reproducible from the CPI index (2006-2026)",
       f"max |diff| {d_yoy[modern].max():.2f} pp, consistent with 1-decimal index rounding",
       "PASS" if d_yoy[modern].max() <= 0.6 else "REVIEW")
record("headline y/y reproducible from the CPI index (1999-2005)",
       f"max |diff| {d_yoy[early].max():.2f} pp (historical index splice points)",
       "REVIEW" if d_yoy[early].max() > 0.6 else "PASS")
record("headline m/m reproducible from the CPI index (2006-2026)",
       f"max |diff| {d_mom[modern].max():.2f} pp",
       "PASS" if d_mom[modern].max() <= 0.6 else "REVIEW")

ppi = pd.read_csv(RAW / "GSS_PPI_StatsBank_2006_2026.csv", encoding="cp1252", na_values=[".."])
ppi["period"] = pd.to_datetime(ppi["Month"], format="%YM%m").dt.to_period("M")
ppi = ppi.set_index("period").sort_index()
p_yoy = ppi["Year-on-year PPI change (%) All industries"]
p_imp = (ppi["Producer Price Index All industries"].pct_change(12) * 100).round(1)
d_ppi = (p_yoy - p_imp).abs().dropna()
print(f"PPI y/y   : max |diff| {d_ppi.max():.2f} pp, "
      f"{(d_ppi <= 0.2).mean() * 100:.1f}% within 0.2pp")
record("PPI y/y reproducible from the PPI index",
       f"max |diff| {d_ppi.max():.2f} pp, consistent with 1-decimal index rounding",
       "PASS" if round(d_ppi.max(), 1) <= 0.6 else "REVIEW")
""")

md("""## 7. Save the validation register

Every check above is written to `Data/Processed/validation_checks.csv`, which is the audit trail
behind the data-quality report.""")

code("""vdf = pd.DataFrame(checks)
vdf.to_csv(PROCESSED / "validation_checks.csv", index=False, encoding="utf-8-sig")
print(vdf.to_string(index=False))
print()
print("PASS:", int((vdf.verdict == "PASS").sum()),
      "| REVIEW:", int((vdf.verdict == "REVIEW").sum()),
      "| FAIL:", int((vdf.verdict == "FAIL").sum()),
      "| other:", int(len(vdf) - vdf.verdict.isin(["PASS", "REVIEW", "FAIL"]).sum()))
""")

md("""## 8. What this evidence supports

* The primary target (monthly headline inflation, 1999M01-2026M10, 334 observations) is
  internally consistent, continuous, and confirmed by two independent official sources where
  they overlap.
* Exchange rate, policy rate, T-bill, M2 and PPI are available monthly with documented gaps.
* Non-food inflation is only usable outside 2021M01-2025M09 unless the derived reconstruction is
  accepted by the supervisor; it is stored separately for that decision.
* Nothing has been interpolated, back-filled or synthesised in the analysis panel.
""")

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, "Notebooks/03_validation_and_coverage.ipynb")
print("written", len(cells), "cells")
