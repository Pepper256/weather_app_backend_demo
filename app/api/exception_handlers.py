from fastapi import Request
from fastapi.responses import JSONResponse

from app.services.errors import ServiceError


async def service_error_handler(_request: Request, exc: ServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


async def not_implemented_handler(
    _request: Request,
    _exc: NotImplementedError,
) -> JSONResponse:
    """Temporary 501 response while service methods are being implemented."""
    return JSONResponse(
        status_code=501,
        content={"detail": "This service method is not implemented yet"},
    )
