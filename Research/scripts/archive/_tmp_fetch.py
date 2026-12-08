import requests, re, sys

url = sys.argv[1]
r = requests.get(url, timeout=60)
print("STATUS", r.status_code, "LEN", len(r.text))
print("FINAL_URL", r.url)
text = r.text
hrefs = re.findall(r'href="([^"]+)"', text)
seen = set()
for h in hrefs:
    if h not in seen:
        seen.add(h)
        print("HREF", h)
print("=== VISIBLE TEXT ===")
plain = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
plain = re.sub(r"<style.*?</style>", " ", plain, flags=re.S)
plain = re.sub(r"<[^>]+>", " ", plain)
plain = re.sub(r"\s+", " ", plain)
print(plain[:4000])
