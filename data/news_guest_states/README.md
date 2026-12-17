# 10,000 Synthetic Guest Opening States

- Generated: 2026-12-18
- Model: deterministic_persona_bootstrap_v1
- Population: exactly 10,000 unique synthetic guests, NG-00001 through NG-10000.
- Shards: initial_state_01.jsonl through initial_state_10.jsonl, 1,000 guests per file.
- Total modeled security/crypto positions: 14,439.
- Crypto positions: 1,239.
- The source personas are in ../news_guests/guests_01.jsonl through guests_10.jsonl.

## State fields
Each guest has an opening household state, monthly income, modeled monthly expenses, debt principal and modeled debt payment, KRW cash account, holdings with ticker/name/market/quantity/cost basis, book value, P&L, transaction count, and a shared append-only transaction-ledger reference.

## Important assumptions
All guests and their holdings are synthetic. Holdings are reproducible scenario initializations inferred only from broad persona asset-class tags, not claims about actual ownership. Reference prices are fixed synthetic bootstrap prices, not current, historical, or executable market quotes. The exchange-rate assumption for USD-denominated holdings is 1,350 KRW/USD and must not be displayed as a live rate. Expenses and debt payments are modeled assumptions, not observed transactions.

The bootstrap is not a historical purchase. Every state begins with transaction_count=0; the starting positions are opening balances. Subsequent transactions must append to transactions/ledger.jsonl and update the same guest state rather than regenerate portfolios.

## Accounting invariant
For every guest:
opening_cash_krw + portfolio_value_krw = financial_assets_opening_krw
net_worth_opening_krw = financial_assets_opening_krw - debt_principal_krw

Trade invariants for future simulation: buys cannot exceed available cash; sells cannot exceed held quantities; fees/taxes/FX must be explicit; replaying the same event sequence must reproduce the same balances.
