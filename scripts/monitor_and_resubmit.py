#!/usr/bin/env python3
"""Monitor VASP folders and prepare dry-run resubmission commands."""
from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path


def classify(folder: Path) -> tuple[str, str]:
    try:
        with open(folder / "OUTCAR", errors="ignore") as f:
            text = f.read()
    except (FileNotFoundError, NotADirectoryError):
        return "not_started", "no OUTCAR"
    # Check each marker near the end first, retaining precedence across the whole log.
    marker = "reached required accuracy"
    if text.find(marker, -4096) >= 0 or marker in text:
        return "converged", "accuracy marker found"
    for pattern, reason in (("ZBRENT", "ZBRENT line search issue"), ("BRMIX", "charge mixing issue")):
        if text.find(pattern, -1024) >= 0 or (pattern[0] in text and pattern in text):
            return "failed_known", reason
    contcar = folder / "CONTCAR"
    if contcar.exists() and contcar.stat().st_size > 0 and (folder / "submit.sh").exists():
        return "restart_candidate", "CONTCAR and submit.sh exist"
    return "needs_review", "no convergence marker"


def main() -> None:
    parser = argparse.ArgumentParser(description="Monitor VASP jobs and optionally resubmit restart candidates.")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--submit-cmd", default="sbatch submit.sh", help="Command to run inside job folder")
    parser.add_argument("--execute", action="store_true", help="Actually submit restart candidates. Default is dry run.")
    parser.add_argument("-o", "--output", default="monitor_status.csv")
    args = parser.parse_args()

    rows = []
    for folder in sorted({p.parent for p in Path(args.root).rglob("OUTCAR")}):
        status, reason = classify(folder)
        command = args.submit_cmd if status == "restart_candidate" else ""
        rows.append({"folder": str(folder), "status": status, "reason": reason, "command": command})
        if args.execute and command:
            print(f"submitting in {folder}: {command}")
            subprocess.run(command, cwd=folder, shell=True, check=False)
        elif command:
            print(f"dry-run: cd {folder} && {command}")

    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["folder", "status", "reason", "command"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.output} with {len(rows)} rows")


if __name__ == "__main__":
    main()
