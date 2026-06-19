from datetime import date, datetime
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from retail_forecast.api.routers.forecasts import router as forecasts_router
from retail_forecast.api.routers.planning import router as planning_router
from retail_forecast.api.routers.ingestion import router as ingestion_router
from retail_forecast.api.routers.products import router as products_router


@pytest.fixture
def app():
    app = FastAPI()
    app.include_router(forecasts_router)
    app.include_router(planning_router)
    app.include_router(ingestion_router)
    app.include_router(products_router)

    db = AsyncMock()
    db.fetch.return_value = []
    db.execute.return_value = None

    redis = AsyncMock()
    redis.get.return_value = None
    redis.set.return_value = None

    app.state.db = db
    app.state.redis = redis

    return app, db, redis


@pytest.fixture
def client(app):
    app, db, redis = app
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test"), db, redis


class TestForecastsEndpoint:
    async def test_list_empty(self, client):
        c, db, _ = client
        resp = await c.get("/forecasts/")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_with_data(self, app):
        app_obj, db, _ = app
        db.fetch.side_effect = [
            [{"product_id": "p1"}],
            [{
                "id": 1,
                "product_id": "p1",
                "forecast_date": date(2026, 3, 1),
                "predicted_quantity": 50.0,
                "lower_bound": 40.0,
                "upper_bound": 60.0,
                "model_version": "v1",
                "generated_at": datetime(2026, 2, 28, 12, 0, 0),
            }],
        ]
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.get("/forecasts/")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["product_id"] == "p1"

    async def test_list_by_product(self, app):
        app_obj, db, _ = app
        db.fetch.return_value = [
            {
                "id": 1,
                "product_id": "p1",
                "forecast_date": date(2026, 3, 1),
                "predicted_quantity": 50.0,
                "lower_bound": 40.0,
                "upper_bound": 60.0,
                "model_version": "v1",
                "generated_at": datetime(2026, 2, 28, 12, 0, 0),
            },
        ]
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.get("/forecasts/?product_id=p1")
        assert resp.status_code == 200

    async def test_train(self, app):
        app_obj, db, redis = app
        db.fetch.side_effect = [
            [{"product_id": "p1"}],
            [{"id": 1, "product_id": "p1", "sale_date": date(2026, 1, 1), "quantity": 10}],
        ]
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post("/forecasts/train")
        assert resp.status_code == 200
        assert "status" in resp.json()

    async def test_generate(self, app):
        app_obj, db, redis = app
        redis.get.return_value = b"model_str"
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post("/forecasts/generate")
        assert resp.status_code == 200


class TestPlanningEndpoint:
    async def test_get_production_empty(self, client):
        c, _, _ = client
        resp = await c.get("/plans/production")
        assert resp.status_code == 200

    async def test_get_distribution_empty(self, client):
        c, _, _ = client
        resp = await c.get("/plans/distribution")
        assert resp.status_code == 200

    async def test_get_risks_empty(self, client):
        c, _, _ = client
        resp = await c.get("/plans/risks")
        assert resp.status_code == 200

    async def test_calculate_risk(self, app):
        app_obj, db, _ = app
        db.fetch.side_effect = [
            [{"id": "p1", "sku": "A", "name": "P1", "lead_time_days": 7, "safety_stock": 10}],
            [],
            [],
            [{"product_id": "p1", "forecast_date": date(2026, 3, 1), "predicted_quantity": 50.0, "lower_bound": 40.0, "upper_bound": 60.0, "model_version": "v1", "generated_at": datetime(2026, 2, 28, 12, 0, 0)}],
            [],
            [{"id": 1}],
        ]
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post("/plans/calculate-risk")
        assert resp.status_code == 200

    async def test_run_production(self, app):
        app_obj, db, _ = app
        db.fetch.return_value = []
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post("/plans/run-production")
        assert resp.status_code == 200

    async def test_run_distribution(self, app):
        app_obj, db, _ = app
        db.fetch.return_value = []
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.post("/plans/run-distribution")
        assert resp.status_code == 200


class TestIngestionEndpoint:
    async def test_create_product(self, client):
        c, db, _ = client
        db.fetch.return_value = [{
            "id": "new-id", "sku": "SKU-1", "name": "Test",
            "category": None, "unit_cost": None, "unit_price": None,
            "lead_time_days": 7, "safety_stock": 0,
            "created_at": datetime.now(), "updated_at": datetime.now(),
        }]
        resp = await c.post("/ingest/products", json={"sku": "SKU-1", "name": "Test"})
        assert resp.status_code == 201

    async def test_batch_sales(self, client):
        c, db, _ = client
        resp = await c.post("/ingest/sales-data", json=[
            {"product_id": "p1", "sale_date": "2026-01-01", "quantity": 10},
        ])
        assert resp.status_code == 201

    async def test_upsert_inventory(self, client):
        c, db, _ = client
        db.fetch.return_value = [{
            "id": 1, "product_id": "p1", "store_id": None,
            "quantity_on_hand": 100, "quantity_committed": 0, "recorded_at": None,
        }]
        resp = await c.post("/ingest/inventory", json={
            "product_id": "p1", "quantity_on_hand": 100,
        })
        assert resp.status_code == 201


class TestProductsEndpoint:
    async def test_list_empty(self, client):
        c, db, _ = client
        db.fetch.return_value = []
        resp = await c.get("/products/")
        assert resp.status_code == 200
        assert resp.json() == []

    async def test_list_with_data(self, app):
        app_obj, db, _ = app
        db.fetch.return_value = [{
            "id": "p1", "sku": "A", "name": "P1",
            "category": None, "unit_cost": None, "unit_price": None,
            "lead_time_days": 7, "safety_stock": 0,
            "created_at": datetime.now(), "updated_at": datetime.now(),
        }]
        transport = ASGITransport(app=app_obj)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            resp = await c.get("/products/")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["sku"] == "A"
