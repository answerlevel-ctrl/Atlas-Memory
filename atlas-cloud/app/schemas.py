from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CitizenPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str | None = Field(default=None, min_length=1, max_length=80)
    sex: str | None = Field(default=None, min_length=1, max_length=16)
    age: int | None = Field(default=None, ge=0, le=120)
    occupation: str | None = Field(default=None, min_length=1, max_length=80)
    monthly_income: float | None = Field(default=None, ge=0)
    assets: float | None = Field(default=None, ge=0)
    debt: float | None = Field(default=None, ge=0)
    city: str | None = Field(default=None, min_length=1, max_length=80)
    scientist_field: str | None = Field(default=None, min_length=1, max_length=80)
    research_participation: bool | None = None


class CitizenOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    sex: str
    age: int
    occupation: str
    monthly_income: float
    assets: float
    debt: float
    city: str
    scientist_field: str
    research_participation: bool
    data_origin: str
    updated_at: datetime


class CitizenPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[CitizenOut]


class SummaryOut(BaseModel):
    citizens: int
    average_age: float | None
    total_monthly_income: float
    total_assets: float
    total_debt: float


class EconomyRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    period: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    seed: int = Field(default=20261220, ge=0, le=2147483647)
    world_id: str = Field(default="prototype-300", min_length=1, max_length=40)


class EconomyRunOut(BaseModel):
    run_id: int
    world_id: str
    data_scope: str
    period: str
    engine_version: str
    citizens_processed: int
    total_income: float
    total_consumption: float
    total_tax: float
    total_assets: float
    total_debt: float
    business_count: int
    total_business_revenue: float
    total_business_cost: float
    total_business_payroll: float = 0
    total_business_profit: float = 0
    layoffs: int = 0
    hires: int = 0
    unserved_market_demand: float = 0
    market_concentration_hhi: float = 0
    intermediate_goods_trade: float = 0
    supply_chain_fill_ratio: float = 1
    supply_links_processed: int = 0
    total_production_value: float = 0
    total_production_shortfall: float = 0


class PrototypeCitizenProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    citizen_id: int
    household_id: int
    employer_id: int | None
    personality: str
    life_goal: str
    health_status: str
    migration_status: str
    social_role: str
    legal_status: str


class PrototypeOverviewOut(BaseModel):
    world_id: str
    data_scope: str
    citizens: int
    households: int
    businesses: int
    citizen_profiles: int
    social_ties: int
    completed_economic_runs: int
    occupations: list[dict[str, object]]
    household_types: list[dict[str, object]]



class BusinessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    sector: str
    monthly_revenue: float
    operating_cost: float
    cash_assets: float
    debt: float
    is_active: bool
    loss_streak: int
    productivity_index: float
    price_index: float
    quality_index: float
    monthly_capacity: float
    market_share: float
    product_name: str
    product_category: str
    inventory_value: float
    raw_material_inventory_value: float


class BusinessPage(BaseModel):
    total: int
    items: list[BusinessOut]


class BusinessLedgerOut(BaseModel):
    period: str
    revenue: float
    payroll: float
    operating_cost: float
    profit: float
    opening_cash: float
    closing_cash: float
    opening_debt: float
    closing_debt: float
    headcount: int
    layoffs: int
    hires: int
