#!/usr/bin/env python3
"""Validate the basic Agent Skill project structure."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED = [
    "SKILL.md",
    "README.md",
    "references/evaluation-framework.md",
    "references/intrinsic-value-framework.md",
    "references/data-source-guide.md",
    "templates/stock_report_template.md",
    "scripts/score_companies.py",
    "scripts/calculate_intrinsic_value.py",
]

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(skill_md: str) -> dict[str, str]:
    lines = skill_md.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = lines[1:].index("---") + 1
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter must end with ---") from exc
    data: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip().strip('"')
    return data


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (root / rel).exists():
            errors.append(f"Missing required file: {rel}")
    skill_path = root / "SKILL.md"
    if skill_path.exists():
        try:
            fm = parse_frontmatter(skill_path.read_text(encoding="utf-8"))
            name = fm.get("name", "")
            desc = fm.get("description", "")
            if not NAME_RE.match(name):
                errors.append("SKILL.md name must be lowercase hyphenated alphanumeric")
            if not desc:
                errors.append("SKILL.md description is required")
            if len(desc) > 1024:
                errors.append("SKILL.md description exceeds 1024 characters")
            if "<" in desc or ">" in desc:
                errors.append("SKILL.md description should not contain angle brackets")
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Agent Skill project structure")
    parser.add_argument("root", type=Path, nargs="?", default=Path("."))
    args = parser.parse_args(argv)
    errors = validate(args.root)
    if errors:
        print("Project validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Project validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
