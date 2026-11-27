"""
Task Schemas
=============
Pydantic v2 models for task CRUD and for the AI agent tool validation.

You should implement here:
- TaskStatus and TaskPriority enums (reuse them in the SQLAlchemy model)
- TaskCreate: title (str, 3-200 chars), description (str | None),
  priority (TaskPriority, default medium), department (str)
- TaskUpdate: all fields optional (for PATCH), including status
- TaskResponse: all fields + id, status, created_at, updated_at
  (`from_attributes=True`)
- (Optional) TaskListResponse: items + pagination metadata (total, skip, limit)

`TaskCreate` is also used by the AI agent tool: the data extracted by the
LLM must pass through it before reaching the database.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.task import TaskPriority, TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    department: str = Field(min_length=1, max_length=100)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    department: str | None = Field(default=None, min_length=1, max_length=100)


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    department: str
    user_id: UUID
    created_at: datetime
    updated_at: datetime
