from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Project Orbis API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    API_V1_STR: str = "/api/v1"

    # Webhook Secrets
    GITHUB_WEBHOOK_SECRET: str = "poc_github_secret_123"
    SLACK_WEBHOOK_SECRET: str = "poc_slack_secret_123"
    LINEAR_WEBHOOK_SECRET: str = "poc_linear_secret_123"

    # Path configuration
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    KUZU_DB_PATH: str = "./data/kuzu_db"

    # MongoDB configuration
    MONGO_URI: str = "mongodb+srv://prakhar_db_user:Mm2gDMabiVv9EYmR@prject-orbis.ihtogey.mongodb.net/?appName=prject-orbis"
    MONGO_DB_NAME: str = "project_orbis"

    # Worker configuration
    DELTA_SYNC_INTERVAL_SECONDS: int = 180

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """Dependency provider for cached application settings."""
    return Settings()
