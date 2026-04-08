"""
Application configuration — loaded once at startup via pydantic-settings.
All secrets come from environment variables or the .env file.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = "sqlite+aiosqlite:///./billing_dev.db"

    # App
    app_env: str = "development"
    secret_key: str = "dev-secret-key-change-in-production"

    # Email (mocked)
    email_mock: bool = True
    email_log_file: str = "invoice_emails.log"

    # Fixed denominations (INR / generic currency)
    denominations: list[int] = [500, 100, 50, 20, 10, 5, 2, 1]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()