from datetime import date, timedelta
from unittest.mock import AsyncMock

import pytest

from retail_forecast.application.use_cases.run_production_plan import RunProductionPlan
from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.models.stock_risk import StockRisk


@pytest.fixture
def use_case():
    risk_repo = AsyncMock()
    risk_repo.get_all.return_value = [
        StockRisk(product_id="p1", risk_level="high", suggested_reorder_qty=150),
    ]

    plan_repo = AsyncMock()
    plan_repo.get_by_week.return_value = []
    plan_repo.save.return_value = 1

    planner = AsyncMock()
    planner.plan.return_value = [
        ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=200, priority=1),
    ]

    uc = RunProductionPlan(
        risk_repo=risk_repo,
        plan_repo=plan_repo,
        planner=planner,
    )
    return uc


class TestRunProductionPlan:
    async def test_runs_plan(self, use_case):
        result = await use_case.execute()
        assert result == "production_planned"
        assert use_case.plan_repo.save.await_count == 1

    async def test_skips_if_already_planned_this_week(self, use_case):
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        use_case.plan_repo.get_by_week.return_value = [
            ProductionPlan(product_id="p1", week_start=week_start, planned_quantity=100, priority=1),
        ]
        result = await use_case.execute()
        assert result == "already_planned"
        assert use_case.plan_repo.save.await_count == 0

    async def test_no_risks(self, use_case):
        use_case.risk_repo.get_all.return_value = []
        result = await use_case.execute()
        assert result == "no_risks"

    async def test_multiple_plans(self, use_case):
        use_case.planner.plan.return_value = [
            ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=200, priority=1),
            ProductionPlan(product_id="p2", week_start=date.today(), planned_quantity=100, priority=2),
        ]
        result = await use_case.execute()
        assert result == "production_planned"
        assert use_case.plan_repo.save.await_count == 2
