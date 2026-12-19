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
