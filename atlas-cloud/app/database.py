import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


def make_engine(url: str | None = None):
    database_url = url or os.getenv(
        "DATABASE_URL",
        "sqlite:///./atlas_dev.db",
    )
    kwargs = {"pool_pre_ping": True}
    if database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    return create_engine(database_url, **kwargs)


engine = make_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session


def upgrade_prototype_schema(target_engine=None) -> None:
    """Apply small, idempotent additive upgrades for pre-Alembic prototype databases."""
    from sqlalchemy import inspect, text

    target = target_engine or engine
    inspector = inspect(target)
    tables = set(inspector.get_table_names())
    dialect = target.dialect.name

    with target.begin() as connection:
        if "businesses" in tables:
            columns = {item["name"] for item in inspector.get_columns("businesses")}
            additions = {
                "loss_streak": "INTEGER NOT NULL DEFAULT 0",
                "productivity_index": "FLOAT NOT NULL DEFAULT 1.0",
                "price_index": "FLOAT NOT NULL DEFAULT 1.0",
                "quality_index": "FLOAT NOT NULL DEFAULT 1.0",
                "monthly_capacity": "FLOAT NOT NULL DEFAULT 10000000.0",
                "market_share": "FLOAT NOT NULL DEFAULT 0.0",
                "product_name": "VARCHAR(100) NOT NULL DEFAULT '기본상품'",
                "product_category": "VARCHAR(80) NOT NULL DEFAULT '일반재화'",
                "inventory_value": "FLOAT NOT NULL DEFAULT 0.0",
                "raw_material_inventory_value": "FLOAT NOT NULL DEFAULT 0.0",
            }
            for column, definition in additions.items():
                if column not in columns:
                    connection.execute(text(
                        f"ALTER TABLE businesses ADD COLUMN {column} {definition}"
                    ))

        if "business_monthly_ledgers" in tables:
            columns = {item["name"] for item in inspector.get_columns("business_monthly_ledgers")}
            ledger_additions = {
                "market_share": "FLOAT NOT NULL DEFAULT 0.0",
                "capacity_utilization": "FLOAT NOT NULL DEFAULT 0.0",
                "input_cost": "FLOAT NOT NULL DEFAULT 0.0",
                "supply_fill_ratio": "FLOAT NOT NULL DEFAULT 1.0",
                "production_value": "FLOAT NOT NULL DEFAULT 0.0",
                "sales_from_inventory": "FLOAT NOT NULL DEFAULT 0.0",
                "closing_inventory_value": "FLOAT NOT NULL DEFAULT 0.0",
                "closing_raw_material_inventory_value": "FLOAT NOT NULL DEFAULT 0.0",
                "labor_capacity_value": "FLOAT NOT NULL DEFAULT 0.0",
                "production_shortfall": "FLOAT NOT NULL DEFAULT 0.0",
            }
            for column, definition in ledger_additions.items():
                if column not in columns:
                    connection.execute(text(
                        f"ALTER TABLE business_monthly_ledgers ADD COLUMN {column} {definition}"
                    ))

        if "citizen_monthly_ledgers" in tables:
            columns = {item["name"] for item in inspector.get_columns("citizen_monthly_ledgers")}
            if "employer_id" not in columns:
                if dialect == "sqlite":
                    statement = (
                        "ALTER TABLE citizen_monthly_ledgers "
                        "ADD COLUMN employer_id INTEGER NULL REFERENCES businesses(id)"
                    )
                else:
                    statement = (
                        "ALTER TABLE citizen_monthly_ledgers "
                        "ADD COLUMN employer_id INTEGER NULL REFERENCES businesses(id)"
                    )
                connection.execute(text(statement))
            if "occupation" not in columns:
                connection.execute(text(
                    "ALTER TABLE citizen_monthly_ledgers "
                    "ADD COLUMN occupation VARCHAR(80) NOT NULL DEFAULT '미상'"
                ))
