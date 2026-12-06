from __future__ import annotations

BAD_REQUEST = {400: {"description": "Bad request"}}
NOT_FOUND = {404: {"description": "Resource not found"}}
VALIDATION_ERROR = {422: {"description": "Validation error"}}
INTERNAL_ERROR = {500: {"description": "Internal server error"}}
UPSTREAM_ERROR = {
    502: {"description": "Upstream weather/geocoding service returned bad data"},
    503: {"description": "Upstream weather/geocoding service is unavailable"},
    504: {"description": "Upstream weather/geocoding service timed out"},
}
