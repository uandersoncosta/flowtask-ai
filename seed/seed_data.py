"""
Seed Data Script
=================
Populates the database with data for immediate testing.

You should implement here:
- Create at least 2 users (to demonstrate the per-user isolation), e.g.:
    ana@example.com   / password123
    bruno@example.com / password123
- Create a few tasks for each user, with different statuses and priorities
- Make the script idempotent (running it twice should not duplicate data
  or crash)

Run with: python -m seed.seed_data
(or inside Docker: docker compose exec api python -m seed.seed_data)

Use `async_session_maker` (app/core/database.py), `hash_password`
(app/core/security.py) and `asyncio.run(main())` as the entry point.

Document the seed credentials in the README so reviewers can log in.
"""

import asyncio

from sqlalchemy import select

from app.core.database import async_session_maker, engine
from app.core.security import hash_password
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

SEED_USERS = [
    {
        "email": "ana@example.com",
        "full_name": "Ana Silva",
        "password": "password123",
        "department": "Administrativo",
        "tasks": [
            {
                "title": "Organizar documentos administrativos",
                "description": "Revisar e organizar os documentos do setor.",
                "status": TaskStatus.PENDING,
                "priority": TaskPriority.HIGH,
            },
            {
                "title": "Atualizar relatórios mensais",
                "description": "Atualizar os indicadores do último mês.",
                "status": TaskStatus.IN_PROGRESS,
                "priority": TaskPriority.MEDIUM,
            },
            {
                "title": "Enviar relatório financeiro",
                "description": "Preparar e enviar o relatório financeiro.",
                "status": TaskStatus.COMPLETED,
                "priority": TaskPriority.URGENT,
            },
        ],
    },
    {
        "email": "bruno@example.com",
        "full_name": "Bruno Costa",
        "password": "password123",
        "department": "Tecnologia",
        "tasks": [
            {
                "title": "Revisar documentação da API",
                "description": "Verificar e atualizar a documentação dos endpoints.",
                "status": TaskStatus.PENDING,
                "priority": TaskPriority.MEDIUM,
            },
            {
                "title": "Corrigir erros do sistema",
                "description": "Investigar e corrigir erros identificados nos testes.",
                "status": TaskStatus.IN_PROGRESS,
                "priority": TaskPriority.URGENT,
            },
            {
                "title": "Implementar testes automatizados",
                "description": "Criar testes para os principais fluxos da aplicação.",
                "status": TaskStatus.COMPLETED,
                "priority": TaskPriority.HIGH,
            },
        ],
    },
]


async def main() -> None:
    """Create demo users and tasks if they do not already exist."""
    try:
        async with async_session_maker() as session:
            for user_data in SEED_USERS:
                user = await session.scalar(
                    select(User).where(User.email == user_data["email"])
                )

                if user is None:
                    user = User(
                        email=user_data["email"],
                        full_name=user_data["full_name"],
                        hashed_password=hash_password(user_data["password"]),
                        is_active=True,
                    )
                    session.add(user)
                    await session.flush()
                    print(f"Usuário criado: {user.email}")
                else:
                    print(f"Usuário já existente: {user.email}")

                for task_data in user_data["tasks"]:
                    existing_task = await session.scalar(
                        select(Task).where(
                            Task.user_id == user.id,
                            Task.title == task_data["title"],
                        )
                    )

                    if existing_task is None:
                        task = Task(
                            title=task_data["title"],
                            description=task_data["description"],
                            status=task_data["status"],
                            priority=task_data["priority"],
                            department=user_data["department"],
                            user_id=user.id,
                        )
                        session.add(task)
                        print(f"  Tarefa criada: {task.title}")
                    else:
                        print(f"  Tarefa já existente: {existing_task.title}")

            await session.commit()
            print("Seed executado com sucesso!")

    except Exception:
        raise

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
