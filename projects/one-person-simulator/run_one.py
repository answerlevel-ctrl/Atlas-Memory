from datetime import date
from atlas_sim.engine import Simulation, make_seed_person

person, household = make_seed_person()
sim = Simulation([person], [household], seed=11)
sim.run(date(2026, 12, 25), 1)
print(sim.diaries[person.person_id][0]["title"])
print(sim.diaries[person.person_id][0]["body"])
print("\\nPERSON STATE")
print(sim.person_snapshot(person.person_id)["person"])
