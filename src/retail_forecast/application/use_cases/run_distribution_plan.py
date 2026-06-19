from datetime import date, timedelta

from retail_forecast.domain.repositories.distribution_plan import DistributionPlanRepository
from retail_forecast.domain.repositories.production_plan import ProductionPlanRepository
from retail_forecast.domain.services.distribution_planner import DistributionPlanner
from retail_forecast.infrastructure.services.distribution_planner import (
    DefaultDistributionPlanner,
)


class RunDistributionPlan:

    def __init__(
        self,
        plan_repo: ProductionPlanRepository,
        dist_repo: DistributionPlanRepository,
        planner: DistributionPlanner | None = None,
    ):
        self.plan_repo = plan_repo
        self.dist_repo = dist_repo
        self.planner = planner or DefaultDistributionPlanner()

    async def execute(self) -> str:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        existing_dist = await self.dist_repo.get_by_week(week_start)
        if existing_dist:
            return "already_distributed"

        production_plans = await self.plan_repo.get_by_week(week_start)
        if not production_plans:
            return "no_plans"

        plans = await self.planner.plan(production_plans)
        for plan in plans:
            await self.dist_repo.save(plan)

        return "distribution_planned"
