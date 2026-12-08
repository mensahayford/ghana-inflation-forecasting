import re

import requests

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0"})
t = s.get("https://www.bog.gov.gh/economic-data/exchange-rate/", timeout=90).text
nonce = re.search(r'id="wdtNonceFrontendServerSide_28"[^>]*value="([^"]+)"', t).group(1)
base = {"draw": 1, "start": 0, "length": 5, "search[value]": "", "wdtNonce": nonce}
url = "https://www.bog.gov.gh/wp-admin/admin-ajax.php?action=get_wdtable&table_id=28"

variants = {
    "plain": {},
    "colfilter0": {"wdt_column_filter[0]": "2015"},
    "colfilter_yr": {"wdt_column_filter[yr]": "2015"},
    "cf0": {"columns[0][search][value]": "2015"},
    "range": {"wdt_column_filter[0]": "1990;-;2026"},
}
for name, extra in variants.items():
    d = dict(base)
    d.update(extra)
    r = s.post(url, data=d, timeout=60)
    try:
        j = r.json()
        print(name, "total", j.get("recordsTotal"), "filtered", j.get("recordsFiltered"),
              "first", j.get("data", [["none"]])[0][:2])
    except Exception:
        print(name, "ERR", r.status_code, r.text[:200])
