"""Persistent records for the additive Atlas virtual market module."""
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, String,
    Text, UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class InvestorProfile(Base):
    __tablename__ = "investor_profiles"
    __table_args__ = (
        CheckConstraint("participation_probability >= 0 AND participation_probability <= 1", name="ck_investor_probability"),
        CheckConstraint("knowledge_score >= 0 AND knowledge_score <= 1", name="ck_investor_knowledge"),
        CheckConstraint("risk_tolerance >= 0 AND risk_tolerance <= 1", name="ck_investor_risk"),
        UniqueConstraint("citizen_id", name="uq_investor_profile_citizen"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    participation_status: Mapped[str] = mapped_column(String(24), nullable=False, default="non_participant")
    participation_probability: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    knowledge_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    risk_tolerance: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    investment_horizon: Mapped[str] = mapped_column(String(24), nullable=False, default="unknown")
    calibration_version: Mapped[str] = mapped_column(String(40), nullable=False)
    calibration_source_id: Mapped[str] = mapped_column(String(120), nullable=False)
    evidence_grade: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class InvestorBelief(Base):
    __tablename__ = "investor_beliefs"
    __table_args__ = (
        CheckConstraint("stance >= -1 AND stance <= 1", name="ck_belief_stance"),
        CheckConstraint("confidence >= 0 AND confidence <= 1", name="ck_belief_confidence"),
        UniqueConstraint("citizen_id", "symbol", "belief_scope", name="uq_belief_citizen_symbol_scope"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    belief_scope: Mapped[str] = mapped_column(String(16), nullable=False, default="security")
    stance: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    attitude_tags: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class InformationItem(Base):
    __tablename__ = "market_information_items"
    __table_args__ = (
        CheckConstraint("verification_status IN ('verified', 'unverified', 'opinion', 'retracted')", name="ck_market_information_verification"),
        Index("ix_market_information_symbol_published", "symbol", "published_at"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    information_type: Mapped[str] = mapped_column(String(24), nullable=False)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False, default="")
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    symbol: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    verification_status: Mapped[str] = mapped_column(String(16), nullable=False, default="unverified")
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class InformationExposure(Base):
    __tablename__ = "market_information_exposures"
    __table_args__ = (UniqueConstraint("information_id", "citizen_id", name="uq_information_exposure"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    information_id: Mapped[int] = mapped_column(ForeignKey("market_information_items.id", ondelete="CASCADE"), nullable=False, index=True)
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    exposure_channel: Mapped[str] = mapped_column(String(32), nullable=False)
    exposed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    attention_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    trust_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)


class InformationShare(Base):
    __tablename__ = "market_information_shares"
    __table_args__ = (UniqueConstraint("information_id", "sender_id", "receiver_id", "share_kind", name="uq_information_share_edge"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    information_id: Mapped[int] = mapped_column(ForeignKey("market_information_items.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    receiver_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    share_kind: Mapped[str] = mapped_column(String(24), nullable=False, default="share")
    message: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    shared_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class MarketOrder(Base):
    __tablename__ = "market_orders"
    __table_args__ = (
        CheckConstraint("side IN ('buy', 'sell')", name="ck_market_order_side"),
        CheckConstraint("limit_price > 0 AND quantity > 0 AND remaining_quantity >= 0 AND remaining_quantity <= quantity", name="ck_market_order_quantity"),
        Index("ix_market_orders_book", "market_scope", "symbol", "status", "side", "limit_price"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    market_scope: Mapped[str] = mapped_column(String(16), nullable=False, default="virtual_sim")
    citizen_id: Mapped[int] = mapped_column(ForeignKey("citizens.id", ondelete="CASCADE"), nullable=False, index=True)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    side: Mapped[str] = mapped_column(String(4), nullable=False)
    order_type: Mapped[str] = mapped_column(String(12), nullable=False, default="limit")
    limit_price: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    remaining_quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))


class MarketTrade(Base):
    __tablename__ = "market_trades"
    __table_args__ = (
        CheckConstraint("price > 0 AND quantity > 0", name="ck_market_trade_positive"),
        UniqueConstraint("buy_order_id", "sell_order_id", "execution_sequence", name="uq_market_trade_execution"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    market_scope: Mapped[str] = mapped_column(String(16), nullable=False, default="virtual_sim")
    symbol: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    buy_order_id: Mapped[int] = mapped_column(ForeignKey("market_orders.id"), nullable=False, index=True)
    sell_order_id: Mapped[int] = mapped_column(ForeignKey("market_orders.id"), nullable=False, index=True)
    buyer_id: Mapped[int] = mapped_column(ForeignKey("citizens.id"), nullable=False, index=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("citizens.id"), nullable=False, index=True)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    execution_sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
