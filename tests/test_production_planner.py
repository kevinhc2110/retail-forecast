from datetime import date, timedelta

import pytest

from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.infrastructure.services.production_planner import (
    DefaultProductionPlanner,
)


@pytest.fixture
def planner():
    return DefaultProductionPlanner(lead_weeks=2)


class TestPlan:
    async def test_creates_plans_from_risks(self, planner):
        risks = [
            StockRisk(product_id="p1", risk_level="critical", suggested_reorder_qty=150),
            StockRisk(product_id="p2", risk_level="low", suggested_reorder_qty=30),
        ]
        plans = await planner.plan(risks)
        assert len(plans) == 2

    async def test_rounds_up_to_batch_size(self, planner):
        risks = [StockRisk(product_id="p1", risk_level="high", suggested_reorder_qty=150)]
        plans = await planner.plan(risks)
        assert plans[0].planned_quantity == 200

    async def test_sorts_by_priority(self, planner):
        risks = [
            StockRisk(product_id="p2", risk_level="low", suggested_reorder_qty=100),
            StockRisk(product_id="p1", risk_level="critical", suggested_reorder_qty=100),
        ]
        plans = await planner.plan(risks)
        assert plans[0].product_id == "p1"
        assert plans[1].product_id == "p2"

    async def test_priority_mapping(self, planner):
        levels = {"critical": 1, "high": 2, "medium": 3, "low": 4}
        for level, expected in levels.items():
            risks = [StockRisk(product_id="p1", risk_level=level, suggested_reorder_qty=100)]
            plans = await planner.plan(risks)
            assert plans[0].priority == expected

    async def test_skips_zero_qty(self, planner):
        risks = [StockRisk(product_id="p1", risk_level="high", suggested_reorder_qty=0)]
        plans = await planner.plan(risks)
        assert len(plans) == 0

    async def test_skips_none_qty(self, planner):
        risks = [StockRisk(product_id="p1", risk_level="high", suggested_reorder_qty=None)]
        plans = await planner.plan(risks)
        assert len(plans) == 0

    async def test_week_start_is_monday(self, planner):
        risks = [StockRisk(product_id="p1", risk_level="medium", suggested_reorder_qty=100)]
        plans = await planner.plan(risks)
        today = date.today()
        expected_week_start = today - timedelta(days=today.weekday())
        assert plans[0].week_start == expected_week_start

    async def test_empty_risks(self, planner):
        plans = await planner.plan([])
        assert plans == []
