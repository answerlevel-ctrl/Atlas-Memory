# Atlas-Memory company knowledge

## What this catalog is for

This directory is intended to let a reader identify a listed company, understand what it makes and sells, and connect it to industries and investment themes. A stock ticker or a list of news headlines alone is not company knowledge.

## Main files

- **`COMPANY_DIRECTORY.md`**: readable table of the initial 48 companies with product, sales and business-theme summaries.
- **`company_catalog.csv`**: human-readable master catalog for all 2,666 KOSPI/KOSDAQ listings. It contains company name, ticker, market, products/services, what the company sells, business themes, news-theme signals, recent relevant headlines, evidence counts and confidence.
- `news_profiles.jsonl`: detailed news evidence by company, including article title, short publisher-provided snippet, publisher, publication date and URL.
- `news_build_status.json`: latest news collection run status and counts.
- `DASHBOARD.md`: quick status and links.
- `../news_guests/korea_listed_equities.csv`: source listing universe.

## How to read the catalog

- `business_reviewed_seed`: an initial curated business description is present. It is useful orientation, not a substitute for checking the latest annual report or company website.
- `news_only_business_unverified`: relevant company news was found, but product and revenue descriptions have not yet been independently researched. News-theme signals are clues, not verified core businesses.
- `identity_only_unresearched`: only the listing identity is available; the business description is intentionally blank.
- `business_theme` describes the company's business exposure; `news_theme_signal` is inferred only from relevant headlines/snippets that explicitly mention the company. A news theme is not proof that the company earns material revenue from that theme.
- `confidence=unverified` means no reliable business description has been added. Blank is better than invented.

## Daily update

The workflow collects public news for up to 50 KOSPI and 50 KOSDAQ companies per run, then runs `scripts/company_profiles/build_company_catalog.py` to refresh news fields while preserving curated business descriptions. It commits the updated catalog and evidence to the repository.

## Evidence and limitations

- News RSS is a discovery/index layer, not a guarantee of article accuracy or completeness.
- Headlines and snippets can be ambiguous, promotional or wrong. They are not enough by themselves to establish a company's products, customers, suppliers, revenue mix or market share.
- The collector stores short snippets and metadata, not full copyrighted article text.
- Company business descriptions should be expanded using company product pages, investor presentations, annual reports and reliable reporting, with source URLs and as-of dates retained.
- No business description is fabricated to make the table look complete. The 2,666-row catalog is complete as an identity index; its business coverage is intentionally partial and visibly labeled.
