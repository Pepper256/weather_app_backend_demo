from __future__ import annotations

import logging
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Final

from app.core.config import settings


APP_LOGGER_NAME: Final = "app"
_HANDLER_MARKER: Final = "_weather_app_handler"
_LOG_FORMAT: Final = "%(asctime)sZ | %(levelname)-8s | %(name)s | %(message)s"
_DATE_FORMAT: Final = "%Y-%m-%dT%H:%M:%S"
_LOG_LEVELS: Final[dict[str, int]] = {
    "CRITICAL": logging.CRITICAL,
    "FATAL": logging.CRITICAL,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "WARN": logging.WARNING,
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
    "NOTSET": logging.NOTSET,
}

_configured = False


class _UTCFormatter(logging.Formatter):
    """Format timestamps in UTC regardless of the host timezone."""

    converter = time.gmtime


def _resolve_level(value: str) -> int:
    return _LOG_LEVELS.get(value.upper(), logging.INFO)


def _remove_owned_handlers(logger: logging.Logger) -> None:
    for handler in list(logger.handlers):
        if getattr(handler, _HANDLER_MARKER, False):
            logger.removeHandler(handler)
            handler.close()


def _build_formatter() -> logging.Formatter:
    return _UTCFormatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)


def configure_logging(force: bool = False) -> logging.Logger:
    """Configure the application logger once.

    Console logging is always enabled. File logging is enabled by
    LOG_TO_FILE and writes a rotating file under LOG_DIR.
    """
    global _configured

    logger = logging.getLogger(APP_LOGGER_NAME)
    if _configured and not force:
        return logger

    level = _resolve_level(settings.log_level)
    logger.setLevel(level)
    logger.propagate = False
    _remove_owned_handlers(logger)

    formatter = _build_formatter()

    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    setattr(console_handler, _HANDLER_MARKER, True)
    logger.addHandler(console_handler)

    log_path: Path | None = None
    if settings.log_to_file:
        try:
            log_dir = Path(settings.log_dir)
            log_dir.mkdir(parents=True, exist_ok=True)
            log_path = log_dir / settings.log_file

            file_handler = RotatingFileHandler(
                log_path,
                maxBytes=settings.log_max_bytes,
                backupCount=settings.log_backup_count,
                encoding="utf-8",
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            setattr(file_handler, _HANDLER_MARKER, True)
            logger.addHandler(file_handler)
        except OSError as exc:
            logger.warning("File logging is disabled: %s", exc)

    _configured = True
    logger.debug(
        "Logging configured: level=%s file=%s",
        settings.log_level.upper(),
        log_path or "console-only",
    )
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a module logger under the configured application logger."""
    if not name:
        return logging.getLogger(APP_LOGGER_NAME)
    return logging.getLogger(name)
