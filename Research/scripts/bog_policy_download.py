"""Parse the Bank of Ghana policy-rate decision table (official HTML table)."""
import csv
import re

import requests
from bs4 import BeautifulSoup

URL = "https://www.bog.gov.gh/monetary-policy/policy-rate-trends/"
OUT_CSV = "Data/Raw/BoG_Policy_Rate_MPC_Decisions_2002_2026.csv"
OUT_HTML = "Data/Raw/BoG_PolicyRateTrends_page_snapshot.html"

r = requests.get(URL, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
r.raise_for_status()
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(r.text)

soup = BeautifulSoup(r.text, "html.parser")
tb = soup.find("table")
rows = []
for tr in tb.find_all("tr"):
    cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
    if len(cells) < 4:
        continue
    if cells[0].lower().startswith("meeting"):
        continue
    rows.append(cells[:4])

with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Meeting_No", "MPC_Dates", "Effective_Date", "Policy_Rate_Percent"])
    w.writerows(rows)

print("rows", len(rows))
print("first", rows[0])
print("last", rows[-1])
