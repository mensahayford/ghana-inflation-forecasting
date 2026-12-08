"""Extract wpDataTables server-side tables from Bank of Ghana economic data pages.

The public BoG "Database Portal" pages render WordPress wpDataTables with
server-side processing.  This script reads the page, finds the table id and
nonce, then requests every row and saves:
  - the raw JSON response (untouched), and
  - a long-format CSV (year, variable, month, value) for inspection.
"""
import argparse
import json
import os
import re

import requests

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_page(session, url):
    r = session.get(url, timeout=120)
    r.raise_for_status()
    text = r.text
    tid = re.search(r"action=get_wdtable&#038;table_id=(\d+)", text)
    if not tid:
        tid = re.search(r"action=get_wdtable&table_id=(\d+)", text)
    nonce = re.search(r'id="wdtNonceFrontendServerSide_\d+"[^>]*value="([^"]+)"', text)
    return (tid.group(1) if tid else None), (nonce.group(1) if nonce else None), text


def get_all(session, table_id, nonce):
    data = {
        "draw": 1,
        "start": 0,
        "length": 5000,
        "search[value]": "",
        "order[0][column]": 0,
        "order[0][dir]": "asc",
        "wdtNonce": nonce or "",
    }
    url = ("https://www.bog.gov.gh/wp-admin/admin-ajax.php"
           f"?action=get_wdtable&table_id={table_id}")
    r = session.post(url, data=data, timeout=180)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page_url")
    ap.add_argument("out_prefix")
    args = ap.parse_args()

    s = requests.Session()
    s.headers.update({"User-Agent": "Mozilla/5.0"})
    tid, nonce, text = fetch_page(s, args.page_url)
    print("table_id", tid, "nonce", nonce)
    payload = get_all(s, tid, nonce)
    print("recordsTotal", payload.get("recordsTotal"),
          "recordsFiltered", payload.get("recordsFiltered"),
          "rows", len(payload.get("data", [])))

    os.makedirs(os.path.dirname(args.out_prefix) or ".", exist_ok=True)
    with open(args.out_prefix + ".json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1)

    rows = payload["data"]
    out = args.out_prefix + ".csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        f.write('"Year","Variable","Month","Value"\n')
        for row in rows:
            year, var = row[0], row[1]
            for i, m in enumerate(MONTHS):
                if 2 + i >= len(row):
                    break
                val = row[2 + i]
                f.write(f'"{year}","{var.replace(chr(34), chr(39))}","{m}","{val}"\n')
    print("saved", out)


if __name__ == "__main__":
    main()
