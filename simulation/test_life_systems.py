import unittest
from simulation.life_systems import (
    HouseholdBudget, age_transition, apply_monthly_budget, apply_world_shock,
    monthly_budget, relationship_change, stable_rng, update_needs,
)

class LifeSystemsTests(unittest.TestCase):
    def setUp(self):
        self.person = {"guest_id": "NG-TEST", "annual_income_krw": 36_000_000}
        self.state = {"cash": 1_000_000, "assets": 5_000_000, "debt": 2_000_000,
                      "stress": 30, "hunger": 80, "energy": 20, "social_need": 80}

    def test_budget_is_reproducible_and_balanced(self):
        a = monthly_budget(self.person, self.state, "2026-12")
        b = monthly_budget(self.person, self.state, "2026-12")
        self.assertEqual(a, b)
        self.assertGreaterEqual(a.income, 0)
        self.assertGreaterEqual(a.deficit, 0)
        self.assertGreaterEqual(a.savings, 0)
        out = apply_monthly_budget(self.state, a)
        expected = max(0, self.state["cash"] + a.income - a.essential - a.housing -
                       a.transport - a.debt_service - a.discretionary)
        self.assertEqual(out["cash"], expected)

    def test_unemployment_creates_strain(self):
        b = monthly_budget(self.person, self.state, "2026-12", unemployment=True)
        out = apply_monthly_budget(self.state, b)
        self.assertGreaterEqual(out["financial_strain"], 30)
        self.assertTrue(out["simulated"])

    def test_needs_are_bounded_and_action_specific(self):
        out = update_needs(self.state, "sleep", stable_rng("test"))
        self.assertGreater(out["energy"], self.state["energy"])
        self.assertLessEqual(out["energy"], 100)
        self.assertTrue(out["simulated"])

    def test_relationship_drift_is_bounded(self):
        x = relationship_change(.5, "help", .8, .7, stable_rng("tie"))
        self.assertGreaterEqual(x, 0)
        self.assertLessEqual(x, 1)
        self.assertGreater(x, .5)

    def test_life_stage_and_macro_shock(self):
        self.assertEqual(age_transition(67, "전문직")["life_stage"], "후기 생애기")
        out = apply_world_shock(self.state, {"name":"recession", "income_factor":.7,
                                             "asset_factor":.8, "stress_delta":15})
        self.assertEqual(out["stress"], 45)
        self.assertEqual(out["assets"], 4_000_000)

if __name__ == "__main__":
    unittest.main()
