import requests

cands = [
    "https://www.statsghana.gov.gh/gssmain/fileUpload/Price%20Indices/CPI_Oct_2023.xlsx",
    "https://www.statsghana.gov.gh/gssmain/storage/img/marqueeupdater/CPI%20October%202023.pdf",
    "https://www.statsghana.gov.gh/cpi.html",
    "https://www.statsghana.gov.gh/economic-indicators/consumer-price-index/",
    "https://statsghana.gov.gh/gssmain/fileUpload/Price%20Indices/CPI_Oct_2023.xlsx",
    "https://www.statsghana.gov.gh/docfiles/CPI/CPI_Oct_2023.pdf",
]
for u in cands:
    try:
        r = requests.head(u, timeout=40, allow_redirects=True, headers={"User-Agent": "Mozilla/5.0"})
        print(r.status_code, r.headers.get("content-type"), r.headers.get("content-length"), u)
    except Exception as e:
        print("ERR", u, e)
