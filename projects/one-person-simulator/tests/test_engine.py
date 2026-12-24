import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path

from atlas_sim.engine import Household, Person, Simulation, make_seed_person


class SimulationTests(unittest.TestCase):
    def build(self):
        person, household = make_seed_person()
        return Simulation([person], [household], seed=11)

    def test_one_person_is_created_with_independent_identity(self):
        sim = self.build()
        self.assertEqual(sim.population, 1)
        self.assertEqual(sim.people["person-000001"].household_id, "household-000001")

    def test_diary_and_state_advance(self):
        sim = self.build()
        sim.run(date(2026, 12, 1), 3)
        self.assertEqual(len(sim.diaries["person-000001"]), 3)
        self.assertEqual(sim.people["person-000001"].day_index, 3)
        self.assertIn("보증금 500만 원", sim.diaries["person-000001"][0]["body"])

    def test_replay_is_deterministic(self):
        a, b = self.build(), self.build()
        a.run(date(2026, 12, 1), 30)
        b.run(date(2026, 12, 1), 30)
        self.assertEqual(a.person_snapshot("person-000001"), b.person_snapshot("person-000001"))

    def test_jsonl_persistence(self):
        sim = self.build()
        sim.run(date(2026, 12, 1), 2)
        with tempfile.TemporaryDirectory() as tmp:
            sim.save_jsonl(tmp)
            self.assertTrue((Path(tmp) / "people.jsonl").exists())
            self.assertEqual(len((Path(tmp) / "diaries.jsonl").read_text(encoding="utf-8").splitlines()), 2)

    def test_duplicate_person_id_is_rejected(self):
        person, household = make_seed_person()
        duplicate = Person(**{**person.__dict__, "name": "중복 ID 테스트"})
        with self.assertRaises(ValueError):
            Simulation([person, duplicate], [household], seed=11)

    def test_population_is_data_driven_to_10000(self):
        template_person, template_household = make_seed_person()
        people, households = [], []
        for i in range(10_000):
            pid, hid = f"person-{i + 1:06d}", f"household-{i + 1:06d}"
            people.append(replace(template_person, person_id=pid, household_id=hid))
            households.append(replace(template_household, household_id=hid, members=[pid]))
        sim = Simulation(people, households, seed=11)
        self.assertEqual(sim.population, 10_000)
        sim.run(date(2026, 12, 1), 1)
        self.assertEqual(len(sim.diaries), 10_000)
        self.assertEqual(sim.people["person-000001"].day_index, 1)
        self.assertEqual(sim.people["person-010000"].day_index, 1)

    def test_rejected_expense_does_not_change_ledger_or_cash(self):
        sim = self.build()
        person = sim.people["person-000001"]
        before_cash = person.cash
        before_ledger = len(sim.ledger)
        with self.assertRaises(ValueError):
            sim._record(date(2026, 12, 1), person, "expense", before_cash + 1, "불가능한 지출")
        self.assertEqual(person.cash, before_cash)
        self.assertEqual(len(sim.ledger), before_ledger)

    def test_jsonl_records_are_separate_valid_lines(self):
        import json
        sim = self.build()
        sim.run(date(2026, 12, 1), 2)
        with tempfile.TemporaryDirectory() as tmp:
            sim.save_jsonl(tmp)
            rows = (Path(tmp) / "diaries.jsonl").read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(rows), 2)
            self.assertEqual([json.loads(row)["date"] for row in rows], ["2026-12-01", "2026-12-02"])


if __name__ == "__main__":
    unittest.main()
