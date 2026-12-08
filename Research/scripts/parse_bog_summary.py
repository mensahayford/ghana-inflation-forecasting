"""Parse the BoG 'Summary of Economic and Financial Data' price table (section 1).

Source PDF: Data/Raw/BoG_Summary_Economic_Financial_Data_Nov2026.pdf
Output:      Data/Processed/BoG_Summary_Nov2026_price_table.csv  (long format)

The PDF is an official Bank of Ghana publication that republishes GSS CPI data.
It is used only to extend the GSS CPI series beyond the last StatsBank update.
Overlap months are validated against GSS StatsBank in validate_overlap.py.
"""
import re

import pandas as pd
from pypdf import PdfReader

PDF = "Data/Raw/BoG_Summary_Economic_Financial_Data_Nov2026.pdf"
page = PdfReader(PDF).pages[2].extract_text()

lines = [l.strip() for l in page.splitlines()]
months = None
group = None
rows = []
for s in lines:
    if re.match(r"^\d{4}:\d{2}\s", s):
        months = re.findall(r"\d{4}:\d{2}", s)
        continue
    low = s.lower()
    if low.startswith("consumer price index"):
        group = "cpi_index"
        continue
    if low.startswith("year-on-year"):
        group = "inflation_yoy"
        continue
    if low.startswith("monthly in"):
        group = "inflation_mom"
        continue
    m = re.match(r"^(?:\.\s*){0,3}(All Consumer Prices|Food Prices|Non-Food Prices)\s+(.*)$", s)
    if not m:
        continue
    series, rest = m.group(1), m.group(2)
    toks = rest.split()
    vals, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t == "·" and i + 1 < len(toks) and toks[i + 1] == "·":
            vals.append(None)
            i += 3
        elif re.fullmatch(r"[−-]?\d+(\.\d+)?", t):
            vals.append(float(t.replace("−", "-")))
            i += 1
        else:
            i += 1
    if group and months and len(vals) == len(months):
        for mth, v in zip(months, vals):
            rows.append({"month": mth, "group": group, "series": series, "value": v})

df = pd.DataFrame(rows)
piv = df.pivot_table(index="month", columns=["group", "series"], values="value")
print(piv.to_string())
df.to_csv("Data/Processed/BoG_Summary_Nov2026_price_table.csv", index=False, encoding="utf-8-sig")
print("\nrows:", len(df), "months:", len(months))
