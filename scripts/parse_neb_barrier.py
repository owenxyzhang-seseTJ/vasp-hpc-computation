#!/usr/bin/env python3
"""Parse VASP NEB image energies and compute a diffusion barrier."""
from __future__ import annotations

import argparse
import csv
import os
import re
from pathlib import Path

NUMBER = r"([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?)"
TOTEN_RE = re.compile(r"free\s+energy\s+TOTEN\s+=\s+" + NUMBER)
F_RE = re.compile(r"F=\s*" + NUMBER)
EV_TO_KJMOL = 96.48533212


def image_dirs(root: Path) -> list[Path]:
    dirs = [p for p in root.iterdir() if p.is_dir() and p.name.isdigit()]
    return sorted(dirs, key=lambda p: int(p.name))


def parse_energy(folder: Path) -> float | None:
    for name, pattern in (("OUTCAR", TOTEN_RE), ("OSZICAR", F_RE)):
        try:
            with open(folder / name, errors="ignore") as f:
                # Read only the tail of a large standard OUTCAR. Fall back to
                # the full stream for truncated runs and other encodings.
                if (os.fstat(f.fileno()).st_size > 16384 and f.seekable()
                        and f.encoding.lower() in ("utf-8", "ascii")):
                    f.buffer.seek(-8192, os.SEEK_END)
                    tail = pattern.findall(f.read())
                    if tail:
                        return float(tail[-1])
                    f.seek(0)
                vals = pattern.findall(f.read())
                if vals:
                    return float(vals[-1])
        except (FileNotFoundError, NotADirectoryError):
            continue
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute NEB barrier from image OUTCAR/OSZICAR files.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("-o", "--output", default="neb_barrier.csv")
    args = parser.parse_args()

    rows = [(d.name, parse_energy(d)) for d in image_dirs(Path(args.root))]
    energies = [e for _, e in rows if e is not None]
    if not energies:
        raise SystemExit("no image energies found")
    e0 = energies[0]
    barrier_ev = max(energies) - e0
    barrier_kjmol = barrier_ev * EV_TO_KJMOL

    with open(args.output, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["image", "energy_ev", "relative_ev", "relative_kJ_mol"])
        for image, energy in rows:
            delta = None if energy is None else energy - e0
            writer.writerow([image, energy, delta, None if delta is None else delta * EV_TO_KJMOL])
    print(f"barrier = {barrier_ev:.6f} eV = {barrier_kjmol:.2f} kJ/mol")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
