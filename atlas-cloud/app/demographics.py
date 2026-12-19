"""Official Korean population-demographic weights for the Atlas synthetic seed.

Source: Statistics Korea/KOSIS, Population Pyramid 2025, "장래인구추계".
The table publishes 2025 national population by sex and 10-year age band.
These are population-projection estimates, not a live resident-registration feed.
Counts are used as relative sampling weights; age within each 10-year band is
sampled uniformly because this source table is grouped by decade.
"""
from __future__ import annotations

import random

SOURCE_NAME = "국가데이터처 KOSIS 인구피라미드 2025 (장래인구추계)"
SOURCE_URL = "https://kosis.kr/visual/populationKorea/PopulationPyramidDetail.do?year=2025"
REFERENCE_YEAR = 2025
DATA_BASIS = "national_population_projection"
AGE_SEX_COUNTS = (
    # lower age, upper age inclusive, male, female
    (0, 9, 1_530_004, 1_456_795),
    (10, 19, 2_332_756, 2_205_918),
    (20, 29, 3_232_119, 2_904_645),
    (30, 39, 3_714_400, 3_261_168),
    (40, 49, 3_955_007, 3_762_009),
    (50, 59, 4_350_475, 4_309_895),
    (60, 69, 3_849_533, 3_994_538),
    (70, 79, 2_002_671, 2_344_948),
    (80, 89, 787_563, 1_329_745),
    (90, 99, 82_273, 270_473),
    (100, 100, 1_102, 6_527),
)


def _largest_remainder_quotas(weights: list[int], total: int) -> list[int]:
    weight_sum = sum(weights)
    exact = [total * weight / weight_sum for weight in weights]
    quotas = [int(value) for value in exact]
    remainder = total - sum(quotas)
    order = sorted(range(len(weights)), key=lambda i: (exact[i] - quotas[i], weights[i]), reverse=True)
    for index in order[:remainder]:
        quotas[index] += 1
    return quotas


def sample_population(count: int, rng: random.Random) -> list[tuple[int, str]]:
    """Return a reproducible, proportionally stratified age/sex sample."""
    cells = []
    weights = []
    for low, high, male, female in AGE_SEX_COUNTS:
        cells.extend(((low, high, "남성"), (low, high, "여성")))
        weights.extend((male, female))
    quotas = _largest_remainder_quotas(weights, count)
    people: list[tuple[int, str]] = []
    for (low, high, sex), quota in zip(cells, quotas):
        people.extend((rng.randint(low, high), sex) for _ in range(quota))
    rng.shuffle(people)
    return people
