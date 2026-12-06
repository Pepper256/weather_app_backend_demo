from __future__ import annotations

from app.repo.interfaces.unit_of_work import UnitOfWork


class BaseService:
    """Base class for services.

    Services depend on the UnitOfWork protocol, not on SQLAlchemy sessions.
    Transaction commit/rollback/close is handled by the UnitOfWork.
    """

    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow
