import requests

base = "https://statsbank.statsghana.gov.gh"
cands = [
    "/pxweb/api/v1/en",
    "/pxweb/api/v1/en/",
    "/api/v1/en",
    "/pxweb/api/v1/en/Macroeconomic%20Indicators",
    "/pxweb/en/Macroeconomic%20Indicators/",
    "/pxweb/en/Macroeconomic%20Indicators/Macroeconomic%20Indicators__CPI/",
]
for c in cands:
    try:
        r = requests.get(base + c, timeout=40)
        print(c, "->", r.status_code, len(r.text), r.headers.get("content-type"))
        print("   ", r.text[:200].replace("\n", " "))
    except Exception as e:
        print(c, "ERR", e)
