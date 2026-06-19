from datetime import date, timedelta

from retail_forecast.domain.models.distribution_plan import DistributionPlan
from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.services.distribution_planner import DistributionPlanner


class DefaultDistributionPlanner(DistributionPlanner):

    def __init__(self, default_stores: list[str] | None = None):
        self.default_stores = default_stores or ["store_001", "store_002"]

    async def plan(self, production_plans: list[ProductionPlan]) -> list[DistributionPlan]:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        plans = []
        for prod_plan in production_plans:
            qty_per_store = prod_plan.planned_quantity // len(self.default_stores)
            remainder = prod_plan.planned_quantity % len(self.default_stores)
            for i, store in enumerate(self.default_stores):
                alloc = qty_per_store + (1 if i < remainder else 0)
                if alloc <= 0:
                    continue
                plans.append(DistributionPlan(
                    product_id=prod_plan.product_id,
                    store_id=store,
                    week_start=week_start,
                    allocated_quantity=alloc,
                    priority=prod_plan.priority,
                ))
        return plans
