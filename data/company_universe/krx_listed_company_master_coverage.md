# KRX Listed Company Master — Coverage Report

- Built: 2026-12-18
- Master file: `data/company_universe/krx_listed_company_master.jsonl`
- Source identity file: `data/news_guests/korea_listed_equities.csv`
- Source blob SHA: `dce6939005d85f7687134bcae9699dc0cdbd0053`
- Source label: `DART_KRX_CROSSWALK_2026-12-14`
- Records imported: **2666**
- Unique tickers: **2666**
- Market counts: **{"KOSDAQ":1838,"KOSPI":828}**
- Existing curated seed profiles matched: **393**
- Identity-only records awaiting business research: **2273**
- Directory-enriched records: **0**
- Existing seed records absent from current crosswalk: **7** (더존비즈온 012510, 비올 335890, HD현대인프라코어 042670, 쌍용C&E 003410, 한일현대시멘트 006390, 신성통상 005390, 한창 005110)
- Duplicate ticker check: **PASS — none**

## Completeness boundary

This file creates a complete row for every record in the current 2026-12-14 DART/KRX crosswalk. It does **not** claim that all 2,666 records have a verified business profile. Identity-only records explicitly retain an unclassified industry, no inferred themes, and a pending-research status rather than fabricated products or business models.

The KRX KIND status page currently surfaced a separate company count of 827 KOSPI + 1,826 KOSDAQ + 108 KONEX = 2,761. This differs from the crosswalk's 828 KOSPI + 1,838 KOSDAQ = 2,666 rows. The source-date, security-type, foreign issuer, SPAC, KONEX and other inclusion rules must be reconciled against a fresh downloadable KRX issuer roster before calling the national listed-company universe complete.

## Next enrichment sequence

1. Reconcile the crosswalk to the official KRX issuer roster, including KONEX and newly listed issuers.
2. Enrich each issuer with official business description, products/services, revenue model, sector and theme.
3. Cross-check status and corporate identity; isolate delisted, renamed, merged, duplicate and preferred-share cases.
4. Keep source URL, source date, verification state and evidence for every profile.
