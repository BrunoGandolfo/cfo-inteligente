"""Configuración centralizada del sistema vía pydantic-settings y variables de entorno."""

from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict

class Settings(BaseSettings):
    # Database
    database_url: str
    test_database_url: str = Field(default="postgresql://cfo_user:cfo_pass@localhost/cfo_test", alias="TEST_DATABASE_URL")
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 horas
    
    # Environment
    environment: str = "development"
    
    # API Key - Usar Field(alias=...) para soportar MAYÚSCULAS en .env
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    capsolver_api_key: str = Field(default="", alias="CAPSOLVER_API_KEY")
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    
    # SQL Engine: "haiku" (pipeline completo) | "claude" (bypass directo a Claude)
    sql_engine: str = Field(default="claude", alias="SQL_ENGINE")

    # RAG jurídico - reranking Atlas/Qwen
    reranker_url: str = Field(default="http://100.71.155.25:8001/v1/score", alias="RERANKER_URL")
    reranker_model: str = Field(
        default="tomaarsen/Qwen3-Reranker-0.6B-seq-cls",
        alias="RERANKER_MODEL",
    )
    reranker_timeout_seconds: float = Field(default=60.0, alias="RERANKER_TIMEOUT_SECONDS")
    reranker_enabled: bool = Field(default=True, alias="RERANKER_ENABLED")
    rag_candidatos_rerank: int = Field(default=100, alias="RAG_CANDIDATOS_RERANK")
    rag_top_final: int = Field(default=20, alias="RAG_TOP_FINAL")
    rag_generacion_base_url: str = Field(default="http://100.71.155.25:11434/v1", alias="RAG_GENERACION_BASE_URL")
    rag_generacion_api_key: str = Field(default="ollama", alias="RAG_GENERACION_API_KEY")
    rag_generacion_model: str = Field(default="qwen3.6:27b", alias="RAG_GENERACION_MODEL")
    rag_generacion_temperature: float = Field(default=0.3, alias="RAG_GENERACION_TEMPERATURE")
    rag_generacion_max_tokens: int = Field(default=4000, alias="RAG_GENERACION_MAX_TOKENS")
    rag_generacion_timeout_seconds: float = Field(default=120.0, alias="RAG_GENERACION_TIMEOUT_SECONDS")
    verificacion_model: str = Field(default="mistral-small", alias="VERIFICACION_MODEL")
    verificacion_temperature: float = Field(default=0.0, alias="VERIFICACION_TEMPERATURE")
    verificacion_timeout_seconds: float = Field(default=60.0, alias="VERIFICACION_TIMEOUT_SECONDS")

    # CORS - Lee desde .env usando pydantic-settings
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173,http://localhost:5174",
        alias="CORS_ORIGINS"
    )
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False,  # Permite minúsculas y MAYÚSCULAS
        populate_by_name=True,  # Permite usar tanto el nombre como el alias
        extra="ignore"  # Ignora campos extra en variables de entorno
    )

settings = Settings()
