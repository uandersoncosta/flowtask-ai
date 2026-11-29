"""
Task Service (Business Logic)
==============================
You should implement here (all functions async, all scoped by user_id):

- create_task(db, user_id, data: TaskCreate) -> Task
- list_tasks(db, user_id, status=None, priority=None, skip=0, limit=20) -> list[Task]
- get_task(db, user_id, task_id) -> Task   (raise a "not found" error if missing
  or owned by another user)
- update_task(db, user_id, task_id, data: TaskUpdate) -> Task
- delete_task(db, user_id, task_id) -> None

This service is called by:
- Task CRUD endpoints (app/api/v1/endpoints/tasks.py)
- AI agent tools (app/agent/tools.py)

Keeping the logic here means the API and the agent share the same rules.
"""
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskPriority, TaskStatus
from app.repositories import task_repository
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import task_cache_service


async def create_task(
    db: AsyncSession,
    user_id: UUID,
    task_data: TaskCreate,
) -> Task:
    """Create a task and invalidate the user's cache."""
    task = Task(
        **task_data.model_dump(),
        user_id=user_id,
    )

    created_task = await task_repository.create(db, task)

    await task_cache_service.invalidate_user_tasks(user_id)

    return created_task


async def list_tasks(
    db: AsyncSession,
    user_id: UUID,
    task_status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Task]:
    """List tasks using Redis cache when available."""
    cached_tasks = await task_cache_service.get_cached_tasks(
        user_id=user_id,
        task_status=task_status,
        priority=priority,
        skip=skip,
        limit=limit,
    )

    if cached_tasks is not None:
        return cached_tasks

    tasks = await task_repository.list_by_user(
        db=db,
        user_id=user_id,
        status=task_status,
        priority=priority,
        skip=skip,
        limit=limit,
    )

    await task_cache_service.set_cached_tasks(
        user_id=user_id,
        tasks=tasks,
        task_status=task_status,
        priority=priority,
        skip=skip,
        limit=limit,
    )

    return tasks


async def get_task(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID,
) -> Task:
    """Get a task belonging to the specified user."""
    task = await task_repository.get_by_id(
        db=db,
        user_id=user_id,
        task_id=task_id,
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return task


async def update_task(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID,
    task_data: TaskUpdate,
) -> Task:
    """Update a task and invalidate the user's cache."""
    task = await get_task(db, user_id, task_id)

    update_data = task_data.model_dump(exclude_unset=True)

    updated_task = await task_repository.update(
        db=db,
        task=task,
        data=update_data,
    )

    await task_cache_service.invalidate_user_tasks(user_id)

    return updated_task


async def delete_task(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID,
) -> None:
    """Delete a task and invalidate the user's cache."""
    task = await get_task(db, user_id, task_id)

    await task_repository.delete(db, task)

    await task_cache_service.invalidate_user_tasks(user_id)
