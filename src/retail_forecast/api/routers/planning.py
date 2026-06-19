from datetime import date, timedelta

from fastapi import APIRouter, Depends

from retail_forecast.api.dependencies import get_database
from retail_forecast.application.use_cases.calculate_stock_risk import CalculateStockRisk
from retail_forecast.application.use_cases.run_distribution_plan import RunDistributionPlan
from retail_forecast.application.use_cases.run_production_plan import RunProductionPlan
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
from retail_forecast.infrastructure.data.repositories.postgres_stock_risk import (
    PostgresStockRiskRepository,
)

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("/production")
async def get_production_plans(db: PostgresDatabase = Depends(get_database)):
    repo = PostgresProductionPlanRepository(db)
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    return await repo.get_by_week(week_start)


@router.get("/distribution")
async def get_distribution_plans(db: PostgresDatabase = Depends(get_database)):
    repo = PostgresDistributionPlanRepository(db)
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    return await repo.get_by_week(week_start)


@router.get("/risks")
async def get_stock_risks(db: PostgresDatabase = Depends(get_database)):
    repo = PostgresStockRiskRepository(db)
    return await repo.get_all()


@router.post("/calculate-risk")
async def calculate_stock_risk(db: PostgresDatabase = Depends(get_database)):
    use_case = CalculateStockRisk(
        forecast_repo=PostgresForecastResultRepository(db),
        inventory_repo=PostgresInventoryRepository(db),
        product_repo=PostgresProductRepository(db),
        risk_repo=PostgresStockRiskRepository(db),
    )
    result = await use_case.execute()
    return {"status": result}


@router.post("/run-production")
async def run_production_plan(db: PostgresDatabase = Depends(get_database)):
    use_case = RunProductionPlan(
        risk_repo=PostgresStockRiskRepository(db),
        plan_repo=PostgresProductionPlanRepository(db),
    )
    result = await use_case.execute()
    return {"status": result}


@router.post("/run-distribution")
async def run_distribution_plan(db: PostgresDatabase = Depends(get_database)):
    use_case = RunDistributionPlan(
        plan_repo=PostgresProductionPlanRepository(db),
        dist_repo=PostgresDistributionPlanRepository(db),
    )
    result = await use_case.execute()
    return {"status": result}
