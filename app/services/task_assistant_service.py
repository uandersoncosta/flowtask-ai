"""
Task Assistant Service
=======================
Builds the context and runs the task assistant agent.

You should implement here:
- assist_task(db, user_id, task_id) -> TaskAssistance
    1. Load the task with task_service.get_task(db, user_id, task_id)
       (raises "not found" if it doesn't exist or belongs to another user)
    2. Load a small list of related open tasks of the SAME user
       (e.g. same department, not completed, max 5)
    3. Run `task_assistant` with AssistantDeps(task=..., related_tasks=...)
    4. Return result.output
    5. Log the call (task_id, duration, success/failure) — never log the
       full prompt with user data at INFO level

Error handling: if the LLM provider fails or the output can't be validated
after retries, raise an application error that the route converts into a
controlled HTTP error (e.g. 503).

(Optional/diferencial) Cache the result so the same task is not sent to
the LLM again until it changes (e.g. store it in a JSON column together
with the task's updated_at, or use Redis).
"""
import logging
from time import perf_counter
from uuid import UUID

from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.task_assistant import AssistantDeps, task_assistant
from app.core.redis import get_redis
from app.models.task import Task, TaskStatus
from app.schemas.assistance import TaskAssistance
from app.services import task_service

logger = logging.getLogger(__name__)

CACHE_TTL_SECONDS = 300
CACHE_KEY_PREFIX = "tasks:assistance:"


class TaskAssistantError(Exception):
    """Raised when the task assistant cannot generate a valid response."""


def _get_cache_key(user_id: UUID, task: Task) -> str:
    """Build a cache key based on user, task, and its update timestamp."""
    return (
        f"{CACHE_KEY_PREFIX}{user_id}:{task.id}:"
        f"{task.updated_at.isoformat()}"
    )


async def _get_cached_assistance(
    cache_key: str
) -> TaskAssistance | None:
    """Retrieve a cached task evaluation from Redis."""
    redis = get_redis()

    if redis is None:
        return None

    try:
        cached_data = await redis.get(cache_key)

        if cached_data is None:
            return None

        return TaskAssistance.model_validate_json(cached_data)

    except (RedisError, ValueError, TypeError):
        logger.warning("Could not retrieve cached task assistance.")
        return None


async def _set_cached_assistance(
    cache_key: str,
    assistance: TaskAssistance
) -> None:
    """Store a task evaluation in Redis."""
    redis = get_redis()

    if redis is None:
        return

    try:
        await redis.set(
            cache_key,
            assistance.model_dump_json(),
            ex=CACHE_TTL_SECONDS,
        )
    except (RedisError, ValueError, TypeError):
        logger.warning("Could not cache task assistance.")


async def assist_task(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID
) -> TaskAssistance:
    """Evaluate a task, using Redis to avoid repeated LLM calls."""
    task = await task_service.get_task(db, user_id, task_id)

    cache_key = _get_cache_key(user_id, task)

    cached_assistance = await _get_cached_assistance(cache_key)

    if cached_assistance is not None:
        logger.info(
            "Task assistance cache hit",
            extra={
                "task_id": str(task_id),
                "cache_hit": True,
            },
        )
        return cached_assistance

    query = (
        select(Task)
        .where(
            Task.user_id == user_id,
            Task.department == task.department,
            Task.status != TaskStatus.COMPLETED,
            Task.id != task.id,
        )
        .order_by(Task.created_at.desc())
        .limit(5)
    )

    result = await db.execute(query)
    related_tasks = list(result.scalars().all())

    start_time = perf_counter()

    try:
        response = await task_assistant.run(
            "Evaluate this task and help me execute it.",
            deps=AssistantDeps(
                task=task,
                related_tasks=related_tasks,
            ),
        )

        duration = perf_counter() - start_time
        assistance = response.output

        await _set_cached_assistance(cache_key, assistance)

        logger.info(
            "Task assistance completed",
            extra={
                "task_id": str(task_id),
                "duration_seconds": round(duration, 3),
                "success": True,
                "cache_hit": False,
            },
        )

        return assistance

    except Exception as exc:
        duration = perf_counter() - start_time

        logger.exception(
            "Task assistance failed",
            extra={
                "task_id": str(task_id),
                "duration_seconds": round(duration, 3),
                "success": False,
            },
        )

        raise TaskAssistantError(
            "The task assistant is temporarily unavailable."
        ) from exc
