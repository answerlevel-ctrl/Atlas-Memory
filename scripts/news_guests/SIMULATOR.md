# News Guest Behavioral Simulator

A reproducible, standard-library-only agent simulation for the 10,000 synthetic news-consumer personas.

## Run

From the repository root:

```bash
python scripts/news_guests/simulate_news.py
python -m unittest tests.test_news_simulation -v
```

Optional parameters: `--event PATH`, `--output PATH`, `--seed INT`, `--rounds INT`, `--degree INT`.

The default event is `data/news_events/korea_export_consumption_2026-12-17.json`.
Outputs are an agent-level CSV and an aggregate JSON summary under `reports/news_simulation/`.

## Model

1. **Exposure and attention:** each persona's news-attention score, topic interest, novelty, and source quality determine attention and signal attenuation.
2. **Individual interpretation:** event signals are weighted by portfolio, debt stress, income, occupation, and financial characteristics.
3. **Peer interaction:** each agent receives a fixed seeded sample of peer stances. Herding susceptibility controls how much the agent moves toward the peer mean over repeated rounds.
4. **Action classification:** agents are classified as ignore, buy, sell, save, spend, research, or hold.

All randomness is seeded. The same dataset, event, seed, and parameters produce the same output.

## Important interpretation limits

- Every persona is synthetic. This is not a representative sample, public-opinion poll, forecast, or estimate of actual trading.
- Event signal values are researcher-coded inputs, not measured causal effects.
- The peer network is a simplified random-contact model, not a measured social network.
- Action labels are simulated categories, not actual transactions or intentions.
- Run sensitivity checks with multiple seeds, signal strengths, peer degrees, and interaction rounds before drawing conclusions.
- Do not interpret a single run's percentages as the percentage of Korean people who would behave that way.
