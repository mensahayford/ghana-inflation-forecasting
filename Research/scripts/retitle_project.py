"""Retitle the project from the obsolete extended name to the approved short title.

The extended title is replaced in every text artefact: Markdown, Python build
scripts, notebook JSON and the project skill definition. Notebooks are patched
in place at the text level so that executed outputs remain valid; the build
scripts are patched with the same strings, so regenerating a notebook produces
exactly the file that is on disk.

Run once. Prints a per-file replacement count and verifies that every notebook
still parses as JSON.
"""
from __future__ import annotations

import json
from pathlib import Path

OLD = "Ghana Inflation Analysis and Forecasting"
NEW = "Ghana Inflation Analysis and Forecasting"

# Patterns that wrap across lines in Markdown and must be replaced first.
WRAPPED = [
    (
        "Mensah, H. (2026). Ghana Inflation Analysis and Forecasting Using Business Intelligence and\n"
        "Machine Learning: verified monthly dataset and rolling-origin forecast evaluation [Data set and\n"
        "code]. GitHub. https://github.com/mensahayford/ghana-inflation-forecasting",
        "Mensah, H. (2026). Ghana Inflation Analysis and Forecasting: verified monthly dataset,\n"
        "rolling-origin forecast evaluation and business intelligence layer [Data set, code and\n"
        "documentation]. GitHub. https://github.com/mensahayford/ghana-inflation-forecasting",
    ),
    (
        'The topic **"Ghana Inflation Analysis and Forecasting Using Business Intelligence and Machine\n'
        'Learning"** cannot be defended as a purely technical exercise.',
        'The topic **"Ghana Inflation Analysis and Forecasting"** cannot be defended as a purely\n'
        "technical exercise.",
    ),
]


def main() -> None:
    root = Path.cwd()
    targets = []
    for pattern in ("*.md", "Documentation/*.md", "Research/*.md", "Research/scripts/*.py"):
        targets.extend(sorted(root.glob(pattern)))
    targets.extend(sorted(root.glob("Notebooks/*.ipynb")))
    targets.extend(sorted(root.glob(".opencode/skills/*/*.md")))

    total_files = 0
    total_hits = 0
    for path in sorted(set(targets)):
        text = path.read_text(encoding="utf-8")
        original = text
        for old, new in WRAPPED:
            text = text.replace(old, new)
        hits = text.count(OLD)
        text = text.replace(OLD, NEW)
        if text != original:
            path.write_text(text, encoding="utf-8")
            total_files += 1
            total_hits += hits
            print(f"{hits:2d}  {path.as_posix()}")

    print(f"\n{total_hits} title occurrences replaced across {total_files} files")

    # Notebooks must remain valid JSON after a text-level edit.
    for nb_path in sorted(root.glob("Notebooks/*.ipynb")):
        with nb_path.open(encoding="utf-8") as handle:
            json.load(handle)
    print("all notebooks parse as valid JSON")

    # Nothing outside gitignored checkpoints should still carry the old title.
    leftovers = []
    for path in sorted(set(targets)):
        if OLD in path.read_text(encoding="utf-8"):
            leftovers.append(path.as_posix())
    print("files still containing the old title:", leftovers or "none")


if __name__ == "__main__":
    main()
