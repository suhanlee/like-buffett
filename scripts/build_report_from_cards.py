#!/usr/bin/env python3
"""Build a markdown report from company-card JSON.

The JSON schema is documented in templates/company_card_schema.json. This script
is deliberately simple so it can run in Codex, Claude Code, or a local shell
without external dependencies.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List

WEIGHTS = {
    "understandability": 0.15,
    "moat": 0.25,
    "financial_quality": 0.20,
    "runway": 0.25,
    "valuation": 0.15,
}


def calc_composite(scores: Dict[str, Any]) -> float:
    total = 0.0
    for key, weight in WEIGHTS.items():
        total += float(scores.get(key, 0) or 0) * weight
    return round(total, 2)


def md_list(items: Iterable[str]) -> str:
    values = [str(x).strip() for x in items if str(x).strip()]
    if not values:
        return "- Not available"
    return "\n".join(f"- {x}" for x in values)


def table_cell(value: Any) -> str:
    """Escape text for a single markdown table cell."""
    text = str(value if value is not None else "").replace("\n", " ").strip()
    return text.replace("|", "\\|")


def sources_md(sources: List[Dict[str, Any]]) -> str:
    if not sources:
        return "- Source list not provided."
    lines = []
    for src in sources:
        title = src.get("title", "Untitled source")
        publisher = src.get("publisher", "unknown publisher")
        url = src.get("url", "")
        accessed = src.get("accessed", "access date unknown")
        supports = src.get("supports", "")
        if url:
            lines.append(f"- {title}, {publisher}, accessed {accessed}. {url}  ")
        else:
            lines.append(f"- {title}, {publisher}, accessed {accessed}.  ")
        if supports:
            lines.append(f"  - Supports: {supports}")
    return "\n".join(lines)


def intrinsic_value_md(valuation: Dict[str, Any]) -> str:
    if not valuation:
        return ""
    currency = valuation.get("currency", "")
    rows = [
        ("Owner earnings", valuation.get("owner_earnings", "")),
        ("Discount rate", valuation.get("discount_rate", "")),
        ("Terminal growth rate", valuation.get("terminal_growth_rate", "")),
        ("Net cash", valuation.get("net_cash", "")),
        ("Shares outstanding", valuation.get("shares_outstanding", "")),
        ("Intrinsic value per share", valuation.get("intrinsic_value_per_share", "")),
        ("Buy-below price", valuation.get("buy_below_price", "")),
        ("Current price", valuation.get("current_price", "")),
        ("Upside/downside to intrinsic value", valuation.get("upside_downside_to_intrinsic_value", "")),
    ]
    table = ["| Metric | Value |", "|---|---:|"]
    for metric, value in rows:
        if value != "":
            suffix = f" {currency}" if metric in {"Intrinsic value per share", "Buy-below price", "Current price"} else ""
            table.append(f"| {table_cell(metric)} | {table_cell(value)}{suffix} |")
    note = valuation.get("owner_earnings_note", "")
    if note:
        table.extend(["", f"Owner earnings note: {note}"])
    return "\n".join(table)


def company_section(card: Dict[str, Any]) -> str:
    scores = card.get("scores", {}) or {}
    if not scores.get("composite"):
        scores["composite"] = calc_composite(scores)
    competitors = card.get("competitors", {}) or {}
    financials = card.get("financial_snapshot", {}) or {}
    rationales = card.get("score_rationales", {}) or {}

    return f"""## {card.get('company_name', 'Unknown company')} ({card.get('ticker', 'N/A')})

### Company snapshot

- Exchange: {card.get('exchange', 'N/A')}
- Market: {card.get('market', 'N/A')}
- Market cap: {card.get('market_cap', 'N/A')}
- Category: {card.get('category', 'N/A')}
- Business summary: {card.get('business_summary', 'N/A')}

### Current market position

{card.get('market_position', 'N/A')}

### Competitors

- Direct competitors: {', '.join(competitors.get('direct', []) or ['N/A'])}
- Adjacent competitors/substitutes: {', '.join(competitors.get('adjacent', []) or ['N/A'])}
- Global peers: {', '.join(competitors.get('global_peers', []) or ['N/A'])}

### Brand recognition

{card.get('brand_recognition', 'N/A')}

### Future trend linkage

{md_list(card.get('future_trends', []))}

### Financial snapshot

| Metric | Value |
|---|---:|
| Revenue | {financials.get('revenue', 'N/A')} |
| Operating profit | {financials.get('operating_profit', 'N/A')} |
| Net income | {financials.get('net_income', 'N/A')} |
| Free cash flow | {financials.get('free_cash_flow', 'N/A')} |
| Balance sheet | {financials.get('balance_sheet', 'N/A')} |
| ROE/ROIC | {financials.get('roe_roic', 'N/A')} |
| Period | {financials.get('period', 'N/A')} |

### Intrinsic value

{intrinsic_value_md(card.get('intrinsic_value', {}) or {}) or 'Not calculated.'}

### Strengths

{md_list(card.get('strengths', []))}

### Weaknesses and risks

{md_list(card.get('weaknesses', []))}

### 10x path

{card.get('ten_x_path', 'N/A')}

### 100x optionality

{card.get('hundred_x_optionality', 'N/A')}

### Falsification checklist

{md_list(card.get('falsification_checklist', []))}

### Scorecard

| Axis | Score | Rationale |
|---|---:|---|
| Business understandability | {scores.get('understandability', 'N/A')} | {rationales.get('understandability', '')} |
| Economic moat and market position | {scores.get('moat', 'N/A')} | {rationales.get('moat', '')} |
| Financial quality | {scores.get('financial_quality', 'N/A')} | {rationales.get('financial_quality', '')} |
| Growth runway and future trend linkage | {scores.get('runway', 'N/A')} | {rationales.get('runway', '')} |
| Price and margin of safety | {scores.get('valuation', 'N/A')} | {rationales.get('valuation', '')} |
| Composite | {scores.get('composite', 'N/A')} | {rationales.get('composite', '')} |

### Sources

{sources_md(card.get('sources', []))}
"""


def build_report(payload: Dict[str, Any]) -> str:
    cards = payload.get("cards", [])
    today = dt.date.today().isoformat()
    author = payload.get("author", "like-buffett contributors")
    title = payload.get("title", "Buffett-Style Compounder Research Report")
    universe = payload.get("universe", "Korea and U.S. listed equities")
    ranked = sorted(cards, key=lambda c: float((c.get("scores") or {}).get("composite") or 0), reverse=True)

    ranking_lines = ["| Rank | Ticker | Company | Category | Composite | Main thesis | Main risk |", "|---:|---|---|---|---:|---|---|"]
    for i, card in enumerate(ranked, 1):
        scores = card.get("scores", {}) or {}
        composite = scores.get("composite") or calc_composite(scores)
        thesis = (card.get("strengths") or [""])[0]
        risk = (card.get("weaknesses") or [""])[0]
        ranking_lines.append(
            f"| {i} | {table_cell(card.get('ticker',''))} | {table_cell(card.get('company_name',''))} | "
            f"{table_cell(card.get('category',''))} | {table_cell(composite)} | {table_cell(thesis)} | {table_cell(risk)} |"
        )

    sections = "\n".join(company_section(card) for card in ranked)
    return f"""# {title}

Version: {payload.get('version', '1.0.0')}  
Author: {author}  
Date: {today}  
Universe: {universe}

## Disclaimer

This report is for research and education only. It is not personalized financial advice, a solicitation, or a guarantee of returns.

## Methodology

Companies are scored on five axes: business understandability, economic moat and market position, financial quality, growth runway and future trend linkage, and price/margin of safety. The 100x bucket is treated as speculative optionality rather than a base-case forecast.

## Ranked candidates

{chr(10).join(ranking_lines)}

## Company deep dives

{sections}
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Build markdown report from company-card JSON")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", "-o", type=Path, default=Path("compounder_report.md"))
    args = parser.parse_args()

    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = build_report(payload)
        args.output.write_text(report, encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote report to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
