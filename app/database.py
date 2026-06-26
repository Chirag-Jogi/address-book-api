"""
Database configuration and session management.

Sets up the async SQLAlchemy engine, session factory, and provides
a dependency for injecting database sessions into FastAPI routes.
"""

import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

logger = logging.getLogger(__name__)

# Create async engine with SQLite-specific settings
# - echo=False: disable SQL logging in production (set True for debugging)
# - connect_args: SQLite requires check_same_thread=False for async usage
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)

# Async session factory
# - expire_on_commit=False: prevents lazy-load errors after commit in async context
async_session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""

    pass


async def create_tables() -> None:
    """
    Create all database tables defined by ORM models.

    Called during application startup to ensure the database schema exists.
    Uses `create_all` which is safe to call multiple times (no-op if tables exist).
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created successfully.")


async def get_db() -> AsyncSession:
    """
    FastAPI dependency that provides an async database session.

    Yields a session and ensures it is properly closed after the request,
    even if an exception occurs.

    Yields:
        AsyncSession: An async SQLAlchemy session.
    """
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()
