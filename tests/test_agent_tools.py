
"""Tests for AI agent tools."""

from types import SimpleNamespace
from typing import Any, cast

import pytest
from pydantic_ai import RunContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.tools import list_tasks_tool
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User


def make_task(
    user_id,
    title: str,
    priority: TaskPriority = TaskPriority.MEDIUM,
    status: TaskStatus = TaskStatus.PENDING,
) -> Task:
    """Create a task instance for testing."""
    return Task(
        title=title,
        description=f"Description for {title}",
        priority=priority,
        status=status,
        department="Comercial",
        user_id=user_id,
    )


def make_context(db_session: AsyncSession, user: User) -> RunContext[Any]:
    """Build the dependencies expected by the agent tool."""
    return cast(
        RunContext[Any],
        SimpleNamespace(
            deps=SimpleNamespace(
                db=db_session,
                user_id=user.id,
            )
        ),
    )


@pytest.mark.asyncio
async def test_list_tasks_returns_only_current_user_tasks(
    db_session: AsyncSession,
    user: User,
    other_user: User,
) -> None:
    own_task = make_task(user.id, "Minha tarefa")
    other_task = make_task(other_user.id, "Tarefa de outro usuário")

    db_session.add_all([own_task, other_task])
    await db_session.commit()

    ctx = make_context(db_session, user)

    result = await list_tasks_tool(ctx)

    assert len(result) == 1
    assert result[0]["title"] == "Minha tarefa"
    assert result[0]["task_id"] == str(own_task.id)


@pytest.mark.asyncio
async def test_list_tasks_filters_by_priority(
    db_session: AsyncSession,
    user: User,
) -> None:
    urgent_task = make_task(
        user.id,
        "Tarefa urgente",
        priority=TaskPriority.URGENT,
    )
    normal_task = make_task(
        user.id,
        "Tarefa normal",
        priority=TaskPriority.MEDIUM,
    )

    db_session.add_all([urgent_task, normal_task])
    await db_session.commit()

    ctx = make_context(db_session, user)

    result = await list_tasks_tool(
        ctx,
        priority=TaskPriority.URGENT,
    )

    assert len(result) == 1
    assert result[0]["title"] == "Tarefa urgente"
    assert result[0]["priority"] == TaskPriority.URGENT.value


@pytest.mark.asyncio
async def test_list_tasks_filters_by_status(
    db_session: AsyncSession,
    user: User,
) -> None:
    pending_task = make_task(
        user.id,
        "Tarefa pendente",
        status=TaskStatus.PENDING,
    )
    completed_task = make_task(
        user.id,
        "Tarefa concluída",
        status=TaskStatus.COMPLETED,
    )

    db_session.add_all([pending_task, completed_task])
    await db_session.commit()

    ctx = make_context(db_session, user)

    result = await list_tasks_tool(
        ctx,
        status=TaskStatus.COMPLETED,
    )

    assert len(result) == 1
    assert result[0]["title"] == "Tarefa concluída"
    assert result[0]["status"] == TaskStatus.COMPLETED.value
