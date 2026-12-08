import requests, json, urllib.parse, sys

base = "https://statsbank.statsghana.gov.gh/api/v1/en"
tbl = sys.argv[1]
path = base + tbl
r = requests.get(path, timeout=120)
print("STATUS", r.status_code, "LEN", len(r.text))
if r.status_code != 200:
    print(r.text[:1000])
    sys.exit()

meta = r.json()
print("TITLE:", meta.get("title"))
print("VARIABLES:")
for v in meta.get("variables", []):
    vals = v.get("values", [])
    print(" -", v.get("code"), "|", v.get("text"), "| n=", len(vals))
    print("    first:", vals[:6])
    print("    last:", vals[-6:])
print("---RAW HEAD---")
print(json.dumps(meta, indent=1)[:2500])
