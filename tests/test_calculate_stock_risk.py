from datetime import date, datetime
from unittest.mock import AsyncMock

import pytest

from retail_forecast.application.use_cases.calculate_stock_risk import CalculateStockRisk
from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.product import Product
from retail_forecast.domain.models.stock_risk import StockRisk


@pytest.fixture
def use_case():
    product_repo = AsyncMock()
    product_repo.get_all.return_value = [
        Product(id="p1", sku="A", name="P1", lead_time_days=7, safety_stock=10),
    ]

    forecast_repo = AsyncMock()
    forecast_repo.get_latest_by_product.return_value = ForecastResult(
        product_id="p1",
        forecast_date=date(2026, 3, 1),
        predicted_quantity=50,
    )

    inventory_repo = AsyncMock()
    inventory_repo.get_by_product.return_value = InventoryRecord(
        product_id="p1", quantity_on_hand=200,
    )

    risk_repo = AsyncMock()
    risk_repo.get_by_product.return_value = None

    calculator = AsyncMock()
    calculator.calculate.return_value = StockRisk(
        product_id="p1",
        risk_level="low",
        suggested_reorder_qty=100,
        days_until_stockout=30,
    )

    uc = CalculateStockRisk(
        forecast_repo=forecast_repo,
        inventory_repo=inventory_repo,
        product_repo=product_repo,
        risk_repo=risk_repo,
        calculator=calculator,
    )
    return uc


class TestCalculateStockRisk:
    async def test_calculates_risk(self, use_case):
        result = await use_case.execute()
        assert result == "risks_calculated"
        assert use_case.risk_repo.save.await_count == 1

    async def test_skips_already_calculated_today(self, use_case):
        use_case.risk_repo.get_by_product.return_value = StockRisk(
            product_id="p1",
            risk_level="low",
            calculated_at=datetime.now(),
        )
        result = await use_case.execute()
        assert result == "risks_calculated"
        assert use_case.risk_repo.save.await_count == 0

    async def test_skips_product_without_forecast(self, use_case):
        use_case.forecast_repo.get_latest_by_product.return_value = None
        result = await use_case.execute()
        assert result == "risks_calculated"
        assert use_case.risk_repo.save.await_count == 0

    async def test_no_products(self, use_case):
        use_case.product_repo.get_all.return_value = []
        result = await use_case.execute()
        assert result == "no_products"

    async def test_multiple_products(self, use_case):
        use_case.product_repo.get_all.return_value = [
            Product(id="p1", sku="A", name="P1", lead_time_days=7, safety_stock=10),
            Product(id="p2", sku="B", name="P2", lead_time_days=7, safety_stock=10),
        ]
        result = await use_case.execute()
        assert result == "risks_calculated"
        assert use_case.risk_repo.save.await_count == 2
