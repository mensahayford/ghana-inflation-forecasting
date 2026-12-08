import requests, urllib.parse

base = "https://statsbank.statsghana.gov.gh/api/v1/en"


def walk(path, depth=0, maxdepth=4):
    r = requests.get(base + path, timeout=90)
    if r.status_code != 200:
        print("  " * depth, "ERR", r.status_code, path)
        return
    try:
        items = r.json()
    except Exception:
        print("  " * depth, "NOTJSON", path)
        return
    for it in items:
        print("  " * depth, it.get("type"), "|", it.get("id"), "|", it.get("text"), "|", it.get("updated", ""))
        if it.get("type") == "l" and depth < maxdepth:
            walk(path + "/" + urllib.parse.quote(it["id"]), depth + 1, maxdepth)


for db in ["Macro Economic Indicators", "Macroeconomic Indicators"]:
    print("########", db)
    walk("/" + urllib.parse.quote(db))
