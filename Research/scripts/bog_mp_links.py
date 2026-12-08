import re

import requests

for u in ["https://www.bog.gov.gh/monetary-policy/"]:
    t = requests.get(u, timeout=90, headers={"User-Agent": "Mozilla/5.0"}).text
    for l in sorted(set(re.findall(r'href="([^"]+)"', t))):
        if any(k in l.lower() for k in ("summary", "policy-rate", "policy_rate", "press-release", "monetary-policy")):
            print(l)
