#!/usr/bin/env python3
"""Smoke tests for calculate_intrinsic_value.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "calculate_intrinsic_value.py"
SAMPLE = ROOT / "examples" / "sample_intrinsic_value_input.json"


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "valuation.json"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(SAMPLE), "--output", str(output)],
            text=True,
            capture_output=True,
        )
        assert result.returncode == 0, result.stderr
        data = json.loads(output.read_text(encoding="utf-8"))
        assert set(data["scenarios"]) == {"bear", "base", "bull"}
        base = data["scenarios"]["base"]
        assert base["intrinsic_value_per_share"] > 0
        assert base["buy_below_price"] < base["intrinsic_value_per_share"]
        assert "upside_downside_to_intrinsic_value" in base

        markdown = Path(tmp) / "valuation.md"
        md_result = subprocess.run(
            [sys.executable, str(SCRIPT), str(SAMPLE), "--format", "markdown", "--output", str(markdown)],
            text=True,
            capture_output=True,
        )
        assert md_result.returncode == 0, md_result.stderr
        assert "Intrinsic value/share" in markdown.read_text(encoding="utf-8")

    print("calculate_intrinsic_value tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
