# Retail Forecast

Demand forecasting system for retail — FastAPI, LightGBM, asyncpg (PostgreSQL), arq (Redis job queue).

## Quick start

```bash
cp .env.example .env          # edit credentials if needed
uv run python scripts/generate_seed.py > db/seed.sql
docker compose up --build
```

- **API** → <http://localhost:8000>
- **Demo UI** → <http://localhost:5173>

Seed data (5 products, 1825 sales rows) loads automatically on first database start.
Confidence intervals are computed as ±1.96 × RMSE of training residuals.

## Pipeline

Each step can be triggered via API or runs automatically on the arq cron schedule (02:00–06:00 daily).

| Time  | Action                   | API                            |
| ----- | ------------------------ | ------------------------------ |
| 02:00 | Train LightGBM model     | `POST /forecasts/train`        |
| 03:00 | Generate 30-day forecast | `POST /forecasts/generate`     |
| 04:00 | Calculate stock risk     | `POST /plans/calculate-risk`   |
| 05:00 | Run production plan      | `POST /plans/run-production`   |
| 06:00 | Run distribution plan    | `POST /plans/run-distribution` |

All steps include duplicate-run prevention (check last_train_date, existing dates, today/week checks).

## Architecture

```text
src/retail_forecast/
  main.py                              # FastAPI entry with lifespan (DB + Redis pools)
  api/routers/                         # forecasts, planning, ingestion, products
  application/use_cases/               # orchestration for each pipeline step
  domain/models/                       # pydantic models
  domain/repositories/                 # abstract interfaces
  domain/services/                     # abstract service interfaces
  infrastructure/data/postgres.py      # asyncpg pool wrapper
  infrastructure/data/repositories/    # postgres implementations
  infrastructure/services/             # LightGBM, feature engineering, planners
  infrastructure/worker/               # arq cron job definitions
```

## Endpoints

### Forecasts

- `GET /forecasts/` — next upcoming forecast per product (closest future date)
- `GET /forecasts/?product_id=xxx` — full 30-day forecast series for a product
- `POST /forecasts/train` — train LightGBM model
- `POST /forecasts/generate` — generate 30-day forecast

### Planning

- `GET /plans/production` — current week production plans
- `GET /plans/distribution` — current week distribution plans
- `GET /plans/risks` — latest stock risks per product
- `POST /plans/calculate-risk` — calculate stock risk
- `POST /plans/run-production` — generate production plan
- `POST /plans/run-distribution` — generate distribution plan

### Data Ingestion

- `POST /ingest/products` — create product
- `POST /ingest/sales-data` — batch insert sales records
- `POST /ingest/inventory` — upsert inventory record

### Products

- `GET /products/` — list all products

## Tech stack

| Component       | Technology              |
| --------------- | ----------------------- |
| API             | FastAPI (Python 3.13)   |
| Forecasting     | LightGBM + pandas       |
| Database        | PostgreSQL (asyncpg)    |
| Queue           | Redis (arq)             |
| Frontend        | React + Vite + Recharts |
| Package manager | uv                      |
| Infra           | Docker Compose          |

## Dev commands

```bash
uv sync                        # install deps
uv run uvicorn retail_forecast.main:app --reload --port 8000
uv run pytest -v                  # run 99 tests
uv run python scripts/generate_seed.py > db/seed.sql
```
