import sys

import nbformat

nb = nbformat.read(sys.argv[1], as_version=4)
for i, c in enumerate(nb.cells):
    if c.cell_type != "code":
        continue
    print(f"\n########## CELL {i} ##########")
    for o in c.get("outputs", []):
        if o.output_type == "stream":
            print(o.text)
        elif o.output_type == "execute_result" and "text/plain" in o.data:
            print(o.data["text/plain"])
