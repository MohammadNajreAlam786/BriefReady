"""Application settings loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseModel):
    """Runtime settings for the BriefReady API."""

    app_name: str = os.getenv("APP_NAME", "BriefReady API")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    app_env: str = os.getenv("APP_ENV", "development")
    app_stage: str = os.getenv("APP_STAGE", "Stage 1")
    cors_origins_raw: str = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    max_request_length: int = int(os.getenv("MAX_REQUEST_LENGTH", "5000"))
    min_request_length: int = int(os.getenv("MIN_REQUEST_LENGTH", "5"))

    # Stage 2 AI provider configuration (reserved for future implementation)
    ai_provider: str = os.getenv("AI_PROVIDER", "mock")
    ai_model: str = os.getenv("AI_MODEL", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")

    @property
    def cors_origins(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [
            origin.strip()
            for origin in self.cors_origins_raw.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
