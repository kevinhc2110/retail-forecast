from abc import ABC, abstractmethod


class ModelRepository(ABC):

    @abstractmethod
    async def save(self, product_id: str, model_data: str, version: str) -> None:
        ...

    @abstractmethod
    async def load(self, product_id: str) -> tuple[str, str] | None:
        ...
