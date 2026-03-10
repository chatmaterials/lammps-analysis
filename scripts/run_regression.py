#!/usr/bin/env python3

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, *args], cwd=ROOT, text=True, capture_output=True, check=True)


def run_json(*args: str):
    return json.loads(run(*args).stdout)


def ensure(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    single = run_json("scripts/analyze_lammps_result.py", "fixtures/completed", "--json")
    ensure(single["completed"] is True, "completed fixture should be complete")
    ensure(single["last_thermo"]["Step"] == "100", "single-run thermo should parse")

    compare = run_json("scripts/compare_lammps_results.py", "fixtures/compare/alpha", "fixtures/compare/beta", "--json")
    ensure(compare["results"][0]["path"].endswith("alpha"), "alpha should have lower last Etotal than beta")
    ensure(compare["results"][1]["last_etotal"] > compare["results"][0]["last_etotal"], "beta should be higher in energy")

    print("lammps-analysis regression passed")


if __name__ == "__main__":
    main()
