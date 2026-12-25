"""Seven-day persistent-history benchmark at increasing population sizes."""
from __future__ import annotations

import gc
import os
import tempfile
import time
import tracemalloc
from datetime import date
from pathlib import Path

from atlas_sim.social import SocialSimulation
from benchmark_scale import make_population


def run_case(size: int, days: int = 7) -> None:
    gc.collect()
    with tempfile.TemporaryDirectory() as directory:
        database = Path(directory) / "simulation.sqlite3"
        tracemalloc.start()
        started = time.perf_counter()
        citizens, households = make_population(size)
        simulation = SocialSimulation(
            citizens, households, seed=23, storage_path=database
        )
        build_seconds = time.perf_counter() - started

        run_started = time.perf_counter()
        simulation.run(date(2026, 12, 1), days)
        run_seconds = time.perf_counter() - run_started
        simulation.assert_invariants(deep=True)
        counts = simulation.store.counts()
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        simulation.store.close()
        database_bytes = os.path.getsize(database)

        maximum_diaries = size * days
        if not 0 < counts["diaries"] <= maximum_diaries:
            raise AssertionError(
                f"expected diary rows in range 1..{maximum_diaries}, got {counts['diaries']}"
            )
        if simulation.events or simulation.ledger:
            raise AssertionError("persistent mode retained completed history in RAM")

        print(
            f"persistent_population={size} days={days} "
            f"build_seconds={build_seconds:.4f} run_seconds={run_seconds:.4f} "
            f"peak_mib={peak_bytes / (1024 * 1024):.2f} "
            f"db_mib={database_bytes / (1024 * 1024):.2f} "
            f"events={counts['events']} ledger_lines={counts['ledger']} "
            f"diaries={counts['diaries']}"
        )


def main() -> None:
    for size in (10, 100, 1_000, 10_000):
        run_case(size)


if __name__ == "__main__":
    main()
