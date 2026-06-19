from datetime import date

from fastapi import APIRouter, Depends

from retail_forecast.api.dependencies import get_database
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.product import Product
from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.infrastructure.data.postgres import PostgresDatabase
from retail_forecast.infrastructure.data.repositories.postgres_inventory import (
    PostgresInventoryRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_product import (
    PostgresProductRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_sales_data import (
    PostgresSalesDataRepository,
)

router = APIRouter(prefix="/ingest", tags=["ingestion"])


@router.post("/products", status_code=201)
async def create_product(body: Product, db: PostgresDatabase = Depends(get_database)):
    repo = PostgresProductRepository(db)
    return await repo.create(body)


@router.post("/sales-data", status_code=201)
async def upload_sales(
    body: list[SalesRecord],
    db: PostgresDatabase = Depends(get_database),
):
    repo = PostgresSalesDataRepository(db)
    count = await repo.create_batch(body)
    return {"inserted": count}


@router.post("/inventory", status_code=201)
async def upsert_inventory(
    body: InventoryRecord,
    db: PostgresDatabase = Depends(get_database),
):
    repo = PostgresInventoryRepository(db)
    if body.recorded_at is None:
        body.recorded_at = date.today()
    return await repo.upsert(body)
