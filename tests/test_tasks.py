"""
Task CRUD Tests
================
You should implement here:
- test_create_task: authenticated user can create a task
- test_create_task_invalid_payload: invalid body returns 422
- test_list_tasks: returns the user's tasks
- test_update_task: PATCH changes only the sent fields
- test_delete_task: task is removed (204) and then returns 404
"""

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User


async def test_create_task(
    async_client: AsyncClient,
    auth_headers: dict[str, str]
) -> None:
    payload = {
        "title": "Estudar Python",
        "description": "Praticar FastAPI",
        "status": "pending",
        "priority": "high",
        "department": "Tecnologia"
    }

    response = await async_client.post(
        "/v1/tasks",
        json=payload,
        headers=auth_headers
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == payload["title"]
    assert data["description"] == payload["description"]
    assert data["status"] == "pending"
    assert data["priority"] == "high"
    assert data["department"] == "Tecnologia"
    assert "id" in data
    assert "user_id" in data


async def test_create_task_invalid_payload(
    async_client: AsyncClient,
    auth_headers: dict[str, str]
) -> None:
    payload = {
        "title": "",
        "status": "invalid_status",
        "priority": "high",
        "department": "Tecnologia"
    }

    response = await async_client.post(
        "/v1/tasks",
        json=payload,
        headers=auth_headers
    )

    assert response.status_code == 422


async def test_list_tasks(
    async_client: AsyncClient,
    auth_headers: dict[str, str],
    db_session: AsyncSession,
    user: User,
    other_user: User
) -> None:
    own_task = Task(
        title="Minha tarefa",
        description="Tarefa do usuário autenticado",
        status=TaskStatus.PENDING,
        priority=TaskPriority.MEDIUM,
        department="Tecnologia",
        user_id=user.id
    )

    other_task = Task(
        title="Tarefa de outro usuário",
        description="Não deve aparecer na listagem",
        status=TaskStatus.PENDING,
        priority=TaskPriority.HIGH,
        department="Tecnologia",
        user_id=other_user.id
    )

    db_session.add_all([own_task, other_task])
    await db_session.commit()

    response = await async_client.get(
        "/v1/tasks",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Minha tarefa"
    assert data[0]["user_id"] == str(user.id)


async def test_update_task(
    async_client: AsyncClient,
    auth_headers: dict[str, str]
) -> None:
    payload = {
        "title": "Tarefa original",
        "description": "Descrição original",
        "status": "pending",
        "priority": "medium",
        "department": "Tecnologia"
    }

    create_response = await async_client.post(
        "/v1/tasks",
        json=payload,
        headers=auth_headers
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    response = await async_client.patch(
        f"/v1/tasks/{task_id}",
        json={"status": "in_progress"},
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "in_progress"
    assert data["title"] == "Tarefa original"
    assert data["description"] == "Descrição original"
    assert data["priority"] == "medium"


async def test_delete_task(
    async_client: AsyncClient,
    auth_headers: dict[str, str]
) -> None:
    payload = {
        "title": "Tarefa para excluir",
        "description": "Teste de exclusão",
        "status": "pending",
        "priority": "low",
        "department": "Tecnologia",
    }

    create_response = await async_client.post(
        "/v1/tasks",
        json=payload,
        headers=auth_headers
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    delete_response = await async_client.delete(
        f"/v1/tasks/{task_id}",
        headers=auth_headers
    )

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = await async_client.get(
        f"/v1/tasks/{task_id}",
        headers=auth_headers
    )

    assert get_response.status_code == 404
