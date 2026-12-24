import unittest

from atlas_sim.goals import GOALS, validate_goals
from atlas_sim.social import make_ten_citizens


class GoalCostTests(unittest.TestCase):
    def test_all_ten_goals_have_valid_ranges_and_basis(self):
        validate_goals()
        self.assertEqual(len(GOALS), 10)
        self.assertTrue(all(g.low_amount <= g.target_amount <= g.high_amount for g in GOALS.values()))
        self.assertTrue(all(g.scope and g.basis and g.evidence_grade for g in GOALS.values()))

    def test_social_engine_uses_evidence_labelled_goal_targets(self):
        citizens, _ = make_ten_citizens()
        by_id = {p.citizen_id: p for p in citizens}
        for citizen_id, goal in GOALS.items():
            self.assertEqual(by_id[citizen_id].desire_cost, goal.target_amount)

    def test_full_deposit_is_not_confused_with_contribution_goals(self):
        self.assertEqual(GOALS["c01"].target_amount, 10_000_000)
        self.assertIn("보증금 전체", GOALS["c01"].scope)
        self.assertEqual(GOALS["c03"].target_amount, 500_000)
        self.assertIn("보태는", GOALS["c03"].scope)
        self.assertEqual(GOALS["c05"].target_amount, 700_000)
        self.assertIn("일부", GOALS["c05"].scope)


if __name__ == "__main__":
    unittest.main()
