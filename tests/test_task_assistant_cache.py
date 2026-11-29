
"""Tests for the task assistant Redis cache."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from app.models.task import Task, TaskPriority, TaskStatus
from app.schemas.assistance import TaskAssistance
from app.services import task_assistant_service


class FakeRedis:
    """In-memory asynchronous Redis mock."""

    def __init__(self):
        self.data = {}

    async def get(self, key):
        return self.data.get(key)

    async def set(self, key, value, ex=None):
        self.data[key] = value


@pytest.fixture
def sample_task():
    """Create a task for assistant cache tests."""
    now = datetime.now(UTC)

    return Task(
        id=uuid4(),
        title="Implement Redis cache",
        description="Cache assistant evaluations",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Technology",
        user_id=uuid4(),
        created_at=now,
        updated_at=now,
    )


@pytest.fixture
def sample_assistance():
    """Create a valid assistant evaluation."""
    return TaskAssistance(
        summary="Implement a cache for task evaluations.",
        complexity="medium",
        estimated_hours=4.0,
        suggested_priority=TaskPriority.HIGH,
        priority_reason="The feature improves application performance.",
        steps=[
            "Implement Redis caching",
            "Create automated tests",
        ],
        risks=["Redis may become unavailable"],
        clarifying_questions=[],
    )


@pytest.fixture
def fake_db():
    """Create a mocked database session."""
    db = AsyncMock()

    result = SimpleNamespace(
        scalars=lambda: SimpleNamespace(all=lambda: [])
    )

    db.execute.return_value = result

    return db


@pytest.mark.asyncio
async def test_repeated_assistance_uses_cache(
    monkeypatch,
    sample_task,
    sample_assistance,
    fake_db,
):
    """Avoid a second LLM call when the task has not changed."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_assistant_service,
        "get_redis",
        lambda: redis,
    )

    monkeypatch.setattr(
        task_assistant_service.task_service,
        "get_task",
        AsyncMock(return_value=sample_task),
    )

    agent_run = AsyncMock(
        return_value=SimpleNamespace(output=sample_assistance)
    )

    monkeypatch.setattr(
        task_assistant_service.task_assistant,
        "run",
        agent_run,
    )

    first_result = await task_assistant_service.assist_task(
        fake_db,
        sample_task.user_id,
        sample_task.id,
    )

    second_result = await task_assistant_service.assist_task(
        fake_db,
        sample_task.user_id,
        sample_task.id,
    )

    assert first_result == sample_assistance
    assert second_result == sample_assistance
    assert agent_run.await_count == 1


@pytest.mark.asyncio
async def test_task_update_generates_new_assistance(
    monkeypatch,
    sample_task,
    sample_assistance,
    fake_db,
):
    """Generate a new evaluation when the task changes."""
    redis = FakeRedis()

    monkeypatch.setattr(
        task_assistant_service,
        "get_redis",
        lambda: redis,
    )

    updated_task = Task(
        id=sample_task.id,
        title="Updated task title",
        description=sample_task.description,
        status=sample_task.status,
        priority=sample_task.priority,
        department=sample_task.department,
        user_id=sample_task.user_id,
        created_at=sample_task.created_at,
        updated_at=sample_task.updated_at + timedelta(seconds=1),
    )

    monkeypatch.setattr(
        task_assistant_service.task_service,
        "get_task",
        AsyncMock(side_effect=[sample_task, updated_task]),
    )

    agent_run = AsyncMock(
        return_value=SimpleNamespace(output=sample_assistance)
    )

    monkeypatch.setattr(
        task_assistant_service.task_assistant,
        "run",
        agent_run,
    )

    await task_assistant_service.assist_task(
        fake_db,
        sample_task.user_id,
        sample_task.id,
    )

    await task_assistant_service.assist_task(
        fake_db,
        sample_task.user_id,
        sample_task.id,
    )

    assert agent_run.await_count == 2


@pytest.mark.asyncio
async def test_assistance_works_without_redis(
    monkeypatch,
    sample_task,
    sample_assistance,
    fake_db,
):
    """Generate an evaluation normally when Redis is unavailable."""
    monkeypatch.setattr(
        task_assistant_service,
        "get_redis",
        lambda: None,
    )

    monkeypatch.setattr(
        task_assistant_service.task_service,
        "get_task",
        AsyncMock(return_value=sample_task),
    )

    agent_run = AsyncMock(
        return_value=SimpleNamespace(output=sample_assistance)
    )

    monkeypatch.setattr(
        task_assistant_service.task_assistant,
        "run",
        agent_run,
    )

    result = await task_assistant_service.assist_task(
        fake_db,
        sample_task.user_id,
        sample_task.id,
    )

    assert result == sample_assistance
    agent_run.assert_awaited_once()
