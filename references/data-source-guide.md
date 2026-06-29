# Data Source Guide

Version: 1.0.0

Use fresh sources for every research run. Do not assume saved examples are current.

## Korea sources

Primary or preferred:
- DART: annual reports, quarterly reports, business reports, major shareholder reports.
- KRX and KIND: listing information, disclosures, market classification.
- Company IR pages: earnings releases, investor presentations, shareholder return policies.
- Annual sustainability reports only for ESG/risk context, not primary financial proof.

Secondary:
- FnGuide/WiseReport, Naver Finance, Daum Finance, Bloomberg/Refinitiv/FactSet if licensed.
- Korean business newspapers for events and management commentary.
- Industry associations and government statistics.

## U.S. sources

Primary or preferred:
- SEC EDGAR: 10-K, 10-Q, 8-K, DEF 14A, S-1, 20-F where relevant.
- Company IR pages and earnings call transcripts.
- Exchange pages for listing status.

Secondary:
- Nasdaq/NYSE company pages, Macrotrends, Koyfin, TIKR, StockAnalysis, S&P Capital IQ, FactSet, Bloomberg, Morningstar, if available.
- Reputable industry reports and official statistics.

## Required data fields

For screening:
- Ticker and exchange.
- Company name.
- Market cap and currency.
- Revenue and revenue growth.
- Operating profit and operating margin.
- Net income.
- Free cash flow or operating cash flow minus capex.
- Cash, debt, net debt.
- Share count and dilution trend.
- ROE and preferably ROIC.
- Gross margin where relevant.
- Major customers or segment concentration.
- Geographic mix.
- Latest filing period and source date.

For qualitative analysis:
- Market position evidence.
- Competitor list.
- Brand recognition evidence.
- Future trend linkage evidence.
- Management ownership and capital allocation.
- Governance and accounting risks.

## Source citation rules

Every company section should include at least three sources:
- One financial source.
- One company or filing source.
- One industry, competitor, or market context source.

For stale-prone figures, include period and access date:

```text
Revenue: KRW 123.4bn in FY2025, source: company annual report, accessed 2026-06-29.
```

## Currency and unit discipline

- Korea: default to KRW bn unless otherwise stated.
- U.S.: default to USD mn or USD bn.
- Convert only when needed, and state exchange rate date.
- Do not mix market cap currency with revenue currency in ratio analysis without conversion.

## Known pitfalls

- Korean consolidated vs separate statements can differ materially.
- One-off gains can distort PER and ROE.
- IFRS accounting classification can distort operating profit comparability.
- Small-cap Korean companies may have thin trading liquidity.
- U.S. ADRs and foreign issuers may use 20-F rather than 10-K.
- Share-based compensation and dilution are critical for U.S. software/biotech names.
