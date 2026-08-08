"""
SANO Configuration Management
Loads all environment variables using pydantic-settings.
Single source of truth for all config values across the app.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    Add new config values here as modules are implemented.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    APP_NAME: str = "SANO"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "Sentience-Aware Neural Orchestrator — Predictive AI Customer Support Platform"
    ENVIRONMENT: str = "development"  # development | staging | production
    DEBUG: bool = True

    # --- API ---
    API_V1_PREFIX: str = "/api/v1"

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/sano_db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_ECHO: bool = False  # Set True for SQL query logging in dev

    # --- Security (future JWT) ---
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- CORS ---
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3050", "http://localhost:5173", "http://localhost:5180", "http://localhost:5174"]

    # --- Logging ---
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "text"  # text for dev, json for production

    # --- AI / LLM (future) ---
    LLM_PROVIDER: str = "openai"
    LLM_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    LLM_MAX_TOKENS: int = 2048

    # --- Vector Database (future) ---
    VECTOR_DB_PROVIDER: str = "pgvector"  # pgvector | pinecone | weaviate
    VECTOR_DB_URL: str = ""
    VECTOR_DB_API_KEY: str = ""

    # --- PII & Compliance ---
    PII_MASKING_ENABLED: bool = True

    # --- Intent Prediction ---
    CONFIDENCE_THRESHOLD: float = 0.75

    # --- Data Retention ---
    AUDIT_LOG_RETENTION_DAYS: int = 90

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"


# Singleton instance — import this everywhere
settings = Settings()
