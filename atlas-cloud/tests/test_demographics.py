import random

from app.demographics import AGE_SEX_COUNTS, sample_population


def test_population_sample_uses_official_age_sex_weights_and_is_reproducible():
    first = sample_population(300, random.Random(12345))
    second = sample_population(300, random.Random(12345))
    assert first == second
    assert len(first) == 300
    assert all(0 <= age <= 120 and sex in {"남성", "여성"} for age, sex in first)

    total_male = sum(row[2] for row in AGE_SEX_COUNTS)
    total_female = sum(row[3] for row in AGE_SEX_COUNTS)
    expected_male = 300 * total_male / (total_male + total_female)
    actual_male = sum(sex == "남성" for _, sex in first)
    assert abs(actual_male - expected_male) <= 1

    for low, high, male, female in AGE_SEX_COUNTS:
        actual = [row for row in first if low <= row[0] <= high]
        expected = 300 * (male + female) / sum(
            m + f for _, _, m, f in AGE_SEX_COUNTS
        )
        assert abs(len(actual) - expected) <= 1
        actual_band_male = sum(sex == "남성" for _, sex in actual)
        expected_band_male = 300 * male / sum(
            m + f for _, _, m, f in AGE_SEX_COUNTS
        )
        assert abs(actual_band_male - expected_band_male) <= 1
