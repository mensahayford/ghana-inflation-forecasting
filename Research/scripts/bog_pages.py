import re
import sys

import requests

pages = sys.argv[1:]
for url in pages:
    print("#" * 30)
    print("URL:", url)
    try:
        r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
    except Exception as e:
        print("FAILED", e)
        continue
    print("STATUS", r.status_code, "LEN", len(r.text))
    links = re.findall(r'href="([^"]+)"', r.text)
    keep = [l for l in links if any(x in l.lower() for x in (".xls", ".csv", ".json", ".zip", "download", "time-series", "statistic"))]
    seen = set()
    for l in keep:
        if l not in seen:
            seen.add(l)
            print("  LINK", l)
    plain = re.sub(r"<script.*?</script>", " ", r.text, flags=re.S)
    plain = re.sub(r"<style.*?</style>", " ", plain, flags=re.S)
    plain = re.sub(r"<[^>]+>", " ", plain)
    plain = re.sub(r"\s+", " ", plain)
    i = plain.find("Home /")
    print("  TEXT:", plain[i:i + 2500] if i > 0 else plain[:2500])
