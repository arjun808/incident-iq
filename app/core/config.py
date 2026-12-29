from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    google_api_key: SecretStr
    embedding_model: str = "models/gemini-embedding-001"
    embedding_dimension: int = 768
    database_url: SecretStr
    database_url_unpooled: SecretStr
    chat_model: str = "gemini-3.5-flash-lite"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


@lru_cache(maxsize=1)
def get_settings():
    return Settings()