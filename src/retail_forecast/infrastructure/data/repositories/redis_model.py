from datetime import date

from arq.connections import ArqRedis

from retail_forecast.domain.repositories.model import ModelRepository


class RedisModelRepository(ModelRepository):

    MODEL_KEY_PREFIX = "model:"

    def __init__(self, redis: ArqRedis):
        self.redis = redis

    async def save(self, product_id: str, model_data: str, version: str) -> None:
        key = f"{self.MODEL_KEY_PREFIX}{product_id}"
        await self.redis.set(key, model_data)
        await self.redis.set(f"{key}:version", version)

    async def load(self, product_id: str) -> tuple[str, str] | None:
        key = f"{self.MODEL_KEY_PREFIX}{product_id}"
        data = await self.redis.get(key)
        version = await self.redis.get(f"{key}:version")
        if data is None:
            return None
        return data.decode(), version.decode() if version else "unknown"

    async def get_last_train_date(self, product_id: str) -> date | None:
        raw = await self.redis.get(f"last_train:{product_id}")
        if raw is None:
            return None
        return date.fromisoformat(raw.decode())

    async def set_last_train_date(self, product_id: str, d: date) -> None:
        await self.redis.set(f"last_train:{product_id}", d.isoformat())
