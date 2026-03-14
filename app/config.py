"""Application settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configurable settings (env vars or .env)."""

    default_limit: int = 10
    max_limit: int = 50
    cache_path: str | None = None  # optional local cache dir
    xenocanto_api_key: str | None = None  # required for xeno-canto API v3

    class Config:
        env_prefix = "BIRD_"
        env_file = ".env"


settings = Settings()
