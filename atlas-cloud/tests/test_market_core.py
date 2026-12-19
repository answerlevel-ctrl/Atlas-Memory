import random
from datetime import datetime, timedelta, timezone

import pytest

from app.market_core import (
    InvestorFeatures, LimitOrder, ParticipationCalibration, SocialSignal,
    decide_participation, match_limit_orders, participation_probability,
    update_belief,
)


def calibration(**overrides):
    values = dict(
        intercept=-2.0, age_center=40, age_scale=20,
        income_scale=2_000_000, assets_scale=10_000_000,
        sex_coefficients={"여성": 0.1, "남성": 0.0},
        education_coefficients={"대졸": 0.2, "고졸": 0.0},
        occupation_coefficients={"금융": 0.4},
        source_id="test-only-calibration", reference_period="test",
        calibration_version="test-v1", evidence_grade="D_assumption",
    )
    values.update(overrides)
    return ParticipationCalibration(**values)


def test_participation_probability_is_bounded_and_uses_demographic_features():
    model = calibration()
    low = InvestorFeatures(20, "남성", "고졸", 0, 0, "학생")
    high = InvestorFeatures(45, "여성", "대졸", 5_000_000, 30_000_000, "금융")
    assert 0 < participation_probability(low, model) < 1
    assert participation_probability(high, model) > participation_probability(low, model)


def test_participation_is_reproducible_and_keeps_calibration_provenance():
    model = calibration()
    features = InvestorFeatures(40, "여성", "대졸", 3_000_000, 20_000_000, "사무직")
    first = decide_participation(features, model, random.Random(77))
    second = decide_participation(features, model, random.Random(77))
    assert first == second
    assert first.source_id == "test-only-calibration"
    assert first.evidence_grade == "D_assumption"


def test_belief_update_is_weighted_and_bounded():
    signals = [
        SocialSignal(1, 2, trust=1.0, relationship_strength=1.0, stance=1.0, confidence=1.0),
        SocialSignal(3, 2, trust=0.1, relationship_strength=1.0, stance=-1.0, confidence=1.0),
    ]
    stance, confidence = update_belief(0.0, 0.4, signals, openness=0.5)
    assert 0 < stance < 1
    assert 0.4 <= confidence <= 1


def test_no_social_signals_preserves_prior_belief():
    assert update_belief(-0.3, 0.7, [], openness=0.8) == (-0.3, 0.7)


def test_limit_order_book_obeys_price_time_priority_and_partial_fills():
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    orders = [
        LimitOrder("b1", 1, "AT01", "buy", 105, 5, now),
        LimitOrder("b2", 2, "AT01", "buy", 110, 3, now + timedelta(seconds=1)),
        LimitOrder("s1", 3, "AT01", "sell", 100, 4, now + timedelta(seconds=2)),
    ]
    trades = match_limit_orders(orders)
    assert [(t.buy_order_id, t.quantity) for t in trades] == [("b2", 3), ("b1", 1)]
    assert orders[1].remaining == 0
    assert orders[0].remaining == 4
    assert orders[2].remaining == 0


def test_orders_for_different_symbols_are_not_crossed():
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    orders = [
        LimitOrder("b1", 1, "AAA", "buy", 100, 1, now),
        LimitOrder("s1", 2, "BBB", "sell", 90, 1, now),
    ]
    assert match_limit_orders(orders) == []


def test_calibration_rejects_missing_provenance_and_bad_scales():
    with pytest.raises(ValueError):
        calibration(source_id="")
    with pytest.raises(ValueError):
        calibration(age_scale=0)



def test_limit_order_matching_processes_multiple_symbol_books_independently():
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    orders = [
        LimitOrder("buy-a", 1, "AAA", "buy", 100, 2, now),
        LimitOrder("sell-b", 2, "BBB", "sell", 80, 1, now),
        LimitOrder("sell-a", 3, "AAA", "sell", 90, 2, now + timedelta(seconds=1)),
        LimitOrder("buy-b", 4, "BBB", "buy", 85, 1, now + timedelta(seconds=2)),
    ]
    trades = match_limit_orders(orders)
    assert {(trade.symbol, trade.quantity) for trade in trades} == {("AAA", 2), ("BBB", 1)}



def test_order_matcher_prevents_a_citizen_trading_with_themselves():
    now = datetime(2026, 12, 20, tzinfo=timezone.utc)
    orders = [
        LimitOrder("own-buy", 7, "SELF", "buy", 110, 1, now),
        LimitOrder("own-sell", 7, "SELF", "sell", 90, 1, now + timedelta(seconds=1)),
    ]
    assert match_limit_orders(orders) == []
