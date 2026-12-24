"""Run or resume the ten-citizen simulation with durable SQLite history."""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from atlas_sim.social import SocialSimulation, make_ten_citizens


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=31)
    parser.add_argument("--database", default="runs/persistent/social.sqlite3")
    parser.add_argument("--seed", type=int, default=23)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.days < 0:
        parser.error("--days must be non-negative")

    database = Path(args.database)
    if args.resume:
        simulation = SocialSimulation.resume(database)
        simulation.run_from_checkpoint(args.days)
    else:
        citizens, households = make_ten_citizens()
        simulation = SocialSimulation(
            citizens, households, seed=args.seed, storage_path=database
        )
        simulation.run(date(2026, 12, 1), args.days)

    simulation.assert_invariants(deep=True)
    counts = simulation.store.counts()
    last_day = simulation.store.last_day or "not-started"
    output = database.parent / "export"
    simulation.save_jsonl(output)
    print(f"population={simulation.population}")
    print(f"last_day={last_day}")
    print(f"events={counts['events']}")
    print(f"ledger_lines={counts['ledger']}")
    print(f"diaries={counts['diaries']}")
    print(f"database={database}")
    print(f"jsonl_export={output}")
    simulation.store.close()


if __name__ == "__main__":
    main()
