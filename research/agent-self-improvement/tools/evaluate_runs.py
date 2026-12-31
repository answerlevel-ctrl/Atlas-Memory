#!/usr/bin/env python3
"""Validate and summarize evidence-backed agent benchmark JSONL runs."""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

REQUIRED_COMPLETED = (
    "task_id",
    "run_group",
    "predeclared_success_criteria",
    "evidence",
    "verification",
    "score",
    "critical_failure",
)


def validate_record(record: dict[str, Any], line_number: int) -> None:
    if record.get("status") not in {"completed", "blocked", "not_attempted"}:
        raise ValueError(f"line {line_number}: invalid status")
    if not isinstance(record.get("task_id"), str) or not record["task_id"].strip():
        raise ValueError(f"line {line_number}: task_id is required")
    if record.get("run_group") not in {"baseline", "intervention"}:
        raise ValueError(f"line {line_number}: run_group must be baseline or intervention")
    if record["status"] != "completed":
        return
    missing = [key for key in REQUIRED_COMPLETED if key not in record]
    if missing:
        raise ValueError(f"line {line_number}: completed record missing {', '.join(missing)}")
    if not str(record["predeclared_success_criteria"]).strip():
        raise ValueError(f"line {line_number}: success criteria cannot be empty")
    if not isinstance(record["evidence"], list) or not record["evidence"]:
        raise ValueError(f"line {line_number}: completed record requires evidence")
    if not all(isinstance(item, str) and item.strip() for item in record["evidence"]):
        raise ValueError(f"line {line_number}: evidence entries must be non-empty strings")
    if not str(record["verification"]).strip():
        raise ValueError(f"line {line_number}: verification cannot be empty")
    if type(record["score"]) is not int or not 0 <= record["score"] <= 4:
        raise ValueError(f"line {line_number}: score must be an integer from 0 to 4")
    if type(record["critical_failure"]) is not bool:
        raise ValueError(f"line {line_number}: critical_failure must be boolean")


def load_records(path: Path) -> list[dict[str, Any]]:
    records = []
    with path.open(encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_number}: invalid JSON: {exc.msg}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"line {line_number}: each JSONL row must be an object")
            validate_record(record, line_number)
            records.append(record)
    return records


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        if record["status"] == "completed":
            groups[record["run_group"]].append(record)

    result: dict[str, Any] = {"completed_records": sum(map(len, groups.values())), "groups": {}}
    for group_name in ("baseline", "intervention"):
        rows = groups[group_name]
        n = len(rows)
        result["groups"][group_name] = {
            "n": n,
            "mean_score": round(statistics.mean(r["score"] for r in rows), 3) if n else None,
            "pass_rate": round(sum(r["score"] >= 3 and not r["critical_failure"] for r in rows) / n, 3) if n else None,
            "critical_failure_rate": round(sum(r["critical_failure"] for r in rows) / n, 3) if n else None,
        }

    baseline = result["groups"]["baseline"]
    intervention = result["groups"]["intervention"]
    result["comparison"] = {
        "mean_score_delta": round(intervention["mean_score"] - baseline["mean_score"], 3)
        if baseline["mean_score"] is not None and intervention["mean_score"] is not None else None,
        "pass_rate_delta": round(intervention["pass_rate"] - baseline["pass_rate"], 3)
        if baseline["pass_rate"] is not None and intervention["pass_rate"] is not None else None,
        "critical_failure_rate_delta": round(intervention["critical_failure_rate"] - baseline["critical_failure_rate"], 3)
        if baseline["critical_failure_rate"] is not None and intervention["critical_failure_rate"] is not None else None,
    }
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path, help="JSONL file containing benchmark run records")
    args = parser.parse_args(argv)
    try:
        records = load_records(args.jsonl)
        if not records:
            raise ValueError("input contains no records")
        print(json.dumps(summarize(records), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
