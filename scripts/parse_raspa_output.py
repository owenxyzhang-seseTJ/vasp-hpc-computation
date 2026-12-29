#!/usr/bin/env python3
"""Heuristically parse common RASPA loading and energy lines from text outputs."""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

NUMBER = r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?)"
LABELS = {
    "absolute_loading": "average loading absolute",
    "excess_loading": "average loading excess",
    "host_guest_energy": "host-adsorbate energy:",
    "total_energy": "total energy:",
}
PATTERNS = {
    key: re.compile(label + (r"\s+\[.*?\]\s+" if key.endswith("_loading") else r"\s*") + NUMBER, re.I)
    for key, label in LABELS.items()
}


def parse_file(path: Path) -> dict:
    with open(path, errors="ignore") as f:
        text = f.read()
    row = {"path": str(path)}
    # Most summaries end the file. For missing fields skip a full regex scan
    # if the label is absent. Preserve regex case folding on Unicode input.
    start = len(text) - 512
    lower = None
    for key, pat in PATTERNS.items():
        vals = pat.findall(text, start)
        if start > 0 and not vals:
            if lower is None and text.isascii():
                lower = text.lower()
            if lower is None or LABELS[key] in lower:
                vals = pat.findall(text)
        row[key] = vals[-1] if vals else ""
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse common RASPA output quantities.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("-o", "--output", default="raspa_summary.csv")
    args = parser.parse_args()
    root = Path(args.root)
    files = sorted(root.rglob("*.data")) + sorted(root.rglob("*.out")) + sorted(root.rglob("output*"))
    # A path such as output.data belongs to two groups. Preserve both CSV rows.
    parsed = {p: parse_file(p) for p in dict.fromkeys(files) if p.is_file()}
    rows = [parsed[p] for p in files if p in parsed]
    fields = ["path", *PATTERNS]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.output} with {len(rows)} rows")


if __name__ == "__main__":
    main()
