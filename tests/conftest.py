from datetime import date, datetime, timedelta

import pytest

from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.product import Product
from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.domain.models.production_plan import ProductionPlan


@pytest.fixture
def sample_product() -> Product:
    return Product(
        id="p1",
        sku="SKU-001",
        name="Test Product",
        category="test",
        unit_cost=10.0,
        unit_price=15.0,
        lead_time_days=7,
        safety_stock=10,
    )


@pytest.fixture
def sample_sales_records() -> list[SalesRecord]:
    start = date(2026, 1, 1)
    return [
        SalesRecord(product_id="p1", sale_date=start + timedelta(days=i), quantity=11 + i)
        for i in range(59)
    ]


@pytest.fixture
def sample_forecast() -> ForecastResult:
    return ForecastResult(
        id=1,
        product_id="p1",
        forecast_date=date(2026, 3, 1),
        predicted_quantity=50.0,
        lower_bound=40.0,
        upper_bound=60.0,
        model_version="lightgbm-1",
        generated_at=datetime(2026, 2, 28, 12, 0, 0),
    )


@pytest.fixture
def sample_inventory() -> InventoryRecord:
    return InventoryRecord(
        id=1,
        product_id="p1",
        store_id="store_001",
        quantity_on_hand=200,
        quantity_committed=20,
        recorded_at=date(2026, 2, 28),
    )


@pytest.fixture
def sample_risks() -> list[StockRisk]:
    return [
        StockRisk(
            id=1,
            product_id="p1",
            risk_level="critical",
            suggested_reorder_qty=200,
            days_until_stockout=3,
        ),
        StockRisk(
            id=2,
            product_id="p2",
            risk_level="low",
            suggested_reorder_qty=50,
            days_until_stockout=30,
        ),
    ]


@pytest.fixture
def sample_production_plans() -> list[ProductionPlan]:
    return [
        ProductionPlan(
            id=1,
            product_id="p1",
            week_start=date(2026, 3, 2),
            planned_quantity=200,
            priority=1,
        ),
        ProductionPlan(
            id=2,
            product_id="p2",
            week_start=date(2026, 3, 2),
            planned_quantity=100,
            priority=4,
        ),
    ]


class MockRedis:
    def __init__(self):
        self._store: dict[str, str] = {}

    async def get(self, key: str) -> str | None:
        return self._store.get(key)

    async def set(self, key: str, value: str) -> None:
        self._store[key] = value

    async def close(self) -> None:
        pass


@pytest.fixture
def mock_redis():
    return MockRedis()


class MockDB:
    async def fetch(self, query: str, *args):
        return []

    async def execute(self, query: str, *args):
        pass

    async def connect(self):
        pass

    async def disconnect(self):
        pass


@pytest.fixture
def mock_db():
    return MockDB()
