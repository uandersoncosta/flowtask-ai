
"""
Audit Service
=============
Records application audit events using structured logging.
"""

import logging
from uuid import UUID

logger = logging.getLogger(__name__)


async def log_task_created(
    task_id: UUID,
    user_id: UUID,
    task_title: str,
) -> None:
    """Record a task creation event in the application audit log."""

    logger.info(
        "task_created",
        extra={
            "event": "task.created",
            "task_id": str(task_id),
            "user_id": str(user_id),
            "task_title": task_title,
        },
    )
