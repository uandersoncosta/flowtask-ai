"""
AI Chat Endpoint Tests
=======================
Use PydanticAI's `TestModel` (see tests/conftest.py) — tests must NOT call
a real LLM API.

You should implement here:
- test_chat_requires_auth: unauthenticated request returns 401
- test_chat_creates_task: after a chat message, a task exists in the database
  for the CURRENT user (TestModel calls your tools automatically)
- test_chat_handles_llm_failure: when the model raises an error, the endpoint
  returns a controlled error response instead of crashing
  (tip: `FunctionModel` from `pydantic_ai.models.function` lets you simulate it)
"""

from httpx import AsyncClient
from pydantic_ai.models.test import TestModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.agent import agent
from app.models.task import Task
from app.models.user import User


async def test_chat_requires_auth(
    async_client: AsyncClient,
) -> None:
    response = await async_client.post(
        "/v1/chat",
        json={"message": "Crie uma tarefa para o departamento Comercial."},
    )

    assert response.status_code == 401


async def test_chat_creates_task(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    user: User,
) -> None:
    with agent.override(model=TestModel(call_tools=["create_task_tool"])):
        response = await async_client.post(
            "/v1/chat",
            headers=auth_headers,
            json={
                "message": (
                    "Crie uma tarefa urgente para o departamento Comercial."
                )
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["reply"], str)
    assert data["created_task"] is not None

    created_task = await db_session.scalar(
        select(Task).where(Task.user_id == user.id)
    )

    assert created_task is not None
    assert created_task.id is not None
    assert created_task.user_id == user.id

    assert data["created_task"]["id"] == str(created_task.id)


async def test_chat_handles_llm_failure(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    monkeypatch,
) -> None:
    async def fail_run(*args: object, **kwargs: object) -> None:
        raise RuntimeError("Simulated LLM failure")

    monkeypatch.setattr(agent, "run", fail_run)

    response = await async_client.post(
        "/v1/chat",
        headers=auth_headers,
        json={"message": "Olá, preciso de ajuda."},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The AI assistant is temporarily unavailable."
    )
