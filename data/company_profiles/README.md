# Atlas-Memory company profiles

## Purpose
Evidence-backed company knowledge for the text open-world simulation. A listing row is only an identity record; it is not a company profile.

## Korean source pipeline
- Universe: `data/news_guests/korea_listed_equities.csv` (KOSPI/KOSDAQ listed securities).
- Identity join: `corp_code` matched by market + ticker from a DART/KRX-derived crosswalk snapshot dated 2026-12-14.
- Collector: `scripts/company_profiles/build_opendart_profiles.py`.
- Official sources: OpenDART `company.json` (company overview), `list.json` (latest annual business report), and `document.xml` (original filing document).
- Output: `verified_profiles.jsonl`; run status: `build_status.json`.

## Profile verification rule
A profile is marked `verified` only when the collector retrieves both the DART company overview and a primary annual business report, then extracts the report's `사업의 내용` section. The business description is retained as a bounded verbatim filing excerpt. No product, customer, supplier, market-share, or financial claims are inferred from the company name or industry code.

## Required secret
Set the GitHub Actions repository secret `OPENDART_API_KEY` to a valid OpenDART key. Without it, the workflow records `blocked_missing_api_key` and runs the rest of the open-world simulation without pretending profiles were built.

## Incremental schedule
The news/open-world workflow attempts up to 50 KOSPI and 50 KOSDAQ profiles per run. Existing verified profiles are retained; the collector prioritizes unverified/missing profiles. API errors and companies without an annual report are recorded separately.

## Limitations
- Initial corp-code crosswalk snapshot is dated 2026-12-14; it must be refreshed.
- DART filing text is primary-source evidence, but long excerpts are not an analyst summary.
- This first version does not yet normalize product segment revenue, customer concentration, supply-chain counterparties, geographic sales, or competitive position.
- A DART profile is not investment advice and does not establish current market price or valuation.
