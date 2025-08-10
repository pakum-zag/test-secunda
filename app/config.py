from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    API_KEY: str = "supersecretapikey"

    # Database separate params
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "catalog"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_DIALECT: str = "postgresql"
    DB_DRIVER: str = "psycopg2"

    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    APP_RELOAD: bool = False


def build_database_url(settings: Settings) -> str:
    return (
        f"{settings.DB_DIALECT}+{settings.DB_DRIVER}://"
        f"{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings() 