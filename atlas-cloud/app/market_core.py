"""Deterministic, calibration-driven primitives for Atlas's virtual equity market.

No demographic coefficient in this module is presented as an observed Korean statistic.
Calibration values must be supplied by a versioned, sourced configuration.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import exp
from typing import Iterable
import random


@dataclass(frozen=True)
class InvestorFeatures:
    age: int
    sex: str
    education: str
    monthly_income: float
    financial_assets: float
    occupation: str = "미분류"


@dataclass(frozen=True)
class ParticipationCalibration:
    """Logistic model coefficients fitted to a named survey/data source."""
    intercept: float
    age_center: float
    age_scale: float
    income_scale: float
    assets_scale: float
    sex_coefficients: dict[str, float]
    education_coefficients: dict[str, float]
    occupation_coefficients: dict[str, float]
    source_id: str
    reference_period: str
    calibration_version: str
    evidence_grade: str = "assumption"

    def __post_init__(self):
        if not self.source_id.strip() or not self.reference_period.strip():
            raise ValueError("calibration source and reference period are required")
        if self.age_scale <= 0 or self.income_scale <= 0 or self.assets_scale <= 0:
            raise ValueError("feature scales must be positive")
        if self.evidence_grade not in {
            "A_observed", "B_official_estimate", "C_model_estimate",
            "D_assumption", "E_synthetic",
        }:
            raise ValueError("invalid evidence grade")


@dataclass(frozen=True)
class ParticipationDecision:
    probability: float
    participates: bool
    calibration_version: str
    source_id: str
    evidence_grade: str


def _logistic(value: float) -> float:
    if value >= 0:
        z = exp(-min(value, 700))
        return 1.0 / (1.0 + z)
    z = exp(max(value, -700))
    return z / (1.0 + z)


def participation_probability(
    features: InvestorFeatures, calibration: ParticipationCalibration
) -> float:
    """Return a calibrated conditional probability; missing categories use zero effect."""
    if not 0 <= features.age <= 120:
        raise ValueError("age must be between 0 and 120")
    if features.monthly_income < 0 or features.financial_assets < 0:
        raise ValueError("income and assets cannot be negative")
    age_term = (features.age - calibration.age_center) / calibration.age_scale
    income_term = min(features.monthly_income / calibration.income_scale, 20.0)
    assets_term = min(features.financial_assets / calibration.assets_scale, 20.0)
    score = (
        calibration.intercept
        + age_term
        + income_term
        + assets_term
        + calibration.sex_coefficients.get(features.sex, 0.0)
        + calibration.education_coefficients.get(features.education, 0.0)
        + calibration.occupation_coefficients.get(features.occupation, 0.0)
    )
    return _logistic(score)


def decide_participation(
    features: InvestorFeatures,
    calibration: ParticipationCalibration,
    rng: random.Random,
) -> ParticipationDecision:
    probability = participation_probability(features, calibration)
    return ParticipationDecision(
        probability=probability,
        participates=rng.random() < probability,
        calibration_version=calibration.calibration_version,
        source_id=calibration.source_id,
        evidence_grade=calibration.evidence_grade,
    )


@dataclass(frozen=True)
class SocialSignal:
    source_id: int
    target_id: int
    trust: float
    relationship_strength: float
    stance: float
    confidence: float

    def __post_init__(self):
        for value in (self.trust, self.relationship_strength, self.confidence):
            if not 0.0 <= value <= 1.0:
                raise ValueError("social weights must be between zero and one")
        if not -1.0 <= self.stance <= 1.0:
            raise ValueError("stance must be between -1 and 1")


def update_belief(
    prior_stance: float,
    prior_confidence: float,
    signals: Iterable[SocialSignal],
    openness: float = 0.25,
) -> tuple[float, float]:
    """Bounded social influence; source influence is weighted by trust and tie strength."""
    if not -1 <= prior_stance <= 1 or not 0 <= prior_confidence <= 1:
        raise ValueError("invalid prior belief")
    if not 0 <= openness <= 1:
        raise ValueError("openness must be between zero and one")
    weighted_sum = 0.0
    total_weight = 0.0
    for signal in signals:
        weight = signal.trust * signal.relationship_strength * signal.confidence
        weighted_sum += signal.stance * weight
        total_weight += weight
    if total_weight == 0:
        return prior_stance, prior_confidence
    social_stance = weighted_sum / total_weight
    next_stance = max(-1.0, min(1.0, prior_stance * (1 - openness) + social_stance * openness))
    exposure_strength = min(1.0, total_weight)
    next_confidence = max(0.0, min(1.0, prior_confidence * (1 - 0.1 * exposure_strength) + 0.1 * exposure_strength))
    return next_stance, next_confidence


@dataclass
class LimitOrder:
    order_id: str
    citizen_id: int
    symbol: str
    side: str
    limit_price: int
    quantity: int
    created_at: datetime
    remaining: int | None = None

    def __post_init__(self):
        if self.side not in {"buy", "sell"}:
            raise ValueError("side must be buy or sell")
        if self.limit_price <= 0 or self.quantity <= 0:
            raise ValueError("price and quantity must be positive")
        if self.remaining is None:
            self.remaining = self.quantity
        if not 0 <= self.remaining <= self.quantity:
            raise ValueError("remaining quantity is invalid")
        if self.created_at.tzinfo is None:
            raise ValueError("created_at must be timezone-aware")


@dataclass(frozen=True)
class Trade:
    symbol: str
    buy_order_id: str
    sell_order_id: str
    buyer_id: int
    seller_id: int
    price: int
    quantity: int
    executed_at: datetime


def match_limit_orders(orders: Iterable[LimitOrder]) -> list[Trade]:
    """Match price-time priority independently for every symbol book."""
    books: dict[str, list[LimitOrder]] = {}
    for order in orders:
        if (order.remaining or 0) > 0:
            books.setdefault(order.symbol, []).append(order)

    trades: list[Trade] = []
    for symbol in sorted(books):
        book = books[symbol]
        buys = sorted(
            (o for o in book if o.side == "buy"),
            key=lambda o: (-o.limit_price, o.created_at, o.order_id),
        )
        sells = sorted(
            (o for o in book if o.side == "sell"),
            key=lambda o: (o.limit_price, o.created_at, o.order_id),
        )
        buy_index = sell_index = 0
        while buy_index < len(buys) and sell_index < len(sells):
            buy, sell = buys[buy_index], sells[sell_index]
            if buy.limit_price < sell.limit_price:
                break
            if buy.citizen_id == sell.citizen_id:
                # Prevent self-trading by skipping the newer order in the crossed pair.
                if (buy.created_at, buy.order_id) <= (sell.created_at, sell.order_id):
                    sell_index += 1
                else:
                    buy_index += 1
                continue
            quantity = min(buy.remaining or 0, sell.remaining or 0)
            if quantity <= 0:
                break
            # The earlier resting order sets the execution price.
            price = buy.limit_price if (buy.created_at, buy.order_id) < (sell.created_at, sell.order_id) else sell.limit_price
            trades.append(Trade(
                symbol=symbol, buy_order_id=buy.order_id, sell_order_id=sell.order_id,
                buyer_id=buy.citizen_id, seller_id=sell.citizen_id,
                price=price, quantity=quantity,
                executed_at=max(buy.created_at, sell.created_at),
            ))
            buy.remaining = (buy.remaining or 0) - quantity
            sell.remaining = (sell.remaining or 0) - quantity
            if buy.remaining == 0:
                buy_index += 1
            if sell.remaining == 0:
                sell_index += 1
    return trades


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
