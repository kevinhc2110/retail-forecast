from datetime import date
from uuid import UUID

from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.repositories.forecast import ForecastResultRepository
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


def _row_to_result(row) -> ForecastResult:
    data = dict(row)
    if isinstance(data.get("product_id"), UUID):
        data["product_id"] = str(data["product_id"])
    return ForecastResult(**data)


class PostgresForecastResultRepository(ForecastResultRepository):

    def __init__(self, db: PostgresDatabase):
        self.db = db

    async def save(self, result: ForecastResult) -> int:
        row = await self.db.fetch(
            """
            INSERT INTO forecast_results (product_id, forecast_date, predicted_quantity, lower_bound, upper_bound, model_version)
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING id
            """,
            result.product_id, result.forecast_date, result.predicted_quantity,
            result.lower_bound, result.upper_bound, result.model_version,
        )
        return row[0]["id"]

    async def get_by_product(self, product_id: str, start: date, end: date) -> list[ForecastResult]:
        rows = await self.db.fetch(
            """
            SELECT * FROM forecast_results
            WHERE product_id = $1 AND forecast_date >= $2 AND forecast_date <= $3
            ORDER BY forecast_date
            """,
            product_id, start, end,
        )
        return [_row_to_result(r) for r in rows]

    async def get_latest_by_product(self, product_id: str) -> ForecastResult | None:
        rows = await self.db.fetch(
            """
            SELECT * FROM forecast_results
            WHERE product_id = $1 AND forecast_date >= CURRENT_DATE
            ORDER BY forecast_date ASC
            LIMIT 1
            """,
            product_id,
        )
        if rows:
            return _row_to_result(rows[0])
        rows = await self.db.fetch(
            """
            SELECT * FROM forecast_results
            WHERE product_id = $1
            ORDER BY forecast_date DESC
            LIMIT 1
            """,
            product_id,
        )
        return _row_to_result(rows[0]) if rows else None

    async def get_all(self) -> list[ForecastResult]:
        rows = await self.db.fetch(
            "SELECT * FROM forecast_results ORDER BY product_id, forecast_date"
        )
        return [_row_to_result(r) for r in rows]
