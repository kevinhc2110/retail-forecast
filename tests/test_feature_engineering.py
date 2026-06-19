from datetime import date, timedelta

import numpy as np
import pytest

from retail_forecast.domain.models.sales_record import SalesRecord
from retail_forecast.infrastructure.services.feature_engineering import (
    DefaultFeatureEngineeringService,
)


@pytest.fixture
def service():
    return DefaultFeatureEngineeringService(max_lag=3, rolling_windows=[3])


@pytest.fixture
def records() -> list[SalesRecord]:
    start = date(2026, 1, 1)
    return [
        SalesRecord(product_id="p1", sale_date=start + timedelta(days=i), quantity=10 + i * 10)
        for i in range(14)
    ]


class TestBuildFeatures:
    def test_returns_ndarray(self, service, records):
        X = service.build_features(records)
        assert isinstance(X, np.ndarray)

    def test_removes_max_lag_rows(self, service, records):
        X = service.build_features(records)
        assert len(X) == len(records) - service.max_lag

    def test_feature_count(self, service, records):
        X = service.build_features(records)
        n_lags = service.max_lag
        n_rolling = len(service.rolling_windows) * 2
        n_temporal = 3
        expected = n_lags + n_rolling + n_temporal
        assert X.shape[1] == expected

    def test_lag_values(self, service, records):
        X = service.build_features(records)
        first = X[0]
        assert first[0] == records[2].quantity
        assert first[1] == records[1].quantity
        assert first[2] == records[0].quantity

    def test_empty_records(self, service):
        X = service.build_features([])
        assert len(X) == 0

    def test_insufficient_records(self, service):
        X = service.build_features([
            SalesRecord(product_id="p1", sale_date=date(2026, 1, 1), quantity=10),
            SalesRecord(product_id="p1", sale_date=date(2026, 1, 2), quantity=20),
        ])
        assert len(X) == 0


class TestBuildTarget:
    def test_returns_ndarray(self, service, records):
        y = service.build_target(records, horizon=1)
        assert isinstance(y, np.ndarray)

    def test_target_alignment(self, service, records):
        y = service.build_target(records, horizon=1)
        X = service.build_features(records)
        assert len(y) <= len(X)

    def test_target_values(self, service, records):
        y = service.build_target(records, horizon=1)
        for i in range(len(y)):
            np.testing.assert_allclose(y[i], records[service.max_lag + i + 1].quantity)

    def test_horizon_3(self, service, records):
        y = service.build_target(records, horizon=3)
        for i in range(len(y)):
            np.testing.assert_allclose(y[i], records[service.max_lag + i + 3].quantity)


class TestToSeries:
    def test_orders_by_date(self, service, records):
        series = service._to_series(records)
        assert series.index.is_monotonic_increasing

    def test_removes_duplicate_dates(self, service, records):
        dupes = records + [SalesRecord(product_id="p1", sale_date=date(2026, 1, 1), quantity=999)]
        series = service._to_series(dupes)
        assert series.iloc[0] == 10
