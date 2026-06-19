from datetime import date
from unittest.mock import AsyncMock, Mock

import numpy as np
import pytest

from retail_forecast.application.use_cases.generate_forecast import GenerateForecast
from retail_forecast.domain.models.forecast import ForecastResult
from retail_forecast.domain.models.sales_record import SalesRecord
from tests.test_train_forecast_model import _make_records


@pytest.fixture
def use_case():
    sales_repo = AsyncMock()
    sales_repo.get_all_products.return_value = ["p1"]
    sales_repo.get_by_product.return_value = _make_records(60)

    forecast_repo = AsyncMock()
    forecast_repo.get_by_product.return_value = []
    forecast_repo.save.return_value = 1

    model_repo = AsyncMock()
    model_repo.load.return_value = ("model_str", "test-1")

    engine = AsyncMock()
    engine.load_from_string = Mock()
    engine.predict.side_effect = lambda X: np.array([float(i) for i in range(1, len(np.atleast_1d(X)) + 1)])
    engine.model_version = "test-1"

    uc = GenerateForecast(
        sales_repo=sales_repo,
        forecast_repo=forecast_repo,
        model_repo=model_repo,
        engine=engine,
        lookback_days=90,
        horizon_days=30,
    )
    return uc


class TestGenerateForecast:
    async def test_generates_30_days(self, use_case):
        result = await use_case.execute()
        assert result == "forecasted"
        assert use_case.forecast_repo.save.await_count == 30

    async def test_skips_existing_dates(self, use_case):
        today = date.today()
        use_case.forecast_repo.get_by_product.return_value = [
            ForecastResult(
                product_id="p1",
                forecast_date=today.replace(day=today.day + 5),
                predicted_quantity=100,
            ),
        ]
        result = await use_case.execute()
        assert result == "forecasted"
        assert use_case.forecast_repo.save.await_count == 29

    async def test_no_model_returns_forecasted(self, use_case):
        use_case.model_repo.load.return_value = None
        result = await use_case.execute()
        assert result == "forecasted"
        assert use_case.forecast_repo.save.await_count == 0

    async def test_no_products(self, use_case):
        use_case.sales_repo.get_all_products.return_value = []
        result = await use_case.execute()
        assert result == "no_products"

    async def test_insufficient_data_skips(self, use_case):
        use_case.sales_repo.get_by_product.return_value = _make_records(10)
        result = await use_case.execute()
        assert result == "forecasted"
        assert use_case.forecast_repo.save.await_count == 0
