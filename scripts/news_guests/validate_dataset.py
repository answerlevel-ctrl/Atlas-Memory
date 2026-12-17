"""Validate the checked-in synthetic news guest shards."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "data" / "news_guests"
files = sorted(ROOT.glob("guests_*.jsonl"))
rows = [json.loads(line) for path in files for line in path.read_text(encoding="utf-8").splitlines() if line]
ids = [row["guest_id"] for row in rows]
assert len(files) == 10, f"expected 10 shards, got {len(files)}"
assert len(rows) == 10_000, f"expected 10000 rows, got {len(rows)}"
assert len(set(ids)) == 10_000, "duplicate guest IDs"
assert all(row.get("synthetic") is True for row in rows), "missing synthetic provenance"
assert all(row.get("model_version") == "news_guest_v1" for row in rows)
print({"shards": len(files), "guests": len(rows), "unique_ids": len(set(ids)), "synthetic": True})
