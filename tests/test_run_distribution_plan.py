from datetime import date, timedelta
from unittest.mock import AsyncMock

import pytest

from retail_forecast.application.use_cases.run_distribution_plan import RunDistributionPlan
from retail_forecast.domain.models.distribution_plan import DistributionPlan
from retail_forecast.domain.models.production_plan import ProductionPlan


@pytest.fixture
def use_case():
    plan_repo = AsyncMock()
    plan_repo.get_by_week.return_value = [
        ProductionPlan(product_id="p1", week_start=date.today(), planned_quantity=200, priority=1),
    ]

    dist_repo = AsyncMock()
    dist_repo.get_by_week.return_value = []
    dist_repo.save.return_value = 1

    planner = AsyncMock()
    planner.plan.return_value = [
        DistributionPlan(product_id="p1", store_id="s1", week_start=date.today(), allocated_quantity=100, priority=1),
        DistributionPlan(product_id="p1", store_id="s2", week_start=date.today(), allocated_quantity=100, priority=1),
    ]

    uc = RunDistributionPlan(
        plan_repo=plan_repo,
        dist_repo=dist_repo,
        planner=planner,
    )
    return uc


class TestRunDistributionPlan:
    async def test_runs_distribution(self, use_case):
        result = await use_case.execute()
        assert result == "distribution_planned"
        assert use_case.dist_repo.save.await_count == 2

    async def test_skips_if_already_distributed_this_week(self, use_case):
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        use_case.dist_repo.get_by_week.return_value = [
            DistributionPlan(product_id="p1", store_id="s1", week_start=week_start, allocated_quantity=100, priority=1),
        ]
        result = await use_case.execute()
        assert result == "already_distributed"
        assert use_case.dist_repo.save.await_count == 0

    async def test_no_production_plans(self, use_case):
        use_case.plan_repo.get_by_week.return_value = []
        result = await use_case.execute()
        assert result == "no_plans"

    async def test_multiple_products(self, use_case):
        use_case.planner.plan.return_value = [
            DistributionPlan(product_id="p1", store_id="s1", week_start=date.today(), allocated_quantity=100, priority=1),
            DistributionPlan(product_id="p2", store_id="s1", week_start=date.today(), allocated_quantity=50, priority=2),
        ]
        result = await use_case.execute()
        assert result == "distribution_planned"
        assert use_case.dist_repo.save.await_count == 2
