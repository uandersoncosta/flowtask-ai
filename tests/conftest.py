from collections.abc import AsyncGenerator
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.api.deps import get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.base import Base
from app.models.user import User


@pytest.fixture
async def test_engine():
    from app.config import settings

    test_database_url = settings.TEST_DATABASE_URL

    if not test_database_url:
        raise RuntimeError("TEST_DATABASE_URL is not configured.")

    engine = create_async_engine(
        test_database_url,
        echo=False,
        pool_pre_ping=True,
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with session_factory() as session:
        yield session


@pytest.fixture
async def override_get_db(db_session: AsyncSession):
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db

    yield

    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
async def async_client(override_get_db) -> AsyncGenerator[AsyncClient, None]:
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client


@pytest.fixture
async def user(db_session: AsyncSession) -> User:
    test_user = User(
        email=f"user-{uuid4()}@example.com",
        full_name="Test User",
        hashed_password=hash_password("password123"),
    )

    db_session.add(test_user)
    await db_session.commit()
    await db_session.refresh(test_user)

    return test_user


@pytest.fixture
def auth_headers(user: User) -> dict[str, str]:
    token = create_access_token(str(user.id))

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def other_user(db_session: AsyncSession) -> User:
    test_user = User(
        email=f"other-{uuid4()}@example.com",
        full_name="Other User",
        hashed_password=hash_password("password123"),
    )

    db_session.add(test_user)
    await db_session.commit()
    await db_session.refresh(test_user)

    return test_user
