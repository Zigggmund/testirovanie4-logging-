# Контекст: CacheService.get_or_compute(key, compute_func)

import redis
from typing import Callable, Any


class CacheService:
    DEFAULT_TTL = 60

    def __init__(self, redis_client=None):
        self.redis = redis_client or redis.Redis(
            host="localhost",
            port=6379,
            db=0,
        )

    def get_or_compute(self, key: str, compute_func: Callable[[], Any]) -> Any:
        cached = self.redis.get(key)
        if cached is not None:
            return cached.decode("utf-8")

        value = compute_func()
        self.redis.setex(key, self.DEFAULT_TTL, value)
        return value