from datetime import date
from uuid import UUID

from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.domain.repositories.sales_data import SalesDataRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_record(row) -> SalesRecord:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return SalesRecord(**data)


class PostgresSalesDataRepository(SalesDataRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def get_by_product(self, product_id: str, start: date, end: date) -> list[SalesRecord]:
        rows = await self.db.fetch(
            """
            SELECT id, product_id, sale_date, quantity, store_id, price, is_promo
            FROM sales_data
            WHERE product_id = $1 AND sale_date >= $2 AND sale_date <= $3
            ORDER BY sale_date
            """,
            product_id, start, end,
        )
        return [_row_to_record(r) for r in rows]

    async def get_all_products(self) -> list[str]:
        rows = await self.db.fetch("SELECT DISTINCT product_id::text FROM sales_data")
        return [r["product_id"] for r in rows]

    async def create_batch(self, records: list[SalesRecord]) -> int:
        count = 0
        for r in records:
            await self.db.execute(
                """
                INSERT INTO sales_data (product_id, sale_date, quantity, store_id, price, is_promo)
                VALUES ($1, $2, $3, $4, $5, $6)
                """,
                r.product_id, r.sale_date, r.quantity, r.store_id, r.price, r.is_promo,
            )
            count += 1
        return count
