from abc import ABC, abstractmethod
from datetime import date

from retail_forecast.domain.models.production_plan import ProductionPlan


class ProductionPlanRepository(ABC):

    @abstractmethod
    async def save(self, plan: ProductionPlan) -> int:
        ...

    @abstractmethod
    async def get_by_week(self, week_start: date) -> list[ProductionPlan]:
        ...
