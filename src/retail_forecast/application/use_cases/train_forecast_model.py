from datetime import date, timedelta

import numpy as np

from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.repositories.forecast import ForecastResultRepository
from retail_forecast.domain.repositories.model import ModelRepository
from retail_forecast.domain.repositories.sales_data import SalesDataRepository
from retail_forecast.domain.services.forecast_engine import ForecastEngine
from retail_forecast.infrastructure.services.feature_engineering import (
    DefaultFeatureEngineeringService,
)
from retail_forecast.infrastructure.services.lightgbm_forecast import LightGBMForecastEngine


class TrainForecastModel:

    def __init__(
        self,
        sales_repo: SalesDataRepository,
        forecast_repo: ForecastResultRepository,
        model_repo: ModelRepository,
        engine: ForecastEngine | None = None,
        lookback_days: int = 365,
    ):
        self.sales_repo = sales_repo
        self.forecast_repo = forecast_repo
        self.model_repo = model_repo
        self.engine = engine or LightGBMForecastEngine()
        self.feature_service = DefaultFeatureEngineeringService()
        self.lookback_days = lookback_days

    async def execute(self) -> str:
        product_ids = await self.sales_repo.get_all_products()
        if not product_ids:
            return "no_products"

        end = date.today()
        start = end - timedelta(days=self.lookback_days)

        for product_id in product_ids:
            pid = str(product_id)

            last_train = await self.model_repo.get_last_train_date(pid)
            if last_train is not None and last_train >= end:
                continue

            records = await self.sales_repo.get_by_product(pid, start, end)
            if len(records) < 30:
                continue

            X = self.feature_service.build_features(records)
            y = self.feature_service.build_target(records, horizon=1)
            if len(X) == 0 or len(y) == 0:
                continue

            if len(X) > len(y):
                X = X[:len(y)]

            await self.engine.train(X, y)

            model_str = self.engine.model_to_string()
            await self.model_repo.save(pid, model_str, self.engine.model_version)
            await self.model_repo.set_last_train_date(pid, end)

            train_preds = await self.engine.predict(X)
            residuals = y - train_preds
            rmse = float(np.sqrt(np.mean(residuals**2)))

            last_features = X[-1:].copy()
            preds = await self.engine.predict(last_features)
            predicted_qty = float(preds[0])

            result = ForecastResult(
                product_id=pid,
                forecast_date=end,
                predicted_quantity=max(0, predicted_qty),
                lower_bound=max(0, predicted_qty - 1.96 * rmse),
                upper_bound=predicted_qty + 1.96 * rmse,
                model_version=self.engine.model_version,
            )
            await self.forecast_repo.save(result)

        return "trained"
