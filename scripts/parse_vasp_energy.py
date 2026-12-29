#!/usr/bin/env python3
"""Parse final VASP energies and convergence hints from OUTCAR/OSZICAR files."""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

NUMBER = r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?)"
TOTEN_RE = re.compile(r"free\s+energy\s+TOTEN\s+=\s+" + NUMBER)
F_RE = re.compile(r"F=\s*" + NUMBER)

CONV_MARKERS = [
    "reached required accuracy",
    "General timing and accounting informations",
    "Voluntary context switches",
]
ERROR_PATTERNS = [
    "ZBRENT",
    "EDDDAV",
    "BRMIX",
    "Sub-Space-Matrix is not hermitian",
    "ERROR",
    "Error",
]


def read_text(path: Path) -> str:
    try:
        with open(path, errors="ignore") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def _row(path, energies, converged, errors=""):
    return {
        "path": str(path),
        "energy_ev": float(energies[-1]) if energies else None,
        "num_ionic_steps": len(energies),
        "converged_hint": converged,
        "errors": errors,
    }


def parse_outcar(path: Path) -> dict:
    text = read_text(path)
    # Successful runs usually end with a standard timing block.
    converged = any(text.find(marker, -4096) >= 0 for marker in CONV_MARKERS)
    if not converged:
        lower = text.lower()
        converged = any(marker.lower() in lower for marker in CONV_MARKERS)
    errors = ";".join(pat for pat in ERROR_PATTERNS if pat in text)
    return _row(path, TOTEN_RE.findall(text), converged, errors)


def parse_oszicar(path: Path) -> dict:
    energies = F_RE.findall(read_text(path))
    return _row(path, energies, bool(energies))


def collect(root: Path) -> list[dict]:
    outcars = sorted(root.rglob("OUTCAR"))
    if outcars:
        return [parse_outcar(p) for p in outcars]
    return [parse_oszicar(p) for p in sorted(root.rglob("OSZICAR"))]


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse VASP final energies from OUTCAR files.")
    parser.add_argument("root", nargs="?", default=".", help="Root directory to scan")
    parser.add_argument("-o", "--output", default="vasp_energies.csv", help="Output CSV path")
    args = parser.parse_args()

    rows = collect(Path(args.root))
    fields = ["path", "energy_ev", "num_ionic_steps", "converged_hint", "errors"]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.output} with {len(rows)} rows")


if __name__ == "__main__":
    main()
