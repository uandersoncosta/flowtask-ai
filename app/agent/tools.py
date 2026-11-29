"""
AI Agent Tools (Tool Calling)
==============================
Functions the PydanticAI agent can call autonomously.

Required:
- create_task_tool: receives the entities extracted by the LLM (title,
  priority, department, optional description), validates them with the
  `TaskCreate` schema and saves the task via `task_service.create_task`
  for the CURRENT user (`ctx.deps.user_id`).

Optional (diferencial):
- list_tasks_tool: lets the user ask "quais são minhas tarefas urgentes?"

Each tool must:
1. Have typed parameters and a clear docstring (PydanticAI sends the
   docstring and the parameter types to the LLM as the tool description)
2. Get the db session and user id from `ctx.deps` — NEVER from the LLM
3. Return a small structured result (dict or Pydantic model)

Example:
    from pydantic_ai import RunContext

    async def create_task_tool(
        ctx: RunContext["AgentDeps"],
        title: str,
        priority: TaskPriority,
        department: str,
        description: str | None = None,
    ) -> dict:
        \"\"\"Create a new task for the current user.\"\"\"
        data = TaskCreate(title=title, priority=priority, department=department,
                          description=description)
        task = await task_service.create_task(ctx.deps.db, ctx.deps.user_id, data)
        return {"task_id": str(task.id), "title": task.title}

Docs: https://ai.pydantic.dev/tools/
"""

from typing import Any

from pydantic_ai import RunContext

from app.models.task import TaskPriority, TaskStatus
from app.schemas.task import TaskCreate
from app.services import task_service


async def create_task_tool(
    ctx: RunContext[Any],
    title: str,
    priority: TaskPriority,
    department: str,
    description: str | None = None
) -> dict[str, str]:
    """Create a new task for the currently authenticated user.

    Returns:
        A dictionary containing the created task ID and its details.
    """
    data = TaskCreate(
        title=title,
        priority=priority,
        department=department,
        description=description,
    )

    task = await task_service.create_task(
        db=ctx.deps.db,
        user_id=ctx.deps.user_id,
        task_data=data
    )

    ctx.deps.created_task = task

    return {
        "task_id": str(task.id),
        "title": task.title,
        "priority": task.priority.value,
        "department": task.department,
        "status": task.status.value
    }


async def list_tasks_tool(
    ctx: RunContext[Any],
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
) -> list[dict[str, str]]:
    """List tasks belonging to the current user.

    Optional filters can be used to search by status or priority.
    Never returns tasks belonging to other users.
    """
    tasks = await task_service.list_tasks(
        db=ctx.deps.db,
        user_id=ctx.deps.user_id,
        task_status=status,
        priority=priority,
    )

    return [
        {
            "task_id": str(task.id),
            "title": task.title,
            "status": task.status.value,
            "priority": task.priority.value,
            "department": task.department,
        }
        for task in tasks
    ]

