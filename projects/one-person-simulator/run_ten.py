from datetime import date
from pathlib import Path

from atlas_sim.social import SocialSimulation, make_ten_citizens


def main() -> None:
    citizens, households = make_ten_citizens()
    simulation = SocialSimulation(citizens, households, seed=23)
    simulation.run(date(2026, 12, 28), 7)
    output = Path("runs/ten-agent")
    simulation.save_jsonl(output)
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
        print(f"{citizen.citizen_id} {citizen.name}: cash={citizen.cash} savings={citizen.savings} stress={citizen.stress}")
        print(simulation.diaries[citizen.citizen_id][-1]["body"])


if __name__ == "__main__":
    main()
