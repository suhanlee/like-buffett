#!/usr/bin/env python3
"""Smoke tests for score_companies.py.

Run from repository root:
python tests/test_score_companies.py
"""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "score_companies.py"
SAMPLE = ROOT / "examples" / "sample_companies.csv"


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "scores.csv"
        result = subprocess.run([sys.executable, str(SCRIPT), str(SAMPLE), "--output", str(output)], text=True, capture_output=True)
        assert result.returncode == 0, result.stderr
        assert output.exists(), "Output file missing"
        rows = list(csv.DictReader(output.open(encoding="utf-8")))
        assert len(rows) == 3, "Expected three sample rows"
        for row in rows:
            score = float(row["score_composite"])
            assert 1.0 <= score <= 5.0, f"Composite score out of range: {score}"
            assert row["classification"], "Classification missing"
    print("score_companies tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
