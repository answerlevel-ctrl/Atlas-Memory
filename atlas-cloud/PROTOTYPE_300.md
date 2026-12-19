# Atlas 300-Citizen Prototype

This is the first runnable-scale prototype for Atlas. It is a **synthetic virtual world**, not a calibrated forecast of a real national economy.

## Initial population

- 300 synthetic citizens with deterministic IDs and unique display names
- 100 households with 1–4 members (family-size mix totals exactly 300)
- 25 businesses across 10 sectors
- Citizen profiles: personality, life goal, health, migration, social/legal status
- Household, employer and social-tie links
- Every citizen has a secondary science field; research participation remains a separate flag

## Create the prototype data

Run from the `atlas-cloud` directory after installing the project dependencies:

```bash
python -m app.seed --count 300 --seed 20261220
```

The seed command refuses to mix a new prototype into a database that already contains citizens. Use a clean prototype database. It does not append or overwrite existing records.

## Inspect the world

- `GET /prototype/overview` — population, households, businesses, profiles, social ties, occupation and household-type counts
- `GET /citizens?limit=100&offset=0` — spreadsheet-style citizen listing API
- `GET /citizens/{citizen_id}/profile` — character profile
- `GET /system/version` — platform and engine versions

## Run one monthly economy step

```bash
curl -X POST http://localhost:8000/simulation/prototype/economy/run \
  -H 'Content-Type: application/json' \
  -d '{"period":"2027-01","seed":20261220,"world_id":"prototype-300"}'
```

The run records a monthly ledger for each synthetic citizen. It calculates income, a provisional consumption rule, tax, asset drawdown/saving and debt changes. The identity checked for each citizen is:

```text
change in net worth = income + transfers - consumption - tax
```

A world-period can be simulated only once. Later periods use the latest earlier completed ledger as the opening balance. Runs are stored with the world ID, period, random seed and economy engine version.

## Explicit limitations

This is not yet a complete society simulator:

- Household members are linked, but marriage, parent-child and friendship dynamics are not yet modeled as evolving behavior.
- Business revenue/costs are initial reference values; firm production, payroll, investment, insolvency and bankruptcy are not yet simulated.
- Government transfers and policy are currently zero/placeholder; the tax rate and consumption propensity are provisional assumptions.
- Health and legal status are profile attributes, not yet causal disease/crime event systems.
- Science research remains separate; citizen profile fields do not automatically mutate from research outcomes.
- The market, company/news, forecasting and narrative engines remain planned.

The next validation step is to run the seed on a clean database, inspect the 300/100/25 counts, then run several consecutive months and test balance identities and state transitions.
