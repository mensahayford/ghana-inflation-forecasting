import json
import re

import requests

url = "https://www.bog.gov.gh/economic-data/exchange-rate/"
t = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
for m in re.finditer(r"possibleValues", t):
    seg = t[max(0, m.start() - 400):m.start() + 900]
    print(re.sub(r"\s+", " ", seg))
    print("=" * 100)
