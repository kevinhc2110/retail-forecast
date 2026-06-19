from fastapi import APIRouter, Depends

from retail_forecast.api.dependencies import get_database
from retail_forecast.infrastructure.data.postgres import PostgresDatabase
from retail_forecast.infrastructure.data.repositories.postgres_product import (
    PostgresProductRepository,
)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/")
async def list_products(db: PostgresDatabase = Depends(get_database)):
    repo = PostgresProductRepository(db)
    return await repo.get_all()
