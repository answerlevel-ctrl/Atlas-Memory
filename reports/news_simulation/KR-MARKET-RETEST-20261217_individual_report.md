# Individual News Guest Ledger — KR-MARKET-RETEST-20261217

- Model: atlas_person_ledger_v1
- Seed: 20261217
- People: 10000 (unique IDs: 10000)
- Positive hypothetical buy allocations: 3,987
- Total hypothetical allocation: KRW 2,351,060,000
- Full 10,000-row ledger: [KR-MARKET-RETEST-20261217_individual_10000.csv](KR-MARKET-RETEST-20261217_individual_10000.csv)

## Behavioral categories

| Behavior | People |
|---|---:|
| buy | 6,916 |
| hold | 1,297 |
| ignore | 218 |
| research | 608 |
| save | 961 |

## Allocation status

| Status | People |
|---|---:|
| buy_intent_no_market_candidate | 2,882 |
| buy_intent_zero_budget | 47 |
| cash_preference_not_a_security_sale | 961 |
| hypothetical_buy_allocation | 3,987 |
| no_purchase | 2,123 |

## Market and asset allocation

| Market | Ticker | Asset | Buyers | Hypothetical amount (KRW) |
|---|---|---|---:|---:|
| KOSPI | 000660 | SK하이닉스 | 206 | 111,590,000 |
| KOSPI | 005380 | 현대차 | 124 | 62,190,000 |
| KOSPI | 005490 | POSCO홀딩스 | 140 | 83,140,000 |
| KOSPI | 005930 | 삼성전자 | 184 | 107,320,000 |
| KOSPI | 012450 | 한화에어로스페이스 | 147 | 84,210,000 |
| KOSPI | 035420 | NAVER | 177 | 108,500,000 |
| KOSPI | 105560 | KB금융 | 136 | 77,030,000 |
| KOSPI | 373220 | LG에너지솔루션 | 155 | 78,910,000 |
| KOSDAQ | 035900 | JYP Ent. | 113 | 69,780,000 |
| KOSDAQ | 039030 | 이오테크닉스 | 171 | 102,330,000 |
| KOSDAQ | 042700 | 한미반도체 | 187 | 97,140,000 |
| KOSDAQ | 058470 | 리노공업 | 167 | 93,000,000 |
| KOSDAQ | 196170 | 알테오젠 | 112 | 71,170,000 |
| KOSDAQ | 247540 | 에코프로비엠 | 149 | 93,290,000 |
| KOSDAQ | 277810 | 레인보우로보틱스 | 150 | 90,100,000 |
| KOSDAQ | 403870 | HPSP | 158 | 106,990,000 |
| NASDAQ | AMD | AMD | 192 | 115,650,000 |
| NASDAQ | AMZN | Amazon | 145 | 85,900,000 |
| NASDAQ | AVGO | Broadcom | 212 | 143,210,000 |
| NASDAQ | GOOGL | Alphabet | 198 | 110,910,000 |
| NASDAQ | MSFT | Microsoft | 209 | 137,610,000 |
| NASDAQ | MU | Micron | 181 | 99,610,000 |
| NASDAQ | NVDA | NVIDIA | 223 | 130,870,000 |
| NASDAQ | TSLA | Tesla | 151 | 90,610,000 |

## Budget assumption

Scenario allocation = min(1% of financial_assets_krw, 5% * assets * (1-base_cash_preference) * risk_tolerance/100 * (1-debt_stress/100)); rounded down to KRW 10,000. base_cash_preference is preference, not observed cash. Not an executable order.

Amounts are hypothetical scenario allocations, not observed cash, actual orders, executions, or recommendations. Sell intentions are not priced because verified holdings are absent.

## Limitations

- No verified cash balances, share holdings, live prices, lot sizes, fees, or execution rules.
- Sell intents have no amount or quantity because holdings are not modeled.
- Each person receives at most one primary illustrative market allocation; this is not the full multi-market intention table.
- All personas are synthetic and not a calibrated sample.
