from uuid import UUID

from retail_forecast.domain.models.stock_risk import StockRisk
from retail_forecast.domain.repositories.stock_risk import StockRiskRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_risk(row) -> StockRisk:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return StockRisk(**data)


class PostgresStockRiskRepository(StockRiskRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def save(self, risk: StockRisk) -> int:
        row = await self.db.fetch(
            """
            INSERT INTO stock_risk (product_id, risk_level, suggested_reorder_qty, days_until_stockout)
            VALUES ($1, $2, $3, $4)
            RETURNING id
            """,
            risk.product_id, risk.risk_level, risk.suggested_reorder_qty, risk.days_until_stockout,
        )
        return row[0]["id"]

    async def get_by_product(self, product_id: str) -> StockRisk | None:
        rows = await self.db.fetch(
            "SELECT * FROM stock_risk WHERE product_id = $1 ORDER BY calculated_at DESC LIMIT 1",
            product_id,
        )
        return _row_to_risk(rows[0]) if rows else None

    async def get_all(self) -> list[StockRisk]:
        rows = await self.db.fetch(
            "SELECT DISTINCT ON (product_id) * FROM stock_risk ORDER BY product_id, calculated_at DESC"
        )
        return [_row_to_risk(r) for r in rows]
