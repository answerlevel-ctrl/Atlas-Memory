# News Guest Simulation Report — 2026-12-17

## Run receipt
- Workflow: [GitHub Actions run #12](https://github.com/answerlevel-ctrl/Atlas-Memory/actions/runs/50068352090)
- Head commit: `5e03a7e29d6293e7fb4164f586a4b4bf67b8c876`
- Dataset validation: 10 shards, 10,000 guests, 10,000 unique IDs, all synthetic — passed.
- Unit tests: `python -m unittest discover -s tests -p 'test_*.py' -v` — passed.
- 10,000-agent default simulation, legacy Samsung event, current mixed-market event, current asset-intent simulation, and legacy market-intent workflow step — all completed successfully.
- Current event: `KR-MARKET-MIX-20261217`; model `atlas_news_guest_v1`; market-intent model `atlas_virtual_markets_v1`.
- Seed: `20261217`; social rounds: 3; peer degree: 8.

## A. News input
1. South Korea's December Green Book assessment: exports and investment remained firm, while the gradual consumption recovery slowed. Yonhap reported first-10-day December exports +83.4% year over year, semiconductor exports +243.8% to US$18.1bn, and October retail sales -4.2% month over month. November CPI was +2.7% year over year. Source: https://en.yna.co.kr/view/AEN20261217002000320
2. US technology and semiconductor shares rebounded on Dec 16. Reuters reported the S&P 500 technology sector +2.5%, the semiconductor index +6%, Micron +7.9% after an US$8.5bn Apple memory-chip deal, and Nvidia +3.4%. Source: https://www.reuters.com/world/china/global-markets-global-markets-2026-12-16/
3. Korean equities rallied on Dec 17: KOSPI 5,153.66 (+2.26%), KOSDAQ 743.46 (+1.49%). Yonhap reported foreigners and retail investors together net sold KRW 859bn while institutions net bought KRW 837.4bn. Source: https://en.yna.co.kr/view/AEN20261217006751320
4. At the Dec 17 Korean close, USD/KRW was reported at 1,344.8; Korean 3-year and 10-year government yields rose to 3.510% and 3.645%. Source: https://m.ajupress.com/view/20261217163304021
5. Reuters' Dec 16 US close: Nasdaq Composite 23,448.50 (+1.48%), S&P 500 6,974.08 (+1.17%), Dow 47,916.42 (+0.43%); US 10-year yield 4.891%; WTI settled at US$78.34. Source: https://www.reuters.com/world/china/global-markets-global-markets-2026-12-16/

### Event coding
- export_industry: +0.85
- household_consumption: -0.55
- inflation: -0.20
- employment: -0.15
- market_risk: +0.15

These are researcher-coded directional inputs, not estimated causal effects. The event intentionally combines AI/semiconductor optimism with household, rate, FX and energy risks.

## B. Market background
- Korea, Dec 17 close: KOSPI 5,153.66 (+2.26%); KOSDAQ 743.46 (+1.49%).
- USD/KRW: 1,344.8 at the reported 15:30 KST close.
- Korea government yields: 3-year 3.510% (+3.5bp), 10-year 3.645% (+7.2bp), as reported at 16:34 KST.
- US, Dec 16 close: Nasdaq Composite 23,448.50; S&P 500 6,974.08; Dow 47,916.42.
- US 10-year Treasury yield: 4.891%; WTI: US$78.34/barrel, Dec 16 close.

## C. 10,000-person behavioral categories
| Action category | People | Share |
|---|---:|---:|
| Buy | 3,081 | 30.81% |
| Hold | 3,150 | 31.50% |
| Save | 1,909 | 19.09% |
| Research | 1,629 | 16.29% |
| Ignore | 231 | 2.31% |
| **Total** | **10,000** | **100.00%** |

News sharing: 1,676 (16.76%). Mean stance moved from 0.11601 to 0.11584 after social rounds; mean social shift was -0.00017.

Important: these are five existing model categories. “Save” means a modeled saving preference, not necessarily selling securities or moving existing holdings to cash. The current engine does not yet represent sell, partial profit-taking, stop-loss, inverse, leverage, or short-sale actions.

## D. KOSPI / KOSDAQ / NASDAQ asset-choice intentions
These are intention rows, not executable orders. A guest may appear in more than one market.

| Market | Buy-intent rows / market participants |
|---|---:|
| KOSPI | 2,324 |
| KOSDAQ | 2,200 |
| NASDAQ | 2,636 |
| **Total rows** | **7,160** |

- Unique people represented across the three markets: 5,506.
- Top KOSPI intentions: SK hynix 362; Samsung Electronics 361; NAVER 304.
- Top KOSDAQ intentions: Hanmi Semiconductor 347; HPSP 312; EO Technics 311.
- Top NASDAQ intentions: NVIDIA 379; Broadcom 363; Alphabet 361.
- Order values: **not calculated**. The code now emits null amounts because verified available cash, holdings, FX conversion, lot sizes and market-specific execution constraints are not modeled. No actual buy/sell order is claimed.

## E. Opposing groups and tails
The current output exposes risk labels but does not export stance quantiles or the most bearish/bullish tail membership. Do not mistake risk tolerance for optimism or pessimism. Risk-label counts:
- Very low: 187
- Low: 2,256
- Medium: 4,842
- High: 2,494
- Very high: 221

A proper tail report requires per-agent stance/attention/traits to be summarized by quantile; that feature remains outstanding.

## F. Notable pattern
The strongest caution is not a sell wave but the combination of 3,150 holds, 1,909 saves and 1,629 research actions. The model's positive semiconductor signal did not translate into a universal buy response. Social interaction barely changed the mean stance, so this run provides no evidence of a strong peer-driven cascade.

## G. Model validation and limits
- 10,000 synthetic agents; 10,000 unique IDs; 10 shards; synthetic provenance validation passed.
- Unit tests passed, including the new regression tests that ensure modeled financial wealth is not converted into fabricated order amounts.
- The market universe is a static illustrative list; no live price, valuation, fundamental, trading-cost, current-constituent, or ETF leverage/inverse validation is performed.
- Peer influence is a simplified random-contact model. Event signals are hand-coded. Personas are illustrative priors, not a calibrated population sample.
- Outputs are not public opinion, actual investor behavior, actual market flows, or a price forecast.

## H. Prior-run comparison
The Dec 17 baseline event `KR-ECON-20261217-EXPORT-CONSUMPTION` produced 3,771 buy, 3,312 hold, 1,463 save, 1,178 research, and 276 ignore. The broader mixed-news event produced 3,081 buy and 1,909 save, with a lower mean stance (0.11584 vs 0.20044 in the baseline). This difference is driven by different manually coded event inputs and must not be interpreted as a measured change in investor sentiment.

## I. Code change completed today
- Updated `scripts/news_guests/simulate_virtual_markets.py`: removed the unsupported conversion of financial assets into KRW “order amounts”. It now records buy intentions only and leaves order amounts null.
- Added `tests/test_virtual_market_intents.py` to check that wealth does not become an order amount and that intent selection is reproducible.
- Added `data/news_events/kr_market_mix_2026-12-17.json`.
- Updated `.github/workflows/news-guest-simulation.yml` to test all `test_*.py` files and run the current event through both simulation layers.
- Commits: `43396e509f34fcdb68048461cfd9f0faa7f9e9cb`, `3e977d9edaa78b474b45abcbd86aefa663335ca1`, `56fb85815303f3613391f2b4bb436baf1306c6bf`, `5e03a7e29d6293e7fb4164f586a4b4bf67b8c876`.
- Post-write re-fetch verified the changed source, test, event, and workflow files. GitHub Actions run #12 completed successfully.

## Next improvement
Add per-agent stance quantiles and a reproducible bearish/bullish-tail report, then model holdings and verified available cash before implementing actual buy/sell order simulation.
