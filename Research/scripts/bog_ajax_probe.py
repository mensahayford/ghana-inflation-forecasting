import json
import re
import requests

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0"})
page = "https://www.bog.gov.gh/economic-data/exchange-rate/"
r = s.get(page, timeout=90)
nonce = re.search(r'id="wdtNonceFrontendServerSide_28" name="wdtNonceFrontendServerSide_28" value="([^"]+)"', r.text)
print("nonce", nonce.group(1) if nonce else None)
m = re.search(r"<input type=\"hidden\" id=\"table_2_desc\" value='([^']+)'", r.text)
if m:
    desc = json.loads(m.group(1))
    print(json.dumps(desc, indent=1)[:3000])

data = {
    "draw": 1,
    "start": 0,
    "length": 20,
    "search[value]": "",
    "order[0][column]": 0,
    "order[0][dir]": "asc",
    "wdtNonce": nonce.group(1) if nonce else "",
}
resp = s.post("https://www.bog.gov.gh/wp-admin/admin-ajax.php?action=get_wdtable&table_id=28", data=data, timeout=90)
print("STATUS", resp.status_code, resp.headers.get("content-type"))
print(resp.text[:2500])
