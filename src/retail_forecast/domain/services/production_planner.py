from abc import ABC, abstractmethod

from retail_forecast.domain.models.production_plan import ProductionPlan
from retail_forecast.domain.models.stock_risk import StockRisk


class ProductionPlanner(ABC):

    @abstractmethod
    async def plan(self, risks: list[StockRisk]) -> list[ProductionPlan]:
        ...
