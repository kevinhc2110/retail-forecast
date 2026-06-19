from abc import ABC, abstractmethod

import numpy as np


class ForecastEngine(ABC):

    @abstractmethod
    async def train(self, X: np.ndarray, y: np.ndarray) -> None:
        ...

    @abstractmethod
    async def predict(self, X: np.ndarray) -> np.ndarray:
        ...

    @abstractmethod
    async def save(self, path: str) -> None:
        ...

    @abstractmethod
    async def load(self, path: str) -> None:
        ...

    @abstractmethod
    def model_to_string(self) -> str:
        ...

    @abstractmethod
    def load_from_string(self, data: str) -> None:
        ...

    @property
    @abstractmethod
    def model_version(self) -> str:
        ...
