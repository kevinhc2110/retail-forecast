from abc import ABC, abstractmethod

from retail_forecast.domain.models.inventory import InventoryRecord


class InventoryRepository(ABC):

    @abstractmethod
    async def get_by_product(self, product_id: str) -> InventoryRecord | None:
        ...

    @abstractmethod
    async def upsert(self, record: InventoryRecord) -> InventoryRecord:
        ...
