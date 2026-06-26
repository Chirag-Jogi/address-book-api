"""
FastAPI application entry point.

Configures the application with:
- Structured logging
- Lifespan events (database initialization on startup)
- CORS middleware
- API router registration
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import create_tables
from app.routers.addresses import router as addresses_router


def setup_logging() -> None:
    """
    Configure structured logging for the application.

    Sets up a consistent log format with timestamps, log levels,
    and module names for easy debugging and monitoring.
    """
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Startup:
        - Configure logging
        - Create database tables

    Shutdown:
        - (cleanup happens automatically via garbage collection)
    """
    # --- Startup ---
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("Starting %s v%s", settings.APP_TITLE, settings.APP_VERSION)
    await create_tables()
    logger.info("Application startup complete.")

    yield  # Application runs here

    # --- Shutdown ---
    logger.info("Application shutdown complete.")


# ---------------------------------------------------------------------------
# Application Factory
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware — allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(addresses_router)


@app.get("/", tags=["Health"])
async def root():
    """
    Root endpoint — health check.

    Returns basic application info to confirm the API is running.
    """
    return {
        "application": settings.APP_TITLE,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "status": "healthy",
    }
