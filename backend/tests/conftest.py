"""Shared test fixtures for backend tests."""

import pytest
from typing import AsyncGenerator

from httpx import ASGITransport, AsyncClient
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine

from ecommerce.main import app
from ecommerce.database import get_session


@pytest.fixture(scope="function")
async def async_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Create an in-memory SQLite engine for test isolation."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)

    await engine.dispose()


@pytest.fixture(scope="function")
async def async_session(async_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Provide an async session bound to the test engine."""
    async with AsyncSession(async_engine) as session:
        yield session


@pytest.fixture(scope="function")
async def client(async_engine: AsyncEngine) -> AsyncGenerator[AsyncClient, None]:
    """Create an httpx AsyncClient with the test database override."""

    async def _override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with AsyncSession(async_engine) as session:
            yield session

    app.dependency_overrides[get_session] = _override_get_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
