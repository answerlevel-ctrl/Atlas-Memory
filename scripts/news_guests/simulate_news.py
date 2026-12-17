#!/usr/bin/env python3
"""Deterministic synthetic news-consumer simulation; standard library only."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "news_guests"
DEFAULT_EVENT = ROOT / "data" / "news_events" / "korea_export_consumption_2026-12-17.json"


def clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def load_guests(data_dir: Path = DATA_DIR) -> list[dict]:
    files = sorted(data_dir.glob("guests_*.jsonl"))
    if not files:
        raise FileNotFoundError(f"No guests_*.jsonl shards in {data_dir}")
    guests = []
    for path in files:
        with path.open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                if line.strip():
                    guest = json.loads(line)
                    if guest.get("synthetic") is not True:
                        raise ValueError(f"Non-synthetic record: {path}:{line_no}")
                    guests.append(guest)
    ids = [g["guest_id"] for g in guests]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate guest_id detected")
    return guests


def interest_match(guest: dict, tags: list[str]) -> float:
    interests = set(guest.get("news_interests", []))
    if not interests or not tags:
        return 0.35
    aliases = {
        "AI·반도체": {"반도체", "AI", "수출", "산업"},
        "경제": {"경제", "소비", "수출", "산업"},
        "주식": {"주식", "수출", "반도체", "시장"},
        "부동산": {"부동산", "금리", "가계"},
        "국제정세": {"국제", "수출", "환율"},
    }
    expanded = set()
    for item in interests:
        expanded.update(aliases.get(item, {item}))
    overlap = len(expanded.intersection(tags)) / max(1, len(tags))
    return min(1.0, 0.25 + 0.75 * overlap)


def initial_reaction(guest: dict, event: dict) -> tuple[float, float]:
    signals = event["signals"]
    portfolio = " ".join(guest.get("portfolio", []))
    weights = {
        "export_industry": 0.8 if any(x in portfolio for x in ("국내주식", "미국주식", "ETF")) else 0.35,
        "household_consumption": 0.75 if guest.get("debt_stress", 0) >= 50 else 0.35,
        "inflation": 0.5 if guest.get("debt_krw", 0) > guest.get("annual_income_krw", 1) else 0.25,
        "employment": 0.65 if guest.get("occupation") in ("학생", "구직", "자영업") else 0.3,
        "market_risk": 0.7 if guest.get("risk_tolerance", 50) < 40 else 0.35,
    }
    weighted = sum(float(signals.get(k, 0)) * w for k, w in weights.items())
    denominator = sum(weights[k] for k in weights if k in signals) or 1.0
    stance = clamp(weighted / denominator)
    attention = clamp((guest.get("news_attention", 50) / 100) *
                      (0.55 + 0.45 * interest_match(guest, event.get("tags", []))) *
                      (0.5 + 0.5 * event.get("novelty", 0.5)), 0.0, 1.0)
    trust = guest.get("source_trust", 50) / 100
    literacy = guest.get("financial_literacy", 50) / 100
    confidence = clamp((0.25 + 0.45 * trust + 0.30 * literacy) * event.get("source_quality", 0.7), 0, 1)
    # Low attention attenuates the signal; trust/confidence affects its strength, not its sign.
    # Attention gates exposure; it should not mechanically erase the opinion of
    # someone who did read the story. Confidence moderates reaction magnitude.
    stance = clamp(stance * 2.2 * (0.65 + 0.35 * attention) * (0.65 + 0.35 * confidence))
    return stance, attention


def choose_action(guest: dict, stance: float, attention: float) -> str:
    risk = guest.get("risk_tolerance", 50) / 100
    loss = guest.get("loss_aversion", 50) / 100
    debt_stress = guest.get("debt_stress", 0) / 100
    assets = guest.get("financial_assets_krw", 0)
    debt = guest.get("debt_krw", 0)
    income = max(1, guest.get("annual_income_krw", 1))
    if attention < 0.12:
        return "ignore"
    if stance >= 0.18 and risk > 0.35 and assets > 0:
        return "buy"
    if stance <= -0.18 and (loss > 0.45 or risk < 0.45):
        return "sell"
    if debt_stress > 0.65 or debt / income > 2.0:
        return "save"
    if stance > 0.08 and guest.get("impulse_buy_probability", 0) > 0.65:
        return "spend"
    if attention >= 0.35:
        return "research"
    return "hold"


def simulate(guests: list[dict], event: dict, seed: int = 20261217,
             rounds: int = 3, degree: int = 8) -> tuple[list[dict], dict]:
    rng = random.Random(seed)
    count = len(guests)
    if count == 0:
        raise ValueError("No guests to simulate")
    states = []
    for guest in guests:
        stance, attention = initial_reaction(guest, event)
        states.append({"stance": stance, "attention": attention, "initial_stance": stance})

    # Fixed, reproducible small-world-like random contacts; each guest sees peers, not a poll.
    neighbors = []
    for i in range(count):
        pool = [j for j in range(count) if j != i]
        neighbors.append(rng.sample(pool, min(degree, len(pool))))

    for _ in range(rounds):
        next_stances = []
        for i, guest in enumerate(guests):
            peer_mean = sum(states[j]["stance"] for j in neighbors[i]) / len(neighbors[i])
            susceptibility = guest.get("herding_susceptibility", 0) / 100
            attention = states[i]["attention"]
            influence = susceptibility * attention * 0.22
            next_stances.append(clamp(states[i]["stance"] * (1 - influence) + peer_mean * influence))
        for i, stance in enumerate(next_stances):
            states[i]["stance"] = stance

    rows = []
    for guest, state in zip(guests, states):
        action = choose_action(guest, state["stance"], state["attention"])
        rows.append({
            "guest_id": guest["guest_id"], "age": guest.get("age"),
            "occupation": guest.get("occupation"), "risk_label": guest.get("risk_label"),
            "debt_stress": guest.get("debt_stress"), "attention": round(state["attention"], 4),
            "initial_stance": round(state["initial_stance"], 4),
            "final_stance": round(state["stance"], 4), "action": action,
            "share_news": bool(state["attention"] > 0.32 and guest.get("source_trust", 0) >= 55
                               and guest.get("news_attention", 0) >= 45),
            "synthetic": True,
        })

    actions = Counter(row["action"] for row in rows)
    share_count = sum(1 for row in rows if row["share_news"])
    initial_avg = sum(s["initial_stance"] for s in states) / count
    final_avg = sum(s["stance"] for s in states) / count
    by_risk = defaultdict(Counter)
    for row in rows:
        by_risk[row["risk_label"] or "미분류"][row["action"]] += 1
    summary = {
        "simulation": "atlas_news_guest_v1",
        "news_id": event.get("news_id"),
        "headline": event.get("headline"),
        "synthetic_simulation": True,
        "not_public_opinion_or_forecast": True,
        "guest_count": count, "seed": seed, "social_rounds": rounds,
        "network_degree": min(degree, max(0, count - 1)),
        "actions": dict(sorted(actions.items())),
        "share_news_count": share_count,
        "share_news_rate": round(share_count / count, 5),
        "initial_mean_stance": round(initial_avg, 5),
        "final_mean_stance": round(final_avg, 5),
        "mean_social_shift": round(final_avg - initial_avg, 5),
        "by_risk_label": {k: dict(v) for k, v in sorted(by_risk.items())},
        "assumptions": [
            "Synthetic persona attributes are illustrative priors, not calibrated population estimates.",
            "News signals are analyst-coded inputs, not causal estimates.",
            "Peer influence is a simplified random-contact mechanism.",
            "Actions are behavioral categories, not actual trades or measured intentions.",
        ],
    }
    return rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", type=Path, default=DEFAULT_EVENT)
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "news_simulation")
    parser.add_argument("--seed", type=int, default=20261217)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--degree", type=int, default=8)
    args = parser.parse_args()
    event = json.loads(args.event.read_text(encoding="utf-8"))
    guests = load_guests()
    rows, summary = simulate(guests, event, args.seed, args.rounds, args.degree)
    args.output.mkdir(parents=True, exist_ok=True)
    stem = event.get("news_id", "news_event")
    csv_path = args.output / f"{stem}_agents.csv"
    json_path = args.output / f"{stem}_summary.json"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"agents_csv": str(csv_path), "summary_json": str(json_path), **summary},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
