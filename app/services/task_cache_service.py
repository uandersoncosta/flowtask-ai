
"""Redis cache service for task listings."""

import json
from uuid import UUID

from redis.exceptions import RedisError

from app.core.redis import get_redis
from app.models.task import Task, TaskPriority, TaskStatus
from app.schemas.task import TaskResponse

CACHE_TTL_SECONDS = 300
CACHE_VERSION_PREFIX = "tasks:version:"
CACHE_KEY_PREFIX = "tasks:list:"


def _normalize_filter(value: object | None) -> str | None:
    """Convert enum filters to their string values."""
    if value is None:
        return None

    return str(value.value if hasattr(value, "value") else value)


async def _get_cache_version(user_id: UUID) -> int:
    """Return the current cache version for a user."""
    redis = get_redis()

    if redis is None:
        return 0

    version = await redis.get(f"{CACHE_VERSION_PREFIX}{user_id}")
    return int(version or 0)


async def get_cached_tasks(
    user_id: UUID,
    task_status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Task] | None:
    """Retrieve a user's task listing from Redis."""
    redis = get_redis()

    if redis is None:
        return None

    try:
        version = await _get_cache_version(user_id)

        filters = {
            "status": _normalize_filter(task_status),
            "priority": _normalize_filter(priority),
            "skip": skip,
            "limit": limit,
        }

        cache_key = (
            f"{CACHE_KEY_PREFIX}{user_id}:v{version}:"
            f"{json.dumps(filters, sort_keys=True)}"
        )

        cached_data = await redis.get(cache_key)

        if cached_data is None:
            return None

        tasks_data = json.loads(cached_data)

        return [
            Task(**TaskResponse.model_validate(item).model_dump())
            for item in tasks_data
        ]

    except (RedisError, ValueError, TypeError):
        return None


async def set_cached_tasks(
    user_id: UUID,
    tasks: list[Task],
    task_status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    skip: int = 0,
    limit: int = 20,
) -> None:
    """Store a user's task listing in Redis."""
    redis = get_redis()

    if redis is None:
        return

    try:
        version = await _get_cache_version(user_id)

        filters = {
            "status": _normalize_filter(task_status),
            "priority": _normalize_filter(priority),
            "skip": skip,
            "limit": limit,
        }

        cache_key = (
            f"{CACHE_KEY_PREFIX}{user_id}:v{version}:"
            f"{json.dumps(filters, sort_keys=True)}"
        )

        tasks_data = [
            TaskResponse.model_validate(task).model_dump(mode="json")
            for task in tasks
        ]

        await redis.set(
            cache_key,
            json.dumps(tasks_data),
            ex=CACHE_TTL_SECONDS,
        )

    except (RedisError, ValueError, TypeError):
        return


async def invalidate_user_tasks(user_id: UUID) -> None:
    """Invalidate all cached task listings for a user."""
    redis = get_redis()

    if redis is None:
        return

    try:
        await redis.incr(f"{CACHE_VERSION_PREFIX}{user_id}")
    except RedisError:
        return
