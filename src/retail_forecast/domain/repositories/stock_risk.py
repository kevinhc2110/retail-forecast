from abc import ABC, abstractmethod

from retail_forecast.domain.models.stock_risk import StockRisk


class StockRiskRepository(ABC):

    @abstractmethod
    async def save(self, risk: StockRisk) -> int:
        ...

    @abstractmethod
    async def get_by_product(self, product_id: str) -> StockRisk | None:
        ...

    @abstractmethod
    async def get_all(self) -> list[StockRisk]:
        ...
