from uuid import UUID

from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.repositories.inventory import InventoryRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_record(row) -> InventoryRecord:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return InventoryRecord(**data)


class PostgresInventoryRepository(InventoryRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def get_by_product(self, product_id: str) -> InventoryRecord | None:
        rows = await self.db.fetch(
            """
            SELECT id, product_id, store_id, quantity_on_hand, quantity_committed, recorded_at
            FROM inventory
            WHERE product_id = $1
            ORDER BY recorded_at DESC
            LIMIT 1
            """,
            product_id,
        )
        return _row_to_record(rows[0]) if rows else None

    async def upsert(self, record: InventoryRecord) -> InventoryRecord:
        row = await self.db.fetch(
            """
            INSERT INTO inventory (product_id, store_id, quantity_on_hand, quantity_committed, recorded_at)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING *
            """,
            record.product_id, record.store_id,
            record.quantity_on_hand, record.quantity_committed,
            record.recorded_at,
        )
        return _row_to_record(row[0])
