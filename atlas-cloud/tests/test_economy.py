import pytest

from app.economy import derive_business_narrative_events, allocate_market_revenue, allocate_supply_chain, calculate_business_flow, calculate_citizen_flow, calculate_production_plan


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


def test_market_rewards_productivity_quality_and_competitive_price():
    firms = [
        {"id": 1, "sector": "유통", "productivity": 1.0, "price": 1.0, "quality": 1.0, "capacity": 1_000_000},
        {"id": 2, "sector": "유통", "productivity": 1.4, "price": 0.8, "quality": 1.3, "capacity": 1_000_000},
    ]
    result = allocate_market_revenue(1_000_000, firms)
    assert result[2]["revenue"] > result[1]["revenue"]
    assert sum(row["revenue"] for row in result.values()) == pytest.approx(1_000_000)


def test_market_respects_capacity_and_does_not_invent_sales():
    firms = [
        {"id": 1, "sector": "식품제조", "productivity": 1.0, "price": 1.0, "quality": 1.0, "capacity": 100_000},
        {"id": 2, "sector": "식품제조", "productivity": 1.0, "price": 1.0, "quality": 1.0, "capacity": 200_000},
    ]
    result = allocate_market_revenue(1_000_000, firms)
    assert result[1]["revenue"] <= 100_000
    assert result[2]["revenue"] <= 200_000
    assert sum(row["revenue"] for row in result.values()) == pytest.approx(300_000)


def test_market_sectors_do_not_compete_for_each_others_demand():
    firms = [
        {"id": 1, "sector": "의료", "productivity": 1.0, "price": 1.0, "quality": 1.0, "capacity": 2_000_000},
        {"id": 2, "sector": "외식", "productivity": 1.0, "price": 1.0, "quality": 1.0, "capacity": 2_000_000},
    ]
    result = allocate_market_revenue(1_000_000, firms)
    assert result[1]["sector_demand"] != result[2]["sector_demand"]
    assert result[1]["market_share"] == pytest.approx(1.0)
    assert result[2]["market_share"] == pytest.approx(1.0)


def test_supply_chain_delivers_inputs_and_records_supplier_revenue():
    links = [
        {"id": 1, "supplier_id": 10, "buyer_id": 20, "input_product": "강판",
         "input_cost_ratio": 0.2, "monthly_supply_capacity": 500},
        {"id": 2, "supplier_id": 10, "buyer_id": 30, "input_product": "강판",
         "input_cost_ratio": 0.2, "monthly_supply_capacity": 500},
    ]
    result = allocate_supply_chain(links, {20: 2_000, 30: 2_000})
    assert sum(x["delivered_amount"] for x in result["deliveries"]) == pytest.approx(800)
    assert result["supplier_revenue"][10] == pytest.approx(800)
    assert result["buyer_fill_ratio"][20] == pytest.approx(1.0)
    assert result["buyer_fill_ratio"][30] == pytest.approx(1.0)


def test_supplier_shortage_is_shared_proportionally_and_limits_buyer_output():
    links = [
        {"id": 1, "supplier_id": 10, "buyer_id": 20, "input_product": "반도체",
         "input_cost_ratio": 0.5, "monthly_supply_capacity": 250},
        {"id": 2, "supplier_id": 10, "buyer_id": 30, "input_product": "반도체",
         "input_cost_ratio": 0.5, "monthly_supply_capacity": 250},
    ]
    result = allocate_supply_chain(links, {20: 1_000, 30: 1_000})
    assert result["deliveries"][0]["delivered_amount"] == pytest.approx(250)
    assert result["deliveries"][1]["delivered_amount"] == pytest.approx(250)
    assert result["buyer_fill_ratio"][20] == pytest.approx(0.5)
    assert result["buyer_fill_ratio"][30] == pytest.approx(0.5)


def test_supply_chain_rejects_invalid_input_ratio_and_negative_output():
    with pytest.raises(ValueError):
        allocate_supply_chain(
            [{"id": 1, "supplier_id": 2, "buyer_id": 3, "input_product": "부품",
              "input_cost_ratio": 1.5, "monthly_supply_capacity": 100}],
            {3: 100},
        )
    with pytest.raises(ValueError):
        allocate_supply_chain([], {3: -1})


def test_production_uses_finished_inventory_before_new_output():
    plan = calculate_production_plan(
        demand_value=1_000, opening_finished_inventory=400,
        delivered_input_value=120, input_cost_ratio=0.2,
        monthly_capacity=2_000, payroll=500, productivity_index=1.0,
    )
    assert plan.sales_from_inventory == pytest.approx(400)
    assert plan.production_value == pytest.approx(600)
    assert plan.sales_value == pytest.approx(1_000)
    assert plan.closing_finished_inventory == pytest.approx(0)
    assert plan.material_consumed == pytest.approx(120)
    assert plan.unfilled_demand == pytest.approx(0)


def test_production_is_limited_by_material_labor_and_factory_capacity():
    material_limited = calculate_production_plan(
        1_000, 0, 50, 0.2, 2_000, 10_000, 1.0,
    )
    assert material_limited.production_value == pytest.approx(250)
    assert material_limited.unfilled_demand == pytest.approx(750)

    labor_limited = calculate_production_plan(
        1_000, 0, 500, 0.2, 2_000, 100, 1.0,
    )
    assert labor_limited.production_value == pytest.approx(400)

    factory_limited = calculate_production_plan(
        1_000, 0, 500, 0.2, 300, 10_000, 1.0,
    )
    assert factory_limited.production_value == pytest.approx(300)


def test_production_carries_unsold_finished_goods_and_raw_inputs():
    plan = calculate_production_plan(
        demand_value=100, opening_finished_inventory=0,
        delivered_input_value=200, input_cost_ratio=0.2,
        monthly_capacity=1_000, payroll=1_000, productivity_index=1.0,
    )
    assert plan.production_value == pytest.approx(110)
    assert plan.closing_finished_inventory == pytest.approx(10)
    assert plan.material_consumed == pytest.approx(22)
    assert 200 - plan.material_consumed == pytest.approx(178)


def test_production_rejects_invalid_values():
    with pytest.raises(ValueError):
        calculate_production_plan(-1, 0, 0, 0.2, 100, 100, 1.0)
    with pytest.raises(ValueError):
        calculate_production_plan(100, 0, 0, 1.2, 100, 100, 1.0)


def test_business_narrative_events_follow_economic_outcomes():
    events = derive_business_narrative_events(
        business_name="새벽곡간", sector="식품제조", period="2027-03",
        revenue=100, profit=-50, loss_streak=2, debt_increase=50,
        layoffs=2, hires=0, supply_fill_ratio=0.5,
        production_shortfall=30, demand_value=100,
        capacity_utilization=0.4, closing_inventory=0, opening_inventory=0,
    )
    types = {event["event_type"] for event in events}
    assert {"layoffs", "repeated_loss", "debt_pressure", "input_shortage", "production_shortfall"} <= types
    assert all(event["severity"] in range(1, 6) for event in events)
    assert all("새벽곡간" in event["narrative"] for event in events)
