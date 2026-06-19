from datetime import date

from fastapi import APIRouter, Depends

from retail_forecast.api.dependencies import get_database, get_redis_pool
from retail_forecast.application.use_cases.generate_forecast import GenerateForecast
from retail_forecast.application.use_cases.train_forecast_model import TrainForecastModel
from retail_forecast.infrastructure.data.postgres import PostgresDatabase
from retail_forecast.infrastructure.data.repositories.postgres_forecast import (
    PostgresForecastResultRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_sales_data import (
    PostgresSalesDataRepository,
)
from retail_forecast.infrastructure.data.repositories.redis_model import RedisModelRepository

router = APIRouter(prefix="/forecasts", tags=["forecasts"])


@router.get("/")
async def list_forecasts(
    product_id: str | None = None,
    db: PostgresDatabase = Depends(get_database),
):
    repo = PostgresForecastResultRepository(db)
    if product_id:
        return await repo.get_by_product(product_id, date.min, date.max)
    sales_repo = PostgresSalesDataRepository(db)
    products = await sales_repo.get_all_products()
    results = []
    for pid in products:
        r = await repo.get_latest_by_product(pid)
        if r:
            results.append(r)
    return results


@router.post("/train")
async def train_forecast(
    db: PostgresDatabase = Depends(get_database),
    redis=Depends(get_redis_pool),
):
    use_case = TrainForecastModel(
        sales_repo=PostgresSalesDataRepository(db),
        forecast_repo=PostgresForecastResultRepository(db),
        model_repo=RedisModelRepository(redis),
    )
    result = await use_case.execute()
    return {"status": result}


@router.post("/generate")
async def generate_forecast(
    db: PostgresDatabase = Depends(get_database),
    redis=Depends(get_redis_pool),
):
    use_case = GenerateForecast(
        sales_repo=PostgresSalesDataRepository(db),
        forecast_repo=PostgresForecastResultRepository(db),
        model_repo=RedisModelRepository(redis),
    )
    result = await use_case.execute()
    return {"status": result}
