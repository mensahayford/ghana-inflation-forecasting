import requests, json, urllib.parse, sys

base = "https://statsbank.statsghana.gov.gh/api/v1/en"


def walk(path, depth=0, maxdepth=4):
    r = requests.get(base + path, timeout=60)
    if r.status_code != 200:
        print("  " * depth, "ERR", r.status_code)
        return
    items = r.json()
    for it in items:
        print("  " * depth, it.get("type"), "|", it.get("id"), "|", it.get("text"))
        if it.get("type") == "l" and depth < maxdepth:
            walk(path + "/" + urllib.parse.quote(it["id"]), depth + 1, maxdepth)


walk("/" + urllib.parse.quote("Macroeconomic Indicators") + "/" + urllib.parse.quote("Prices and Inflation"))
