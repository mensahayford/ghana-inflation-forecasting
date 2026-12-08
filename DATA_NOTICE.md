# Data Notice

The MIT Licence in `LICENSE` covers the **code, notebooks and documentation** written for this
project. It does **not** cover the underlying data.

## Ownership

The datasets in `Data/Raw/` remain the property of their publishers:

| Files | Publisher | Terms |
|---|---|---|
| `GSS_*.csv` | Ghana Statistical Service | Official statistical output published on StatsBank (https://statsbank.statsghana.gov.gh/) |
| `BoG_Summary_Economic_Financial_Data_Nov2026.pdf` | Bank of Ghana | Official statistical publication (https://www.bog.gov.gh/) |
| `BoG_Exchange_Rates_monthly.*`, `BoG_Interest_Rates_monthly.*`, `BoG_Monetary_Survey_monthly.*` | Bank of Ghana | Official statistical output published on the BoG Database Portal |
| `BoG_Policy_Rate_MPC_Decisions_2002_2026.csv` | Bank of Ghana | Extracted from the public policy-rate table (https://www.bog.gov.gh/monetary-policy/policy-rate-trends/) |
| `BoG_PolicyRateTrends_page_snapshot.html` | Bank of Ghana | HTML snapshot of the same public page, kept as audit evidence |

No open licence is asserted by the publishers over these files as far as we have been able to
establish. They are reproduced here **unmodified, with attribution, for the sole purpose of making
the analysis reproducible**. If you intend to redistribute them further, or to use them commercially,
verify the terms with GSS and the Bank of Ghana first.

If you are a rights holder and want a file removed, open an issue and it will be deleted — the
source register contains every URL needed to re-download it.

## Derived files

The files in `Data/Processed/` were computed from the sources above and inherit their provenance.
They are offered under the same conditions as the raw data.

## One file is not data at all

`Data/Processed/nonfood_reconstruction_derived.csv` is **derived, not observed**. It is a
reconstruction of non-food inflation for 2021M01–2025M09 computed from the identity
`headline = 0.4311 × food + 0.5689 × non-food`, where the weight was estimated on 2019–2020.

It is labelled `DERIVED` in the file itself, it is **not merged into the analysis panel**, and it
must never be presented as an official Ghana Statistical Service observation. It exists because the
corresponding GSS series is defective (see `DECISIONS.md` D-005), and it is validated against the
Bank of Ghana's republication to within 0.36 percentage points.

## Re-downloading instead

Every source file can be fetched again from the URLs in `Documentation/Source_Register.md`, together
with the access date and the verification performed. The scripts in `Research/scripts/`
(`pxweb_download.py`, `bog_table.py`, `download_file.py`) do this and write the response bytes
unmodified.
