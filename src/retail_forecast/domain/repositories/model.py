from abc import ABC, abstractmethod
from datetime import date


class ModelRepository(ABC):

    @abstractmethod
    async def save(self, product_id: str, model_data: str, version: str) -> None:
        ...

    @abstractmethod
    async def load(self, product_id: str) -> tuple[str, str] | None:
        ...

    @abstractmethod
    async def get_last_train_date(self, product_id: str) -> date | None:
        ...

    @abstractmethod
    async def set_last_train_date(self, product_id: str, d: date) -> None:
        ...
