# Atlas Social Event Engine v0.1

## Purpose

The first social-engine slice converts economic outcomes into a queryable, append-only citizen event history. It is a derived narrative/observability layer, not a second source of economic truth.

## Data boundary

- Scope: `virtual_sim` only; the existing economy route rejects observed citizen records.
- Source of truth: `Citizen`, `CitizenProfile`, `CitizenMonthlyLedger`, `EconomicRun`, and business ledgers.
- Derived output: `CitizenLifeEvent`.
- Citizen events do not mutate citizen attributes, household balances, business balances, or research records.
- Events are committed in the same transaction as the monthly economic run.
- A unique constraint on (citizen, run, event type) prevents duplicate event rows within one run.

## v0.1 event types

| Event | Trigger | Meaning |
|---|---|---|
| `financial_strain` | Closing debt exceeds opening debt in the citizen cash-flow calculation | The citizen used all available assets and still had a cash deficit |
| `job_loss` | A firm flow produces layoffs and the citizen is selected for dismissal | Employment ends; occupation becomes job-seeking and employer is cleared |
| `reemployment` | An unemployed citizen is selected for a firm's available hire | Employer and wage run-rate are updated for the next period |

Severity is a transparent rule-based 1–5 label, not a calibrated probability or clinical/social diagnosis.

## API

- `GET /citizen-events?period=YYYY-MM&event_type=financial_strain&citizen_id=1&limit=100&offset=0`
- `GET /citizens/{citizen_id}/events?limit=50`

The feed is ordered newest period first and supports pagination. Each event carries its economic basis so a reader can inspect why it was emitted.

## Monthly state transition

1. Reject duplicate world/period runs and reject observed records in this virtual prototype.
2. Read prior citizen ledgers to determine opening assets and debt.
3. Calculate monthly citizen cash flows and persist immutable ledgers.
4. Emit financial-strain events when the flow increases debt.
5. Run business production, sales, payroll, supply-chain and cash-flow calculations.
6. Apply layoffs and hires to next-period citizen employment state and emit corresponding events.
7. Recalculate household income run-rates.
8. Commit the run, ledgers, state transitions and events together.

The current event narrative is explanatory text derived from the recorded economic basis. It is not a free-form AI-generated biography.

## Explicitly not implemented yet

- Age progression and birthdays
- Health deterioration, treatment, recovery, disability and care relationships
- Migration between cities and housing changes
- Marriage, separation, birth, death and household restructuring
- Crime, justice, incarceration and rehabilitation dynamics
- Education, skill acquisition, career changes and labor-market matching beyond the current basic hire/layoff rule
- Dynamic friendship/family relationship strength
- Calibrated transition probabilities from observed longitudinal data
- A full agent decision model

These must be added as separate, auditable state-transition modules. Do not make research outcomes automatically alter citizens' living conditions; keep the research ledger separate as previously specified.

## Verification boundary

CI uses a temporary SQLite database. The integration test seeds 300 synthetic citizens, forces a reproducible household cash shortfall, runs one monthly economy period, checks that a financial-strain event is persisted, and reads it through both citizen-specific and global event APIs.

CI success does not prove PostgreSQL deployment, Android connectivity, long-running cloud operation, or empirical realism.
