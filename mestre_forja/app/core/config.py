from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Mestre da Forja"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    SECRET_KEY: str = "TROQUE_ISSO_EM_PRODUCAO_USE_OPENSSL_RAND"

    # Database
    DATABASE_URL: str = "sqlite:///./mestre_forja.db"

    # IA
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    AI_PROVIDER: str = "gemini"  # "gemini" | "openai"
    AI_MODEL_GEMINI: str = "gemini-1.5-flash"
    AI_MODEL_OPENAI: str = "gpt-4o-mini"
    AI_MAX_TOKENS: int = 2048
    AI_TEMPERATURE: float = 0.85

    # Stripe
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_SUCCESS_URL: str = "http://localhost:3000/sucesso"
    STRIPE_CANCEL_URL: str = "http://localhost:3000/cancelado"

    # Storage
    ASSETS_DIR: str = "./assets"
    PDF_OUTPUT_DIR: str = "./assets/pdfs"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
