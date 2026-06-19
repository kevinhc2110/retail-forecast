from datetime import date

import numpy as np
import pandas as pd

from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.domain.services.feature_engineering import FeatureEngineeringService


class DefaultFeatureEngineeringService(FeatureEngineeringService):

    def __init__(self, max_lag: int = 7, rolling_windows: list[int] | None = None):
        self.max_lag = max_lag
        self.rolling_windows = rolling_windows or [7, 30]

    def _to_series(self, records: list[SalesRecord]) -> pd.Series:
        if not records:
            return pd.Series(dtype="float64")
        df = pd.DataFrame([r.model_dump() for r in records])
        df["sale_date"] = pd.to_datetime(df["sale_date"])
        df = df.set_index("sale_date").sort_index()
        return df["quantity"]

    def build_features(self, records: list[SalesRecord]) -> np.ndarray:
        series = self._to_series(records)
        rows = []
        for i in range(self.max_lag, len(series)):
            features = {}
            for lag in range(1, self.max_lag + 1):
                features[f"lag_{lag}"] = series.iloc[i - lag]
            for w in self.rolling_windows:
                features[f"rolling_mean_{w}"] = series.iloc[i - w:i].mean()
                features[f"rolling_std_{w}"] = series.iloc[i - w:i].std()
            idx = series.index[i]
            features["day_of_week"] = idx.dayofweek
            features["day_of_month"] = idx.day
            features["month"] = idx.month
            rows.append(features)
        return pd.DataFrame(rows).values

    def build_target(self, records: list[SalesRecord], horizon: int = 1) -> np.ndarray:
        series = self._to_series(records)
        shifted = series.shift(-horizon)
        return shifted.iloc[self.max_lag:].dropna().values
