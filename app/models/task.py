"""
Task Model (Core Business Entity)
===================================
This file defines the Task SQLAlchemy model.

Use app/models/user.py as a reference for the SQLAlchemy 2.0 typed style
(`Mapped[...]` + `mapped_column(...)`).

You should implement here:
- Task class inheriting from Base, table name "tasks"
- Fields:
    id (UUID, primary key)
    title (str, required)
    description (str, optional)
    status (enum: pending / in_progress / completed)  -> default "pending"
    priority (enum: low / medium / high / urgent)     -> default "medium"
    department (str)
    user_id (UUID, FK to users.id)  -> the OWNER of the task
    created_at (datetime), updated_at (datetime)

Every task belongs to exactly one user (`user_id`). A user must NEVER be able
to read, update or delete a task owned by another user.

After creating the model, remember to:
1. Import it in app/models/__init__.py (so Alembic can detect it)
2. Generate and apply a migration:
       alembic revision --autogenerate -m "create users and tasks tables"
       alembic upgrade head
"""

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy import (
    Enum as SAEnum,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TaskStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    title: Mapped[str] = mapped_column(String(255), nullable=False)

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    status: Mapped[TaskStatus] = mapped_column(
        SAEnum(
            TaskStatus,
            name="task_status",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        default=TaskStatus.PENDING,
        nullable=False,
    )

    priority: Mapped[TaskPriority] = mapped_column(
        SAEnum(
            TaskPriority,
            name="task_priority",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        default=TaskPriority.MEDIUM,
        nullable=False,
    )

    department: Mapped[str] = mapped_column(String(100), nullable=False)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
