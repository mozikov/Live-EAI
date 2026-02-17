from collections.abc import Generator
from contextlib import contextmanager

import redis

from app.infrastructure.config import settings

redis_client = redis.Redis(
    host=settings.REDIS_SERVER,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
)


@contextmanager
def get_redis() -> Generator[redis.Redis, None, None]:
    try:
        yield redis_client
    finally:
        redis_client.close()  # type: ignore
