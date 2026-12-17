# 10,000-person asset ledger

Run `python scripts/news_guests/build_asset_ledger.py` from the repository root. The generator reads all ten existing 1,000-person guest shards and creates:
- `data/asset_ledger/asset_ledger_01.jsonl` through `asset_ledger_10.jsonl`
- Exactly 1,000 independent guest ledgers per shard, IDs NG-00001 through NG-10000.
- Each row records cash, initial securities positions, ticker/company, quantity, average cost, cost basis, valuation, debt and provenance.

## Provenance and limits
Every seeded cash/security split, holding, quantity and average cost is synthetic. The original guest profile's financial-assets and debt values are carried forward. Stock positions are illustrative allocations to listed companies/ETFs, not verified brokerage holdings or actual transactions. Initial reference prices are fixed illustrative seed values, not current quotes. US positions use an assumed KRW 1,450/USD FX rate. Initial valuation equals synthetic cost basis; no investment return is implied.

This is the initial-state data generator only. A subsequent engine must append dated immutable trade events and daily market marks to maintain continuity. It must not infer filled orders from a behavioral label. Real-time prices, transaction fees/taxes, property valuations, loan interest schedules and household cashflows are not modeled in v1.
