import requests, json, urllib.parse

base = "https://statsbank.statsghana.gov.gh/api/v1/en"


def get(path):
    r = requests.get(base + path, timeout=60)
    return r


r = get("")
for item in r.json():
    print(item)

print("=== Macroeconomic Indicators ===")
p = "/" + urllib.parse.quote("Macroeconomic Indicators")
r = get(p)
print(r.status_code)
try:
    for item in r.json():
        print(item)
except Exception:
    print(r.text[:500])
