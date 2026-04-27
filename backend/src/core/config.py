from pydantic_settings import BaseSettings
from pydantic import Field


class AppSettings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./app.db"

    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    cors_origins: list[str] = Field(default=["http://localhost:5173"])

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24  # 24h

    dashscope_api_key: str = ""
    llm_model: str = "qwen-plus"
    embedding_model: str = "text-embedding-v3"
    rerank_model: str = "gte-rerank"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = AppSettings()
