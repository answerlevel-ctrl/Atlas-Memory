import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from evaluate_runs import load_records, summarize, validate_record


def completed(task_id, group, score, critical=False):
    return {
        "task_id": task_id,
        "run_group": group,
        "status": "completed",
        "predeclared_success_criteria": "pass the declared checks",
        "evidence": ["test log or output reference"],
        "verification": "independent check completed",
        "score": score,
        "critical_failure": critical,
    }


class EvaluateRunsTests(unittest.TestCase):
    def test_summary_compares_groups_and_critical_failures(self):
        records = [
            completed("B01", "baseline", 2),
            completed("B02", "baseline", 3, True),
            completed("B01", "intervention", 4),
            completed("B02", "intervention", 3),
        ]
        result = summarize(records)
        self.assertEqual(result["groups"]["baseline"]["n"], 2)
        self.assertEqual(result["groups"]["baseline"]["mean_score"], 2.5)
        self.assertEqual(result["groups"]["baseline"]["pass_rate"], 0.5)
        self.assertEqual(result["groups"]["baseline"]["critical_failure_rate"], 0.5)
        self.assertEqual(result["comparison"]["mean_score_delta"], 1.0)
        self.assertEqual(result["comparison"]["pass_rate_delta"], 0.5)
        self.assertEqual(result["comparison"]["critical_failure_rate_delta"], -0.5)

    def test_completed_record_without_evidence_is_rejected(self):
        record = completed("B03", "baseline", 4)
        record["evidence"] = []
        with self.assertRaisesRegex(ValueError, "requires evidence"):
            validate_record(record, 7)

    def test_completed_record_without_success_criteria_is_rejected(self):
        record = completed("B04", "baseline", 4)
        record["predeclared_success_criteria"] = " "
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            validate_record(record, 8)

    def test_non_completed_records_are_not_scored(self):
        record = {
            "task_id": "B10",
            "run_group": "baseline",
            "status": "not_attempted",
        }
        validate_record(record, 9)
        result = summarize([record])
        self.assertEqual(result["completed_records"], 0)
        self.assertIsNone(result["groups"]["baseline"]["mean_score"])

    def test_jsonl_is_loaded_and_validated(self):
        rows = [completed("B01", "baseline", 3), completed("B01", "intervention", 4)]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.jsonl"
            path.write_text("\n".join(__import__("json").dumps(row) for row in rows), encoding="utf-8")
            loaded = load_records(path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(summarize(loaded)["comparison"]["mean_score_delta"], 1.0)


if __name__ == "__main__":
    unittest.main()
