from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

from .goals import GOALS
from .storage import SQLiteHistoryStore


def _has_final_consonant(value: str) -> bool:
    if not value:
        return False
    code = ord(value[-1])
    return 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 != 0


def _subject(value: str) -> str:
    return value + ("이" if _has_final_consonant(value) else "가")


def _topic(value: str) -> str:
    return value + ("은" if _has_final_consonant(value) else "는")


def _object(value: str) -> str:
    return value + ("을" if _has_final_consonant(value) else "를")


@dataclass
class Citizen:
    citizen_id: str
    name: str
    age: int
    occupation: str
    household_id: str
    cash: int
    daily_wage: int
    desire: str
    desire_cost: int
    fear: str
    savings: int = 0
    relationships: list[str] = field(default_factory=list)
    stress: int = 0
    progress: int = 0
    goal_status: str = "active"  # active | completed
    goal_history: list[dict] = field(default_factory=list)
    life_state: dict[str, bool | str] = field(default_factory=dict)
    goal_wait_days: int = 0
    day_index: int = 0
    cash_floor: int = 15_000
    support_willingness: int = 0  # 0..100: share of post-bill cash reserve offered to household members
    debt_balance: int = 0
    monthly_debt_payment: int = 0
    debt_interest_bps: int = 0  # monthly rate in basis points; synthetic input
    employment_status: str = "employed"  # employed | unemployed
    job_search_progress: int = 0
    job_search_threshold: int = 10  # successful search effort days; synthetic rule
    job_search_daily_cost: int = 0
    reemployment_daily_wage: int = 0
    reemployment_occupation: str = ""
    # Previous daily change rates; used to detect acceleration, not raw activity.
    momentum_state: dict[str, int] = field(default_factory=dict)


@dataclass
class Household:
    household_id: str
    members: list[str]
    shared_cash: int = 0
    monthly_rent: int = 0
    monthly_utilities: int = 0
    arrears: int = 0
    contribution_weights: dict[str, int] = field(default_factory=dict)


@dataclass
class LedgerLine:
    event_id: str
    day: str
    account: str
    amount: int
    memo: str


@dataclass
class SocialEvent:
    day: str
    actor_id: str
    kind: str
    target_id: str | None
    amount: int
    description: str


class SocialSimulation:
    """Small multi-agent daily simulation with explicit decisions and auditable transfers."""

    def __init__(self, citizens: list[Citizen], households: list[Household], seed: int = 19,
                 storage_path: str | Path | None = None, _resume: bool = False):
        self.citizens = {p.citizen_id: p for p in citizens}
        self.households = {h.household_id: h for h in households}
        if len(self.citizens) != len(citizens) or len(self.households) != len(households):
            raise ValueError("duplicate citizen or household id")
        membership_counts: dict[str, int] = {pid: 0 for pid in self.citizens}
        for household in self.households.values():
            if len(set(household.members)) != len(household.members):
                raise ValueError(f"duplicate member in household: {household.household_id}")
            for pid in household.members:
                if pid not in self.citizens:
                    raise ValueError(f"unknown household member: {pid}")
                membership_counts[pid] += 1
        for pid, count in membership_counts.items():
            if count != 1 or self.citizens[pid].household_id not in self.households or pid not in self.households[self.citizens[pid].household_id].members:
                raise ValueError(f"citizen must belong to exactly one declared household: {pid}")
        for p in self.citizens.values():
            if any(r not in self.citizens for r in p.relationships):
                raise ValueError(f"unknown relationship for {p.citizen_id}")
        for household in self.households.values():
            if household.shared_cash < 0 or household.arrears < 0:
                raise ValueError(f"negative household balance: {household.household_id}")
            if any(pid not in household.members for pid in household.contribution_weights):
                raise ValueError(f"contribution weight references non-member: {household.household_id}")
            if any(weight < 0 for weight in household.contribution_weights.values()):
                raise ValueError(f"negative contribution weight: {household.household_id}")
        for p in self.citizens.values():
            if p.cash < 0 or p.savings < 0 or p.cash_floor < 0 or p.debt_balance < 0 or p.monthly_debt_payment < 0 or p.debt_interest_bps < 0 or p.job_search_progress < 0 or p.job_search_threshold <= 0 or p.job_search_daily_cost < 0 or p.reemployment_daily_wage < 0:
                raise ValueError(f"negative financial or job-search state for {p.citizen_id}")
            if p.goal_status not in {"active", "completed"} or p.goal_wait_days < 0:
                raise ValueError(f"invalid goal lifecycle state for {p.citizen_id}")
            if p.goal_status == "active" and p.progress > p.desire_cost:
                raise ValueError(f"active goal progress exceeds target for {p.citizen_id}")
            if p.employment_status not in {"employed", "unemployed"}:
                raise ValueError(f"invalid employment status for {p.citizen_id}")
            if p.employment_status == "unemployed" and p.daily_wage != 0:
                raise ValueError(f"unemployed citizen cannot receive a wage: {p.citizen_id}")
            if not 0 <= p.support_willingness <= 100:
                raise ValueError(f"invalid support willingness for {p.citizen_id}")
        self.seed = seed
        self._event_ordinal = 0
        self.events: list[SocialEvent] = []
        self.ledger: list[LedgerLine] = []
        self.diaries: dict[str, list[dict[str, str]]] = {pid: [] for pid in self.citizens}
        # Hot-path indexes avoid rescanning the complete event and ledger histories.
        self._events_by_day_actor: dict[tuple[str, str], list[str]] = {}
        self._event_kinds_by_day_actor: dict[tuple[str, str], list[str]] = {}
        self._ledger_event_totals: dict[str, int] = {}
        self._unbalanced_ledger_events: set[str] = set()
        self._ordered_citizens = sorted(self.citizens.values(), key=lambda p: p.citizen_id)
        self.store = SQLiteHistoryStore(storage_path) if storage_path is not None else None
        if self.store is not None and self.store.last_day is not None and not _resume:
            self.store.close()
            raise ValueError("database already contains a run; use SocialSimulation.resume()")
        if self.store is not None and _resume and self.store.last_day is None:
            self.store.close()
            raise ValueError("cannot resume a database without a completed day")

    @classmethod
    def resume(cls, storage_path: str | Path, seed: int | None = None) -> "SocialSimulation":
        """Restore the latest committed citizen/household checkpoint from SQLite."""
        with SQLiteHistoryStore(storage_path) as store:
            citizens_data, households_data, saved_seed, last_day, event_ordinal = store.load_state()
        if last_day is None or not citizens_data or not households_data:
            raise ValueError("database has no committed simulation checkpoint")
        citizens = [Citizen(**row) for row in citizens_data]
        households = [Household(**row) for row in households_data]
        simulation = cls(citizens, households, seed=saved_seed if seed is None else seed,
                         storage_path=storage_path, _resume=True)
        simulation._event_ordinal = event_ordinal
        return simulation

    def run_from_checkpoint(self, days: int) -> None:
        if self.store is None or self.store.last_day is None:
            raise ValueError("run_from_checkpoint requires an existing SQLite checkpoint")
        if days < 0:
            raise ValueError("days must be non-negative")
        next_day = date.fromisoformat(self.store.last_day) + timedelta(days=1)
        self.run(next_day, days)

    def history_events(self, day: str | None = None, citizen_id: str | None = None) -> list[dict]:
        if self.store is None:
            return [asdict(event) for event in self.events
                    if (day is None or event.day == day)
                    and (citizen_id is None or event.actor_id == citizen_id)]
        return self.store.history_events(day=day, citizen_id=citizen_id)

    def history_ledger(self, day: str | None = None, event_id: str | None = None) -> list[dict]:
        if self.store is None:
            return [asdict(line) for line in self.ledger
                    if (day is None or line.day == day)
                    and (event_id is None or line.event_id == event_id)]
        return self.store.history_ledger(day=day, event_id=event_id)

    def history_diaries(self, citizen_id: str | None = None,
                        start_day: str | None = None, end_day: str | None = None) -> list[dict]:
        if self.store is None:
            rows = []
            for pid, entries in self.diaries.items():
                if citizen_id is not None and pid != citizen_id:
                    continue
                for entry in entries:
                    if start_day is not None and entry["date"] < start_day:
                        continue
                    if end_day is not None and entry["date"] > end_day:
                        continue
                    rows.append({"citizen_id": pid, **entry})
            rows.sort(key=lambda row: (row["date"], row["citizen_id"]))
            return rows
        return [
            {"citizen_id": row["citizen_id"], "date": row["day"],
             "title": row["title"], "body": row["body"]}
            for row in self.store.history_diaries(citizen_id, start_day, end_day)
        ]

    @property
    def population(self) -> int:
        return len(self.citizens)

    def assert_invariants(self, deep: bool = False) -> None:
        for person in self.citizens.values():
            if person.cash < 0 or person.savings < 0 or person.cash_floor < 0 or person.debt_balance < 0:
                raise AssertionError(f"negative citizen balance: {person.citizen_id}")
        for household in self.households.values():
            if household.shared_cash < 0 or household.arrears < 0:
                raise AssertionError(f"negative household balance: {household.household_id}")
        if self._unbalanced_ledger_events:
            details = {event_id: self._ledger_event_totals[event_id]
                       for event_id in sorted(self._unbalanced_ledger_events)}
            raise AssertionError(f"unbalanced ledger events: {details}")
        if deep:
            # Full historical audit is intentionally available for tests and checkpoints.
            audited: dict[str, int] = {}
            for line in self.ledger:
                audited[line.event_id] = audited.get(line.event_id, 0) + line.amount
            if audited != self._ledger_event_totals:
                raise AssertionError("ledger balance index does not match the full ledger")
            unbalanced = {event_id: amount for event_id, amount in audited.items() if amount}
            if unbalanced:
                raise AssertionError(f"unbalanced ledger events: {unbalanced}")
            if self.store is not None:
                self.store.audit_ledger()


    def _id(self, day: date, actor: str, kind: str, ordinal: int) -> str:
        raw = f"{self.seed}|{day}|{actor}|{kind}|{ordinal}"
        return hashlib.sha256(raw.encode()).hexdigest()[:20]

    def _post_ledger(self, lines: list[LedgerLine]) -> None:
        """Append ledger lines while maintaining an incremental balance index."""
        self.ledger.extend(lines)
        for line in lines:
            total = self._ledger_event_totals.get(line.event_id, 0) + line.amount
            self._ledger_event_totals[line.event_id] = total
            if total:
                self._unbalanced_ledger_events.add(line.event_id)
            else:
                self._unbalanced_ledger_events.discard(line.event_id)

    def _event(self, day: date, actor: Citizen, kind: str, target: Citizen | None,
               amount: int, description: str) -> None:
        day_key = day.isoformat()
        self.events.append(SocialEvent(day_key, actor.citizen_id, kind,
                                       target.citizen_id if target else None, amount, description))
        key = (day_key, actor.citizen_id)
        self._events_by_day_actor.setdefault(key, []).append(description)
        self._event_kinds_by_day_actor.setdefault(key, []).append(kind)
        self._event_ordinal += 1

    def _transfer(self, day: date, sender: Citizen, receiver: Citizen, amount: int, reason: str) -> None:
        if amount <= 0 or sender.cash < amount:
            raise ValueError("invalid or unaffordable transfer")
        event_id = self._id(day, sender.citizen_id, "transfer", self._event_ordinal)
        # Two-sided entries: sender credit and receiver debit sum to zero.
        self._post_ledger([
            LedgerLine(event_id, day.isoformat(), f"cash:{sender.citizen_id}", -amount, reason),
            LedgerLine(event_id, day.isoformat(), f"cash:{receiver.citizen_id}", amount, reason),
        ])
        sender.cash -= amount
        receiver.cash += amount
        self._event(day, sender, "help", receiver, amount,
                    f"{_subject(sender.name)} {receiver.name}에게 {amount:,}원을 보냈다.")
        self._event(day, receiver, "received_help", sender, amount,
                    f"{sender.name}에게서 생활비 {amount:,}원을 받았다.")

    def _household_shares(self, household: Household, due: int,
                          members: list[Citizen]) -> dict[str, int]:
        """Allocate a bill by agreed weights; default weights track earned income."""
        weights = {
            member.citizen_id: household.contribution_weights.get(
                member.citizen_id, max(0, member.daily_wage)
            )
            for member in members
        }
        total_weight = sum(weights.values())
        if total_weight == 0:
            # If nobody has earned income, split the attempted obligation equally
            # rather than silently treating the household bill as zero.
            weights = {member.citizen_id: 1 for member in members}
            total_weight = len(members)
        shares = {pid: (due * weight) // total_weight for pid, weight in weights.items()}
        remainder = due - sum(shares.values())
        ranked = sorted(
            (pid for pid, weight in weights.items() if weight > 0),
            key=lambda pid: (-weights[pid], pid),
        )
        for pid in ranked[:remainder]:
            shares[pid] += 1
        return shares

    def _settle_household(self, day: date, household: Household) -> None:
        due = household.monthly_rent + household.monthly_utilities + household.arrears
        if due <= 0:
            return
        members = [self.citizens[pid] for pid in sorted(household.members)]
        shares = self._household_shares(household, due, members)
        paid = household.shared_cash
        shortfalls: dict[str, int] = {}

        # First, each member meets their own agreed share. Support is considered
        # only after this pass, so a donor cannot neglect their own obligation.
        for member in members:
            expected = shares[member.citizen_id]
            available = max(0, member.cash - member.cash_floor)
            contribution = min(expected, available)
            if contribution:
                event_id = self._id(day, member.citizen_id, "household_contribution", self._event_ordinal)
                self._post_ledger([
                    LedgerLine(event_id, day.isoformat(), f"cash:{member.citizen_id}", -contribution, "가구 공동생활비 분담"),
                    LedgerLine(event_id, day.isoformat(), f"household:{household.household_id}", contribution, "가구 공동생활비 분담"),
                ])
                member.cash -= contribution
                household.shared_cash += contribution
                paid += contribution
            if expected == 0:
                self._event(day, member, "household_exempt", None, 0,
                    f"{_topic(member.name)} 가구의 소득분담 합의에 따라 이번 월세·공과금 부담에서 제외됐다.")
            elif contribution < expected:
                shortfalls[member.citizen_id] = expected - contribution
            else:
                self._event(day, member, "household_contribution", None, contribution,
                    f"{_topic(member.name)} 소득 비중에 따른 가구 월세·공과금 {contribution:,}원을 부담했다.")

        # Household members may voluntarily cover another member's shortfall.
        # Willingness is a personal trait, not an automatic redistribution rule.
        for donor in sorted(members, key=lambda p: (-p.support_willingness, p.citizen_id)):
            if donor.support_willingness <= 0 or donor.citizen_id in shortfalls:
                continue
            reserve = max(0, donor.cash - donor.cash_floor)
            budget = reserve * donor.support_willingness // 100
            if budget <= 0:
                continue
            for recipient_id in sorted(shortfalls):
                if recipient_id == donor.citizen_id or shortfalls[recipient_id] <= 0 or budget <= 0:
                    continue
                amount = min(budget, shortfalls[recipient_id])
                event_id = self._id(day, donor.citizen_id, "household_support", self._event_ordinal)
                recipient = self.citizens[recipient_id]
                self._post_ledger([
                    LedgerLine(event_id, day.isoformat(), f"cash:{donor.citizen_id}", -amount, "가족 월세·공과금 대신 부담"),
                    LedgerLine(event_id, day.isoformat(), f"household:{household.household_id}", amount, "가족 월세·공과금 대신 부담"),
                ])
                donor.cash -= amount
                household.shared_cash += amount
                paid += amount
                budget -= amount
                shortfalls[recipient_id] -= amount
                self._event(day, donor, "household_support", recipient, amount,
                    f"{_topic(donor.name)} {recipient.name}의 가구 분담 부족분 중 {amount:,}원을 대신 부담했다.")
                self._event(day, recipient, "received_household_support", donor, amount,
                    f"{_subject(donor.name)} 내 분담 부족분 {amount:,}원을 대신 냈다.")

        for member in members:
            shortage = shortfalls.get(member.citizen_id, 0)
            if shortage:
                member.stress = min(100, member.stress + 8)
                self._event(day, member, "household_shortfall", None, shortage,
                    f"{_topic(member.name)} 가구 분담 부족분 {shortage:,}원을 해결하지 못해 미납금이 남았다.")

        if household.shared_cash:
            event_id = self._id(day, household.household_id, "household_bills", self._event_ordinal)
            amount = household.shared_cash
            self._post_ledger([
                LedgerLine(event_id, day.isoformat(), f"household:{household.household_id}", -amount, "월세·공과금 납부"),
                LedgerLine(event_id, day.isoformat(), f"expense:household:{household.household_id}", amount, "월세·공과금 납부"),
            ])
            household.shared_cash = 0
        household.arrears = due - paid
        if household.arrears:
            for member in members:
                self._event(day, member, "household_arrears", None, household.arrears,
                    f"{household.household_id} 가구에 월세·공과금 미납 {household.arrears:,}원이 남았다.")


    def _settle_debt(self, day: date, person: Citizen) -> None:
        """Accrue monthly interest on the current balance, then pay above the cash floor."""
        if person.debt_balance <= 0:
            return
        interest = (person.debt_balance * person.debt_interest_bps + 9_999) // 10_000
        if interest:
            event_id = self._id(day, person.citizen_id, "debt_interest", self._event_ordinal)
            self._post_ledger([
                LedgerLine(event_id, day.isoformat(), f"expense:interest:{person.citizen_id}", interest, "월간 부채 이자"),
                LedgerLine(event_id, day.isoformat(), f"debt:{person.citizen_id}", -interest, "월간 부채 이자"),
            ])
            person.debt_balance += interest
            self._event(day, person, "debt_interest", None, interest,
                        f"{person.name}의 빚에 이번 달 이자 {interest:,}원이 붙었다.")
        scheduled = min(person.debt_balance, person.monthly_debt_payment)
        available = max(0, person.cash - person.cash_floor)
        payment = min(scheduled, available)
        if payment:
            event_id = self._id(day, person.citizen_id, "debt_payment", self._event_ordinal)
            self._post_ledger([
                LedgerLine(event_id, day.isoformat(), f"cash:{person.citizen_id}", -payment, "월간 부채 상환"),
                LedgerLine(event_id, day.isoformat(), f"debt:{person.citizen_id}", payment, "월간 부채 상환"),
            ])
            person.cash -= payment
            person.debt_balance -= payment
            self._event(day, person, "debt_payment", None, payment,
                        f"{_topic(person.name)} 빚을 갚는 데 {payment:,}원을 냈다.")
        unpaid = scheduled - payment
        if unpaid:
            person.stress = min(100, person.stress + 6)
            self._event(day, person, "debt_payment_shortfall", None, unpaid,
                        f"{_topic(person.name)} 상환 예정액 {unpaid:,}원을 내지 못했다. 빚은 그대로 남았다.")

    def lay_off(self, citizen_id: str, day: date, reason: str = "계약 종료") -> None:
        """Apply an explicit external job-loss event; no probability is fabricated."""
        person = self.citizens[citizen_id]
        if person.employment_status == "unemployed":
            raise ValueError(f"citizen is already unemployed: {citizen_id}")
        person.employment_status = "unemployed"
        person.daily_wage = 0
        person.job_search_progress = 0
        person.stress = min(100, person.stress + 12)
        self._event(day, person, "job_loss", None, 0,
                    f"{_topic(person.name)} {reason}으로 일을 잃었다. 다음 일자리부터 다시 찾아야 한다.")
        self.assert_invariants()

    def _search_for_work(self, day: date, person: Citizen) -> None:
        """A deterministic search effort advances only when its direct cost is affordable."""
        cost = person.job_search_daily_cost
        available = max(0, person.cash - person.cash_floor)
        if cost > available:
            person.stress = min(100, person.stress + 2)
            self._event(day, person, "job_search_blocked", None, cost,
                        f"{_topic(person.name)} 구직 교통·통신비 {cost:,}원을 마련하지 못해 오늘 지원을 미뤘다.")
            return
        if cost:
            event_id = self._id(day, person.citizen_id, "job_search_cost", self._event_ordinal)
            self._post_ledger([
                LedgerLine(event_id, day.isoformat(), f"cash:{person.citizen_id}", -cost, "구직 비용"),
                LedgerLine(event_id, day.isoformat(), f"expense:job_search:{person.citizen_id}", cost, "구직 비용"),
            ])
            person.cash -= cost
        person.job_search_progress += 1
        self._event(day, person, "job_search", None, cost,
                    f"{_topic(person.name)} 일자리를 알아보고 지원했다. 구직 진행 {person.job_search_progress}/{person.job_search_threshold}일.")
        if person.job_search_progress >= person.job_search_threshold:
            person.employment_status = "employed"
            person.daily_wage = person.reemployment_daily_wage
            if person.reemployment_occupation:
                person.occupation = person.reemployment_occupation
            self._event(day, person, "reemployment", None, person.daily_wage,
                        f"{_subject(person.name)} 새 일자리를 구했다. {person.occupation} 일을 시작하며 일급은 {person.daily_wage:,}원이다.")

    def _complete_goal(self, person: Citizen, day: date) -> None:
        """Close a funded goal once, record its cost, and apply a durable life-state change."""
        if person.goal_status != "active" or person.progress < person.desire_cost:
            return
        amount = person.desire_cost
        if person.savings < amount:
            raise ValueError(f"goal progress is not backed by savings: {person.citizen_id}")
        outcomes = {
            "c01": ("independent_housing_fund_ready", "독립 보증금 목표액을 마련했다. 실제 계약 전까지 보증금 자산으로 보관한다.", True),
            "c02": ("motorcycle_repaired", "오토바이 수리를 마쳐 다시 운행할 수 있게 됐다.", False),
            "c03": ("daughter_tuition_contribution_ready", "딸의 등록금에 보탤 돈을 마련했다.", False),
            "c04": ("utility_arrears_payment_ready", "밀린 공과금을 갚을 돈을 마련했다.", False),
            "c05": ("tuition_fund_ready", "등록금에 보탤 돈을 마련했다.", False),
            "c06": ("dental_treatment_funded", "치과 치료 예산을 마련했다.", False),
            "c07": ("moving_fund_ready", "이사 실행비를 마련했다.", False),
            "c08": ("work_laptop_funded", "업무용 노트북 교체 예산을 마련했다.", False),
            "c09": ("baking_course_funded", "제빵 실기 과정 수강료를 마련했다.", False),
            "c10": ("rent_arrears_payment_ready", "월세 체납 일부를 갚을 돈을 마련했다.", False),
        }
        state_key, description, retained_asset = outcomes.get(person.citizen_id, ("personal_goal_funded", f"{person.desire} 목표액을 마련했다.", False))
        event_id = self._id(day, person.citizen_id, "goal_completion", self._event_ordinal)
        debt_repayment_goal = person.desire == "밀린 빚 상환 여력 마련"
        emergency_fund_goal = person.desire == "생활비 비상금 마련"
        destination = (f"debt:{person.citizen_id}" if debt_repayment_goal else
                       f"asset:emergency_fund:{person.citizen_id}" if emergency_fund_goal else
                       f"asset:goal:{person.citizen_id}" if retained_asset else
                       f"expense:goal:{person.citizen_id}")
        memo = ("부채 상환" if debt_repayment_goal else
                "비상금 자산 적립" if emergency_fund_goal else
                "독립 보증금 자산 전환" if retained_asset else "목표 실행 비용")
        self._post_ledger([
            LedgerLine(event_id, day.isoformat(), f"savings:{person.citizen_id}", -amount, memo),
            LedgerLine(event_id, day.isoformat(), destination, amount, memo),
        ])
        person.savings -= amount
        if debt_repayment_goal:
            person.debt_balance -= amount
        if emergency_fund_goal:
            person.life_state["emergency_fund_ready"] = True
        person.goal_status = "completed"
        person.life_state[state_key] = True
        person.goal_history.append({"goal": person.desire, "target_amount": amount, "completed_on": day.isoformat(), "outcome": state_key, "retained_as_asset": retained_asset})
        person.goal_wait_days = person.day_index + 14
        self._event(day, person, "goal_completed", None, amount, description)
        if person.citizen_id == "c02" and person.desire == "오토바이 수리":
            self._execute_motorcycle_repair(person, day, amount)
        if person.citizen_id == "c01" and person.desire == "독립 이사 실행비 마련":
            self._execute_independent_move(person, day)

    def _execute_motorcycle_repair(self, person: Citizen, day: date, amount: int) -> None:
        """Apply the funded c02 repair as a durable vehicle-state transition."""
        if person.citizen_id != "c02" or person.life_state.get("motorcycle_operational"):
            return
        person.life_state["motorcycle_repaired"] = True
        person.life_state["motorcycle_operational"] = True
        person.life_state["motorcycle_repair_completed_on"] = day.isoformat()
        self._event(day, person, "motorcycle_repair", None, amount,
                    f"오토바이 수리를 마쳤다. 수리비 {amount:,}원을 지출했고 다시 운행할 수 있게 됐다.")

    def _execute_independent_move(self, person: Citizen, day: date) -> None:
        """Move c01 into a separately billed studio after deposit and moving costs are funded."""
        if person.citizen_id != "c01" or person.life_state.get("independent_move_completed"):
            return
        if not person.life_state.get("independent_housing_fund_ready"):
            raise ValueError("independent move requires a funded deposit")
        old_household = self.households[person.household_id]
        if person.citizen_id not in old_household.members:
            raise ValueError("citizen is not present in current household")
        new_id = "home-c01-independent"
        if new_id in self.households:
            raise ValueError("independent household already exists")
        deposit_event = self._id(day, person.citizen_id, "deposit_contract", self._event_ordinal)
        deposit_amount = person.goal_history[0]["target_amount"]
        self._post_ledger([
            LedgerLine(deposit_event, day.isoformat(), "asset:goal:c01", -deposit_amount, "임대보증금 계약 자산 대체"),
            LedgerLine(deposit_event, day.isoformat(), "asset:deposit:c01", deposit_amount, "임대보증금 계약 자산 대체"),
        ])
        old_household.members.remove(person.citizen_id)
        old_household.contribution_weights.pop(person.citizen_id, None)
        self.households[new_id] = Household(
            household_id=new_id, members=[person.citizen_id], monthly_rent=500_000,
            monthly_utilities=80_000, contribution_weights={person.citizen_id: max(1, person.daily_wage)},
        )
        person.household_id = new_id
        person.life_state["independent_move_completed"] = True
        person.life_state["independent_housing_fund_ready"] = False
        self._event(day, person, "housing_move", None, deposit_amount,
                    "보증금 계약을 마치고 독립 원룸으로 이사했다. 이제 월세 500,000원과 공과금 80,000원을 혼자 부담한다.")
        self._event(day, person, "household_change", None, 0,
                    "기존 가족 가구에서 분리됐다. 남은 가족의 월세 분담 구조도 달라졌다.")
    def _consider_follow_up_goal(self, person: Citizen, day: date) -> None:
        """Create a follow-up only when current hardship provides a concrete reason."""
        if person.goal_status != "completed" or person.day_index < person.goal_wait_days:
            return
        if person.citizen_id == "c01" and person.life_state.get("independent_housing_fund_ready") and not person.life_state.get("independent_move_completed"):
            person.desire = "독립 이사 실행비 마련"
            person.desire_cost = 300_000
            reason = "보증금은 모았지만 이사비와 초기 생활비가 없어 이사 실행비를 마련하기로 했다."
        elif person.debt_balance > 0 and person.stress >= 35:
            person.desire = "밀린 빚 상환 여력 마련"
            person.desire_cost = min(person.debt_balance, 300_000)
            reason = "부채와 스트레스가 계속돼 다음 목표가 생겼다."
        elif person.cash < max(50_000, person.cash_floor * 2) and person.stress >= 35:
            person.desire = "생활비 비상금 마련"
            person.desire_cost = 100_000
            reason = "생활비 여유가 부족해 비상금을 마련하기로 했다."
        else:
            return
        person.progress = 0
        person.goal_status = "active"
        person.goal_wait_days = person.day_index + 14
        self._event(day, person, "goal_created", None, person.desire_cost, reason)
    def _choose(self, person: Citizen, day: date) -> tuple[str, Citizen | None, int, str]:
        # Candidate scores depend on current state, not a fixed diary template.
        candidates: list[tuple[int, str, Citizen | None, int, str]] = []
        if person.goal_status == "active" and person.progress < person.desire_cost:
            candidates.append((min(100, 35 + person.stress // 2), "save", None, min(10_000, person.cash),
                               f"{_object(person.desire)} 위해 실제로 저축했다."))
        if person.relationships and person.cash >= 5_000:
            needy = min((self.citizens[r] for r in person.relationships),
                        key=lambda p: (p.cash, p.citizen_id))
            if needy.cash < 80_000:
                candidates.append((65 + min(20, (80_000 - needy.cash) // 4_000),
                                   "help", needy, min(5_000, person.cash // 4),
                                   f"{needy.name}의 잔액이 걱정돼 생활비를 보탰다."))
        if person.cash >= 25_000 and person.stress >= 20:
            candidates.append((min(90, 30 + person.stress), "rest", None, 8_000,
                               "퇴근 뒤 작은 휴식을 택했다."))
        if person.cash >= 40_000 and person.progress >= person.desire_cost:
            candidates.append((45, "hobby", None, 12_000,
                               "미뤄 둔 작은 취미 지출을 했다."))
        # Deterministic tie-break makes replay reproducible.
        candidates.sort(key=lambda x: (-x[0], x[1], x[2].citizen_id if x[2] else ""))
        if not candidates:
            return "defer", None, 0, "돈이 부족해 하고 싶은 일을 미뤘다."
        _, kind, target, amount, description = candidates[0]
        if kind == "help" and target is not None:
            amount = min(amount, person.cash)
        return kind, target, amount, description

    def advance_day(self, day: date) -> None:
        if self.store is not None and self.store.last_day is not None and day.isoformat() <= self.store.last_day:
            raise ValueError(f"day {day.isoformat()} is not after persisted day {self.store.last_day}")
        ordered_people = self._ordered_citizens
        day_start = {
            person.citizen_id: {
                "cash": person.cash, "stress": person.stress,
                "debt": person.debt_balance, "progress": person.progress,
            }
            for person in ordered_people
        }
        for person in ordered_people:
            self._consider_follow_up_goal(person, day)
            if day.weekday() < 5:
                if person.employment_status == "employed" and person.daily_wage:
                    event_id = self._id(day, person.citizen_id, "wage_payment", self._event_ordinal)
                    self._post_ledger([
                        LedgerLine(event_id, day.isoformat(), f"cash:{person.citizen_id}", person.daily_wage, "일급 지급"),
                        LedgerLine(event_id, day.isoformat(), f"income:wages:{person.citizen_id}", -person.daily_wage, "일급 지급"),
                    ])
                    person.cash += person.daily_wage
                    self._event(day, person, "work", None, person.daily_wage,
                                f"{_subject(person.name)} {person.occupation} 일을 하고 {person.daily_wage:,}원을 벌었다.")
                elif person.employment_status == "unemployed":
                    self._search_for_work(day, person)
        from calendar import monthrange
        if day.day == monthrange(day.year, day.month)[1]:
            for household in sorted(self.households.values(), key=lambda h: h.household_id):
                self._settle_household(day, household)
            for person in ordered_people:
                self._settle_debt(day, person)
        for person in ordered_people:
            person.day_index += 1
            food = 4_000 + (int(hashlib.sha256(f"{self.seed}:{person.citizen_id}:{day}".encode()).hexdigest()[:4], 16) % 3_001)
            if person.cash >= food:
                person.cash -= food
                person.stress = min(100, person.stress + 2)
                self._event(day, person, "meal", None, food, f"{_subject(person.name)} 식비 {food:,}원을 썼다.")
            else:
                person.stress = min(100, person.stress + 12)
                self._event(day, person, "shortage", None, 0, f"{_topic(person.name)} 식비가 부족했다.")
            kind, target, amount, description = self._choose(person, day)
            if kind == "help" and target is not None and amount:
                self._transfer(day, person, target, amount, "가족 생활비 이전")
            elif kind == "save" and amount and person.cash >= amount:
                event_id = self._id(day, person.citizen_id, "save", self._event_ordinal)
                self._post_ledger([
                    LedgerLine(event_id, day.isoformat(), f"cash:{person.citizen_id}", -amount, "목표 저축"),
                    LedgerLine(event_id, day.isoformat(), f"savings:{person.citizen_id}", amount, "목표 저축"),
                ])
                person.cash -= amount
                person.savings += amount
                person.progress += amount
                self._event(day, person, "save", None, amount,
                            f"{_subject(person.name)} {_object(person.desire)} 위해 {amount:,}원을 저축했다.")
                if person.progress >= person.desire_cost:
                    self._complete_goal(person, day)
            elif kind == "rest" and person.cash >= amount:
                person.cash -= amount
                person.stress = max(0, person.stress - 18)
                self._event(day, person, "rest", None, amount, description)
            elif kind == "hobby" and person.cash >= amount:
                person.cash -= amount
                self._event(day, person, "hobby", None, amount, description)
            else:
                self._event(day, person, "decision", None, 0, description)
        # Write narrative diaries only when the rate of life change accelerates,
        # crosses a crisis threshold, or a consequential event occurs.
        critical_events = {
            "shortage", "household_shortfall", "household_exempt",
            "household_contribution", "household_arrears", "debt_payment_shortfall",
            "job_loss", "job_search", "job_search_blocked", "reemployment",
            "goal_completed", "goal_created", "housing_move", "motorcycle_repair",
            "help", "received_help", "household_support", "received_household_support",
        }
        for person in ordered_people:
            pid = person.citizen_id
            before = day_start[pid]
            delta = {
                "cash": person.cash - before["cash"],
                "stress": person.stress - before["stress"],
                "debt": person.debt_balance - before["debt"],
                "progress": person.progress - before["progress"],
            }
            previous = person.momentum_state
            acceleration = {
                key: delta[key] - previous.get(f"velocity_{key}", 0)
                for key in delta
            }
            event_kinds = self._event_kinds_by_day_actor.get((day.isoformat(), pid), ())
            event_bonus = 60 if any(kind in critical_events for kind in event_kinds) else 0
            score = (
                min(30, abs(acceleration["cash"]) // 5_000)
                + min(30, abs(acceleration["stress"]) * 3)
                + min(20, abs(acceleration["debt"]) // 2_000)
                + min(20, abs(acceleration["progress"]) // 5_000)
                + event_bonus
            )
            person.momentum_state = {
                f"velocity_{key}": value for key, value in delta.items()
            }
            person.momentum_state["acceleration_score"] = score
            if score >= 12:
                descriptions = self._events_by_day_actor.get((day.isoformat(), pid), ())
                self.diaries[pid].append({
                    "date": day.isoformat(),
                    "title": f"{day.month}월 {day.day}일",
                    "body": " ".join(descriptions),
                })
        self.assert_invariants()
        if self.store is not None:
            self.store.commit_day(
                day.isoformat(), self.seed, self._event_ordinal,
                self.citizens.values(), self.households.values(),
                self.events, self.ledger,
                ((pid, entry) for pid, rows in self.diaries.items()
                 for entry in rows if entry["date"] == day.isoformat()),
            )
            # Durable history now lives in SQLite; keep only bounded working state in RAM.
            self.events.clear()
            self.ledger.clear()
            self.diaries = {pid: rows[-1:] for pid, rows in self.diaries.items()}
            self._events_by_day_actor.clear()
            self._event_kinds_by_day_actor.clear()
            self._ledger_event_totals.clear()
            self._unbalanced_ledger_events.clear()

    def run(self, start: date, days: int) -> None:
        if days < 0:
            raise ValueError("days must be non-negative")
        for offset in range(days):
            self.advance_day(start + timedelta(days=offset))

    def save_jsonl(self, directory: str | Path) -> None:
        root = Path(directory)
        root.mkdir(parents=True, exist_ok=True)
        event_rows = (self.store.iter_events() if self.store is not None
                      else (asdict(event) for event in self.events))
        ledger_rows = (self.store.iter_ledger() if self.store is not None
                       else (asdict(line) for line in self.ledger))
        diary_rows = (self.store.iter_diaries() if self.store is not None else
                      ({"citizen_id": pid, **entry} for pid in sorted(self.diaries)
                       for entry in self.diaries[pid]))
        if self.store is not None:
            diary_rows = ({"citizen_id": row["citizen_id"], "date": row["day"],
                           "title": row["title"], "body": row["body"]} for row in diary_rows)
        datasets = {
            "citizens.jsonl": (asdict(p) for p in sorted(self.citizens.values(), key=lambda x: x.citizen_id)),
            "households.jsonl": (asdict(h) for h in sorted(self.households.values(), key=lambda x: x.household_id)),
            "events.jsonl": event_rows,
            "ledger.jsonl": ledger_rows,
            "diaries.jsonl": diary_rows,
        }
        for filename, rows in datasets.items():
            with (root / filename).open("w", encoding="utf-8") as stream:
                for row in rows:
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def make_ten_citizens() -> tuple[list[Citizen], list[Household]]:
    # Ten deliberately distinct synthetic agents in three linked households.
    rows = [
        ("민서", 24, "편의점 야간근무", 58000, "독립 보증금 마련", 900000, 48),
        ("도윤", 27, "택배 상하차", 72000, "오토바이 수리", 320000, 63),
        ("정희", 51, "반찬가게 조리", 61000, "딸 학자금 보태기", 500000, 55),
        ("성호", 55, "대리운전", 0, "밀린 공과금 해결", 180000, 78),
        ("유나", 19, "대학생·주말 서빙", 35000, "등록금 마련", 700000, 35),
        ("태식", 43, "인쇄소 재단", 68000, "치과 치료비 마련", 260000, 71),
        ("은주", 41, "요양보호사", 64000, "이사 비용 마련", 400000, 52),
        ("준", 31, "프리랜서 번역", 45000, "노트북 교체", 220000, 44),
        ("수빈", 29, "빵집 제빵", 59000, "자격증 학원비", 300000, 39),
        ("기철", 67, "은퇴·간헐적 경비", 18000, "월세 연체 막기", 120000, 82),
    ]
    households = [
        Household("home-01", ["c01", "c03", "c04"], monthly_rent=420_000, monthly_utilities=110_000,
                  contribution_weights={"c01": 58, "c03": 61, "c04": 0}),
        Household("home-02", ["c02", "c05"], monthly_rent=360_000, monthly_utilities=90_000,
                  contribution_weights={"c02": 72, "c05": 35}),
        Household("home-03", ["c06", "c07", "c08", "c09", "c10"], monthly_rent=600_000, monthly_utilities=150_000,
                  contribution_weights={"c06": 68, "c07": 64, "c08": 45, "c09": 59, "c10": 18}),
    ]
    links = {
        "c01": ["c03"], "c02": ["c05"], "c03": ["c01", "c04"],
        "c04": ["c03"], "c05": ["c02"], "c06": ["c07"],
        "c07": ["c06", "c08"], "c08": ["c07"], "c09": ["c10"], "c10": ["c09"],
    }
    citizens = []
    # Synthetic debt profiles make repayment pressure observable in the monthly run.
    debt_profiles = {
        "c02": (320_000, 20_000, 150),
        "c04": (1_400_000, 35_000, 120),
        "c06": (180_000, 15_000, 80),
        "c10": (700_000, 18_000, 100),
    }
    for i, row in enumerate(rows, 1):
        name, age, job, wage, desire, target, stress = row
        citizen_id = f"c{i:02d}"
        home = "home-01" if i in (1, 3, 4) else "home-02" if i in (2, 5) else "home-03"
        debt_balance, monthly_payment, interest_bps = debt_profiles.get(citizen_id, (0, 0, 0))
        citizens.append(Citizen(
            citizen_id=citizen_id, name=name, age=age, occupation=job,
            household_id=home, cash=18_000 + i * 7_300, daily_wage=wage,
            desire=desire, desire_cost=GOALS[citizen_id].target_amount,
            fear="가족의 생활비와 자신의 계획이 충돌하는 것",
            relationships=links[citizen_id], stress=stress,
            support_willingness={"c01": 70, "c03": 25, "c06": 15, "c07": 60, "c09": 0}.get(citizen_id, 10),
            debt_balance=debt_balance, monthly_debt_payment=monthly_payment,
            debt_interest_bps=interest_bps,
        ))
    return citizens, households
