import pytest

from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.infrastructure.services.stock_risk_calculator import (
    DefaultStockRiskCalculator,
)


@pytest.fixture
def calculator():
    return DefaultStockRiskCalculator()


@pytest.fixture
def forecast():
    return ForecastResult(
        product_id="p1",
        forecast_date="2026-03-01",
        predicted_quantity=50.0,
    )


class TestCalculate:
    async def test_critical_risk(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=100)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.risk_level == "critical"
        assert risk.days_until_stockout == 2

    async def test_high_risk(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=500)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.risk_level == "high"
        assert risk.days_until_stockout == 10

    async def test_medium_risk(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=1000)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.risk_level == "medium"
        assert risk.days_until_stockout == 20

    async def test_low_risk(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=5000)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.risk_level == "low"
        assert risk.days_until_stockout == 100

    async def test_no_inventory(self, calculator, forecast):
        risk = await calculator.calculate(forecast, None, lead_time_days=7, safety_stock=10)
        assert risk.risk_level == "critical"
        assert risk.days_until_stockout == 0

    async def test_zero_demand(self, calculator, forecast):
        zero_forecast = ForecastResult(
            product_id="p1", forecast_date="2026-03-01", predicted_quantity=0,
        )
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=100)
        risk = await calculator.calculate(zero_forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.days_until_stockout == 999
        assert risk.risk_level == "low"

    async def test_suggested_reorder(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=100)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        expected = max(0, int(50 * 7 * 1.5) - 100 + 10)
        assert risk.suggested_reorder_qty == expected

    async def test_suggested_reorder_no_negative(self, calculator, forecast):
        inventory = InventoryRecord(product_id="p1", quantity_on_hand=5000)
        risk = await calculator.calculate(forecast, inventory, lead_time_days=7, safety_stock=10)
        assert risk.suggested_reorder_qty >= 0
