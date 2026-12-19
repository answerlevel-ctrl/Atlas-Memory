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

The run records monthly ledgers for each synthetic citizen and active business. It calculates household income, consumption, tax, asset drawdown/saving and debt changes; business sales from local consumer demand plus a small explicit external-demand allowance; payroll; operating costs; profit/loss; cash and debt financing; and conditional layoffs or hiring. The identity checked for each citizen is:

```text
change in net worth = income + transfers - consumption - tax
```

A world-period can be simulated only once. Later periods use the latest earlier completed ledger as the opening balance. Runs are stored with the world ID, period, random seed and economy engine version.

## Explicit limitations

This is not yet a complete society simulator:

- Household members are linked, but marriage, parent-child and friendship dynamics are not yet modeled as evolving behavior.
- Demand is split across broad sectors using fixed prototype weights, not measured household expenditure categories. Firms compete within sectors using a simple competitiveness score; this is not yet product-level price formation or a full input-output market.
- The external-demand allowance is a provisional 15% of payroll, not a measured export series.
- Payroll is the sum of current employee incomes; layoffs take effect in the following period, so the current month's wage ledger remains intact.
- Hiring is a simple one-worker rule for profitable, liquid firms; vacancies, skills matching, recruitment time and investment are not modeled.
- Productivity, quality, price and capacity indices are synthetic initial conditions. They are not estimates of real firms or empirically calibrated parameters.
- Inventory, intermediate goods, supplier networks, taxes on firms, capital expenditure and dynamic price adjustment are not implemented yet.
- Insolvency is represented by cash depletion, debt accumulation and conditional layoffs; formal bankruptcy, creditor defaults and firm entry/exit are not yet modeled.
- Government transfers and policy are currently zero/placeholder; the tax rate and consumption propensity are provisional assumptions.
- Health and legal status are profile attributes, not yet causal disease/crime event systems.
- Science research remains separate; citizen profile fields do not automatically mutate from research outcomes.
- The market, company/news, forecasting and narrative engines remain planned.

The seed test now creates all 300 citizens, 100 households and 25 firms, advances a complete monthly business/economy run, and checks that 300 citizen ledgers and 25 business ledgers are written. A separate API test advances two consecutive months and verifies that layoffs reduce the following month's household wage income.

For existing prototype databases, API startup applies idempotent additive schema upgrades for the new business stress and monthly employment snapshot columns. This is a transitional migration helper; a versioned Alembic migration system is still planned before production deployment.


## Business-cycle API (engine 0.2.0)

- `GET /businesses` — active firms and current financial state
- `GET /businesses/{business_id}/ledger?limit=12` — monthly sales, payroll, costs, profit, cash, debt, headcount, layoffs and hires
- `POST /simulation/prototype/economy/run` — advances both household and firm ledgers for one month

Each prototype firm now has distinct productivity, price, quality and monthly revenue capacity indices. Household demand is first split across represented sectors using explicit provisional sector weights, then allocated among firms within each sector according to productivity × quality ÷ price. A firm cannot sell beyond its monthly capacity; unmet demand remains unserved rather than being counted as revenue. Higher productivity also reduces the firm's modeled operating-cost burden. Market share and capacity utilization are retained in the monthly business ledger.

Business accounts keep payroll separate from non-payroll operating costs. Firm losses consume cash first and then increase debt. Repeated losses combined with weak liquidity or excessive debt trigger layoffs; layoffs set the worker's next-period wage to zero and change their occupation to job-seeking. Profitable, liquid firms can hire one unemployed adult, with a provisional wage based on their existing workforce. Household income is recalculated after these employment changes for the next period.

## Product and supply-chain prototype (economy engine 0.4.0)

- Each firm has one named prototype product and a product category aligned to its sector.
- The seed creates 25 supplier-to-buyer links. Each buyer requests intermediate inputs as a share of its planned output value; suppliers have monthly delivery caps.
- Supplier capacity is shared across buyers proportionally. Delivered input value is recorded in a dedicated supply ledger; buyers' saleable output is reduced by their input fill ratio.
- Intermediate-goods purchases are recorded as buyer input costs and supplier revenue. Firm gross revenue therefore includes both final consumer sales and intermediate sales; do not interpret the sum as GDP.
- `GET /products` lists active firm products; optional `?category=...` filters by category.
- `GET /supply-chain` lists supplier relationships. `GET /businesses/{id}/supply-history` shows the firm's purchases and deliveries.
- Supply accounting currently uses monetary values as a proxy, not physical kilograms/units. It is a one-tier procurement model: no multi-stage bill of materials, inventory depletion, transport delay, substitution, credit terms or dynamic supplier discovery.
- Product identity is one prototype product per firm. There is no SKU catalogue, consumer-level choice model or endogenous price adjustment yet.


## Firm production prototype (economy engine 0.5.0)

- Monthly production is now calculated separately from sales. Each firm is constrained by its monthly plant-capacity value, payroll-derived labor capacity, and delivered raw-material value.
- Labor capacity is estimated as monthly payroll × productivity index × 4.0. The multiplier is a provisional modeling assumption, not an empirically estimated production function.
- The procurement plan includes a 10% target finished-goods buffer above expected final demand. Production may therefore exceed current-period sales, with the remainder carried as finished inventory.
- Existing finished goods are sold before new production. Raw-material inventory carries forward after subtracting materials consumed in production.
- Monthly business ledgers now record production value, sales from opening inventory, closing finished-goods inventory, closing raw-material inventory, labor capacity, input consumption and unmet demand. The business record maintains both inventory balances.
- The production calculation currently uses monetary value as a common proxy rather than physical units. It does not yet model worker skill mix, shifts, machine-level bottlenecks, energy, depreciation, product-specific bills of materials, spoilage, or dynamic capacity investment.
- Supplier delivery is still allocated by contractual monthly link capacity. This iteration constrains buyer production by delivered inputs, but does not yet solve a fully recursive multi-tier production network in which each supplier's own factory output is recalculated before deliveries are committed.

The model is deliberately a small-town prototype, not an empirically calibrated macroeconomic model. Its demand allocation and hiring/layoff thresholds are transparent assumptions that must be calibrated against data before forecasting claims are made.


## 기업 서사 시스템 (prototype)

- 25개 가상 기업에 서로 다른 상호·창업자·창업 배경·창업 동기·결정적 사건·현재 갈등·전략 목표·조직문화를 부여한다.
- 기업 서사는 `business_stories` 테이블에 기업별 1건으로 저장되며, 기업 재무·생산 원장과 분리된다.
- API: `GET /business-stories`, `GET /businesses/{business_id}/story`.
- 현재 서사는 시뮬레이션 시작 시점의 고정된 기업 연혁과 현재 갈등이다. 경제 실행 결과에 따라 사건이 자동으로 진전되는 동적 서사 엔진은 아직 구현되지 않았다.
- 인물·기업의 실제 역사로 오인하지 않도록 모두 합성 창작 데이터로 취급한다.


## Economy-driven company narrative events (economy engine 0.6.0)

- Each completed monthly firm result can generate immutable narrative events in `business_narrative_events`.
- Event triggers are derived from the same period's recorded economic results: layoffs/hiring, consecutive losses, debt increases, supplier fill-rate shortfalls, unmet demand, high capacity utilization, and excess finished inventory.
- Each event stores its period, event type, severity, prose, and the numeric/economic basis that triggered it. A uniqueness constraint prevents duplicate event types for the same firm and period.
- APIs: `GET /business-events?period=YYYY-MM&event_type=...` and `GET /businesses/{id}/events`.
- Narrative events are downstream observations only. They do not alter cash, debt, production, prices, employment, or citizen profiles. Accounting and production ledgers remain authoritative.
- Trigger thresholds and prose are transparent prototype rules, not empirically calibrated causal estimates. The engine currently records event beats, not autonomous dialogue, board decisions, or multi-character scene generation.
