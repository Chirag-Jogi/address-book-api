"""
Application configuration module.

Uses Pydantic BaseSettings to manage application settings with
environment variable support and sensible defaults.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings.

    All settings can be overridden via environment variables.
    For example, set DATABASE_URL env var to use a different database.
    """

    # Application metadata
    APP_TITLE: str = "Address Book API"
    APP_DESCRIPTION: str = (
        "A RESTful API for managing addresses with geospatial search capabilities. "
        "Create, read, update, and delete addresses, and find addresses within a "
        "given distance from any location."
    )
    APP_VERSION: str = "1.0.0"

    # Database configuration
    DATABASE_URL: str = "sqlite+aiosqlite:///./address_book.db"

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Singleton settings instance
settings = Settings()
