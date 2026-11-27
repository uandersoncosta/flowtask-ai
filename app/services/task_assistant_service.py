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

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.task_assistant import AssistantDeps, task_assistant
from app.models.task import Task, TaskStatus
from app.schemas.assistance import TaskAssistance
from app.services import task_service

logger = logging.getLogger(__name__)


class TaskAssistantError(Exception):
    """Raised when the task assistant cannot generate a valid response."""


async def assist_task(
    db: AsyncSession,
    user_id: UUID,
    task_id: UUID
) -> TaskAssistance:
    # Load the task, ensuring it belongs to the authenticated user.
    task = await task_service.get_task(db, user_id, task_id)

    # Find up to five open tasks from the same user and department.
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

    # Run the AI agent and measure execution time.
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

        logger.info(
            "Task assistance completed",
            extra={
                "task_id": str(task_id),
                "duration_seconds": round(duration, 3),
                "success": True,
            },
        )

        return response.output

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
