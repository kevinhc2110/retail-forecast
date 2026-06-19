from datetime import date, timedelta

from retail_forecast.domain.repositories.forecast import ForecastResultRepository
from retail_forecast.domain.repositories.inventory import InventoryRepository
from retail_forecast.domain.repositories.product import ProductRepository
from retail_forecast.domain.repositories.stock_risk import StockRiskRepository
from retail_forecast.domain.services.stock_risk_calculator import StockRiskCalculator
from retail_forecast.infrastructure.services.stock_risk_calculator import (
    DefaultStockRiskCalculator,
)


class CalculateStockRisk:

    def __init__(
        self,
        forecast_repo: ForecastResultRepository,
        inventory_repo: InventoryRepository,
        product_repo: ProductRepository,
        risk_repo: StockRiskRepository,
        calculator: StockRiskCalculator | None = None,
    ):
        self.forecast_repo = forecast_repo
        self.inventory_repo = inventory_repo
        self.product_repo = product_repo
        self.risk_repo = risk_repo
        self.calculator = calculator or DefaultStockRiskCalculator()

    async def execute(self) -> str:
        products = await self.product_repo.get_all()
        if not products:
            return "no_products"

        today = date.today()

        for product in products:
            existing = await self.risk_repo.get_by_product(product.id)
            if existing is not None and existing.calculated_at is not None:
                if existing.calculated_at.date() == today:
                    continue

            forecast = await self.forecast_repo.get_latest_by_product(product.id)
            if forecast is None:
                continue

            inventory = await self.inventory_repo.get_by_product(product.id)
            risk = await self.calculator.calculate(
                forecast=forecast,
                inventory=inventory,
                lead_time_days=product.lead_time_days,
                safety_stock=product.safety_stock,
            )
            await self.risk_repo.save(risk)

        return "risks_calculated"
