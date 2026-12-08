import sys

import nbformat

nb = nbformat.read(sys.argv[1], as_version=4)
errs = 0
for i, c in enumerate(nb.cells):
    if c.cell_type != "code":
        continue
    for o in c.get("outputs", []):
        if o.output_type == "error":
            errs += 1
            print(f"ERROR in cell {i}: {o.ename}: {o.evalue}")
        if o.output_type == "stream" and o.name == "stderr":
            print(f"STDERR cell {i}: {o.text[:300]}")
print("cells:", len(nb.cells), "errors:", errs)
