from datetime import date
from pathlib import Path

from atlas_sim.social import SocialSimulation, make_ten_citizens


def main() -> None:
    citizens, households = make_ten_citizens()
    simulation = SocialSimulation(citizens, households, seed=23)
    start = date(2026, 12, 1)
    days = 31
    simulation.run(start, days)
    output = Path("runs/ten-agent")
    simulation.save_jsonl(output)

    report = [
        "# 10인 사회 시뮬레이션 실행 보고서",
        "",
        f"- 기간: {start.isoformat()} ~ {(date.fromordinal(start.toordinal() + days - 1)).isoformat()}",
        f"- 시민: {simulation.population}명",
        f"- 가구: {len(simulation.households)}개",
        f"- 사건: {len(simulation.events)}건",
        f"- 원장 행: {len(simulation.ledger)}줄",
        "",
        "## 가구 결산",
        "",
    ]
    for household in sorted(simulation.households.values(), key=lambda h: h.household_id):
        report.append(
            f"- {household.household_id}: 월세 {household.monthly_rent:,}원, "
            f"공과금 {household.monthly_utilities:,}원, 미납 {household.arrears:,}원"
        )
    report.extend(["", "## 시민별 결산 및 2026-12-31 일기", ""])
    for citizen in sorted(simulation.citizens.values(), key=lambda p: p.citizen_id):
        entries = {entry["date"]: entry for entry in simulation.diaries[citizen.citizen_id]}
        diary = entries.get("2026-12-31") or next(reversed(list(entries.values())))
        report.extend([
            f"### {citizen.citizen_id} {citizen.name}",
            f"- 고용: {citizen.employment_status} / 직업: {citizen.occupation} / 일급: {citizen.daily_wage:,}원",
            f"- 현금: {citizen.cash:,}원 / 저축: {citizen.savings:,}원 / 부채: {citizen.debt_balance:,}원 / 스트레스: {citizen.stress}",
            "",
            diary["body"],
            "",
        ])
    (output / "summary.md").write_text("\n".join(report), encoding="utf-8")

    print(f"population={simulation.population}")
    print(f"days={len(next(iter(simulation.diaries.values())))}")
    print(f"events={len(simulation.events)}")
    print(f"ledger_lines={len(simulation.ledger)}")
    print("households:")
    for household in sorted(simulation.households.values(), key=lambda h: h.household_id):
        print(
            f"{household.household_id}: rent={household.monthly_rent} "
            f"utilities={household.monthly_utilities} arrears={household.arrears} "
            f"shared_cash={household.shared_cash}"
        )
    print("citizens:")
    for citizen in sorted(simulation.citizens.values(), key=lambda p: p.citizen_id):
        print(f"{citizen.citizen_id} {citizen.name}: cash={citizen.cash} savings={citizen.savings} debt={citizen.debt_balance} stress={citizen.stress}")
        print(simulation.diaries[citizen.citizen_id][-1]["body"])


if __name__ == "__main__":
    main()
