from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    database_url: str
    redis_url: str
    qdrant_url: str
    secret_key: str
    openai_api_key: str | None = None
    dashscope_api_key: str | None = None  # 通义千问
    deepseek_api_key: str | None = None
    ollama_base_url: str | None = None


def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg2://flowmind:flowmind@postgres:5432/flowmind",
        ),
        redis_url=os.getenv("REDIS_URL", "redis://redis:6379/0"),
        qdrant_url=os.getenv("QDRANT_URL", "http://qdrant:6333"),
        secret_key=os.getenv("SECRET_KEY", "dev-secret-key"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        dashscope_api_key=os.getenv("DASHSCOPE_API_KEY"),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY"),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://ollama:11434"),
    )
