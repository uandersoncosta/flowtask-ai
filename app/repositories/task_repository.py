"""
Task Repository (Data Access Layer)
=====================================
Encapsulates all database queries for the Task model.

You should implement here:
- get_by_id(db, user_id, task_id)
- list_by_user(db, user_id, status=None, priority=None, skip=0, limit=20)
- create(db, task)
- update(db, task, data: dict)
- delete(db, task)

All queries MUST filter by user_id. Never return a task owned by another user.

Example:
    async def list_by_user(db: AsyncSession, user_id: UUID, skip=0, limit=20):
        query = (
            select(Task)
            .where(Task.user_id == user_id)
            .order_by(Task.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await db.execute(query)
        return result.scalars().all()
"""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskPriority, TaskStatus


async def get_by_id(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID,
) -> Task | None:
    """Retrieve a task by ID, ensuring it belongs to the user."""
    query = select(Task).where(
        Task.id == task_id,
        Task.user_id == user_id,
    )

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def list_by_user(
    db: AsyncSession,
    user_id: UUID,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Task]:
    """List tasks belonging to a user with optional filters."""
    query = select(Task).where(Task.user_id == user_id)

    if status is not None:
        query = query.where(Task.status == status)

    if priority is not None:
        query = query.where(Task.priority == priority)

    query = (
        query
        .order_by(Task.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return list(result.scalars().all())


async def create(
    db: AsyncSession,
    task: Task,
) -> Task:
    """Create and persist a task."""
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def update(
    db: AsyncSession,
    task: Task,
    data: dict,
) -> Task:
    """Update the provided fields of a task."""
    for field, value in data.items():
        setattr(task, field, value)

    await db.commit()
    await db.refresh(task)
    return task


async def delete(
    db: AsyncSession,
    task: Task,
) -> None:
    """Delete a task."""
    await db.delete(task)
    await db.commit()
