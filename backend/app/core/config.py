from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TrustDesk AI"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://trustdesk:trustdesk@postgres:5432/trustdesk"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    cors_origins: str = "http://localhost:5173"
    min_rag_score: float = 0.12
    min_answer_confidence: float = 0.65
    redis_url: str = "redis://redis:6379/0"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
