# Archive - exploratory scripts

These are the throwaway probe scripts used during dataset discovery on 2026-11-30. They are kept
**for audit purposes only** and are not part of the reproducible pipeline.

They were used to:

* walk the GSS StatsBank PxWeb API tree and inspect table metadata (`_tmp_api*.py`, `_tmp_meta.py`,
  `_tmp_walk*.py`, `_tmp_query.py`);
* probe candidate GSS and BoG URLs and dump the links and visible text of a page (`_tmp_fetch.py`).

Their findings are written up in `Research/Research_Notes.md` and in
`Documentation/Source_Register.md` §5 (sources investigated but not usable).

The reproducible pipeline lives one level up in `Research/scripts/`:

| Script | Role |
|---|---|
| `pxweb_download.py` | GSS StatsBank table downloader |
| `bog_table.py` | BoG wpDataTables extractor |
| `download_file.py` | Byte-preserving file downloader |
| `parse_bog_summary.py` | BoG Summary PDF - price table |
| `parse_bog_rates_money.py` | BoG Summary PDF - rates and money |
| `build_notebook_01.py` / `02` / `03` | Notebook generators |
| `build_inventory.py` | `Documentation/Dataset_Inventory.xlsx` generator |
| `nb_check.py` / `nb_dump.py` | Notebook verification helpers |

Do not delete this folder: it is the evidence trail for how the working source paths were found.
