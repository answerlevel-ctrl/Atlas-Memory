from datetime import datetime, timezone

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Citizen(Base):
    __tablename__ = "citizens"
    __table_args__ = (
        CheckConstraint("age >= 0 AND age <= 120", name="ck_citizen_age"),
        CheckConstraint("monthly_income >= 0", name="ck_citizen_income"),
        CheckConstraint("assets >= 0 AND debt >= 0", name="ck_citizen_nonnegative_balance"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    sex: Mapped[str] = mapped_column(String(16), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    occupation: Mapped[str] = mapped_column(String(80), nullable=False, default="미분류")
    monthly_income: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    assets: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    debt: Mapped[float] = mapped_column(Float, nullable=False, default=0)
    city: Mapped[str] = mapped_column(String(80), nullable=False, default="가상도시")
    scientist_field: Mapped[str] = mapped_column(String(80), nullable=False)
    research_participation: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    data_origin: Mapped[str] = mapped_column(String(24), nullable=False, default="synthetic")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
