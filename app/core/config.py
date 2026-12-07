from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
APP_DIR = Path(__file__).resolve().parents[1]
DB_DIR = BASE_DIR / "resources" / "db"
DEFAULT_SQLITE_PATH = DB_DIR / "weather.db"


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env."""

    model_config = SettingsConfigDict(
        env_file=(BASE_DIR / ".env", APP_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    database_url: str = f"sqlite:///{DEFAULT_SQLITE_PATH.as_posix()}"
    database_echo: bool = False

    youtube_api_key: str

    log_level: str = "INFO"
    log_to_file: bool = True
    log_dir: Path = BASE_DIR / "resources" / "logs"
    log_file: str = "app.log"
    log_max_bytes: int = 10_485_760
    log_backup_count: int = 5


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
