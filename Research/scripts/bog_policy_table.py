import re

import requests
from bs4 import BeautifulSoup

t = requests.get("https://www.bog.gov.gh/monetary-policy/policy-rate-trends/",
                 timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
soup = BeautifulSoup(t, "html.parser")
tables = soup.find_all("table")
print("tables:", len(tables))
for i, tb in enumerate(tables):
    rows = tb.find_all("tr")
    print("TABLE", i, "rows", len(rows))
    for r in rows[:3]:
        print("   ", [c.get_text(" ", strip=True) for c in r.find_all(["td", "th"])])
    if len(rows) > 5:
        for r in rows[-4:]:
            print("  ..", [c.get_text(" ", strip=True) for c in r.find_all(["td", "th"])])
