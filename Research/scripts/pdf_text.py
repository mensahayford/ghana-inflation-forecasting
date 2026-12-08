import sys

from pypdf import PdfReader

path = sys.argv[1]
reader = PdfReader(path)
print("PAGES", len(reader.pages))
for i, page in enumerate(reader.pages[:4]):
    print("=" * 20, "PAGE", i + 1)
    print(page.extract_text()[:4000])
