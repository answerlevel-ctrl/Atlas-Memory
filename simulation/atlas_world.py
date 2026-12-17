"""Event-driven open-world life simulation for synthetic Atlas guests.

All generated behavior is fictional and carries simulated=True provenance.
Standard-library only. Mutable state is persisted in SQLite; persona shards stay immutable.
"""
from __future__ import annotations
import argparse, hashlib, json, random, sqlite3
from datetime import date, timedelta
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS agents (
 guest_id TEXT PRIMARY KEY, traits TEXT NOT NULL, state TEXT NOT NULL,
 next_day TEXT NOT NULL, updated_day TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_agents_due ON agents(next_day);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT NOT NULL,
 guest_id TEXT NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL,
 simulated INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS idx_events_guest_day ON events(guest_id, day);
CREATE TABLE IF NOT EXISTS ties (
 guest_a TEXT NOT NULL, guest_b TEXT NOT NULL, strength REAL NOT NULL,
 kind TEXT NOT NULL, PRIMARY KEY(guest_a, guest_b)
);
"""

def rng_for(guest_id: str, day: str, salt: str = "") -> random.Random:
    raw = f"atlas-world-v1|{guest_id}|{day}|{salt}".encode()
    seed = int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")
    return random.Random(seed)

def load_guests(root: Path):
    for path in sorted(root.glob("guests_*.jsonl")):
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    p = json.loads(line)
                    if p.get("synthetic") is True:
                        yield p

def connect(db_path: Path):
    db = sqlite3.connect(db_path)
    db.executescript(SCHEMA)
    return db

def initial_state(p: dict) -> dict:
    income = max(0, int(p.get("annual_income_krw", 0)))
    assets = max(0, int(p.get("financial_assets_krw", 0)))
    debt = max(0, int(p.get("debt_krw", 0)))
    return {
        "cash_krw": int(assets * 0.35), "financial_assets_krw": assets,
        "debt_krw": debt, "annual_income_krw": income,
        "mood": 50, "stress": min(100, int(p.get("debt_stress", 20))),
        "health_energy": 75, "social_energy": 55,
        "beliefs": {}, "routine": {}, "home_region": p.get("region", "미상"),
        "life_events": 0, "last_meal": None, "last_news_reaction": None,
    }

def add_event(db, day, gid, kind, payload):
    db.execute("INSERT INTO events(day,guest_id,kind,payload,simulated) VALUES(?,?,?,?,1)",
               (day, gid, kind, json.dumps(payload, ensure_ascii=False, sort_keys=True)))

def ensure_social_graph(db):
    """Create a sparse, deterministic regional network (about 3 ties per guest)."""
    groups = {}
    for gid, traits_raw in db.execute("SELECT guest_id,traits FROM agents"):
        region = json.loads(traits_raw).get("region", "미상")
        groups.setdefault(region, []).append(gid)
    for region, ids in groups.items():
        ids.sort()
        for i, gid in enumerate(ids):
            # Ring neighbors guarantee connectivity within each sufficiently large region.
            for offset in (1, 2):
                if len(ids) > offset:
                    other = ids[(i + offset) % len(ids)]
                    a, b = sorted((gid, other))
                    db.execute("INSERT OR IGNORE INTO ties VALUES(?,?,?,?)",
                               (a, b, 0.25 + offset * 0.1, "지역생활권"))

def initialize(db, guests, start_day):
    count = 0
    for p in guests:
        state = initial_state(p)
        db.execute("INSERT OR IGNORE INTO agents VALUES(?,?,?,?,?)",
                   (p["guest_id"], json.dumps(p, ensure_ascii=False),
                    json.dumps(state, ensure_ascii=False), start_day.isoformat(),
                    start_day.isoformat()))
        count += 1
    db.commit()
    return count

MEALS = {
 "아침": ["밥과 국", "토스트와 달걀", "시리얼과 우유", "아침을 거름"],
 "점심": ["구내식당 백반", "김밥과 라면", "도시락", "국수", "샌드위치"],
 "저녁": ["집밥", "찌개와 밥", "국밥", "분식", "배달 음식", "간단한 빵과 우유"],
}

def simulate_day(db, row, day: date, news: dict | None = None):
    gid, traits_raw, state_raw = row
    p, s = json.loads(traits_raw), json.loads(state_raw)
    r = rng_for(gid, day.isoformat())
    age = int(p.get("age", 40))
    occupation = p.get("occupation", "기타")
    # Daily routines: generated events, not claims about actual behavior.
    meals = {}
    for slot, options in MEALS.items():
        meals[slot] = r.choice(options)
    s["last_meal"] = {"day": day.isoformat(), "meals": meals, "simulated": True}
    add_event(db, day.isoformat(), gid, "daily_routine",
              {"occupation": occupation, "meals": meals, "simulated": True})

    # Sparse social contact: only the guest's few persistent ties are considered.
    ties = db.execute(
        "SELECT guest_b,strength FROM ties WHERE guest_a=? UNION ALL "
        "SELECT guest_a,strength FROM ties WHERE guest_b=?",
        (gid, gid)).fetchall()
    if ties and r.random() < (0.18 + s["social_energy"] / 500):
        contact, strength = r.choice(ties)
        s["social_energy"] = max(0, min(100, s["social_energy"] - r.randint(1, 5)))
        add_event(db, day.isoformat(), gid, "social_contact",
                  {"other_guest": contact, "tie_strength": strength,
                   "interaction": r.choice(["안부 연락", "식사 약속", "생활 정보 교환"]),
                   "simulated": True})

    # Cash-flow model: deliberately conservative and explicitly illustrative.
    monthly_income = s["annual_income_krw"] / 12
    income_today = monthly_income / 30
    base_cost = max(18000, monthly_income * r.uniform(0.35, 0.72) / 30)
    if occupation in ("학생", "구직·휴직", "은퇴"):
        base_cost *= r.uniform(0.82, 1.12)
    s["cash_krw"] = max(0, int(s["cash_krw"] + income_today - base_cost))
    s["stress"] = max(0, min(100, int(
        s["stress"] + (8 if s["debt_krw"] > s["annual_income_krw"] * 2 else -1)
        + r.randint(-2, 2))))
    s["mood"] = max(0, min(100, int(s["mood"] + r.randint(-3, 3)
                                      - (1 if s["stress"] > 75 else 0))))
    s["health_energy"] = max(0, min(100, s["health_energy"] + r.randint(-5, 4)))

    if news:
        interests = set(p.get("news_interests", []))
        topic = news.get("topic", "")
        relevance = 1.0 if topic in interests else 0.25
        attention = int(p.get("news_attention", 50)) / 100
        literacy = int(p.get("financial_literacy", 50)) / 100
        trust = int(p.get("source_trust", 50)) / 100
        impact = relevance * attention * (0.5 + literacy * 0.5) * (0.5 + trust * 0.5)
        signed = float(news.get("sentiment", 0)) * impact
        confidence = s["beliefs"].get(topic, 0.0)
        s["beliefs"][topic] = round(max(-1, min(1, confidence + signed * 0.12)), 4)
        s["last_news_reaction"] = {"headline": news.get("headline", ""),
                                   "topic": topic, "impact": round(impact, 4),
                                   "simulated": True}
        add_event(db, day.isoformat(), gid, "news_reaction", s["last_news_reaction"])

    s["life_events"] += 1
    next_day = (day + timedelta(days=1)).isoformat()
    db.execute("UPDATE agents SET state=?, next_day=?, updated_day=? WHERE guest_id=?",
               (json.dumps(s, ensure_ascii=False), next_day, day.isoformat(), gid))

def advance(db, target_day: date, news: dict | None = None, batch_size=1000):
    processed = 0
    while True:
        rows = db.execute(
            "SELECT guest_id,traits,state FROM agents WHERE next_day<=? ORDER BY next_day LIMIT ?",
            (target_day.isoformat(), batch_size)).fetchall()
        if not rows:
            break
        for row in rows:
            due = date.fromisoformat(db.execute(
                "SELECT next_day FROM agents WHERE guest_id=?", (row[0],)).fetchone()[0])
            # Catch up one day at a time; each agent's state is advanced lazily.
            simulate_day(db, row, due, news if due == target_day else None)
            processed += 1
        db.commit()
    return processed

def report(db):
    rows = db.execute("SELECT state FROM agents").fetchall()
    states = [json.loads(x[0]) for x in rows]
    if not states:
        return {"agents": 0}
    n = len(states)
    return {
        "agents": n,
        "mean_cash_krw": round(sum(x["cash_krw"] for x in states) / n),
        "mean_debt_krw": round(sum(x["debt_krw"] for x in states) / n),
        "mean_mood": round(sum(x["mood"] for x in states) / n, 1),
        "mean_stress": round(sum(x["stress"] for x in states) / n, 1),
        "simulated_events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
    }

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--guests", type=Path, required=True)
    ap.add_argument("--db", type=Path, default=Path("atlas_world.sqlite"))
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--start", default="2026-12-18")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()
    db = connect(args.db)
    start = date.fromisoformat(args.start)
    initialize(db, load_guests(args.guests), start)
    end = start + timedelta(days=max(0, args.days - 1))
    count = advance(db, end)
    print(json.dumps({"advanced_agent_days": count, "through": end.isoformat(),
                      "report": report(db) if args.report else None},
                     ensure_ascii=False, indent=2))
    db.close()

if __name__ == "__main__":
    main()
