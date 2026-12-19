from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Citizen
from app.prototype_models import Business, CitizenProfile, CitizenTie, Household
from app import seed as seed_module


def test_seed_builds_complete_300_person_world(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
    monkeypatch.setattr(seed_module, "engine", test_engine)
    monkeypatch.setattr(seed_module, "SessionLocal", TestingSession)

    assert seed_module.seed(300, 12345) == 300
    with TestingSession() as session:
        assert session.scalar(select(func.count()).select_from(Citizen)) == 300
        assert session.scalar(select(func.count()).select_from(Household)) == 100
        assert session.scalar(select(func.count()).select_from(Business)) == 25
        assert session.scalar(select(func.count()).select_from(CitizenProfile)) == 300
        assert session.scalar(select(func.count()).select_from(CitizenTie)) > 300
        assert session.scalar(select(func.count()).select_from(Citizen).where(Citizen.age < 18)) > 0
        assert session.scalar(select(func.count()).select_from(Citizen).where(Citizen.data_origin != "synthetic")) == 0
        household_sizes = session.execute(
            select(Household.household_type, func.count(Household.id))
            .group_by(Household.household_type)
        ).all()
        assert sum(count for _, count in household_sizes) == 100
        actual_sizes = session.execute(
            select(CitizenProfile.household_id, func.count(CitizenProfile.citizen_id))
            .group_by(CitizenProfile.household_id)
        ).all()
        assert len(actual_sizes) == 100
        assert sum(count for _, count in actual_sizes) == 300
        assert all(1 <= count <= 4 for _, count in actual_sizes)
