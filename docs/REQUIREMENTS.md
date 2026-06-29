# Like Buffett Skill - Requirements Document

Version: 1.1.0  
Date: 2026-06-29  
Author: like-buffett contributors

## 1. Purpose

Build a reusable Skill that lets Codex, Claude, and other Agent Skills-compatible agents research Korean and U.S.-listed equities through a Buffett/Munger-style long-term compounder framework. The Skill must support candidate discovery, structured research, intrinsic value calculation, 10x/100x scenario thinking, standardized scoring, and report generation.

## 2. Target users

- Individual investors doing long-term research.
- Analysts building watchlists of Korean and U.S. hidden compounders.
- Developers who want a repeatable stock-research workflow for Codex or Claude.
- Research teams that need a consistent template for company deep dives.

## 3. Supported markets

### Required

- Korea: KOSPI, KOSDAQ, KONEX where data is available.
- United States: NYSE, Nasdaq, NYSE American.

### Optional future extension

- Japan, Taiwan, India, Europe, and ADRs.
- ETF/holding-company look-through analysis.

## 4. Non-goals

- Automated trading or brokerage execution.
- Personalized financial advice.
- Guaranteed price targets or return forecasts.
- Reliance on stale embedded stock data.
- Replacement for audited filings or professional due diligence.

## 5. Compatibility requirements

The project must be valid as an Agent Skill folder:

- One top-level folder.
- Required `SKILL.md` file.
- YAML frontmatter with `name` and `description`.
- Optional `scripts/`, `references/`, `templates/`, `assets/`, and `agents/` directories.
- Folder can be zipped and uploaded or placed into a local skill path.

The project should also include:

- `AGENTS.md` for Codex project-level guidance.
- `agents/openai.yaml` for optional Codex app metadata.
- `README.md` with Claude and Codex installation instructions.
- Validation script to check folder structure.

## 6. Functional requirements

### 6.1 Universe construction

The Skill shall instruct the agent to:

- Build a candidate universe from Korea and U.S.-listed names.
- Allow user filters by market cap, sector, profitability, liquidity, valuation, or quality.
- Separate established quality businesses from speculative optionality names.
- Exclude or flag companies with severe disclosure, governance, solvency, or auditor issues.

### 6.2 Data collection

The Skill shall require fresh data collection for each run:

- Company filings.
- Latest financial statements.
- Market cap and share count.
- Revenue, operating profit, net income, free cash flow.
- Debt, cash, dilution, ROE, ROIC, margins.
- Market position, competitors, customer concentration, industry trends.
- Source name, source URL or citation, period, and access date.

### 6.3 Quantitative pre-screening

The project shall include a Python script that:

- Reads a CSV of current company metrics.
- Calculates a preliminary score using the five-axis framework.
- Outputs a ranked CSV.
- Runs offline on sample data.
- Does not require paid APIs.

### 6.4 Qualitative research workflow

The Skill shall force every company section to answer:

1. What position does the company hold in its market?
2. Who are direct and adjacent competitors?
3. Does the company have consumer, B2B, professional, or no meaningful brand recognition?
4. Is the company linked to durable future trends or future industries?

### 6.5 Scoring model

The Skill shall use five weighted axes:

| Axis | Weight |
|---|---:|
| Business understandability | 15% |
| Economic moat and market position | 25% |
| Financial quality | 20% |
| Growth runway and future trend linkage | 25% |
| Price and margin of safety | 15% |

Each axis must be scored 1 to 5 with rationale. Composite score must be calculated from the weighted average.

### 6.6 Candidate classification

The Skill shall classify candidates as:

- Top-tier compounder candidate.
- Strong watchlist or 10x candidate.
- Deep-dive only with valuation/catalyst.
- Watch/reject.
- High-risk 100x optionality.

### 6.7 Scenario analysis

The Skill shall require explicit scenario math:

- Current market cap.
- Future market cap needed for 10x or 100x.
- Revenue, margin, earnings, multiple, and dilution assumptions.
- Base case, upside case, downside case where useful.
- Falsification triggers.

### 6.8 Intrinsic value calculation

The Skill shall support single-stock Buffett-style intrinsic value calculation:

- Estimate normalized owner earnings or use normalized free cash flow as a stated proxy.
- Project explicit owner earnings and discount cash flows.
- Add discounted terminal value.
- Adjust for net cash, debt, and other financial claims.
- Divide by diluted shares outstanding.
- Calculate intrinsic value per share, margin-of-safety buy-below price, current price comparison, and upside/downside.
- Support bear/base/bull scenarios where assumptions are uncertain.
- Require fresh sources for owner earnings, shares, cash, debt, and current price.

### 6.9 Report generation

The Skill shall support outputs in:

- Markdown.
- PDF via the user's agent/document tools.
- CSV for score outputs.
- JSON company cards for structured reuse.

A full report shall include:

- Cover/title information.
- Disclaimer.
- Executive summary.
- Methodology.
- Ranking table.
- Company deep dives.
- Risks and watchlist.
- Next research checklist.
- Source notes.

## 7. Data source requirements

### Korea

Preferred sources:

- DART.
- KRX/KIND.
- Company investor relations pages.
- Annual and quarterly reports.
- Reputable financial data providers where available.

### United States

Preferred sources:

- SEC EDGAR filings.
- Company investor relations pages.
- Annual reports, 10-K, 10-Q, 8-K, DEF 14A.
- Reputable financial data providers where available.

### Source quality rules

- Use primary filings for financial numbers when possible.
- Use company IR for current strategy and segment information.
- Use industry reports and reputable news only for market context.
- Do not cite unsupported rumors as facts.
- Include access dates.

## 8. Risk and compliance requirements

Every generated report must:

- State that it is research/education, not financial advice.
- Avoid guarantee language.
- Disclose uncertainty and data limitations.
- Identify severe red flags clearly.
- Separate speculative 100x candidates from Buffett-style quality candidates.
- Avoid recommending position sizing unless the user explicitly requests a framework.

## 9. Technical requirements

- Python 3.10 or newer.
- Standard library only for bundled scripts.
- No API keys in repository.
- Scripts must run offline on examples.
- Project validation must pass with `python scripts/validate_project.py .`.
- Scoring tests must pass with `python tests/test_score_companies.py`.
- Intrinsic value tests must pass with `python tests/test_calculate_intrinsic_value.py`.

## 10. Security requirements

- Do not store user portfolio holdings by default.
- Do not include brokerage credentials or trading APIs.
- Do not commit paid data exports unless licensing permits.
- Do not include hidden prompt injection or network calls in scripts.
- Keep scripts auditable and deterministic.

## 11. Acceptance criteria

The delivered ZIP is acceptable if:

- It contains one top-level folder.
- The top-level folder has `SKILL.md` with valid `name` and `description`.
- It has README, requirements document, methodology references, templates, examples, and scripts.
- Validation and test scripts pass.
- Example scoring and markdown report generation run successfully.
- Example intrinsic value calculation runs successfully.
- The package can be installed as a Claude custom skill or Codex skill folder.

## 12. Future enhancements

- Add live DART/SEC fetch adapters.
- Add yfinance or paid-data adapters as optional modules.
- Add PDF rendering pipeline.
- Add automated citation extraction.
- Add sector-specific scoring overlays.
- Add portfolio-level correlation and exposure analysis.
- Add valuation model templates.
