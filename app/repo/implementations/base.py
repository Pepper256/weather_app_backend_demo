from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Small session-bound repository shared by the concrete repositories.
    """

    model: type[ModelT]

    def __init__(self, db: Session) -> None:
        self.db = db
        self._logger = get_logger(type(self).__module__)

    def get(self, entity_id: int) -> ModelT | None:
        return self.db.get(self.model, entity_id)

    def list(self, *, offset: int = 0, limit: int = 100) -> list[ModelT]:
        stmt = select(self.model).offset(offset).limit(limit)
        return list(self.db.scalars(stmt).all())

    def add(self, entity: ModelT) -> ModelT:
        try:
            self.db.add(entity)
            self.db.flush()
            self.db.refresh(entity)
        except Exception:
            self._logger.info(
                "[info] create failure, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise

        self._logger.info(
            "[info] create success, time: %s",
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        return entity

    def update(self, entity: ModelT, **values: Any) -> ModelT:
        try:
            for field, value in values.items():
                if not hasattr(self.model, field):
                    raise ValueError(
                        f"{self.model.__name__} has no field {field!r}"
                    )
                setattr(entity, field, value)

            self.db.flush()
            self.db.refresh(entity)
        except Exception:
            self._logger.info(
                "[info] update failure, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise

        self._logger.info(
            "[info] update success, time: %s",
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
        return entity

    def delete(self, entity: ModelT) -> None:
        try:
            self.db.delete(entity)
            self.db.flush()
        except Exception:
            self._logger.info(
                "[info] delete failure, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise

        self._logger.info(
            "[info] delete success, time: %s",
            datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        )
