from datetime import date, timedelta

from retail_forecast.domain.repositories.production_plan import ProductionPlanRepository
from retail_forecast.domain.repositories.stock_risk import StockRiskRepository
from retail_forecast.domain.services.production_planner import ProductionPlanner
from retail_forecast.infrastructure.services.production_planner import (
    DefaultProductionPlanner,
)


class RunProductionPlan:

    def __init__(
        self,
        risk_repo: StockRiskRepository,
        plan_repo: ProductionPlanRepository,
        planner: ProductionPlanner | None = None,
    ):
        self.risk_repo = risk_repo
        self.plan_repo = plan_repo
        self.planner = planner or DefaultProductionPlanner()

    async def execute(self) -> str:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        existing_plans = await self.plan_repo.get_by_week(week_start)
        if existing_plans:
            return "already_planned"

        risks = await self.risk_repo.get_all()
        if not risks:
            return "no_risks"

        plans = await self.planner.plan(risks)
        for plan in plans:
            await self.plan_repo.save(plan)

        return "production_planned"
