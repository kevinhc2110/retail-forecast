import lightgbm as lgb
import numpy as np

from retail_forecast.domain.services.forecast_engine import ForecastEngine


class LightGBMForecastEngine(ForecastEngine):

    def __init__(self, params: dict | None = None):
        self.params = params or {
            "objective": "regression",
            "metric": "rmse",
            "boosting_type": "gbdt",
            "num_leaves": 31,
            "learning_rate": 0.05,
            "feature_fraction": 0.9,
            "verbosity": -1,
        }
        self._model: lgb.Booster | None = None
        self._version: str = "lightgbm-1"

    async def train(self, X: np.ndarray, y: np.ndarray) -> None:
        train_data = lgb.Dataset(X, label=y)
        self._model = lgb.train(self.params, train_data, num_boost_round=200)

    async def predict(self, X: np.ndarray) -> np.ndarray:
        if self._model is None:
            raise RuntimeError("Model not trained. Call train() first.")
        return self._model.predict(X, num_threads=1)

    async def save(self, path: str) -> None:
        if self._model is not None:
            self._model.save_model(path)

    async def load(self, path: str) -> None:
        self._model = lgb.Booster(model_file=path)

    def model_to_string(self) -> str:
        if self._model is None:
            raise RuntimeError("Model not trained.")
        return self._model.model_to_string()

    def load_from_string(self, data: str) -> None:
        self._model = lgb.Booster(model_str=data)

    @property
    def model_version(self) -> str:
        return self._version
