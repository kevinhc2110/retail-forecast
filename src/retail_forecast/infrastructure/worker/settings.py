from arq.connections import RedisSettings
from arq.cron import CronJob

from retail_forecast.infrastructure.settings import settings
from retail_forecast.infrastructure.worker.functions import (
    calculate_stock_risk,
    generate_forecast,
    run_distribution_plan,
    run_production_plan,
    shutdown,
    startup,
    train_forecast_model,
)


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    poll_delay = 0.5
    max_jobs = 10
    job_timeout = 600
    keep_result = 3600
    keep_result_failed = 3600
    on_startup = startup
    on_shutdown = shutdown
    cron_jobs = [
        CronJob(
            "train_forecast_model", train_forecast_model,
            month=None, day=None, weekday=None, hour=2, minute=0, second=0,
            microsecond=0, run_at_startup=False, unique=True, job_id=None,
            timeout_s=600, keep_result_s=3600, keep_result_forever=None, max_tries=None,
        ),
        CronJob(
            "generate_forecast", generate_forecast,
            month=None, day=None, weekday=None, hour=3, minute=0, second=0,
            microsecond=0, run_at_startup=False, unique=True, job_id=None,
            timeout_s=600, keep_result_s=3600, keep_result_forever=None, max_tries=None,
        ),
        CronJob(
            "calculate_stock_risk", calculate_stock_risk,
            month=None, day=None, weekday=None, hour=4, minute=0, second=0,
            microsecond=0, run_at_startup=False, unique=True, job_id=None,
            timeout_s=600, keep_result_s=3600, keep_result_forever=None, max_tries=None,
        ),
        CronJob(
            "run_production_plan", run_production_plan,
            month=None, day=None, weekday=None, hour=5, minute=0, second=0,
            microsecond=0, run_at_startup=False, unique=True, job_id=None,
            timeout_s=600, keep_result_s=3600, keep_result_forever=None, max_tries=None,
        ),
        CronJob(
            "run_distribution_plan", run_distribution_plan,
            month=None, day=None, weekday=None, hour=6, minute=0, second=0,
            microsecond=0, run_at_startup=False, unique=True, job_id=None,
            timeout_s=600, keep_result_s=3600, keep_result_forever=None, max_tries=None,
        ),
    ]
