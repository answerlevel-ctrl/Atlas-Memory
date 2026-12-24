import json
import tempfile
import unittest
from pathlib import Path
from atlas_sim.profiles import PROFILES, export_profiles, validate_profiles

class CitizenProfileTests(unittest.TestCase):
    def test_ten_distinct_biographies_and_motivations(self):
        validate_profiles()
        self.assertEqual(len(PROFILES), 10)
        self.assertEqual(len({p.private_worry for p in PROFILES.values()}), 10)
        self.assertEqual(len({p.conflict for p in PROFILES.values()}), 10)
        self.assertEqual(len({p.personal_memory for p in PROFILES.values()}), 10)

    def test_work_schedules_are_not_assumed_to_be_weekdays(self):
        self.assertEqual(PROFILES["c05"].workdays, ("토", "일"))
        self.assertEqual(PROFILES["c08"].workdays, ())
        self.assertEqual(PROFILES["c04"].workdays, ())

    def test_kinship_is_explicit_and_resolvable(self):
        self.assertEqual(PROFILES["c01"].kinship["c03"], "어머니")
        self.assertEqual(PROFILES["c02"].kinship["c05"], "사촌 여동생")
        self.assertEqual(PROFILES["c07"].kinship["c08"], "남동생")

    def test_export_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "citizens.jsonl"
            export_profiles(path)
            rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(rows), 10)
            self.assertEqual({x["citizen_id"] for x in rows}, set(PROFILES))

if __name__ == "__main__":
    unittest.main()
