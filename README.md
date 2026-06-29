# Like Buffett Skill

Version: 1.1.0.0  
Author: like-buffett contributors

This project is a Codex- and Claude-compatible Agent Skill for screening Korean and U.S.-listed equities through a Buffett/Munger-style long-term compounder lens. It is designed to reproduce the research process used in the Korean hidden-compounder reports: candidate screening, five-axis scoring, market position review, competitor review, brand assessment, future trend linkage, financial quality review, intrinsic value calculation, and 10x/100x scenario analysis.

## Documentation

- English: this README.
- Korean: [docs/README_KO.md](docs/README_KO.md).

## What this skill does

- Screens KRX and U.S.-listed equities for long-term 10x or 100x potential.
- Separates Buffett-style quality compounders from high-risk 100x optionality names.
- Forces current-data verification and source citation.
- Calculates Buffett-style intrinsic value per share and margin-of-safety buy-below prices for specific stocks.
- Provides report templates, score rubrics, risk checklists, and helper scripts.
- Produces ranked candidate lists and company-by-company research sections.

## Compatibility

The skill uses the open Agent Skills folder pattern: one top-level folder with a required `SKILL.md`, optional `scripts/`, `references/`, `templates/`, `assets/`, and `agents/` metadata. The same package can be used with Claude Skills or OpenAI Codex Skills.

## Installation

### Claude

Create a clean zip and upload it as a custom Skill in Claude, or place the folder in a Claude Code plugin/skill location according to your workspace setup.

```bash
make package
```

The zip is written to `dist/like-buffett-skill.zip` and excludes local audit artifacts, caches, and macOS resource metadata.

### Codex local

Place the folder under a Codex skill scan path, for example:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R like-buffett-skill "${CODEX_HOME:-$HOME/.codex}/skills/like-buffett"
```

For a repository-scoped skill:

```bash
mkdir -p .agents/skills
cp -R like-buffett-skill .agents/skills/like-buffett
```

### OpenAI hosted skill upload

Upload `dist/like-buffett-skill.zip` after running `make package`.

## Quick start

1. Ask the agent: "Use the like-buffett skill to screen Korea and U.S. listed stocks for 10x candidates."
2. The agent should collect fresh financial data and filings.
3. Optionally use the quantitative pre-screen script:

```bash
python scripts/score_companies.py examples/sample_companies.csv --output /tmp/screened.csv
```

4. Fill company cards using `templates/company_card_schema.json`.
5. Build a markdown report:

```bash
python scripts/build_report_from_cards.py examples/sample_company_cards.json --output /tmp/report.md
```

For a single-stock intrinsic value calculation:

```bash
python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --output /tmp/intrinsic_value.json
python scripts/calculate_intrinsic_value.py examples/sample_intrinsic_value_input.json --format markdown --output /tmp/intrinsic_value.md
```

## Important limitations

- This project does not guarantee returns and does not provide personalized investment advice.
- The helper scripts are not a data provider. They score data that the agent or user supplies.
- Intrinsic value outputs are scenario estimates, not price target guarantees or investment advice.
- Live market data, filings, and company disclosures must be refreshed each time the skill is used.
- The 100x bucket is intentionally speculative and should be separated from Buffett-style quality candidates.
