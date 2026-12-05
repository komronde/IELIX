"""Application settings, loaded from environment variables (see ../../.env.example)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "../../.env"),
        extra="ignore",
    )

    # Telegram
    bot_token: str
    # Shared secret between the bot process and the backend (internal endpoints).
    internal_api_key: str
    init_data_max_age: int = 86400  # seconds an initData payload stays valid

    # Database
    database_url: str = "postgresql+asyncpg://ielix:ielix@localhost:5432/ielix"

    # Gemini
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"
    gemini_model_vip: str = "gemini-2.5-pro"
    gemini_tts_model: str = "gemini-2.5-flash-preview-tts"
    gemini_timeout: float = 120.0

    # Subscriptions / trial
    trial_hours: int = 24
    plan_duration_days: int = 30
    price_start_stars: int = 250
    price_pro_stars: int = 600
    price_vip_stars: int = 1200

    # Misc
    audio_cache_dir: str = "/data/audio"
    max_audio_bytes: int = 12 * 1024 * 1024
    cors_origins: str = ""  # comma separated; leave empty when served from the same origin
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def async_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgres://"):
            url = "postgresql+asyncpg://" + url[len("postgres://"):]
        elif url.startswith("postgresql://"):
            url = "postgresql+asyncpg://" + url[len("postgresql://"):]
        return url


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
