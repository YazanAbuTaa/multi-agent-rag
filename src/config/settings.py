"""Application configuration settings."""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Google Gemini Configuration
    google_api_key: str
    gemini_model: str = "gemini-2.0-flash-exp"

    # LangSmith Configuration
    langchain_tracing_v2: bool = True
    langchain_endpoint: str = "https://api.smith.langchain.com"
    langchain_api_key: str = ""
    langchain_project: str = "genie-multi-agent-rag"

    # Redis Configuration
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 4
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # PostgreSQL / PGVector Configuration
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "genie_db"
    postgres_user: str = "genie_user"
    postgres_password: str = "genie_password"

    # Vector Store / Embeddings
    embeddings_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384

    @property
    def postgres_url(self) -> str:
        """Generate PostgreSQL connection URL."""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "json"

    # Monitoring
    prometheus_port: int = 9090

    # Environment
    environment: str = "development"
    debug: bool = True

    @property
    def redis_url(self) -> str:
        """Generate Redis connection URL."""
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"


# Global settings instance
settings = Settings()
