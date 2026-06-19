from abc import ABC, abstractmethod

from retail_forecast.domain.models.distribution_plan import DistributionPlan
from retail_forecast.domain.models.production_plan import ProductionPlan


class DistributionPlanner(ABC):

    @abstractmethod
    async def plan(self, production_plans: list[ProductionPlan]) -> list[DistributionPlan]:
        ...
