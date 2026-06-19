from datetime import date
from uuid import UUID

from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.repositories.production_plan import ProductionPlanRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_plan(row) -> ProductionPlan:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return ProductionPlan(**data)


class PostgresProductionPlanRepository(ProductionPlanRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def save(self, plan: ProductionPlan) -> int:
        row = await self.db.fetch(
            """
            INSERT INTO production_plans (product_id, week_start, planned_quantity, priority, status)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id
            """,
            plan.product_id, plan.week_start, plan.planned_quantity, plan.priority, plan.status,
        )
        return row[0]["id"]

    async def get_by_week(self, week_start: date) -> list[ProductionPlan]:
        rows = await self.db.fetch(
            "SELECT * FROM production_plans WHERE week_start = $1 ORDER BY priority",
            week_start,
        )
        return [_row_to_plan(r) for r in rows]
