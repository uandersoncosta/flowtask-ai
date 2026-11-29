
"""Tests for the Redis task cache service."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from redis.exceptions import RedisError

from app.models.task import Task, TaskPriority, TaskStatus
from app.services import task_cache_service


class FakeRedis:
    """Simple asynchronous Redis mock."""

    def __init__(self):
        self.data = {}

    async def get(self, key):
        return self.data.get(key)

    async def set(self, key, value, ex=None):
        self.data[key] = value

    async def incr(self, key):
        value = int(self.data.get(key, 0)) + 1
        self.data[key] = str(value)
        return value


class FailingRedis:
    """Redis mock that simulates connection errors."""

    async def get(self, key):
        raise RedisError("Redis unavailable")

    async def set(self, key, value, ex=None):
        raise RedisError("Redis unavailable")

    async def incr(self, key):
        raise RedisError("Redis unavailable")


@pytest.fixture
def sample_task():
    """Create a task for cache tests."""
    now = datetime.now(UTC)

    return Task(
        id=uuid4(),
        title="Test task",
        description="Task description",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Technology",
        user_id=uuid4(),
        created_at=now,
        updated_at=now,
    )


@pytest.mark.asyncio
async def test_cache_miss_returns_none(monkeypatch):
    """Return None when the task listing is not cached."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: redis,
    )

    result = await task_cache_service.get_cached_tasks(
        user_id=uuid4(),
    )

    assert result is None


@pytest.mark.asyncio
async def test_cache_hit_returns_tasks(monkeypatch, sample_task):
    """Return cached tasks without querying the database."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: redis,
    )

    user_id = sample_task.user_id

    await task_cache_service.set_cached_tasks(
        user_id=user_id,
        tasks=[sample_task],
    )

    result = await task_cache_service.get_cached_tasks(
        user_id=user_id,
    )

    assert result is not None
    assert len(result) == 1
    assert result[0].id == sample_task.id
    assert result[0].title == sample_task.title
    assert result[0].priority == TaskPriority.HIGH


@pytest.mark.asyncio
async def test_cache_invalidation_changes_version(monkeypatch):
    """Increment the user's cache version after invalidation."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: redis,
    )

    user_id = uuid4()
    version_key = f"tasks:version:{user_id}"

    await task_cache_service.invalidate_user_tasks(user_id)

    assert redis.data[version_key] == "1"

    await task_cache_service.invalidate_user_tasks(user_id)

    assert redis.data[version_key] == "2"


@pytest.mark.asyncio
async def test_cache_isolated_by_user(monkeypatch, sample_task):
    """Ensure different users have separate cache entries."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: redis,
    )

    first_user = sample_task.user_id
    second_user = uuid4()

    await task_cache_service.set_cached_tasks(
        user_id=first_user,
        tasks=[sample_task],
    )

    first_result = await task_cache_service.get_cached_tasks(
        user_id=first_user,
    )

    second_result = await task_cache_service.get_cached_tasks(
        user_id=second_user,
    )

    assert first_result is not None
    assert len(first_result) == 1
    assert second_result is None


@pytest.mark.asyncio
async def test_cache_unavailable_fails_gracefully(monkeypatch, sample_task):
    """Continue without cache when Redis is unavailable."""
    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: None,
    )

    result = await task_cache_service.get_cached_tasks(
        user_id=sample_task.user_id,
    )

    assert result is None

    await task_cache_service.set_cached_tasks(
        user_id=sample_task.user_id,
        tasks=[sample_task],
    )

    await task_cache_service.invalidate_user_tasks(
        sample_task.user_id,
    )


@pytest.mark.asyncio
async def test_cache_redis_error_fails_gracefully(monkeypatch, sample_task):
    """Handle Redis connection errors without interrupting the application."""
    redis = FailingRedis()

    monkeypatch.setattr(
        task_cache_service,
        "get_redis",
        lambda: redis,
    )

    result = await task_cache_service.get_cached_tasks(
        user_id=sample_task.user_id,
    )

    assert result is None

    await task_cache_service.set_cached_tasks(
        user_id=sample_task.user_id,
        tasks=[sample_task],
    )

    await task_cache_service.invalidate_user_tasks(
        sample_task.user_id,
    )
