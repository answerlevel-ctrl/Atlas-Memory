# Atlas Data Refresh and Simulation Cadence v1.0

## Status

- Decision: adopted as the initial operating policy.
- Scope: Atlas reality-data ingestion and virtual-society update cadence.
- Time zone: Asia/Seoul (KST).
- This document records the operating decision; it does not claim that a production scheduler, cloud host, or live data connectors are already deployed.

## Daily refresh windows

Atlas will use two scheduled refresh windows per day instead of attempting continuous real-time ingestion.

| Window | Scheduled time (KST) | Primary purpose |
|---|---:|---|
| Morning batch | 08:00 | Ingest available overnight global-market data, FX/rates, news, disclosures, and relevant updates published since the previous batch. |
| Evening batch | 20:00 | Ingest the Korean market close, domestic and international business/industry news, disclosures, and other updates available by the batch cutoff. |

These are target execution times, not guarantees that every provider has published its latest data. Every record must retain its provider publication time, observed/retrieved time, and applicable market session. Provider-specific release schedules and market holidays take precedence over assumptions based on the batch clock.

## Data classes and cadence

- Market prices and trading volume: latest available snapshot at each batch; preserve the exchange/session timestamp. Do not represent a delayed or closed-market quote as live.
- News and company disclosures: collect newly available items at each batch.
- FX and interest rates: collect latest available observations at each batch.
- Macroeconomic, employment, and industry statistics: ingest when officially released; otherwise retain the latest observation with its original reference period.
- Virtual citizens and businesses: advance according to the simulation clock and configured simulation step, independently of the real-world ingestion schedule.

## Separation of clocks and ledgers

1. Real-world time controls when external observations are collected.
2. Simulation time controls when virtual citizens, firms, households, and markets advance.
3. Observed facts belong in the reality/observed ledger with source and timestamps.
4. Synthetic outcomes belong in the virtual_sim ledger and must never be presented as observed facts.
5. A real-world event may become an input to a virtual simulation only through an explicit, versioned transformation rule. News text itself must not directly set a stock price or citizen outcome.
6. Research records remain separate. Citizen narratives and economic outcomes must not silently mutate the research ledger, and research results must not automatically alter citizens' living conditions.

## Ingestion and audit requirements

Every imported observation or event should retain, where available:
- source/provider and source URL or document identifier;
- provider publication/effective timestamp;
- Atlas retrieval timestamp;
- instrument/company/industry/entity mapping;
- original value and normalized value/unit;
- validation status and transformation-rule version;
- batch/run identifier and ingestion outcome.

Use stable source identifiers and idempotency keys to prevent duplicate ingestion. Preserve original observations; corrections should be recorded as new revisions or explicit superseding records rather than silently overwriting history.

## Failure and manual operation

- If a provider is unavailable, retain the last known observation and mark it stale; never fabricate a replacement value.
- Record partial batch failures per provider and allow safe retry without duplicating already accepted records.
- Provide a manual refresh path using the same validation, provenance, and deduplication rules as scheduled ingestion.
- Keep ingestion status, last successful batch, failed providers, and stale-data age visible to operators.

## Implementation sequence

1. Define source adapters and a normalized observation/event schema.
2. Implement idempotent batch ingestion and audit logging.
3. Add manual refresh and CSV import through the same validation pipeline.
4. Add scheduler configuration for 08:00 and 20:00 Asia/Seoul.
5. Connect approved observations to explicit virtual-simulation input rules.
6. Add monitoring, retry handling, stale-data indicators, and integration tests.

## Deployment boundary

GitHub repository storage and GitHub Actions CI are not, by themselves, a continuously running production scheduler or application server. The two daily batches become automatic only after deployment to an appropriate scheduled/cloud execution environment and configuration of authorized data providers. Until then, the policy can be followed through manual batch execution or CI-triggered tests, but neither should be described as a live production service.

## Initial acceptance criteria

- Both batch windows are configurable rather than hard-coded into business logic.
- All timestamps are timezone-aware and stored/normalized consistently.
- Duplicate source events do not create duplicate observations or downstream effects.
- Missing or stale provider data is explicitly marked.
- Observed and virtual_sim records remain separate and traceable.
- A batch can be retried safely after partial failure.
- Tests verify batch idempotency, timestamp handling, source provenance, and failure behavior.
