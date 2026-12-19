from sqlalchemy import create_engine, inspect, text

from app.database import upgrade_prototype_schema


def test_additive_prototype_schema_upgrade_is_idempotent():
    test_engine = create_engine("sqlite://")
    with test_engine.begin() as connection:
        connection.execute(text(
            "CREATE TABLE businesses (id INTEGER PRIMARY KEY, code VARCHAR(32))"
        ))
        connection.execute(text(
            "CREATE TABLE citizen_monthly_ledgers (id INTEGER PRIMARY KEY, citizen_id INTEGER)"
        ))
        connection.execute(text(
            "CREATE TABLE business_monthly_ledgers (id INTEGER PRIMARY KEY, business_id INTEGER)"
        ))

    upgrade_prototype_schema(test_engine)
    upgrade_prototype_schema(test_engine)

    inspector = inspect(test_engine)
    business_columns = {column["name"] for column in inspector.get_columns("businesses")}
    ledger_columns = {column["name"] for column in inspector.get_columns("citizen_monthly_ledgers")}
    assert "loss_streak" in business_columns
    assert "productivity_index" in business_columns
    assert "price_index" in business_columns
    assert "quality_index" in business_columns
    assert "monthly_capacity" in business_columns
    assert "market_share" in business_columns
    assert "product_name" in business_columns
    assert "product_category" in business_columns
    assert "inventory_value" in business_columns
    assert "raw_material_inventory_value" in business_columns
    assert "employer_id" in ledger_columns
    assert "occupation" in ledger_columns
    business_ledger_columns = {column["name"] for column in inspector.get_columns("business_monthly_ledgers")}
    assert "market_share" in business_ledger_columns
    assert "capacity_utilization" in business_ledger_columns
    assert "input_cost" in business_ledger_columns
    assert "supply_fill_ratio" in business_ledger_columns
    assert "production_value" in business_ledger_columns
    assert "sales_from_inventory" in business_ledger_columns
    assert "closing_inventory_value" in business_ledger_columns
    assert "closing_raw_material_inventory_value" in business_ledger_columns
    assert "labor_capacity_value" in business_ledger_columns
    assert "production_shortfall" in business_ledger_columns
