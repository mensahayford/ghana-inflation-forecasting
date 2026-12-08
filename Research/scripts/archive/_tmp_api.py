import requests, json, sys

url = sys.argv[1]
r = requests.get(url, timeout=60)
print("STATUS", r.status_code, "LEN", len(r.text))
print("FINAL_URL", r.url)
try:
    print(json.dumps(r.json(), indent=2)[:8000])
except Exception as e:
    print("NOT JSON:", e)
    print(r.text[:3000])
