"""Small, deterministic, population-scalable social simulation prototype."""
from .engine import Person, Household, Simulation, make_seed_person

__all__ = ["Person", "Household", "Simulation", "make_seed_person"]
