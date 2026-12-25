import tempfile
import unittest
from datetime import date
from pathlib import Path

from atlas_sim.social import LedgerLine, SocialSimulation, make_ten_citizens


class SocialSimulationTests(unittest.TestCase):
    # CI exercises the multi-agent engine on every project change.
    # Keep a regression assertion for each real state transition.
    def build(self):
        citizens, households = make_ten_citizens()
        return SocialSimulation(citizens, households, seed=23)

    def test_ten_distinct_agents_advance_and_write_diaries(self):
        sim = self.build()
        sim.run(date(2026, 12, 28), 3)
        self.assertEqual(sim.population, 10)
        self.assertEqual(len({p.name for p in sim.citizens.values()}), 10)
        self.assertTrue(all(p.day_index == 3 for p in sim.citizens.values()))
        self.assertLess(sum(len(rows) for rows in sim.diaries.values()), 30)
        self.assertGreater(len({row["body"] for rows in sim.diaries.values() for row in rows}), 0)

    def test_diaries_focus_on_acceleration_not_every_stable_day(self):
        sim = self.build()
        for person in sim.citizens.values():
            person.relationships = []
            person.goal_status = "completed"
            person.daily_wage = 0
            person.stress = 0
            person.cash = 1_000_000
        sim.advance_day(date(2026, 12, 28))
        self.assertEqual(sum(len(rows) for rows in sim.diaries.values()), 0)

        # A sudden stress reversal is an acceleration in the person's life state.
        sim.citizens["c01"].stress = 70
        sim.advance_day(date(2026, 12, 29))
        self.assertEqual(len(sim.diaries["c01"]), 1)
        self.assertIn("퇴근 뒤 작은 휴식", sim.diaries["c01"][0]["body"])
        self.assertTrue(all(len(rows) == 0 for pid, rows in sim.diaries.items() if pid != "c01"))

    def test_goal_saving_moves_cash_into_a_separate_balance(self):
        sim = self.build()
        # Isolate one agent's saving choice: no dependent relative and no rest pressure.
        saver = sim.citizens["c01"]
        saver.relationships = []
        saver.stress = 0
        sim.run(date(2026, 12, 28), 1)
        self.assertGreater(saver.savings, 0)
        for citizen in sim.citizens.values():
            self.assertGreaterEqual(citizen.cash, 0)
            self.assertGreaterEqual(citizen.savings, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)

    def test_family_transfers_are_balanced_and_change_both_people(self):
        sim = self.build()
        sender, receiver = sim.citizens["c01"], sim.citizens["c03"]
        before = sender.cash, receiver.cash
        sim._transfer(date(2026, 12, 28), sender, receiver, 5_000, "test")
        self.assertEqual(sender.cash, before[0] - 5_000)
        self.assertEqual(receiver.cash, before[1] + 5_000)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)
        self.assertEqual(len(sim.ledger), 2)

    def test_recipient_diary_records_received_family_support(self):
        sim = self.build()
        transfer_day = date(2026, 12, 28)
        sender, receiver = sim.citizens["c01"], sim.citizens["c04"]
        sim._transfer(transfer_day, sender, receiver, 5_000, "test support")
        sim.run(transfer_day, 1)
        recipient_diary = sim.diaries["c04"][0]["body"]
        self.assertIn("민서에게서 생활비 5,000원을 받았다.", recipient_diary)
        self.assertTrue(any(
            event.actor_id == "c04" and event.kind == "received_help"
            and event.target_id == "c01"
            for event in sim.events
        ))

    def test_household_pays_rent_and_utilities_with_balanced_ledger(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 120_000
        household.monthly_utilities = 30_000
        for pid in household.members:
            sim.citizens[pid].cash = 300_000
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        self.assertEqual(household.arrears, 0)
        self.assertEqual(household.shared_cash, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)
        self.assertTrue(any(
            event.kind == "household_contribution" and event.actor_id == "c01"
            for event in sim.events
        ))
        self.assertIn("소득 비중에 따른 가구 월세·공과금", sim.diaries["c01"][0]["body"])

    def test_household_contributions_follow_income_weights_and_protect_cash_floor(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 100_000
        household.monthly_utilities = 0
        household.contribution_weights = {"c01": 1, "c03": 3, "c04": 0}
        sim.citizens["c01"].cash = 40_000
        sim.citizens["c03"].cash = 100_000
        sim.citizens["c04"].cash = 100_000
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        paid = {
            line.account.removeprefix("cash:"): -line.amount
            for line in sim.ledger
            if line.memo == "가구 공동생활비 분담"
        }
        self.assertEqual(paid["c01"], 25_000)
        self.assertEqual(paid["c03"], 75_000)
        self.assertNotIn("c04", paid)
        self.assertTrue(any(
            event.actor_id == "c04" and event.kind == "household_exempt"
            for event in sim.events
        ))
        self.assertIn("부담에서 제외됐다", sim.diaries["c04"][0]["body"])
        self.assertGreaterEqual(sim.citizens["c01"].cash, sim.citizens["c01"].cash_floor)
        self.assertEqual(household.arrears, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)

    def test_household_shortfall_increases_stress_and_records_diary(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 300_000
        household.monthly_utilities = 90_000
        for pid in household.members:
            sim.citizens[pid].cash = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        before = sim.citizens["c01"].stress
        sim.run(date(2026, 12, 31), 1)
        self.assertGreater(sim.citizens["c01"].stress, before)
        self.assertIn("미납금이 남았다", sim.diaries["c01"][0]["body"])
        self.assertTrue(any(e.kind == "household_shortfall" for e in sim.events))
        self.assertGreater(household.arrears, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)

    def test_household_shortfall_becomes_arrears(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 300_000
        household.monthly_utilities = 90_000
        for pid in household.members:
            sim.citizens[pid].cash = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        self.assertGreater(household.arrears, 0)
        self.assertEqual(household.shared_cash, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)

    def test_household_arrears_roll_into_next_month_and_can_be_cleared(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 300_000
        household.monthly_utilities = 0
        household.contribution_weights = {pid: 1 for pid in household.members}
        for pid in household.members:
            person = sim.citizens[pid]
            person.cash = 0
            person.cash_floor = 0
            person.daily_wage = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        self.assertEqual(household.arrears, 300_000)
        for pid in household.members:
            sim.citizens[pid].cash = 300_000
        sim.run(date(2027, 1, 31), 1)
        self.assertEqual(household.arrears, 0)
        self.assertEqual(household.shared_cash, 0)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)
        self.assertTrue(all(sim.citizens[pid].cash >= 0 for pid in household.members))

    def test_willing_household_member_covers_part_of_relative_shortfall(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 100_000
        household.monthly_utilities = 0
        household.contribution_weights = {"c01": 1, "c03": 3, "c04": 0}
        donor, recipient, dependent = (sim.citizens[x] for x in ("c01", "c03", "c04"))
        donor.cash, donor.cash_floor, donor.support_willingness = 100_000, 15_000, 50
        recipient.cash, recipient.cash_floor, recipient.support_willingness = 40_000, 15_000, 0
        donor.daily_wage = recipient.daily_wage = dependent.daily_wage = 0
        dependent.cash = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        support = [e for e in sim.events if e.kind == "household_support"]
        received = [e for e in sim.events if e.kind == "received_household_support"]
        self.assertEqual(sum(e.amount for e in support), 30_000)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].actor_id, "c03")
        self.assertIn("민서가 내 분담 부족분 30,000원을 대신 냈다.", sim.diaries["c03"][0]["body"])
        self.assertGreaterEqual(donor.cash, donor.cash_floor)
        self.assertEqual(household.arrears, 20_000)
        self.assertEqual(sum(line.amount for line in sim.ledger), 0)
        self.assertTrue(all(sum(line.amount for line in sim.ledger if line.event_id == event_id) == 0
                            for event_id in {line.event_id for line in sim.ledger}))

    def test_unwilling_member_does_not_cover_relative_shortfall(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 100_000
        household.monthly_utilities = 0
        household.contribution_weights = {"c01": 1, "c03": 3, "c04": 0}
        donor, recipient = sim.citizens["c01"], sim.citizens["c03"]
        donor.cash, donor.cash_floor, donor.support_willingness = 100_000, 15_000, 0
        recipient.cash, recipient.cash_floor = 40_000, 15_000
        donor.daily_wage = recipient.daily_wage = sim.citizens["c04"].daily_wage = 0
        sim.citizens["c04"].support_willingness = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        self.assertFalse(any(e.kind == "household_support" for e in sim.events))
        self.assertEqual(household.arrears, 50_000)
        self.assertTrue(any(e.kind == "household_shortfall" and e.actor_id == "c03"
                            for e in sim.events))

    def test_support_never_spends_below_donor_cash_floor(self):
        sim = self.build()
        household = sim.households["home-01"]
        household.monthly_rent = 100_000
        household.monthly_utilities = 0
        household.contribution_weights = {"c01": 1, "c03": 3, "c04": 0}
        donor, recipient = sim.citizens["c01"], sim.citizens["c03"]
        donor.cash, donor.cash_floor, donor.support_willingness = 45_000, 15_000, 100
        recipient.cash, recipient.cash_floor = 0, 0
        donor.daily_wage = recipient.daily_wage = sim.citizens["c04"].daily_wage = 0
        sim.citizens["c04"].support_willingness = 0
        for other in ("home-02", "home-03"):
            sim.households[other].monthly_rent = 0
            sim.households[other].monthly_utilities = 0
        sim._settle_household(date(2026, 12, 31), household)
        self.assertGreaterEqual(donor.cash, donor.cash_floor)
        self.assertEqual(donor.cash, donor.cash_floor)
        self.assertEqual(sum(e.amount for e in sim.events if e.kind == "household_support"), 5_000)
        sim.assert_invariants()

    def test_support_willingness_must_be_between_zero_and_one_hundred(self):
        citizens, households = make_ten_citizens()
        citizens[0].support_willingness = 101
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)


    def test_monthly_debt_interest_and_payment_have_balanced_entries(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.cash, person.cash_floor, person.daily_wage = 100_000, 15_000, 0
        person.debt_balance, person.monthly_debt_payment, person.debt_interest_bps = 100_000, 20_000, 100
        sim._settle_debt(date(2026, 12, 31), person)
        self.assertEqual(person.debt_balance, 81_000)
        self.assertEqual(person.cash, 80_000)
        self.assertTrue(any(e.kind == "debt_interest" and e.amount == 1_000 for e in sim.events))
        self.assertTrue(any(e.kind == "debt_payment" and e.amount == 20_000 for e in sim.events))
        sim.assert_invariants()

    def test_debt_payment_respects_cash_floor_and_records_shortfall(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.cash, person.cash_floor, person.debt_balance = 25_000, 15_000, 80_000
        person.monthly_debt_payment, person.debt_interest_bps = 30_000, 0
        before = person.stress
        sim._settle_debt(date(2026, 12, 31), person)
        self.assertEqual(person.cash, 15_000)
        self.assertEqual(person.debt_balance, 70_000)
        self.assertGreater(person.stress, before)
        self.assertTrue(any(e.kind == "debt_payment_shortfall" and e.amount == 20_000 for e in sim.events))
        sim.assert_invariants()

    def test_zero_balance_and_final_partial_payment(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.debt_balance, person.monthly_debt_payment = 0, 50_000
        sim._settle_debt(date(2026, 12, 31), person)
        self.assertFalse(sim.events)
        person.debt_balance, person.monthly_debt_payment = 10_000, 50_000
        person.cash, person.cash_floor, person.debt_interest_bps = 100_000, 15_000, 0
        sim._settle_debt(date(2026, 12, 31), person)
        self.assertEqual(person.debt_balance, 0)
        self.assertTrue(any(e.kind == "debt_payment" and e.amount == 10_000 for e in sim.events))
        sim.assert_invariants()

    def test_debt_settlement_replays_deterministically(self):
        a, b = self.build(), self.build()
        for sim in (a, b):
            p = sim.citizens["c01"]
            p.debt_balance, p.monthly_debt_payment, p.debt_interest_bps = 123_456, 12_000, 75
            p.daily_wage = 0
            sim.run(date(2026, 12, 31), 1)
        self.assertEqual(a.citizens["c01"].debt_balance, b.citizens["c01"].debt_balance)
        self.assertEqual(a.ledger, b.ledger)
        self.assertEqual(a.diaries, b.diaries)

    def test_negative_debt_parameters_are_rejected(self):
        citizens, households = make_ten_citizens()
        citizens[0].debt_balance = -1
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)
        citizens, households = make_ten_citizens()
        citizens[0].monthly_debt_payment = -1
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)
        citizens, households = make_ten_citizens()
        citizens[0].debt_interest_bps = -1
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)

    def test_month_end_run_applies_debt_after_household_settlement(self):
        sim = self.build()
        person = sim.citizens["c02"]
        person.cash = 300_000
        person.daily_wage = 0
        person.cash_floor = 15_000
        person.debt_balance = 100_000
        person.monthly_debt_payment = 25_000
        person.debt_interest_bps = 0
        for household in sim.households.values():
            household.monthly_rent = 0
            household.monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        self.assertEqual(person.debt_balance, 75_000)
        self.assertTrue(any(e.kind == "debt_payment" and e.actor_id == "c02" for e in sim.events))
        self.assertIn("빚을 갚는 데 25,000원을 냈다.", sim.diaries["c02"][0]["body"])
        sim.assert_invariants()

    def test_monthly_interest_rounds_up_to_whole_won(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.debt_balance = 1
        person.debt_interest_bps = 1
        person.monthly_debt_payment = 0
        sim._settle_debt(date(2026, 12, 31), person)
        self.assertEqual(person.debt_balance, 2)
        self.assertTrue(any(e.kind == "debt_interest" and e.amount == 1 for e in sim.events))
        sim.assert_invariants()

    def test_diary_uses_correct_korean_particles_for_final_consonants(self):
        sim = self.build()
        person = sim.citizens["c02"]
        person.cash, person.cash_floor = 100_000, 0
        person.daily_wage = 0
        person.debt_balance = 0
        person.relationships = []
        person.progress = 0
        person.desire_cost = 1
        person.stress = 0
        sim.run(date(2026, 12, 28), 1)
        body = sim.diaries["c02"][0]["body"]
        self.assertIn("도윤이 오토바이 수리를 위해 10,000원을 저축했다.", body)
        self.assertNotIn("도윤가", body)
        self.assertNotIn("오토바이 수리을", body)

    def test_diary_uses_topic_particle_for_debt_shortfall(self):
        sim = self.build()
        person = sim.citizens["c02"]
        person.cash, person.cash_floor = 15_000, 15_000
        person.daily_wage = 0
        person.debt_balance = 100_000
        person.monthly_debt_payment = 30_000
        person.debt_interest_bps = 0
        for household in sim.households.values():
            household.monthly_rent = 0
            household.monthly_utilities = 0
        sim.run(date(2026, 12, 31), 1)
        body = sim.diaries["c02"][0]["body"]
        self.assertIn("도윤은 상환 예정액 30,000원을 내지 못했다.", body)
        self.assertNotIn("도윤는", body)

    def test_daily_wages_post_balanced_payroll_entries(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.cash = 100_000
        person.daily_wage = 50_000
        person.relationships = []
        person.progress = person.desire_cost
        person.stress = 0
        before = person.cash
        sim.advance_day(date(2026, 12, 28))
        wage_lines = [line for line in sim.ledger if line.memo == "일급 지급" and line.account in {"cash:c01", "income:wages:c01"}]
        self.assertEqual(len(wage_lines), 2)
        self.assertEqual(sum(line.amount for line in wage_lines), 0)
        self.assertEqual(sum(line.amount for line in wage_lines if line.account == "cash:c01"), 50_000)
        food = next(e.amount for e in sim.events if e.kind == "meal" and e.actor_id == "c01")
        hobby = sum(e.amount for e in sim.events if e.kind == "hobby" and e.actor_id == "c01")
        self.assertEqual(person.cash, before + 50_000 - food - hobby)
        self.assertTrue(any(e.kind == "work" and e.amount == 50_000 for e in sim.events))
        sim.assert_invariants()

    def test_weekend_has_no_daily_wage_payment(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.cash = 100_000
        person.daily_wage = 50_000
        sim.advance_day(date(2026, 12, 27))
        self.assertFalse(any(line.memo == "일급 지급" for line in sim.ledger))
        self.assertFalse(any(e.kind == "work" and e.actor_id == "c01" for e in sim.events))

    def test_layoff_stops_wages_and_records_stress_and_diary(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.daily_wage = 50_000
        before = person.cash
        sim.lay_off("c01", date(2026, 12, 28), "매장 폐점")
        sim.advance_day(date(2026, 12, 28))
        self.assertEqual(person.employment_status, "unemployed")
        self.assertEqual(person.daily_wage, 0)
        self.assertFalse(any(e.kind == "work" and e.actor_id == "c01" and e.day == "2026-12-28" for e in sim.events))
        self.assertTrue(any(e.kind == "job_loss" for e in sim.events))
        self.assertTrue(any(e.kind == "job_search" for e in sim.events))
        self.assertIn("일을 잃었다", sim.diaries["c01"][0]["body"])
        self.assertGreaterEqual(person.stress, 0)

    def test_job_search_cost_blocks_progress_without_cash_above_floor(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.employment_status, person.daily_wage = "unemployed", 0
        person.cash, person.cash_floor = 15_000, 15_000
        person.job_search_daily_cost = 2_000
        sim._search_for_work(date(2026, 12, 28), person)
        self.assertEqual(person.job_search_progress, 0)
        self.assertTrue(any(e.kind == "job_search_blocked" for e in sim.events))
        self.assertEqual(person.cash, 15_000)
        sim.assert_invariants()

    def test_successful_search_reemploys_on_threshold_and_wage_starts_next_workday(self):
        sim = self.build()
        person = sim.citizens["c01"]
        person.employment_status, person.daily_wage = "unemployed", 0
        person.cash, person.cash_floor = 100_000, 0
        person.job_search_threshold = 2
        person.job_search_daily_cost = 1_000
        person.reemployment_daily_wage = 33_000
        person.reemployment_occupation = "창고 분류"
        sim.advance_day(date(2026, 12, 28))
        self.assertEqual(person.employment_status, "unemployed")
        sim.advance_day(date(2026, 12, 29))
        self.assertEqual(person.employment_status, "employed")
        self.assertEqual(person.daily_wage, 33_000)
        self.assertEqual(person.occupation, "창고 분류")
        self.assertTrue(any(e.kind == "reemployment" for e in sim.events))
        sim.advance_day(date(2026, 12, 30))
        self.assertTrue(any(e.kind == "work" and e.actor_id == "c01" and e.amount == 33_000 and e.day == "2026-12-30" for e in sim.events))
        sim.assert_invariants()

    def test_invalid_employment_state_and_unemployed_wage_are_rejected(self):
        citizens, households = make_ten_citizens()
        citizens[0].employment_status = "suspended"
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)
        citizens, households = make_ten_citizens()
        citizens[0].employment_status, citizens[0].daily_wage = "unemployed", 1
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)

    def test_unaffordable_transfer_is_atomic(self):
        sim = self.build()
        sender, receiver = sim.citizens["c01"], sim.citizens["c03"]
        before = sender.cash, receiver.cash, len(sim.ledger)
        with self.assertRaises(ValueError):
            sim._transfer(date(2026, 12, 28), sender, receiver, sender.cash + 1, "too much")
        self.assertEqual((sender.cash, receiver.cash, len(sim.ledger)), before)

    def test_replay_is_deterministic(self):
        a, b = self.build(), self.build()
        a.run(date(2026, 12, 28), 5)
        b.run(date(2026, 12, 28), 5)
        self.assertEqual(a.diaries, b.diaries)
        self.assertEqual(a.ledger, b.ledger)

    def test_every_ledger_event_balances_individually(self):
        sim = self.build()
        sim.run(date(2026, 12, 28), 7)
        sim.assert_invariants()
        totals = {}
        for line in sim.ledger:
            totals[line.event_id] = totals.get(line.event_id, 0) + line.amount
        self.assertTrue(totals)
        self.assertTrue(all(total == 0 for total in totals.values()))
        self.assertTrue(all(p.cash >= 0 and p.savings >= 0 for p in sim.citizens.values()))
        self.assertTrue(all(h.shared_cash >= 0 and h.arrears >= 0 for h in sim.households.values()))
        sim.assert_invariants(deep=True)

    def test_invalid_household_membership_is_rejected(self):
        citizens, households = make_ten_citizens()
        households[0].members.append("c02")
        with self.assertRaises(ValueError):
            SocialSimulation(citizens, households)

    def test_jsonl_persists_population_events_and_diaries(self):
        sim = self.build()
        sim.run(date(2026, 12, 28), 2)
        with tempfile.TemporaryDirectory() as tmp:
            sim.save_jsonl(tmp)
            self.assertEqual(len((Path(tmp) / "citizens.jsonl").read_text().splitlines()), 10)
            self.assertGreater(len((Path(tmp) / "events.jsonl").read_text().splitlines()), 10)
            expected_diaries = sum(len(rows) for rows in sim.diaries.values())
            exported_diaries = len((Path(tmp) / "diaries.jsonl").read_text(encoding="utf-8").splitlines())
            self.assertGreater(expected_diaries, 0)
            self.assertEqual(exported_diaries, expected_diaries)



    def test_event_index_preserves_pre_day_events_and_diary_order(self):
        sim = self.build()
        day = date(2026, 12, 28)
        sim.lay_off("c01", day, "현장 계약 종료")
        sim.advance_day(day)
        self.assertTrue(sim.diaries["c01"][-1]["body"].startswith(
            "민서는 현장 계약 종료으로 일을 잃었다."
        ))
        for citizen_id in sim.diaries:
            indexed = sim._events_by_day_actor.get((day.isoformat(), citizen_id), [])
            expected_index = [
                event.description for event in sim.events
                if event.day == day.isoformat() and event.actor_id == citizen_id
            ]
            self.assertEqual(indexed, expected_index)

    def test_incremental_ledger_index_matches_full_audit(self):
        sim = self.build()
        sim.run(date(2026, 12, 28), 5)
        recomputed = {}
        for line in sim.ledger:
            recomputed[line.event_id] = recomputed.get(line.event_id, 0) + line.amount
        self.assertEqual(sim._ledger_event_totals, recomputed)
        self.assertFalse(sim._unbalanced_ledger_events)
        sim.assert_invariants(deep=True)

    def test_incremental_ledger_index_rejects_unbalanced_post(self):
        sim = self.build()
        sim._post_ledger([
            # A deliberately incomplete journal event must fail the fast invariant check.
            LedgerLine(
                "broken-event", "2026-12-28", "cash:c01", -1, "test"
            )
        ])
        with self.assertRaises(AssertionError):
            sim.assert_invariants()



    def test_sqlite_history_bounds_ram_and_preserves_queryable_history(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "social.sqlite3"
            citizens, households = make_ten_citizens()
            sim = SocialSimulation(citizens, households, seed=23, storage_path=database)
            sim.run(date(2026, 12, 1), 5)

            self.assertEqual(sim.events, [])
            self.assertEqual(sim.ledger, [])
            self.assertTrue(all(len(rows) <= 1 for rows in sim.diaries.values()))
            counts = sim.store.counts()
            self.assertEqual(counts["citizens"], 10)
            self.assertEqual(counts["households"], 3)
            self.assertGreater(counts["diaries"], 0)
            self.assertLess(counts["diaries"], 50)
            self.assertGreater(counts["events"], 0)
            self.assertGreater(counts["ledger"], 0)
            self.assertGreaterEqual(len(sim.history_diaries("c01")), 1)
            self.assertLessEqual(len(sim.history_diaries("c01")), 5)
            self.assertTrue(sim.history_events(day="2026-12-01", citizen_id="c01"))
            self.assertTrue(sim.history_ledger(day="2026-12-01"))
            sim.assert_invariants(deep=True)
            sim.store.close()

    def test_sqlite_checkpoint_resumes_and_continues_next_day(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "resume.sqlite3"
            citizens, households = make_ten_citizens()
            first = SocialSimulation(citizens, households, seed=31, storage_path=database)
            first.run(date(2026, 12, 1), 2)

            memory_citizens, memory_households = make_ten_citizens()
            memory_run = SocialSimulation(memory_citizens, memory_households, seed=31)
            memory_run.run(date(2026, 12, 1), 4)
            before = {
                pid: (person.cash, person.savings, person.debt_balance, person.day_index)
                for pid, person in first.citizens.items()
            }
            first.store.close()

            resumed = SocialSimulation.resume(database)
            after = {
                pid: (person.cash, person.savings, person.debt_balance, person.day_index)
                for pid, person in resumed.citizens.items()
            }
            self.assertEqual(after, before)
            resumed.run_from_checkpoint(2)
            self.assertEqual(resumed.store.last_day, "2026-12-04")
            self.assertEqual(
                len(resumed.history_diaries("c01")),
                len(memory_run.history_diaries("c01")),
            )
            self.assertEqual(resumed.citizens["c01"].day_index, 4)
            resumed.assert_invariants(deep=True)
            resumed.store.close()

    def test_resumed_run_matches_uninterrupted_run_and_event_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "deterministic.sqlite3"
            memory_citizens, memory_households = make_ten_citizens()
            memory_run = SocialSimulation(memory_citizens, memory_households, seed=37)
            memory_run.run(date(2026, 12, 1), 4)

            stored_citizens, stored_households = make_ten_citizens()
            stored_run = SocialSimulation(
                stored_citizens, stored_households, seed=37, storage_path=database
            )
            stored_run.run(date(2026, 12, 1), 2)
            stored_run.store.close()

            resumed = SocialSimulation.resume(database)
            resumed.run_from_checkpoint(2)
            self.assertEqual(
                resumed.history_events(), memory_run.history_events()
            )
            self.assertEqual(
                resumed.history_ledger(), memory_run.history_ledger()
            )
            self.assertEqual(
                resumed.history_diaries(), memory_run.history_diaries()
            )
            self.assertEqual(
                {pid: vars(person) for pid, person in resumed.citizens.items()},
                {pid: vars(person) for pid, person in memory_run.citizens.items()},
            )
            resumed.store.close()

    def test_sqlite_rejects_replayed_day_before_changing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "replay.sqlite3"
            citizens, households = make_ten_citizens()
            sim = SocialSimulation(citizens, households, storage_path=database)
            day = date(2026, 12, 1)
            sim.advance_day(day)
            cash_before = {pid: person.cash for pid, person in sim.citizens.items()}
            with self.assertRaises(ValueError):
                sim.advance_day(day)
            self.assertEqual(
                {pid: person.cash for pid, person in sim.citizens.items()}, cash_before
            )
            sim.store.close()

    def test_sqlite_jsonl_export_contains_full_persisted_history(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "export.sqlite3"
            citizens, households = make_ten_citizens()
            sim = SocialSimulation(citizens, households, storage_path=database)
            sim.run(date(2026, 12, 1), 3)
            output = Path(directory) / "jsonl"
            sim.save_jsonl(output)
            with (output / "diaries.jsonl").open(encoding="utf-8") as stream:
                exported_diaries = sum(1 for _ in stream)
            self.assertEqual(exported_diaries, len(sim.history_diaries()))
            with (output / "events.jsonl").open(encoding="utf-8") as stream:
                exported_events = sum(1 for _ in stream)
            self.assertEqual(exported_events, len(sim.history_events()))
            sim.store.close()


class GoalLifecycleTests(unittest.TestCase):
    def build(self):
        citizens, households = make_ten_citizens()
        sim = SocialSimulation(citizens, households, seed=41)
        person = sim.citizens['c01']
        person.cash, person.cash_floor, person.daily_wage, person.relationships = 20_000, 0, 0, []
        person.savings = person.desire_cost
        person.progress = person.desire_cost
        return sim, person

    def test_completion_records_history_and_asset_once(self):
        sim, person = self.build()
        sim._complete_goal(person, date(2026, 12, 25))
        self.assertEqual(person.goal_status, 'completed')
        self.assertEqual(len(person.goal_history), 1)
        self.assertTrue(person.life_state['independent_housing_fund_ready'])
        self.assertEqual(person.savings, 0)
        self.assertTrue(any(line.account == 'asset:goal:c01' and line.amount == person.desire_cost for line in sim.ledger))
        sim._complete_goal(person, date(2026, 12, 26))
        self.assertEqual(len(person.goal_history), 1)
        sim.assert_invariants()

    def test_non_deposit_goal_becomes_execution_expense(self):
        citizens, households = make_ten_citizens()
        sim = SocialSimulation(citizens, households, seed=42)
        person = sim.citizens['c02']
        person.savings = person.desire_cost
        person.progress = person.desire_cost
        sim._complete_goal(person, date(2026, 12, 25))
        self.assertTrue(person.life_state['motorcycle_repaired'])
        self.assertTrue(person.life_state['motorcycle_operational'])
        self.assertEqual(person.life_state['motorcycle_repair_completed_on'], '2026-12-25')
        self.assertTrue(any(event.kind == 'motorcycle_repair' and event.actor_id == 'c02' and event.amount == 320_000 for event in sim.events))
        self.assertTrue(any(line.account == 'expense:goal:c02' for line in sim.ledger))
        self.assertEqual(person.savings, 0)
        self.assertEqual(person.occupation, '택배 상하차')
        self.assertEqual(person.daily_wage, 72_000)
        sim._complete_goal(person, date(2026, 12, 26))
        self.assertEqual(sum(event.kind == 'motorcycle_repair' for event in sim.events), 1)
        sim.assert_invariants()

    def test_follow_up_requires_wait_and_hardship(self):
        sim, person = self.build()
        person.goal_status, person.goal_wait_days = 'completed', 10
        person.day_index, person.debt_balance, person.stress = 9, 200_000, 60
        sim._consider_follow_up_goal(person, date(2026, 12, 25))
        self.assertEqual(person.goal_status, 'completed')
        person.day_index = 10
        sim._consider_follow_up_goal(person, date(2026, 12, 26))
        self.assertEqual(person.goal_status, 'active')
        self.assertEqual(person.desire, '밀린 빚 상환 여력 마련')
        self.assertEqual(person.desire_cost, 200_000)
        self.assertTrue(any(e.kind == 'goal_created' for e in sim.events))

    def test_debt_follow_up_goal_reduces_debt_when_completed(self):
        citizens, households = make_ten_citizens()
        sim = SocialSimulation(citizens, households, seed=43)
        person = sim.citizens["c04"]
        person.desire = "밀린 빚 상환 여력 마련"
        person.desire_cost = 100_000
        person.progress = 100_000
        person.savings = 100_000
        before = person.debt_balance
        sim._complete_goal(person, date(2026, 12, 25))
        self.assertEqual(person.debt_balance, before - 100_000)
        self.assertTrue(any(line.account == "debt:c04" and line.amount == 100_000 for line in sim.ledger))
        sim.assert_invariants()

    def test_independent_housing_goal_leads_to_real_household_move(self):
        citizens, households = make_ten_citizens()
        sim = SocialSimulation(citizens, households, seed=44)
        person = sim.citizens["c01"]
        person.savings = person.desire_cost
        person.progress = person.desire_cost
        sim._complete_goal(person, date(2026, 12, 25))
        self.assertTrue(person.life_state["independent_housing_fund_ready"])
        self.assertEqual(person.household_id, "home-01")
        person.day_index = person.goal_wait_days
        sim._consider_follow_up_goal(person, date(2027, 1, 8))
        self.assertEqual(person.desire, "독립 이사 실행비 마련")
        self.assertEqual(person.desire_cost, 300_000)
        person.savings = person.desire_cost
        person.progress = person.desire_cost
        sim._complete_goal(person, date(2027, 1, 9))
        self.assertEqual(person.household_id, "home-c01-independent")
        self.assertNotIn("c01", sim.households["home-01"].members)
        new_home = sim.households["home-c01-independent"]
        self.assertEqual(new_home.members, ["c01"])
        self.assertEqual(new_home.monthly_rent, 500_000)
        self.assertEqual(new_home.monthly_utilities, 80_000)
        self.assertTrue(person.life_state["independent_move_completed"])
        self.assertTrue(any(e.kind == "housing_move" for e in sim.events))
        self.assertTrue(any(line.account == "asset:deposit:c01" and line.amount == 10_000_000 for line in sim.ledger))
        sim.assert_invariants()
    def test_no_hardship_means_no_replacement_goal(self):
        sim, person = self.build()
        person.goal_status, person.goal_wait_days, person.day_index = 'completed', 0, 20
        person.cash, person.stress, person.debt_balance = 500_000, 10, 0
        sim._consider_follow_up_goal(person, date(2026, 12, 25))
        self.assertEqual(person.goal_status, 'completed')
        self.assertEqual(person.desire, '독립 보증금 마련')

if __name__ == "__main__":
    unittest.main()
