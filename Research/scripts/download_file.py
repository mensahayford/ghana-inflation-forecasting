"""Download a file, preserving bytes and reporting what was received."""
import sys

import requests

url, out = sys.argv[1], sys.argv[2]
r = requests.get(url, timeout=300, headers={"User-Agent": "Mozilla/5.0"})
print("STATUS", r.status_code, r.headers.get("content-type"), len(r.content))
print("FINAL", r.url)
if r.status_code == 200 and len(r.content) > 1000:
    with open(out, "wb") as f:
        f.write(r.content)
    print("SAVED", out)
    print("MAGIC", r.content[:8])
else:
    print("NOT SAVED")
