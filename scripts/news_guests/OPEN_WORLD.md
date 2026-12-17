# Atlas Text-Only Open World

## Design premise
The 10,000 synthetic guests are inhabitants of one persistent, text-only economic society. There is no graphical map; the world is represented by a connected location graph, daily schedules, resource constraints, social contact, media exposure and persistent individual knowledge.

## World locations
- Residential district: home, rest, household decisions.
- Workplace district: income, workplace conversations and industry exposure.
- Commercial district: purchases, services, consumption and chance encounters.
- Financial district: brokers, banks, research desks and company information.
- Library: long-form research and learning.
- Plaza: public conversation, rumors and social diffusion.
- Online plaza: feeds, discussion and rapid but uneven information.
- Transit hub: movement and opportunity cost.

Agents can move only along connected map edges. Their time, energy, wallet, attention and information literacy constrain behavior. Occupation, region, age, existing portfolio, interests, debt stress, risk tolerance and personality influence their schedules and choices.

## Company knowledge model
Awareness is not understanding. For each company an agent may separately accumulate:
- recognition of name, ticker and exchange;
- business understanding;
- verified facts and source provenance;
- confidence and recency;
- source type (news, research, work, social conversation).

A company is not described by a guessed sector or ticker. Only profiles marked `verification_status=verified`, with `source_url`, `as_of`, and a business description can teach company facts. Unknown information remains unknown.

## Verified company profile schema
One JSON object per line in `data/company_profiles/verified_profiles.jsonl`:
```json
{"market":"NASDAQ","ticker":"NVDA","name":"NVIDIA","business_description":"...","products":["..."],"customers":["..."],"revenue_segments":["..."],"risks":["..."],"key_facts":["..."],"source_url":"https://...","as_of":"2026-12-17","verification_status":"verified"}
```
Do not mark a profile verified unless its claims are supported by a primary filing or the company's official materials. Keep contradictory facts and source dates rather than overwriting history.

## Simulation stages
1. Populate and validate the full KOSPI, KOSDAQ and NASDAQ equity universe.
2. Attach verified company profiles and dated news/events.
3. Run daily life, work, consumption, travel, media and social interaction.
4. Let agents discover companies and update beliefs with source confidence.
5. Only then allow financial decisions, with cash, holdings, liquidity, fees, FX, taxes and uncertainty modeled separately.
6. Preserve per-agent state, knowledge ledger, world events and aggregate statistics.

## Current prototype boundary
`simulate_open_world.py` runs the text-only world and company knowledge accumulation for 10,000 guests. It does not yet simulate executed orders, persistent production chains, physical inventory, politics, company competition or a full dynamic labor market. It must not be described as a complete open-world economy until those systems exist.
