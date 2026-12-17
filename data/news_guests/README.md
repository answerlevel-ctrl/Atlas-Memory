# News Guests: 10,000 Synthetic Agents

This directory contains 10,000 individually parameterized **synthetic** news-consumer agents for the Atlas financial-news briefing simulator.

## Files
- `guests_01.jsonl` ... `guests_10.jsonl`: 1,000 agents per shard; JSON Lines UTF-8.
- IDs are stable within this dataset: `NG-00001` ... `NG-10000`.

## Intended use
For each real news briefing, pass the article/event features into a behavioral model and calculate each guest's attention, interpretation, confidence update, and possible actions (buy/sell/hold, save/spend, share/ignore). Aggregate the 10,000 outcomes by age, income, wealth, debt stress, risk tolerance, literacy, and news interest.

## Schema
`guest_id, display_name, name_provenance, age, region, occupation, annual_income_krw, financial_assets_krw, debt_krw, portfolio, investing_experience, risk_tolerance, risk_label, financial_literacy, news_interests, news_attention, source_trust, loss_aversion, herding_susceptibility, debt_stress, decision_latency_hours, impulse_buy_probability, base_cash_preference, model_version, synthetic`.

`display_name` is a deterministic synthetic Korean display name. Each record also stores `gender_presentation` and `name_generation` metadata so the fictional name style and generated presentation can be kept internally consistent. This is a simulation convention, not a claim about any real person's gender identity. Names are fictional labels, not verified identities. `name_provenance` records the synthetic generation method.

Age/name-generation cohorts are: `young` 19–29, `adult` 30–44, `mid` 45–59, and `senior` 60–74. Names are generated with cohort-aware Korean naming conventions; these are stylized synthetic priors, not a statistically representative study of real naming frequency. All scores are model parameters on a 0-100 scale unless otherwise stated. Income/assets/debt are Korean won. `synthetic=true` is mandatory provenance metadata.

## Important limitations
- These are generated personas, not real people, survey respondents, customers, or a representative sample of Korea.
- Distributions are illustrative priors, not calibrated population estimates. Do not present aggregate outputs as public opinion or measured investor behavior.
- The roster stores stable traits and fictional naming metadata. Open-world appearance generation must inherit the roster's `gender_presentation` and age cohort rather than randomly contradicting them. Daily news reactions must be computed from the actual briefing; never pre-label a guest as bullish or bearish without an event.
- Use deterministic seeds and record model version, news features, and assumptions for reproducibility. Run sensitivity analysis before interpreting results.

## Integrity checks
Expected: exactly 10,000 unique IDs; 10 shards; 1,000 records per shard; every record has `synthetic=true`.
