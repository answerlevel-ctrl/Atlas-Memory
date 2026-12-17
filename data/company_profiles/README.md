# Atlas-Memory company knowledge

## Core rule: people learn companies through news

The primary source for resident/company knowledge is public news exposure, not regulatory filings. A listed-company universe row supplies identity only; it does not teach a resident what the company does.

## Pipeline
- Universe: `data/news_guests/korea_listed_equities.csv` (KOSPI/KOSDAQ identities).
- Collector: `scripts/company_profiles/build_news_profiles.py`.
- Discovery source: public Google News RSS search results, retaining publisher, article title, publication date, short publisher-provided snippet and article URL.
- Output: `news_profiles.jsonl`; status: `news_build_status.json`.
- Daily refresh: up to 50 KOSPI and 50 KOSDAQ companies per run, incremental.

## Learning model
- One article creates company awareness only.
- At least two relevant articles from at least two distinct publishers are required before the profile can increase business understanding. Articles must mention the company name in the headline or snippet; broad market stories and ticker-number collisions are rejected.
- Residents learn only companies they encounter through the news/social-information simulation; no unsupported products, customers, suppliers, financials or market-share claims are invented.
- Each learned fact retains article URL evidence. Awareness and understanding remain separate.
- Different residents can have different exposure histories and therefore different company knowledge.

## Evidence and limitations
- RSS is a discovery/index layer, not a guarantee of article accuracy or completeness.
- Snippets and headlines can be ambiguous, promotional or wrong. Repeated independent reporting is stronger evidence but is not equivalent to audited truth.
- The collector stores only short snippets and metadata, not full copyrighted article text.
- Publisher attribution and source URLs are retained. Important financial/technical claims should be cross-checked against primary sources when needed.
- The DART collector is retained as an optional secondary verification tool only; it is no longer required for company profiles or daily resident learning.
