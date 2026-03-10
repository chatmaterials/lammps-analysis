#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_text(path: Path) -> str:
    return path.read_text(errors="ignore") if path.exists() else ""


def find_log(path: Path) -> Path | None:
    for name in ("log.lammps", "log"):
        candidate = path / name
        if candidate.exists():
            return candidate
    candidates = sorted(path.glob("log*"))
    return candidates[0] if candidates else None


def analyze_path(path: Path) -> dict[str, object]:
    log = find_log(path)
    text = read_text(log) if log else ""
    headers: list[str] = []
    last_values: list[str] = []
    for raw_line in text.splitlines():
        parts = raw_line.split()
        if not parts:
            continue
        if parts[0] == "Step":
            headers = parts
            last_values = []
            continue
        if headers and len(parts) == len(headers):
            try:
                [float(item) for item in parts]
            except ValueError:
                continue
            last_values = parts
    thermo = dict(zip(headers, last_values)) if headers and last_values else {}
    completed = "Loop time of" in text
    observations = ["LAMMPS run completed." if completed else "LAMMPS run appears incomplete."]
    if "nan" in text.lower():
        observations.append("NaN values were detected in the thermo output.")
    return {
        "path": str(path),
        "completed": completed,
        "last_thermo": thermo,
        "observations": observations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a LAMMPS result directory.")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    record = analyze_path(Path(args.path).expanduser().resolve())
    if args.json:
        print(json.dumps(record, indent=2))
        return
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
