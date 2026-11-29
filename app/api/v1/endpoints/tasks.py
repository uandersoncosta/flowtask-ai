"""
Task CRUD Endpoints
====================
You should implement here:

- GET    /v1/tasks         -> list the current user's tasks
                              (optional filters: status, priority; pagination)
- POST   /v1/tasks         -> create a task owned by the current user
- GET    /v1/tasks/{id}    -> get one task
- PATCH  /v1/tasks/{id}    -> partially update a task
- DELETE /v1/tasks/{id}    -> delete a task (204 No Content)
- POST   /v1/tasks/{id}/assist -> the AI evaluates the task and returns an
                              action plan (`TaskAssistance`). Uses
                              app/services/task_assistant_service.py.
                              Same isolation rule: 404 for other users' tasks.

All routes must:
1. Require authentication (`Depends(get_current_user)`)
2. Only operate on tasks owned by the current user. Accessing a task that
   belongs to another user must return 404 (do not reveal it exists).
3. Use Pydantic schemas for request bodies and `response_model`.
4. Keep the route thin: business logic goes in app/services/task_service.py.
"""

from typing import Annotated
from uuid import UUID

from fastapi import (
  APIRouter,
  BackgroundTasks,
  Depends,
  HTTPException,
  Query,
  Response,
  status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.assistance import TaskAssistance
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services import audit_service, task_service
from app.services.task_assistant_service import (
  TaskAssistantError,
  assist_task,
)

router = APIRouter()

T_DbSession = Annotated[AsyncSession, Depends(get_db)]
T_CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get(
  "",
  response_model=list[TaskResponse]
)
async def list_tasks(
    db: T_DbSession,
    current_user: T_CurrentUser,
    task_status: Annotated[TaskStatus | None, Query(alias="status")] = None,
    priority: TaskPriority | None = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> list[TaskResponse]:
  tasks = await task_service.list_tasks(
      db=db,
      user_id=current_user.id,
      task_status=task_status,
      priority=priority,
      skip=skip,
      limit=limit
  )

  return [
    TaskResponse.model_validate(task)
    for task in tasks
  ]


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    task_data: TaskCreate,
    background_tasks: BackgroundTasks,
    db: T_DbSession,
    current_user: T_CurrentUser,
) -> TaskResponse:
    """Create a task and register its audit event in the background."""

    task = await task_service.create_task(
        db=db,
        user_id=current_user.id,
        task_data=task_data,
    )

    background_tasks.add_task(
        audit_service.log_task_created,
        task_id=task.id,
        user_id=current_user.id,
        task_title=task.title,
    )

    return TaskResponse.model_validate(task)


@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
async def get_task(
    task_id: UUID,
    db: T_DbSession,
    current_user: T_CurrentUser
) -> TaskResponse:
    task = await task_service.get_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id
    )

    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: T_DbSession,
    current_user: T_CurrentUser
) -> TaskResponse:
    task = await task_service.update_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id,
        task_data=task_data
    )

    return TaskResponse.model_validate(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_task(
    task_id: UUID,
    db: T_DbSession,
    current_user: T_CurrentUser,
) -> Response:
    await task_service.delete_task(
        db=db,
        user_id=current_user.id,
        task_id=task_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{task_id}/assist",
    response_model=TaskAssistance
)
async def assist_with_task(
    task_id: UUID,
    db: T_DbSession,
    current_user: T_CurrentUser
) -> TaskAssistance:
    """Generate an AI-powered execution plan for a task."""

    try:
        return await assist_task(
            db=db,
            user_id=current_user.id,
            task_id=task_id,
        )
    except TaskAssistantError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
