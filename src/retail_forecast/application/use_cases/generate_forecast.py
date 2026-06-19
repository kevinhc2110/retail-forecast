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


class GenerateForecast:

    def __init__(
        self,
        sales_repo: SalesDataRepository,
        forecast_repo: ForecastResultRepository,
        model_repo: ModelRepository,
        engine: ForecastEngine | None = None,
        lookback_days: int = 90,
        horizon_days: int = 30,
    ):
        self.sales_repo = sales_repo
        self.forecast_repo = forecast_repo
        self.model_repo = model_repo
        self.engine = engine or LightGBMForecastEngine()
        self.feature_service = DefaultFeatureEngineeringService()
        self.lookback_days = lookback_days
        self.horizon_days = horizon_days

    async def execute(self) -> str:
        product_ids = await self.sales_repo.get_all_products()
        if not product_ids:
            return "no_products"

        end = date.today()
        start = end - timedelta(days=self.lookback_days)

        for product_id in product_ids:
            pid = str(product_id)
            model_data = await self.model_repo.load(pid)
            if model_data is None:
                continue

            model_str, version = model_data
            self.engine.load_from_string(model_str)

            records = await self.sales_repo.get_by_product(pid, start, end)
            if len(records) < 30:
                continue

            X = self.feature_service.build_features(records)
            if len(X) == 0:
                continue

            y = self.feature_service.build_target(records, horizon=1)
            train_preds = await self.engine.predict(X[:len(y)])
            residuals = y - train_preds
            rmse = float(np.sqrt(np.mean(residuals**2))) if len(residuals) > 0 else 0.0

            fut_start = end + timedelta(days=1)
            fut_end = end + timedelta(days=self.horizon_days)
            existing = await self.forecast_repo.get_by_product(pid, fut_start, fut_end)
            existing_dates = {r.forecast_date for r in existing}

            fut_preds = await self.engine.predict(X[-self.horizon_days:])
            for i, qty in enumerate(fut_preds):
                forecast_date = end + timedelta(days=i + 1)
                if forecast_date in existing_dates:
                    continue
                predicted_qty = max(0, float(qty))
                result = ForecastResult(
                    product_id=pid,
                    forecast_date=forecast_date,
                    predicted_quantity=predicted_qty,
                    lower_bound=max(0, predicted_qty - 1.96 * rmse),
                    upper_bound=predicted_qty + 1.96 * rmse,
                    model_version=version,
                )
                await self.forecast_repo.save(result)

        return "forecasted"
