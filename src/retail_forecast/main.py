from contextlib import asynccontextmanager

from arq.connections import RedisSettings, create_pool
from fastapi import FastAPI

from retail_forecast.api.routers.forecasts import router as forecasts_router
from retail_forecast.api.routers.ingestion import router as ingestion_router
from retail_forecast.api.routers.planning import router as planning_router
from retail_forecast.api.routers.products import router as products_router
from retail_forecast.infrastructure.settings import settings
from retail_forecast.infrastructure.data.postgres import PostgresDatabase


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = PostgresDatabase(dsn=settings.postgres_dsn)
    await db.connect()
    app.state.db = db
    redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    app.state.redis = redis
    yield
    await redis.close()
    await db.disconnect()


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

app.include_router(forecasts_router)
app.include_router(planning_router)
app.include_router(ingestion_router)
app.include_router(products_router)
