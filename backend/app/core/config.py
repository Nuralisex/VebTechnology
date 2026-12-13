from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPOSITORY_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: Literal["development", "production"] = "development"
    postgres_db: str = "planner"
    postgres_user: str = "planner"
    postgres_password: SecretStr
    postgres_host: str = "127.0.0.1"
    postgres_port: int = Field(default=5432, ge=1, le=65535)
    jwt_secret_key: SecretStr
    access_token_expire_minutes: int = 30
    allowed_origins: list[str] = ["http://localhost:8000"]

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if len(settings.jwt_secret_key.get_secret_value()) < 32:
        raise ValueError("JWT_SECRET_KEY must contain at least 32 characters")
    if settings.jwt_secret_key.get_secret_value().startswith("replace-with-"):
        raise ValueError("Replace the example JWT_SECRET_KEY before starting the application")
    if settings.postgres_password.get_secret_value().startswith("replace-with-"):
        raise ValueError("Replace the example POSTGRES_PASSWORD before starting the application")
    if settings.access_token_expire_minutes < 1:
        raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES must be a positive integer")
    if "*" in settings.allowed_origins:
        raise ValueError("ALLOWED_ORIGINS must list trusted origins instead of using a wildcard")
    return settings


settings = get_settings()
