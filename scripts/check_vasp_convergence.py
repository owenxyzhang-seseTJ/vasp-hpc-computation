#!/usr/bin/env python3
"""Batch classify VASP calculation folders."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

KNOWN_ERRORS = {
    "ZBRENT": "line_search_or_geometry_issue",
    "EDDDAV": "electronic_diagonalization_issue",
    "BRMIX": "charge_mixing_issue",
    "Sub-Space-Matrix is not hermitian": "electronic_issue",
}


def classify(folder: Path) -> dict:
    for name in ("OUTCAR", "OSZICAR"):
        try:
            with open(folder / name, errors="ignore") as f:
                text = f.read()
            break
        except (FileNotFoundError, NotADirectoryError):
            continue
    else:
        return {"folder": str(folder), "status": "not_started", "reason": "no OUTCAR/OSZICAR", "suggestion": "check submission"}
    # Check each marker near the end first, retaining precedence across the whole log.
    marker = "reached required accuracy"
    if text.find(marker, -4096) >= 0 or marker in text:
        return {"folder": str(folder), "status": "converged", "reason": "accuracy marker found", "suggestion": "parse energy"}
    for pattern, reason in KNOWN_ERRORS.items():
        if text.find(pattern, -1024) >= 0 or (pattern[0] in text and pattern in text):
            return {"folder": str(folder), "status": "failed_known", "reason": reason, "suggestion": "inspect and apply minimal repair after approval"}
    contcar = folder / "CONTCAR"
    if contcar.exists() and contcar.stat().st_size > 0:
        return {"folder": str(folder), "status": "incomplete", "reason": "CONTCAR exists but no convergence marker", "suggestion": "consider restart from CONTCAR"}
    return {"folder": str(folder), "status": "failed_unknown", "reason": "output exists but no known marker", "suggestion": "human review"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify VASP convergence status in subfolders.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("-o", "--output", default="vasp_status.csv")
    args = parser.parse_args()
    root = Path(args.root)
    folders = sorted({p.parent for name in ("OUTCAR", "OSZICAR") for p in root.rglob(name)})
    rows = [classify(f) for f in folders or [root]]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["folder", "status", "reason", "suggestion"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.output} with {len(rows)} rows")


if __name__ == "__main__":
    main()
