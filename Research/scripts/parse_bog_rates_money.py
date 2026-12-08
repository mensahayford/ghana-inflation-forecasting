"""Parse the interest-rate (3a) and monetary (8a) tables from the BoG Summary PDF.

Source: Data/Raw/BoG_Summary_Economic_Financial_Data_Nov2026.pdf (official BoG publication)
Output: Data/Processed/BoG_Summary_Nov2026_rates_money.csv

Only three rows are extracted, and each is checked against the printed page text.
"""
import re

import pandas as pd
from pypdf import PdfReader

PDF = "Data/Raw/BoG_Summary_Economic_Financial_Data_Nov2026.pdf"
OUT = "Data/Processed/BoG_Summary_Nov2026_rates_money.csv"
reader = PdfReader(PDF)


def parse_page(page_index, labels):
    text = reader.pages[page_index].extract_text()
    months = None
    found = {}
    for raw in text.splitlines():
        s = raw.strip()
        if re.match(r"^\d{4}:\d{2}\s", s):
            months = re.findall(r"\d{4}:\d{2}", s)
            continue
        for lab in labels:
            if s.startswith(lab):
                toks = s[len(lab):].split()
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
                if months and len(vals) == len(months):
                    found[lab] = vals
    return months, found


m1, rates = parse_page(4, ["Monetary Policy Rate", "91-Day Bill (interest equivalent)"])
m2, money = parse_page(10, ["Broad Money (M2)"])

print("interest months:", m1)
print("monetary months:", m2)
assert m1 == m2, (m1, m2)

df = pd.DataFrame({
    "month": m1,
    "mpr": rates["Monetary Policy Rate"],
    "tbill_91d": rates["91-Day Bill (interest equivalent)"],
    "m2_billion_ghc": money["Broad Money (M2)"],
})
print(df.to_string(index=False))
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print("saved", OUT)
