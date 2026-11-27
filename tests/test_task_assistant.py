"""
Task Assistant Tests
=====================
Use PydanticAI's `TestModel` — tests must NOT call a real LLM.
`TestModel` automatically generates an output that matches your
`TaskAssistance` schema.

You should implement here:
- test_assist_returns_structured_plan: POST /v1/tasks/{id}/assist returns
  200 with summary, complexity, steps, etc.
- test_assist_other_user_task_returns_404: a user cannot ask for help on
  another user's task
- test_assist_context_contains_task_data: the task data reaches the LLM.
  Tip: capture the messages sent to the model with `capture_run_messages`
  (from pydantic_ai import capture_run_messages) or `FunctionModel`, and
  assert the task title is in the instructions — and that data from other
  users is NOT
- test_assist_handles_llm_failure: returns a controlled error (e.g. 503)

Docs: https://ai.pydantic.dev/testing/
"""

from httpx import AsyncClient
from pydantic_ai import capture_run_messages
from pydantic_ai.models.test import TestModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.task_assistant import task_assistant
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User


async def test_assist_returns_structured_plan(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    user: User,
) -> None:
    task = Task(
        title="Estudar Python",
        description="Praticar desenvolvimento com FastAPI e SQLAlchemy.",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Tecnologia",
        user_id=user.id,
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    with task_assistant.override(model=TestModel()):
        response = await async_client.post(
            f"/v1/tasks/{task.id}/assist",
            headers=auth_headers,
        )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["summary"], str)
    assert data["complexity"] in ["low", "medium", "high"]
    assert data["estimated_hours"] > 0
    assert data["suggested_priority"] in [
        "low",
        "medium",
        "high",
        "urgent",
    ]
    assert isinstance(data["priority_reason"], str)
    assert isinstance(data["steps"], list)
    assert len(data["steps"]) >= 1
    assert isinstance(data["risks"], list)
    assert isinstance(data["clarifying_questions"], list)


async def test_assist_other_user_task_returns_404(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    other_user: User,
) -> None:
    task = Task(
        title="Tarefa de outro usuário",
        description="Esta tarefa não pode ser acessada.",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Tecnologia",
        user_id=other_user.id,
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    response = await async_client.post(
        f"/v1/tasks/{task.id}/assist",
        headers=auth_headers,
    )

    assert response.status_code == 404


async def test_assist_context_contains_task_data(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    user: User,
    other_user: User,
) -> None:
    task = Task(
        title="Minha tarefa exclusiva",
        description="Implementar uma API com FastAPI.",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        department="Tecnologia",
        user_id=user.id,
    )

    other_task = Task(
        title="Tarefa privada de outro usuário",
        description="Informação que não deve chegar ao agente.",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Tecnologia",
        user_id=other_user.id,
    )

    db_session.add_all([task, other_task])
    await db_session.commit()
    await db_session.refresh(task)

    with task_assistant.override(model=TestModel()):
        with capture_run_messages() as messages:
            response = await async_client.post(
                f"/v1/tasks/{task.id}/assist",
                headers=auth_headers,
            )

    assert response.status_code == 200

    captured_messages = str(messages)

    assert "Minha tarefa exclusiva" in captured_messages
    assert "Implementar uma API com FastAPI." in captured_messages
    assert "Tarefa privada de outro usuário" not in captured_messages


async def test_assist_handles_llm_failure(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    user: User,
    monkeypatch,
) -> None:
    task = Task(
        title="Tarefa para testar falha",
        description="Testar o tratamento de erros do assistente.",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        department="Tecnologia",
        user_id=user.id,
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    async def fail_run(*args: object, **kwargs: object) -> None:
        raise RuntimeError("Simulated LLM failure")

    monkeypatch.setattr(task_assistant, "run", fail_run)

    response = await async_client.post(
        f"/v1/tasks/{task.id}/assist",
        headers=auth_headers,
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "The task assistant is temporarily unavailable."
    )
