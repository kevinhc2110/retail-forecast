from datetime import date, timedelta

import pytest

from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.infrastructure.services.distribution_planner import (
    DefaultDistributionPlanner,
)


@pytest.fixture
def planner():
    return DefaultDistributionPlanner(default_stores=["store_001", "store_002"])


class TestPlan:
    async def test_distributes_across_stores(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=200, priority=1),
        ])
        assert len(plans) == 2
        assert plans[0].store_id == "store_001"
        assert plans[1].store_id == "store_002"

    async def test_even_split(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=100, priority=1),
        ])
        assert plans[0].allocated_quantity == 50
        assert plans[1].allocated_quantity == 50

    async def test_uneven_split_remainder(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=101, priority=1),
        ])
        assert plans[0].allocated_quantity == 51
        assert plans[1].allocated_quantity == 50

    async def test_inherits_priority(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=100, priority=2),
        ])
        assert plans[0].priority == 2
        assert plans[1].priority == 2

    async def test_skips_zero_allocation(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=0, priority=1),
        ])
        assert len(plans) == 0

    async def test_three_stores(self):
        planner = DefaultDistributionPlanner(default_stores=["a", "b", "c"])
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=100, priority=1),
        ])
        assert len(plans) == 3

    async def test_week_start_is_monday(self, planner):
        plans = await planner.plan([
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=100, priority=1),
        ])
        today = date.today()
        expected_week_start = today - timedelta(days=today.weekday())
        assert plans[0].week_start == expected_week_start

    async def test_empty_production_plans(self, planner):
        plans = await planner.plan([])
        assert plans == []
