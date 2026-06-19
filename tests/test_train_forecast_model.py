from datetime import date, timedelta
from unittest.mock import AsyncMock, Mock

import numpy as np
import pytest

from retail_forecast.application.use_cases.train_forecast_model import TrainForecastModel
from retail_forecast.domain.models.sales_record import SalesRecord


def _make_records(n: int) -> list[SalesRecord]:
    start = date(2026, 1, 1)
    return [SalesRecord(product_id="p1", sale_date=start + timedelta(days=i), quantity=10 + i * 10) for i in range(n)]


@pytest.fixture
def use_case():
    sales_repo = AsyncMock()
    sales_repo.get_all_products.return_value = ["p1", "p2"]
    sales_repo.get_by_product.return_value = _make_records(40)

    forecast_repo = AsyncMock()

    model_repo = AsyncMock()
    model_repo.get_last_train_date.return_value = None

    engine = AsyncMock()
    engine.model_version = "test-1"
    engine.train = AsyncMock()
    engine.predict.side_effect = lambda X: np.full(len(np.atleast_1d(X)), 50.0)
    engine.model_to_string = Mock(return_value="model_str")

    uc = TrainForecastModel(
        sales_repo=sales_repo,
        forecast_repo=forecast_repo,
        model_repo=model_repo,
        engine=engine,
        lookback_days=365,
    )
    return uc


class TestTrainForecastModel:
    async def test_trains_all_products(self, use_case):
        result = await use_case.execute()
        assert result == "trained"
        assert use_case.sales_repo.get_all_products.await_count == 1
        assert use_case.sales_repo.get_by_product.await_count == 2

    async def test_saves_model_to_repo(self, use_case):
        await use_case.execute()
        assert use_case.model_repo.save.await_count == 2

    async def test_saves_forecast_result(self, use_case):
        await use_case.execute()
        assert use_case.forecast_repo.save.await_count == 2

    async def test_skips_product_with_few_records(self, use_case):
        use_case.sales_repo.get_by_product.side_effect = [
            _make_records(5),
            _make_records(40),
        ]
        result = await use_case.execute()
        assert result == "trained"
        assert use_case.model_repo.save.await_count == 1

    async def test_skips_already_trained_today(self, use_case):
        use_case.model_repo.get_last_train_date.return_value = date.today()
        result = await use_case.execute()
        assert result == "trained"
        assert use_case.model_repo.save.await_count == 0

    async def test_sets_last_train_date(self, use_case):
        await use_case.execute()
        assert use_case.model_repo.set_last_train_date.await_count == 2

    async def test_no_products(self, use_case):
        use_case.sales_repo.get_all_products.return_value = []
        result = await use_case.execute()
        assert result == "no_products"

    async def test_returns_no_products_when_empty(self, use_case):
        use_case.sales_repo.get_all_products.return_value = []
        result = await use_case.execute()
        assert result == "no_products"
