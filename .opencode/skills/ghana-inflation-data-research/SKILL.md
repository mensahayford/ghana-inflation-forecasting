---
name: ghana-inflation-data-research
description: Research, locate, download, inspect, document and assess Ghanaian inflation and macroeconomic datasets for the Ghana Inflation Analysis and Forecasting project. Use whenever working on dataset discovery, acquisition, validation, source verification or data feasibility.
---

# GHANA INFLATION DATA RESEARCH SKILL

## 1. Mission

Find and verify real historical economic datasets that can support:

**Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine Learning.**

The primary prediction target is Ghana's monthly headline inflation rate.

The intended forecasting horizons are one, three, six and twelve months ahead, subject to data availability and model feasibility.

The immediate purpose is to prepare reliable datasets and evidence for academic topic approval.

Do not build the forecasting system.

## 2. Research priorities

### Priority 1: Primary inflation dataset

Find the most reliable historical Ghanaian CPI and inflation dataset.

Seek:
- Monthly headline inflation.
- CPI index.
- Food inflation.
- Non-food inflation.
- Historical observations covering as many comparable years as possible.

Prefer at least ten years of monthly history where available, but do not reject a dataset automatically if it has a shorter history. Report the actual coverage and limitations.

Investigate whether historical observations are comparable across CPI rebasing or methodology changes.

### Priority 2: Supporting indicators

Research the following:

| Indicator | Preferred frequency |
|---|---|
| Exchange rates | Monthly |
| Producer Price Index | Monthly |
| Monetary policy rate | Monthly or clearly dated policy observations |
| Money supply | Monthly |
| Treasury bill rates | Monthly |
| Other relevant interest rates | Monthly |

Additional indicators may be proposed only when they have a defensible economic rationale and accessible historical data.

Do not collect all available economic statistics indiscriminately.

## 3. Source discovery strategy

Start with official Ghanaian sources.

### Ghana Statistical Service
https://www.statsghana.gov.gh/

Search for:
- Consumer Price Index.
- Monthly inflation.
- Food and non-food inflation.
- Producer Price Index.
- Historical statistical tables.
- Downloadable CSV and Excel files.

### Bank of Ghana
https://www.bog.gov.gh/

Investigate:
- Economic data.
- Monthly time series.
- Exchange rates.
- Interest rates.
- Monetary policy rate.
- Money supply.
- Other relevant monetary indicators.

### Other sources

Where necessary, investigate:
- Ministry of Finance.
- IMF Data.
- World Bank Data.
- Other recognised international statistical institutions.

Use international sources to supplement Ghanaian official statistics, not to silently replace their definitions.

## 4. Actual download verification

For every candidate dataset:

1. Open the original source.
2. Locate the actual dataset.
3. Determine whether it can be downloaded.
4. Download it where permitted.
5. Confirm the file exists.
6. Open and inspect the file.
7. Record the actual columns and observations.
8. Confirm the date range and frequency.
9. Record any limitations.

Preferred formats:
- CSV.
- XLSX.
- Other machine-readable formats where necessary.

PDF documents may be used to understand definitions or methodology, but do not treat a PDF report as a substitute for a downloadable dataset when machine-readable data is available.

Never claim a successful download without checking the downloaded file.

## 5. Dataset validation procedure

For each downloaded dataset, inspect:

- Number of rows and columns.
- Column names.
- Data types.
- Missing values.
- Duplicate records.
- Date range.
- Frequency.
- Date continuity.
- Units.
- Indicator definitions.
- Historical revisions.
- Reference/base year.
- Unusual or implausible observations.

For time series, distinguish between:
- A missing observation.
- A genuine zero.
- A month in which the source did not publish an observation.

Do not automatically fill missing values.

Do not modify original downloaded files.

## 6. Inflation methodology checks

Pay particular attention to:

- CPI reference/base year.
- Inflation calculation method.
- Year-on-year versus month-on-month inflation.
- Headline versus food inflation.
- Historical CPI rebasing.
- Changes in classification or basket weights.
- Revisions to historical observations.

Do not concatenate incompatible inflation series without verifying comparability.

The primary target should be consistently defined headline inflation.

## 7. Integration feasibility

The intended analytical frequency is monthly.

For each supporting indicator, determine:

- Whether monthly observations exist.
- Whether the dates align with the inflation dataset.
- Whether the indicator is available early enough to be used at the forecast date.
- Whether the series has sufficient historical coverage.
- Whether it needs transformation, such as percentage change, logarithm or lagging.
- Whether it can be used without introducing information leakage.

Create an integration feasibility table.

Do not force annual or quarterly data into a monthly table.

Do not merge datasets solely because they contain a date column.

## 8. Forecasting horizon assessment

Evaluate the data requirements separately for:

- One-month-ahead forecasts.
- Three-month-ahead forecasts.
- Six-month-ahead forecasts.
- Twelve-month-ahead forecasts.

Consider:
- Number of usable monthly observations.
- Historical continuity.
- Seasonal patterns.
- Structural changes.
- Data availability at each forecast origin.
- Whether supporting indicators can be known or forecast at the time of prediction.

Do not claim that longer forecasting horizons will be accurate merely because the data contains many rows.

## 9. Required research records

Create and maintain these documents.

### A. Dataset Inventory

Recommended columns:

- Dataset_ID
- Dataset_Name
- Indicator
- Source_Organisation
- Source_URL
- Direct_Download_URL
- File_Name
- File_Format
- Start_Date
- End_Date
- Frequency
- Number_of_Observations
- Units
- Download_Status
- Verification_Status
- Intended_Use
- Limitations

### B. Data Quality Report

Document the actual inspection results for every downloaded dataset.

### C. Source Register

Record the institution, original source page, direct file URL, access date and relevant methodology documentation.

### D. Integration Feasibility Report

Explain which indicators can be combined into a monthly dataset and which cannot.

### E. Project Data Feasibility Report

Explain whether the available data supports the proposed forecasting objective and its different horizons.

## 10. Required folder organisation

Use this structure:

```text
Ghana Inflation Forecasting/
│
├── Data/
│   ├── Raw/
│   ├── Processed/
│   └── Reference/
│
├── Documentation/
│   ├── Dataset_Inventory.xlsx
│   ├── Data_Quality_Report.md
│   ├── Source_Register.md
│   ├── Integration_Feasibility.md
│   └── Project_Data_Feasibility.md
│
├── Research/
│   └── Research_Notes.md
│
└── AGENTS.md
```

Preserve original downloaded files in Data/Raw.

Only create processed files when needed for inspection or comparison, and document every transformation.

## 11. Research completion criteria

The research stage is complete when:

1. A primary monthly inflation dataset has been obtained and inspected.
2. Relevant supporting economic indicators have been investigated.
3. Actual downloads have been verified.
4. Data quality has been assessed.
5. Historical coverage and frequency have been documented.
6. Methodological compatibility has been investigated.
7. A monthly integration strategy has been proposed.
8. Forecasting horizon feasibility has been assessed.
9. The complete research report is ready for the user's review.

If a requirement cannot be satisfied, document the gap rather than manufacturing a solution.

## 12. Final rule

Your job is to establish whether sufficient real Ghanaian economic data exists to defend the research topic.

Do not build the model, dashboard, application or complete project.

Stop after producing the evidence and feasibility report, then wait for the user's explicit approval.