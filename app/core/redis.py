
"""Redis connection management."""

import logging

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.config import settings

logger = logging.getLogger(__name__)

redis_client: Redis | None = None


async def connect_to_redis() -> None:
    """Initialize the Redis connection when available."""
    global redis_client

    client = Redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
    )

    try:
        await client.ping()
        redis_client = client
        logger.info("Redis connection established.")

    except RedisError:
        redis_client = None

        try:
            await client.aclose()
        except RedisError:
            pass

        logger.warning(
            "Redis unavailable. Task cache will be disabled."
        )


async def close_redis_connection() -> None:
    """Close the Redis connection."""
    global redis_client

    if redis_client is not None:
        await redis_client.aclose()
        redis_client = None
        logger.info("Redis connection closed.")


def get_redis() -> Redis | None:
    """Return the current Redis client."""
    return redis_client
