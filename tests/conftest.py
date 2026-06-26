"""
Test fixtures and configuration for the Address Book test suite.

Provides an isolated in-memory SQLite database and an async HTTP
test client for each test run. Tests are fully isolated — each test
gets a fresh database.
"""

import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app


# Use an in-memory SQLite database for tests (fast, isolated)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create a single event loop for the entire test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """
    Create all tables before each test and drop them after.

    This ensures complete test isolation — no data leaks between tests.
    """
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """Override the default DB dependency with the test database."""
    async with TestSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# Override the database dependency for all tests
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """
    Provide an async HTTP test client for making requests to the app.

    Usage in tests:
        async def test_example(client):
            response = await client.get("/")
            assert response.status_code == 200
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac


# ---------------------------------------------------------------------------
# Sample data fixtures
# ---------------------------------------------------------------------------

SAMPLE_ADDRESS = {
    "street": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA",
    "latitude": 40.7128,
    "longitude": -74.0060,
}

SAMPLE_ADDRESS_2 = {
    "street": "456 Oak Avenue",
    "city": "Los Angeles",
    "state": "CA",
    "zip_code": "90001",
    "country": "USA",
    "latitude": 34.0522,
    "longitude": -118.2437,
}

SAMPLE_ADDRESS_NEARBY = {
    "street": "789 Broadway",
    "city": "Newark",
    "state": "NJ",
    "zip_code": "07102",
    "country": "USA",
    "latitude": 40.7357,
    "longitude": -74.1724,
}
