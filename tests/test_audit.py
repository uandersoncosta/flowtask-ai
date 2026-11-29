
from unittest.mock import patch
from uuid import uuid4

import pytest

from app.services.audit_service import log_task_created


@pytest.mark.asyncio
async def test_log_task_created_records_audit_event(caplog):
    task_id = uuid4()
    user_id = uuid4()
    task_title = "Revisar propostas de clientes"

    with caplog.at_level("INFO", logger="app.services.audit_service"):
        await log_task_created(
            task_id=task_id,
            user_id=user_id,
            task_title=task_title,
        )

    record = next(
        record
        for record in caplog.records
        if record.message == "task_created"
    )

    assert record.event == "task.created"
    assert record.task_id == str(task_id)
    assert record.user_id == str(user_id)
    assert record.task_title == task_title


@pytest.mark.asyncio
async def test_create_task_schedules_audit_background_task(
    async_client,
    auth_headers,
):
    with patch(
        "app.api.v1.endpoints.tasks.audit_service.log_task_created"
    ) as audit_mock:
        response = await async_client.post(
            "/v1/tasks",
            headers=auth_headers,
            json={
                "title": "Revisar propostas de clientes",
                "description": "Conferir propostas comerciais.",
                "department": "Comercial",
                "priority": "urgent",
            },
        )

    assert response.status_code == 201
    assert response.json()["title"] == "Revisar propostas de clientes"

    audit_mock.assert_called_once()

    audit_kwargs = audit_mock.call_args.kwargs

    assert str(audit_kwargs["task_id"]) == response.json()["id"]
    assert audit_kwargs["user_id"]
    assert audit_kwargs["task_title"] == "Revisar propostas de clientes"
