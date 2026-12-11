"""Application settings loaded from environment variables."""

import os
from functools import lru_cache
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

SUPPORTED_PROVIDERS = ("mock", "gemini")
DEFAULT_PROVIDER = "mock"


class Settings(BaseModel):
    """Runtime settings for the BriefReady API."""

    app_name: str = Field(default_factory=lambda: os.getenv("APP_NAME", "BriefReady API"))
    app_version: str = Field(default_factory=lambda: os.getenv("APP_VERSION", "0.3.0"))
    app_env: str = Field(default_factory=lambda: os.getenv("APP_ENV", "development"))
    app_stage: str = Field(default_factory=lambda: os.getenv("APP_STAGE", "Stage 2.3"))
    cors_origins_raw: str = Field(
        default_factory=lambda: os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        )
    )
    max_request_length: int = Field(
        default_factory=lambda: int(os.getenv("MAX_REQUEST_LENGTH", "5000"))
    )
    min_request_length: int = Field(
        default_factory=lambda: int(os.getenv("MIN_REQUEST_LENGTH", "5"))
    )

    # Default provider and Gemini AI configuration
    default_provider: str = DEFAULT_PROVIDER
    ai_timeout_seconds: float = Field(
        default_factory=lambda: float(os.getenv("AI_TIMEOUT_SECONDS", "45"))
    )
    gemini_api_key: str = Field(
        default_factory=lambda: os.getenv("GEMINI_API_KEY", "").strip()
    )
    gemini_model: str = Field(
        default_factory=lambda: os.getenv(
            "GEMINI_MODEL", "gemini-3.1-flash-lite"
        ).strip()
    )

    # Public website safety limits for shared Gemini API key
    gemini_max_concurrent_requests: int = Field(
        default_factory=lambda: max(
            int(os.getenv("GEMINI_MAX_CONCURRENT_REQUESTS", "3")), 1
        )
    )
    gemini_rate_limit_requests: int = Field(
        default_factory=lambda: max(
            int(os.getenv("GEMINI_RATE_LIMIT_REQUESTS", "20")), 1
        )
    )
    gemini_rate_limit_window_seconds: int = Field(
        default_factory=lambda: max(
            int(os.getenv("GEMINI_RATE_LIMIT_WINDOW_SECONDS", "60")), 1
        )
    )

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
