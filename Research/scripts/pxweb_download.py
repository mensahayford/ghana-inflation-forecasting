"""PxWeb downloader for Ghana Statistical Service StatsBank.

Usage:
    python pxweb_download.py <table_path> <out_file> [--selections key=v1,v2 ...]

Writes the untouched CSV response exactly as returned by the API.
"""
import argparse
import json
import os
import sys

import requests

BASE = "https://statsbank.statsghana.gov.gh/api/v1/en"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("out")
    ap.add_argument("--selections", nargs="*", default=[])
    args = ap.parse_args()

    url = BASE + args.table
    meta = requests.get(url, timeout=180).json()
    print("TABLE:", meta.get("title"))

    wanted = {}
    for s in args.selections:
        k, v = s.split("=", 1)
        wanted[k] = v.split(",")

    query = []
    for v in meta["variables"]:
        code = v["code"]
        sel = wanted.get(code, v["values"])
        missing = [s for s in sel if s not in v["values"]]
        if missing:
            print("WARNING unknown values for", code, missing)
        query.append({"code": code, "selection": {"filter": "item", "values": sel}})

    body = {"query": query, "response": {"format": "csv"}}
    r = requests.post(url, json=body, timeout=300)
    r.raise_for_status()
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "wb") as f:
        f.write(r.content)
    print("SAVED:", args.out, len(r.content), "bytes")
    print("PREVIEW:")
    print(r.content[:600].decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
