"""Deterministic, bounded monthly household cash-flow prototype."""
from __future__ import annotations

import random
from dataclasses import dataclass

ENGINE_VERSION = "0.2.0"


@dataclass(frozen=True, slots=True)
class CitizenFlow:
    citizen_id: int
    income: float
    consumption: float
    tax: float
    transfers: float
    opening_assets: float
    closing_assets: float
    opening_debt: float
    closing_debt: float
    net_worth_change: float


def calculate_citizen_flow(
    citizen_id: int,
    income: float,
    opening_assets: float,
    opening_debt: float,
    *,
    seed: int,
) -> CitizenFlow:
    """Calculate one citizen's monthly balance without mutating source records."""
    if min(income, opening_assets, opening_debt) < 0:
        raise ValueError("income and opening balances must be nonnegative")
    rng = random.Random(seed + citizen_id * 7919)
    propensity = 0.72 if income >= 2_000_000 else 0.82
    propensity += rng.uniform(-0.06, 0.06)
    consumption = round(max(250_000.0, income * max(0.45, min(0.98, propensity))), 2)
    tax = round(income * 0.08, 2)
    transfers = 0.0
    net_cash = round(income + transfers - consumption - tax, 2)

    closing_assets = opening_assets
    closing_debt = opening_debt
    if net_cash >= 0:
        closing_assets = round(opening_assets + net_cash, 2)
    else:
        shortfall = -net_cash
        asset_draw = min(opening_assets, shortfall)
        closing_assets = round(opening_assets - asset_draw, 2)
        closing_debt = round(opening_debt + shortfall - asset_draw, 2)

    net_worth_change = round(
        (closing_assets - closing_debt) - (opening_assets - opening_debt), 2
    )
    expected_change = round(income + transfers - consumption - tax, 2)
    if abs(net_worth_change - expected_change) > 0.02:
        raise ArithmeticError("citizen balance identity violated")

    return CitizenFlow(
        citizen_id=citizen_id, income=round(income, 2),
        consumption=consumption, tax=tax, transfers=transfers,
        opening_assets=round(opening_assets, 2), closing_assets=closing_assets,
        opening_debt=round(opening_debt, 2), closing_debt=closing_debt,
        net_worth_change=net_worth_change,
    )


@dataclass(frozen=True, slots=True)
class BusinessFlow:
    business_id: int
    revenue: float
    payroll: float
    operating_cost: float
    profit: float
    opening_cash: float
    closing_cash: float
    opening_debt: float
    closing_debt: float
    loss_streak: int
    layoffs: int
    hires: int
    headcount: int


def calculate_business_flow(
    business_id: int,
    revenue: float,
    payroll: float,
    operating_cost: float,
    opening_cash: float,
    opening_debt: float,
    loss_streak: int,
    headcount: int,
) -> BusinessFlow:
    """Calculate one firm's monthly result; payroll and non-payroll costs are separate."""
    values = (revenue, payroll, operating_cost, opening_cash, opening_debt)
    if min(values) < 0 or min(loss_streak, headcount) < 0:
        raise ValueError("business inputs must be nonnegative")
    revenue, payroll, operating_cost = (round(x, 2) for x in values[:3])
    profit = round(revenue - payroll - operating_cost, 2)
    cash_after = round(opening_cash + profit, 2)
    debt = round(opening_debt, 2)
    if cash_after < 0:
        debt = round(debt - cash_after, 2)
        cash_after = 0.0
    next_streak = 0 if profit >= 0 else loss_streak + 1
    layoffs = 0
    hires = 0
    if headcount and profit < 0 and (
        debt > max(revenue, 1.0) * 1.5 or
        (next_streak >= 2 and cash_after < payroll * 0.5)
    ):
        layoffs = max(1, (headcount + 3) // 4)
    elif profit > 0 and cash_after > max(payroll, 1.0) * 2:
        hires = 1
    return BusinessFlow(
        business_id=business_id, revenue=revenue, payroll=payroll,
        operating_cost=operating_cost, profit=profit,
        opening_cash=round(opening_cash, 2), closing_cash=cash_after,
        opening_debt=round(opening_debt, 2), closing_debt=debt,
        loss_streak=next_streak, layoffs=layoffs, hires=hires,
        headcount=headcount,
    )
