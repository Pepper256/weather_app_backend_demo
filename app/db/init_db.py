from app.db.base import Base
from app.db.session import engine
from app.models import DailyWeather, Location, Weather  # noqa: F401

__all__ = ["init_db", "create_all"]


def create_all() -> None:
    """Create any tables that are still missing."""
    Base.metadata.create_all(bind=engine)


def init_db() -> None:
    """Import every model, then create the schema."""
    create_all()


if __name__ == "__main__":
    init_db()
    print("Database tables created:", ", ".join(Base.metadata.tables))
