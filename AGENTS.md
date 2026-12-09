# PROJECT RULES: GHANA INFLATION FORECASTING

## 1. Project identity

Project title:

**Ghana Inflation Analysis and Forecasting**

The project aims to analyse historical inflation in Ghana, examine its relationships with selected economic indicators, and develop forecasting models for future inflation rates.

The primary prediction target is Ghana's headline inflation rate.

The intended forecasting horizons are:
- One month ahead.
- Three months ahead.
- Six months ahead, subject to data feasibility.
- Twelve months ahead, subject to data feasibility.

## 2. Current project stage

CURRENT STAGE: **PROJECT COMPLETE** (2026-12-09). All authorised work is finished and verified:

1. Dataset research, acquisition, validation and feasibility assessment.
2. Modelling: point-in-time feature construction, rolling-origin evaluation of benchmarks and
   candidate models, regime diagnostics and a modelling report.
3. Descriptive analysis and four pre-declared robustness checks.
4. Business-intelligence layer: validated star-schema exports (`Data/BI/`), a documented data model
   and a Power BI implementation specification.
5. The academic report and the continuity documentation.

The project owner authorised the modelling stage on 2026-12-08 and authorised continuation,
including the business intelligence layer and the final documentation, on 2026-12-09
(`DECISIONS.md` D-015, D-022). **Academic topic approval is an institutional process that runs
in parallel; it is not a development prerequisite and must not be treated as one.**

The only deliverable that could not be produced is the `.pbix` file, because Power BI Desktop is not
installed on the build machine; the dashboard is delivered as validated data plus a build
specification (`DECISIONS.md` D-023). No file in this repository claims that a `.pbix` exists.

## 3. Current scope

Authorised and completed:

- Statistical analysis of the existing monthly panel.
- Benchmark and model evaluation with a rolling origin and a real-time information set.
- Business intelligence preparation: dashboard-ready export tables, a documented data model and
  documented measures.
- Power BI dashboard specification, and implementation where Power BI Desktop is available.
- The academic report and the project documentation.

Prohibited in every stage:

- Do not create artificial or synthetic datasets to fill missing information.
- Do not fabricate economic observations, source URLs, data coverage or download results.
- Do not impute, interpolate, back-fill or repeat values to make a merge or a model work.
- Do not introduce future information into historical forecasting features.
- Do not present a derived series as an official observation.
- Do not expand the research into general economic forecasting.
- Do not tune hyperparameters or select features on the evaluation window.
- Do not claim that a dashboard or a `.pbix` file exists unless it was actually created and opened.

If a genuine analytical choice cannot be resolved from the evidence, explain the alternatives,
recommend the most defensible one, and proceed. Do not ask for approval for ordinary implementation
decisions.

## 4. Main research target

The primary target is:

**Ghana's monthly headline inflation rate.**

Where available, obtain the underlying Consumer Price Index (CPI) series as well as the published inflation rate.

Also investigate:
- Food inflation.
- Non-food inflation.
- Other useful CPI classifications.

Food and non-food inflation are supporting analytical variables, not separate primary prediction targets.

## 5. Supporting economic indicators

Investigate the availability and suitability of:

1. Exchange rates.
2. Producer Price Index (PPI).
3. Monetary policy rate.
4. Money supply.
5. Selected interest rates.
6. Other relevant economic indicators only when they have a clear justification.

Do not collect indicators merely to increase the number of datasets.

Every proposed indicator must have a clear relationship to the research problem and a realistic prospect of being used in the forecasting analysis.

## 6. Source reliability

Prioritise sources in this order:

1. Ghana Statistical Service (GSS).
2. Bank of Ghana (BoG).
3. Ghana Ministry of Finance and other relevant Ghanaian government institutions.
4. International Monetary Fund (IMF).
5. World Bank.
6. Other recognised international statistical institutions.

Third-party repositories may be used to discover data, but official sources should be preferred for the final datasets.

Clearly identify third-party data and do not present it as official Ghanaian data.

## 7. Dataset quality requirements

For every dataset, verify:

- Actual downloadable file availability.
- Original source.
- Direct download URL or official access page.
- Dataset title and description.
- Historical start date.
- Historical end date.
- Frequency: monthly, quarterly or annual.
- Number of observations.
- Column names.
- Units and definitions.
- Missing observations.
- Duplicate observations.
- Date continuity.
- Revisions and methodological changes.
- Base year and reference period where applicable.
- Known limitations.
- Relevance to the forecasting objective.

A search-result snippet is not proof that a dataset is available.

Whenever possible, download and inspect the actual file.

## 8. Frequency and integration rules

The intended primary analytical frequency is monthly.

Do not:
- Treat annual data as monthly data.
- Repeat annual values across twelve months and pretend they are independent observations.
- Combine quarterly and monthly data without a documented and justified method.
- Merge datasets simply because their columns have similar names.
- Introduce future information into historical forecasting features.
- Ignore changes in CPI definitions, reference periods or calculation methods.

Document any frequency differences and explain whether each indicator can legitimately be used in a monthly forecasting dataset.

## 9. Data integrity and file safety

- Preserve original downloaded datasets.
- Never overwrite original files.
- Never delete existing project data without explicit permission.
- Store raw datasets separately from processed datasets.
- Record source information for every downloaded file.
- Keep a clear audit trail.
- Use descriptive filenames.
- Report failed downloads honestly.
- Never silently modify source data.

## 10. Research honesty

Distinguish between:

- Verified datasets.
- Potential datasets not yet obtained.
- Inaccessible datasets.
- Incomplete datasets.
- Datasets unsuitable for the intended model.

Never claim that a dataset is usable simply because its title sounds relevant.

Never guarantee that a forecasting horizon is achievable before examining historical coverage and testing model feasibility.

Identify limitations clearly.

## 11. User approval and workflow

Work incrementally and verify before moving on.

Before making significant structural changes to the project, explain what you intend to do.

Do not change the research topic or its objectives independently.

The owner has authorised the remaining stages (`DECISIONS.md` D-015, D-020, D-022). Continue
through them without waiting for approval, and record any significant new decision in
`DECISIONS.md` rather than asking permission for it.

At the end of every research session, provide:
1. Work completed.
2. Datasets successfully obtained.
3. Sources verified.
4. Problems encountered.
5. Decisions requiring user input.
6. Recommended next action.

## 12. Definition of completion for the project

The project is complete when:

- Every dataset and analytical output has been verified against its source.
- The analysis is complete, reproducible and executable end to end.
- The conclusions are supported by the actual results, including the negative result about
  machine-learning accuracy.
- Power BI-ready datasets, a documented data model and documented measures exist, and the dashboard
  has either been built and verified or its implementation limitations are documented explicitly.
- The academic report is complete and consistent with the work actually performed.
- All continuity documents are accurate, current and non-contradictory.
- No obsolete approval restriction remains in force.
- The repository has been checked for accidental data loss, broken paths, notebook errors and
  inconsistent numbers.

**Remember: dataset evidence comes first, results are reported as they are, and no stage waits for
academic approval that the owner has already superseded.**