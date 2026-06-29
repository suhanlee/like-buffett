#!/usr/bin/env python3
"""Calculate Buffett-style intrinsic value per share from structured assumptions."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List

UNIT_MULTIPLIERS = {
    "ones": 1.0,
    "thousands": 1_000.0,
    "millions": 1_000_000.0,
    "billions": 1_000_000_000.0,
    "trillions": 1_000_000_000_000.0,
}

SCENARIO_KEYS = {
    "owner_earnings",
    "shares_outstanding",
    "net_cash",
    "current_price",
    "discount_rate",
    "terminal_growth_rate",
    "margin_of_safety",
    "projection_years",
    "growth_rate",
    "growth_rates",
}


def number(value: Any, field: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{field} must be finite")
    return result


def positive(value: Any, field: str) -> float:
    result = number(value, field)
    if result <= 0:
        raise ValueError(f"{field} must be greater than zero")
    return result


def rate(value: Any, field: str) -> float:
    result = number(value, field)
    if result <= -1:
        raise ValueError(f"{field} cannot be less than or equal to -100%")
    return result


def growth_path(payload: Dict[str, Any], years: int) -> List[float]:
    if "growth_rates" in payload and payload["growth_rates"] is not None:
        raw = payload["growth_rates"]
        if not isinstance(raw, list) or not raw:
            raise ValueError("growth_rates must be a non-empty list")
        rates = [rate(item, "growth_rates") for item in raw]
        if len(rates) < years:
            rates.extend([rates[-1]] * (years - len(rates)))
        return rates[:years]
    return [rate(payload.get("growth_rate", 0.0), "growth_rate")] * years


def validate_payload(payload: Dict[str, Any]) -> None:
    unit = payload.get("unit", "ones")
    if unit not in UNIT_MULTIPLIERS:
        allowed = ", ".join(sorted(UNIT_MULTIPLIERS))
        raise ValueError(f"unit must be one of: {allowed}")
    positive(payload.get("owner_earnings"), "owner_earnings")
    positive(payload.get("shares_outstanding"), "shares_outstanding")
    number(payload.get("net_cash", 0.0), "net_cash")
    positive(payload.get("discount_rate"), "discount_rate")
    terminal_growth = rate(payload.get("terminal_growth_rate", 0.0), "terminal_growth_rate")
    discount_rate = positive(payload.get("discount_rate"), "discount_rate")
    if terminal_growth >= discount_rate:
        raise ValueError("terminal_growth_rate must be lower than discount_rate")
    years = int(positive(payload.get("projection_years", 10), "projection_years"))
    if years > 50:
        raise ValueError("projection_years should not exceed 50")
    margin = number(payload.get("margin_of_safety", 0.0), "margin_of_safety")
    if not 0 <= margin < 1:
        raise ValueError("margin_of_safety must be between 0 and 1")
    current_price = payload.get("current_price")
    if current_price is not None:
        positive(current_price, "current_price")
    growth_path(payload, years)


def calculate(payload: Dict[str, Any]) -> Dict[str, Any]:
    validate_payload(payload)

    unit = payload.get("unit", "ones")
    multiplier = UNIT_MULTIPLIERS[unit]
    owner_earnings = positive(payload["owner_earnings"], "owner_earnings")
    shares = positive(payload["shares_outstanding"], "shares_outstanding")
    net_cash = number(payload.get("net_cash", 0.0), "net_cash")
    discount_rate = positive(payload["discount_rate"], "discount_rate")
    terminal_growth = rate(payload.get("terminal_growth_rate", 0.0), "terminal_growth_rate")
    margin = number(payload.get("margin_of_safety", 0.0), "margin_of_safety")
    years = int(positive(payload.get("projection_years", 10), "projection_years"))
    current_price = payload.get("current_price")

    projected = []
    current_owner_earnings = owner_earnings
    for year, growth in enumerate(growth_path(payload, years), 1):
        current_owner_earnings *= 1 + growth
        pv = current_owner_earnings / ((1 + discount_rate) ** year)
        projected.append(
            {
                "year": year,
                "growth_rate": round(growth, 6),
                "owner_earnings": round(current_owner_earnings, 6),
                "present_value": round(pv, 6),
            }
        )

    last_owner_earnings = projected[-1]["owner_earnings"]
    terminal_value = last_owner_earnings * (1 + terminal_growth) / (discount_rate - terminal_growth)
    pv_terminal_value = terminal_value / ((1 + discount_rate) ** years)
    pv_owner_earnings = sum(row["present_value"] for row in projected)
    enterprise_value = pv_owner_earnings + pv_terminal_value
    equity_value = enterprise_value + net_cash
    intrinsic_value_per_share = equity_value * multiplier / shares
    buy_below_price = intrinsic_value_per_share * (1 - margin)

    result: Dict[str, Any] = {
        "ticker": payload.get("ticker", ""),
        "company_name": payload.get("company_name", ""),
        "currency": payload.get("currency", ""),
        "unit": unit,
        "owner_earnings": owner_earnings,
        "net_cash": net_cash,
        "shares_outstanding": shares,
        "discount_rate": discount_rate,
        "terminal_growth_rate": terminal_growth,
        "margin_of_safety": margin,
        "projection_years": years,
        "projected_owner_earnings": projected,
        "present_value_owner_earnings": round(pv_owner_earnings, 6),
        "terminal_value": round(terminal_value, 6),
        "present_value_terminal_value": round(pv_terminal_value, 6),
        "enterprise_intrinsic_value": round(enterprise_value, 6),
        "equity_intrinsic_value": round(equity_value, 6),
        "intrinsic_value_per_share": round(intrinsic_value_per_share, 2),
        "buy_below_price": round(buy_below_price, 2),
    }
    if current_price is not None:
        current = positive(current_price, "current_price")
        result["current_price"] = current
        result["upside_downside_to_intrinsic_value"] = round((intrinsic_value_per_share / current - 1) * 100, 2)
        result["upside_downside_to_buy_below_price"] = round((buy_below_price / current - 1) * 100, 2)
    return result


def merge_scenario(base: Dict[str, Any], scenario: Dict[str, Any]) -> Dict[str, Any]:
    merged = {key: value for key, value in base.items() if key != "scenarios"}
    for key, value in scenario.items():
        if key in SCENARIO_KEYS:
            merged[key] = value
    return merged


def calculate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    scenarios = payload.get("scenarios")
    if isinstance(scenarios, dict) and scenarios:
        output = {
            "ticker": payload.get("ticker", ""),
            "company_name": payload.get("company_name", ""),
            "currency": payload.get("currency", ""),
            "unit": payload.get("unit", "ones"),
            "owner_earnings_note": payload.get("owner_earnings_note", ""),
            "sources": payload.get("sources", []),
            "scenarios": {},
        }
        for name, scenario in scenarios.items():
            if not isinstance(scenario, dict):
                raise ValueError(f"scenario {name} must be an object")
            output["scenarios"][name] = calculate(merge_scenario(payload, scenario))
        return output
    output = calculate(payload)
    output["owner_earnings_note"] = payload.get("owner_earnings_note", "")
    output["sources"] = payload.get("sources", [])
    return output


def render_markdown(output: Dict[str, Any]) -> str:
    title = f"{output.get('company_name') or 'Company'} ({output.get('ticker') or 'N/A'})"
    currency = output.get("currency", "")
    unit = output.get("unit", "ones")
    lines = [
        f"# Intrinsic Value Calculation - {title}",
        "",
        "This output is for research and education only. It is not personalized financial advice.",
        "",
    ]
    if "scenarios" in output:
        lines.extend(
            [
                f"Currency: {currency}",
                f"Model unit: {unit}",
                "",
                "| Scenario | Intrinsic value/share | Buy-below price | Current price | Upside/downside to intrinsic |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for name, result in output["scenarios"].items():
            current = result.get("current_price", "")
            upside = result.get("upside_downside_to_intrinsic_value", "")
            lines.append(
                f"| {name} | {result['intrinsic_value_per_share']:,.2f} {currency} | "
                f"{result['buy_below_price']:,.2f} {currency} | {current} | {upside} |"
            )
    else:
        lines.extend(
            [
                f"Currency: {currency}",
                f"Model unit: {unit}",
                "",
                f"- Intrinsic value per share: {output['intrinsic_value_per_share']:,.2f} {currency}",
                f"- Buy-below price: {output['buy_below_price']:,.2f} {currency}",
                f"- Enterprise intrinsic value: {output['enterprise_intrinsic_value']:,.2f} {unit}",
                f"- Equity intrinsic value: {output['equity_intrinsic_value']:,.2f} {unit}",
            ]
        )
        if "current_price" in output:
            lines.append(f"- Current price: {output['current_price']:,.2f} {currency}")
            lines.append(f"- Upside/downside to intrinsic value: {output['upside_downside_to_intrinsic_value']:,.2f}%")
    if output.get("owner_earnings_note"):
        lines.extend(["", "## Owner earnings note", "", output["owner_earnings_note"]])
    if output.get("sources"):
        lines.extend(["", "## Sources"])
        for source in output["sources"]:
            title_src = source.get("title", "Untitled source")
            publisher = source.get("publisher", "unknown publisher")
            accessed = source.get("accessed", "access date unknown")
            url = source.get("url", "")
            lines.append(f"- {title_src}, {publisher}, accessed {accessed}. {url}")
    return "\n".join(lines) + "\n"


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calculate Buffett-style intrinsic value per share")
    parser.add_argument("input", type=Path, help="Input JSON path")
    parser.add_argument("--output", "-o", type=Path, default=Path("intrinsic_value_output.json"), help="Output path")
    parser.add_argument("--format", choices=["json", "markdown"], default="json", help="Output format")
    args = parser.parse_args(argv)

    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        output = calculate_payload(payload)
        if args.format == "markdown":
            args.output.write_text(render_markdown(output), encoding="utf-8")
        else:
            args.output.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote intrinsic value output to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
