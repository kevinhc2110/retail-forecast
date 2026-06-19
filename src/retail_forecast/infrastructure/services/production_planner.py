from datetime import date, timedelta

from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.domain.services.production_planner import ProductionPlanner

PRIORITY_MAP = {"critical": 1, "high": 2, "medium": 3, "low": 4}
BATCH_SIZE = 100


class DefaultProductionPlanner(ProductionPlanner):

    def __init__(self, lead_weeks: int = 2):
        self.lead_weeks = lead_weeks

    async def plan(self, risks: list[StockRisk]) -> list[ProductionPlan]:
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        plans = []
        for risk in risks:
            qty = risk.suggested_reorder_qty or 0
            if qty <= 0:
                continue
            qty = ((qty + BATCH_SIZE - 1) // BATCH_SIZE) * BATCH_SIZE
            plans.append(ProductionPlan(
                product_id=risk.product_id,
                week_start=week_start,
                planned_quantity=qty,
                priority=PRIORITY_MAP.get(risk.risk_level, 4),
            ))
        plans.sort(key=lambda p: p.priority)
        return plans
