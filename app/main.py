from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.exception_handlers import (
    not_implemented_handler,
    service_error_handler,
)
from app.api.v1.router import api_router
from app.core.logging import configure_logging, get_logger
from app.db.init_db import init_db
from app.db.session import dispose_engine
from app.services.errors import ServiceError


configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None]:
    logger.info("Application startup")
    init_db()
    try:
        yield
    finally:
        logger.info("Application shutdown")
        dispose_engine()


app = FastAPI(
    title="Weather App Backend",
    version="0.1.0",
    description=(
        "Weather lookup, hourly forecasts, persisted daily weather, "
        "CRUD operations, and exports."
    ),
    lifespan=lifespan,
    # Native OpenTelemetry is not needed for this demo and the installed
    # OpenTelemetry version is incompatible with FastAPI's log bridge.
    telemetry={"tracing": False, "metrics": False, "logs": False},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

app.add_exception_handler(ServiceError, service_error_handler)
app.add_exception_handler(NotImplementedError, not_implemented_handler)


@app.get("/", include_in_schema=False)
def root(request: Request) -> dict[str, str]:
    logger.info(
        "[info] Service access, url: %s, root endpoint, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    response = {
        "message": "Weather App Backend",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
    logger.info(
        "[info] Service success, url: %s, time: %s",
        request.url.path,
        datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return response
