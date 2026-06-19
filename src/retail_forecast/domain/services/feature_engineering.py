from abc import ABC, abstractmethod

import numpy as np

from retail_forecast.domain.models.sales_record import SalesRecord


class FeatureEngineeringService(ABC):

    @abstractmethod
    def build_features(self, records: list[SalesRecord]) -> np.ndarray:
        ...

    @abstractmethod
    def build_target(self, records: list[SalesRecord], horizon: int = 1) -> np.ndarray:
        ...
