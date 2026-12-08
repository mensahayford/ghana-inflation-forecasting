import sys

from pypdf import PdfReader

path = sys.argv[1]
out = sys.argv[2]
reader = PdfReader(path)
with open(out, "w", encoding="utf-8") as f:
    for i, page in enumerate(reader.pages):
        f.write(f"\n\n===== PAGE {i + 1} =====\n")
        f.write(page.extract_text() or "")
print("pages", len(reader.pages), "->", out)
