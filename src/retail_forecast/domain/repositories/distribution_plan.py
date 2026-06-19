from abc import ABC, abstractmethod
from datetime import date

from retail_forecast.domain.models.distribution_plan import DistributionPlan


class DistributionPlanRepository(ABC):

    @abstractmethod
    async def save(self, plan: DistributionPlan) -> int:
        ...

    @abstractmethod
    async def get_by_week(self, week_start: date) -> list[DistributionPlan]:
        ...
