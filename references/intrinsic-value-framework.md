# Intrinsic Value Framework

Use this reference when the user asks for intrinsic value, fair value per share, Buffett-style valuation, owner earnings, DCF, or a buy-below price for a specific stock.

This framework is for research support only. Do not present any output as a recommendation, price target guarantee, or personalized investment advice.

## Core idea

Buffett-style intrinsic value is the present value of cash that can be taken out of a business during its remaining life, adjusted for balance sheet value and divided by diluted shares.

Prefer owner earnings over accounting net income:

```text
Owner earnings = normalized net income
  + depreciation and amortization
  - maintenance capital expenditure
  +/- working-capital adjustments
  - stock-based compensation or recurring dilution cost where material
```

When owner earnings cannot be estimated directly, use normalized free cash flow as a proxy and state the limitation.

## Required inputs

For a single-company valuation, collect and cite:

- Ticker, exchange, company name, currency, and current share price.
- Latest diluted shares outstanding or weighted diluted share count.
- Normalized owner earnings or free cash flow proxy.
- Cash, debt, investments, pension liabilities, lease liabilities, and other claims where material.
- Growth assumptions for the explicit forecast period.
- Discount rate.
- Terminal growth rate or conservative exit multiple.
- Margin of safety percentage.
- Source names, URLs or platform citations, fiscal periods, and access dates.

## Default assumptions

Use these only when the user does not specify assumptions and current evidence supports them:

- Projection period: 10 years.
- Discount rate: 9% to 12%; default 10%.
- Terminal growth: 0% to 3%; default 2.5%.
- Margin of safety: 25% to 40%; default 30%.
- Use diluted shares, not basic shares.
- Use net cash = cash and investments minus debt and other financial claims.

For cyclical, leveraged, commodity, bank, insurer, biotech, or pre-profit businesses, avoid a single false-precision DCF. Use normalized-cycle owner earnings, tangible book value, liquidation value, or scenario ranges as appropriate.

## Calculation

Use an explicit owner-earnings forecast:

```text
Year n owner earnings = prior owner earnings x (1 + growth rate n)
PV year n = year n owner earnings / (1 + discount rate)^n
Terminal value = year N owner earnings x (1 + terminal growth) / (discount rate - terminal growth)
PV terminal value = terminal value / (1 + discount rate)^N
Enterprise intrinsic value = sum(PV owner earnings) + PV terminal value
Equity intrinsic value = enterprise intrinsic value + net cash
Intrinsic value per share = equity intrinsic value / diluted shares
Buy-below price = intrinsic value per share x (1 - margin of safety)
```

All enterprise and equity values must use the same currency units. If owner earnings are entered in KRW billions, net cash must also be in KRW billions, and the final per-share value must convert billions back to KRW before dividing by shares.

## Scenario discipline

Always calculate at least a base case. Prefer bear/base/bull when enough evidence exists.

- Bear: slower growth, lower terminal growth, higher discount rate, or lower owner earnings.
- Base: conservative normalized owner earnings and realistic reinvestment runway.
- Bull: credible upside case, not a promotional case.

Explain which assumptions matter most. Show sensitivity to discount rate, terminal growth, owner earnings, and share count when the thesis is sensitive.

## Output requirements

For each valuation, report:

- Owner earnings used and how it was derived.
- Key assumptions: growth path, discount rate, terminal growth, margin of safety, share count, net cash.
- Enterprise intrinsic value, equity intrinsic value, intrinsic value per share, buy-below price, current price, and implied upside/downside.
- Short interpretation: undervalued, fair, expensive, or inconclusive, framed as scenario output rather than advice.
- Falsification triggers: margin erosion, dilution, debt increase, growth slowdown, moat weakening, accounting adjustments, or current price exceeding a conservative range.
- Sources and access dates.

## Script

Use `scripts/calculate_intrinsic_value.py` when the user supplies or you collect structured assumptions. The input schema lives in `templates/intrinsic_value_input_schema.json`.
