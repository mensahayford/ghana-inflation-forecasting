import requests, json

url = "https://statsbank.statsghana.gov.gh/api/v1/en/Macroeconomic%20Indicators/Prices%20and%20Inflation/cpi.px"
meta = requests.get(url, timeout=120).json()
vars_ = meta["variables"]

query = []
for v in vars_:
    code = v["code"]
    vals = v["values"]
    if code == "Region":
        sel = ["Ghana"]
    elif code == "Source":
        sel = ["All sources"]
    elif code == "Product":
        sel = ["All products", "Food", "Non-food",
               "Food and non-alcoholic beverages"]
    else:
        sel = vals
    query.append({"code": code, "selection": {"filter": "item", "values": sel}})

body = {"query": query, "response": {"format": "csv"}}
r = requests.post(url, json=body, timeout=180)
print("STATUS", r.status_code, r.headers.get("content-type"))
print(r.text[:800])
print("...")
print(r.text[-800:])
print("LEN", len(r.text))
