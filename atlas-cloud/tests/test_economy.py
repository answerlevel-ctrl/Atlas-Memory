import pytest

from app.economy import calculate_business_flow, calculate_citizen_flow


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



def test_business_loss_finances_gap_and_triggers_layoffs():
    flow = calculate_business_flow(
        business_id=4, revenue=100, payroll=500, operating_cost=100,
        opening_cash=0, opening_debt=2_000, loss_streak=1, headcount=4,
    )
    assert flow.profit == -500
    assert flow.closing_cash == 0
    assert flow.closing_debt == 2500
    assert flow.loss_streak == 2
    assert flow.layoffs == 1
    assert flow.hires == 0


def test_profitable_business_can_expand_headcount():
    flow = calculate_business_flow(
        business_id=2, revenue=5_000, payroll=1_000, operating_cost=500,
        opening_cash=2_000, opening_debt=0, loss_streak=3, headcount=2,
    )
    assert flow.profit == 3_500
    assert flow.closing_cash == 5_500
    assert flow.loss_streak == 0
    assert flow.hires == 1
    assert flow.layoffs == 0


def test_business_negative_inputs_rejected():
    with pytest.raises(ValueError):
        calculate_business_flow(1, -1, 0, 0, 0, 0, 0, 0)
