from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_session
from app.main import create_app
from app.models import Citizen
from app.prototype_models import Business, CitizenMonthlyLedger, CitizenProfile, EconomicRun, Household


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


def test_engine_version_registry():
    client, _ = make_client()
    response = client.get("/system/version")
    assert response.status_code == 200
    payload = response.json()
    assert payload["platform_version"] == "0.3.0"
    engines = {item["engine_id"]: item for item in payload["engines"]}
    assert engines["engine-kernel"]["status"] == "implemented"
    assert engines["economy"]["status"] == "prototype"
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
