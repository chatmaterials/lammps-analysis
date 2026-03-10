#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path

from analyze_lammps_result import analyze_path


def to_float(value: str | None) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def compare(paths: list[Path]) -> dict[str, object]:
    records = [analyze_path(path) for path in paths]
    for record in records:
        etotal = to_float(record["last_thermo"].get("Etotal")) if record["last_thermo"] else None
        record["last_etotal"] = etotal
    records.sort(key=lambda item: (item["last_etotal"] is None, item["last_etotal"]))
    return {"results": records}


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare multiple LAMMPS result directories.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    payload = compare([Path(path).expanduser().resolve() for path in args.paths])
    if args.json:
        print(json.dumps(payload, indent=2))
        return
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
