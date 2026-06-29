#!/usr/bin/env python3
"""Quantitative pre-screen for Buffett-style compounder research.

This script scores a CSV of company metrics. It is not a data provider and does
not replace qualitative research. Use it to rank candidates after collecting
fresh financial data.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

REQUIRED_COLUMNS = {
    "ticker",
    "exchange",
    "company",
    "market",
    "currency",
    "market_cap",
}

WEIGHTS = {
    "business_understandability": 0.15,
    "moat": 0.25,
    "financial_quality": 0.20,
    "runway": 0.25,
    "valuation": 0.15,
}


def parse_float(value: object) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if text == "" or text.lower() in {"na", "n/a", "none", "null", "-"}:
        return None
    if text.endswith("%"):
        text = text[:-1]
    try:
        return float(text)
    except ValueError:
        return None


def clamp_score(value: float) -> float:
    return max(1.0, min(5.0, round(value, 2)))


def score_market_cap(market_cap: Optional[float], currency: str) -> float:
    """Optionality score from starting market cap size.

    KRW and USD thresholds are approximate and only used as a rough pre-screen.
    Smaller companies get higher optionality, but extremely tiny companies still
    require qualitative liquidity/governance review outside this script.
    """
    if market_cap is None or market_cap <= 0:
        return 3.0
    cur = (currency or "").upper()
    if cur == "KRW":
        # Input assumed in KRW billions if user follows template.
        if market_cap <= 200:
            return 5.0
        if market_cap <= 1000:
            return 4.5
        if market_cap <= 3000:
            return 3.5
        if market_cap <= 10000:
            return 2.5
        return 1.5
    # USD: input assumed in USD millions.
    if market_cap <= 200:
        return 5.0
    if market_cap <= 1000:
        return 4.5
    if market_cap <= 3000:
        return 3.5
    if market_cap <= 10000:
        return 2.5
    return 1.5


def score_growth(cagr: Optional[float], operating_margin: Optional[float], fcf_margin: Optional[float]) -> float:
    score = 3.0
    if cagr is not None:
        if cagr >= 30:
            score += 1.4
        elif cagr >= 20:
            score += 1.0
        elif cagr >= 12:
            score += 0.6
        elif cagr >= 5:
            score += 0.2
        elif cagr < 0:
            score -= 1.0
    if operating_margin is not None:
        if operating_margin >= 25:
            score += 0.5
        elif operating_margin >= 15:
            score += 0.3
        elif operating_margin < 0:
            score -= 1.0
    if fcf_margin is not None:
        if fcf_margin >= 15:
            score += 0.4
        elif fcf_margin < 0:
            score -= 0.6
    return clamp_score(score)


def score_financial_quality(row: Dict[str, str]) -> float:
    roe = parse_float(row.get("roe"))
    roic = parse_float(row.get("roic"))
    fcf_margin = parse_float(row.get("fcf_margin"))
    op_margin = parse_float(row.get("operating_margin"))
    net_debt_to_ebitda = parse_float(row.get("net_debt_to_ebitda"))
    debt_to_equity = parse_float(row.get("debt_to_equity"))
    dilution = parse_float(row.get("share_count_cagr_3y"))

    score = 3.0
    returns = [x for x in (roe, roic) if x is not None]
    if returns:
        avg_return = sum(returns) / len(returns)
        if avg_return >= 25:
            score += 1.0
        elif avg_return >= 15:
            score += 0.7
        elif avg_return >= 10:
            score += 0.3
        elif avg_return < 0:
            score -= 1.0
    if fcf_margin is not None:
        if fcf_margin >= 15:
            score += 0.7
        elif fcf_margin >= 5:
            score += 0.3
        elif fcf_margin < 0:
            score -= 0.7
    if op_margin is not None and op_margin < 0:
        score -= 0.8
    if net_debt_to_ebitda is not None:
        if net_debt_to_ebitda <= 0:
            score += 0.4
        elif net_debt_to_ebitda > 3:
            score -= 0.8
    elif debt_to_equity is not None:
        if debt_to_equity <= 50:
            score += 0.3
        elif debt_to_equity > 150:
            score -= 0.6
    if dilution is not None:
        if dilution <= 0:
            score += 0.2
        elif dilution > 5:
            score -= 0.7
    return clamp_score(score)


def score_valuation(row: Dict[str, str]) -> float:
    per = parse_float(row.get("per"))
    pbr = parse_float(row.get("pbr"))
    ev_ebitda = parse_float(row.get("ev_ebitda"))
    fcf_yield = parse_float(row.get("fcf_yield"))

    score = 3.0
    if per is not None and per > 0:
        if per <= 8:
            score += 0.9
        elif per <= 15:
            score += 0.5
        elif per <= 25:
            score += 0.1
        elif per > 50:
            score -= 0.8
    if pbr is not None and pbr > 0:
        if pbr <= 1:
            score += 0.4
        elif pbr > 5:
            score -= 0.4
    if ev_ebitda is not None and ev_ebitda > 0:
        if ev_ebitda <= 8:
            score += 0.5
        elif ev_ebitda > 25:
            score -= 0.6
    if fcf_yield is not None:
        if fcf_yield >= 8:
            score += 0.8
        elif fcf_yield >= 4:
            score += 0.3
        elif fcf_yield < 0:
            score -= 0.7
    return clamp_score(score)


def score_understandability(row: Dict[str, str]) -> float:
    recurring = parse_float(row.get("recurring_revenue_score"))
    # If the analyst supplied a manual 1-5 recurring/visibility score, use it as a proxy.
    if recurring is not None:
        return clamp_score(recurring)
    notes = (row.get("notes") or "").lower()
    score = 3.0
    simple_terms = ["consumer", "device", "software", "subscription", "medical", "parts", "materials", "brand"]
    complex_terms = ["holding", "biotech", "pre-revenue", "crypto", "spac", "derivative"]
    if any(term in notes for term in simple_terms):
        score += 0.5
    if any(term in notes for term in complex_terms):
        score -= 0.7
    return clamp_score(score)


def score_moat(row: Dict[str, str]) -> float:
    manual = parse_float(row.get("moat_manual_score"))
    if manual is not None:
        return clamp_score(manual)
    gross_margin = parse_float(row.get("gross_margin"))
    op_margin = parse_float(row.get("operating_margin"))
    founder_led = (row.get("founder_led") or "").strip().lower() in {"1", "true", "yes", "y"}
    score = 3.0
    if gross_margin is not None:
        if gross_margin >= 60:
            score += 0.7
        elif gross_margin >= 40:
            score += 0.4
        elif gross_margin < 20:
            score -= 0.4
    if op_margin is not None:
        if op_margin >= 25:
            score += 0.5
        elif op_margin < 5:
            score -= 0.4
    if founder_led:
        score += 0.2
    return clamp_score(score)


def score_row(row: Dict[str, str]) -> Dict[str, object]:
    market_cap = parse_float(row.get("market_cap"))
    cagr = parse_float(row.get("revenue_cagr_3y"))
    op_margin = parse_float(row.get("operating_margin"))
    fcf_margin = parse_float(row.get("fcf_margin"))

    understandability = score_understandability(row)
    moat = score_moat(row)
    financial_quality = score_financial_quality(row)
    runway_manual = parse_float(row.get("runway_score"))
    runway = clamp_score(runway_manual if runway_manual is not None else score_growth(cagr, op_margin, fcf_margin))
    valuation = score_valuation(row)
    size_optionality = score_market_cap(market_cap, row.get("currency", ""))

    composite = (
        WEIGHTS["business_understandability"] * understandability
        + WEIGHTS["moat"] * moat
        + WEIGHTS["financial_quality"] * financial_quality
        + WEIGHTS["runway"] * runway
        + WEIGHTS["valuation"] * valuation
    )
    composite = round(composite, 2)

    if composite >= 4.2:
        classification = "top-tier compounder candidate"
    elif composite >= 3.6:
        classification = "strong watchlist or 10x candidate"
    elif composite >= 3.0:
        classification = "deep-dive only with valuation/catalyst"
    else:
        classification = "watch/reject"

    hundred_x_optionality = "low"
    if size_optionality >= 4.5 and runway >= 4.0 and moat >= 3.5:
        hundred_x_optionality = "medium/high but speculative"
    elif size_optionality >= 4.0 and runway >= 3.5:
        hundred_x_optionality = "medium"

    out = dict(row)
    out.update(
        {
            "score_understandability": understandability,
            "score_moat": moat,
            "score_financial_quality": financial_quality,
            "score_runway": runway,
            "score_valuation": valuation,
            "score_size_optionality": size_optionality,
            "score_composite": composite,
            "classification": classification,
            "hundred_x_optionality": hundred_x_optionality,
        }
    )
    return out


def load_csv(path: Path) -> Tuple[List[Dict[str, str]], List[str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header row")
        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        rows = list(reader)
        return rows, list(reader.fieldnames)


def write_csv(rows: List[Dict[str, object]], output: Path, base_fields: List[str]) -> None:
    score_fields = [
        "score_understandability",
        "score_moat",
        "score_financial_quality",
        "score_runway",
        "score_valuation",
        "score_size_optionality",
        "score_composite",
        "classification",
        "hundred_x_optionality",
    ]
    fields = base_fields + [field for field in score_fields if field not in base_fields]
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in sorted(rows, key=lambda r: float(r["score_composite"]), reverse=True):
            writer.writerow(row)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Score compounder candidates from a CSV metrics file.")
    parser.add_argument("input", type=Path, help="Input CSV path")
    parser.add_argument("--output", "-o", type=Path, default=Path("screening_scores.csv"), help="Output CSV path")
    args = parser.parse_args(argv)

    try:
        rows, fields = load_csv(args.input)
        scored = [score_row(row) for row in rows]
        write_csv(scored, args.output, fields)
    except Exception as exc:  # noqa: BLE001 - command-line utility should print clear error
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {len(scored)} scored rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
