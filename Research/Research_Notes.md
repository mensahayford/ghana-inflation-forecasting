# Research Notes

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Purpose:** the investigation narrative - what was tried, what failed, what was learned, and why the
final data decisions were taken. The formal deliverables are in `Documentation/`; this file records
the *path* taken to reach them, so that the reasoning can be reconstructed and defended.

**Period covered:** 2026-11-30 to 2026-12-01
**Scope:** dataset discovery, acquisition, validation. No modelling.

---

## 1. Starting point: where does Ghana publish monthly inflation?

The research question requires monthly headline inflation from an official Ghanaian source. The
source priority in `AGENTS.md` puts the Ghana Statistical Service first, then the Bank of Ghana.

### 1.1 The GSS website is a dead end for data files

The obvious approach is to browse `statsghana.gov.gh` and download the CPI release files. That does
not work:

| Attempted location | Result |
|---|---|
| `www.statsghana.gov.gh/gssmain/...` (legacy file paths) | HTTP 404 |
| `www.statsghana.gov.gh/docfiles/CPI/...` (legacy PDF paths) | HTTP 404 |
| Current GSS CPI landing pages | News stubs and press-release text; no attached data files |
| GSS "downloads" / publication indexes | Links resolve to the same stubs or to 404 |

**Conclusion:** the public GSS website is a communications channel, not a data channel. A search
result or a page title is not proof that a dataset is downloadable, which is exactly the trap
`AGENTS.md` §7 warns about.

### 1.2 The GSS StatsBank PxWeb API is the real data channel

The GSS runs a Statistics Bank ("StatsBank") powered by PxWeb, the same engine used by Statistics
Sweden and many national statistics offices. Its API root is:

```
https://statsbank.statsghana.gov.gh/api/v1/en
```

`GET` on the root returns a list of databases. `GET` on a folder returns a list of sub-folders and
tables with an `updated` timestamp. `GET` on a table returns variable metadata (codes and the full
list of values). `POST` with a JSON selection returns the data.

The five tables needed were located at:

| Series | Path |
|---|---|
| CPI and inflation | `Macroeconomic Indicators/Prices and Inflation/cpi.px` |
| Producer Price Index | `Macroeconomic Indicators/Prices and Inflation/ppi.px` |
| Exchange rates | `Macroeconomic Indicators/External Sector/exchange_rates.px` |
| Interest rates | `Macroeconomic Indicators/Monetary and Financial Sector/interest.px` |
| Monetary data | `Macroeconomic Indicators/Monetary and Financial Sector/monetary.px` |

The `updated` timestamps are themselves evidence and were recorded:

| Table | Updated | Newest month |
|---|---|---|
| `cpi.px` | 2026-02-05 | 2026M01 |
| `ppi.px` | 2026-11-18 | 2026M10 |
| `exchange_rates.px` | 2024-09-16 | 2024M08 |
| `interest.px` | 2024-09-16 | 2024M07 |
| `monetary.px` | 2024-09-16 | 2024M07 |

This explains an apparent contradiction: the current date is 2026-12-01, yet GSS CPI ends at
2026M01. The table has not been refreshed since February 2026 (and the StatsBank carries a GSS
"maintenance mode" notice). It is not a download error and it is not a coverage gap in our work - it
is the current state of the official source, and it is documented as such.

`Research/scripts/pxweb_download.py` performs the POST and writes the response bytes **unmodified**,
so the raw files are exactly what GSS served.

---

## 2. Extending CPI beyond 2026M01: the Bank of Ghana Summary

Because GSS CPI stops at 2026M01 but PPI reaches 2026M10, the Bank of Ghana must publish something
more recent. It does: the monthly **Summary of Economic and Financial Data**, a rolling 13-month
statistical bulletin that republishes GSS price data alongside BoG's own monetary and interest-rate
series.

The November 2026 issue was downloaded from:

```
https://www.bog.gov.gh/wp-content/uploads/2026/11/Summary-of-Economic-and-Financial-Data-November-2026-1.pdf
```

HTTP 200, `application/pdf`, 1,201,990 bytes (re-verified 2026-12-01). The page at
`https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/` lists the archive;
note that the November 2026 data file and the November 2026 *chart* file have different names
(`...-Data-November-2026-1.pdf` vs `...-Chart-November-2026-1.pdf`), and the September and July
issues use a different suffix pattern. URL construction cannot be guessed; the listing page must be
read each time.

### 2.1 Parsing the PDF

`pypdf` is not installed in the Anaconda base environment, so text extraction was done once from the
separate `C:\Python314` interpreter and the result saved to
`Data/Reference/BoG_Summary_Nov2026_text.txt`. Two parsers then work on that text:

* `parse_bog_summary.py` → 117 rows (13 months x 9 price series: CPI index, y/y inflation and m/m
  inflation for all products, food and non-food).
* `parse_bog_rates_money.py` → 13 rows (MPR, 91-day bill, M2 in GHS billion).

Because the parsed CSVs are stored in `Data/Processed/`, the notebooks never need `pypdf`. This was a
deliberate choice: it keeps the analysis reproducible in the environment the user mandated, without
installing anything (`DECISIONS.md` D-013).

### 2.2 The overlap test that licenses the extension

The Summary covers 2025M10-2026M10; GSS covers up to 2026M01. Four months overlap. The test is
simple and decisive:

| Series | Common months | Max absolute difference |
|---|---|---|
| Headline CPI index | 4 | **0.0000** |
| Food CPI index | 4 | **0.0000** |
| Headline inflation y/y | 4 | **0.0000** |
| Food inflation y/y | 4 | **0.0000** |

Exact agreement in four independent months across two publications is strong evidence that the BoG
republication is a faithful copy of the GSS release. The extension to 2026M10 is therefore licensed
(`DECISIONS.md` D-004).

**Counter-example that proves the test has teeth:** the same overlap test on the *non-food* series
fails badly (56.5 index points, 8.6 pp). That failure is not a BoG error - it is the GSS defect
described in section 5.

---

## 3. The Bank of Ghana portal: a filter trap

`https://www.bog.gov.gh/economic-data/` looks like a proper statistical database. It is, but the
pages render WordPress `wpDataTables` with **server-side processing**, and the server applies a
default period filter. Scraping the rendered HTML therefore returns a window, not the history.

What was actually returned:

| Page | Variables | Range returned | Problem |
|---|---|---|---|
| `/economic-data/exchange-rate/` | 6 | 2019-2026 | Should go back much further |
| `/economic-data/interest-rates/` | 13 | 1971-2023 **plus a `Year = 0` block** | The year-0 block duplicates 2022 |
| `/economic-data/monetary-survey/` | 18 | 2000-2023 | Truncated |

`Research/scripts/bog_table.py` extracts the table id and the `wdtNonceFrontendServerSide` nonce from
the page, then POSTs to `admin-ajax.php?action=get_wdtable&table_id=...` and paginates through every
row. The untouched JSON is kept next to a long-format CSV.

**Decision:** the portal is used for **validation** and for one **extension** (the exchange rate),
never as the long-history source. The GSS StatsBank tables, which do return the full history, are the
long-history source. If this distinction is lost, a future analyst will "discover" that Ghanaian
interest rates start in 1971 on one page and 2019 on another and will not know which to trust.

The `Year = 0` block is worth a note: it is a data-entry artefact in the source, not something we
introduced. It duplicates 2022 and was excluded. It is recorded in the quality report rather than
silently dropped, because a reader who re-downloads the table will see it too.

### 3.1 Exchange rate: the one clean portal success

The GSS exchange-rate table stops at 2024M08. The BoG portal's "Month Average" USD series overlaps
GSS in **68 months** (2019M01-2024M08) with a **maximum difference of 0.01 GHS**. That is
rounding-level agreement, so the portal average is a legitimate continuation
(`DECISIONS.md` D-009).

The "End Period" series has no GSS counterpart at all, so `fx_usdghs_eop` exists only from 2019M01.
It is kept because it is genuinely useful for some model specifications, but it is clearly flagged
as short.

---

## 4. The policy rate: two conventions, one instrument, and an older instrument

### 4.1 The GSS column starts in 1971 but is not the MPC rate

`GSS_InterestRates_StatsBank_1971_2024.csv` has a column literally named "Monetary policy rate" with
values from 1971. Taken at face value, this would give a policy-rate feature covering the whole
panel.

It cannot be used that way. Before the MPC was established (2002), Ghanaian monetary policy operated
through the rediscount rate, the bank rate and the prime rate. Those are different instruments with
different transmission mechanisms. Concatenating them onto the MPC series would create a variable
that changes definition mid-sample - a classic silent error.

**Decision:** `policy_rate` = BoG MPC decisions only, from 2002M11. The GSS column is retained as
`policy_rate_gss_legacy` for reference and is excluded from any modelling use (`DECISIONS.md` D-007).

### 4.2 The two series disagree in exactly the months they should

Comparing the GSS column with the BoG MPC table over 261 common months:

* **252 months identical** (96.6%).
* **9 months differ** by 1-3 pp: 2002M11, 2002M12, 2005M03, 2005M04, 2007M10, 2013M04, 2015M07,
  2018M03, 2018M04.

Every one of those is a month in which the policy rate changed mid-month. GSS dates the new rate to
the **start** of the month; the MPC table dates it to the **effective date**, which for a monthly
series resolves to **month end**. This is a timing convention, not a data error, and the size of the
disagreement (1-3 pp, only in change months) is exactly what that explanation predicts. It is
recorded as a convention difference, not as a validation failure.

### 4.3 Two genuine anomalies in the MPC table

Both were found by looking at the raw rows rather than trusting the table:

**Anomaly 1 - duplicate `Meeting_No` 107.** The table has 133 rows for 132 meetings:

| Meeting_No | MPC_Dates | Effective_Date | Rate |
|---|---|---|---|
| 107 | July 20-22, 2022 | 25 Jul 2022 | 19.0 |
| 107 | August 17, 2022 (Emergency) | 17 Aug 2022 | 22.0 |

This is not a duplication error. 2022 was the crisis year: inflation was accelerating and the MPC held
an emergency meeting in August. A naive `drop_duplicates(subset="Meeting_No")` would have deleted the
22.0% decision and produced a policy-rate series that is wrong for the entire 2022-2023 tightening.
The first panel build did exactly that; it was caught and fixed.

**Anomaly 2 - an impossible effective date.** Meeting 127 is dated "November 24-26, 2025" but carries
the effective date **18 Sep 2025** - before the meeting happened. Two independent checks place the
change in November:

* the BoG Summary shows 21.5% for 2025M10 and 18.0% for 2025M11;
* meeting 126 (17 Sep 2025) already set 21.5%.

So 18.0% took effect at the November meeting. The date was corrected to 26 Nov 2025 and the
correction is printed in notebook 02 rather than applied silently (`DECISIONS.md` D-008).

**Lesson recorded:** de-duplicate on whole rows, never on an ID column whose uniqueness has not been
verified; and always check that an "effective date" is not earlier than the event that produced it.

---

## 5. The non-food investigation: the most important finding

### 5.1 How it was noticed

The first validation pass compared GSS and BoG on the four overlapping months for every series.
Headline and food agreed to 0.0000. Non-food did not: 56.5 index points and 8.6 pp apart. A single
failing series in an otherwise exact match is a strong signal that one source is wrong, not that the
comparison is unfair.

### 5.2 Symptom 1: the index is a copy of the food index

Pulling the raw GSS CPI index for Food and Non-food side by side:

| Month | Food | Non-food | Difference |
|---|---|---|---|
| 2020-11 | 92.3 | 93.5 | -1.2 |
| 2020-12 | 93.7 | 93.9 | -0.2 |
| **2021-01** | **94.8** | **94.8** | **0.0** |
| 2021-02 | 94.8 | 94.8 | 0.0 |
| 2021-06 | 100.2 | 100.2 | 0.0 |

From 2021M01 the two indices are identical in **61 of 61 months** (within 0.15 index point; the two
months that differ do so by 0.1). Two different baskets with different weights cannot have the same
price index for five years. This is a publication/processing defect in the GSS table, most likely a
column-mapping error introduced when the CPI was rebased to 2021 = 100.

### 5.3 Symptom 2: the published rate contradicts GSS's own headline and food rates

Headline inflation is a weighted average of food and non-food inflation:

```
headline_t = w * food_t + (1 - w) * non_food_t
```

The food weight can be recovered from any window where all three series are coherent. Using
2019M01-2020M12 (before the defect), least squares on `headline - non_food = w * (food - non_food)`
gives **w = 0.4311**, and the identity then reproduces the published non-food rate in that window
with a maximum residual of **0.15 pp**. So the identity is valid and the weight is well determined.

Applying the same identity to 2021M01-2025M09, the implied non-food rate differs from the published
GSS non-food rate by **9.0 pp on average and up to 21.0 pp**. The published GSS non-food rate is
therefore inconsistent with the headline and food rates that GSS publishes in the same table.

### 5.4 Independent confirmation from the Bank of Ghana

The decisive test is out-of-sample. The BoG Summary republishes non-food inflation for
2025M10-2026M10 - months the reconstruction never saw. The reconstruction matches BoG to within
**0.36 pp** (median 0.06 pp), while the raw GSS column is wrong by up to 8.6 pp in those same months.

Worked example, 2025M10: headline 8.0%, food 9.5%, **BoG non-food 6.8%**, **GSS non-food -1.8%**.
With w = 0.4311, implied non-food = (8.0 - 0.4311 x 9.5) / 0.5689 = **6.86%**.

Two independent lines of evidence (the identity, and the BoG republication) agree that the GSS column
is the defective one and the reconstruction is sound.

### 5.5 What was done about it

Three options were considered:

| Option | Assessment |
|---|---|
| Use the GSS column anyway | Rejected - it is demonstrably wrong by up to 21 pp |
| Use the reconstruction as if it were data | Rejected - it is not an official observation |
| **Exclude and document** | **Chosen** - non-food is missing 2021M01-2025M09, flagged |

A fourth element was added: the reconstruction is **saved separately** in
`Data/Processed/nonfood_reconstruction_derived.csv`, labelled `DERIVED`, and is **not merged into the
panel**. That way the information is not lost, and the decision about whether to use it belongs to
the supervisor, not to the analyst (`DECISIONS.md` D-005, D-006).

**This is the single most important research finding of the stage.** It is a case where careful
validation prevented a 57-month block of wrong data from entering the analysis, and where the
"obvious" fix (using the published column) would have been the wrong one.

---

## 6. Currency and units: checking a trap instead of assuming

Ghana redenominated the cedi in July 2007 (1 new cedi = 10,000 old cedis). Any Ghanaian nominal
series that spans 2007 must be checked, because a discontinuity there would corrupt every
exchange-rate and money-supply feature.

The check was done from the data, not from documentation:

| Observation | Value | Interpretation |
|---|---|---|
| GHS/USD, 1998M01 | 0.23 | = 2,300 old cedis, the historical rate - so this is new cedis |
| GHS/USD, 2006M12 -> 2008M06 | 0.92 -> 1.01 | Continuous, no 10,000x jump |
| M2, 1999M01 | 325.6 million GHS | = 3.26 trillion old cedis - again new cedis |
| M2, 2006M12 -> 2008M06 | 3.33bn -> 4.84bn | Continuous |

**Conclusion:** GSS StatsBank reports the entire history in new Ghana cedis, so no adjustment is
needed. This is now a documented finding rather than an unexamined assumption
(`Documentation/Integration_Feasibility.md` §2).

The only unit conversion in the project is the BoG Summary M2 column, which is published in **billions**
of cedis and is multiplied by 1e9 once. That the column really is in billions was confirmed by
continuity: 209.1bn GHS in 2024M07 (GSS, converted) -> 282.5bn in 2025M10 (BoG). A cedis-vs-billions
mistake would have shown up as a factor of 1e9 at the join.

---

## 7. Frequency discipline

The intended analysis frequency is monthly. Some attractive indicators exist only quarterly or
annually (GDP, for instance). None was converted. `DECISIONS.md` D-002 records that the panel contains
only natively monthly series, so no observation in the panel is an artefact of resampling.

This is a scope reduction, not an oversight: a monthly forecast model fed by annual data repeated
twelve times has twelve times the observations and none of the information.

---

## 8. Validation as a gate, not a formality

Three notebook runs were needed before the panel was trustworthy, because the first build had real
bugs that only validation exposed:

| Bug | How it was caught | Fix |
|---|---|---|
| `drop_duplicates(subset="Meeting_No")` deleted the August 2022 emergency MPC decision | Comparing the panel policy rate against the MPC table row by row | De-duplicate on exact rows only |
| The non-food exclusion window ended at 2025M09, so defective GSS values re-entered the panel through the merge | Non-food "missing months" count did not match the documented 57 | Extend the exclusion to 2026M01 before merging |
| `str.contains("US$")` treated `$` as a regex anchor and matched nothing | The exchange-rate extension was empty | Use `regex=False` |
| The T-bill/M2 gap report compared against each series' own index, so the 2024M08-2025M09 gap vanished | Reported "missing blocks" did not match the data | Compare against the panel month index |

None of these would have raised an exception. All four would have produced a plausible-looking but
wrong dataset. This is the argument for the validation notebook existing as a separate artefact
rather than as a few `print()` calls.

---

## 9. Reproducibility notes for the next analyst

* **nbconvert exit codes lie.** `jupyter-nbconvert.exe` returns 1 on success in this setup. Check
  `nb_check.py` output (`cells: N errors: 0`) and the `[NbConvertApp] Writing <n> bytes` line.
* **nbconvert fails silently.** On a cell error it writes nothing and leaves the old notebook in
  place. If every cell reports `outputs 0`, a cell raised - re-run without `--inplace` to see the
  traceback.
* **Notebooks are generated.** Edit `Research/scripts/build_notebook_0N.py`, not the `.ipynb` JSON.
* **`pypdf` is not in Anaconda.** Do not install it into the base environment without approval; the
  parsed CSVs already exist.
* **The StatsBank is slow.** Table metadata requests can take tens of seconds; the downloader uses a
  180 s timeout.

---

## 10. What remains genuinely uncertain

1. **Why GSS non-food broke in 2021M01.** The evidence proves *that* it is broken, not *why*. A
   column-mapping error during the 2021 rebase is the most plausible explanation but is unconfirmed.
   If GSS republishes corrected history, the exclusion should be revisited.
2. **Whether the T-bill/M2 extensions are correct.** There is no overlap to test against. Level
   continuity is consistent but is not proof. The BoG Summary archive for 2024M08-2025M09 would
   settle it.
3. **Whether the 1999-2005 inflation rates are on the same basis as later ones.** The published rate
   is not exactly reproducible from the chain-linked index in that period (max 2.1 pp), consistent
   with index splice points. The published rate is authoritative, but a structural break there is
   possible and is flagged as REVIEW.
4. **Whether the 2022-2023 inflation spike represents a regime the model can learn from.** That is a
   modelling-stage question and is recorded in `Documentation/Integration_Feasibility.md` §6 rather
   than answered here.
