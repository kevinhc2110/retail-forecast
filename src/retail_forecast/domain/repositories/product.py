from abc import ABC, abstractmethod

from retail_forecast.domain.models.product import Product


class ProductRepository(ABC):

    @abstractmethod
    async def get_all(self) -> list[Product]:
        ...

    @abstractmethod
    async def get_by_id(self, product_id: str) -> Product | None:
        ...

    @abstractmethod
    async def get_by_sku(self, sku: str) -> Product | None:
        ...

    @abstractmethod
    async def create(self, product: Product) -> Product:
        ...
