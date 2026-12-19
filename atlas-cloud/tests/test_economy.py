import pytest

from app.economy import calculate_citizen_flow


def test_monthly_cashflow_identity_and_determinism():
    first = calculate_citizen_flow(7, 3_000_000, 1_000_000, 200_000, seed=42)
    second = calculate_citizen_flow(7, 3_000_000, 1_000_000, 200_000, seed=42)
    assert first == second
    assert first.closing_assets - first.closing_debt == pytest.approx(
        first.opening_assets - first.opening_debt + first.net_worth_change
    )
    assert first.closing_assets >= 0
    assert first.closing_debt >= 0


def test_low_income_household_uses_assets_then_debt():
    flow = calculate_citizen_flow(1, 0, 100, 0, seed=1)
    assert flow.closing_assets == 0
    assert flow.closing_debt > 0
    assert flow.net_worth_change == pytest.approx(-flow.consumption - flow.tax)


def test_negative_inputs_rejected():
    with pytest.raises(ValueError):
        calculate_citizen_flow(1, -1, 0, 0, seed=1)
