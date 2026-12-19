from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base, engine, get_session, upgrade_prototype_schema
from .engine_core import EngineManifest, EngineRegistry
from .economy import ENGINE_VERSION as ECONOMY_ENGINE_VERSION, INVENTORY_TARGET_RATIO, allocate_market_revenue, allocate_supply_chain, calculate_business_flow, calculate_citizen_flow, calculate_production_plan, derive_business_narrative_events
from .models import Citizen
from . import market_models as _market_models  # register additive market tables before create_all
from .prototype_models import Business, BusinessStory, BusinessNarrativeEvent, BusinessMonthlyLedger, BusinessSupplyLedger, BusinessSupplyLink, CitizenMonthlyLedger, CitizenLifeEvent, CitizenProfile, CitizenTie, EconomicRun, Household
from .schemas import (
    CitizenOut, CitizenPage, CitizenPatch, SummaryOut,
    EconomyRunRequest, EconomyRunOut,
    PrototypeCitizenProfileOut, PrototypeOverviewOut, BusinessOut, BusinessPage,
)

PLATFORM_VERSION = "0.9.0"
ENGINE_REGISTRY = EngineRegistry()
for manifest in (
    EngineManifest("engine-kernel", "0.1.0", "1", 1, "implemented"),
    EngineManifest("citizens", "0.2.0", "1", 2, "prototype"),
    EngineManifest("economy", ECONOMY_ENGINE_VERSION, "1", 1, "prototype"),
    EngineManifest("social", "0.1.0", "1", 1, "prototype"),
    EngineManifest("market", "0.3.0", "1", 2, "prototype"),
    EngineManifest("supply-chain", "0.1.0", "1", 1, "prototype"),
    EngineManifest("production", "0.1.0", "1", 1, "prototype"),
    EngineManifest("company-news", "0.0.0", "1", 1, "planned"),
    EngineManifest("research", "0.0.0", "1", 1, "planned"),
    EngineManifest("forecasting", "0.0.0", "1", 1, "planned"),
    EngineManifest("narrative", "0.1.0", "1", 1, "prototype"),
):
    ENGINE_REGISTRY.register(manifest)


def create_app(database_url: str | None = None) -> FastAPI:
    app = FastAPI(title="Atlas Cloud API", version=PLATFORM_VERSION)
    if database_url is None:
        Base.metadata.create_all(bind=engine)
        upgrade_prototype_schema(engine)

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
        items = ENGINE_REGISTRY.list()
        return {"items": items, "total": len(items)}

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

    @app.get("/market/overview")
    def market_overview(session: Session = Depends(get_session)):
        """Return market subsystem readiness and persisted record counts."""
        from .market_models import (
            CashLedger, InformationExposure, InformationItem, InformationShare,
            InvestorAccount, InvestorBelief, InvestorProfile, MarketOrder,
            MarketTrade, SecurityMaster, SecurityPosition,
        )
        return {
            "engine_version": "0.3.0",
            "status": "prototype",
            "market_scopes": {
                "observed": session.scalar(
                    select(func.count()).select_from(SecurityMaster).where(SecurityMaster.market_scope == "observed")
                ) or 0,
                "virtual_sim": session.scalar(
                    select(func.count()).select_from(SecurityMaster).where(SecurityMaster.market_scope == "virtual_sim")
                ) or 0,
            },
            "citizen_investor_profiles": session.scalar(select(func.count()).select_from(InvestorProfile)) or 0,
            "investor_accounts": session.scalar(select(func.count()).select_from(InvestorAccount)) or 0,
            "security_positions": session.scalar(select(func.count()).select_from(SecurityPosition)) or 0,
            "beliefs": session.scalar(select(func.count()).select_from(InvestorBelief)) or 0,
            "information_items": session.scalar(select(func.count()).select_from(InformationItem)) or 0,
            "information_exposures": session.scalar(select(func.count()).select_from(InformationExposure)) or 0,
            "information_shares": session.scalar(select(func.count()).select_from(InformationShare)) or 0,
            "open_orders": session.scalar(select(func.count()).select_from(MarketOrder).where(MarketOrder.status == "open")) or 0,
            "trades": session.scalar(select(func.count()).select_from(MarketTrade)) or 0,
            "cash_ledger_entries": session.scalar(select(func.count()).select_from(CashLedger)) or 0,
            "implementation_note": "Schemas and core primitives exist; calibrated profile generation and transactional trading API are not yet complete.",
        }

    @app.get("/prototype/overview", response_model=PrototypeOverviewOut)
    def prototype_overview(session: Session = Depends(get_session)):
        occupation_rows = session.execute(
            select(Citizen.occupation, func.count(Citizen.id))
            .group_by(Citizen.occupation).order_by(Citizen.occupation)
        ).all()
        household_rows = session.execute(
            select(Household.household_type, func.count(Household.id))
            .group_by(Household.household_type).order_by(Household.household_type)
        ).all()
        return {
            "world_id": "prototype-300", "data_scope": "virtual_sim",
            "citizens": session.scalar(select(func.count()).select_from(Citizen)) or 0,
            "households": session.scalar(select(func.count()).select_from(Household)) or 0,
            "businesses": session.scalar(select(func.count()).select_from(Business)) or 0,
            "citizen_profiles": session.scalar(select(func.count()).select_from(CitizenProfile)) or 0,
            "social_ties": session.scalar(select(func.count()).select_from(CitizenTie)) or 0,
            "completed_economic_runs": session.scalar(
                select(func.count()).select_from(EconomicRun).where(EconomicRun.status == "completed")
            ) or 0,
            "occupations": [{"occupation": name, "count": count} for name, count in occupation_rows],
            "household_types": [{"household_type": name, "count": count} for name, count in household_rows],
        }

    @app.get("/citizen-events")
    def list_citizen_events(
        period: str | None = None,
        event_type: str | None = None,
        citizen_id: int | None = None,
        limit: int = Query(100, ge=1, le=500),
        offset: int = Query(0, ge=0),
        session: Session = Depends(get_session),
    ):
        stmt = select(CitizenLifeEvent, Citizen).join(
            Citizen, Citizen.id == CitizenLifeEvent.citizen_id
        )
        if period:
            stmt = stmt.where(CitizenLifeEvent.period == period)
        if event_type:
            stmt = stmt.where(CitizenLifeEvent.event_type == event_type)
        if citizen_id is not None:
            stmt = stmt.where(CitizenLifeEvent.citizen_id == citizen_id)
        total = session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = session.execute(
            stmt.order_by(CitizenLifeEvent.period.desc(), CitizenLifeEvent.id.desc())
            .offset(offset).limit(limit)
        ).all()
        return {"total": total, "limit": limit, "offset": offset, "items": [{
            "event_id": event.id, "citizen_id": citizen.id,
            "citizen_name": citizen.full_name, "period": event.period,
            "event_type": event.event_type, "severity": event.severity,
            "title": event.title, "narrative": event.narrative,
            "economic_basis": event.economic_basis,
        } for event, citizen in rows]}

    @app.get("/citizens/{citizen_id}/events")
    def get_citizen_events(
        citizen_id: int,
        limit: int = Query(50, ge=1, le=200),
        session: Session = Depends(get_session),
    ):
        if session.get(Citizen, citizen_id) is None:
            raise HTTPException(status_code=404, detail="citizen not found")
        rows = session.scalars(
            select(CitizenLifeEvent).where(CitizenLifeEvent.citizen_id == citizen_id)
            .order_by(CitizenLifeEvent.period.desc(), CitizenLifeEvent.id.desc()).limit(limit)
        ).all()
        return {"citizen_id": citizen_id, "total": len(rows), "items": [{
            "period": event.period, "event_type": event.event_type,
            "severity": event.severity, "title": event.title,
            "narrative": event.narrative, "economic_basis": event.economic_basis,
        } for event in rows]}

    @app.get("/citizens/{citizen_id}/profile", response_model=PrototypeCitizenProfileOut)
    def get_citizen_profile(citizen_id: int, session: Session = Depends(get_session)):
        if session.get(Citizen, citizen_id) is None:
            raise HTTPException(status_code=404, detail="citizen not found")
        profile = session.get(CitizenProfile, citizen_id)
        if profile is None:
            raise HTTPException(status_code=404, detail="citizen profile not found")
        return profile

    @app.get("/businesses", response_model=BusinessPage)
    def list_businesses(
        active_only: bool = True,
        session: Session = Depends(get_session),
    ):
        stmt = select(Business)
        if active_only:
            stmt = stmt.where(Business.is_active.is_(True))
        rows = session.scalars(stmt.order_by(Business.id)).all()
        return {"total": len(rows), "items": rows}

    @app.get("/business-stories")
    def list_business_stories(
        sector: str | None = None,
        session: Session = Depends(get_session),
    ):
        stmt = select(Business, BusinessStory).join(
            BusinessStory, BusinessStory.business_id == Business.id
        ).where(Business.is_active.is_(True))
        if sector:
            stmt = stmt.where(Business.sector == sector)
        rows = session.execute(stmt.order_by(Business.id)).all()
        return {"total": len(rows), "items": [{
            "business_id": firm.id, "code": firm.code, "name": firm.name,
            "sector": firm.sector, "product_name": firm.product_name,
            "founded_year": story.founded_year, "founder_name": story.founder_name,
            "founder_background": story.founder_background,
            "founding_reason": story.founding_reason,
            "defining_event": story.defining_event,
            "current_conflict": story.current_conflict,
            "strategic_goal": story.strategic_goal,
            "workplace_culture": story.workplace_culture,
            "narrative_status": story.narrative_status,
        } for firm, story in rows]}

    @app.get("/businesses/{business_id}/story")
    def get_business_story(business_id: int, session: Session = Depends(get_session)):
        firm = session.get(Business, business_id)
        if firm is None:
            raise HTTPException(status_code=404, detail="business not found")
        story = session.scalar(select(BusinessStory).where(BusinessStory.business_id == business_id))
        if story is None:
            raise HTTPException(status_code=404, detail="business story not found")
        return {
            "business_id": firm.id, "code": firm.code, "name": firm.name,
            "sector": firm.sector, "product_name": firm.product_name,
            "founded_year": story.founded_year, "founder_name": story.founder_name,
            "founder_background": story.founder_background,
            "founding_reason": story.founding_reason,
            "defining_event": story.defining_event,
            "current_conflict": story.current_conflict,
            "strategic_goal": story.strategic_goal,
            "workplace_culture": story.workplace_culture,
            "narrative_status": story.narrative_status,
        }

    @app.get("/business-events")
    def list_business_events(
        period: str | None = None,
        event_type: str | None = None,
        limit: int = Query(100, ge=1, le=500),
        offset: int = Query(0, ge=0),
        session: Session = Depends(get_session),
    ):
        stmt = select(BusinessNarrativeEvent, Business).join(
            Business, Business.id == BusinessNarrativeEvent.business_id
        )
        if period:
            stmt = stmt.where(BusinessNarrativeEvent.period == period)
        if event_type:
            stmt = stmt.where(BusinessNarrativeEvent.event_type == event_type)
        total = session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = session.execute(
            stmt.order_by(BusinessNarrativeEvent.period.desc(), BusinessNarrativeEvent.id.desc())
            .offset(offset).limit(limit)
        ).all()
        return {"total": total, "items": [{
            "event_id": event.id, "business_id": firm.id, "business_name": firm.name,
            "period": event.period, "event_type": event.event_type,
            "severity": event.severity, "title": event.title,
            "narrative": event.narrative, "economic_basis": event.economic_basis,
        } for event, firm in rows]}

    @app.get("/businesses/{business_id}/events")
    def get_business_events(
        business_id: int,
        limit: int = Query(50, ge=1, le=200),
        session: Session = Depends(get_session),
    ):
        firm = session.get(Business, business_id)
        if firm is None:
            raise HTTPException(status_code=404, detail="business not found")
        rows = session.scalars(
            select(BusinessNarrativeEvent)
            .where(BusinessNarrativeEvent.business_id == business_id)
            .order_by(BusinessNarrativeEvent.period.desc(), BusinessNarrativeEvent.id.desc())
            .limit(limit)
        ).all()
        return {"business_id": business_id, "business_name": firm.name,
                "total": len(rows), "items": rows}

    @app.get("/products")
    def list_products(
        category: str | None = None,
        session: Session = Depends(get_session),
    ):
        stmt = select(Business).where(Business.is_active.is_(True))
        if category:
            stmt = stmt.where(Business.product_category == category)
        rows = session.scalars(stmt.order_by(Business.product_category, Business.id)).all()
        return {"total": len(rows), "items": [{
            "product_id": row.id, "business_id": row.id, "business_name": row.name,
            "name": row.product_name, "category": row.product_category,
            "sector": row.sector, "price_index": row.price_index,
            "quality_index": row.quality_index, "monthly_capacity_value": row.monthly_capacity,
        } for row in rows]}

    @app.get("/supply-chain")
    def list_supply_chain(session: Session = Depends(get_session)):
        rows = session.execute(
            select(BusinessSupplyLink, Business.name)
            .join(Business, Business.id == BusinessSupplyLink.supplier_id)
            .order_by(BusinessSupplyLink.id)
        ).all()
        return {"total": len(rows), "items": [{
            "id": link.id, "supplier_id": link.supplier_id, "supplier_name": supplier_name,
            "buyer_id": link.buyer_id, "input_product": link.input_product,
            "input_cost_ratio": link.input_cost_ratio,
            "monthly_supply_capacity": link.monthly_supply_capacity,
        } for link, supplier_name in rows]}

    @app.get("/businesses/{business_id}/supply-history")
    def get_business_supply_history(
        business_id: int, limit: int = Query(default=24, ge=1, le=240),
        session: Session = Depends(get_session),
    ):
        if session.get(Business, business_id) is None:
            raise HTTPException(status_code=404, detail="business not found")
        rows = session.execute(
            select(BusinessSupplyLedger, EconomicRun.period)
            .join(EconomicRun, BusinessSupplyLedger.run_id == EconomicRun.id)
            .where((BusinessSupplyLedger.supplier_id == business_id) | (BusinessSupplyLedger.buyer_id == business_id))
            .order_by(EconomicRun.period.desc(), BusinessSupplyLedger.id.desc()).limit(limit)
        ).all()
        return {"business_id": business_id, "items": [{
            "period": period, "supplier_id": row.supplier_id, "buyer_id": row.buyer_id,
            "input_product": row.input_product, "requested_amount": row.requested_amount,
            "delivered_amount": row.delivered_amount,
        } for row, period in rows]}

    @app.get("/businesses/{business_id}/ledger")
    def get_business_ledger(
        business_id: int,
        limit: int = Query(default=12, ge=1, le=120),
        session: Session = Depends(get_session),
    ):
        if session.get(Business, business_id) is None:
            raise HTTPException(status_code=404, detail="business not found")
        rows = session.execute(
            select(BusinessMonthlyLedger, EconomicRun.period)
            .join(EconomicRun, BusinessMonthlyLedger.run_id == EconomicRun.id)
            .where(BusinessMonthlyLedger.business_id == business_id)
            .order_by(EconomicRun.period.desc()).limit(limit)
        ).all()
        return {"business_id": business_id, "items": [
            {
                "period": period, "revenue": ledger.revenue,
                "payroll": ledger.payroll, "operating_cost": ledger.operating_cost,
                "profit": ledger.profit, "opening_cash": ledger.opening_cash,
                "closing_cash": ledger.closing_cash, "opening_debt": ledger.opening_debt,
                "closing_debt": ledger.closing_debt, "headcount": ledger.headcount,
                "layoffs": ledger.layoffs, "hires": ledger.hires,
                "market_share": ledger.market_share,
                "capacity_utilization": ledger.capacity_utilization,
                "input_cost": ledger.input_cost,
                "supply_fill_ratio": ledger.supply_fill_ratio,
                "production_value": ledger.production_value,
                "sales_from_inventory": ledger.sales_from_inventory,
                "closing_inventory_value": ledger.closing_inventory_value,
                "closing_raw_material_inventory_value": ledger.closing_raw_material_inventory_value,
                "labor_capacity_value": ledger.labor_capacity_value,
                "production_shortfall": ledger.production_shortfall,
            } for ledger, period in rows
        ]}

    @app.post("/simulation/prototype/economy/run", response_model=EconomyRunOut)
    def run_prototype_economy(
        payload: EconomyRunRequest,
        session: Session = Depends(get_session),
    ):
        existing = session.scalar(select(EconomicRun).where(
            EconomicRun.world_id == payload.world_id,
            EconomicRun.period == payload.period,
        ))
        if existing is not None:
            raise HTTPException(status_code=409, detail="period already simulated for this world")
        citizens = session.scalars(select(Citizen).order_by(Citizen.id)).all()
        if not citizens:
            raise HTTPException(status_code=409, detail="seed the prototype citizens first")
        if any(citizen.data_origin != "synthetic" for citizen in citizens):
            raise HTTPException(status_code=409, detail="prototype economy accepts synthetic virtual data only")

        businesses = session.scalars(
            select(Business).where(Business.is_active.is_(True)).order_by(Business.id)
        ).all()
        profiles = session.scalars(select(CitizenProfile)).all()
        profile_by_citizen = {profile.citizen_id: profile for profile in profiles}
        employees_by_business = {business.id: [] for business in businesses}
        for citizen in citizens:
            profile = profile_by_citizen.get(citizen.id)
            if profile and profile.employer_id in employees_by_business:
                employees_by_business[profile.employer_id].append(citizen)

        run = EconomicRun(
            world_id=payload.world_id, data_scope="virtual_sim",
            period=payload.period, seed=payload.seed,
            engine_version=ECONOMY_ENGINE_VERSION, status="running",
        )
        session.add(run)
        session.flush()

        previous_rows = session.execute(
            select(CitizenMonthlyLedger).join(
                EconomicRun, CitizenMonthlyLedger.run_id == EconomicRun.id
            ).where(EconomicRun.world_id == payload.world_id, EconomicRun.period < payload.period)
            .order_by(EconomicRun.period.desc(), CitizenMonthlyLedger.id.desc())
        ).scalars().all()
        previous = {}
        for row in previous_rows:
            previous.setdefault(row.citizen_id, row)

        citizen_flows = []
        for citizen in citizens:
            prior = previous.get(citizen.id)
            opening_assets = prior.closing_assets if prior else citizen.assets
            opening_debt = prior.closing_debt if prior else citizen.debt
            flow = calculate_citizen_flow(
                citizen.id, citizen.monthly_income, opening_assets, opening_debt,
                seed=payload.seed,
            )
            citizen_flows.append(flow)
            session.add(CitizenMonthlyLedger(
                run_id=run.id, citizen_id=citizen.id,
                employer_id=profile_by_citizen.get(citizen.id).employer_id if profile_by_citizen.get(citizen.id) else None,
                occupation=citizen.occupation,
                income=flow.income, consumption=flow.consumption,
                tax=flow.tax, transfers=flow.transfers,
                opening_assets=flow.opening_assets, closing_assets=flow.closing_assets,
                opening_debt=flow.opening_debt, closing_debt=flow.closing_debt,
                net_worth_change=flow.net_worth_change,
            ))
            if flow.closing_debt > flow.opening_debt:
                debt_growth = flow.closing_debt - flow.opening_debt
                strain_ratio = debt_growth / max(flow.income, 1.0)
                severity = 2 if strain_ratio < 0.25 else 3 if strain_ratio < 0.75 else 4
                session.add(CitizenLifeEvent(
                    citizen_id=citizen.id, run_id=run.id, period=payload.period,
                    event_type="financial_strain", severity=severity,
                    title="생활비 부족으로 부채 증가",
                    narrative=f"{citizen.full_name}은(는) 이번 달 소득으로 소비와 세금을 감당하지 못해 자산을 소진한 뒤 부채가 늘었다.",
                    economic_basis=f"부채 증가 {debt_growth:.2f}, 당월 소득 {flow.income:.2f}",
                ))


        # Local consumer demand is allocated evenly across active firms. A modest
        # external-demand allowance represents sales outside the 300-person town.
        total_consumption = sum(flow.consumption for flow in citizen_flows)
        total_payroll = sum(
            citizen.monthly_income
            for employees in employees_by_business.values()
            for citizen in employees
        )
        external_demand = total_payroll * 0.15
        total_market_demand = total_consumption + external_demand
        market_allocations = allocate_market_revenue(
            total_market_demand,
            [{
                "id": business.id, "sector": business.sector,
                "productivity": business.productivity_index,
                "price": business.price_index, "quality": business.quality_index,
                "capacity": business.monthly_capacity,
            } for business in businesses],
        )
        business_by_id = {business.id: business for business in businesses}
        supply_links = session.scalars(select(BusinessSupplyLink).order_by(BusinessSupplyLink.id)).all()
        supply_result = allocate_supply_chain(
            [{
                "id": link.id, "supplier_id": link.supplier_id, "buyer_id": link.buyer_id,
                "input_product": link.input_product, "input_cost_ratio": link.input_cost_ratio,
                "monthly_supply_capacity": link.monthly_supply_capacity,
            } for link in supply_links],
            {
                business_id: max(
                    0.0, allocation["revenue"] - business_by_id[business_id].inventory_value
                ) * (1.0 + INVENTORY_TARGET_RATIO)
                for business_id, allocation in market_allocations.items()
            },
        )
        supply_by_link = {row["link_id"]: row for row in supply_result["deliveries"]}
        for link in supply_links:
            delivery = supply_by_link[link.id]
            session.add(BusinessSupplyLedger(
                run_id=run.id, supply_link_id=link.id,
                supplier_id=link.supplier_id, buyer_id=link.buyer_id,
                input_product=link.input_product,
                requested_amount=delivery["requested_amount"],
                delivered_amount=delivery["delivered_amount"],
                unit_price=delivery["unit_price"],
            ))

        total_consumer_sales = 0.0
        total_production_value = 0.0
        total_production_shortfall = 0.0
        business_flows = []
        newly_unemployed = []
        unemployed = [
            citizen for citizen in citizens
            if citizen.occupation in {"구직", "실업"}
            and profile_by_citizen.get(citizen.id) is not None
            and profile_by_citizen[citizen.id].employer_id is None
            and citizen.age >= 19
        ]

        for business in businesses:
            employees = employees_by_business[business.id]
            payroll = sum(citizen.monthly_income for citizen in employees)
            allocation = market_allocations.get(business.id, {
                "revenue": 0.0, "market_share": 0.0, "capacity_utilization": 0.0,
            })
            supply_fill = supply_result["buyer_fill_ratio"].get(business.id, 1.0)
            delivered_inputs = supply_result["buyer_input_cost"].get(business.id, 0.0)
            input_ratio = sum(
                link.input_cost_ratio for link in supply_links if link.buyer_id == business.id
            )
            production_plan = calculate_production_plan(
                demand_value=allocation["revenue"],
                opening_finished_inventory=business.inventory_value,
                delivered_input_value=business.raw_material_inventory_value + delivered_inputs,
                input_cost_ratio=input_ratio,
                monthly_capacity=business.monthly_capacity,
                payroll=payroll,
                productivity_index=business.productivity_index,
            )
            consumer_revenue = production_plan.sales_value
            intermediate_revenue = round(supply_result["supplier_revenue"].get(business.id, 0.0), 2)
            revenue = round(consumer_revenue + intermediate_revenue, 2)
            input_cost = production_plan.material_consumed
            business.inventory_value = production_plan.closing_finished_inventory
            business.raw_material_inventory_value = round(
                max(0.0, business.raw_material_inventory_value + delivered_inputs - input_cost), 2
            )
            total_consumer_sales += consumer_revenue
            total_production_value += production_plan.production_value
            total_production_shortfall += production_plan.unfilled_demand
            effective_operating_cost = round(
                business.operating_cost / max(0.25, business.productivity_index) + input_cost, 2
            )
            flow = calculate_business_flow(
                business.id, revenue, payroll, effective_operating_cost,
                business.cash_assets, business.debt, business.loss_streak,
                len(employees),
            )
            business_flows.append(flow)
            debt_increase = max(0.0, flow.closing_debt - flow.opening_debt)
            narrative_events = derive_business_narrative_events(
                business_name=business.name, sector=business.sector, period=payload.period,
                revenue=flow.revenue, profit=flow.profit, loss_streak=flow.loss_streak,
                debt_increase=debt_increase, layoffs=flow.layoffs, hires=flow.hires,
                supply_fill_ratio=supply_fill,
                production_shortfall=production_plan.unfilled_demand,
                demand_value=allocation.get("revenue", 0.0),
                capacity_utilization=production_plan.capacity_utilization,
                closing_inventory=production_plan.closing_finished_inventory,
                opening_inventory=production_plan.opening_finished_inventory,
            )
            for event in narrative_events:
                session.add(BusinessNarrativeEvent(
                    business_id=business.id, run_id=run.id, period=payload.period,
                    event_type=event["event_type"], severity=event["severity"],
                    title=event["title"], narrative=event["narrative"],
                    economic_basis=event["economic_basis"],
                ))

            session.add(BusinessMonthlyLedger(
                run_id=run.id, business_id=business.id,
                revenue=flow.revenue, payroll=flow.payroll,
                operating_cost=flow.operating_cost, profit=flow.profit,
                opening_cash=flow.opening_cash, closing_cash=flow.closing_cash,
                opening_debt=flow.opening_debt, closing_debt=flow.closing_debt,
                headcount=flow.headcount, layoffs=flow.layoffs, hires=flow.hires,
                market_share=(
                    consumer_revenue / allocation["sector_demand"]
                    if allocation.get("sector_demand", 0) > 0 else 0.0
                ),
                capacity_utilization=production_plan.capacity_utilization,
                input_cost=input_cost, supply_fill_ratio=supply_fill,
                production_value=production_plan.production_value,
                sales_from_inventory=production_plan.sales_from_inventory,
                closing_inventory_value=production_plan.closing_finished_inventory,
                closing_raw_material_inventory_value=business.raw_material_inventory_value,
                labor_capacity_value=production_plan.labor_capacity_value,
                production_shortfall=production_plan.unfilled_demand,
            ))
            business.market_share = (
                consumer_revenue / allocation["sector_demand"]
                if allocation.get("sector_demand", 0) > 0 else 0.0
            )
            business.monthly_revenue = flow.revenue
            business.cash_assets = flow.closing_cash
            business.debt = flow.closing_debt
            business.loss_streak = flow.loss_streak

            if flow.layoffs:
                ordered = sorted(employees, key=lambda item: (item.monthly_income, item.id))
                for citizen in ordered[:flow.layoffs]:
                    citizen.occupation = "구직"
                    citizen.monthly_income = 0.0
                    profile = profile_by_citizen.get(citizen.id)
                    if profile:
                        profile.employer_id = None
                    session.add(CitizenLifeEvent(
                        citizen_id=citizen.id, run_id=run.id, period=payload.period,
                        event_type="job_loss", severity=4,
                        title="일자리 상실",
                        narrative=f"{citizen.full_name}은(는) {business.name}의 구조조정으로 일자리를 잃고 구직 상태가 되었다.",
                        economic_basis=f"기업 감원 {flow.layoffs}명, 기업 손익 {flow.profit:.2f}",
                    ))
                    newly_unemployed.append(citizen)

            if flow.hires and unemployed:
                candidate = unemployed.pop(0)
                wage_pool = [item.monthly_income for item in employees if item.monthly_income > 0]
                wage = round(sorted(wage_pool)[len(wage_pool) // 2], 2) if wage_pool else 1_800_000.0
                candidate.occupation = business.sector
                candidate.monthly_income = wage
                profile = profile_by_citizen.get(candidate.id)
                if profile:
                    profile.employer_id = business.id
                session.add(CitizenLifeEvent(
                    citizen_id=candidate.id, run_id=run.id, period=payload.period,
                    event_type="reemployment", severity=2,
                    title="새 일자리 확보",
                    narrative=f"{candidate.full_name}은(는) {business.name}에 채용되어 다시 임금소득을 얻기 시작했다.",
                    economic_basis=f"신규 월 임금 {wage:.2f}, 기업 {business.name}",
                ))

        # Refresh household income after employment decisions; current-month wages
        # remain recorded in the citizen ledger, while this is next month's run rate.
        household_income = {}
        for citizen in citizens:
            profile = profile_by_citizen.get(citizen.id)
            if profile:
                household_income[profile.household_id] = (
                    household_income.get(profile.household_id, 0.0) + citizen.monthly_income
                )
        households = session.scalars(select(Household)).all()
        for household in households:
            household.monthly_income = round(household_income.get(household.id, 0.0), 2)

        run.status = "completed"
        session.commit()
        return {
            "run_id": run.id, "world_id": run.world_id, "data_scope": run.data_scope,
            "period": run.period, "engine_version": run.engine_version,
            "citizens_processed": len(citizen_flows),
            "total_income": round(sum(x.income for x in citizen_flows), 2),
            "total_consumption": round(total_consumption, 2),
            "total_tax": round(sum(x.tax for x in citizen_flows), 2),
            "total_assets": round(sum(x.closing_assets for x in citizen_flows), 2),
            "total_debt": round(sum(x.closing_debt for x in citizen_flows), 2),
            "business_count": len(business_flows),
            "total_business_revenue": round(sum(x.revenue for x in business_flows), 2),
            "total_business_cost": round(sum(x.payroll + x.operating_cost for x in business_flows), 2),
            "total_business_payroll": round(sum(x.payroll for x in business_flows), 2),
            "total_business_profit": round(sum(x.profit for x in business_flows), 2),
            "layoffs": sum(x.layoffs for x in business_flows),
            "hires": sum(x.hires for x in business_flows),
            "unserved_market_demand": round(max(0.0, total_market_demand - total_consumer_sales), 2),
            "intermediate_goods_trade": round(sum(supply_result["supplier_revenue"].values()), 2),
            "total_production_value": round(total_production_value, 2),
            "total_production_shortfall": round(total_production_shortfall, 2),
            "supply_chain_fill_ratio": round(
                sum(supply_result["buyer_fill_ratio"].values()) / len(supply_result["buyer_fill_ratio"]), 6
            ) if supply_result["buyer_fill_ratio"] else 1.0,
            "supply_links_processed": len(supply_result["deliveries"]),
            "market_concentration_hhi": round(sum(
                (market_allocations.get(b.id, {}).get("revenue", 0.0) / total_market_demand) ** 2
                for b in businesses
            ), 6) if total_market_demand else 0.0,
        }

    return app


app = create_app()
