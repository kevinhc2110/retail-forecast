from abc import ABC, abstractmethod
from datetime import date

from retail_forecast.domain.models.sales_record import SalesRecord


class SalesDataRepository(ABC):

    @abstractmethod
    async def get_by_product(self, product_id: str, start: date, end: date) -> list[SalesRecord]:
        ...

    @abstractmethod
    async def get_all_products(self) -> list[str]:
        ...

    @abstractmethod
    async def create_batch(self, records: list[SalesRecord]) -> int:
        ...
