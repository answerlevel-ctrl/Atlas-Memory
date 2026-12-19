from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_session
from app.main import create_app
from app.models import Citizen
from app.prototype_models import Business, BusinessNarrativeEvent, BusinessMonthlyLedger, CitizenLifeEvent, CitizenMonthlyLedger, CitizenProfile, CitizenTie, EconomicRun, Household


def make_client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=test_engine)

    def override_session():
        with TestingSession() as session:
            yield session

    app = create_app(database_url="sqlite://")
    app.dependency_overrides[get_session] = override_session
    with TestingSession() as session:
        session.add(Citizen(
            id=1, full_name="테스트시민", sex="남성", age=43,
            occupation="사무직", monthly_income=3000000,
            assets=10000000, debt=1000000, city="테스트도시",
            scientist_field="경제학", research_participation=False,
            data_origin="synthetic",
        ))
        session.commit()
    return TestClient(app), TestingSession


def test_health_and_list():
    client, _ = make_client()
    assert client.get("/health").json()["status"] == "ok"
    response = client.get("/citizens")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_update_and_metrics():
    client, _ = make_client()
    response = client.patch("/citizens/1", json={"monthly_income": 4500000, "occupation": "연구직"})
    assert response.status_code == 200
    assert response.json()["monthly_income"] == 4500000
    metrics = client.get("/metrics/summary").json()
    assert metrics["citizens"] == 1
    assert metrics["total_monthly_income"] == 4500000


def test_validation_and_missing():
    client, _ = make_client()
    assert client.patch("/citizens/1", json={"age": 150}).status_code == 422
    assert client.get("/citizens/999").status_code == 404


def test_market_schema_is_registered_and_overview_reports_empty_subsystem():
    client, _ = make_client()
    response = client.get("/market/overview")
    assert response.status_code == 200
    payload = response.json()
    assert payload["engine_version"] == "0.3.0"
    assert payload["status"] == "prototype"
    assert payload["market_scopes"] == {"observed": 0, "virtual_sim": 0}
    assert payload["citizen_investor_profiles"] == 0
    assert payload["implementation_note"].startswith("Schemas and core primitives exist")


def test_engine_version_registry():
    client, _ = make_client()
    response = client.get("/system/version")
    assert response.status_code == 200
    payload = response.json()
    assert payload["platform_version"] == "0.9.0"
    engines = {item["engine_id"]: item for item in payload["engines"]}
    assert engines["engine-kernel"]["status"] == "implemented"
    assert engines["economy"]["status"] == "prototype"
    assert engines["social"]["status"] == "prototype"
    assert engines["social"]["version"] == "0.1.0"
    assert engines["market"]["status"] == "prototype"
    assert engines["supply-chain"]["status"] == "prototype"
    assert engines["production"]["status"] == "prototype"
    assert engines["narrative"]["status"] == "prototype"
    assert client.get("/system/engines").json()["total"] == len(engines)


def test_economy_run_persists_ledger_and_prevents_duplicate_period():
    client, TestingSession = make_client()
    response = client.post("/simulation/prototype/economy/run", json={"period": "2027-01", "seed": 12})
    assert response.status_code == 200
    payload = response.json()
    assert payload["citizens_processed"] == 1
    assert payload["data_scope"] == "virtual_sim"
    with TestingSession() as session:
        assert session.query(EconomicRun).count() == 1
        assert session.query(CitizenMonthlyLedger).count() == 1
    duplicate = client.post("/simulation/prototype/economy/run", json={"period": "2027-01", "seed": 12})
    assert duplicate.status_code == 409


def test_economy_run_rejects_non_synthetic_citizens():
    client, TestingSession = make_client()
    with TestingSession() as session:
        citizen = session.get(Citizen, 1)
        citizen.data_origin = "observed"
        session.commit()
    response = client.post("/simulation/prototype/economy/run", json={"period": "2027-01"})
    assert response.status_code == 409



def test_prototype_overview_and_character_profile():
    client, TestingSession = make_client()
    with TestingSession() as session:
        household = Household(
            code="HH-001", city="테스트도시", household_type="1인가구",
            monthly_income=3000000, assets=1000000, debt=0,
        )
        business = Business(
            code="CO-001", name="테스트기업", sector="서비스업",
            monthly_revenue=5000000, operating_cost=3500000,
            cash_assets=1000000, debt=0, is_active=True,
        )
        session.add_all([household, business])
        session.flush()
        session.add(Citizen(
            id=2, full_name="두번째시민", sex="여성", age=31,
            occupation="서비스업", monthly_income=2500000,
            assets=500000, debt=0, city="테스트도시",
            scientist_field="물리학", research_participation=False,
            data_origin="synthetic",
        ))
        session.add(CitizenProfile(
            citizen_id=1, household_id=household.id, employer_id=business.id,
            personality="신중함", life_goal="주거 안정", health_status="양호",
            migration_status="정착", social_role="주민", legal_status="정상",
        ))
        session.add(CitizenTie(
            citizen_a_id=1, citizen_b_id=2, relationship_type="친구", strength=0.5,
        ))
        # The tie endpoint is not yet exposed; this row is a fixture for overview counts.
        session.commit()

    overview = client.get("/prototype/overview")
    assert overview.status_code == 200
    assert overview.json()["citizens"] == 2
    assert overview.json()["households"] == 1
    assert overview.json()["businesses"] == 1
    assert overview.json()["citizen_profiles"] == 1
    assert overview.json()["social_ties"] == 1
    profile = client.get("/citizens/1/profile")
    assert profile.status_code == 200
    assert profile.json()["personality"] == "신중함"



def test_business_cycle_links_sales_payroll_and_layoffs():
    client, TestingSession = make_client()
    with TestingSession() as session:
        household = Household(
            code="CYCLE-HH", city="가상도시", household_type="2인가구",
            monthly_income=5000000, assets=1000000, debt=0,
        )
        business = Business(
            code="CYCLE-CO", name="순환기업", sector="서비스업",
            monthly_revenue=4000000, operating_cost=100000,
            cash_assets=0, debt=100000000, is_active=True,
        )
        session.add_all([household, business])
        session.flush()
        session.add(Citizen(
            id=2, full_name="두번째시민", sex="여성", age=31,
            occupation="서비스업", monthly_income=2000000,
            assets=500000, debt=0, city="가상도시",
            scientist_field="물리학", research_participation=False,
            data_origin="synthetic",
        ))
        session.add_all([
            CitizenProfile(
                citizen_id=1, household_id=household.id, employer_id=business.id,
                personality="신중함", life_goal="주거 안정", health_status="양호",
                migration_status="정착", social_role="주민", legal_status="정상",
            ),
            CitizenProfile(
                citizen_id=2, household_id=household.id, employer_id=business.id,
                personality="활동적", life_goal="경제적 독립", health_status="양호",
                migration_status="정착", social_role="주민", legal_status="정상",
            ),
        ])
        session.commit()

    first = client.post("/simulation/prototype/economy/run", json={"period": "2027-01"})
    assert first.status_code == 200
    first_data = first.json()
    assert first_data["total_business_payroll"] == 5000000
    assert first_data["total_business_revenue"] > 0
    assert first_data["total_production_value"] > 0
    assert first_data["total_production_shortfall"] >= 0
    assert first_data["layoffs"] == 1

    with TestingSession() as session:
        ledgers = session.query(BusinessMonthlyLedger).all()
        assert len(ledgers) == 1
        assert ledgers[0].payroll == 5000000
        assert ledgers[0].layoffs == 1
        assert ledgers[0].production_value > 0
        assert ledgers[0].closing_inventory_value >= 0
        assert ledgers[0].labor_capacity_value > 0
        unemployed = session.query(Citizen).filter(Citizen.occupation == "구직").count()
        assert unemployed == 1
        citizen_event = session.query(CitizenLifeEvent).filter(
            CitizenLifeEvent.citizen_id == 2,
            CitizenLifeEvent.event_type == "job_loss",
        ).one()
        assert citizen_event.period == "2027-01"
        assert citizen_event.severity == 4

    citizen_history = client.get("/citizens/2/events")
    assert citizen_history.status_code == 200
    assert any(item["event_type"] == "job_loss" for item in citizen_history.json()["items"])

    event_response = client.get("/businesses/1/events")
    assert event_response.status_code == 200
    assert event_response.json()["total"] >= 1
    assert any(item["event_type"] == "layoffs" for item in event_response.json()["items"])
    global_events = client.get("/business-events?period=2027-01")
    assert global_events.status_code == 200
    assert global_events.json()["total"] >= 1
    with TestingSession() as session:
        assert session.query(BusinessNarrativeEvent).count() >= 1

    second = client.post("/simulation/prototype/economy/run", json={"period": "2027-02"})
    assert second.status_code == 200
    assert second.json()["total_income"] < first_data["total_income"]

    businesses = client.get("/businesses")
    assert businesses.status_code == 200
    assert businesses.json()["total"] == 1
    firm = businesses.json()["items"][0]
    assert firm["productivity_index"] > 0
    assert firm["price_index"] > 0
    assert firm["quality_index"] > 0
    assert firm["monthly_capacity"] > 0
    history = client.get("/businesses/1/ledger")
    assert history.status_code == 200
    assert len(history.json()["items"]) == 2
    assert "market_share" in history.json()["items"][0]
    assert "capacity_utilization" in history.json()["items"][0]
    assert "production_shortfall" in history.json()["items"][0]
    assert "closing_inventory_value" in history.json()["items"][0]
    assert "closing_raw_material_inventory_value" in history.json()["items"][0]
