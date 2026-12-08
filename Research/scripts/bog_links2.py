import re

import requests

for u in ["https://www.bog.gov.gh/monetary-policy/summary-of-economic-and-financial-data/",
          "https://www.bog.gov.gh/monetary-policy/policy-rate-trends/"]:
    print("#" * 20, u)
    t = requests.get(u, timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
    for l in sorted(set(re.findall(r'href="([^"]+)"', t))):
        if any(k in l.lower() for k in (".pdf", ".xls", "uploads/2026", "uploads/2025", "summary")):
            print(l)
