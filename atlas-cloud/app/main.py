from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from .engine_core import EngineManifest, EngineRegistry
from .models import Citizen
from .schemas import CitizenOut, CitizenPage, CitizenPatch, SummaryOut

PLATFORM_VERSION = "0.2.0"
ENGINE_REGISTRY = EngineRegistry()
for manifest in (
    EngineManifest("engine-kernel", "0.1.0", "1", 1, "implemented"),
    EngineManifest("citizens", "0.1.0", "1", 1, "prototype"),
    EngineManifest("economy", "0.0.0", "1", 1, "planned"),
    EngineManifest("social", "0.0.0", "1", 1, "planned"),
    EngineManifest("market", "0.0.0", "1", 1, "planned"),
    EngineManifest("company-news", "0.0.0", "1", 1, "planned"),
    EngineManifest("research", "0.0.0", "1", 1, "planned"),
    EngineManifest("forecasting", "0.0.0", "1", 1, "planned"),
    EngineManifest("narrative", "0.0.0", "1", 1, "planned"),
):
    ENGINE_REGISTRY.register(manifest)


def create_app(database_url: str | None = None) -> FastAPI:
    app = FastAPI(title="Atlas Cloud API", version=PLATFORM_VERSION)
    if database_url is None:
        Base.metadata.create_all(bind=engine)

    @app.get("/", include_in_schema=False)
    def dashboard():
        return FileResponse(Path(__file__).parent / "static" / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "atlas-cloud", "version": PLATFORM_VERSION}

    @app.get("/system/version")
    def system_version():
        return {
            "platform_version": PLATFORM_VERSION,
            "api_version": "1",
            "engines": ENGINE_REGISTRY.list(),
        }

    @app.get("/system/engines")
    def list_engines():
        return {"items": ENGINE_REGISTRY.list(), "total": len(ENGINE_REGISTRY.list())}

    @app.get("/citizens", response_model=CitizenPage)
    def list_citizens(
        q: str | None = None,
        city: str | None = None,
        occupation: str | None = None,
        limit: int = Query(default=100, ge=1, le=500),
        offset: int = Query(default=0, ge=0),
        session: Session = Depends(get_session),
    ):
        stmt = select(Citizen)
        count_stmt = select(func.count()).select_from(Citizen)
        filters = []
        if q:
            filters.append(Citizen.full_name.ilike(f"%{q}%"))
        if city:
            filters.append(Citizen.city == city)
        if occupation:
            filters.append(Citizen.occupation == occupation)
        for condition in filters:
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)
        total = session.scalar(count_stmt) or 0
        rows = session.scalars(stmt.order_by(Citizen.id).limit(limit).offset(offset)).all()
        return {"total": total, "limit": limit, "offset": offset, "items": rows}

    @app.get("/citizens/{citizen_id}", response_model=CitizenOut)
    def get_citizen(citizen_id: int, session: Session = Depends(get_session)):
        citizen = session.get(Citizen, citizen_id)
        if citizen is None:
            raise HTTPException(status_code=404, detail="citizen not found")
        return citizen

    @app.patch("/citizens/{citizen_id}", response_model=CitizenOut)
    def update_citizen(
        citizen_id: int,
        payload: CitizenPatch,
        session: Session = Depends(get_session),
    ):
        citizen = session.get(Citizen, citizen_id)
        if citizen is None:
            raise HTTPException(status_code=404, detail="citizen not found")
        changes = payload.model_dump(exclude_unset=True, exclude_none=True)
        for key, value in changes.items():
            setattr(citizen, key, value)
        session.commit()
        session.refresh(citizen)
        return citizen

    @app.get("/metrics/summary", response_model=SummaryOut)
    def summary(session: Session = Depends(get_session)):
        row = session.execute(select(
            func.count(Citizen.id),
            func.avg(Citizen.age),
            func.coalesce(func.sum(Citizen.monthly_income), 0),
            func.coalesce(func.sum(Citizen.assets), 0),
            func.coalesce(func.sum(Citizen.debt), 0),
        )).one()
        return {
            "citizens": row[0],
            "average_age": float(row[1]) if row[1] is not None else None,
            "total_monthly_income": float(row[2]),
            "total_assets": float(row[3]),
            "total_debt": float(row[4]),
        }

    return app


app = create_app()
