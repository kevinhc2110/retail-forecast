from abc import ABC, abstractmethod

from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.inventory import InventoryRecord
from retail_forecast.domain.models.stock_risk import StockRisk


class StockRiskCalculator(ABC):

    @abstractmethod
    async def calculate(
        self,
        forecast: ForecastResult,
        inventory: InventoryRecord | None,
        lead_time_days: int,
        safety_stock: int,
    ) -> StockRisk:
        ...
