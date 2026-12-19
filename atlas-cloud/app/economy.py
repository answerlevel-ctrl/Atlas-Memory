"""Deterministic, bounded monthly household cash-flow prototype."""
from __future__ import annotations

import random
from dataclasses import dataclass

ENGINE_VERSION = "0.6.0"
INVENTORY_TARGET_RATIO = 0.10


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


SECTOR_DEMAND_WEIGHTS = {
    "식품제조": 0.15, "유통": 0.18, "운송": 0.08, "의료": 0.12,
    "교육": 0.08, "건설": 0.08, "정보서비스": 0.10, "기계제조": 0.07,
    "외식": 0.09, "공공서비스": 0.05,
}


def allocate_market_revenue(total_demand: float, firms: list[dict]) -> dict[int, dict[str, float]]:
    """Allocate sector demand by competitive quality/price/productivity, respecting capacity.

    Firms compete only inside their sector. Unserved demand is not fabricated as sales.
    """
    if total_demand < 0:
        raise ValueError("total_demand must be nonnegative")
    if not firms:
        return {}
    weights = {str(row["sector"]): SECTOR_DEMAND_WEIGHTS.get(str(row["sector"]), 0.0) for row in firms}
    present = set(weights)
    total_weight = sum(SECTOR_DEMAND_WEIGHTS.get(sector, 0.0) for sector in present)
    if total_weight <= 0:
        weights = {sector: 1.0 for sector in present}
        total_weight = float(len(present))
    sector_demand = {
        sector: total_demand * (
            SECTOR_DEMAND_WEIGHTS.get(sector, 1.0) / total_weight
        )
        for sector in present
    }
    result = {}
    for sector in present:
        group = [row for row in firms if str(row["sector"]) == sector]
        remaining = sector_demand[sector]
        active = list(group)
        allocations = {int(row["id"]): 0.0 for row in group}
        while active and remaining > 0.005:
            scores = {}
            for row in active:
                productivity = float(row["productivity"])
                price = float(row["price"])
                quality = float(row["quality"])
                capacity = float(row["capacity"])
                if min(productivity, price, quality, capacity) <= 0:
                    raise ValueError("firm competitiveness and capacity must be positive")
                scores[int(row["id"])] = productivity * quality / price
            score_total = sum(scores.values())
            saturated = []
            distributed = 0.0
            for row in active:
                firm_id = int(row["id"])
                capacity_left = max(0.0, float(row["capacity"]) - allocations[firm_id])
                proposed = remaining * scores[firm_id] / score_total
                amount = min(capacity_left, proposed)
                allocations[firm_id] += amount
                distributed += amount
                if capacity_left <= proposed + 0.005:
                    saturated.append(firm_id)
            remaining = max(0.0, remaining - distributed)
            if distributed <= 0.005:
                break
            if not saturated:
                break
            active = [row for row in active if int(row["id"]) not in saturated]
        for row in group:
            firm_id = int(row["id"])
            capacity = float(row["capacity"])
            result[firm_id] = {
                "revenue": round(allocations[firm_id], 2),
                "market_share": round(
                    allocations[firm_id] / sector_demand[sector], 6
                ) if sector_demand[sector] else 0.0,
                "capacity_utilization": round(allocations[firm_id] / capacity, 6),
                "sector_demand": round(sector_demand[sector], 2),
            }
    return result


def allocate_supply_chain(links: list[dict], buyer_output: dict[int, float]) -> dict:
    """Allocate intermediate inputs against supplier capacity, proportionally and deterministically.

    Monetary values are used as a first prototype unit; physical quantities and multi-tier
    production recipes are intentionally deferred.
    """
    if any(value < 0 for value in buyer_output.values()):
        raise ValueError("buyer output values must be nonnegative")
    by_supplier = {}
    for link in links:
        ratio = float(link["input_cost_ratio"])
        capacity = float(link["monthly_supply_capacity"])
        if not 0 < ratio <= 1 or capacity < 0:
            raise ValueError("invalid supply link ratio or capacity")
        buyer_id = int(link["buyer_id"])
        supplier_id = int(link["supplier_id"])
        requested = round(float(buyer_output.get(buyer_id, 0.0)) * ratio, 2)
        by_supplier.setdefault(supplier_id, []).append((link, requested))

    deliveries = []
    buyer_input_cost = {}
    supplier_revenue = {}
    buyer_requested = {}
    buyer_delivered = {}
    for supplier_id, entries in sorted(by_supplier.items()):
        # A supplier's available capacity is shared across its buyers. Each link
        # has its own upper bound; total supplier output is the sum of link caps.
        remaining = sum(float(entry[0]["monthly_supply_capacity"]) for entry in entries)
        total_requested = sum(requested for _, requested in entries)
        for link, requested in entries:
            link_capacity = float(link["monthly_supply_capacity"])
            if total_requested <= 0:
                delivered = 0.0
            else:
                supplier_budget = min(total_requested, remaining)
                delivered = min(requested, link_capacity, supplier_budget * requested / total_requested)
            delivered = round(delivered, 2)
            buyer_id = int(link["buyer_id"])
            buyer_requested[buyer_id] = buyer_requested.get(buyer_id, 0.0) + requested
            buyer_delivered[buyer_id] = buyer_delivered.get(buyer_id, 0.0) + delivered
            buyer_input_cost[buyer_id] = buyer_input_cost.get(buyer_id, 0.0) + delivered
            supplier_revenue[supplier_id] = supplier_revenue.get(supplier_id, 0.0) + delivered
            deliveries.append({
                "link_id": int(link["id"]), "supplier_id": supplier_id,
                "buyer_id": buyer_id, "input_product": str(link["input_product"]),
                "requested_amount": requested, "delivered_amount": delivered,
                "unit_price": 1.0,
            })
    fill = {}
    for buyer_id, requested in buyer_requested.items():
        fill[buyer_id] = min(1.0, buyer_delivered.get(buyer_id, 0.0) / requested) if requested else 1.0
    return {
        "deliveries": deliveries, "buyer_input_cost": buyer_input_cost,
        "supplier_revenue": supplier_revenue, "buyer_fill_ratio": fill,
    }


@dataclass(frozen=True, slots=True)
class ProductionPlan:
    demand_value: float
    opening_finished_inventory: float
    production_value: float
    sales_value: float
    sales_from_inventory: float
    closing_finished_inventory: float
    material_consumed: float
    labor_capacity_value: float
    capacity_utilization: float
    unfilled_demand: float


def calculate_production_plan(
    demand_value: float,
    opening_finished_inventory: float,
    delivered_input_value: float,
    input_cost_ratio: float,
    monthly_capacity: float,
    payroll: float,
    productivity_index: float,
    *,
    labor_capacity_multiplier: float = 4.0,
    inventory_target_ratio: float = INVENTORY_TARGET_RATIO,
) -> ProductionPlan:
    """Plan monthly output in monetary-value units, constrained by labor, plant and inputs.

    The multiplier is an explicit prototype assumption, not a measured production function.
    Finished inventory is sold before new production; unsold output remains in inventory.
    """
    values = (
        demand_value, opening_finished_inventory, delivered_input_value,
        monthly_capacity, payroll, productivity_index, labor_capacity_multiplier,
    )
    if min(values) < 0 or not 0 <= input_cost_ratio <= 1 or not 0 <= inventory_target_ratio <= 1:
        raise ValueError("production inputs must be nonnegative and input ratio must be in [0, 1]")
    if productivity_index <= 0 or labor_capacity_multiplier <= 0:
        raise ValueError("productivity and labor multiplier must be positive")

    demand = round(demand_value, 2)
    opening_inventory = round(opening_finished_inventory, 2)
    inventory_sales = min(demand, opening_inventory)
    remaining_demand = max(0.0, demand - inventory_sales)
    labor_capacity = round(payroll * productivity_index * labor_capacity_multiplier, 2)
    material_capacity = (
        delivered_input_value / input_cost_ratio if input_cost_ratio > 0
        else float("inf")
    )
    production_target = remaining_demand * (1.0 + inventory_target_ratio)
    production = min(
        production_target, monthly_capacity, labor_capacity, material_capacity
    )
    production = round(max(0.0, production), 2)
    new_sales = min(remaining_demand, production)
    sales = round(inventory_sales + new_sales, 2)
    closing_inventory = round(max(0.0, opening_inventory + production - sales), 2)
    material_used = round(production * input_cost_ratio, 2)
    utilization = round(production / monthly_capacity, 6) if monthly_capacity > 0 else 0.0
    return ProductionPlan(
        demand_value=demand,
        opening_finished_inventory=opening_inventory,
        production_value=production,
        sales_value=sales,
        sales_from_inventory=round(inventory_sales, 2),
        closing_finished_inventory=closing_inventory,
        material_consumed=material_used,
        labor_capacity_value=labor_capacity,
        capacity_utilization=utilization,
        unfilled_demand=round(max(0.0, demand - sales), 2),
    )


def derive_business_narrative_events(
    *,
    business_name: str,
    sector: str,
    period: str,
    revenue: float,
    profit: float,
    loss_streak: int,
    debt_increase: float,
    layoffs: int,
    hires: int,
    supply_fill_ratio: float,
    production_shortfall: float,
    demand_value: float,
    capacity_utilization: float,
    closing_inventory: float,
    opening_inventory: float,
) -> list[dict[str, str | int]]:
    """Turn completed monthly ledger outcomes into deterministic narrative events.

    Events describe outcomes; they never change financial, employment, or production state.
    Thresholds are transparent prototype rules, not empirically calibrated probabilities.
    """
    values = (revenue, debt_increase, supply_fill_ratio, production_shortfall,
              demand_value, capacity_utilization, closing_inventory, opening_inventory)
    if min(values) < 0 or min(profit, ) != profit:
        raise ValueError("invalid narrative event inputs")
    events: list[dict[str, str | int]] = []

    def add(event_type: str, severity: int, title: str, narrative: str, basis: str) -> None:
        events.append({
            "event_type": event_type, "severity": max(1, min(5, severity)),
            "title": title, "narrative": narrative, "economic_basis": basis,
        })

    if layoffs:
        add("layoffs", 4, "구조조정과 일자리 상실",
            f"{business_name}은(는) 경영 압박 속에서 {layoffs}명의 인력을 내보냈다. 남은 직원들은 업무 재배치와 추가 감원 가능성을 걱정하고, 지역 가계의 소득에도 여파가 번진다.",
            f"당월 해고 {layoffs}명, 영업손익 {profit:.2f}")
    elif hires:
        add("hiring", 2, "새로운 채용",
            f"{business_name}은(는) 수요와 현금 여력이 뒷받침되자 인력을 충원했다. 새 직원의 합류는 생산 여력을 넓히지만 고정 인건비도 함께 늘린다.",
            f"당월 채용 {hires}명, 영업손익 {profit:.2f}")

    if loss_streak >= 2:
        add("repeated_loss", 4, "연속 적자와 생존 압박",
            f"{business_name}은(는) 적자가 {loss_streak}개월 이어지며 사업 축소나 자금 조달을 검토해야 하는 상황에 놓였다. 경영진의 선택은 직원과 거래처에도 영향을 미치기 시작한다.",
            f"연속 적자 {loss_streak}개월, 당월 손익 {profit:.2f}")
    elif profit < 0:
        add("monthly_loss", 2, "한 달의 적자",
            f"{business_name}은(는) 이번 달 비용을 매출로 감당하지 못했다. 경영진은 비용을 줄일지, 다음 달 회복을 믿고 버틸지 판단해야 한다.",
            f"매출 {revenue:.2f}, 손익 {profit:.2f}")

    if debt_increase > 0:
        add("debt_pressure", 3, "차입 의존도 상승",
            f"{business_name}은(는) 현금 부족분을 차입으로 메웠다. 당장의 영업은 이어갈 수 있지만 이자와 상환 부담이 이후 투자 여력을 잠식할 수 있다.",
            f"당월 부채 증가 {debt_increase:.2f}")

    if supply_fill_ratio < 0.75:
        add("input_shortage", 3, "핵심 원재료 조달 차질",
            f"{business_name}은(는) 필요한 중간재를 제때 확보하지 못해 생산계획을 다시 짜야 했다. 구매 담당자는 대체 공급처를 찾고, 기존 거래처와 납기 조건을 협상한다.",
            f"공급 충족률 {supply_fill_ratio:.3f}")

    if demand_value > 0 and production_shortfall / demand_value >= 0.10:
        add("production_shortfall", 3, "수요를 따라가지 못한 생산",
            f"{business_name}은(는) 주문을 모두 처리하지 못했다. 고객 이탈 위험이 커지는 가운데 설비·인력·원재료 중 무엇이 병목인지 내부 논쟁이 시작된다.",
            f"미충족 수요 {production_shortfall:.2f}, 예상 수요 {demand_value:.2f}")

    if demand_value > 0 and capacity_utilization >= 0.95 and profit > 0:
        add("capacity_strain", 2, "생산설비가 한계에 접근",
            f"{business_name}의 생산설비 가동률이 한계에 가까워졌다. 신규 설비에 투자하면 성장 기회를 잡을 수 있지만 자금 조달과 수요 지속성을 확인해야 한다.",
            f"설비 가동률 {capacity_utilization:.3f}")

    if demand_value > 0 and closing_inventory > max(demand_value * 0.30, opening_inventory * 1.5):
        add("inventory_buildup", 2, "팔리지 않은 재고의 누적",
            f"{business_name}의 창고에 판매 속도를 웃도는 완제품이 쌓였다. 할인 판매로 현금을 회수할지, 수요 회복을 기다릴지 의견이 갈린다.",
            f"기말 재고 {closing_inventory:.2f}, 당월 수요 {demand_value:.2f}")

    if not events and profit >= 0:
        add("steady_operation", 1, "큰 변동 없이 이어진 한 달",
            f"{business_name}은(는) 이번 달 주요 운영을 유지했다. 눈에 띄는 도약은 없지만 거래처와 직원에게 약속한 일정을 지켜 다음 달을 준비한다.",
            f"매출 {revenue:.2f}, 손익 {profit:.2f}")

    return events
