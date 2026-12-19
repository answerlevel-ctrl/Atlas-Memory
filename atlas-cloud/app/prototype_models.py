"""Prototype-only social and economic records.

These tables are additive: the original citizen table remains backward compatible.
"""
from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Household(Base):
    __tablename__ = "households"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    city: Mapped[str] = mapped_column(String(80), nullable=False, default="가상도시")
    household_type: Mapped[str] = mapped_column(String(32), nullable=False)
    monthly_income: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    assets: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    debt: Mapped[float] = mapped_column(Float, nullable=False, default=0)


class Business(Base):
    __tablename__ = "businesses"
    __table_args__ = (CheckConstraint(
        "monthly_revenue >= 0 AND operating_cost >= 0 "
        "AND inventory_value >= 0 AND raw_material_inventory_value >= 0",
        name="ck_business_finance_nonnegative",
    ),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    sector: Mapped[str] = mapped_column(String(80), nullable=False)
    monthly_revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    operating_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    cash_assets: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    debt: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    loss_streak: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    productivity_index: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    price_index: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    quality_index: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    monthly_capacity: Mapped[float] = mapped_column(Float, nullable=False, default=10_000_000.0)
    market_share: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    product_name: Mapped[str] = mapped_column(String(100), nullable=False, default="기본상품")
    product_category: Mapped[str] = mapped_column(String(80), nullable=False, default="일반재화")
    inventory_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    raw_material_inventory_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class BusinessSupplyLink(Base):
    __tablename__ = "business_supply_links"
    __table_args__ = (
        UniqueConstraint("supplier_id", "buyer_id", "input_product", name="uq_supply_link_product"),
        CheckConstraint("supplier_id != buyer_id", name="ck_supply_not_self"),
        CheckConstraint("input_cost_ratio > 0 AND input_cost_ratio <= 1", name="ck_supply_cost_ratio"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    input_product: Mapped[str] = mapped_column(String(100), nullable=False)
    input_cost_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=0.2)
    monthly_supply_capacity: Mapped[float] = mapped_column(Float, nullable=False, default=2_000_000.0)


class CitizenProfile(Base):
    __tablename__ = "citizen_profiles"
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), primary_key=True)
    household_id: Mapped[int] = mapped_column(ForeignKey("households.id"), nullable=False, index=True)
    employer_id: Mapped[int | None] = mapped_column(ForeignKey("businesses.id"), nullable=True, index=True)
    personality: Mapped[str] = mapped_column(String(120), nullable=False)
    life_goal: Mapped[str] = mapped_column(String(160), nullable=False)
    health_status: Mapped[str] = mapped_column(String(32), nullable=False)
    migration_status: Mapped[str] = mapped_column(String(32), nullable=False, default="정착")
    social_role: Mapped[str] = mapped_column(String(40), nullable=False, default="주민")
    legal_status: Mapped[str] = mapped_column(String(24), nullable=False, default="정상")


class EconomicRun(Base):
    __tablename__ = "economic_runs"
    __table_args__ = (UniqueConstraint("world_id", "period", name="uq_economic_run_world_period"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    world_id: Mapped[str] = mapped_column(String(40), nullable=False, default="prototype-300")
    data_scope: Mapped[str] = mapped_column(String(24), nullable=False, default="virtual_sim")
    period: Mapped[str] = mapped_column(String(7), nullable=False, index=True)
    seed: Mapped[int] = mapped_column(Integer, nullable=False)
    engine_version: Mapped[str] = mapped_column(String(16), nullable=False, default="0.1.0")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="completed")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class CitizenMonthlyLedger(Base):
    __tablename__ = "citizen_monthly_ledgers"
    __table_args__ = (
        UniqueConstraint("run_id", "citizen_id", name="uq_citizen_ledger_run_citizen"),
        CheckConstraint("income >= 0 AND consumption >= 0 AND tax >= 0 AND transfers >= 0", name="ck_ledger_flows_nonnegative"),
        CheckConstraint("closing_assets >= 0 AND closing_debt >= 0", name="ck_ledger_balances_nonnegative"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("economic_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    employer_id: Mapped[int | None] = mapped_column(ForeignKey("businesses.id"), nullable=True, index=True)
    occupation: Mapped[str] = mapped_column(String(80), nullable=False, default="미상")
    income: Mapped[float] = mapped_column(Float, nullable=False)
    consumption: Mapped[float] = mapped_column(Float, nullable=False)
    tax: Mapped[float] = mapped_column(Float, nullable=False)
    transfers: Mapped[float] = mapped_column(Float, nullable=False)
    opening_assets: Mapped[float] = mapped_column(Float, nullable=False)
    closing_assets: Mapped[float] = mapped_column(Float, nullable=False)
    opening_debt: Mapped[float] = mapped_column(Float, nullable=False)
    closing_debt: Mapped[float] = mapped_column(Float, nullable=False)
    net_worth_change: Mapped[float] = mapped_column(Float, nullable=False)



class CitizenTie(Base):
    __tablename__ = "citizen_ties"
    __table_args__ = (
        UniqueConstraint("citizen_a_id", "citizen_b_id", name="uq_citizen_tie_pair"),
        CheckConstraint("citizen_a_id < citizen_b_id", name="ck_citizen_tie_order"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    citizen_a_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    citizen_b_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    relationship_type: Mapped[str] = mapped_column(String(32), nullable=False)
    strength: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)



class BusinessMonthlyLedger(Base):
    __tablename__ = "business_monthly_ledgers"
    __table_args__ = (
        UniqueConstraint("run_id", "business_id", name="uq_business_ledger_run_business"),
        CheckConstraint(
            "revenue >= 0 AND payroll >= 0 AND operating_cost >= 0 "
            "AND closing_cash >= 0 AND closing_debt >= 0 "
            "AND market_share >= 0 AND capacity_utilization >= 0 "
            "AND input_cost >= 0 AND production_value >= 0 "
            "AND sales_from_inventory >= 0 AND closing_inventory_value >= 0 "
            "AND labor_capacity_value >= 0 AND production_shortfall >= 0",
            name="ck_business_ledger_nonnegative",
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("economic_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    revenue: Mapped[float] = mapped_column(Float, nullable=False)
    payroll: Mapped[float] = mapped_column(Float, nullable=False)
    operating_cost: Mapped[float] = mapped_column(Float, nullable=False)
    profit: Mapped[float] = mapped_column(Float, nullable=False)
    opening_cash: Mapped[float] = mapped_column(Float, nullable=False)
    closing_cash: Mapped[float] = mapped_column(Float, nullable=False)
    opening_debt: Mapped[float] = mapped_column(Float, nullable=False)
    closing_debt: Mapped[float] = mapped_column(Float, nullable=False)
    headcount: Mapped[int] = mapped_column(Integer, nullable=False)
    layoffs: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    hires: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    market_share: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    capacity_utilization: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    input_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    supply_fill_ratio: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    production_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    sales_from_inventory: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    closing_inventory_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    closing_raw_material_inventory_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    labor_capacity_value: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    production_shortfall: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class BusinessSupplyLedger(Base):
    __tablename__ = "business_supply_ledgers"
    __table_args__ = (
        UniqueConstraint("run_id", "supply_link_id", name="uq_supply_ledger_run_link"),
        CheckConstraint("requested_amount >= 0 AND delivered_amount >= 0 AND unit_price >= 0", name="ck_supply_ledger_nonnegative"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("economic_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    supply_link_id: Mapped[int] = mapped_column(ForeignKey("business_supply_links.id", ondelete="CASCADE"), nullable=False, index=True)
    supplier_id: Mapped[int] = mapped_column(ForeignKey("businesses.id"), nullable=False, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("businesses.id"), nullable=False, index=True)
    input_product: Mapped[str] = mapped_column(String(100), nullable=False)
    requested_amount: Mapped[float] = mapped_column(Float, nullable=False)
    delivered_amount: Mapped[float] = mapped_column(Float, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)


class BusinessStory(Base):
    """Fictional, persistent company history and current narrative state."""
    __tablename__ = "business_stories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    founded_year: Mapped[int] = mapped_column(Integer, nullable=False)
    founder_name: Mapped[str] = mapped_column(String(80), nullable=False)
    founder_background: Mapped[str] = mapped_column(String(240), nullable=False)
    founding_reason: Mapped[str] = mapped_column(String(500), nullable=False)
    defining_event: Mapped[str] = mapped_column(String(500), nullable=False)
    current_conflict: Mapped[str] = mapped_column(String(500), nullable=False)
    strategic_goal: Mapped[str] = mapped_column(String(300), nullable=False)
    workplace_culture: Mapped[str] = mapped_column(String(240), nullable=False)
    narrative_status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")


class BusinessNarrativeEvent(Base):
    """An immutable story event caused by a recorded virtual-economy outcome."""
    __tablename__ = "business_narrative_events"
    __table_args__ = (
        UniqueConstraint("business_id", "period", "event_type", name="uq_business_story_event_period"),
        CheckConstraint("severity >= 1 AND severity <= 5", name="ck_business_story_event_severity"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    business_id: Mapped[int] = mapped_column(ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("economic_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    period: Mapped[str] = mapped_column(String(7), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    narrative: Mapped[str] = mapped_column(String(1200), nullable=False)
    economic_basis: Mapped[str] = mapped_column(String(500), nullable=False)


class CitizenLifeEvent(Base):
    """Immutable, economy-derived citizen event; it never feeds back into the economy."""
    __tablename__ = "citizen_life_events"
    __table_args__ = (
        UniqueConstraint("citizen_id", "run_id", "event_type", name="uq_citizen_event_run_type"),
        CheckConstraint("severity >= 1 AND severity <= 5", name="ck_citizen_event_severity"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("economic_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    period: Mapped[str] = mapped_column(String(7), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(48), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    narrative: Mapped[str] = mapped_column(String(1200), nullable=False)
    economic_basis: Mapped[str] = mapped_column(String(500), nullable=False)
