from arq.connections import ArqRedis, RedisSettings, create_pool

from retail_forecast.application.use_cases.calculate_stock_risk import CalculateStockRisk
from retail_forecast.application.use_cases.generate_forecast import GenerateForecast
from retail_forecast.application.use_cases.run_distribution_plan import RunDistributionPlan
from retail_forecast.application.use_cases.run_production_plan import RunProductionPlan
from retail_forecast.application.use_cases.train_forecast_model import TrainForecastModel
from retail_forecast.infrastructure.settings import settings
from retail_forecast.infrastructure.data.postgres import PostgresDatabase
from retail_forecast.infrastructure.data.repositories.postgres_distribution_plan import (
    PostgresDistributionPlanRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_forecast import (
    PostgresForecastResultRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_inventory import (
    PostgresInventoryRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_product import (
    PostgresProductRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_production_plan import (
    PostgresProductionPlanRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_sales_data import (
    PostgresSalesDataRepository,
)
from retail_forecast.infrastructure.data.repositories.postgres_stock_risk import (
    PostgresStockRiskRepository,
)
from retail_forecast.infrastructure.data.repositories.redis_model import RedisModelRepository


async def startup(ctx):
    db = PostgresDatabase(dsn=settings.postgres_dsn)
    await db.connect()
    ctx["db"] = db
    redis = await create_pool(RedisSettings.from_dsn(settings.redis_url))
    ctx["redis"] = redis
    ctx["model_repo"] = RedisModelRepository(redis)


async def shutdown(ctx):
    await ctx["redis"].close()
    await ctx["db"].disconnect()


async def train_forecast_model(ctx):
    use_case = TrainForecastModel(
        sales_repo=PostgresSalesDataRepository(ctx["db"]),
        forecast_repo=PostgresForecastResultRepository(ctx["db"]),
        model_repo=ctx["model_repo"],
    )
    return await use_case.execute()


async def generate_forecast(ctx):
    use_case = GenerateForecast(
        sales_repo=PostgresSalesDataRepository(ctx["db"]),
        forecast_repo=PostgresForecastResultRepository(ctx["db"]),
        model_repo=ctx["model_repo"],
    )
    return await use_case.execute()


async def calculate_stock_risk(ctx):
    db: PostgresDatabase = ctx["db"]
    use_case = CalculateStockRisk(
        forecast_repo=PostgresForecastResultRepository(db),
        inventory_repo=PostgresInventoryRepository(db),
        product_repo=PostgresProductRepository(db),
        risk_repo=PostgresStockRiskRepository(db),
    )
    return await use_case.execute()


async def run_production_plan(ctx):
    db: PostgresDatabase = ctx["db"]
    use_case = RunProductionPlan(
        risk_repo=PostgresStockRiskRepository(db),
        plan_repo=PostgresProductionPlanRepository(db),
    )
    return await use_case.execute()


async def run_distribution_plan(ctx):
    db: PostgresDatabase = ctx["db"]
    use_case = RunDistributionPlan(
        plan_repo=PostgresProductionPlanRepository(db),
        dist_repo=PostgresDistributionPlanRepository(db),
    )
    return await use_case.execute()
