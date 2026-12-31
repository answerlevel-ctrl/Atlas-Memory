"""Regression tests for persistent JSONL fidelity and supported scale fixtures."""
import json
import tempfile
import unittest
from dataclasses import asdict
from datetime import date
from pathlib import Path

from atlas_sim.social import SocialSimulation, make_ten_citizens
from benchmark_scale import make_population


class PersistentExportRegressionTests(unittest.TestCase):
    def test_sqlite_jsonl_export_matches_exact_persisted_history(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "history.sqlite3"
            citizens, households = make_ten_citizens()
            sim = SocialSimulation(
                citizens, households, seed=53, storage_path=database
            )
            try:
                sim.run(date(2026, 12, 1), 5)

                # Capture the source-of-truth rows before exporting. Export must
                # preserve every field and ordering, not merely the row counts.
                expected_events = sim.history_events()
                expected_ledger = sim.history_ledger()
                expected_diaries = [
                    {
                        "citizen_id": row["citizen_id"],
                        "date": row["day"],
                        "title": row["title"],
                        "body": row["body"],
                    }
                    for row in sim.history_diaries()
                ]
                expected_citizens = [
                    asdict(person)
                    for person in sorted(
                        sim.citizens.values(), key=lambda person: person.citizen_id
                    )
                ]
                expected_households = [
                    asdict(household)
                    for household in sorted(
                        sim.households.values(),
                        key=lambda household: household.household_id,
                    )
                ]

                output = root / "jsonl"
                sim.save_jsonl(output)

                def read_jsonl(filename):
                    with (output / filename).open(encoding="utf-8") as stream:
                        return [json.loads(line) for line in stream]

                self.assertEqual(read_jsonl("events.jsonl"), expected_events)
                self.assertEqual(read_jsonl("ledger.jsonl"), expected_ledger)
                self.assertEqual(read_jsonl("diaries.jsonl"), expected_diaries)
                self.assertEqual(read_jsonl("citizens.jsonl"), expected_citizens)
                self.assertEqual(read_jsonl("households.jsonl"), expected_households)

                # A read/export operation must not alter persisted source rows.
                self.assertEqual(sim.history_events(), expected_events)
                self.assertEqual(sim.history_ledger(), expected_ledger)
                self.assertEqual(
                    [
                        {
                            "citizen_id": row["citizen_id"],
                            "day": row["day"],
                            "title": row["title"],
                            "body": row["body"],
                        }
                        for row in sim.history_diaries()
                    ],
                    [
                        {
                            "citizen_id": row["citizen_id"],
                            "day": row["date"],
                            "title": row["title"],
                            "body": row["body"],
                        }
                        for row in expected_diaries
                    ],
                )
            finally:
                sim.store.close()

    def test_ten_thousand_population_fixture_has_unique_linked_records(self):
        citizens, households = make_population(10_000)
        citizen_ids = {person.citizen_id for person in citizens}
        household_ids = {household.household_id for household in households}

        self.assertEqual(len(citizens), 10_000)
        self.assertEqual(len(citizen_ids), 10_000)
        self.assertEqual(len(households), 3_000)
        self.assertEqual(len(household_ids), 3_000)
        self.assertTrue(all(person.household_id in household_ids for person in citizens))
        self.assertTrue(
            all(
                relationship_id in citizen_ids
                for person in citizens
                for relationship_id in person.relationships
            )
        )
        self.assertTrue(
            all(
                member_id in citizen_ids
                for household in households
                for member_id in household.members
            )
        )


if __name__ == "__main__":
    unittest.main()
