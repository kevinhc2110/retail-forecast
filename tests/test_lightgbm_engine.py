import numpy as np
import pytest

from retail_forecast.infrastructure.services.lightgbm_forecast import LightGBMForecastEngine


@pytest.fixture
def engine():
    return LightGBMForecastEngine()


@pytest.fixture
def simple_data():
    np.random.seed(42)
    X = np.random.rand(50, 5).astype(np.float64)
    y = (X[:, 0] * 10 + X[:, 1] * 5 + np.random.randn(50) * 0.1).astype(np.float64)
    return X, y


class TestLightGBMForecastEngine:
    async def test_train_and_predict(self, engine, simple_data):
        X, y = simple_data
        await engine.train(X, y)
        preds = await engine.predict(X)
        assert len(preds) == len(y)
        assert all(isinstance(p, (float, np.floating)) for p in preds)

    async def test_predict_before_train_raises(self, engine):
        with pytest.raises(RuntimeError, match="not trained"):
            await engine.predict(np.array([[1, 2]]))

    async def test_model_version(self, engine):
        assert engine.model_version == "lightgbm-1"

    async def test_model_to_string(self, engine, simple_data):
        X, y = simple_data
        await engine.train(X, y)
        s = engine.model_to_string()
        assert isinstance(s, str)
        assert len(s) > 0

    async def test_load_from_string(self, engine, simple_data):
        X, y = simple_data
        await engine.train(X, y)
        preds_before = await engine.predict(X)

        model_str = engine.model_to_string()
        engine2 = LightGBMForecastEngine()
        engine2.load_from_string(model_str)
        preds_after = await engine2.predict(X)

        np.testing.assert_allclose(preds_before, preds_after)

    async def test_save_and_load(self, engine, simple_data, tmp_path):
        X, y = simple_data
        await engine.train(X, y)
        preds_before = await engine.predict(X)

        path = str(tmp_path / "model.txt")
        await engine.save(path)

        engine2 = LightGBMForecastEngine()
        await engine2.load(path)
        preds_after = await engine2.predict(X)

        np.testing.assert_allclose(preds_before, preds_after)

    async def test_custom_params(self):
        engine = LightGBMForecastEngine(params={
            "objective": "regression",
            "metric": "rmse",
            "num_leaves": 10,
            "learning_rate": 0.1,
            "verbosity": -1,
        })
        X = np.random.rand(30, 3).astype(np.float64)
        y = (X[:, 0] * 5 + np.random.randn(30) * 0.1).astype(np.float64)
        await engine.train(X, y)
        preds = await engine.predict(X)
        assert len(preds) == 30
