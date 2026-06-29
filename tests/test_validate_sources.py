#!/usr/bin/env python3
"""Smoke tests for validate_sources.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_sources.py"


def run_validator(text: str) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.md"
        report.write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), str(report)], text=True, capture_output=True)


def main() -> int:
    good = run_validator(
        "# Report\n\n"
        "This is not personalized financial advice.\n\n"
        "## Sources\n\n"
        "- Filing, SEC, accessed 2026-06-29. https://example.com/filing\n"
    )
    assert good.returncode == 0, good.stdout + good.stderr

    header_date_only = run_validator(
        "# Report\n\n"
        "Date: 2026-06-29\n\n"
        "This is not personalized financial advice.\n\n"
        "## Sources\n\n"
        "- Filing, SEC. https://example.com/filing\n"
    )
    assert header_date_only.returncode == 1, header_date_only.stdout + header_date_only.stderr
    assert "No source access dates found" in header_date_only.stdout

    print("validate_sources tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
