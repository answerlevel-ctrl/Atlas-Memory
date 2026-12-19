from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
import pytest

from app.database import Base, get_session
from app.models import Citizen
from app.prototype_models import Business, BusinessStory, BusinessMonthlyLedger, BusinessSupplyLedger, BusinessSupplyLink, CitizenLifeEvent, CitizenMonthlyLedger, CitizenProfile, CitizenTie, Household
from app.main import create_app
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
        assert session.scalar(select(func.count()).select_from(BusinessStory)) == 25
        assert session.scalar(select(func.count()).select_from(BusinessSupplyLink)) == 25
        firms = session.scalars(select(Business).order_by(Business.id)).all()
        assert len({firm.productivity_index for firm in firms}) > 1
        assert len({firm.price_index for firm in firms}) > 1
        assert len({firm.quality_index for firm in firms}) > 1
        assert all(firm.monthly_capacity > 0 for firm in firms)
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
        size_by_household = dict(actual_sizes)
        expected_types = {1: "1인가구", 2: "2인가구", 3: "3인가구", 4: "4인가구"}
        households = session.scalars(select(Household)).all()
        assert all(
            household.household_type == expected_types[size_by_household[household.id]]
            for household in households
        )
        profiles = session.scalars(select(CitizenProfile)).all()
        assert all(profile.personality and profile.life_goal for profile in profiles)
        assert all(profile.health_status and profile.migration_status and profile.legal_status for profile in profiles)
        assert all(profile.employer_id is None or profile.employer_id in {firm.id for firm in firms} for profile in profiles)
        assert all(citizen.scientist_field for citizen in session.scalars(select(Citizen)).all())
        assert all(
            tie.citizen_a_id < tie.citizen_b_id
            for tie in session.scalars(select(CitizenTie)).all()
        )

    # A second seed must fail closed without duplicating or mixing records.
    with pytest.raises(RuntimeError, match="already contains 300 citizens"):
        seed_module.seed(300, 12345)
    with TestingSession() as session:
        assert session.scalar(select(func.count()).select_from(Citizen)) == 300
        assert session.scalar(select(func.count()).select_from(CitizenProfile)) == 300


    # Force one deterministic household cash shortfall so event persistence is exercised.
    with TestingSession() as session:
        stressed = session.get(Citizen, 1)
        stressed.monthly_income = 0
        stressed.assets = 0
        profile = session.get(CitizenProfile, 1)
        profile.employer_id = None
        session.commit()

    app = create_app(database_url="sqlite://")

    def override_session():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    response = TestClient(app).post(
        "/simulation/prototype/economy/run",
        json={"period": "2027-01", "seed": 12345},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["citizens_processed"] == 300
    assert result["business_count"] == 25
    assert result["total_business_payroll"] > 0
    assert result["supply_links_processed"] == 25
    assert result["intermediate_goods_trade"] > 0
    assert 0 <= result["supply_chain_fill_ratio"] <= 1
    assert result["total_production_value"] > 0
    assert result["total_production_shortfall"] >= 0
    with TestingSession() as session:
        events = session.scalars(
            select(CitizenLifeEvent).where(CitizenLifeEvent.citizen_id == 1)
        ).all()
        assert any(event.event_type == "financial_strain" for event in events)
        assert all(1 <= event.severity <= 5 for event in events)
    citizen_events = TestClient(app).get("/citizens/1/events")
    assert citizen_events.status_code == 200
    assert any(item["event_type"] == "financial_strain" for item in citizen_events.json()["items"])
    event_feed = TestClient(app).get("/citizen-events", params={"period": "2027-01"})
    assert event_feed.status_code == 200
    assert event_feed.json()["total"] >= 1
    supply_api = TestClient(app).get("/supply-chain")
    assert supply_api.status_code == 200
    assert supply_api.json()["total"] == 25
    supply_history = TestClient(app).get("/businesses/1/supply-history")
    assert supply_history.status_code == 200
    assert len(supply_history.json()["items"]) >= 1
    stories_page = TestClient(app).get("/business-stories")
    assert stories_page.status_code == 200
    assert stories_page.json()["total"] == 25
    story = TestClient(app).get("/businesses/1/story")
    assert story.status_code == 200
    assert story.json()["founder_name"]
    assert story.json()["founding_reason"]
    assert story.json()["defining_event"]
    assert story.json()["current_conflict"]
    assert len({item["founding_reason"] for item in stories_page.json()["items"]}) > 1
    product_page = TestClient(app).get("/products")
    assert product_page.status_code == 200
    assert product_page.json()["total"] == 25
    assert product_page.json()["items"][0]["name"]
    business_page = TestClient(app).get("/businesses")
    assert business_page.status_code == 200
    assert business_page.json()["items"][0]["product_name"]
    with TestingSession() as session:
        assert session.scalar(select(func.count()).select_from(CitizenMonthlyLedger)) == 300
        assert session.scalar(select(func.count()).select_from(BusinessMonthlyLedger)) == 25
        assert session.scalar(select(func.count()).select_from(BusinessSupplyLedger)) == 25
        supply_rows = session.query(BusinessSupplyLedger).all()
        assert sum(row.delivered_amount for row in supply_rows) > 0
        assert all(row.delivered_amount <= row.requested_amount for row in supply_rows)
        firm_ledgers = session.query(BusinessMonthlyLedger).all()
        assert len({row.revenue for row in firm_ledgers}) > 1
        assert all(0 <= row.capacity_utilization <= 1 for row in firm_ledgers)
        assert all(0 <= row.market_share <= 1 for row in firm_ledgers)
        assert all(row.production_value >= 0 for row in firm_ledgers)
        assert all(row.closing_inventory_value >= 0 for row in firm_ledgers)
        assert all(row.closing_raw_material_inventory_value >= 0 for row in firm_ledgers)
        assert all(row.production_shortfall >= 0 for row in firm_ledgers)
        firms = session.scalars(select(Business)).all()
        assert all(firm.inventory_value >= 0 for firm in firms)
        assert all(firm.raw_material_inventory_value >= 0 for firm in firms)
        assert sum(row.production_value for row in firm_ledgers) > 0
        assert all(row.closing_inventory_value >= 0 for row in firm_ledgers)
        assert all(row.production_shortfall >= 0 for row in firm_ledgers)
