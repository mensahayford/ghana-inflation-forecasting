import json
import re

import requests

for page in ["exchange-rate", "interest-rates", "monetary-survey"]:
    url = f"https://www.bog.gov.gh/economic-data/{page}/"
    t = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
    m = re.search(r"id=\"table_2_desc\" value='([^']+)'", t)
    print("#" * 20, page)
    if not m:
        print("no desc")
        continue
    desc = json.loads(m.group(1))
    print(json.dumps(desc, indent=1)[:4000])
