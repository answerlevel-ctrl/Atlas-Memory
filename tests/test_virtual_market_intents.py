import unittest

from scripts.news_guests.simulate_virtual_markets import simulate


def guest(gid):
    return {
        "guest_id": gid, "synthetic": True,
        "portfolio": ["국내주식", "미국주식", "ETF"],
        "news_interests": ["AI·반도체", "주식·기업실적"],
        "risk_tolerance": 75, "debt_stress": 20,
        "news_attention": 90, "financial_literacy": 75,
        "financial_assets_krw": 500_000_000,
        "base_cash_preference": 0.1,
        "risk_label": "공격형", "age": 35, "occupation": "사무직",
    }


EVENT = {"news_id": "TEST-MARKETS", "signals": {"export_industry": 0.8}}


class VirtualMarketIntentTests(unittest.TestCase):
    def test_wealth_does_not_become_an_order_amount(self):
        rows, summary = simulate([guest(f"NG-{i:05d}") for i in range(100)], EVENT, 17)
        self.assertTrue(rows)
        self.assertTrue(all(row["action"] == "buy_intent" for row in rows))
        self.assertTrue(all(row["simulated_order_krw"] is None for row in rows))
        self.assertTrue(all(row["order_status"].startswith("intent_only_") for row in rows))
        self.assertFalse(summary["order_amounts_computed"])
        self.assertTrue(all(value is None for value in summary["order_value_krw_by_market"].values()))
        self.assertTrue(all(item["simulated_order_krw"] is None for item in summary["stocks"]))

    def test_intent_selection_is_reproducible(self):
        guests = [guest(f"NG-{i:05d}") for i in range(80)]
        first = simulate(guests, EVENT, 20261217)
        second = simulate(guests, EVENT, 20261217)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
