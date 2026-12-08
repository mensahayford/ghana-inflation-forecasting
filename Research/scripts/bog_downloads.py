import re
import requests

url = "https://www.bog.gov.gh/downloads/"
r = requests.get(url, timeout=90, headers={"User-Agent": "Mozilla/5.0"})
print("STATUS", r.status_code, len(r.text))
links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
for l in links:
    if any(x in l.lower() for x in (".xls", ".pdf", ".csv", ".zip", "bulletin", "statistic")):
        print(l)
plain = re.sub(r"<script.*?</script>", " ", r.text, flags=re.S)
plain = re.sub(r"<[^>]+>", " ", plain)
plain = re.sub(r"\s+", " ", plain)
i = plain.find("Home /")
print("TEXT:", plain[i:i + 3000] if i > 0 else plain[:3000])
