# Project Architecture

Version: 1.1.0

```text
like-buffett-skill/
├── SKILL.md                         # Required cross-agent skill manifest and workflow
├── README.md                        # Installation and usage guide
├── AGENTS.md                        # Codex repository guidance
├── agents/openai.yaml               # Optional Codex UI metadata
├── assets/                          # Icon and cover art
├── docs/                            # Requirements and project documentation
├── references/                      # Detailed methodology loaded on demand
├── templates/                       # Report templates and schemas
├── scripts/                         # Helper scripts
├── examples/                        # Offline examples
├── tests/                           # Smoke tests
├── pyproject.toml                   # Project metadata
├── Makefile                         # Common commands
└── manifest.txt                     # File manifest
```

## Progressive disclosure design

- `SKILL.md` contains only the core workflow, scoring rubric, and pointers.
- Detailed instructions live in `references/` so the agent reads them only when needed.
- Scripts are optional helpers and do not replace live research.
- Templates provide deterministic output structure.

## Main data flow

```text
User request
  -> Skill activation
  -> Scope and universe definition
  -> Fresh data collection from filings/IR/market sources
  -> Quantitative pre-screen from CSV where useful
  -> Intrinsic value calculation for specific-stock valuation requests
  -> Qualitative company-card creation
  -> Score and classify candidates
  -> Build markdown/PDF report
  -> Validate sources and risk language
```

## Script responsibilities

- `score_companies.py`: quantitative pre-screening from CSV.
- `calculate_intrinsic_value.py`: Buffett-style owner-earnings DCF and fair value per share calculator.
- `build_report_from_cards.py`: markdown report from structured JSON company cards.
- `validate_sources.py`: simple source hygiene checker.
- `validate_project.py`: package structure checker.

## Why scripts are standard-library only

The skill should work in restricted agent shells without installing dependencies. Live data adapters can be added later as optional extensions.
