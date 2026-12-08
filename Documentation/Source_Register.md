# Source Register

**Project:** Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning
**Purpose:** record exactly where every dataset came from, when it was accessed, and how it was verified.
**Last updated:** 2026-12-01

All downloads were performed on **2026-11-30**. Every URL below was checked again on
**2026-12-01** (page reachable, file size / content type consistent with the stored file).

---

## 1. Ghana Statistical Service (GSS) - StatsBank PxWeb API

**Organisation:** Ghana Statistical Service
**Portal:** https://statsbank.statsghana.gov.gh/
**Machine-readable API root:** `https://statsbank.statsghana.gov.gh/api/v1/en`
**Method:** HTTP `POST` to the table URL with a JSON query selecting all values of every
variable and `"response": {"format": "csv"}`. The response bytes were written to disk unmodified
by `Research/scripts/pxweb_download.py`.

| Table | API path (relative to the API root) | Table title | GSS "updated" timestamp | Local raw file |
|---|---|---|---|---|
| CPI | `Macroeconomic Indicators/Prices and Inflation/cpi.px` | Consumer Price Index (CPI) and Inflation | 2026-02-05 | `Data/Raw/GSS_CPI_StatsBank_full_1998_2026.csv` |
| PPI | `Macroeconomic Indicators/Prices and Inflation/ppi.px` | Producer Price Index (PPI) | 2026-11-18 | `Data/Raw/GSS_PPI_StatsBank_2006_2026.csv` |
| Exchange rates | `Macroeconomic Indicators/External Sector/exchange_rates.px` | Exchange Rates | 2024-09-16 | `Data/Raw/GSS_ExchangeRates_StatsBank_1972_2024.csv` |
| Interest rates | `Macroeconomic Indicators/Monetary and Financial Sector/interest.px` | Interest Rates | 2024-09-16 | `Data/Raw/GSS_InterestRates_StatsBank_1971_2024.csv` |
| Monetary data | `Macroeconomic Indicators/Monetary and Financial Sector/monetary.px` | Monetary Data | 2024-09-16 | `Data/Raw/GSS_Monetary_StatsBank_1999_2024.csv` |

Full example URL (CPI):
`https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/Prices%20and%20Inflation/cpi.px`

**Verification performed**

* Each response contains the expected variable metadata and the expected number of months.
* CPI: 337 months (1998M01-2026M01), 3 indicators x 16 products x 3 price sources = 16,176 rows,
  no duplicate `(Indicator, Month, Product)` keys.
* Published year-on-year inflation is reproduced from the CPI index (max deviation 0.5 pp from
  2006 onward; larger only at historical splice points in 1999-2005) - see notebook 03.
* The StatsBank timestamp explains the CPI end date: the table was last updated on 2026-02-05 and
  carries a GSS "maintenance mode" notice, so 2026M01 is the newest month available from GSS even
  though the current date is 2026-12-01.

**Known limitations of the GSS channel**

* The GSS non-food CPI index is defective from 2021M01 (see `DECISIONS.md` D-005).
* The GSS interest-rate and monetary tables stop in 2024M07; the exchange-rate table stops in
  2024M08. Only the CPI, PPI and the BoG republication cover 2025-2026.
* The legacy GSS website file and PDF paths (e.g. `statsghana.gov.gh/gssmain/...`) return HTTP 404;
  the current GSS site publishes only news stubs for CPI releases. The StatsBank API is therefore
  the only usable GSS channel.

---

## 2. Bank of Ghana (BoG) - Summary of Economic and Financial Data, November 2026

**Organisation:** Bank of Ghana
**Publication page:** https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/
**Direct file (verified 2026-12-01: HTTP 200, `application/pdf`, 1,201,990 bytes):**
`https://www.bog.gov.gh/wp-content/uploads/2026/11/Summary-of-Economic-and-Financial-Data-November-2026-1.pdf`
**Local raw file:** `Data/Raw/BoG_Summary_Economic_Financial_Data_Nov2026.pdf` (1,201,990 bytes)
**Text extraction kept for audit:** `Data/Reference/BoG_Summary_Nov2026_text.txt`

**Content used**

| PDF section | Series | Months | Parsed to |
|---|---|---|---|
| Price table | CPI index and inflation (all, food, non-food) | 2025M10-2026M10 | `Data/Processed/BoG_Summary_Nov2026_price_table.csv` (117 rows = 13 months x 9 series) |
| Section 3a | Monetary Policy Rate, 91-day bill | 2025M10-2026M10 | `Data/Processed/BoG_Summary_Nov2026_rates_money.csv` |
| Section 8a | Broad money (M2), GHS billion | 2025M10-2026M10 | same file |

**Verification performed**

* Headline and food CPI match GSS exactly in the four overlapping months (max difference 0.0).
* The PDF monetary policy rate matches the MPC decision table in all 13 months (max difference 0.0).
* M2 in the PDF is in **billions of Ghana cedis**; the level is continuous with the GSS series in
  cedis (209.1bn in 2024M07 -> 282.5bn in 2025M10).
* The 91-day bill has **no overlap** with GSS (GSS ends 2024M07, PDF starts 2025M10), so that
  extension cannot be validated by overlap and is flagged as such.

---

## 3. Bank of Ghana - Database Portal (wpDataTables)

**Organisation:** Bank of Ghana
**Portal:** https://www.bog.gov.gh/economic-data/

The portal renders WordPress `wpDataTables` with server-side processing. The scripts in
`Research/scripts/` read the page, extract the table id and nonce, and POST to
`https://www.bog.gov.gh/wp-admin/admin-ajax.php?action=get_wdtable&table_id=<id>`.
The untouched JSON response and a long-format CSV are both stored.

| Page | URL | Local raw files | Coverage actually returned |
|---|---|---|---|
| Exchange rates | https://www.bog.gov.gh/economic-data/exchange-rate/ | `BoG_Exchange_Rates_monthly.json` / `.csv` | 2019-2026, 6 variables |
| Interest rates | https://www.bog.gov.gh/economic-data/interest-rates/ | `BoG_Interest_Rates_monthly.json` / `.csv` | 1971-2023 (+ a spurious `Year=0` block that duplicates 2022), 13 variables |
| Monetary survey | https://www.bog.gov.gh/economic-data/monetary-survey/ | `BoG_Monetary_Survey_monthly.json` / `.csv` | 2000-2023, 18 variables |

**Known limitation (important):** the portal applies a server-side default period filter, so these
files are **not** the full historical BoG series. They are used for validation and for extending
the exchange rate (which GSS stops in 2024M08), never as the long-history source.

---

## 4. Bank of Ghana - Monetary Policy Rate trends

**Page:** https://www.bog.gov.gh/monetary-policy/policy-rate-trends/
**Local raw files:** `Data/Raw/BoG_Policy_Rate_MPC_Decisions_2002_2026.csv` (133 rows),
`Data/Raw/BoG_PolicyRateTrends_page_snapshot.html` (HTML snapshot of the same page, audit copy)

The table lists every MPC meeting from November 2002 to September 2026 with the meeting dates, the
effective date and the policy rate.

**Anomalies found and handled (see `DECISIONS.md` D-008)**

1. Meeting 107 appears twice: 25 Jul 2022 (19.0%) and the **emergency meeting of 17 Aug 2022**
   (22.0%). Both are genuine; de-duplicating on `Meeting_No` would delete a real decision.
2. Meeting 127 (24-26 November 2025) carries the effective date **18 Sep 2025**, which precedes
   the meeting itself. The rate 18.0% is dated to 26 Nov 2025 because the BoG Summary PDF shows
   21.5% for 2025M10 and 18.0% for 2025M11. The correction is printed in notebook 02.

---

## 5. Sources investigated but not usable

| Source | Finding |
|---|---|
| GSS legacy file/PDF URLs (`www.statsghana.gov.gh/gssmain/...`, `docfiles/CPI/...`) | HTTP 404 for every tested path |
| GSS current website CPI pages | News stubs only; no data files |
| BoG "Summary of Economic and Financial Data" archive before 2025 | Not downloaded; the 13-month rolling PDFs would be needed to rebuild a longer series month by month. Recorded as a possible future source for T-bill/M2 gap filling |
| IMF International Financial Statistics / World Bank | Not used; official Ghanaian sources cover the required series at monthly frequency |
| Third-party aggregators (e.g. tradingeconomics, ceicdata) | Not used; not official and not needed |

---

## 6. Citation format for the thesis

> Ghana Statistical Service (2026). *StatsBank: Consumer Price Index and Inflation; Producer Price
> Index; Exchange Rates; Interest Rates; Monetary Data.* PxWeb API,
> https://statsbank.statsghana.gov.gh/ (accessed 30 November 2026).

> Bank of Ghana (2026). *Summary of Economic and Financial Data, November 2026.*
> https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/ (accessed
> 30 November 2026).

> Bank of Ghana (2026). *Monetary Policy Rate Trends (MPC decisions, 2002-2026).*
> https://www.bog.gov.gh/monetary-policy/policy-rate-trends/ (accessed 30 November 2026).
