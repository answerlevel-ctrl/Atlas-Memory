# Atlas Open World Simulation

A deterministic, event-driven life simulation for the 10,000 synthetic news guests.
This is a simulation, not a dataset of real people. Every generated meal, purchase,
conversation, and daily event must be labeled as simulated.

## Design
- Stable guest traits remain in `data/news_guests/guests_*.jsonl`.
- Mutable life state is stored in SQLite, not repeatedly rewritten into persona files.
- Event-driven lazy updates: only due agents are advanced; inactive agents sleep until
  their next scheduled event.
- Deterministic per-agent/per-day random seeds make runs reproducible.
- Sparse social graph: a small number of persistent ties per agent, not all-to-all links.
- News is injected as an event; impact depends on each guest's interests, literacy,
  trust, loss aversion, debt stress, and portfolio.
- Aggregates are summaries of this synthetic simulation, never public-opinion estimates.

## Run
```bash
python simulation/atlas_world.py --guests data/news_guests --db atlas_world.sqlite --days 1 --report
```

The first run initializes state. Later runs advance the world by the requested number
of simulated days. Use `--report` to print aggregate statistics.

## State model
Needs and routines (sleep/work/meal/leisure), cash flow, assets/debt, mood/stress,
belief/confidence, relationships, and a compact event history. The engine stores
events as provenance-bearing records with `simulated: true`.

## Performance
The scheduler queries only due agents via an indexed SQLite column. No per-minute
global tick is required. Daily routine events are generated from a deterministic seed.
The default social model is sparse and local; avoid O(N^2) pairwise interactions.
For larger populations, partition by region and process due-event batches.

## Limits / next stages
This is a foundational simulation kernel, not yet a calibrated economic model or a
full spatial game world. It does not claim real-time GPS, real people, actual purchases,
or observed meals. Future modules can add a map, employers/households, supply chains,
housing, transport, institutions, and multi-agent dialogue without changing persona
provenance.
