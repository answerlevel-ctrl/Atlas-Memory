from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
from typing import Iterable


@dataclass
class Person:
    person_id: str
    household_id: str
    name: str
    birth_date: str
    education: str
    occupation: str
    employment_status: str
    monthly_wage: int
    monthly_other_income: int = 0
    cash: int = 0
    personal_debt: int = 0
    desire: str = ""
    fear: str = ""
    habit: str = ""
    current_tension: str = ""
    day_index: int = 0
    cumulative_income: int = 0
    cumulative_spending: int = 0
    relationships: list[str] = field(default_factory=list)
    interests: list[str] = field(default_factory=list)


@dataclass
class Household:
    household_id: str
    region_id: str
    household_type: str
    members: list[str]
    monthly_housing_cost: int
    monthly_food_budget: int
    monthly_utilities: int
    debt: int = 0
    savings: int = 0


@dataclass
class LedgerEntry:
    event_id: str
    day: str
    person_id: str
    kind: str
    amount: int
    description: str


class Simulation:
    """Population is configuration, not a hard-coded model dimension.

    Each person owns an independent state record. The prototype advances one
    day at a time and appends person-level cash events. It is a small vertical
    slice, not yet a complete household, labor, goods, credit, or securities market.
    """
    def __init__(self, people: Iterable[Person], households: Iterable[Household], seed: int = 7):
        people_list = list(people)
        households_list = list(households)
        self.people = {p.person_id: p for p in people_list}
        self.households = {h.household_id: h for h in households_list}
        if len(self.people) != len(people_list):
            raise ValueError("person_id must be unique")
        if len(self.households) != len(households_list):
            raise ValueError("household_id must be unique")
        self.seed = seed
        self.ledger: list[LedgerEntry] = []
        self.diaries: dict[str, list[dict[str, str]]] = {pid: [] for pid in self.people}
        for p in self.people.values():
            if p.household_id not in self.households:
                raise ValueError(f"missing household for {p.person_id}")
            if p.person_id not in self.households[p.household_id].members:
                raise ValueError(f"household membership mismatch for {p.person_id}")

    @property
    def population(self) -> int:
        return len(self.people)

    def _event_id(self, day: str, person_id: str, kind: str, amount: int, ordinal: int) -> str:
        raw = f"{self.seed}|{day}|{person_id}|{kind}|{amount}|{ordinal}"
        return hashlib.sha256(raw.encode()).hexdigest()[:20]

    def _record(self, day: date, person: Person, kind: str, amount: int, description: str) -> None:
        if amount <= 0:
            raise ValueError("ledger amount must be positive")
        if kind == "expense" and person.cash < amount:
            raise ValueError(f"insufficient cash for {person.person_id}: {amount} > {person.cash}")
        if kind not in {"income", "expense"}:
            raise ValueError(f"unsupported ledger kind: {kind}")
        entry = LedgerEntry(self._event_id(day.isoformat(), person.person_id, kind, amount, len(self.ledger)), day.isoformat(), person.person_id, kind, amount, description)
        self.ledger.append(entry)
        if kind == "income":
            person.cash += amount
            person.cumulative_income += amount
        else:
            person.cash -= amount
            person.cumulative_spending += amount

    def advance_day(self, day: date) -> None:
        for person in sorted(self.people.values(), key=lambda p: p.person_id):
            person.day_index += 1
            if day.day == 25 and person.employment_status == "employed" and person.monthly_wage:
                self._record(day, person, "income", person.monthly_wage, f"{person.occupation} 월급")
            digest = hashlib.sha256(f"{self.seed}|{person.person_id}|{day.isoformat()}".encode()).digest()
            purchase = 8_000 + int.from_bytes(digest[:2], "big") % 12_001
            if person.cash >= purchase:
                self._record(day, person, "expense", purchase, "식사·교통·생활 소액 지출")
            self.diaries[person.person_id].append(self._diary_entry(person, day, purchase))

    def run(self, start: date, days: int) -> None:
        if days < 0:
            raise ValueError("days must be non-negative")
        for offset in range(days):
            self.advance_day(start + timedelta(days=offset))

    def _diary_entry(self, p: Person, day: date, purchase: int) -> dict[str, str]:
        if p.day_index == 1 and p.person_id == "person-000001":
            body = (
                "아침 7시 12분에 알람을 끄고도 십 분을 더 누워 있었다. 아버지가 거실에서 기침하는 소리가 났다. "
                "싱크대에는 어젯밤 어머니가 불려 둔 콩나물이 물에 잠겨 있었다. 밥을 반 공기만 먹고 8시 6분 버스를 탔다. "
                "인쇄소에서는 명함 재단기 옆에 쌓인 종이 모서리를 맞추다가 엄지손톱 옆이 얇게 베였다. "
                "밴드를 붙이면 종이가 자꾸 걸려서 그냥 두었다. 점심때 사장이 다음 달부터 토요일 근무를 늘리겠다고 했다. "
                "수당 이야기는 없었다. 옆자리 민지는 아무 말 없이 작업대 밑에 떨어진 종이띠를 주웠다. 나는 그게 대답이라고 생각했다. "
                f"퇴근길에 {purchase:,}원을 썼다. 영수증을 접어 휴대전화 케이스 뒤에 넣었다. "
                "내년 봄까지 보증금 500만 원을 모아 혼자 살고 싶다. 그런데 오늘은 아버지 병원에서 온 문자를 어머니가 세 번 읽었다. "
                "집에 와서 통장 앱을 열었다가 바로 닫았다. 아직 아무것도 포기하지 않았다. 오늘은 그 말만 적어 둔다."
            )
        elif p.day_index == 1:
            body = (f"퇴근길에 {purchase:,}원을 썼다. 영수증을 접어 휴대전화 케이스 뒤에 넣었다. "
                    f"{p.desire} 생각을 했다. 하고 싶은 일은 선명한데, 통장 잔액은 아직 대답이 없다.")
        else:
            body = (f"오늘도 {p.occupation} 일을 했다. 손에 남은 냄새가 비누로도 바로 빠지지 않았다. "
                    f"{p.current_tension} {p.desire}을 포기할 생각은 없다. 다만 이번 달 지출을 다시 세어야 한다.")
        return {"date": day.isoformat(), "title": f"{day.month}월 {day.day}일", "body": body}

    def person_snapshot(self, person_id: str) -> dict:
        p = self.people[person_id]
        h = self.households[p.household_id]
        return {"person": asdict(p), "household": asdict(h),
                "ledger": [asdict(e) for e in self.ledger if e.person_id == person_id],
                "diary": list(self.diaries[person_id])}

    def save_jsonl(self, directory: str | Path) -> None:
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        datasets = {
            "people.jsonl": (asdict(p) for p in sorted(self.people.values(), key=lambda x: x.person_id)),
            "households.jsonl": (asdict(h) for h in sorted(self.households.values(), key=lambda x: x.household_id)),
            "ledger.jsonl": (asdict(e) for e in self.ledger),
            "diaries.jsonl": ({"person_id": pid, **entry} for pid in sorted(self.diaries) for entry in self.diaries[pid]),
        }
        for filename, rows in datasets.items():
            with (root / filename).open("w", encoding="utf-8") as stream:
                for row in rows:
                    stream.write(json.dumps(row, ensure_ascii=False) + "\\n")


def make_seed_person() -> tuple[Person, Household]:
    """One fictional seed citizen; all identifying details are synthetic."""
    person = Person(
        person_id="person-000001", household_id="household-000001",
        name="윤서진", birth_date="2003-04-17", education="전문대 졸업",
        occupation="동네 인쇄소 후가공 직원", employment_status="employed",
        monthly_wage=2_180_000, cash=620_000, personal_debt=1_400_000,
        desire="내년 봄까지 보증금 500만 원을 모아 혼자 살기",
        fear="아버지의 병원비가 다시 늘어 저축을 깨는 것",
        habit="매일 퇴근 후 영수증을 날짜별로 접어 둔다",
        current_tension="사장은 다음 달부터 토요일 근무를 늘리겠다고 했다.",
        relationships=["어머니: 반찬가게 오전 근무", "아버지: 치료 후 집에서 회복 중"],
        interests=["중고 카메라", "야간 버스 노선", "독립 생활비 계산"]
    )
    household = Household(
        household_id="household-000001", region_id="KR-INCHEON-UNSPECIFIED",
        household_type="부모와 성인 자녀 동거", members=[person.person_id],
        monthly_housing_cost=520_000, monthly_food_budget=680_000,
        monthly_utilities=190_000, debt=8_600_000, savings=300_000
    )
    return person, household
