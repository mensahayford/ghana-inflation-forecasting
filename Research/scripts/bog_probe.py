import re
import requests

url = "https://www.bog.gov.gh/economic-data/exchange-rate/"
r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
t = r.text
for kw in ["ajax", "admin-ajax", "wp-json", "action=", "nonce", "api/", ".json", "table", "DataTable", "highcharts", "series"]:
    idxs = [m.start() for m in re.finditer(kw, t, flags=re.I)][:6]
    print("KW", kw, "count", len(re.findall(kw, t, flags=re.I)))
    for i in idxs:
        print("   ...", re.sub(r"\s+", " ", t[max(0, i - 160):i + 220]))
print("=== SCRIPTS ===")
for s in re.findall(r'<script[^>]+src="([^"]+)"', t):
    print(s)
