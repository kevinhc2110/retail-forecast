from abc import ABC, abstractmethod
from datetime import date

from retail_forecast.domain.models.forecast import ForecastResult


class ForecastResultRepository(ABC):

    @abstractmethod
    async def save(self, result: ForecastResult) -> int:
        ...

    @abstractmethod
    async def get_by_product(self, product_id: str, start: date, end: date) -> list[ForecastResult]:
        ...

    @abstractmethod
    async def get_latest_by_product(self, product_id: str) -> ForecastResult | None:
        ...

    @abstractmethod
    async def get_all(self) -> list[ForecastResult]:
        ...
