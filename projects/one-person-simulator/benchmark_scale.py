"""One-day scale benchmark for the social simulation engine.

The population is expanded by cloning the ten explicitly synthetic starter profiles.
This measures engine throughput and memory, not demographic realism.
"""
from __future__ import annotations

import copy
import gc
import time
import tracemalloc
from datetime import date

from atlas_sim.social import SocialSimulation, make_ten_citizens


def make_population(size: int):
    if size < 10 or size % 10:
        raise ValueError("benchmark size must be a multiple of ten and at least ten")
    base_citizens, base_households = make_ten_citizens()
    citizens = []
    households = []
    groups = size // len(base_citizens)

    for group in range(groups):
        citizen_ids = {
            person.citizen_id: f"p{group:04d}-{person.citizen_id}"
            for person in base_citizens
        }
        household_ids = {
            household.household_id: f"h{group:04d}-{household.household_id}"
            for household in base_households
        }
        for source in base_households:
            household = copy.deepcopy(source)
            household.household_id = household_ids[source.household_id]
            household.members = [citizen_ids[member_id] for member_id in source.members]
            household.contribution_weights = {
                citizen_ids[cid]: weight
                for cid, weight in source.contribution_weights.items()
            }
            households.append(household)
        for source in base_citizens:
            person = copy.deepcopy(source)
            person.citizen_id = citizen_ids[source.citizen_id]
            person.household_id = household_ids[source.household_id]
            person.relationships = [citizen_ids[cid] for cid in source.relationships]
            citizens.append(person)
    return citizens, households


def run_case(size: int) -> None:
    gc.collect()
    tracemalloc.start()
    build_started = time.perf_counter()
    citizens, households = make_population(size)
    simulation = SocialSimulation(citizens, households, seed=23)
    build_seconds = time.perf_counter() - build_started

    day_started = time.perf_counter()
    simulation.advance_day(date(2026, 12, 28))
    day_seconds = time.perf_counter() - day_started
    simulation.assert_invariants(deep=True)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(
        f"population={size} households={len(households)} "
        f"build_seconds={build_seconds:.4f} day_seconds={day_seconds:.4f} "
        f"peak_mib={peak_bytes / (1024 * 1024):.2f} "
        f"events={len(simulation.events)} ledger_lines={len(simulation.ledger)}"
    )


def main() -> None:
    for size in (10, 100, 1_000, 10_000):
        run_case(size)


if __name__ == "__main__":
    main()
