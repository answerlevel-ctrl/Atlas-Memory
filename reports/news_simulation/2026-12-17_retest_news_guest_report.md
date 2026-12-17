# News Guest Simulator — Manual Retest — 2026-12-17

## Execution receipt
- Scheduled task: `뉴스 손님 시뮬레이터`; manually invoked once for a test. The recurring schedule was not changed.
- GitHub Actions: https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/50069950918 — completed successfully.
- Population: 10,000 synthetic personas; 10,000 unique IDs.
- Seed: 20261217; behavior model: `atlas_news_guest_v1`; individual ledger: `atlas_person_ledger_v1`.
- Dataset validation and all `test_*.py` unit tests passed.
- Individual ledger: exactly 10,000 data rows, 10,000 unique guest IDs, CSV re-read and amount-total reconciliation passed.
- CSV: [KR-MARKET-RETEST-20261217_individual_10000.csv](KR-MARKET-RETEST-20261217_individual_10000.csv)
- Detailed per-person report: [individual report](KR-MARKET-RETEST-20261217_individual_report.md)
- Machine summary: [JSON](KR-MARKET-RETEST-20261217_individual_summary.json)

## A. News input
1. Korea's Ministry of Economy and Finance described exports and investment as firm but the gradual consumption recovery as slowing. Yonhap, Dec 17 10:00 KST: https://en.yna.co.kr/view/AEN20261217002000320
2. KOSPI closed at 5,153.66 (+2.26%) and KOSDAQ at 743.46 (+1.49%). Foreign and retail investors together net sold KRW 859bn while institutions net bought KRW 837.4bn. Yonhap, Dec 17 16:31 KST: https://en.yna.co.kr/view/AEN20261217006752320
3. US technology shares rebounded on Dec 16; the S&P technology sector rose 2.5%, semiconductor index 6%, and US 10-year yield rose to 4.891%. Reuters: https://www.reuters.com/world/china/global-markets-global-markets-2026-12-16/
4. Apple/Micron's reported US$8.5bn memory purchase commitment supported the semiconductor theme. Reuters: https://www.reuters.com/business/us-stock-futures-rise-ai-trade-recovers-data-tap-2026-12-16/
5. European monetary policy diverged: the Bank of England held rates while markets anticipated another ECB hike amid energy-related inflation pressure. Reuters, Dec 17: https://www.reuters.com/world/china/global-markets-wrapup-1-2026-12-17/
6. Samsung's expanded Texas semiconductor investment and additional fab plans were reported by Reuters: https://www.brecorder.com/news/amp/40454072

These inputs combine semiconductor optimism with weaker consumption, higher rates, dollar strength and energy risk. Event signal values are researcher-coded directional assumptions, not causal estimates.

## B. Market snapshot
- Korea, Dec 17 close: KOSPI 5,153.66 (+2.26%); KOSDAQ 743.46 (+1.49%).
- USD/KRW: 1,344.8, reference 15:30 KST, Dec 17.
- US 10-year Treasury: 4.891%, Dec 16 US close.
- Korea and US snapshots use different local closing dates and are not treated as simultaneous quotes.

## C. Behavioral result — all 10,000 people
| Behavior | People | Share |
|---|---:|---:|
| Buy | 6,916 | 69.16% |
| Hold | 1,297 | 12.97% |
| Save | 961 | 9.61% |
| Research | 608 | 6.08% |
| Ignore | 218 | 2.18% |
| **Total** | **10,000** | **100.00%** |

The model emitted no sell action in this run. It also does not yet model inverse or leveraged ETF actions. Therefore the 6,916 buys are behavioral classifications, not 6,916 executable trades.

## D. Per-person allocation scenario
- Positive hypothetical allocations: 3,987 people.
- Buy classifications without an eligible market candidate: 2,882.
- Buy classifications with a zero scenario budget: 47.
- Total hypothetical allocation: KRW 2,351,060,000.
- This is a single primary market allocation per person, not the full multi-market intention table.

| Market | People with positive scenario allocation | Hypothetical allocation (KRW) |
|---|---:|---:|
| KOSPI | 1,269 | 712,890,000 |
| KOSDAQ | 1,207 | 723,800,000 |
| NASDAQ | 1,511 | 914,370,000 |
| **Total** | **3,987** | **2,351,060,000** |

### Largest asset choices by buyer count
- KOSPI: SK hynix 206; Samsung Electronics 184; NAVER 177.
- KOSDAQ: Hanmi Semiconductor 187; EO Technics 171; Leeno Industrial 167.
- NASDAQ: NVIDIA 223; Broadcom 212; Microsoft 209.

The detailed report contains every modeled asset's buyer count and scenario amount.

## E. Budget assumption
For a person with financial assets A, cash-preference c, risk tolerance r, and debt stress d:
`scenario_krw = floor_to_10,000(min(0.01*A, 0.05*A*(1-c)*(r/100)*(1-d/100)))`.
- `base_cash_preference` is a preference parameter, not a verified cash balance.
- `financial_assets_krw` is modeled wealth, not deployable cash.
- This scenario budget is not an order, execution, or observed purchase.
- NASDAQ amounts are converted using USD/KRW 1,344.8 (Dec 17 15:30 KST); currency values in the CSV preserve USD for NASDAQ and KRW for Korean markets.
- No live prices, share quantities, commissions, market lots, or verified holdings are modeled. Sell intents therefore have no fabricated value or quantity.

## F. Model limitations and strongest objection
The high 69.16% buy classification is partly a consequence of the model's rule thresholds and the strongly positive export-industry signal. It should not be read as evidence that 69.16% of real investors would buy. The static universe is illustrative; current constituents, valuations, live prices and ETF product availability are not dynamically verified. The model does not yet implement selling, partial profit-taking, stop-loss, cash balance changes, inverse/leverage or short positions. Risk labels are not substitutes for bullish/bearish stance quantiles.

## G. Code and test changes
- Added `scripts/news_guests/simulate_individual_ledger.py`: one row for every guest; primary illustrative asset allocation; reproducible scenario budget; explicit sell-intent-without-holdings status.
- Added `tests/test_individual_ledger.py`: zero-assets, full-cash-preference, maximum debt-stress, out-of-range input, 10,000 unique rows, amount reconciliation, CSV readback and report creation.
- Updated workflow to execute ledger generation, commit validated CSV/JSON/Markdown outputs, and upload artifacts.
- Commits include `141a2f0`, `ee7e7e5`, `186ef0c`, `fa8d8bc`, `c13d435`, `61e7347`, and generated-output commit `f99b00a`.
- All workflow steps passed, including artifact upload and generated-output commit.

## H. Prior-run comparison
The earlier Dec 17 mixed-news event produced 3,081 buy classifications. This retest produces 6,916. The change reflects revised event signal coding and a different news-event input; it is not a measured change in real investor sentiment. The buy rule is sensitive to signal direction and threshold settings.

## I. Next work
1. Add stance quantile reporting and explicitly compare bearish/bullish tails.
2. Add verified portfolio holdings and cash before modeling actual sell/buy quantities.
3. Implement distinct cash-out, inverse, leverage and no-action states.
4. Calibrate the behavioral thresholds against historical, observable outcomes before making any population-level interpretation.
