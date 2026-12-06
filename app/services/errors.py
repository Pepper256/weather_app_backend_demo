from __future__ import annotations


class ServiceError(Exception):
    """Base class for errors that the API can map to an HTTP response."""

    status_code = 500

    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


class BadRequestError(ServiceError):
    status_code = 400


class NotFoundError(ServiceError):
    status_code = 404


class ValidationError(ServiceError):
    status_code = 422


class UpstreamBadGatewayError(ServiceError):
    status_code = 502


class UpstreamUnavailableError(ServiceError):
    status_code = 503


class UpstreamTimeoutError(ServiceError):
    status_code = 504
