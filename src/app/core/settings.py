from functools import lru_cache
from typing import Literal

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: Literal["development", "testing", "production"] = "development"
    log_level: str = "INFO"
    secret_key: str
    database_url: str
    redis_url: str
    celery_broker_url: str
    celery_result_backend: str
    cookie_secure: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @computed_field
    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace(
            "postgresql+asyncpg://",
            "postgresql+psycopg://",
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
