from datetime import date
from uuid import UUID

from retail_forecast.domain.models.distribution_plan import DistributionPlan
from retail_forecast.domain.repositories.distribution_plan import DistributionPlanRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_plan(row) -> DistributionPlan:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return DistributionPlan(**data)


class PostgresDistributionPlanRepository(DistributionPlanRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def save(self, plan: DistributionPlan) -> int:
        row = await self.db.fetch(
            """
            INSERT INTO distribution_plans (product_id, store_id, week_start, allocated_quantity, priority, status)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id
            """,
            plan.product_id, plan.store_id, plan.week_start,
            plan.allocated_quantity, plan.priority, plan.status,
        )
        return row[0]["id"]

    async def get_by_week(self, week_start: date) -> list[DistributionPlan]:
        rows = await self.db.fetch(
            "SELECT * FROM distribution_plans WHERE week_start = $1 ORDER BY priority",
            week_start,
        )
        return [_row_to_plan(r) for r in rows]
