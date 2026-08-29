from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration, read from environment variables (or a local .env file).

    Nothing here is a real secret -- see .env.example at the repo root for the
    variables an actual deployment must override.
    """

    database_url: str = "postgresql+psycopg2://sentinellog:sentinellog@localhost:5432/sentinellog"
    api_secret: str = "change-me-in-production"
    cors_origins: str = "http://localhost:3000"
    environment: str = "development"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
