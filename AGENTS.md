# Repository guidance for Codex

This repository packages a cross-agent Skill for Buffett-style compounder research.

## Project expectations

- Keep `SKILL.md` concise enough for agent activation. Move detailed methodology into `references/`.
- Do not hard-code live stock data in the skill instructions. Use examples only in `examples/`.
- Treat all financial data as stale unless retrieved during the active research run.
- Any generated investment report must include source names, access dates, fiscal periods, currency units, and uncertainty notes.
- Run `python scripts/validate_project.py .` after changing project structure.
- Run `make test` after changing scripts or source-validation behavior.
- Never commit API keys, paid-data exports, brokerage credentials, or user portfolio holdings.

## Coding style

- Use Python standard library by default.
- Keep scripts deterministic and able to run offline on example CSV/JSON files.
- External market-data integrations should be adapters, not required dependencies.
- Fail with clear validation errors when required columns or fields are missing.
