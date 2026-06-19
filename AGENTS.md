# retail-forecast

Python 3.13 FastAPI service with LightGBM forecasting, asyncpg (PostgreSQL), and arq (Redis job queue).

## Setup & commands

- **Package manager:** `uv` (not pip/poetry). Install: `uv sync` (adds dev deps). Production: `uv sync --frozen --no-dev`.
- **Env:** Copy `.env.example` to `.env` and fill secrets. Settings loaded from `.env` via `pydantic-settings` (`src/retail_forecast/infrastructure/settings.py`).
- **Dev server:** `uv run uvicorn retail_forecast.main:app --reload --port 8000`
- **Tests:** `uv run pytest` (pytest-asyncio with `asyncio_mode = auto`). Tests in `tests/`.
- **Worker:** `arq retail_forecast.infrastructure.worker.settings.WorkerSettings`
- **Docker:** `uv run python scripts/generate_seed.py > db/seed.sql && docker compose up` (regenera seed + levanta servicios). Seed data se carga en primera inicialización de la DB vía `/docker-entrypoint-initdb.d/`.
- **Seed data (manual):** `uv run python scripts/generate_seed.py > db/seed.sql` — deterministic, seed=42. Luego `psql -f db/seed.sql`.
- **No linter, formatter, or typechecker configured.** Consider adding ruff/pyright before writing substantial code.

## Architecture (Clean/DDD layers)

```text
src/retail_forecast/
  main.py                              # FastAPI entrypoint, lifespan manages DB + Redis
  api/routers/                         # forecasts, planning (GET endpoints)
  api/dependencies.py                  # DI: DB, Redis
  application/use_cases/               # Orchestration for each pipeline step
  domain/models/                       # Pydantic models (SalesRecord, Product, Forecast, etc.)
  domain/repositories/                 # Abstract repository interfaces (7 total)
  domain/services/                     # Abstract services (ForecastEngine, planners, etc.)
  infrastructure/data/postgres.py      # asyncpg pool
  infrastructure/data/repositories/    # Postgres implementations of all repositories
  infrastructure/services/             # LightGBM, feature engineering, planners
  infrastructure/worker/               # arq cron jobs (5 tasks, daily schedule)
```

## Database schema

All tables defined in `db/init.sql` (no migrations tool):

- `products`, `sales_data`, `inventory` — input data
- `forecast_results`, `stock_risk` — ML outputs
- `production_plans`, `distribution_plans` — planning outputs

## Worker cron schedule (arq)

| Time (daily) | Task                  |
| ------------ | --------------------- |
| 02:00        | train_forecast_model  |
| 03:00        | generate_forecast     |
| 04:00        | calculate_stock_risk  |
| 05:00        | run_production_plan   |
| 06:00        | run_distribution_plan |

Run worker: `arq retail_forecast.infrastructure.worker.settings.WorkerSettings`

## Known bugs (fix before relying on)

1. **`.env` has live credentials tracked in git** — never push.

## Dependencies added

- `lightgbm>=4.5` + `pandas>=2.2` added to `pyproject.toml` for forecasting pipeline.
- No linter/formatter/typechecker configured.

## Previous session fixes (June 2026)

- **build_target alignment**: was slicing from wrong end (`target[:n]`); fixed to `shifted.iloc[self.max_lag:].values` so y[0] aligns with X[0] (predicts horizon days ahead of last lag point). X truncated to `X[:len(y)]` in `TrainForecastModel`.
- **_make_records date overflow**: used `date(2026, 1, d+1)` which breaks past day 31; fixed to `timedelta(days=i)` in test helpers and conftest.
- **Empty records in feature engineering**: `_to_series` now returns `pd.Series(dtype="float64")` on empty input.
- **Engine mock array sizes**: `predict` mocks in tests now use `side_effect` lambdas returning arrays matching input length.
- **Model validation tests removed**: StockRisk and ProductionPlan use bare `str` fields (no constrained enums), so `test_invalid_level`/`test_invalid_status` were removed.
- **API test mocks**: `test_calculate_risk` side_effect had insufficient entries for all DB queries; `test_upsert_inventory` mock row was missing `product_id`.
- **Warnings cleaned**: sync methods (`load_from_string`, `model_to_string`) mocked as `Mock()` instead of `AsyncMock()` to avoid "coroutine was never awaited" warnings.
