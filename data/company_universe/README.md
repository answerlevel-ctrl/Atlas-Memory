# Korean listed company profile seed

This is the growing curated company-profile seed for the Atlas news-consumer simulation: 267 curated active-profile candidates (180 KOSPI, 87 KOSDAQ; excludes two confirmed delistings and one merger-effective suspended issuer). It is intentionally a profile seed, not a claim of a complete KOSPI/KOSDAQ universe.

Fields: ticker, Korean name, market, industry, products/revenue activities, thematic tags, listing-status verification flag, profile status, source basis, source URL and as-of date.

Source directory: Korea Exchange KIND listed-company directory (company name, industry, major products and listing metadata): https://kind.krx.co.kr/corpgeneral/corpList.do?method=loadInitPage

The public directory currently describes KOSPI and KOSDAQ companies and is the primary identity/listing cross-check. This curated seed is compiled from broadly reported company business descriptions; it is not a direct bulk export of all exchange records. Before using a row for execution or a simulated trade, validate the six-digit ticker, active listing status, security type, and current corporate name against KRX. A thematic tag is a classification hint, not a revenue exposure estimate or investment recommendation.

Known cleanup needed: verify every ticker and current listing status, split multiple share classes, remove any duplicated corporate profiles and distinguish ordinary shares from preferred shares/ETFs/SPACs. The profile seed excludes live prices, financial statements, valuations and news catalysts.

## Listing-status cross-check (2026-12-18)

A preliminary comparison was made against the KRX KIND current listed-corporation directory and the KRX delisted-securities status pages. The current profile file contains 114 unique six-digit tickers (83 KOSPI, 31 KOSDAQ), with no duplicate ticker strings or malformed codes. The available page extraction did not expose a complete machine-readable ticker join for all 114 records, so this pass found **no confirmed delisted or nonexistent ticker to delete**, but it is not a final ticker-by-ticker certification. Do not treat this preliminary audit as proof that every ticker is active.

Audit details and official source URLs: `krx_listing_audit_2026-12-18.json`.

Important: Asiana Airlines (020560) is not in the current 114-record profile file. Korean Air's merger notice states the merger effective date was 2026-12-16, but the KRX directory snapshot checked on 2026-12-18 still displayed Asiana Airlines. Its exact exchange delisting date should be checked in the KRX delisted-securities dataset before classifying it as delisted.

## Expansion batch — 2026-12-18

Added 96 curated company candidates in sectors including finance, power utilities, defense, robotics, biotech, semiconductor materials/equipment, shipbuilding supply chain, construction, food, travel, gaming, pharma, chemicals, auto parts and battery materials. New records are explicitly marked `candidate_current_listing_verify_exact_ticker`: company profile research and candidate ticker assignment are not a substitute for an exact join against the KRX active-security master. Do not enable these records for trading until that join and the delisted-security exclusion are complete.

Current curated file size: 210 unique ticker strings. The file contains company-level common-share candidates only; it is not the complete exchange instrument universe and excludes ETFs/ETNs/preferred-share classes as a systematic universe.

## Confirmed delisting removed

Removed `010620 HD현대미포` from the active profile seed and archived it in `delisted_archive.jsonl`. HD Hyundai Mipo was absorbed by HD Hyundai Heavy Industries, with merger effective 2025-12-01 and delisting on 2025-12-15. Evidence: HD Hyundai's merger IR material and KRX delisted-security status. The surviving listed company is HD Hyundai Heavy Industries (329180).

## Live KRX validator

Run `python scripts/company_universe/validate_krx_universe.py` to download current KOSPI and KOSDAQ company-code masters from KIND and compare exact ticker codes. Unmatched profiles are quarantined rather than silently deleted. To classify confirmed delistings, also supply an official KRX delisted export using `--delisted-file`. The script has been committed but has not been executed against the live KRX download in this environment; therefore the remaining 209 records are candidates pending exact-code reconciliation.

## Multi-source discovery and status handling (2026-12-18)

Profile discovery uses Investing.com as a secondary market-data/screener source; StocksKorea and KoreaStockCheck as secondary company-directory/profile sources; KRX KIND and KRX Data Marketplace as authoritative identity, security-code and listing-status sources; and DART/issuer IR materials for products, business segments, customers, risks and revenue composition. See `source_registry.json`.

Confirmed delisted/absorbed issuers excluded from active profiles:
- 010620 HD현대미포 — delisted 2025-12-15; archived.
- 028150 GS홈쇼핑 — delisted 2021-07-16 after absorption by GS리테일; archived.

Merger-effective but pending final deregistration as of this snapshot:
- 020560 아시아나항공 — merger effective 2026-12-16; trading suspension 2026-12-14 through 2027-01-03; merger shares of Korean Air planned to list 2027-01-04. Removed from active tradable profiles and recorded in `corporate_actions_pending.jsonl`, not falsely labelled already delisted.

Coverage note: Investing.com offers South Korea stock pages and screener fields, but its public landing page is not itself proof of a complete official KRX security master. KRX KIND is the primary universe anchor. The 233-record profile seed remains a curated sample, not a full bulk import of every KRX issuer.

## Additional company discovery batch — 2026-12-18

Added another 34 company profiles spanning petrochemicals, industrial materials, automotive components, telecom equipment, payments, gaming, pharma/biotech, insurance and environmental services. The profile count is now 267. Every newly curated record is still marked as a candidate pending exact active KRX ticker/ISIN reconciliation; a six-digit format check is not proof of a live listing.

Integrity snapshot: 267 unique ticker strings; 0 duplicate ticker strings; 0 malformed ticker strings. KOSPI/KOSDAQ labels are curated market tags pending official master join.
