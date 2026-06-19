from uuid import UUID

from retail_forecast.domain.models.product import Product
from retail_forecast.domain.repositories.product import ProductRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_product(row) -> Product:
    data = dict(row)
    if isinstance(data.get("id"), UUID):
        data["id"] = str(data["id"])
    return Product(**data)


class PostgresProductRepository(ProductRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def get_all(self) -> list[Product]:
        rows = await self.db.fetch("SELECT * FROM products ORDER BY name")
        return [_row_to_product(r) for r in rows]

    async def get_by_id(self, product_id: str) -> Product | None:
        row = await self.db.fetch("SELECT * FROM products WHERE id = $1", product_id)
        return _row_to_product(row[0]) if row else None

    async def get_by_sku(self, sku: str) -> Product | None:
        row = await self.db.fetch("SELECT * FROM products WHERE sku = $1", sku)
        return _row_to_product(row[0]) if row else None

    async def create(self, product: Product) -> Product:
        row = await self.db.fetch(
            """
            INSERT INTO products (sku, name, category, unit_cost, unit_price, lead_time_days, safety_stock)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING *
            """,
            product.sku, product.name, product.category,
            product.unit_cost, product.unit_price,
            product.lead_time_days, product.safety_stock,
        )
        return _row_to_product(row[0])
