from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    bot_token: str
    internal_api_key: str
    # Where the bot reaches the FastAPI service (internal network address).
    backend_url: str = "http://localhost:8000"
    # Public HTTPS URL of the Mini App (must be HTTPS for Telegram).
    miniapp_url: str
    support_username: str = ""
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
