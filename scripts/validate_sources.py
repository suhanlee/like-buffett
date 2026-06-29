#!/usr/bin/env python3
"""Lightweight source hygiene checker for generated markdown reports."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://\S+")
ACCESSED_DATE_RE = re.compile(r"\baccessed\s+20\d{2}-\d{2}-\d{2}\b", re.IGNORECASE)


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    warnings: list[str] = []
    if "not personalized financial advice" not in text.lower() and "not financial advice" not in text.lower():
        warnings.append("Missing research-only / not financial advice language.")
    if not URL_RE.search(text):
        warnings.append("No URLs found. Add source URLs or platform citations before finalizing.")
    if not ACCESSED_DATE_RE.search(text):
        warnings.append("No source access dates found. Add 'accessed YYYY-MM-DD' to source notes.")
    if "Sources" not in text and "sources" not in text:
        warnings.append("No Sources section found.")
    if "N/A" in text:
        warnings.append("Report still contains N/A placeholders.")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate source hygiene in a markdown report")
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    warnings = validate(args.report)
    if warnings:
        print("Source hygiene warnings:")
        for warning in warnings:
            print(f"- {warning}")
        return 1
    print("Source hygiene checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
