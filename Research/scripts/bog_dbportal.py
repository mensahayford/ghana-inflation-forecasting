import re
import requests

r = requests.get("https://www.bog.gov.gh/economic-data/", timeout=90, headers={"User-Agent": "Mozilla/5.0"})
t = r.text
for m in re.finditer(r'database', t, flags=re.I):
    print(re.sub(r"\s+", " ", t[max(0, m.start() - 300):m.start() + 300]))
    print("---")
