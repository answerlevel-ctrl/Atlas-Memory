import unittest
from scripts.news_guests.simulate_news import simulate, choose_action, initial_reaction

EVENT = {
    "news_id": "TEST-1", "headline": "Mixed signal test",
    "tags": ["경제", "수출", "소비"], "source_quality": 0.8, "novelty": 0.6,
    "signals": {"export_industry": 0.8, "household_consumption": -0.4,
                "inflation": 0.0, "employment": 0.0, "market_risk": 0.1}
}

def guest(gid, **overrides):
    row = {
        "guest_id": gid, "synthetic": True, "news_interests": ["경제"],
        "portfolio": ["국내주식"], "news_attention": 80, "source_trust": 70,
        "financial_literacy": 60, "risk_tolerance": 70, "loss_aversion": 30,
        "debt_stress": 20, "financial_assets_krw": 20_000_000,
        "debt_krw": 5_000_000, "annual_income_krw": 40_000_000,
        "herding_susceptibility": 50, "impulse_buy_probability": 0.3,
        "risk_label": "중간", "age": 35, "occupation": "사무직"
    }
    row.update(overrides)
    return row

class NewsSimulationTests(unittest.TestCase):
    def test_reproducible(self):
        guests = [guest(f"NG-{i:05d}") for i in range(30)]
        a = simulate(guests, EVENT, seed=7)
        b = simulate(guests, EVENT, seed=7)
        self.assertEqual(a, b)

    def test_all_agents_have_one_action(self):
        guests = [guest(f"NG-{i:05d}") for i in range(25)]
        rows, summary = simulate(guests, EVENT)
        self.assertEqual(len(rows), 25)
        self.assertEqual(sum(summary["actions"].values()), 25)
        self.assertTrue(all(row["synthetic"] for row in rows))

    def test_social_rounds_change_or_preserve_valid_state(self):
        guests = [guest(f"NG-{i:05d}", herding_susceptibility=100) for i in range(40)]
        rows, summary = simulate(guests, EVENT, seed=11, rounds=4, degree=5)
        self.assertTrue(all(-1 <= row["final_stance"] <= 1 for row in rows))
        self.assertEqual(summary["social_rounds"], 4)


    def test_strong_positive_export_signal_can_trigger_buy(self):
        event = dict(EVENT)
        event["signals"] = {"export_industry": 1.0, "household_consumption": 0.0,
                            "inflation": 0.0, "employment": 0.0, "market_risk": 0.0}
        row = guest("NG-BUY", news_attention=100, risk_tolerance=95,
                    source_trust=100, financial_literacy=100,
                    portfolio=["국내주식", "미국주식"])
        stance, attention = initial_reaction(row, event)
        self.assertGreaterEqual(stance, 0.18)
        self.assertEqual(choose_action(row, stance, attention), "buy")

    def test_attention_gate(self):
        row = guest("NG-LOW", news_attention=0)
        _, attention = initial_reaction(row, EVENT)
        self.assertEqual(attention, 0)
        self.assertEqual(choose_action(row, 0.9, attention), "ignore")

if __name__ == "__main__":
    unittest.main()
