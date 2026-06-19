from datetime import date, datetime

import pytest
from pydantic import ValidationError

from retail_forecast.domain.models.product import Product
from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.models.distribution_plan import DistributionPlan


class TestProduct:
    def test_valid_product(self):
        p = Product(sku="ABC", name="Test", lead_time_days=5, safety_stock=20)
        assert p.sku == "ABC"
        assert p.name == "Test"
        assert p.lead_time_days == 5
        assert p.safety_stock == 20

    def test_defaults(self):
        p = Product(sku="X", name="Y")
        assert p.lead_time_days == 7
        assert p.safety_stock == 0
        assert p.category is None

    def test_requires_sku(self):
        with pytest.raises(ValidationError):
            Product(name="No SKU")

    def test_requires_name(self):
        with pytest.raises(ValidationError):
            Product(sku="N")


class TestSalesRecord:
    def test_valid_record(self):
        r = SalesRecord(product_id="p1", sale_date=date.today(), quantity=10)
        assert r.quantity == 10

    def test_defaults(self):
        r = SalesRecord(product_id="p1", sale_date=date.today(), quantity=5)
        assert r.store_id is None
        assert r.is_promo is False

    def test_negative_quantity(self):
        r = SalesRecord(product_id="p1", sale_date=date.today(), quantity=-1)
        assert r.quantity == -1


class TestInventory:
    def test_valid(self):
        inv = InventoryRecord(product_id="p1", quantity_on_hand=100)
        assert inv.quantity_on_hand == 100
        assert inv.quantity_committed == 0

    def test_default_recorded_at(self):
        inv = InventoryRecord(product_id="p1", quantity_on_hand=50)
        assert inv.recorded_at is None


class TestForecastResult:
    def test_valid(self):
        f = ForecastResult(
            product_id="p1",
            forecast_date=date(2026, 1, 1),
            predicted_quantity=100.0,
        )
        assert f.predicted_quantity == 100.0
        assert f.lower_bound is None

    def test_with_bounds(self):
        f = ForecastResult(
            product_id="p1",
            forecast_date=date(2026, 1, 1),
            predicted_quantity=100.0,
            lower_bound=80.0,
            upper_bound=120.0,
        )
        assert f.lower_bound == 80.0
        assert f.upper_bound == 120.0


class TestStockRisk:
    def test_valid(self):
        r = StockRisk(product_id="p1", risk_level="high")
        assert r.risk_level == "high"


class TestProductionPlan:
    def test_valid(self):
        p = ProductionPlan(
            product_id="p1",
            week_start=date(2026, 1, 5),
            planned_quantity=100,
        )
        assert p.planned_quantity == 100
        assert p.status == "pending"


class TestDistributionPlan:
    def test_valid(self):
        p = DistributionPlan(
            product_id="p1",
            store_id="store_001",
            week_start=date(2026, 1, 5),
            allocated_quantity=50,
        )
        assert p.allocated_quantity == 50
        assert p.status == "pending"
