# Korean listed company profile seed

This is the first curated company-profile batch for the Atlas news-consumer simulation: 114 unique records (83 KOSPI, 31 KOSDAQ). It is intentionally a profile seed, not a claim of a complete KOSPI/KOSDAQ universe.

Fields: ticker, Korean name, market, industry, products/revenue activities, thematic tags, listing-status verification flag, profile status, source basis, source URL and as-of date.

Source directory: Korea Exchange KIND listed-company directory (company name, industry, major products and listing metadata): https://kind.krx.co.kr/corpgeneral/corpList.do?method=loadInitPage

The public directory currently describes KOSPI and KOSDAQ companies and is the primary identity/listing cross-check. This curated seed is compiled from broadly reported company business descriptions; it is not a direct bulk export of all exchange records. Before using a row for execution or a simulated trade, validate the six-digit ticker, active listing status, security type, and current corporate name against KRX. A thematic tag is a classification hint, not a revenue exposure estimate or investment recommendation.

Known cleanup needed: verify every ticker and current listing status, split multiple share classes, remove any duplicated corporate profiles and distinguish ordinary shares from preferred shares/ETFs/SPACs. The profile seed excludes live prices, financial statements, valuations and news catalysts.
